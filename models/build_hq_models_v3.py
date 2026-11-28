import bpy
import bmesh
import math
import json
import os
from mathutils import Vector, Matrix, Euler

TEX_DIR = r"C:\Users\Miver\OneDrive\Документы\GitHub\project\models\textures_v3"
OUT_DIR = r"C:\Users\Miver\OneDrive\Документы\GitHub\project\models"
RENDER_DIR = r"C:\Users\Miver\OneDrive\Документы\GitHub\project\models\renders_v3"
UI_DIR = r"C:\Users\Miver\OneDrive\Документы\GitHub\project\models\ui_assets"
os.makedirs(RENDER_DIR, exist_ok=True)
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

    albedo_p = os.path.join(TEX_DIR, f"{tex_prefix}_albedo.png")
    if os.path.exists(albedo_p):
        img = bpy.data.images.load(albedo_p, check_existing=True)
        img.colorspace_settings.name = "sRGB"
        img.pack()
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = img
        tex.location = (-460, 240)
        links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

    orm_p = os.path.join(TEX_DIR, f"{tex_prefix}_orm.png")
    if os.path.exists(orm_p):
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


def ensure_uv_layer(bm):
    uv = bm.loops.layers.uv.active
    if uv is None:
        uv = bm.loops.layers.uv.new("UVMap")
    return uv


def add_box_uv(bm, size, center=(0, 0, 0), bevel=0.0, segs=1, rot_euler=None, uv_rect=(0.0, 0.0, 1.0, 1.0)):
    sx, sy, sz = size
    mat = Matrix.Translation(Vector(center))
    if rot_euler:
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


def add_cyl(bm, radius, depth, segs=22, center=(0, 0, 0), rot_euler=None, bevel_caps=0.0, r2=None, uv_rect=None):
    mat = Matrix.Translation(Vector(center))
    if rot_euler:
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
# 1. tf_pcb_hq_v3.glb (Zero Z-fighting! 1 Textured FR4 Board + Elevated 3D SMDs)
# ---------------------------------------------------------
def build_pcb_hq_v3():
    clear_scene()
    m_pcb = make_pbr_mat("Mat_PCB_v3", "pcb_v3")
    m_fer = make_flat_mat("Mat_Fer", (36, 40, 48), 0.15, 0.42)
    m_tin = make_flat_mat("Mat_Tin", (204, 212, 224), 0.90, 0.22)
    m_cer = make_flat_mat("Mat_Cer", (184, 148, 96), 0.05, 0.35)
    m_led = make_flat_mat("Mat_Led", (74, 238, 152), 0.0, 0.22, emission=(74, 238, 152))

    objs = []
    # Single Solid Chamfered FR4 Board (z in [0.001..0.021]) -> Top/Bottom mapped cleanly to (0..1, 0..1), Sides to FR4 corner
    bm = bmesh.new()
    add_box_uv(bm, (0.640, 0.400, 0.020), (0, 0, 0.011), bevel=0.0018, segs=1)
    clean_bmesh(bm)
    uv = ensure_uv_layer(bm)
    for f in bm.faces:
        if abs(f.normal.z) > 0.55:
            for l in f.loops:
                co = l.vert.co
                l[uv].uv = ((co.x + 0.320) / 0.640, (co.y + 0.200) / 0.400)
        else:
            # Sidewall -> FR4 fiberglass corner swatch (px = 4..14, py = 4..14 => u = 0.004, v = 0.996)
            for l in f.loops:
                l[uv].uv = (0.004, 0.996)
    objs.append(new_mesh_obj("PCB_Board", bm, m_pcb, "SmoothPlastic"))

    # Physically Elevated 3D SMDs sitting cleanly above top face (min_z >= 0.022 > 0.021 -> ZERO Z-fighting!)
    bm = bmesh.new()
    add_box_uv(bm, (0.062, 0.062, 0.026), (0.160, 0.128, 0.036), bevel=0.004, segs=1)
    add_box_uv(bm, (0.034, 0.024, 0.012), (0.255, -0.145, 0.0285), bevel=0.002)
    for rx, ry in ((0.180, -0.022), (0.180, -0.038), (-0.015, -0.155)):
        add_box_uv(bm, (0.016, 0.009, 0.008), (rx, ry, 0.0265))
    objs.append(new_mesh_obj("PCB_Inductor_SMDs", bm, m_fer, "SmoothPlastic"))

    bm = bmesh.new()
    # Tactile button plunger & side SMD terminal solder caps (strictly separated along X from body)
    add_cyl(bm, 0.0085, 0.011, 14, (0.255, -0.145, 0.0385))
    for rx, ry in ((0.180, -0.022), (0.180, -0.038), (-0.015, -0.155), (0.040, -0.155), (0.068, -0.155)):
        add_box_uv(bm, (0.0045, 0.010, 0.0085), (rx - 0.0095, ry, 0.0268))
        add_box_uv(bm, (0.0045, 0.010, 0.0085), (rx + 0.0095, ry, 0.0268))
    objs.append(new_mesh_obj("PCB_SolderFillets", bm, m_tin, "Metal"))

    bm = bmesh.new()
    for cx, cy in ((0.040, -0.155), (0.068, -0.155)):
        add_box_uv(bm, (0.014, 0.009, 0.0085), (cx, cy, 0.0265), bevel=0.001)
    objs.append(new_mesh_obj("PCB_MLCC_Caps", bm, m_cer, "SmoothPlastic"))

    bm = bmesh.new()
    for lx in (0.085, 0.115, 0.145, 0.175):
        add_box_uv(bm, (0.011, 0.007, 0.006), (lx, -0.168, 0.0255))
    objs.append(new_mesh_obj("PCB_SOC_LEDs", bm, m_led, "Glass"))

    return objs


# ---------------------------------------------------------
# 2. tf_components_hq_v3.glb (18650, QFP-36 IC, K-Vent Cap, Oval Hollow USB-C, Rock)
# ---------------------------------------------------------
def build_revolved_tube_x(bm, profile_xr, x0, x1, r_segs=28, center_y=0.0, center_z=0.0):
    """Build revolved cylinder along X with smooth rolled shoulders & upright text UV at +Z / -Y."""
    uv = ensure_uv_layer(bm)
    rings = []
    for xi, r in profile_xr:
        ring = []
        for k in range(r_segs):
            # Walk clockwise so v increases UPWARD across the front/top face (+Z at v=0.5, upright text!)
            ang2 = math.pi * 1.5 - (2.0 * math.pi * k) / r_segs
            vy = center_y + math.cos(ang2) * r
            vz = center_z + math.sin(ang2) * r
            ring.append((bm.verts.new((xi, vy, vz)), (xi - x0) / max(1e-5, x1 - x0), k / r_segs))
        rings.append(ring)

    for i in range(len(rings) - 1):
        for k in range(r_segs):
            nk = (k + 1) % r_segs
            v00, u00, w00 = rings[i][k]
            v01, u01, w01 = rings[i][nk] if nk != 0 else (rings[i][0][0], rings[i][0][1], 1.0)
            v10, u10, w10 = rings[i + 1][k]
            v11, u11, w11 = rings[i + 1][nk] if nk != 0 else (rings[i + 1][0][0], rings[i + 1][0][1], 1.0)
            f = bm.faces.new((v00, v01, v11, v10))
            f.loops[0][uv].uv = (u00, w00)
            f.loops[1][uv].uv = (u01, w01)
            f.loops[2][uv].uv = (u11, w11)
            f.loops[3][uv].uv = (u10, w10)
    # Close ends cleanly
    c0 = bm.faces.new(list(reversed([x[0] for x in rings[0]])))
    c1 = bm.faces.new([x[0] for x in rings[-1]])
    for l in c0.loops: l[uv].uv = (0.02, 0.02)
    for l in c1.loops: l[uv].uv = (0.98, 0.02)


def build_components_hq_v3():
    clear_scene()
    m_18650 = make_pbr_mat("Mat_18650", "comp_18650_v3")
    m_ic = make_pbr_mat("Mat_IC", "comp_ic_v3")
    m_cap = make_pbr_mat("Mat_Cap", "comp_cap_v3")
    m_usbc = make_pbr_mat("Mat_USBC", "comp_usbc_v3")
    m_white = make_flat_mat("Mat_White", (244, 246, 250), 0.0, 0.55)
    m_ni = make_flat_mat("Mat_Nickel", (214, 220, 230), 0.94, 0.18)
    m_rock = make_flat_mat("Mat_Rock", (114, 118, 126), 0.0, 0.92)

    objs = []

    # 1) Battery 18650 (bx = -1.6; + terminal on +X; matches step_8_shot_2 rolled PVC & crisp inkjet spec)
    bx = -1.6
    r_bat = 0.0304
    cz = r_bat + 0.001
    bm = bmesh.new()
    prof = [
        (bx - 0.098, r_bat * 0.86),
        (bx - 0.095, r_bat * 0.98),
        (bx - 0.088, r_bat),
        (bx + 0.072, r_bat),
        (bx + 0.076, r_bat * 0.91),   # rolled crimp groove
        (bx + 0.081, r_bat * 0.91),
        (bx + 0.086, r_bat * 0.99),   # rolled top sleeve rim
        (bx + 0.091, r_bat * 0.84),
    ]
    build_revolved_tube_x(bm, prof, bx - 0.098, bx + 0.091, 28, 0.0, cz)
    objs.append(new_mesh_obj("Comp_Battery18650_Body", bm, m_18650, "SmoothPlastic", smooth=True))

    bm = bmesh.new()
    add_cyl(bm, r_bat * 0.80, 0.005, 24, (bx + 0.092, 0, cz), Vector((0, math.pi / 2, 0)))
    objs.append(new_mesh_obj("Comp_Battery18650_Ring", bm, m_white, "Plastic", smooth=True))

    bm = bmesh.new()
    add_cyl(bm, 0.017, 0.011, 22, (bx + 0.098, 0, cz), Vector((0, math.pi / 2, 0)), bevel_caps=0.0018)
    add_cyl(bm, r_bat * 0.78, 0.004, 22, (bx - 0.100, 0, cz), Vector((0, math.pi / 2, 0)))
    objs.append(new_mesh_obj("Comp_Battery18650_Cap", bm, m_ni, "Metal", smooth=True))

    # 2) Controller IC QFP-36 (ix = -0.8; speckled epoxy + laser print + 9 fine slim pins/side matching step_8_shot_3)
    ix = -0.8
    bm = bmesh.new()
    add_box_uv(bm, (0.094, 0.094, 0.015), (ix, 0, 0.014), bevel=0.002, segs=1)
    add_box_uv(bm, (0.087, 0.087, 0.009), (ix, 0, 0.022), bevel=0.0015, segs=1)
    clean_bmesh(bm)
    uv = ensure_uv_layer(bm)
    for f in bm.faces:
        if f.normal.z > 0.6:
            for l in f.loops:
                co = l.vert.co
                l[uv].uv = ((co.x - ix + 0.047) / 0.094, (co.y + 0.047) / 0.094)
        else:
            for l in f.loops:
                l[uv].uv = (0.05, 0.05)  # Clean speckled dark corner edge
    objs.append(new_mesh_obj("Comp_ControllerIC_Body", bm, m_ic, "SmoothPlastic"))

    bm = bmesh.new()
    pins9 = (-0.036, -0.027, -0.018, -0.009, 0.0, 0.009, 0.018, 0.027, 0.036)
    for p in pins9:
        for sang in (0.0, math.pi * 0.5, math.pi, math.pi * 1.5):
            rm = Matrix.Translation(Vector((ix, 0, 0))) @ Euler((0, 0, sang)).to_matrix().to_4x4()
            pts = [
                rm @ Vector((0.045, p, 0.014)),
                rm @ Vector((0.051, p, 0.0135)),
                rm @ Vector((0.056, p, 0.0038)),
                rm @ Vector((0.063, p, 0.0032)),
            ]
            for j in range(len(pts) - 1):
                mid = (pts[j] + pts[j + 1]) * 0.5
                delta = pts[j + 1] - pts[j]
                yaw = math.atan2(delta.y, delta.x)
                pitch = -math.atan2(delta.z, math.hypot(delta.x, delta.y))
                add_box_uv(bm, (delta.length + 0.0008, 0.0036, 0.0030), mid, rot_euler=(0, pitch, yaw))
    objs.append(new_mesh_obj("Comp_ControllerIC_Pins", bm, m_ni, "Metal"))

    # 3) Electrolytic Capacitor (cx = 0.0; smooth rolled PVC sleeve + silver cathode stripe IN texture + K-vent top lid; step_8_shot_4)
    cx = 0.0
    cap_r = 0.032
    bm = bmesh.new()
    uv = ensure_uv_layer(bm)
    c_segs = 28
    # Sleeve profile (z, radius) rolling neatly inwards onto top shoulder rim (u = 0..0.66)
    z_rings = [
        (0.010, cap_r * 0.88, 0.02),
        (0.014, cap_r, 0.08),
        (0.082, cap_r, 0.58),
        (0.086, cap_r * 0.96, 0.62),
        (0.0875, cap_r * 0.86, 0.66),
    ]
    vrings = []
    for zr, rr, uval in z_rings:
        ring = []
        for k in range(c_segs):
            # Put v=0.5 cleanly on -X face (ang = math.pi at k = c_segs//2)!
            ang = (2.0 * math.pi * k) / c_segs
            vx = cx + math.cos(ang) * rr
            vy = math.sin(ang) * rr
            ring.append((bm.verts.new((vx, vy, zr)), uval, k / c_segs))
        vrings.append(ring)
    for i in range(len(vrings) - 1):
        for k in range(c_segs):
            nk = (k + 1) % c_segs
            v00, u00, w00 = vrings[i][k]
            v01, u01, w01 = vrings[i][nk] if nk != 0 else (vrings[i][0][0], vrings[i][0][1], 1.0)
            v10, u10, w10 = vrings[i + 1][k]
            v11, u11, w11 = vrings[i + 1][nk] if nk != 0 else (vrings[i + 1][0][0], vrings[i + 1][0][1], 1.0)
            f = bm.faces.new((v00, v01, v11, v10))
            f.loops[0][uv].uv = (u00, 1.0 - w00)
            f.loops[1][uv].uv = (u01, 1.0 - w01)
            f.loops[2][uv].uv = (u11, 1.0 - w11)
            f.loops[3][uv].uv = (u10, 1.0 - w10)
    # Recessed Top Aluminum Vent Lid disc mapped to right 32% of comp_cap_v3 (u in 0.69..0.99, v in 0.02..0.98)
    lid_center = bm.verts.new((cx, 0.0, 0.0855))
    lid_rim = []
    lid_r = cap_r * 0.87
    for k in range(c_segs):
        ang = (2.0 * math.pi * k) / c_segs
        lid_rim.append((bm.verts.new((cx + math.cos(ang) * lid_r, math.sin(ang) * lid_r, 0.0855)), math.cos(ang), math.sin(ang)))
    for k in range(c_segs):
        nk = (k + 1) % c_segs
        va, ca, sa = lid_rim[k]
        vb, cb, sb = lid_rim[nk]
        f = bm.faces.new((lid_center, va, vb))
        f.loops[0][uv].uv = (0.84, 0.50)
        f.loops[1][uv].uv = (0.84 + ca * 0.145, 0.50 + sa * 0.45)
        f.loops[2][uv].uv = (0.84 + cb * 0.145, 0.50 + sb * 0.45)
    # Bottom bung cap
    bot_c = bm.verts.new((cx, 0.0, 0.010))
    for k in range(c_segs):
        nk = (k + 1) % c_segs
        f = bm.faces.new((bot_c, vrings[0][nk][0], vrings[0][k][0]))
        for l in f.loops: l[uv].uv = (0.04, 0.04)
    objs.append(new_mesh_obj("Comp_Capacitor_Body", bm, m_cap, "SmoothPlastic", smooth=True))

    bm = bmesh.new()
    add_cyl(bm, 0.0032, 0.012, 10, (cx - 0.011, 0, 0.006))
    add_cyl(bm, 0.0032, 0.012, 10, (cx + 0.011, 0, 0.006))
    objs.append(new_mesh_obj("Comp_Capacitor_Leads", bm, m_ni, "Metal"))

    # 4) USB-C Receptacle with TRUE 16-segment smooth STADIUM hollow shroud (ux = +0.8, mouth faces +X; step_8_shot_5)
    ux = 0.8
    bm = bmesh.new()
    uv = ensure_uv_layer(bm)
    def stadium_ring(rad_y, rad_z, flat_half_w, x_pos, n_arc=10):
        pts = []
        # Right semicircle (-Y is width, wait: USB-C width along Y, height along Z!)
        # Center flat span y in [-flat_half_w, +flat_half_w], rounded ends at +-flat_half_w with radius rad_z!
        for i in range(n_arc + 1):
            a = -math.pi * 0.5 + math.pi * (i / n_arc)  # +Y arc
            pts.append((x_pos, flat_half_w + math.cos(a) * rad_y, 0.020 + math.sin(a) * rad_z))
        for i in range(n_arc + 1):
            a = math.pi * 0.5 + math.pi * (i / n_arc)   # -Y arc
            pts.append((x_pos, -flat_half_w + math.cos(a) * rad_y, 0.020 + math.sin(a) * rad_z))
        return pts

    # Watertight hollow steel sleeve: Outer shell + inner cavity + back plate + flared front rim!
    outer_pts_back = stadium_ring(0.0185, 0.0185, 0.032, ux - 0.042, 8)
    outer_pts_mid = stadium_ring(0.0185, 0.0185, 0.032, ux + 0.038, 8)
    outer_pts_lip = stadium_ring(0.0205, 0.0205, 0.033, ux + 0.043, 8)
    inner_pts_lip = stadium_ring(0.0145, 0.0145, 0.030, ux + 0.043, 8)
    inner_pts_back = stadium_ring(0.0145, 0.0145, 0.030, ux - 0.032, 8)

    rings_u = [outer_pts_back, outer_pts_mid, outer_pts_lip, inner_pts_lip, inner_pts_back]
    v_rings = [[bm.verts.new(p) for p in rp] for rp in rings_u]
    n_p = len(v_rings[0])
    shroud_faces = []
    for i in range(len(v_rings) - 1):
        for k in range(n_p):
            nk = (k + 1) % n_p
            shroud_faces.append(bm.faces.new((v_rings[i][k], v_rings[i + 1][k], v_rings[i + 1][nk], v_rings[i][nk])))
    shroud_faces.append(bm.faces.new(list(reversed(v_rings[0]))))
    shroud_faces.append(bm.faces.new(v_rings[-1]))
    for f in shroud_faces:
        for l in f.loops:
            l[uv].uv = (0.30, 0.50)

    # 4 Flush Stamped Side Sheet-Metal THT Shield Legs
    for tx in (ux - 0.026, ux + 0.016):
        for ty in (-0.0505, 0.0505):
            add_box_uv(bm, (0.013, 0.005, 0.020), (tx, ty, 0.010), bevel=0.001, uv_rect=(0.05, 0.1, 0.55, 0.9))
    objs.append(new_mesh_obj("Comp_USBC_Shell", bm, m_usbc, "Metal", smooth=True))

    # Matte Charcoal Internal Tongue & Cavity Back Block (UV -> dark PBT swatch u = 0.65..0.80)
    bm = bmesh.new()
    add_box_uv(bm, (0.018, 0.072, 0.024), (ux - 0.026, 0, 0.020), uv_rect=(0.66, 0.1, 0.78, 0.9))
    add_box_uv(bm, (0.058, 0.054, 0.006), (ux + 0.007, 0, 0.020), bevel=0.001, uv_rect=(0.66, 0.1, 0.78, 0.9))
    objs.append(new_mesh_obj("Comp_USBC_Core", bm, m_usbc, "SmoothPlastic"))

    # Gold 12-Pin Contact Fingers + Exposed Rear PCB SMD Leads (UV -> gold swatch u = 0.85..0.98)
    bm = bmesh.new()
    for py in (-0.021, -0.013, -0.004, 0.004, 0.013, 0.021):
        add_box_uv(bm, (0.044, 0.0036, 0.0085), (ux + 0.011, py, 0.020), uv_rect=(0.86, 0.1, 0.97, 0.9))
        add_box_uv(bm, (0.014, 0.0038, 0.0038), (ux - 0.047, py, 0.0028), uv_rect=(0.86, 0.1, 0.97, 0.9))
    objs.append(new_mesh_obj("Comp_USBC_Tongue", bm, m_usbc, "Metal"))

    # 5) Granite Mineral Rock (rx = +1.6)
    rx = 1.6
    bm = bmesh.new()
    ret = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.056, matrix=Matrix.Translation(Vector((rx, 0, 0.039))))
    for i, v in enumerate(ret["verts"]):
        off = v.co - Vector((rx, 0, 0.039))
        a = math.atan2(off.y, off.x)
        ridge = 0.85 + 0.22 * math.sin(a * 3.0 + off.z * 28.0) + 0.14 * math.cos(off.x * 36.0)
        zval = max(-0.036, off.z * 0.68 * ridge)
        v.co = Vector((rx, 0, 0.039)) + Vector((off.x * ridge, off.y * (1.06 - 0.14 * math.sin(i * 0.7)), zval))
    objs.append(new_mesh_obj("Comp_Rock_Mesh", bm, m_rock, "Rock", smooth=False))

    return objs


# ---------------------------------------------------------
# 3. tf_keyboard_hq_v3.glb (Keychron 75% Printed Keycaps + Razor-Style Mouse)
# ---------------------------------------------------------
def add_keycap_uv(bm, w, d, h, center, tilt_rad, uv_rect_top, uv_edge_col):
    rot = Matrix.Translation(Vector(center)) @ Euler((tilt_rad, 0, 0)).to_matrix().to_4x4()
    hw, hd = w * 0.5, d * 0.5
    tw, td = hw * 0.78, hd * 0.75
    dish = min(0.0014, h * 0.14)
    iw, id_ = tw * 0.84, td * 0.82
    z0, z1, z2 = -h * 0.5, h * 0.5, h * 0.5 - dish

    pts = [
        (-hw, -hd, z0), (hw, -hd, z0), (hw, hd, z0), (-hw, hd, z0),
        (-tw, -td, z1), (tw, -td, z1), (tw, td, z1), (-tw, td, z1),
        (-iw, -id_, z2), (iw, -id_, z2), (iw, id_, z2), (-iw, id_, z2),
    ]
    vs = [bm.verts.new(rot @ Vector(p)) for p in pts]
    uv = ensure_uv_layer(bm)

    # Side & bottom faces get crisp uniform color sample from uv_edge_col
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

    # Concave Top Dish Quad maps directly into printed legend cell!
    # vs[8]=(-iw,-id_), vs[9]=(+iw,-id_), vs[10]=(+iw,+id_), vs[11]=(-iw,+id_)
    # Note Pillow image top is +Y (+id_) -> v1, bottom is -Y (-id_) -> v0!
    u0, v0, u1, v1 = uv_rect_top
    top_f = bm.faces.new((vs[8], vs[9], vs[10], vs[11]))
    top_f.loops[0][uv].uv = (u0, v0)
    top_f.loops[1][uv].uv = (u1, v0)
    top_f.loops[2][uv].uv = (u1, v1)
    top_f.loops[3][uv].uv = (u0, v1)


def build_keyboard_hq_v3():
    clear_scene()
    m_kb = make_pbr_mat("Mat_KB_v3", "kb_v3")
    m_glow = make_flat_mat("Mat_KB_Glow", (56, 189, 248), 0.0, 0.2, emission=(56, 189, 248))
    m_knob = make_flat_mat("Mat_Knob", (206, 214, 226), 0.92, 0.22)

    objs = []
    u = 0.022
    tilt = 0.105
    kx = -0.095

    # Low-Profile Chamfered CNC Aluminum Chassis & Recessed Switch Deck (UV -> right aluminum region u=0.76..0.99, v=0.52..0.98)
    al_rect = (0.77, 0.55, 0.98, 0.97)
    bm = bmesh.new()
    add_box_uv(bm, (0.354, 0.156, 0.015), (kx, 0, 0.008), bevel=0.0025, uv_rect=al_rect)
    add_box_uv(bm, (0.354, 0.010, 0.017), (kx, -0.073, 0.014), bevel=0.0018, rot_euler=(tilt, 0, 0), uv_rect=al_rect)
    add_box_uv(bm, (0.354, 0.010, 0.026), (kx, 0.073, 0.022), bevel=0.0018, rot_euler=(tilt, 0, 0), uv_rect=al_rect)
    add_box_uv(bm, (0.011, 0.156, 0.021), (kx - 0.171, 0.0, 0.018), bevel=0.0018, rot_euler=(tilt, 0, 0), uv_rect=al_rect)
    add_box_uv(bm, (0.011, 0.156, 0.021), (kx + 0.171, 0.0, 0.018), bevel=0.0018, rot_euler=(tilt, 0, 0), uv_rect=al_rect)
    add_box_uv(bm, (0.332, 0.136, 0.007), (kx, 0.0, 0.0155), rot_euler=(tilt, 0, 0), uv_rect=al_rect)
    objs.append(new_mesh_obj("KB_Chassis", bm, m_kb, "Metal"))

    # Cyan Side Diffuser Strips
    bm = bmesh.new()
    add_box_uv(bm, (0.004, 0.112, 0.005), (kx - 0.176, 0.0, 0.014), rot_euler=(tilt, 0, 0))
    add_box_uv(bm, (0.004, 0.112, 0.005), (kx + 0.176, 0.0, 0.014), rot_euler=(tilt, 0, 0))
    objs.append(new_mesh_obj("KB_SideLED", bm, m_glow, "Neon"))

    # Exact Row Atlas Matching generate_textures_v3.py
    ROWS = [
        (5, 0, [
            (1.0, "acc"), (0.5, "gap"), (1.0, "lt"), (1.0, "lt"), (1.0, "lt"), (1.0, "lt"), (0.25, "gap"),
            (1.0, "dk"), (1.0, "dk"), (1.0, "dk"), (1.0, "dk"), (0.25, "gap"),
            (1.0, "lt"), (1.0, "lt"), (1.0, "lt"), (1.0, "lt"), (1.0, "dk"), (1.0, "knob"),
        ]),
        (4, 1, [(1.0, "dk")] + [(1.0, "lt")] * 12 + [(2.0, "dk"), (1.0, "dk")]),
        (3, 2, [(1.5, "dk")] + [(1.0, "lt")] * 12 + [(1.5, "dk"), (1.0, "dk")]),
        (2, 3, [(1.75, "dk")] + [(1.0, "lt")] * 11 + [(2.25, "acc2"), (1.0, "dk")]),
        (1, 4, [(2.25, "dk")] + [(1.0, "lt")] * 10 + [(1.75, "dk"), (1.0, "acc2"), (1.0, "dk")]),
        (0, 5, [(1.25, "dk"), (1.25, "dk"), (1.25, "dk"), (6.25, "dk"), (1.0, "dk"), (1.0, "dk"), (1.0, "acc2"), (1.0, "acc2"), (1.0, "acc2")]),
    ]

    bm_keys = bmesh.new()
    knob_pos = None
    gap = 0.0018
    U_PX = 96.0
    ROW_H = 166.0
    W, H = 2048.0, 1024.0

    for r_3d, r_tex, cols in ROWS:
        ry = -0.054 + r_3d * u
        rz = 0.025 + (ry + 0.054) * math.tan(tilt)
        cur_u = -7.5
        tex_u = 0.0
        for wu, kind in cols:
            key_cx = kx + (cur_u + wu * 0.5) * u
            cur_u += wu
            px0 = tex_u * U_PX + 8.0
            px1 = (tex_u + wu) * U_PX - 8.0
            tex_u += wu
            if kind == "gap":
                continue
            if kind == "knob":
                knob_pos = (key_cx, ry, rz + 0.002)
                continue
            py_top = r_tex * ROW_H + 10.0
            py_bot = (r_tex + 1) * ROW_H - 10.0
            uv_top = (px0 / W, 1.0 - py_bot / H, px1 / W, 1.0 - py_top / H)
            edge_uv = ((px0 + 4.0) / W, 1.0 - (py_top + 4.0) / H)
            add_keycap_uv(bm_keys, wu * u - gap, u - gap, 0.011, (key_cx, ry, rz), tilt, uv_top, edge_uv)

    objs.append(new_mesh_obj("KB_Keys_Printed", bm_keys, m_kb, "Plastic"))

    bm = bmesh.new()
    if knob_pos:
        add_cyl(bm, 0.0095, 0.013, 24, knob_pos, rot_euler=(tilt, 0, 0), bevel_caps=0.0018)
        add_cyl(bm, 0.0072, 0.0145, 16, knob_pos, rot_euler=(tilt, 0, 0))
    add_cyl(bm, 0.006, 0.022, 12, (kx - 0.115, 0.086, 0.024), rot_euler=(math.pi * 0.5, 0, 0))
    objs.append(new_mesh_obj("KB_RotaryKnob", bm, m_knob, "Metal", smooth=True))

    # Ergonomic Razer-Style Wireless Mouse (mx = +0.165; recessed wheel channel & sculpted triggers; step_10_shot_4)
    mx = 0.165
    bm = bmesh.new()
    uv = ensure_uv_layer(bm)
    ret = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.042, matrix=Matrix.Translation(Vector((mx, -0.002, 0.015))))
    for v in ret["verts"]:
        off = v.co - Vector((mx, -0.002, 0.015))
        # Taper front, arch palm left-high, flare thumb curve slightly
        arch_l = 1.08 if off.x < 0 else 0.94
        sx = off.x * (0.78 - 0.08 * (off.y / 0.05))
        sy = off.y * 1.44
        sz = off.z * (0.76 * arch_l if off.z > 0 else 0.22)
        if off.y > 0.014 and off.z > 0:
            sz *= 0.72
            if abs(off.x) < 0.007:
                sz *= 0.80  # Natural central scroll wheel trench!
        v.co = Vector((mx, -0.002, 0.015)) + Vector((sx, sy, max(-0.012, sz)))
    # Dual subtle side thumb buttons protruding softly on left waist (-X)
    add_box_uv(bm, (0.004, 0.017, 0.0055), (mx - 0.032, 0.009, 0.018), bevel=0.001)
    add_box_uv(bm, (0.004, 0.017, 0.0055), (mx - 0.032, -0.013, 0.018), bevel=0.001)
    clean_bmesh(bm)
    for f in bm.faces:
        if f.normal.z > 0.45:
            for l in f.loops:
                lx = (l.vert.co.x - (mx - 0.04)) / 0.08
                ly = (l.vert.co.y + 0.06) / 0.12
                l[uv].uv = (0.76 + max(0.02, min(0.22, lx * 0.22)), 0.04 + max(0.02, min(0.42, ly * 0.42)))
        else:
            for l in f.loops:
                l[uv].uv = (0.77, 0.46)
    objs.append(new_mesh_obj("Mouse_Body", bm, m_kb, "SmoothPlastic", smooth=True))

    bm = bmesh.new()
    add_cyl(bm, 0.009, 0.0065, 18, (mx, 0.027, 0.0265), rot_euler=(0, math.pi * 0.5, 0), bevel_caps=0.001)
    objs.append(new_mesh_obj("Mouse_Wheel", bm, m_knob, "Metal", smooth=True))

    return objs


# ---------------------------------------------------------
# 4. tf_breaker_panel_hq_v3.glb (IEK ВА47-29 2-Step MCBs, Exposed Brass Screws, Real Cable Arches)
# ---------------------------------------------------------
def build_breaker_panel_hq_v3():
    clear_scene()
    m_bp = make_pbr_mat("Mat_BP_v3", "breaker_v3")
    objs = []

    # Atlas UVs: (u0, v0_bottom, u1, v1_top) in Blender space (1 - py/H)
    UV_STEEL = (0.02, 0.27, 0.48, 0.48)
    UV_TRIM = (0.52, 0.27, 0.98, 0.48)
    UV_DIN = (0.52, 0.52, 0.73, 0.73)
    UV_COPPER = (0.77, 0.52, 0.98, 0.73)
    UV_SCREW = (0.52, 0.77, 0.73, 0.98)
    UV_AMB_ISO = (0.77, 0.77, 0.98, 0.98)
    UV_HAZ = (0.02, 0.02, 0.23, 0.23)
    UV_RED = (0.27, 0.02, 0.48, 0.23)
    UV_WL = (0.52, 0.02, 0.65, 0.23)
    UV_WN = (0.69, 0.02, 0.82, 0.23)
    UV_WP = (0.85, 0.02, 0.98, 0.23)

    # Outer Powder-Coated IP55 Cabinet (Front faces -Y in Blender = +Z in Roblox)
    bm = bmesh.new()
    add_box_uv(bm, (0.560, 0.145, 0.720), (0, 0.028, 0), bevel=0.007, uv_rect=UV_STEEL)
    add_box_uv(bm, (0.560, 0.048, 0.056), (0, -0.068, 0.332), bevel=0.005, uv_rect=UV_STEEL)
    add_box_uv(bm, (0.560, 0.048, 0.056), (0, -0.068, -0.332), bevel=0.005, uv_rect=UV_STEEL)
    add_box_uv(bm, (0.052, 0.048, 0.720), (-0.254, -0.068, 0), bevel=0.005, uv_rect=UV_STEEL)
    add_box_uv(bm, (0.052, 0.048, 0.720), (0.254, -0.068, 0), bevel=0.005, uv_rect=UV_STEEL)
    for gx in (-0.16, -0.06, 0.06, 0.16):
        add_cyl(bm, 0.022, 0.032, 14, (gx, 0.03, 0.372), bevel_caps=0.002, uv_rect=UV_STEEL)
        add_cyl(bm, 0.022, 0.032, 14, (gx, 0.03, -0.372), bevel_caps=0.002, uv_rect=UV_STEEL)
    for hz in (-0.22, 0.0, 0.22):
        add_cyl(bm, 0.014, 0.046, 12, (-0.285, -0.055, hz), bevel_caps=0.002, uv_rect=UV_STEEL)
    objs.append(new_mesh_obj("Breaker_Enclosure", bm, m_bp, "Metal"))

    # Dark Backplate, Slotted Trunking Ducts & Meter LCD Bezel
    bm = bmesh.new()
    add_box_uv(bm, (0.456, 0.020, 0.608), (0, -0.042, 0), uv_rect=UV_TRIM)
    for dz in (0.115, -0.065, -0.255):
        add_box_uv(bm, (0.440, 0.044, 0.034), (0, -0.062, dz), bevel=0.002, uv_rect=UV_TRIM)
    add_box_uv(bm, (0.215, 0.046, 0.132), (0.105, -0.072, 0.210), bevel=0.004, uv_rect=UV_TRIM)
    add_cyl(bm, 0.018, 0.026, 14, (0.256, -0.094, 0.0), rot_euler=(math.pi * 0.5, 0, 0), uv_rect=UV_TRIM)
    objs.append(new_mesh_obj("Breaker_FrameTrim", bm, m_bp, "SmoothPlastic"))

    # Galvanized 35mm Omega DIN Rails + Slotted Screw Terminals
    bm = bmesh.new()
    for rz in (0.025, -0.160):
        add_box_uv(bm, (0.432, 0.012, 0.036), (0, -0.056, rz), uv_rect=UV_DIN)
        add_box_uv(bm, (0.432, 0.014, 0.010), (0, -0.062, rz + 0.014), uv_rect=UV_DIN)
        add_box_uv(bm, (0.432, 0.014, 0.010), (0, -0.062, rz - 0.014), uv_rect=UV_DIN)
    for tx in (-0.18, -0.14, -0.10, -0.06):
        add_box_uv(bm, (0.024, 0.028, 0.024), (tx, -0.066, 0.265), uv_rect=UV_DIN)
    objs.append(new_mesh_obj("Breaker_DINRail", bm, m_bp, "Metal"))

    # Yellow Rotary Main Switch Plate & Caution Plaque + Red Main Switch Handle
    bm = bmesh.new()
    uv = ensure_uv_layer(bm)
    iso_faces = add_box_uv(bm, (0.118, 0.026, 0.118), (-0.145, -0.076, 0.210), bevel=0.004, uv_rect=UV_AMB_ISO)
    bmesh.ops.recalc_face_normals(bm, faces=iso_faces)
    for f in iso_faces:
        if f.normal.y < -0.7:
            for l in f.loops:
                l[uv].uv = (0.76 + (l.vert.co.x - (-0.145) + 0.059) / 0.118 * 0.22, 0.76 + (l.vert.co.z - 0.210 + 0.059) / 0.118 * 0.22)
    add_box_uv(bm, (0.058, 0.006, 0.050), (0.195, -0.090, 0.332), bevel=0.001, uv_rect=UV_HAZ)
    objs.append(new_mesh_obj("Breaker_HazardAmber", bm, m_bp, "Plastic"))

    bm = bmesh.new()
    add_cyl(bm, 0.026, 0.024, 16, (-0.145, -0.095, 0.210), rot_euler=(math.pi * 0.5, 0, 0), bevel_caps=0.003, uv_rect=UV_RED)
    add_box_uv(bm, (0.078, 0.022, 0.024), (-0.132, -0.104, 0.210), bevel=0.003, rot_euler=(0, 0.28, 0), uv_rect=UV_RED)
    objs.append(new_mesh_obj("Breaker_MainIsolator", bm, m_bp, "SmoothPlastic"))

    # 12 Authentic Stepped IEK ВА47-29 DIN Breakers with Front Label UV + Exposed Terminal Screw Heads + Toggle Levers!
    bm_mcb = bmesh.new()
    uv_mcb = ensure_uv_layer(bm_mcb)
    bm_screws = bmesh.new()
    bm_toggles = bmesh.new()

    mcb_xs = (-0.150, -0.088, -0.026, 0.036, 0.098, 0.160)
    for row_z in (0.025, -0.160):
        for idx_m, mx in enumerate(mcb_xs):
            # Lower terminal base block (pure white clean edge sample)
            add_box_uv(bm_mcb, (0.052, 0.044, 0.106), (mx, -0.076, row_z), bevel=0.002, uv_rect=(0.02, 0.53, 0.08, 0.58))
            # Stepped middle faceplate housing whose front (-Y) shows crisp IEK ВА47-29 C25 + ВКЛ print!
            f_faces = add_box_uv(bm_mcb, (0.050, 0.024, 0.062), (mx, -0.102, row_z), bevel=0.002, uv_rect=(0.02, 0.53, 0.08, 0.58))
            bmesh.ops.recalc_face_normals(bm_mcb, faces=f_faces)
            for f in f_faces:
                if f.normal.y < -0.75:
                    for l in f.loops:
                        uu = 0.02 + ((l.vert.co.x - (mx - 0.025)) / 0.050) * 0.46
                        vv = 0.52 + ((l.vert.co.z - (row_z - 0.031)) / 0.062) * 0.46
                        l[uv_mcb].uv = (max(0.01, min(0.49, uu)), max(0.51, min(0.99, vv)))
            # Top & Bottom Brass Phillips Terminal Screw Heads
            add_cyl(bm_screws, 0.0095, 0.006, 12, (mx, -0.097, row_z + 0.041), rot_euler=(math.pi * 0.5, 0, 0), uv_rect=UV_SCREW)
            add_cyl(bm_screws, 0.0095, 0.006, 12, (mx, -0.097, row_z - 0.041), rot_euler=(math.pi * 0.5, 0, 0), uv_rect=UV_SCREW)
            # Yellow-Amber (like IEK BA47-29!) or Charcoal Toggle Rocker
            t_uv = UV_HAZ if idx_m == 0 else UV_TRIM
            add_box_uv(bm_toggles, (0.034, 0.026, 0.014), (mx, -0.119, row_z - 0.010), bevel=0.002, rot_euler=(-0.32, 0, 0), uv_rect=t_uv)

    objs.append(new_mesh_obj("Breaker_MCB_Bodies", bm_mcb, m_bp, "SmoothPlastic"))
    objs.append(new_mesh_obj("Breaker_TerminalScrews", bm_screws, m_bp, "Metal"))
    objs.append(new_mesh_obj("Breaker_MCB_Toggles", bm_toggles, m_bp, "Plastic"))

    # Copper Distribution Busbar Comb + Bottom Ground Terminal Strip
    bm = bmesh.new()
    add_box_uv(bm, (0.372, 0.009, 0.016), (0.005, -0.078, 0.078), uv_rect=UV_COPPER)
    add_box_uv(bm, (0.372, 0.009, 0.016), (0.005, -0.078, -0.108), uv_rect=UV_COPPER)
    add_box_uv(bm, (0.320, 0.018, 0.020), (0.04, -0.068, -0.295), uv_rect=UV_COPPER)
    for bx in mcb_xs:
        add_box_uv(bm, (0.008, 0.016, 0.020), (bx, -0.075, 0.070), uv_rect=UV_COPPER)
        add_box_uv(bm, (0.008, 0.016, 0.020), (bx, -0.075, -0.116), uv_rect=UV_COPPER)
    objs.append(new_mesh_obj("Breaker_CopperBusbar", bm, m_bp, "Metal"))

    # Richer Multi-Color Swept Wires (step_10_shot_7: loops from every MCB top/bottom into trunking)
    bm_w = bmesh.new()
    add_curved_tube(bm_w, [(-0.145, -0.062, 0.155), (-0.185, -0.080, 0.115), (-0.185, -0.082, 0.078), (-0.150, -0.080, 0.075)], 0.007, 8, (0.58, 0.12))
    add_curved_tube(bm_w, [(-0.150, -0.082, -0.025), (-0.195, -0.086, -0.065), (-0.195, -0.086, -0.110), (-0.150, -0.080, -0.108)], 0.007, 8, (0.58, 0.12))
    for w_i, bx in enumerate(mcb_xs[1:5]):
        add_curved_tube(bm_w, [(bx, -0.095, -0.028), (bx, -0.102, -0.055), (bx, -0.082, -0.068)], 0.005, 6, (0.58, 0.12) if w_i % 2 == 0 else (0.75, 0.12))
    add_curved_tube(bm_w, [(-0.100, -0.066, 0.265), (-0.060, -0.078, 0.145), (-0.060, -0.082, 0.115), (0.160, -0.078, 0.085)], 0.0065, 8, (0.75, 0.12))
    add_curved_tube(bm_w, [(-0.180, -0.066, 0.265), (-0.215, -0.072, 0.100), (-0.215, -0.074, -0.240), (-0.100, -0.068, -0.295)], 0.0065, 8, (0.91, 0.12))
    objs.append(new_mesh_obj("Breaker_Wires", bm_w, m_bp, "Plastic", smooth=True))

    return objs


# ---------------------------------------------------------
# EEVEE RENDERING HELPER FOR REFERENCE VERIFICATION + PRODUCT THUMBNAILS
# ---------------------------------------------------------
def render_eevee(out_path, cam_pos, target, res=(960, 640), lens=48.0, transparent=False):
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.film_transparent = transparent
    scene.render.filepath = out_path

    # Bright neutral 3-point studio lighting + soft gray backdrop
    world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.86, 0.89, 0.93, 1.0) if transparent else (0.14, 0.17, 0.22, 1.0)
        bg.inputs[1].default_value = 1.15

    # Clean lights
    for lt_name, loc, ene, sz in (
        ("KeyLight", (cam_pos[0] + 0.6, cam_pos[1] - 0.5, cam_pos[2] + 0.8), 18.0, 1.2),
        ("FillLight", (cam_pos[0] - 0.8, cam_pos[1] - 0.7, cam_pos[2] + 0.4), 9.0, 1.8),
    ):
        ld = bpy.data.lights.new(lt_name, type='AREA')
        ld.energy = ene
        ld.size = sz
        lo = bpy.data.objects.new(lt_name, ld)
        scene.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

    cd = bpy.data.cameras.new("PreviewCam")
    cd.lens = lens
    co = bpy.data.objects.new("PreviewCam", cd)
    scene.collection.objects.link(co)
    co.location = cam_pos
    co.rotation_euler = (Vector(target) - Vector(cam_pos)).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = co

    bpy.ops.render.render(write_still=True)
    # Remove temporary lights & camera so exports only contain clean meshes
    for nm in ("KeyLight", "FillLight", "PreviewCam"):
        o = bpy.data.objects.get(nm)
        if o: bpy.data.objects.remove(o, do_unlink=True)


def render_assembled_pcb_preview():
    # Build PCB + assemble 5 components cleanly in exact socket positions to inspect ZERO Z-fighting!
    clear_scene()
    pcb_objs = build_pcb_hq_v3()
    # Export clean PCB first
    pcb_info = export_glb(pcb_objs, "tf_pcb_hq_v3.glb", {"expectedWidthStuds": 2.40, "expectedDepthStuds": 1.50})
    render_eevee(os.path.join(RENDER_DIR, "preview_pcb_v3.png"), (0.04, -0.34, 0.42), (0.02, 0.0, 0.015), (1024, 720), 46.0)
    return pcb_info


def render_component_thumbs_and_export():
    objs = build_components_hq_v3()
    comp_info = export_glb(objs, "tf_components_hq_v3.glb", {"expectedHeightsStuds": {"Battery18650": 0.23, "ControllerIC": 0.105, "Capacitor": 0.36, "USBC": 0.155, "Rock": 0.275}})
    render_eevee(os.path.join(RENDER_DIR, "preview_components_v3.png"), (0.0, -1.65, 0.95), (0.0, 0.0, 0.04), (1200, 560), 38.0)

    # Individual 512x512 studio store thumbnails (transparent RGBA -> composited cleanly inside Store cards!)
    centers = {
        "thumb_18650.png": ((-1.6, -0.22, 0.15), (-1.6, 0.0, 0.032), 45.0),
        "thumb_ic.png": ((-0.8, -0.15, 0.14), (-0.8, 0.0, 0.018), 46.0),
        "thumb_cap.png": ((0.08, -0.15, 0.13), (0.0, 0.0, 0.048), 46.0),
        "thumb_usbc.png": ((0.94, -0.14, 0.11), (0.80, 0.0, 0.020), 48.0),
    }
    for fn, (cpos, ctgt, lens) in centers.items():
        render_eevee(os.path.join(UI_DIR, fn), cpos, ctgt, (512, 512), lens, transparent=True)
    return comp_info


def main():
    pcb_info = render_assembled_pcb_preview()
    # Render clean transparent PCB thumbnail too
    clear_scene()
    build_pcb_hq_v3()
    render_eevee(os.path.join(UI_DIR, "thumb_pcb.png"), (0.06, -0.44, 0.48), (0.0, 0.0, 0.015), (512, 512), 42.0, transparent=True)

    comp_info = render_component_thumbs_and_export()

    kb_objs = build_keyboard_hq_v3()
    kb_info = export_glb(kb_objs, "tf_keyboard_hq_v3.glb", {"expectedWidthStuds": 2.25})
    render_eevee(os.path.join(RENDER_DIR, "preview_keyboard_v3.png"), (-0.01, -0.44, 0.34), (-0.01, 0.0, 0.01), (1024, 600), 40.0)

    bp_objs = build_breaker_panel_hq_v3()
    bp_info = export_glb(bp_objs, "tf_breaker_v3.glb", {"expectedHeightStuds": 2.70})
    render_eevee(os.path.join(RENDER_DIR, "preview_breaker_v3.png"), (0.05, -0.95, 0.06), (0.0, -0.04, 0.0), (880, 960), 44.0)

    manifest = {
        "pcb_hq_v3": pcb_info,
        "components_hq_v3": comp_info,
        "keyboard_hq_v3": kb_info,
        "breaker_hq_v3": bp_info,
    }
    with open(os.path.join(OUT_DIR, "manifest_hq_v3.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print("=== V3 PBR MODELS + RENDERS EXPORTED ===")
    for k, v in manifest.items():
        print(f"  {k}: {v['meshCount']} meshes, {v['totalTriangles']} tris, size={v['sizeMeters']}")


if __name__ == "__main__":
    main()
