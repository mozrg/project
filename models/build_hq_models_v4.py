import bpy
import bmesh
import math
import json
import os
from mathutils import Vector, Matrix, Euler

TEX_V4 = r"C:\Users\Miver\OneDrive\Документы\GitHub\project\models\textures_v4"
TEX_V3 = r"C:\Users\Miver\OneDrive\Документы\GitHub\project\models\textures_v3"
OUT_DIR = r"C:\Users\Miver\OneDrive\Документы\GitHub\project\models"
RENDER_DIR = r"C:\Users\Miver\OneDrive\Документы\GitHub\project\models\renders_v4"
UI_DIR = r"C:\Users\Miver\OneDrive\Документы\GitHub\project\models\ui_assets"
os.makedirs(RENDER_DIR, exist_ok=True)
os.makedirs(UI_DIR, exist_ok=True)
TRI_LIMIT = 15000


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def srgb_to_linear(c):
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def make_flat_mat(name, srgb, metallic=0.0, roughness=0.45, emission=None):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = [srgb_to_linear(v / 255.0) for v in srgb] + [1.0]
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = [srgb_to_linear(v / 255.0) for v in emission] + [1.0]
        bsdf.inputs["Emission Strength"].default_value = 0.85
    return mat


def find_tex(filename):
    p4 = os.path.join(TEX_V4, filename)
    if os.path.exists(p4):
        return p4
    p3 = os.path.join(TEX_V3, filename)
    if os.path.exists(p3):
        return p3
    return None


def make_pbr_mat(name, tex_prefix):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = nodes.get("Principled BSDF")

    albedo_p = find_tex(f"{tex_prefix}_albedo.png")
    if albedo_p:
        img = bpy.data.images.load(albedo_p, check_existing=True)
        img.colorspace_settings.name = "sRGB"
        img.pack()
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = img
        tex.location = (-460, 240)
        links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

    orm_p = find_tex(f"{tex_prefix}_orm.png")
    if orm_p:
        img_orm = bpy.data.images.load(orm_p, check_existing=True)
        img_orm.colorspace_settings.name = "Non-Color"
        img_orm.pack()
        tex_orm = nodes.new("ShaderNodeTexImage")
        tex_orm.image = img_orm
        tex_orm.location = (-640, -120)
        sep = nodes.new("ShaderNodeSeparateColor")
        sep.location = (-280, -120)
        links.new(tex_orm.outputs["Color"], sep.inputs["Color"])
        links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
        links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])

    return mat


def ensure_uv_layer(bm):
    uv = bm.loops.layers.uv.active
    if uv is None:
        uv = bm.loops.layers.uv.new("UVMap")
    return uv


def clean_bmesh(bm):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    ngons = [f for f in bm.faces if len(f.verts) > 4]
    if ngons:
        bmesh.ops.triangulate(bm, faces=ngons)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def new_mesh_obj(name, bm, mat, roblox_mat="SmoothPlastic", smooth=False):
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
    return obj


def add_box_uv(bm, size, center=(0, 0, 0), bevel=0.0, segs=1, rot_euler=None, matrix=None, uv_rect=(0.0, 0.0, 1.0, 1.0)):
    sx, sy, sz = size
    mat = matrix if matrix is not None else Matrix.Translation(Vector(center))
    if matrix is None and rot_euler:
        mat = mat @ Euler(rot_euler).to_matrix().to_4x4()
    mat = mat @ Matrix.Diagonal((sx, sy, sz, 1.0))
    prev_faces = set(bm.faces)
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=mat)
    verts = ret["verts"]
    if bevel > 0:
        edges = list({e for v in verts for e in v.link_edges})
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=segs, affect='EDGES', clamp_overlap=True)
    new_faces = [f for f in bm.faces if f not in prev_faces]
    uv = ensure_uv_layer(bm)
    u0, v0, u1, v1 = uv_rect
    inv_mat = mat.inverted()
    for f in new_faces:
        for l in f.loops:
            lc = inv_mat @ l.vert.co
            tx = max(0.0, min(1.0, lc.x + 0.5))
            ty = max(0.0, min(1.0, lc.y + 0.5))
            l[uv].uv = (u0 + tx * (u1 - u0), v0 + ty * (v1 - v0))
    return new_faces


def add_cyl(bm, radius, depth, segs=20, center=(0, 0, 0), rot_euler=None, matrix=None, bevel_caps=0.0, r2=None, uv_rect=None):
    mat = matrix if matrix is not None else Matrix.Translation(Vector(center))
    if matrix is None and rot_euler:
        mat = mat @ Euler(rot_euler).to_matrix().to_4x4()
    ret = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=True, segments=segs,
        radius1=radius, radius2=r2 if r2 is not None else radius, depth=depth, matrix=mat,
    )
    verts = ret["verts"]
    if bevel_caps > 0:
        cap_edges = [
            e for v in verts for e in v.link_edges
            if len(e.link_faces) == 2 and abs(e.link_faces[0].normal.dot(e.link_faces[1].normal)) < 0.4
        ]
        if cap_edges:
            bmesh.ops.bevel(bm, geom=list(set(cap_edges)), offset=bevel_caps, segments=1, affect='EDGES', clamp_overlap=True)
    if uv_rect is not None:
        uv = ensure_uv_layer(bm)
        u0, v0, u1, v1 = uv_rect
        uc, vc = (u0 + u1) * 0.5, (v0 + v1) * 0.5
        vset = set(verts)
        for f in bm.faces:
            if any(v in vset for v in f.verts):
                for l in f.loops:
                    l[uv].uv = (uc, vc)
    return verts


def add_curved_tube(bm, points, radius, segs=10, uv_pt=(0.5, 0.5)):
    if len(points) < 2:
        return
    uv = ensure_uv_layer(bm)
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
            ring.append(bm.verts.new(p + (side * math.cos(a) + up * math.sin(a)) * radius))
        rings.append(ring)
    created_faces = []
    for i in range(len(rings) - 1):
        for k in range(segs):
            nk = (k + 1) % segs
            created_faces.append(bm.faces.new((rings[i][k], rings[i][nk], rings[i + 1][nk], rings[i + 1][k])))
    created_faces.append(bm.faces.new(list(reversed(rings[0]))))
    created_faces.append(bm.faces.new(rings[-1]))
    for f in created_faces:
        for l in f.loops:
            l[uv].uv = uv_pt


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
            mins.x, mins.y, mins.z = min(mins.x, wv.x), min(mins.y, wv.y), min(mins.z, wv.z)
            maxs.x, maxs.y, maxs.z = max(maxs.x, wv.x), max(maxs.y, wv.y), max(maxs.z, wv.z)
        meshes.append({"name": o.name, "triangles": tris, "robloxMaterial": o.get("roblox_material", "SmoothPlastic")})
    size = maxs - mins
    return {
        "sizeMeters": [round(size.x, 4), round(size.y, 4), round(size.z, 4)],
        "meshCount": len(meshes),
        "totalTriangles": sum(m["triangles"] for m in meshes),
        "meshes": meshes,
    }


def export_glb(objs, filename, extra):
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
        export_image_format='AUTO',
        export_yup=True,
    )
    info = measure_objects(objs)
    info["file"] = out_path
    info.update(extra)
    return info


# ---------------------------------------------------------
# 1. KEYBOARD & MOUSE v4 (True Unified Tilt Plane + Sculpted 2-Trigger Mouse)
# ---------------------------------------------------------
def add_keycap_v4(bm, w, d, h, dish_depth, xform_mat, uv_rect_top, uv_edge_col):
    hw, hd = w * 0.5, d * 0.5
    tw, td = hw * 0.78, hd * 0.76
    iw, id_ = tw * 0.88, td * 0.86
    z0, z1, z2 = 0.0, h, h - dish_depth

    pts = [
        (-hw, -hd, z0), (hw, -hd, z0), (hw, hd, z0), (-hw, hd, z0),
        (-tw, -td, z1), (tw, -td, z1), (tw, td, z1), (-tw, td, z1),
        (-iw, -id_, z2), (iw, -id_, z2), (iw, id_, z2), (-iw, id_, z2),
    ]
    vs = [bm.verts.new(xform_mat @ Vector(p)) for p in pts]
    uv = ensure_uv_layer(bm)

    side_faces = [
        bm.faces.new((vs[3], vs[2], vs[1], vs[0])),
        bm.faces.new((vs[0], vs[1], vs[5], vs[4])),
        bm.faces.new((vs[1], vs[2], vs[6], vs[5])),
        bm.faces.new((vs[2], vs[3], vs[7], vs[6])),
        bm.faces.new((vs[3], vs[0], vs[4], vs[7])),
        bm.faces.new((vs[4], vs[5], vs[9], vs[8])),
        bm.faces.new((vs[5], vs[6], vs[10], vs[9])),
        bm.faces.new((vs[6], vs[7], vs[11], vs[10])),
        bm.faces.new((vs[7], vs[4], vs[8], vs[11])),
    ]
    for f in side_faces:
        for l in f.loops:
            l[uv].uv = uv_edge_col

    u0, v0, u1, v1 = uv_rect_top
    top_f = bm.faces.new((vs[8], vs[9], vs[10], vs[11]))
    top_f.loops[0][uv].uv = (u0, v0)
    top_f.loops[1][uv].uv = (u1, v0)
    top_f.loops[2][uv].uv = (u1, v1)
    top_f.loops[3][uv].uv = (u0, v1)


def build_keyboard_v4():
    clear_scene()
    m_kb = make_pbr_mat("Mat_KB_v4", "kb_v4")
    m_knob = make_flat_mat("Mat_Knob_v4", (206, 214, 226), 0.92, 0.22)
    m_glow = make_flat_mat("Mat_KB_Glow_v4", (56, 189, 248), 0.0, 0.2, emission=(56, 189, 248))

    objs = []
    u = 0.01905
    gap = 0.0014
    kx = -0.105
    tilt = 0.113  # 6.5 degree authentic mechanical typing angle

    # Unified Keyboard Coordinate System rotated smoothly around bottom-front lip
    M_kb = Matrix.Translation(Vector((kx, 0.0, 0.014))) @ Euler((tilt, 0.0, 0.0)).to_matrix().to_4x4()

    # UVs in kb_v4
    uv_alu = (0.77, 0.69, 0.98, 0.98)
    uv_plate = (0.77, 0.51, 0.98, 0.65)
    uv_mouse = (0.77, 0.03, 0.98, 0.46)

    # 1. CNC Aluminum Chassis enclosing key grid cleanly (~11mm margin on all sides -> zero key clipping!)
    bm = bmesh.new()
    # Bottom wedge foot / base plate resting flat on desk (y in [-0.072..+0.074])
    add_box_uv(bm, (0.332, 0.146, 0.007), (kx, 0.002, 0.0035), bevel=0.0015, uv_rect=uv_alu)
    # Tilted aluminum tray + 4 clean chamfered outer walls wrapping the key well
    add_box_uv(bm, (0.332, 0.148, 0.012), matrix=M_kb @ Matrix.Translation((0.0, 0.002, -0.005)), bevel=0.0022, uv_rect=uv_alu)
    # Front/Back/Left/Right CNC frame walls
    add_box_uv(bm, (0.332, 0.011, 0.019), matrix=M_kb @ Matrix.Translation((0.0, -0.066, 0.005)), bevel=0.0018, uv_rect=uv_alu)
    add_box_uv(bm, (0.332, 0.011, 0.020), matrix=M_kb @ Matrix.Translation((0.0, 0.070, 0.0055)), bevel=0.0018, uv_rect=uv_alu)
    add_box_uv(bm, (0.011, 0.148, 0.0195), matrix=M_kb @ Matrix.Translation((-0.1605, 0.002, 0.0052)), bevel=0.0018, uv_rect=uv_alu)
    add_box_uv(bm, (0.011, 0.148, 0.0195), matrix=M_kb @ Matrix.Translation((0.1605, 0.002, 0.0052)), bevel=0.0018, uv_rect=uv_alu)
    objs.append(new_mesh_obj("KB_Chassis", bm, m_kb, "Metal"))

    # Recessed Matte Charcoal Switch Plate inside frame
    bm = bmesh.new()
    add_box_uv(bm, (0.310, 0.126, 0.004), matrix=M_kb @ Matrix.Translation((0.0, 0.002, 0.0025)), uv_rect=uv_plate)
    objs.append(new_mesh_obj("KB_SwitchPlate", bm, m_kb, "SmoothPlastic"))

    # Side subtle LED light bar accents
    bm = bmesh.new()
    add_box_uv(bm, (0.003, 0.095, 0.004), matrix=M_kb @ Matrix.Translation((-0.1665, 0.002, 0.003)))
    add_box_uv(bm, (0.003, 0.095, 0.004), matrix=M_kb @ Matrix.Translation((0.1665, 0.002, 0.003)))
    objs.append(new_mesh_obj("KB_SideLED", bm, m_glow, "Neon"))

    # Exact 16.0u ANSI 75% Keycap Layout matching generate_textures_v4.py
    ROWS = [
        (0,  2.5 * u + 0.0045, 0.0110, 0.0014, [
            (1.0, "acc"), (0.25, "gap"),
            (1.0, "lt"), (1.0, "lt"), (1.0, "lt"), (1.0, "lt"), (0.25, "gap"),
            (1.0, "dk"), (1.0, "dk"), (1.0, "dk"), (1.0, "dk"), (0.25, "gap"),
            (1.0, "lt"), (1.0, "lt"), (1.0, "lt"), (1.0, "lt"), (0.25, "gap"),
            (1.0, "knob")]),
        (1,  1.5 * u,          0.0108, 0.0014, [(1.0, "dk")] + [(1.0, "lt")] * 12 + [(2.0, "dk"), (1.0, "dk")]),
        (2,  0.5 * u,          0.0094, 0.0014, [(1.5, "dk")] + [(1.0, "lt")] * 12 + [(1.5, "dk"), (1.0, "dk")]),
        (3, -0.5 * u,          0.0086, 0.0014, [(1.75, "dk")] + [(1.0, "lt")] * 11 + [(2.25, "acc2"), (1.0, "dk")]),
        (4, -1.5 * u,          0.0092, 0.0013, [(2.25, "dk")] + [(1.0, "lt")] * 10 + [(1.75, "dk"), (1.0, "acc2"), (1.0, "dk")]),
        (5, -2.5 * u,          0.0098, 0.0005, [(1.25, "dk"), (1.25, "dk"), (1.25, "dk"), (6.25, "dk"), (1.0, "dk"), (1.0, "dk"), (1.0, "dk"), (1.0, "acc2"), (1.0, "acc2"), (1.0, "acc2")]),
    ]

    bm_keys = bmesh.new()
    knob_local = None
    U_PX, ROW_H, W, H = 96.0, 168.0, 2048.0, 1024.0

    for r_tex, ly, kh, dish, cols in ROWS:
        cur_u = -8.0
        tex_u = 0.0
        for wu, kind in cols:
            key_lx = (cur_u + wu * 0.5) * u
            cur_u += wu
            px0 = tex_u * U_PX + 15.0
            px1 = (tex_u + wu) * U_PX - 15.0
            sx_edge = tex_u * U_PX + 7.0
            tex_u += wu
            if kind == "gap":
                continue
            if kind == "knob":
                knob_local = (key_lx, ly, 0.0095)
                continue
            py_top = r_tex * ROW_H + 17.0
            py_bot = (r_tex + 1) * ROW_H - 17.0
            uv_top = (px0 / W, 1.0 - py_bot / H, px1 / W, 1.0 - py_top / H)
            edge_uv = (sx_edge / W, 1.0 - (r_tex * ROW_H + 9.0) / H)
            kf = M_kb @ Matrix.Translation((key_lx, ly, 0.0045))
            add_keycap_v4(bm_keys, wu * u - gap, u - gap, kh, dish, kf, uv_top, edge_uv)

    objs.append(new_mesh_obj("KB_Keys_Printed", bm_keys, m_kb, "Plastic"))

    bm = bmesh.new()
    if knob_local:
        add_cyl(bm, 0.0085, 0.011, 24, matrix=M_kb @ Matrix.Translation(knob_local), bevel_caps=0.0014)
        add_cyl(bm, 0.0068, 0.0125, 16, matrix=M_kb @ Matrix.Translation(knob_local))
    # Back wireless dongle/USB-C connector nub on rear housing wall
    add_cyl(bm, 0.005, 0.016, 12, matrix=M_kb @ Matrix.Translation((-0.115, 0.078, 0.006)) @ Euler((math.pi * 0.5, 0, 0)).to_matrix().to_4x4())
    objs.append(new_mesh_obj("KB_RotaryKnob", bm, m_knob, "Metal", smooth=True))

    # 2. Lofted Ergonomic Sculpted Mouse (mx = +0.165 -> 10.4cm gap right of bezel!)
    mx = 0.165
    bm = bmesh.new()
    uv = ensure_uv_layer(bm)
    # 7 axial cross-sections along Y [-0.060 .. +0.056], each 14-point ergonomic rounded profile
    sections = [
        (-0.058, 0.018, 0.008, 0.004, 1.00),
        (-0.042, 0.029, 0.025, 0.006, 1.03),
        (-0.018, 0.032, 0.038, 0.010, 1.06),  # high palm crown (slightly higher left -X)
        ( 0.005, 0.029, 0.034, 0.009, 1.04),  # pinched ergonomic waist
        ( 0.025, 0.030, 0.023, 0.007, 1.02),  # start of separated LMB / RMB triggers
        ( 0.044, 0.027, 0.015, 0.005, 1.00),
        ( 0.056, 0.017, 0.008, 0.003, 1.00),
    ]
    n_prof = 16
    m_rings = []
    for y_pos, half_w, top_h, base_z, asym in sections:
        ring = []
        for k in range(n_prof):
            ang = (2.0 * math.pi * k) / n_prof
            ux = math.cos(ang)
            uz = math.sin(ang)
            px = mx + ux * half_w
            if uz >= 0:
                h_bias = asym if ux < 0 else (2.0 - asym)
                pz = 0.002 + (uz ** 0.72) * top_h * h_bias
                # Carve central wheel/trigger seam trench along front top (y > 0.006)
                if y_pos > 0.006 and abs(ux) < 0.24:
                    pz -= 0.0055 * (1.0 - abs(ux) / 0.24)
            else:
                pz = 0.002 + uz * base_z * 0.15
            ring.append(bm.verts.new((px, y_pos, pz)))
        m_rings.append(ring)

    m_faces = []
    for i in range(len(m_rings) - 1):
        for k in range(n_prof):
            nk = (k + 1) % n_prof
            m_faces.append(bm.faces.new((m_rings[i][k], m_rings[i][nk], m_rings[i + 1][nk], m_rings[i + 1][k])))
    m_faces.append(bm.faces.new(list(reversed(m_rings[0]))))
    m_faces.append(bm.faces.new(m_rings[-1]))
    for f in m_faces:
        for l in f.loops:
            lx = (l.vert.co.x - (mx - 0.034)) / 0.068
            ly = (l.vert.co.y + 0.060) / 0.120
            l[uv].uv = (0.76 + max(0.02, min(0.22, lx * 0.22)), 0.03 + max(0.02, min(0.42, ly * 0.42)))

    # Dual subtle side thumb buttons (-X waist)
    add_box_uv(bm, (0.004, 0.015, 0.005), (mx - 0.0295, 0.006, 0.016), bevel=0.001, uv_rect=uv_alu)
    add_box_uv(bm, (0.004, 0.015, 0.005), (mx - 0.0295, -0.013, 0.016), bevel=0.001, uv_rect=uv_alu)
    objs.append(new_mesh_obj("Mouse_Body", bm, m_kb, "SmoothPlastic", smooth=True))

    bm = bmesh.new()
    add_cyl(bm, 0.0085, 0.0060, 18, (mx, 0.030, 0.0235), rot_euler=(0, math.pi * 0.5, 0), bevel_caps=0.001)
    objs.append(new_mesh_obj("Mouse_Wheel", bm, m_knob, "Metal", smooth=True))

    return objs


# ---------------------------------------------------------
# 2. ALL 3 PCBs v4 (pcb_pb_v4 @ -1.0, pcb_amp_v4 @ 0.0, pcb_ups_v4 @ +1.0)
# ---------------------------------------------------------
def make_pcb_plate(bm, ox, uv):
    add_box_uv(bm, (0.640, 0.400, 0.020), (ox, 0, 0.011), bevel=0.0018, segs=1)
    clean_bmesh(bm)
    for f in bm.faces:
        if abs(f.normal.z) > 0.55:
            for l in f.loops:
                co = l.vert.co
                l[uv].uv = ((co.x - ox + 0.320) / 0.640, (co.y + 0.200) / 0.400)
        else:
            for l in f.loops:
                l[uv].uv = (0.004, 0.996)


def build_pcbs_v4():
    clear_scene()
    m_pb = make_pbr_mat("Mat_PCB_PB_v4", "pcb_pb_v4")
    m_amp = make_pbr_mat("Mat_PCB_Amp_v4", "pcb_amp_v4")
    m_ups = make_pbr_mat("Mat_PCB_UPS_v4", "pcb_ups_v4")
    m_fer = make_flat_mat("Mat_Fer", (36, 40, 48), 0.15, 0.42)
    m_tin = make_flat_mat("Mat_Tin", (206, 214, 226), 0.92, 0.20)
    m_cer = make_flat_mat("Mat_Cer", (184, 148, 96), 0.05, 0.35)
    m_grn = make_flat_mat("Mat_TermGrn", (22, 140, 72), 0.0, 0.45)
    m_led = make_flat_mat("Mat_LedG", (74, 238, 152), 0.0, 0.22, emission=(74, 238, 152))
    m_ledb = make_flat_mat("Mat_LedB", (56, 189, 248), 0.0, 0.22, emission=(56, 189, 248))

    objs = []

    # 1) Powerbank20k PCB (ox = -1.0)
    ox = -1.0
    bm = bmesh.new()
    make_pcb_plate(bm, ox, ensure_uv_layer(bm))
    objs.append(new_mesh_obj("PCB_PB_Board", bm, m_pb, "SmoothPlastic"))

    bm = bmesh.new()
    add_box_uv(bm, (0.062, 0.062, 0.026), (ox + 0.160, 0.128, 0.036), bevel=0.004)
    add_box_uv(bm, (0.034, 0.024, 0.012), (ox + 0.255, -0.145, 0.0285), bevel=0.002)
    for rx, ry in ((0.180, -0.022), (0.180, -0.038), (-0.015, -0.155)):
        add_box_uv(bm, (0.016, 0.009, 0.008), (ox + rx, ry, 0.0265))
    objs.append(new_mesh_obj("PCB_PB_SMDs", bm, m_fer, "SmoothPlastic"))

    bm = bmesh.new()
    add_cyl(bm, 0.0085, 0.011, 14, (ox + 0.255, -0.145, 0.0385))
    for rx, ry in ((0.180, -0.022), (0.180, -0.038), (-0.015, -0.155), (0.040, -0.155), (0.068, -0.155)):
        add_box_uv(bm, (0.0045, 0.010, 0.0085), (ox + rx - 0.0095, ry, 0.0268))
        add_box_uv(bm, (0.0045, 0.010, 0.0085), (ox + rx + 0.0095, ry, 0.0268))
    objs.append(new_mesh_obj("PCB_PB_Fillets", bm, m_tin, "Metal"))

    bm = bmesh.new()
    for cx, cy in ((0.040, -0.155), (0.068, -0.155)):
        add_box_uv(bm, (0.014, 0.009, 0.0085), (ox + cx, cy, 0.0265), bevel=0.001)
    objs.append(new_mesh_obj("PCB_PB_Caps", bm, m_cer, "SmoothPlastic"))

    bm = bmesh.new()
    for lx in (0.085, 0.115, 0.145, 0.175):
        add_box_uv(bm, (0.011, 0.007, 0.006), (ox + lx, -0.168, 0.0255))
    objs.append(new_mesh_obj("PCB_PB_LEDs", bm, m_led, "Glass"))

    # 2) AudioAmpHiFi Cobalt Blue PCB (ox = 0.0)
    ox = 0.0
    bm = bmesh.new()
    make_pcb_plate(bm, ox, ensure_uv_layer(bm))
    objs.append(new_mesh_obj("PCB_Amp_Board", bm, m_amp, "SmoothPlastic"))

    bm = bmesh.new()
    # Green 2-pole screw speaker terminal block at upper-right (x=+0.24, y=+0.13)
    add_box_uv(bm, (0.056, 0.042, 0.036), (ox + 0.240, 0.130, 0.040), bevel=0.002)
    objs.append(new_mesh_obj("PCB_Amp_TermBlock", bm, m_grn, "Plastic"))

    bm = bmesh.new()
    # Two shiny slotted screws inside terminal block + ceramic op-amp SOIC pins
    add_cyl(bm, 0.009, 0.006, 12, (ox + 0.226, 0.130, 0.060))
    add_cyl(bm, 0.009, 0.006, 12, (ox + 0.254, 0.130, 0.060))
    for py in (-0.012, -0.004, 0.004, 0.012):
        add_box_uv(bm, (0.030, 0.0035, 0.004), (ox - 0.060, -0.145 + py, 0.0245))
    objs.append(new_mesh_obj("PCB_Amp_Pins", bm, m_tin, "Metal"))

    bm = bmesh.new()
    add_box_uv(bm, (0.020, 0.032, 0.012), (ox - 0.060, -0.145, 0.0285), bevel=0.002)
    objs.append(new_mesh_obj("PCB_Amp_OpAmp", bm, m_fer, "SmoothPlastic"))

    bm = bmesh.new()
    add_box_uv(bm, (0.014, 0.009, 0.007), (ox + 0.255, -0.155, 0.026))
    objs.append(new_mesh_obj("PCB_Amp_LED", bm, m_ledb, "Glass"))

    # 3) MiniUPS12V Stealth Black PCB (ox = +1.0)
    ox = 1.0
    bm = bmesh.new()
    make_pcb_plate(bm, ox, ensure_uv_layer(bm))
    objs.append(new_mesh_obj("PCB_UPS_Board", bm, m_ups, "SmoothPlastic"))

    bm = bmesh.new()
    # 12V DC Barrel Jack at bottom right (+0.260, -0.130) + Schottky diode (+0.140, +0.135)
    add_box_uv(bm, (0.062, 0.044, 0.036), (ox + 0.260, -0.130, 0.040), bevel=0.002)
    add_box_uv(bm, (0.032, 0.024, 0.014), (ox + 0.140, 0.135, 0.0295), bevel=0.002)
    objs.append(new_mesh_obj("PCB_UPS_SMDs", bm, m_fer, "SmoothPlastic"))

    bm = bmesh.new()
    add_cyl(bm, 0.013, 0.016, 16, (ox + 0.292, -0.130, 0.040), rot_euler=(0, math.pi * 0.5, 0))
    add_box_uv(bm, (0.044, 0.018, 0.006), (ox + 0.140, 0.135, 0.025))
    objs.append(new_mesh_obj("PCB_UPS_Metals", bm, m_tin, "Metal"))

    bm = bmesh.new()
    for lx in (-0.060, -0.035, -0.010):
        add_box_uv(bm, (0.012, 0.008, 0.006), (ox + lx, -0.165, 0.0255))
    objs.append(new_mesh_obj("PCB_UPS_LEDs", bm, m_led, "Glass"))

    return objs


# ---------------------------------------------------------
# 3. COMPONENTS v4: COMPACT USB-C + TOROID COIL + MOSFET TO-220 + AUDIO JACK 3.5MM
# ---------------------------------------------------------
def build_components_v4():
    clear_scene()
    m_usbc = make_pbr_mat("Mat_USBC_v4", "comp_usbc_v3")
    m_coil = make_pbr_mat("Mat_Coil_v4", "comp_coil_v4")
    m_mos = make_pbr_mat("Mat_Mosfet_v4", "comp_mosfet_v4")
    m_jack = make_pbr_mat("Mat_Jack_v4", "comp_jack_v4")
    m_tin = make_flat_mat("Mat_LeadTin", (214, 222, 232), 0.94, 0.18)

    objs = []

    # 1) Compact Authentic USB-C Receptacle (ux = -1.2; ~62% of v3)
    ux = -1.2
    bm = bmesh.new()
    uv = ensure_uv_layer(bm)
    def stadium_ring(rad, flat_half_w, x_pos, n_arc=8):
        pts = []
        for i in range(n_arc + 1):
            a = -math.pi * 0.5 + math.pi * (i / n_arc)
            pts.append((x_pos, flat_half_w + math.cos(a) * rad, 0.014 + math.sin(a) * rad))
        for i in range(n_arc + 1):
            a = math.pi * 0.5 + math.pi * (i / n_arc)
            pts.append((x_pos, -flat_half_w + math.cos(a) * rad, 0.014 + math.sin(a) * rad))
        return pts

    rings_u = [
        stadium_ring(0.0125, 0.020, ux - 0.028, 8),
        stadium_ring(0.0125, 0.020, ux + 0.025, 8),
        stadium_ring(0.0140, 0.021, ux + 0.029, 8),
        stadium_ring(0.0095, 0.018, ux + 0.029, 8),
        stadium_ring(0.0095, 0.018, ux - 0.021, 8),
    ]
    v_rings = [[bm.verts.new(p) for p in rp] for rp in rings_u]
    n_p = len(v_rings[0])
    sfaces = []
    for i in range(len(v_rings) - 1):
        for k in range(n_p):
            nk = (k + 1) % n_p
            sfaces.append(bm.faces.new((v_rings[i][k], v_rings[i + 1][k], v_rings[i + 1][nk], v_rings[i][nk])))
    sfaces.append(bm.faces.new(list(reversed(v_rings[0]))))
    sfaces.append(bm.faces.new(v_rings[-1]))
    for f in sfaces:
        for l in f.loops: l[uv].uv = (0.30, 0.50)

    for tx in (ux - 0.018, ux + 0.011):
        for ty in (-0.032, 0.032):
            add_box_uv(bm, (0.009, 0.0038, 0.014), (tx, ty, 0.007), bevel=0.0008, uv_rect=(0.05, 0.1, 0.55, 0.9))
    objs.append(new_mesh_obj("Comp_USBC_Shell", bm, m_usbc, "Metal", smooth=True))

    bm = bmesh.new()
    add_box_uv(bm, (0.012, 0.044, 0.016), (ux - 0.017, 0, 0.014), uv_rect=(0.66, 0.1, 0.78, 0.9))
    add_box_uv(bm, (0.038, 0.034, 0.004), (ux + 0.004, 0, 0.014), bevel=0.0008, uv_rect=(0.66, 0.1, 0.78, 0.9))
    objs.append(new_mesh_obj("Comp_USBC_Core", bm, m_usbc, "SmoothPlastic"))

    bm = bmesh.new()
    for py in (-0.013, -0.008, -0.0026, 0.0026, 0.008, 0.013):
        add_box_uv(bm, (0.028, 0.0024, 0.0055), (ux + 0.007, py, 0.014), uv_rect=(0.86, 0.1, 0.97, 0.9))
        add_box_uv(bm, (0.009, 0.0026, 0.0026), (ux - 0.031, py, 0.002), uv_rect=(0.86, 0.1, 0.97, 0.9))
    objs.append(new_mesh_obj("Comp_USBC_Tongue", bm, m_usbc, "Metal"))

    # 2) Toroidal Power Inductor Coil (tx = -0.4; Yellow/White ferrite torus + 16 copper windings + vertical leads)
    tx = -0.4
    R_maj, R_min = 0.033, 0.0145
    cz_coil = 0.052
    bm = bmesh.new()
    uv = ensure_uv_layer(bm)
    n_u, n_v = 28, 14
    t_rings = []
    for iu in range(n_u):
        phi = (2.0 * math.pi * iu) / n_u
        cp, sp = math.cos(phi), math.sin(phi)
        ring = []
        for iv in range(n_v):
            th = (2.0 * math.pi * iv) / n_v
            r_tot = R_maj + math.cos(th) * R_min
            vx = tx + cp * r_tot
            vz = cz_coil + sp * r_tot
            vy = math.sin(th) * R_min
            ring.append((bm.verts.new((vx, vy, vz)), vz < cz_coil - 0.015))
        t_rings.append(ring)
    for iu in range(n_u):
        niu = (iu + 1) % n_u
        for iv in range(n_v):
            niv = (iv + 1) % n_v
            v00, b00 = t_rings[iu][iv]
            v10, _ = t_rings[niu][iv]
            v11, _ = t_rings[niu][niv]
            v01, _ = t_rings[iu][niv]
            f = bm.faces.new((v00, v10, v11, v01))
            uv_target = (0.25, 0.80) if b00 else (0.25, 0.25)
            for l in f.loops: l[uv].uv = uv_target
    objs.append(new_mesh_obj("Comp_Toroid_Core", bm, m_coil, "SmoothPlastic", smooth=True))

    bm = bmesh.new()
    # 16 real copper enamel loops tightly hugging the torus
    wire_r = 0.0046
    for w_i in range(16):
        phi0 = (2.0 * math.pi * w_i) / 16.0
        pts = []
        for s_k in range(13):
            th = (2.0 * math.pi * s_k) / 12.0
            phi = phi0 + (s_k / 12.0) * (2.0 * math.pi / 16.0) * 0.25
            rr = R_maj + math.cos(th) * (R_min + wire_r * 0.82)
            pts.append((tx + math.cos(phi) * rr, math.sin(th) * (R_min + wire_r * 0.82), cz_coil + math.sin(phi) * rr))
        add_curved_tube(bm, pts, wire_r, segs=8, uv_pt=(0.75, 0.55))
    objs.append(new_mesh_obj("Comp_Toroid_Windings", bm, m_coil, "Metal", smooth=True))

    bm = bmesh.new()
    add_cyl(bm, 0.0038, 0.032, 10, (tx - 0.024, 0, 0.016))
    add_cyl(bm, 0.0038, 0.032, 10, (tx + 0.024, 0, 0.016))
    objs.append(new_mesh_obj("Comp_Toroid_Leads", bm, m_tin, "Metal", smooth=True))

    # 3) Power MOSFET TO-220-3 (mx = +0.4; upright epoxy w/ laser markings, aluminum mounting tab w/ real hole, 3 leads)
    fx = 0.4
    bm = bmesh.new()
    uv = ensure_uv_layer(bm)
    add_box_uv(bm, (0.068, 0.024, 0.062), (fx, 0, 0.056), bevel=0.0025, segs=1)
    clean_bmesh(bm)
    for f in bm.faces:
        if f.normal.y < -0.6:
            # Front printed face (-Y in Blender = +Z in Roblox)
            for l in f.loops:
                uval = (l.vert.co.x - (fx - 0.034)) / 0.068 * 0.60
                vval = (l.vert.co.z - 0.025) / 0.062
                l[uv].uv = (max(0.02, min(0.59, uval)), max(0.02, min(0.98, vval)))
        else:
            for l in f.loops: l[uv].uv = (0.04, 0.04)
    objs.append(new_mesh_obj("Comp_Mosfet_Body", bm, m_mos, "SmoothPlastic"))

    bm = bmesh.new()
    uv = ensure_uv_layer(bm)
    # Brushed heatsink tab behind & above package (y in [+0.004, +0.014], z in [0.050..0.118]) with clean hole centered at (fx, 0.098)
    # Build top tab cleanly around hole via 20-seg annulus ring!
    tab_cz = 0.098
    r_in, r_out = 0.0125, 0.022
    tab_pts_front = []
    tab_pts_back = []
    # Base rectangle [z=0.046..0.088]
    add_box_uv(bm, (0.068, 0.010, 0.040), (fx, 0.009, 0.068), bevel=0.001, uv_rect=(0.72, 0.2, 0.95, 0.8))
    # Rounded pierced ear collar centered at (fx, tab_cz)
    n_h = 20
    in_f, in_b, out_f, out_b = [], [], [], []
    for k in range(n_h):
        a = (2.0 * math.pi * k) / n_h
        ca, sa = math.cos(a), math.sin(a)
        # Squarish outer shoulder at bottom, smooth arc top
        ro = 0.034 / max(abs(ca), abs(sa), 0.72) if sa < 0.2 else 0.033
        ro = min(0.034, ro)
        in_f.append(bm.verts.new((fx + ca * r_in, 0.004, tab_cz + sa * r_in)))
        in_b.append(bm.verts.new((fx + ca * r_in, 0.014, tab_cz + sa * r_in)))
        ox_p = max(-0.034, min(0.034, ca * ro))
        oz_p = max(-0.012, sa * 0.024)
        out_f.append(bm.verts.new((fx + ox_p, 0.004, tab_cz + oz_p)))
        out_b.append(bm.verts.new((fx + ox_p, 0.014, tab_cz + oz_p)))
    tab_faces = []
    for k in range(n_h):
        nk = (k + 1) % n_h
        tab_faces.append(bm.faces.new((in_f[k], out_f[k], out_f[nk], in_f[nk])))
        tab_faces.append(bm.faces.new((in_b[nk], out_b[nk], out_b[k], in_b[k])))
        tab_faces.append(bm.faces.new((out_f[k], out_b[k], out_b[nk], out_f[nk])))
        tab_faces.append(bm.faces.new((in_f[nk], in_b[nk], in_b[k], in_f[k])))
    for f in tab_faces:
        for l in f.loops: l[uv].uv = (0.82, 0.50)
    objs.append(new_mesh_obj("Comp_Mosfet_Tab", bm, m_mos, "Metal", smooth=False))

    bm = bmesh.new()
    # 3 slim G / D / S leads reaching z = 0.001
    for lx in (-0.020, 0.0, 0.020):
        add_box_uv(bm, (0.0055, 0.0045, 0.030), (fx + lx, 0.0, 0.015), bevel=0.0006)
        add_box_uv(bm, (0.0085, 0.0055, 0.010), (fx + lx, 0.0, 0.024))
    objs.append(new_mesh_obj("Comp_Mosfet_Leads", bm, m_tin, "Metal"))

    # 4) 3.5mm TRS PCB Audio Jack (jx = +1.2)
    jx = 1.2
    bm = bmesh.new()
    uv = ensure_uv_layer(bm)
    add_box_uv(bm, (0.068, 0.058, 0.042), (jx - 0.008, 0, 0.022), bevel=0.0022, segs=1)
    clean_bmesh(bm)
    for f in bm.faces:
        if f.normal.z > 0.6:
            for l in f.loops:
                l[uv].uv = ((l.vert.co.x - (jx - 0.042)) / 0.068 * 0.48, (l.vert.co.y + 0.029) / 0.058)
        else:
            for l in f.loops: l[uv].uv = (0.10, 0.15)
    objs.append(new_mesh_obj("Comp_AudioJack_Body", bm, m_jack, "SmoothPlastic"))

    bm = bmesh.new()
    uv = ensure_uv_layer(bm)
    # Hollow gold-plated 3.5mm threaded bushing barrel extending +X (x in [jx+0.024 .. jx+0.052])
    def cyl_ring(rad, xp, n_c=22):
        return [(xp, math.cos(2 * math.pi * k / n_c) * rad, 0.022 + math.sin(2 * math.pi * k / n_c) * rad) for k in range(n_c)]
    jr_list = [
        cyl_ring(0.019, jx + 0.022),
        cyl_ring(0.019, jx + 0.049),
        cyl_ring(0.013, jx + 0.049),
        cyl_ring(0.013, jx + 0.015),
    ]
    jvr = [[bm.verts.new(p) for p in rp] for rp in jr_list]
    n_c = 22
    jfaces = []
    for i in range(len(jvr) - 1):
        for k in range(n_c):
            nk = (k + 1) % n_c
            jfaces.append(bm.faces.new((jvr[i][k], jvr[i + 1][k], jvr[i + 1][nk], jvr[i][nk])))
    jfaces.append(bm.faces.new(jvr[-1]))
    for f in jfaces:
        for l in f.loops: l[uv].uv = (0.75, 0.50)
    objs.append(new_mesh_obj("Comp_AudioJack_Barrel", bm, m_jack, "Metal", smooth=True))

    bm = bmesh.new()
    for py in (-0.020, 0.0, 0.020):
        add_box_uv(bm, (0.005, 0.005, 0.012), (jx - 0.030, py, 0.006))
        add_box_uv(bm, (0.005, 0.005, 0.012), (jx + 0.008, py, 0.006))
    objs.append(new_mesh_obj("Comp_AudioJack_Pins", bm, m_tin, "Metal"))

    return objs


# ---------------------------------------------------------
# RENDERING STUDIO PREVIEW & 512x512 UI THUMBNAILS
# ---------------------------------------------------------
def setup_studio_cam(pos, target, res=(1280, 760), focal=60.0):
    sc = bpy.context.scene
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            sc.render.engine = eng
            break
        except Exception:
            pass
    sc.render.resolution_x = res[0]
    sc.render.resolution_y = res[1]
    sc.render.resolution_percentage = 100

    for old in [o for o in list(sc.collection.objects) if o.type in ("LIGHT", "CAMERA")]:
        bpy.data.objects.remove(old, do_unlink=True)

    world = bpy.data.worlds.new("StudioWorld")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.85, 0.88, 0.92, 1.0)
        bg.inputs["Strength"].default_value = 1.0

    for name, loc, energy, size, rot in [
        ("Key", (pos[0] + 0.6, pos[1] - 0.5, pos[2] + 1.0), 42.0, 1.6, (0.65, 0.25, 0.65)),
        ("Fill", (pos[0] - 0.8, pos[1] - 0.7, pos[2] + 0.6), 24.0, 2.0, (0.7, -0.4, -0.5)),
        ("Rim", (target[0], target[1] + 0.9, target[2] + 0.9), 28.0, 1.4, (-0.7, 0.0, 0.0)),
    ]:
        ldata = bpy.data.lights.new(name=name, type='AREA')
        ldata.energy = energy
        ldata.size = size
        lobj = bpy.data.objects.new(name, ldata)
        sc.collection.objects.link(lobj)
        lobj.location = Vector(loc)
        dir_v = Vector(target) - Vector(loc)
        lobj.rotation_euler = dir_v.to_track_quat('-Z', 'Y').to_euler()

    cam_d = bpy.data.cameras.new("Cam")
    cam_d.lens = focal
    cam_d.clip_start = 0.01
    cam_o = bpy.data.objects.new("Cam", cam_d)
    sc.collection.objects.link(cam_o)
    cam_o.location = Vector(pos)
    dir_c = Vector(target) - Vector(pos)
    cam_o.rotation_euler = dir_c.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam_o


def render_to(filepath):
    bpy.context.scene.render.filepath = filepath
    bpy.ops.render.render(write_still=True)


def main():
    meta = {}

    objs_kb = build_keyboard_v4()
    meta["tf_keyboard_hq_v4"] = export_glb(objs_kb, "tf_keyboard_hq_v4.glb", {"originNote": "CNC frame flush with 6.5deg key grid & lofted mouse"})
    setup_studio_cam((-0.02, -0.44, 0.34), (-0.01, 0.0, 0.01), (1280, 720), 52.0)
    render_to(os.path.join(RENDER_DIR, "preview_keyboard_v4.png"))

    objs_pcbs = build_pcbs_v4()
    meta["tf_pcbs_v4"] = export_glb(objs_pcbs, "tf_pcbs_v4.glb", {"layout": "PCB_PB@-1.0, PCB_Amp@0.0, PCB_UPS@+1.0"})
    setup_studio_cam((0.0, -1.65, 1.30), (0.0, 0.0, 0.01), (1440, 720), 48.0)
    render_to(os.path.join(RENDER_DIR, "preview_pcbs_v4.png"))
    setup_studio_cam((0.0, -0.50, 0.42), (0.0, 0.0, 0.01), (512, 512), 48.0)
    render_to(os.path.join(UI_DIR, "thumb_pcb_amp.png"))
    setup_studio_cam((1.0, -0.50, 0.42), (1.0, 0.0, 0.01), (512, 512), 48.0)
    render_to(os.path.join(UI_DIR, "thumb_pcb_ups.png"))

    objs_c = build_components_v4()
    meta["tf_components_v4"] = export_glb(objs_c, "tf_components_v4.glb", {"layout": "USBC@-1.2, ToroidCoil@-0.4, MosfetTO220@+0.4, AudioJack35@+1.2"})
    setup_studio_cam((0.0, -1.80, 0.72), (0.0, 0.0, 0.04), (1440, 640), 48.0)
    render_to(os.path.join(RENDER_DIR, "preview_components_v4.png"))

    for fname, tx_pos, look_z, cam_off in [
        ("thumb_usbc_v4.png", -1.2, 0.014, (0.07, -0.10, 0.065)),
        ("thumb_coil.png", -0.4, 0.050, (0.07, -0.14, 0.085)),
        ("thumb_mosfet.png", 0.4, 0.060, (0.06, -0.17, 0.095)),
        ("thumb_jack.png", 1.2, 0.022, (0.09, -0.12, 0.075)),
    ]:
        setup_studio_cam((tx_pos + cam_off[0], cam_off[1], look_z + cam_off[2]), (tx_pos, 0.0, look_z), (512, 512), 54.0)
        render_to(os.path.join(UI_DIR, fname))

    print("=== V4 BLENDER EXPORT COMPLETE ===")
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
