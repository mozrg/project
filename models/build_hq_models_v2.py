import bpy
import bmesh
import math
import json
import os
from mathutils import Vector, Matrix, Euler

OUT_DIR = r"C:\Users\Miver\OneDrive\Документы\GitHub\project\models"
os.makedirs(OUT_DIR, exist_ok=True)
TRI_LIMIT = 15000


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def srgb_to_linear(c):
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def make_mat(name, srgb, metallic=0.0, roughness=0.45, emission=None):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    lin = [srgb_to_linear(v / 255.0) for v in srgb] + [1.0]
    bsdf.inputs["Base Color"].default_value = lin
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = [srgb_to_linear(v / 255.0) for v in emission] + [1.0]
        bsdf.inputs["Emission Strength"].default_value = 0.65
    return mat


def clean_bmesh(bm):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    ngons = [f for f in bm.faces if len(f.verts) > 4]
    if ngons:
        bmesh.ops.triangulate(bm, faces=ngons)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def new_mesh_obj(name, bm, mat, roblox_mat="SmoothPlastic", srgb=(200, 200, 200), smooth=False):
    clean_bmesh(bm)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    obj["roblox_material"] = roblox_mat
    obj["srgb"] = list(srgb)
    return obj


def add_box(bm, size, center=(0, 0, 0), bevel=0.0, segs=1, rot_euler=None):
    sx, sy, sz = size
    mat = Matrix.Translation(Vector(center))
    if rot_euler:
        mat = mat @ Euler(rot_euler).to_matrix().to_4x4()
    mat = mat @ Matrix.Diagonal((sx, sy, sz, 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=mat)
    verts = ret["verts"]
    if bevel > 0:
        edges = list({e for v in verts for e in v.link_edges})
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=segs, affect='EDGES', clamp_overlap=True)
    return verts


def add_cyl(bm, radius, depth, segs=18, center=(0, 0, 0), rot_euler=None, bevel_caps=0.0, r2=None):
    mat = Matrix.Translation(Vector(center))
    if rot_euler:
        mat = mat @ Euler(rot_euler).to_matrix().to_4x4()
    ret = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=True,
        segments=segs,
        radius1=radius,
        radius2=r2 if r2 is not None else radius,
        depth=depth,
        matrix=mat,
    )
    verts = ret["verts"]
    if bevel_caps > 0:
        cap_edges = []
        for v in verts:
            for e in v.link_edges:
                if len(e.link_faces) == 2:
                    n1 = e.link_faces[0].normal
                    n2 = e.link_faces[1].normal
                    if abs(n1.dot(n2)) < 0.4:
                        cap_edges.append(e)
        if cap_edges:
            bmesh.ops.bevel(bm, geom=list(set(cap_edges)), offset=bevel_caps, segments=1, affect='EDGES', clamp_overlap=True)
    return verts


def add_ring_torus(bm, major_r, minor_r, center=(0, 0, 0), rot_euler=None, maj_segs=20, min_segs=8):
    mat = Matrix.Translation(Vector(center))
    if rot_euler:
        mat = mat @ Euler(rot_euler).to_matrix().to_4x4()
    rings = []
    for i in range(maj_segs):
        theta = (2.0 * math.pi * i) / maj_segs
        cx = math.cos(theta) * major_r
        cy = math.sin(theta) * major_r
        ring_verts = []
        for j in range(min_segs):
            phi = (2.0 * math.pi * j) / min_segs
            r = major_r + math.cos(phi) * minor_r
            vx = math.cos(theta) * r
            vy = math.sin(theta) * r
            vz = math.sin(phi) * minor_r
            ring_verts.append(bm.verts.new(mat @ Vector((vx, vy, vz))))
        rings.append(ring_verts)
    for i in range(maj_segs):
        ni = (i + 1) % maj_segs
        for j in range(min_segs):
            nj = (j + 1) % min_segs
            bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))


def add_curved_tube(bm, points, radius, segs=10):
    if len(points) < 2:
        return
    rings = []
    prev_up = Vector((0, 0, 1))
    for i, pt in enumerate(points):
        p = Vector(pt)
        if i == 0:
            tang = (Vector(points[1]) - p).normalized()
        elif i == len(points) - 1:
            tang = (p - Vector(points[i - 1])).normalized()
        else:
            tang = (Vector(points[i + 1]) - Vector(points[i - 1])).normalized()
        if abs(tang.dot(prev_up)) > 0.94:
            prev_up = Vector((1, 0, 0)) if abs(tang.x) < 0.8 else Vector((0, 1, 0))
        side = tang.cross(prev_up).normalized()
        up = side.cross(tang).normalized()
        prev_up = up
        ring = []
        for k in range(segs):
            a = (2.0 * math.pi * k) / segs
            vpos = p + (side * math.cos(a) + up * math.sin(a)) * radius
            ring.append(bm.verts.new(vpos))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(segs):
            nk = (k + 1) % segs
            bm.faces.new((rings[i][k], rings[i][nk], rings[i + 1][nk], rings[i + 1][k]))
    # Cap ends
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def add_keycap(bm, w, d, h, center, tilt_rad=0.105):
    cx, cy, cz = center
    rot = Matrix.Translation(Vector((cx, cy, cz))) @ Euler((tilt_rad, 0, 0)).to_matrix().to_4x4()
    hw, hd = w * 0.5, d * 0.5
    tw, td = hw * 0.77, hd * 0.74
    dish = min(0.0014, h * 0.14)
    iw, id_ = tw * 0.80, td * 0.76

    # Bottom ring (z = -h*0.5), Shoulder ring (z = +h*0.5), Inner scoop ring (z = +h*0.5 - dish)
    z0 = -h * 0.5
    z1 = h * 0.5
    z2 = h * 0.5 - dish
    b0 = bm.verts.new(rot @ Vector((-hw, -hd, z0)))
    b1 = bm.verts.new(rot @ Vector((hw, -hd, z0)))
    b2 = bm.verts.new(rot @ Vector((hw, hd, z0)))
    b3 = bm.verts.new(rot @ Vector((-hw, hd, z0)))

    t0 = bm.verts.new(rot @ Vector((-tw, -td, z1)))
    t1 = bm.verts.new(rot @ Vector((tw, -td, z1)))
    t2 = bm.verts.new(rot @ Vector((tw, td, z1)))
    t3 = bm.verts.new(rot @ Vector((-tw, td, z1)))

    d0 = bm.verts.new(rot @ Vector((-iw, -id_, z2)))
    d1 = bm.verts.new(rot @ Vector((iw, -id_, z2)))
    d2 = bm.verts.new(rot @ Vector((iw, id_, z2)))
    d3 = bm.verts.new(rot @ Vector((-iw, id_, z2)))

    # Bottom face
    bm.faces.new((b3, b2, b1, b0))
    # Outer tapered skirt walls
    bm.faces.new((b0, b1, t1, t0))
    bm.faces.new((b1, b2, t2, t1))
    bm.faces.new((b2, b3, t3, t2))
    bm.faces.new((b3, b0, t0, t3))
    # Top bevel collar down into dish
    bm.faces.new((t0, t1, d1, d0))
    bm.faces.new((t1, t2, d2, d1))
    bm.faces.new((t2, t3, d3, d2))
    bm.faces.new((t3, t0, d0, d3))
    # Dish center
    bm.faces.new((d0, d1, d2, d3))


def measure_objects(objs):
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    meshes = []
    for o in objs:
        if o.type != 'MESH':
            continue
        tris = sum(max(1, len(p.vertices) - 2) for p in o.data.polygons)
        assert tris <= TRI_LIMIT, f"Mesh {o.name} exceeds limit: {tris} > {TRI_LIMIT}"
        mw = o.matrix_world
        for v in o.data.vertices:
            wv = mw @ v.co
            mins.x = min(mins.x, wv.x)
            mins.y = min(mins.y, wv.y)
            mins.z = min(mins.z, wv.z)
            maxs.x = max(maxs.x, wv.x)
            maxs.y = max(maxs.y, wv.y)
            maxs.z = max(maxs.z, wv.z)
        meshes.append({
            "name": o.name,
            "triangles": tris,
            "srgb": list(o.get("srgb", [200, 200, 200])),
            "robloxMaterial": o.get("roblox_material", "SmoothPlastic"),
        })
    size = maxs - mins
    return {
        "sizeMeters": [round(size.x, 4), round(size.y, 4), round(size.z, 4)],
        "minMeters": [round(mins.x, 4), round(mins.y, 4), round(mins.z, 4)],
        "maxMeters": [round(maxs.x, 4), round(maxs.y, 4), round(maxs.z, 4)],
        "meshCount": len(meshes),
        "totalTriangles": sum(m["triangles"] for m in meshes),
        "meshes": meshes,
    }


def export_glb(objs, filename, expected_info):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    out_path = os.path.join(OUT_DIR, filename)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format='GLB',
        use_selection=True,
        export_apply=True,
        export_materials='EXPORT',
        export_yup=True,
    )
    info = measure_objects(objs)
    info["file"] = out_path
    info.update(expected_info)
    return info


# ---------------------------------------------------------
# 1. tf_pcb_hq_v2.glb (0.64m x 0.40m -> 2.40 x 1.50 studs)
# ---------------------------------------------------------
def build_pcb_hq():
    clear_scene()
    c_pcb = (16, 86, 46)
    c_core = (146, 134, 88)
    c_gold = (226, 186, 72)
    c_ferrite = (38, 42, 50)
    c_silver = (198, 206, 218)
    c_ceramic = (182, 146, 94)
    c_led = (92, 238, 168)
    c_silk = (238, 244, 242)

    objs = []

    # FR4 Solder Mask Main Substrate
    bm = bmesh.new()
    add_box(bm, (0.640, 0.400, 0.020), (0, 0, 0.011), bevel=0.0028, segs=1)
    objs.append(new_mesh_obj("PCB_Substrate", bm, make_mat("PCB_Mask", c_pcb, 0.05, 0.34), "SmoothPlastic", c_pcb))

    # Visible FR4 Fiberglass Edge Core Band + Inner Mount Ring Walls
    bm = bmesh.new()
    add_box(bm, (0.642, 0.402, 0.008), (0, 0, 0.011))
    objs.append(new_mesh_obj("PCB_FR4Core", bm, make_mat("PCB_Core", c_core, 0.0, 0.65), "Plastic", c_core))

    # ENIG Gold Pads, Power Traces, QFP Footprint & Ground Stitching Vias
    bm = bmesh.new()
    # 4 Corner plated mounting rings
    for hx in (-0.292, 0.292):
        for hy in (-0.172, 0.172):
            add_cyl(bm, 0.018, 0.0235, 16, (hx, hy, 0.011))
            add_cyl(bm, 0.010, 0.0245, 12, (hx, hy, 0.011))

    # Battery contact lands at Bat1 (+0.0907 Y) and Bat2 (-0.0907 Y)
    for by in (0.0907, -0.0907):
        add_box(bm, (0.018, 0.038, 0.0025), (-0.268, by, 0.0218), bevel=0.001)
        add_box(bm, (0.018, 0.038, 0.0025), (-0.030, by, 0.0218), bevel=0.001)

    # Heavy power bus traces (VIN & Ground)
    add_box(bm, (0.310, 0.015, 0.0022), (-0.115, 0.0907, 0.0216))
    add_box(bm, (0.310, 0.015, 0.0022), (-0.115, -0.0907, 0.0216))
    add_box(bm, (0.015, 0.195, 0.0022), (0.022, 0.0, 0.0216))
    add_box(bm, (0.095, 0.013, 0.0022), (0.118, -0.0693, 0.0216))   # IC1 -> SW
    add_box(bm, (0.115, 0.014, 0.0022), (0.176, 0.0427, 0.0216))    # VBUS -> USBC
    add_box(bm, (0.013, 0.090, 0.0022), (0.160, 0.088, 0.0216))     # VBUS -> Inductor L1

    # QFP-28 Gold SMD Landing Matrix + Exposed Center Thermal Pad under IC1 (0.0693, -0.0267)
    icx, icy = 0.0693, -0.0267
    add_box(bm, (0.058, 0.058, 0.0024), (icx, icy, 0.0218))
    for p in (-0.036, -0.024, -0.012, 0.0, 0.012, 0.024, 0.036):
        add_box(bm, (0.016, 0.0065, 0.0025), (icx - 0.056, icy + p, 0.0218))
        add_box(bm, (0.016, 0.0065, 0.0025), (icx + 0.056, icy + p, 0.0218))
        add_box(bm, (0.0065, 0.016, 0.0025), (icx + p, icy - 0.056, 0.0218))
        add_box(bm, (0.0065, 0.016, 0.0025), (icx + p, icy + 0.056, 0.0218))

    # Exact Test / Solder Pad Copper Lands: VIN (+0.064, -0.1173), SW (+0.1547, -0.0693), VBUS (+0.176, +0.0427)
    for px, py in ((0.0640, -0.1173), (0.1547, -0.0693), (0.1760, 0.0427)):
        add_cyl(bm, 0.0155, 0.0030, 14, (px, py, 0.0220))
    # Cap1 polarity solder pads (0.064, 0.1173)
    add_box(bm, (0.014, 0.024, 0.0025), (0.046, 0.1173, 0.0218))
    add_box(bm, (0.014, 0.024, 0.0025), (0.082, 0.1173, 0.0218))

    # Ground Stitching Vias along periphery
    for vx in (-0.22, -0.14, -0.06, 0.02, 0.10, 0.19):
        add_cyl(bm, 0.0042, 0.0230, 8, (vx, 0.184, 0.011))
        add_cyl(bm, 0.0042, 0.0230, 8, (vx, -0.184, 0.011))

    objs.append(new_mesh_obj("PCB_Copper", bm, make_mat("PCB_Au", c_gold, 0.92, 0.22), "Metal", c_gold))

    # Pre-Mounted Factory SMD Power Inductor L1 (at +0.160, +0.128) & Dark Push-Button Body
    bm = bmesh.new()
    add_box(bm, (0.064, 0.064, 0.026), (0.160, 0.128, 0.034), bevel=0.005, segs=1)
    add_cyl(bm, 0.021, 0.003, 14, (0.160, 0.128, 0.0475))
    # Wake switch housing (SW1 at +0.255, -0.145)
    add_box(bm, (0.034, 0.024, 0.012), (0.255, -0.145, 0.027), bevel=0.002)
    # 0805 Resistor bodies
    for rx, ry in ((0.180, -0.018), (0.180, -0.036), (-0.015, -0.155)):
        add_box(bm, (0.016, 0.009, 0.007), (rx, ry, 0.0245))
    objs.append(new_mesh_obj("PCB_Inductor_SMDs", bm, make_mat("PCB_Fer", c_ferrite, 0.15, 0.42), "SmoothPlastic", c_ferrite))

    # Silver SMD Solder Fillets & Switch Metal Shield + Plunger
    bm = bmesh.new()
    add_box(bm, (0.070, 0.046, 0.010), (0.160, 0.128, 0.026))
    add_cyl(bm, 0.0085, 0.012, 10, (0.255, -0.145, 0.035))
    add_box(bm, (0.038, 0.028, 0.005), (0.255, -0.145, 0.0235))
    for rx, ry in ((0.180, -0.018), (0.180, -0.036), (-0.015, -0.155), (0.040, -0.155), (0.068, -0.155)):
        add_box(bm, (0.005, 0.011, 0.008), (rx - 0.009, ry, 0.025))
        add_box(bm, (0.005, 0.011, 0.008), (rx + 0.009, ry, 0.025))
    objs.append(new_mesh_obj("PCB_SolderFillets", bm, make_mat("PCB_Ag", c_silver, 0.90, 0.24), "Metal", c_silver))

    # Tan MLCC Decoupling Capacitors + 4 Green SOC LEDs
    bm = bmesh.new()
    for cx, cy in ((0.040, -0.155), (0.068, -0.155), (0.120, -0.118)):
        add_box(bm, (0.015, 0.010, 0.009), (cx, cy, 0.0255), bevel=0.001)
    objs.append(new_mesh_obj("PCB_MLCC_Caps", bm, make_mat("PCB_Cer", c_ceramic, 0.05, 0.35), "SmoothPlastic", c_ceramic))

    bm = bmesh.new()
    for lx in (0.085, 0.115, 0.145, 0.175):
        add_box(bm, (0.012, 0.008, 0.006), (lx, -0.168, 0.0245))
    objs.append(new_mesh_obj("PCB_SOC_LEDs", bm, make_mat("PCB_LED", c_led, 0.0, 0.25, emission=c_led), "Glass", c_led))

    # Silkscreen Courtyard Outlines & Polarity Symbols
    bm = bmesh.new()
    # Bat1 & Bat2 cradle brackets
    for by, plus_right in ((0.0907, True), (-0.0907, False)):
        add_box(bm, (0.220, 0.004, 0.0018), (-0.1493, by + 0.036, 0.0218))
        add_box(bm, (0.220, 0.004, 0.0018), (-0.1493, by - 0.036, 0.0218))
        px = -0.042 if plus_right else -0.256
        mx = -0.256 if plus_right else -0.042
        # '+' symbol
        add_box(bm, (0.016, 0.004, 0.0018), (px, by, 0.0218))
        add_box(bm, (0.004, 0.016, 0.0018), (px, by, 0.0218))
        # '-' symbol
        add_box(bm, (0.004, 0.016, 0.0018), (mx, by, 0.0218))
    # Cap1 silkscreen circle border & Pin-1 IC chevron
    add_box(bm, (0.084, 0.004, 0.0018), (0.064, 0.156, 0.0218))
    add_box(bm, (0.084, 0.004, 0.0018), (0.064, 0.078, 0.0218))
    add_box(bm, (0.088, 0.004, 0.0018), (0.0693, 0.022, 0.0218))
    add_box(bm, (0.088, 0.004, 0.0018), (0.0693, -0.075, 0.0218))
    add_cyl(bm, 0.005, 0.002, 8, (0.024, 0.012, 0.0218))
    # USB-C front edge brackets
    add_box(bm, (0.004, 0.130, 0.0018), (0.296, 0.0, 0.0218))
    objs.append(new_mesh_obj("PCB_Silkscreen", bm, make_mat("PCB_Silk", c_silk, 0.0, 0.55), "SmoothPlastic", c_silk))

    return export_glb(objs, "tf_pcb_hq_v2.glb", {
        "expectedWidthStuds": 2.40,
        "expectedDepthStuds": 1.50,
        "asymmetricFeature": "Battery cradles on -X, Inductor/LEDs/USBC towards +X",
    })


# ---------------------------------------------------------
# 2. tf_components_hq_v2.glb (5 high-detail components along X)
# ---------------------------------------------------------
def build_components_hq():
    clear_scene()
    c_wrap = (28, 114, 212)
    c_band = (22, 30, 48)
    c_white = (242, 245, 248)
    c_metal = (212, 218, 228)
    c_ic = (22, 25, 30)
    c_etch = (148, 156, 170)
    c_cap = (22, 48, 102)
    c_stripe = (224, 232, 242)
    c_gold = (228, 186, 72)
    c_rock = (114, 118, 126)

    objs = []

    # 1) Battery 18650 (bx = -1.6; length ~0.208m -> 0.78 studs; + cap on +X!)
    bx = -1.6
    r_bat = 0.0304
    cz = r_bat + 0.001
    bm = bmesh.new()
    # Main cylindrical wrap (-0.098 .. +0.078 along X, total 0.176m) + rolled crimp rim at +0.088
    add_cyl(bm, r_bat, 0.174, 24, (bx - 0.011, 0, cz), Vector((0, math.pi / 2, 0)), bevel_caps=0.003)
    # Recessed neck collar ring (crimp groove at +0.076)
    add_cyl(bm, r_bat * 0.88, 0.012, 24, (bx + 0.079, 0, cz), Vector((0, math.pi / 2, 0)))
    # Top crimp sleeve lip
    add_cyl(bm, r_bat * 0.99, 0.010, 24, (bx + 0.088, 0, cz), Vector((0, math.pi / 2, 0)), bevel_caps=0.002)
    objs.append(new_mesh_obj("Comp_Battery18650_Body", bm, make_mat("C2_Bat", c_wrap, 0.12, 0.32), "SmoothPlastic", c_wrap, smooth=True))

    # Dark spec wrapper band + polarity ring stripe
    bm = bmesh.new()
    add_cyl(bm, r_bat * 1.012, 0.026, 24, (bx - 0.042, 0, cz), Vector((0, math.pi / 2, 0)))
    add_cyl(bm, r_bat * 1.012, 0.009, 24, (bx + 0.056, 0, cz), Vector((0, math.pi / 2, 0)))
    objs.append(new_mesh_obj("Comp_Battery18650_Band", bm, make_mat("C2_Band", c_band, 0.05, 0.45), "Plastic", c_band, smooth=True))

    # White insulator gasket ring inside crimp mouth
    bm = bmesh.new()
    add_cyl(bm, r_bat * 0.85, 0.008, 22, (bx + 0.092, 0, cz), Vector((0, math.pi / 2, 0)))
    objs.append(new_mesh_obj("Comp_Battery18650_Ring", bm, make_mat("C2_W", c_white, 0.0, 0.55), "Plastic", c_white, smooth=True))

    # Nickel-steel + vented button cap & - base contact disc
    bm = bmesh.new()
    add_cyl(bm, 0.0175, 0.012, 20, (bx + 0.099, 0, cz), Vector((0, math.pi / 2, 0)), bevel_caps=0.002)
    # 3 radial button-top vent legs
    for ang in (0.0, 2.094, 4.188):
        dy = math.cos(ang) * 0.015
        dz = math.sin(ang) * 0.015
        add_box(bm, (0.007, 0.008, 0.008), (bx + 0.095, dy, cz + dz), rot_euler=(ang, 0, 0))
    # Negative exposed brushed base disk (-X)
    add_cyl(bm, r_bat * 0.84, 0.006, 20, (bx - 0.099, 0, cz), Vector((0, math.pi / 2, 0)))
    objs.append(new_mesh_obj("Comp_Battery18650_Cap", bm, make_mat("C2_Met", c_metal, 0.92, 0.20), "Metal", c_metal, smooth=True))

    # 2) Controller IC QFP-28 with true Gull-Wing bent leads (ix = -0.8)
    ix = -0.8
    bm = bmesh.new()
    # Lower body + tapered upper QFP package crown
    add_box(bm, (0.094, 0.094, 0.016), (ix, 0, 0.014), bevel=0.002, segs=1)
    add_box(bm, (0.086, 0.086, 0.010), (ix, 0, 0.023), bevel=0.002, segs=1)
    objs.append(new_mesh_obj("Comp_ControllerIC_Body", bm, make_mat("C2_IC", c_ic, 0.06, 0.38), "SmoothPlastic", c_ic))

    # Pin-1 dot & laser package label engraving on top surface
    bm = bmesh.new()
    add_cyl(bm, 0.0055, 0.0025, 10, (ix - 0.028, -0.028, 0.028))
    add_box(bm, (0.044, 0.005, 0.0015), (ix + 0.002, 0.010, 0.0282))
    add_box(bm, (0.032, 0.004, 0.0015), (ix - 0.004, -0.004, 0.0282))
    objs.append(new_mesh_obj("Comp_ControllerIC_Mark", bm, make_mat("C2_Etch", c_etch, 0.25, 0.50), "SmoothPlastic", c_etch))

    # 28 Genuine Bent Gull-Wing Leads (7 per side)
    bm = bmesh.new()
    pin_offsets = (-0.033, -0.022, -0.011, 0.0, 0.011, 0.022, 0.033)
    for p in pin_offsets:
        for side_ang in (0.0, math.pi * 0.5, math.pi, math.pi * 1.5):
            rot_m = Matrix.Translation(Vector((ix, 0, 0))) @ Euler((0, 0, side_ang)).to_matrix().to_4x4()
            # 3 segments: shoulder out -> sloped leg -> flat PCB foot (out to radius ~0.064)
            pts = [
                rot_m @ Vector((0.046, p, 0.014)),
                rot_m @ Vector((0.053, p, 0.014)),
                rot_m @ Vector((0.058, p, 0.004)),
                rot_m @ Vector((0.064, p, 0.003)),
            ]
            for j in range(len(pts) - 1):
                mid = (pts[j] + pts[j + 1]) * 0.5
                delta = pts[j + 1] - pts[j]
                seg_l = delta.length
                yaw = math.atan2(delta.y, delta.x)
                pitch = -math.atan2(delta.z, math.hypot(delta.x, delta.y))
                add_box(bm, (seg_l + 0.001, 0.0042, 0.0035), mid, rot_euler=(0, pitch, yaw))
    objs.append(new_mesh_obj("Comp_ControllerIC_Pins", bm, make_mat("C2_Met", c_metal, 0.92, 0.20), "Metal", c_metal))

    # 3) Radial Electrolytic Capacitor (cx = 0.0; - stripe at -X!)
    cx = 0.0
    cap_r = 0.032
    bm = bmesh.new()
    # Main sapphire aluminum wrap sleeve (z = 0.008..0.088) + rolled top rim collar + bottom skirt
    add_cyl(bm, cap_r, 0.072, 24, (cx, 0, 0.049), bevel_caps=0.003)
    add_ring_torus(bm, cap_r - 0.003, 0.004, (cx, 0, 0.016), maj_segs=22, min_segs=8)
    objs.append(new_mesh_obj("Comp_Capacitor_Body", bm, make_mat("C2_Cap", c_cap, 0.15, 0.32), "SmoothPlastic", c_cap, smooth=True))

    # Vertical silver cathode polarity stripe on -X side
    bm = bmesh.new()
    add_box(bm, (0.011, 0.022, 0.068), (cx - cap_r + 0.003, 0, 0.049), bevel=0.002)
    # 3 small dark polarity '-' ticks along the silver band go cleanly in Comp_Capacitor_Body material or separate
    objs.append(new_mesh_obj("Comp_Capacitor_Stripe", bm, make_mat("C2_Str", c_stripe, 0.72, 0.28), "Metal", c_stripe))

    # Aluminum top score vent + rubber base bung + twin radial lead stubs
    bm = bmesh.new()
    add_cyl(bm, cap_r * 0.90, 0.012, 22, (cx, 0, 0.087), bevel_caps=0.002)
    # Cross vent score groove ribs on top crown
    add_box(bm, (0.040, 0.0025, 0.002), (cx, 0, 0.0935))
    add_box(bm, (0.0025, 0.040, 0.002), (cx, 0, 0.0935))
    # Two radial leads protruding underneath (grounded at z=0)
    add_cyl(bm, 0.0035, 0.016, 10, (cx - 0.012, 0, 0.008))
    add_cyl(bm, 0.0035, 0.016, 10, (cx + 0.012, 0, 0.008))
    objs.append(new_mesh_obj("Comp_Capacitor_Top", bm, make_mat("C2_Met", c_metal, 0.92, 0.20), "Metal", c_metal, smooth=True))

    # 4) USB-C Receptacle with genuine hollow stadium shroud & gold pin tongue (ux = +0.8; mouth faces +X!)
    ux = 0.8
    bm = bmesh.new()
    # Hollow outer stainless shroud formed by top/bottom arched slabs + left/right side ribs + closed back wall
    add_box(bm, (0.084, 0.082, 0.0065), (ux, 0, 0.0365), bevel=0.002)       # Top shell plate
    add_box(bm, (0.084, 0.082, 0.0065), (ux, 0, 0.0055), bevel=0.002)       # Bottom shell plate
    add_box(bm, (0.084, 0.008, 0.034), (ux, -0.045, 0.021), bevel=0.003)    # Left side wall
    add_box(bm, (0.084, 0.008, 0.034), (ux, 0.045, 0.021), bevel=0.003)     # Right side wall
    add_box(bm, (0.010, 0.086, 0.034), (ux - 0.039, 0, 0.021), bevel=0.002) # Rear end cap
    # Flared front mouth collar lips
    add_box(bm, (0.006, 0.088, 0.005), (ux + 0.042, 0, 0.039), bevel=0.001)
    add_box(bm, (0.006, 0.088, 0.005), (ux + 0.042, 0, 0.003), bevel=0.001)
    # 4 Stamped Through-Hole Ground Mounting Tabs
    for tx in (ux - 0.024, ux + 0.018):
        for ty in (-0.052, 0.052):
            add_box(bm, (0.013, 0.010, 0.014), (tx, ty, 0.007), bevel=0.001)
    objs.append(new_mesh_obj("Comp_USBC_Shell", bm, make_mat("C2_Met", c_metal, 0.92, 0.22), "Metal", c_metal))

    # Matte black PBT internal core & front socket recess
    bm = bmesh.new()
    add_box(bm, (0.020, 0.074, 0.024), (ux - 0.025, 0, 0.021))
    add_box(bm, (0.056, 0.056, 0.007), (ux + 0.008, 0, 0.021), bevel=0.001)  # Center black tongue core
    objs.append(new_mesh_obj("Comp_USBC_Core", bm, make_mat("C2_IC", c_ic, 0.05, 0.45), "SmoothPlastic", c_ic))

    # Gold 12-pin Contact Fingers on both top/bottom of tongue + Rear SMD Lead Pins
    bm = bmesh.new()
    for py in (-0.022, -0.013, -0.004, 0.004, 0.013, 0.022):
        add_box(bm, (0.042, 0.004, 0.0095), (ux + 0.012, py, 0.021))
        add_box(bm, (0.014, 0.004, 0.0045), (ux - 0.047, py, 0.003))
    objs.append(new_mesh_obj("Comp_USBC_Tongue", bm, make_mat("C2_Au", c_gold, 0.88, 0.22), "Metal", c_gold))

    # 5) Mineral Granite Stone (Scam "Rock", rx = +1.6)
    rx = 1.6
    bm = bmesh.new()
    ret = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.056, matrix=Matrix.Translation(Vector((rx, 0, 0.039))))
    for i, v in enumerate(ret["verts"]):
        offset = v.co - Vector((rx, 0, 0.039))
        a = math.atan2(offset.y, offset.x)
        ridge = 0.86 + 0.20 * math.sin(a * 3.0 + offset.z * 28.0) + 0.14 * math.cos(offset.x * 36.0)
        zval = offset.z * 0.68 * ridge
        if zval < -0.036:
            zval = -0.036
        v.co = Vector((rx, 0, 0.039)) + Vector((offset.x * ridge, offset.y * (1.06 - 0.14 * math.sin(i * 0.7)), zval))
    objs.append(new_mesh_obj("Comp_Rock_Mesh", bm, make_mat("C2_Rock", c_rock, 0.0, 0.92), "Rock", c_rock, smooth=False))

    return export_glb(objs, "tf_components_hq_v2.glb", {
        "note": "High-detail 5 electronic components spaced cleanly along X",
        "expectedHeightsStuds": {
            "Battery18650": 0.23,
            "ControllerIC": 0.105,
            "Capacitor": 0.36,
            "USBC": 0.155,
            "Rock": 0.275,
        },
        "asymmetricFeature": "Battery at -X, Rock at +X",
    })


# ---------------------------------------------------------
# 3. tf_keyboard_hq_v2.glb (75% Gasket CNC Keyboard + Knob + Sculpted Wireless Mouse)
# ---------------------------------------------------------
def build_keyboard_hq():
    clear_scene()
    c_chassis = (34, 40, 52)
    c_plate = (22, 26, 35)
    c_key_base = (44, 50, 64)
    c_key_mod = (28, 34, 46)
    c_key_acc = (40, 134, 232)
    c_knob = (206, 214, 226)
    c_glow = (56, 189, 248)
    c_mouse = (32, 36, 46)
    c_mbtn = (46, 52, 66)

    objs = []
    # Unit pitch u = 0.022m -> 15u width = 0.330m (+ bezel = 0.352m), 6 rows = 0.148m deep
    u = 0.022
    tilt = 0.11  # ~6.3 deg typing angle
    kx = -0.095  # Center keyboard left of center; mouse at +0.20m

    # CNC Aluminum Case (Bottom sloped frame + outer high-profile top bezel framing keys cleanly)
    bm = bmesh.new()
    # Solid lower tray slightly wedged
    add_box(bm, (0.354, 0.156, 0.016), (kx, 0, 0.008), bevel=0.0025, segs=1)
    # Tilted top bezel deck frame rails (Front lip, Back top wall, Left, Right)
    add_box(bm, (0.354, 0.011, 0.018), (kx, -0.072, 0.014), bevel=0.0018, rot_euler=(tilt, 0, 0))
    add_box(bm, (0.354, 0.011, 0.028), (kx, 0.073, 0.023), bevel=0.0018, rot_euler=(tilt, 0, 0))
    add_box(bm, (0.012, 0.156, 0.022), (kx - 0.171, 0.0, 0.018), bevel=0.0018, rot_euler=(tilt, 0, 0))
    add_box(bm, (0.012, 0.156, 0.022), (kx + 0.171, 0.0, 0.018), bevel=0.0018, rot_euler=(tilt, 0, 0))
    objs.append(new_mesh_obj("KB_Chassis", bm, make_mat("KB_Al", c_chassis, 0.80, 0.34), "Metal", c_chassis))

    # Matte Black Internal Switch Plate
    bm = bmesh.new()
    add_box(bm, (0.332, 0.136, 0.008), (kx, 0.0, 0.016), rot_euler=(tilt, 0, 0))
    objs.append(new_mesh_obj("KB_Plate", bm, make_mat("KB_Pl", c_plate, 0.25, 0.55), "SmoothPlastic", c_plate))

    # Cyan Gasket Accent Diffuser Bars on Left & Right side seams
    bm = bmesh.new()
    add_box(bm, (0.004, 0.112, 0.005), (kx - 0.176, 0.0, 0.014), rot_euler=(tilt, 0, 0))
    add_box(bm, (0.004, 0.112, 0.005), (kx + 0.176, 0.0, 0.014), rot_euler=(tilt, 0, 0))
    objs.append(new_mesh_obj("KB_SideLED", bm, make_mat("KB_Glow", c_glow, 0.0, 0.2, emission=c_glow), "Neon", c_glow))

    # Sculpted 75% Keycap Matrix (Row y positions back=+Y .. front=-Y)
    # 15u spans x from -7.5u to +7.5u around kx
    row_specs = [
        # Row 5 (F-row): Esc(acc), gap+F1..F4, F5..F8, F9..F12, PrtSc, KNOB at last 1u!
        (5, [
            (1.0, "acc"), (0.5, "gap"),
            (1.0, "base"), (1.0, "base"), (1.0, "base"), (1.0, "base"),
            (0.25, "gap"),
            (1.0, "mod"), (1.0, "mod"), (1.0, "mod"), (1.0, "mod"),
            (0.25, "gap"),
            (1.0, "base"), (1.0, "base"), (1.0, "base"), (1.0, "base"),
            (1.0, "mod"), (1.0, "knob"),
        ]),
        # Row 4 (Numbers + Bksp + Del)
        (4, [
            (1.0, "mod"),
            (1.0, "base"), (1.0, "base"), (1.0, "base"), (1.0, "base"), (1.0, "base"),
            (1.0, "base"), (1.0, "base"), (1.0, "base"), (1.0, "base"), (1.0, "base"),
            (1.0, "base"), (1.0, "base"),
            (2.0, "mod"), (1.0, "mod"),
        ]),
        # Row 3 (Tab + QWERTY + PgUp)
        (3, [
            (1.5, "mod"),
            (1.0, "base"), (1.0, "base"), (1.0, "base"), (1.0, "base"), (1.0, "base"),
            (1.0, "base"), (1.0, "base"), (1.0, "base"), (1.0, "base"), (1.0, "base"),
            (1.0, "base"), (1.0, "base"), (1.5, "mod"), (1.0, "mod"),
        ]),
        # Row 2 (Caps + ASDF + Enter + PgDn)
        (2, [
            (1.75, "mod"),
            (1.0, "base"), (1.0, "base"), (1.0, "base"), (1.0, "base"), (1.0, "base"),
            (1.0, "base"), (1.0, "base"), (1.0, "base"), (1.0, "base"), (1.0, "base"),
            (1.0, "base"),
            (2.25, "acc"), (1.0, "mod"),
        ]),
        # Row 1 (Shift + ZXCV + RShift + Up + End)
        (1, [
            (2.25, "mod"),
            (1.0, "base"), (1.0, "base"), (1.0, "base"), (1.0, "base"), (1.0, "base"),
            (1.0, "base"), (1.0, "base"), (1.0, "base"), (1.0, "base"), (1.0, "base"),
            (1.75, "mod"), (1.0, "acc"), (1.0, "mod"),
        ]),
        # Row 0 (Bottom Ctrl/Win/Alt + 6.25u Space + Fn/Ctrl + Left/Down/Right)
        (0, [
            (1.25, "mod"), (1.25, "mod"), (1.25, "mod"),
            (6.25, "acc"),
            (1.0, "mod"), (1.0, "mod"),
            (1.0, "acc"), (1.0, "acc"), (1.0, "acc"),
        ]),
    ]

    bm_base = bmesh.new()
    bm_mod = bmesh.new()
    bm_acc = bmesh.new()
    knob_pos = None

    gap = 0.0018
    for r_idx, cols in row_specs:
        # Row Y from back (+0.056) down to front (-0.054)
        ry = -0.054 + r_idx * u * 1.0
        rz = 0.025 + (ry + 0.054) * math.tan(tilt)
        cur_u = -7.5
        for width_u, kind in cols:
            key_cx = kx + (cur_u + width_u * 0.5) * u
            cur_u += width_u
            if kind == "gap":
                continue
            if kind == "knob":
                knob_pos = (key_cx, ry, rz + 0.002)
                continue
            kw = width_u * u - gap
            kd = u - gap
            target_bm = bm_base if kind == "base" else (bm_mod if kind == "mod" else bm_acc)
            add_keycap(target_bm, kw, kd, 0.011, (key_cx, ry, rz), tilt_rad=tilt)

    objs.append(new_mesh_obj("KB_Keys_Base", bm_base, make_mat("KB_KB", c_key_base, 0.0, 0.52), "Plastic", c_key_base))
    objs.append(new_mesh_obj("KB_Keys_Mods", bm_mod, make_mat("KB_KM", c_key_mod, 0.0, 0.50), "Plastic", c_key_mod))
    objs.append(new_mesh_obj("KB_Keys_Accent", bm_acc, make_mat("KB_KA", c_key_acc, 0.0, 0.42), "SmoothPlastic", c_key_acc))

    # CNC Knurled Rotary Volume Knob at top-right + Coiled rear USB cable plug
    bm = bmesh.new()
    if knob_pos:
        add_cyl(bm, 0.0095, 0.014, 22, knob_pos, rot_euler=(tilt, 0, 0), bevel_caps=0.0018)
        # Indicator notch / top collar
        add_cyl(bm, 0.0072, 0.0155, 16, knob_pos, rot_euler=(tilt, 0, 0))
    # Rear USB-C cable collar & braided strain relief peeking from back F-row edge
    add_cyl(bm, 0.006, 0.022, 12, (kx - 0.115, 0.086, 0.024), rot_euler=(math.pi * 0.5, 0, 0), bevel_caps=0.001)
    objs.append(new_mesh_obj("KB_RotaryKnob", bm, make_mat("KB_Metal", c_knob, 0.90, 0.24), "Metal", c_knob, smooth=True))

    # Sculpted Ergonomic Wireless Mouse right beside keyboard (mx = +0.165)
    mx = 0.165
    bm = bmesh.new()
    # Sculpted contoured shell out of deformed icosphere + base plate
    add_cyl(bm, 0.036, 0.010, 20, (mx, -0.004, 0.007), bevel_caps=0.002)
    ret = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.042, matrix=Matrix.Translation(Vector((mx, -0.002, 0.014))))
    for v in ret["verts"]:
        off = v.co - Vector((mx, -0.002, 0.014))
        # Elongate along Y (length ~118mm), slightly wider at rear (-Y), pinched waist, low flat underside
        sx = off.x * (0.76 - 0.10 * (off.y / 0.05))
        sy = off.y * 1.42
        sz = off.z * (0.72 if off.z > 0 else 0.25)
        if off.y > 0.015 and off.z > 0:
            sz *= 0.80  # Slope down cleanly over left/right buttons toward front (+Y)
        v.co = Vector((mx, -0.002, 0.014)) + Vector((sx, sy, max(-0.012, sz)))
    objs.append(new_mesh_obj("Mouse_Body", bm, make_mat("M_Body", c_mouse, 0.05, 0.44), "SmoothPlastic", c_mouse, smooth=True))

    # Mouse Left/Right Trigger Buttons & Side Thumb Buttons
    bm = bmesh.new()
    add_box(bm, (0.022, 0.044, 0.006), (mx - 0.014, 0.026, 0.027), bevel=0.0015, rot_euler=(-0.18, 0, 0))
    add_box(bm, (0.022, 0.044, 0.006), (mx + 0.014, 0.026, 0.027), bevel=0.0015, rot_euler=(-0.18, 0, 0))
    add_box(bm, (0.004, 0.018, 0.006), (mx - 0.032, 0.008, 0.018), bevel=0.001)
    add_box(bm, (0.004, 0.018, 0.006), (mx - 0.032, -0.014, 0.018), bevel=0.001)
    objs.append(new_mesh_obj("Mouse_Buttons", bm, make_mat("M_Btn", c_mbtn, 0.05, 0.40), "SmoothPlastic", c_mbtn))

    # Brushed Metal Scroll Wheel
    bm = bmesh.new()
    add_cyl(bm, 0.0095, 0.007, 16, (mx, 0.025, 0.029), rot_euler=(0, math.pi * 0.5, 0), bevel_caps=0.001)
    objs.append(new_mesh_obj("Mouse_Wheel", bm, make_mat("KB_Metal", c_knob, 0.90, 0.24), "Metal", c_knob, smooth=True))

    return export_glb(objs, "tf_keyboard_hq_v2.glb", {
        "expectedWidthStuds": 2.05,
        "asymmetricFeature": "Spacebar at -Y (front), Mouse at +X (right)",
    })


# ---------------------------------------------------------
# 4. tf_breaker_panel_hq_v2.glb (Industrial IP55 DIN Distribution Enclosure)
# ---------------------------------------------------------
def build_breaker_panel_hq():
    clear_scene()
    c_steel = (158, 168, 180)
    c_trim = (36, 42, 52)
    c_din = (196, 206, 218)
    c_mcb = (236, 240, 246)
    c_red = (212, 46, 46)
    c_amber = (242, 188, 34)
    c_blue_sw = (42, 118, 224)
    c_copper = (206, 126, 62)
    c_wire_blue = (36, 108, 208)
    c_wire_brown = (182, 92, 36)
    c_wire_pe = (92, 182, 56)

    objs = []

    # Outer IP55 Welded Steel Box (width 0.56m, height 0.72m, depth 0.20m; back wall at +Y=+0.10, front faces -Y!)
    bm = bmesh.new()
    # Main back cabinet box
    add_box(bm, (0.560, 0.145, 0.720), (0, 0.028, 0), bevel=0.008, segs=1)
    # Recessed door bezel walls around interior DIN pit
    add_box(bm, (0.560, 0.048, 0.056), (0, -0.068, 0.332), bevel=0.005)    # Top frame beam
    add_box(bm, (0.560, 0.048, 0.056), (0, -0.068, -0.332), bevel=0.005)   # Bottom frame beam
    add_box(bm, (0.052, 0.048, 0.720), (-0.254, -0.068, 0), bevel=0.005)   # Left frame beam
    add_box(bm, (0.052, 0.048, 0.720), (0.254, -0.068, 0), bevel=0.005)    # Right frame beam
    # Top & Bottom Gland Conduit Entry Collars + Left Steel Door Hinges
    for gx in (-0.16, -0.06, 0.06, 0.16):
        add_cyl(bm, 0.022, 0.032, 14, (gx, 0.03, 0.372), bevel_caps=0.002)
        add_cyl(bm, 0.022, 0.032, 14, (gx, 0.03, -0.372), bevel_caps=0.002)
    for hz in (-0.22, 0.0, 0.22):
        add_cyl(bm, 0.014, 0.046, 12, (-0.285, -0.055, hz), bevel_caps=0.002)
    objs.append(new_mesh_obj("Breaker_Enclosure", bm, make_mat("BP_Steel", c_steel, 0.55, 0.40), "Metal", c_steel))

    # Dark Backplate, Slotted Trunking Ducts & Meter LCD Housing Frame (upper-right bay: x=+0.08..+0.21, z=+0.15..+0.27)
    bm = bmesh.new()
    add_box(bm, (0.456, 0.020, 0.608), (0, -0.042, 0))
    # Horizontal slotted wiring cable ducts (above/between/below DIN rows)
    for dz in (0.115, -0.065, -0.255):
        add_box(bm, (0.440, 0.044, 0.036), (0, -0.062, dz), bevel=0.002)
    # Recessed Digital kW Meter Bezel Bay (upper-right: +0.095, -0.072, +0.205)
    add_box(bm, (0.215, 0.046, 0.132), (0.105, -0.072, 0.210), bevel=0.004)
    # Right side quarter-turn cabinet latch
    add_cyl(bm, 0.018, 0.026, 14, (0.256, -0.094, 0.0), rot_euler=(math.pi * 0.5, 0, 0))
    objs.append(new_mesh_obj("Breaker_FrameTrim", bm, make_mat("BP_Trim", c_trim, 0.25, 0.55), "SmoothPlastic", c_trim))

    # Galvanized 35mm DIN Rails + Terminal Screw Blocks
    bm = bmesh.new()
    for rz in (0.025, -0.160):
        add_box(bm, (0.432, 0.012, 0.036), (0, -0.056, rz))
        add_box(bm, (0.432, 0.014, 0.010), (0, -0.062, rz + 0.014))
        add_box(bm, (0.432, 0.014, 0.010), (0, -0.062, rz - 0.014))
    # Top/Bottom Screw Terminal Blocks (8 screws)
    for tx in (-0.18, -0.14, -0.10, -0.06):
        add_box(bm, (0.024, 0.028, 0.024), (tx, -0.066, 0.265), bevel=0.001)
    objs.append(new_mesh_obj("Breaker_DINRail", bm, make_mat("BP_DIN", c_din, 0.85, 0.28), "Metal", c_din))

    # Main Isolator Switch (Top-Left: -0.145, +0.210): Yellow safety escutcheon + Red Rotary Handle
    bm = bmesh.new()
    add_box(bm, (0.118, 0.028, 0.118), (-0.145, -0.076, 0.210), bevel=0.004)
    # Hazard warning triangle badge below meter bay
    add_box(bm, (0.064, 0.008, 0.056), (0.195, -0.092, 0.332), bevel=0.002)
    objs.append(new_mesh_obj("Breaker_HazardAmber", bm, make_mat("BP_Amb", c_amber, 0.05, 0.35), "Plastic", c_amber))

    bm = bmesh.new()
    # Heavy Red Rotary Main Isolator Handle + Center Knob
    add_cyl(bm, 0.026, 0.024, 16, (-0.145, -0.095, 0.210), rot_euler=(math.pi * 0.5, 0, 0), bevel_caps=0.003)
    add_box(bm, (0.078, 0.022, 0.024), (-0.132, -0.104, 0.210), bevel=0.003, rot_euler=(0, 0.28, 0))
    objs.append(new_mesh_obj("Breaker_MainIsolator", bm, make_mat("BP_Red", c_red, 0.05, 0.32), "SmoothPlastic", c_red))

    # 8 Modular Polyamide DIN Breakers (4 on Top DIN rail + 4 on Bottom DIN rail)
    bm_mcb = bmesh.new()
    bm_tog = bmesh.new()
    bm_mcb_acc = bmesh.new()
    mcb_xs = (-0.150, -0.088, -0.026, 0.036, 0.098, 0.160)
    for row_z in (0.025, -0.160):
        for idx_m, mx in enumerate(mcb_xs):
            # MCB sculpted step-profile housing (deep body + stepped front escutcheon)
            add_box(bm_mcb, (0.052, 0.044, 0.104), (mx, -0.078, row_z), bevel=0.003)
            add_box(bm_mcb, (0.050, 0.026, 0.062), (mx, -0.102, row_z), bevel=0.002)
            # Toggle handle (first breaker each row = blue RCBO/main; rest = dark toggle)
            if idx_m == 0:
                add_box(bm_mcb_acc, (0.034, 0.026, 0.014), (mx, -0.120, row_z - 0.008), bevel=0.002, rot_euler=(-0.35, 0, 0))
            else:
                add_box(bm_tog, (0.034, 0.026, 0.014), (mx, -0.120, row_z + 0.008), bevel=0.002, rot_euler=(0.35, 0, 0))
    objs.append(new_mesh_obj("Breaker_MCB_Bodies", bm_mcb, make_mat("BP_MCB", c_mcb, 0.0, 0.42), "SmoothPlastic", c_mcb))
    objs.append(new_mesh_obj("Breaker_MCB_Toggles", bm_tog, make_mat("BP_Tog", c_trim, 0.0, 0.45), "Plastic", c_trim))
    objs.append(new_mesh_obj("Breaker_MCB_Blue", bm_mcb_acc, make_mat("BP_Blue", c_blue_sw, 0.0, 0.38), "Plastic", c_blue_sw))

    # Laminated Copper Distribution Busbar Combs + Solid Copper Ground Bar
    bm = bmesh.new()
    add_box(bm, (0.372, 0.009, 0.016), (0.005, -0.078, 0.078))
    add_box(bm, (0.372, 0.009, 0.016), (0.005, -0.078, -0.108))
    add_box(bm, (0.320, 0.018, 0.020), (0.04, -0.068, -0.295))  # Bottom PE/Ground copper bar
    for bx in mcb_xs:
        add_box(bm, (0.008, 0.016, 0.020), (bx, -0.075, 0.070))
        add_box(bm, (0.008, 0.016, 0.020), (bx, -0.075, -0.116))
    objs.append(new_mesh_obj("Breaker_CopperBusbar", bm, make_mat("BP_Cu", c_copper, 0.92, 0.24), "Metal", c_copper))

    # Swept Insulated Power Cables inside Panel (Brown Phase, Blue Neutral, Green/Yellow PE)
    bm_l = bmesh.new()
    add_curved_tube(bm_l, [(-0.145, -0.062, 0.155), (-0.185, -0.078, 0.115), (-0.185, -0.082, 0.078), (-0.150, -0.080, 0.075)], 0.0075, 8)
    add_curved_tube(bm_l, [(-0.150, -0.082, -0.025), (-0.195, -0.085, -0.065), (-0.195, -0.085, -0.110), (-0.150, -0.080, -0.108)], 0.0075, 8)
    objs.append(new_mesh_obj("Breaker_Wires_Live", bm_l, make_mat("BP_WL", c_wire_brown, 0.0, 0.50), "Plastic", c_wire_brown, smooth=True))

    bm_n = bmesh.new()
    add_curved_tube(bm_n, [(-0.100, -0.066, 0.265), (-0.060, -0.078, 0.145), (-0.060, -0.082, 0.115), (0.160, -0.078, 0.085)], 0.0065, 8)
    objs.append(new_mesh_obj("Breaker_Wires_Neutral", bm_n, make_mat("BP_WN", c_wire_blue, 0.0, 0.50), "Plastic", c_wire_blue, smooth=True))

    bm_p = bmesh.new()
    add_curved_tube(bm_p, [(-0.180, -0.066, 0.265), (-0.215, -0.072, 0.100), (-0.215, -0.074, -0.240), (-0.100, -0.068, -0.295)], 0.0065, 8)
    objs.append(new_mesh_obj("Breaker_Wires_Ground", bm_p, make_mat("BP_WP", c_wire_pe, 0.0, 0.50), "Plastic", c_wire_pe, smooth=True))

    return export_glb(objs, "tf_breaker_panel_hq_v2.glb", {
        "expectedHeightStuds": 2.65,
        "asymmetricFeature": "Main Isolator top-left (-X,+Z in Blender); Meter LCD bay top-right (+X,+Z); Front faces -Y",
    })


def main():
    manifest = {
        "pcb_hq_v2": build_pcb_hq(),
        "components_hq_v2": build_components_hq(),
        "keyboard_hq_v2": build_keyboard_hq(),
        "breaker_panel_hq_v2": build_breaker_panel_hq(),
    }
    mpath = os.path.join(OUT_DIR, "manifest_hq_v2.json")
    with open(mpath, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print("=== HQ V2 MODELS EXPORTED ===")
    for k, v in manifest.items():
        print(f"  {k}: {v['meshCount']} meshes, {v['totalTriangles']} tris, size={v['sizeMeters']}")


if __name__ == "__main__":
    main()
