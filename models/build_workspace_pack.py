import bpy
import bmesh
import math
import json
import os
from mathutils import Vector, Matrix, Euler

OUT_DIR = r"C:\Users\Miver\OneDrive\Документы\GitHub\project\models"
os.makedirs(OUT_DIR, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def srgb_to_linear(c):
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def make_mat(name, srgb, metallic=0.0, roughness=0.45):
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
    return mat


def new_mesh_obj(name, bm, mat, roblox_mat="SmoothPlastic", srgb=(200, 200, 200), smooth=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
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


def add_box(bm, size, center=(0, 0, 0), bevel=0.0, rot_euler=None):
    sx = max(0.018, float(size[0]))
    sy = max(0.018, float(size[1]))
    sz = max(0.018, float(size[2]))
    mat = Matrix.Translation(Vector(center))
    if rot_euler:
        mat = mat @ Euler(rot_euler).to_matrix().to_4x4()
    mat = mat @ Matrix.Diagonal((sx, sy, sz, 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=mat)
    verts = ret["verts"]
    if bevel > 0:
        b = min(bevel, sx * 0.3, sy * 0.3, sz * 0.3)
        edges = list({e for v in verts for e in v.link_edges})
        bmesh.ops.bevel(bm, geom=edges, offset=b, segments=2, affect='EDGES')
    return verts


def add_cyl(bm, radius, depth, segs=18, center=(0, 0, 0), rot_euler=None, bevel_caps=0.0, radius2=None):
    r1 = max(0.010, float(radius))
    r2 = max(0.010, float(radius2)) if radius2 is not None else r1
    d = max(0.018, float(depth))
    mat = Matrix.Translation(Vector(center))
    if rot_euler:
        mat = mat @ Euler(rot_euler).to_matrix().to_4x4()
    ret = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=r1,
        radius2=r2,
        depth=d,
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
                    if abs(n1.dot(n2)) < 0.35:
                        cap_edges.append(e)
        if cap_edges:
            bmesh.ops.bevel(bm, geom=list(set(cap_edges)), offset=min(bevel_caps, r1 * 0.3, d * 0.3), segments=2, affect='EDGES')
    return verts


def add_sphere(bm, radius, center=(0, 0, 0), segs=14, rings=10):
    r = max(0.010, float(radius))
    mat = Matrix.Translation(Vector(center))
    ret = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r, matrix=mat)
    return ret["verts"]


def add_strut(bm, p1, p2, radius=0.018, segs=14, joint_ends=True):
    v1 = Vector(p1)
    v2 = Vector(p2)
    vec = v2 - v1
    length = vec.length
    r = max(0.010, float(radius))
    if length < 0.002:
        add_sphere(bm, r * 1.15, v1)
        return
    mid = (v1 + v2) * 0.5
    rot_mat = vec.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    mat = Matrix.Translation(mid) @ rot_mat
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=r,
        radius2=r,
        depth=max(0.018, length),
        matrix=mat,
    )
    if joint_ends:
        add_sphere(bm, r * 1.15, v1, segs=12, rings=8)
        add_sphere(bm, r * 1.15, v2, segs=12, rings=8)


def measure_objects(objs):
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    meshes = []
    for o in objs:
        if o.type != 'MESH':
            continue
        tris = sum(max(1, len(p.vertices) - 2) for p in o.data.polygons)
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
# 1. tf_pc_workstation.glb (Front facing -Y in Blender, Z up)
# ---------------------------------------------------------
def build_pc_workstation():
    clear_scene()
    c_steel = (40, 44, 54)
    c_wood = (118, 82, 52)
    c_cab = (32, 36, 44)
    c_drawer = (46, 52, 62)
    c_mat = (24, 28, 36)
    c_bezel = (22, 25, 32)
    c_screen = (14, 18, 26)
    c_case = (28, 32, 40)
    c_glass = (120, 155, 195)
    c_interior = (44, 52, 66)
    c_rgb = (40, 210, 255)
    c_keycap = (210, 216, 226)
    c_accent_key = (56, 136, 246)
    c_mug = (232, 236, 242)

    m_steel = make_mat("PC_Steel", c_steel, 0.75, 0.35)
    m_wood = make_mat("PC_Wood", c_wood, 0.0, 0.52)
    m_cab = make_mat("PC_Cab", c_cab, 0.35, 0.5)
    m_drawer = make_mat("PC_Drawer", c_drawer, 0.45, 0.42)
    m_mat = make_mat("PC_Mat", c_mat, 0.0, 0.78)
    m_bezel = make_mat("PC_Bezel", c_bezel, 0.25, 0.42)
    m_screen = make_mat("PC_Screen", c_screen, 0.0, 0.15)
    m_case = make_mat("PC_Case", c_case, 0.55, 0.38)
    m_glass = make_mat("PC_Glass", c_glass, 0.1, 0.08)
    m_int = make_mat("PC_Int", c_interior, 0.6, 0.4)
    m_rgb = make_mat("PC_RGB", c_rgb, 0.0, 0.2)
    m_key = make_mat("PC_Key", c_keycap, 0.0, 0.55)
    m_akey = make_mat("PC_AKey", c_accent_key, 0.0, 0.45)
    m_mug = make_mat("PC_Mug", c_mug, 0.0, 0.25)

    objs = []

    # 1. Steel frame (X: -1.05..1.05, Y: -0.45..0.45, Z: 0..0.75m)
    bm = bmesh.new()
    for lx in (-0.98, 0.98):
        for ly in (-0.38, 0.38):
            add_strut(bm, (lx, ly, 0.015), (lx, ly, 0.74), radius=0.028, joint_ends=False)
            add_cyl(bm, 0.036, 0.022, 12, (lx, ly, 0.011))
    add_strut(bm, (-0.98, 0.38, 0.16), (0.98, 0.38, 0.16), radius=0.022)
    add_strut(bm, (-0.98, -0.38, 0.16), (-0.98, 0.38, 0.16), radius=0.022)
    add_strut(bm, (0.98, -0.38, 0.16), (0.98, 0.38, 0.16), radius=0.022)
    add_strut(bm, (-0.98, 0.38, 0.71), (0.98, 0.38, 0.71), radius=0.022)
    add_strut(bm, (-0.98, -0.38, 0.71), (0.98, -0.38, 0.71), radius=0.022)
    # Rear cable management tray
    add_box(bm, (1.40, 0.10, 0.07), (0, 0.39, 0.64), bevel=0.008)
    objs.append(new_mesh_obj("PC_Frame", bm, m_steel, "Metal", c_steel))

    # 2. Desk top (Z: 0.74..0.79m)
    bm = bmesh.new()
    add_box(bm, (2.12, 0.94, 0.055), (0, 0, 0.768), bevel=0.010)
    objs.append(new_mesh_obj("PC_Top", bm, m_wood, "WoodPlanks", c_wood))

    # 3. Right under-desk pedestal drawer cabinet
    bm = bmesh.new()
    add_box(bm, (0.48, 0.76, 0.56), (0.70, 0.02, 0.45), bevel=0.008)
    objs.append(new_mesh_obj("PC_DrawerCab", bm, m_cab, "Metal", c_cab))

    bm = bmesh.new()
    for dz in (0.28, 0.45, 0.62):
        add_box(bm, (0.42, 0.025, 0.145), (0.70, -0.365, dz), bevel=0.006)
        add_box(bm, (0.14, 0.02, 0.018), (0.70, -0.385, dz), bevel=0.003)
    objs.append(new_mesh_obj("PC_Drawers", bm, m_drawer, "Metal", c_drawer))

    # 4. Large stitched desk mat (center-left under keyboard/mouse)
    bm = bmesh.new()
    add_box(bm, (1.06, 0.48, 0.018), (-0.12, -0.14, 0.802), bevel=0.004)
    objs.append(new_mesh_obj("PC_DeskMat", bm, m_mat, "Fabric", c_mat))

    # 5. Clamped dual VESA monitor arm (using connected struts!)
    bm = bmesh.new()
    # Clamp at back of desk (X=-0.10, Y=0.39)
    add_box(bm, (0.11, 0.09, 0.09), (-0.10, 0.40, 0.78), bevel=0.006)
    add_strut(bm, (-0.10, 0.39, 0.81), (-0.10, 0.39, 1.24), radius=0.024)
    # Main monitor VESA branch
    add_strut(bm, (-0.10, 0.39, 1.15), (-0.10, 0.25, 1.17), radius=0.018)
    add_box(bm, (0.12, 0.025, 0.12), (-0.10, 0.23, 1.17), bevel=0.004)
    # Side vertical monitor VESA branch
    add_strut(bm, (-0.10, 0.39, 1.15), (-0.42, 0.30, 1.16), radius=0.018)
    add_strut(bm, (-0.42, 0.30, 1.16), (-0.64, 0.19, 1.16), radius=0.016)
    add_box(bm, (0.10, 0.025, 0.10), (-0.65, 0.17, 1.16), bevel=0.004, rot_euler=(0, 0, math.radians(-18)))
    objs.append(new_mesh_obj("PC_MonitorArm", bm, m_steel, "Metal", c_steel, smooth=True))

    # 6. Main 27" Monitor + Flat Screen Face (front facing -Y)
    bm = bmesh.new()
    add_box(bm, (0.86, 0.036, 0.50), (-0.10, 0.19, 1.17), bevel=0.007)
    add_box(bm, (0.82, 0.022, 0.028), (-0.10, 0.172, 0.93), bevel=0.003) # chin bezel
    objs.append(new_mesh_obj("PC_MainMonitor", bm, m_bezel, "SmoothPlastic", c_bezel))

    bm = bmesh.new()
    add_box(bm, (0.80, 0.018, 0.44), (-0.10, 0.168, 1.18))
    objs.append(new_mesh_obj("PC_MainScreen", bm, m_screen, "Glass", c_screen))

    # 7. Secondary Vertical Side Monitor (angled -18 deg toward user at X=-0.68)
    ang = math.radians(-18)
    bm = bmesh.new()
    add_box(bm, (0.36, 0.034, 0.54), (-0.67, 0.14, 1.16), bevel=0.006, rot_euler=(0, 0, ang))
    objs.append(new_mesh_obj("PC_SideMonitor", bm, m_bezel, "SmoothPlastic", c_bezel))

    bm = bmesh.new()
    sx_off = -math.sin(ang) * 0.016
    sy_off = -math.cos(ang) * 0.016
    add_box(bm, (0.31, 0.018, 0.49), (-0.67 + sx_off, 0.14 + sy_off, 1.16), rot_euler=(0, 0, ang))
    objs.append(new_mesh_obj("PC_SideScreen", bm, m_screen, "Glass", c_screen))

    # 8. Desktop Workstation Mid-Tower PC on Right side of desk (X=0.72, Y=0.06, Z=0.795..1.315)
    bm = bmesh.new()
    # Bottom feet + bottom/top/back/right panels (leave -X side open for interior & glass window!)
    for fx in (0.58, 0.86):
        for fy in (-0.14, 0.24):
            add_cyl(bm, 0.024, 0.022, 10, (fx, fy, 0.806))
    add_box(bm, (0.30, 0.46, 0.024), (0.72, 0.05, 0.825), bevel=0.005)   # bottom floor
    add_box(bm, (0.30, 0.46, 0.028), (0.72, 0.05, 1.305), bevel=0.005)   # top roof
    add_box(bm, (0.024, 0.46, 0.49), (0.858, 0.05, 1.065), bevel=0.005)  # right wall
    add_box(bm, (0.30, 0.028, 0.49), (0.72, 0.266, 1.065), bevel=0.005)  # rear panel
    add_box(bm, (0.30, 0.032, 0.49), (0.72, -0.164, 1.065), bevel=0.006) # front mesh bezel
    # PSU shroud inside lower chamber
    add_box(bm, (0.26, 0.40, 0.11), (0.72, 0.05, 0.885), bevel=0.004)
    objs.append(new_mesh_obj("PC_CaseChassis", bm, m_case, "Metal", c_case))

    # Tempered glass panel on -X side of tower
    bm = bmesh.new()
    add_box(bm, (0.018, 0.41, 0.44), (0.574, 0.05, 1.065), bevel=0.003)
    objs.append(new_mesh_obj("PC_CaseGlass", bm, m_glass, "Glass", c_glass))

    # PC Interior: motherboard + dual-fan GPU + CPU cooler + RAM
    bm = bmesh.new()
    add_box(bm, (0.022, 0.30, 0.34), (0.82, 0.08, 1.12), bevel=0.003)   # Motherboard
    add_box(bm, (0.14, 0.26, 0.048), (0.74, 0.05, 1.02), bevel=0.006)   # GPU block
    add_box(bm, (0.11, 0.11, 0.12), (0.75, 0.12, 1.17), bevel=0.006)    # CPU air cooler
    add_box(bm, (0.04, 0.022, 0.11), (0.78, 0.01, 1.17), bevel=0.002)   # RAM 1
    add_box(bm, (0.04, 0.022, 0.11), (0.78, -0.025, 1.17), bevel=0.002) # RAM 2
    objs.append(new_mesh_obj("PC_CaseInterior", bm, m_int, "Metal", c_interior))

    # Front RGB fan rings + GPU neon strip
    bm = bmesh.new()
    for fz in (0.95, 1.09, 1.22):
        add_cyl(bm, 0.052, 0.022, 16, (0.72, -0.175, fz), rot_euler=(math.radians(90), 0, 0))
    add_box(bm, (0.022, 0.22, 0.018), (0.67, 0.05, 1.02)) # GPU side LED bar
    objs.append(new_mesh_obj("PC_CaseRGB", bm, m_rgb, "Neon", c_rgb, smooth=True))

    # 9. Mechanical Keyboard + Keycaps + Ergonomic Mouse
    kb_rot = (math.radians(-6), 0, 0)
    bm = bmesh.new()
    add_box(bm, (0.44, 0.16, 0.026), (-0.18, -0.14, 0.822), bevel=0.004, rot_euler=kb_rot)
    add_box(bm, (0.08, 0.13, 0.036), (0.20, -0.14, 0.826), bevel=0.012) # mouse
    objs.append(new_mesh_obj("PC_Keyboard", bm, m_bezel, "SmoothPlastic", c_bezel, smooth=True))

    bm = bmesh.new()
    for row in range(4):
        ky = -0.19 + row * 0.033
        add_box(bm, (0.39, 0.024, 0.018), (-0.18, ky, 0.836 - row * 0.002), bevel=0.002, rot_euler=kb_rot)
    objs.append(new_mesh_obj("PC_Keycaps", bm, m_key, "Plastic", c_keycap))

    bm = bmesh.new()
    add_box(bm, (0.034, 0.024, 0.019), (-0.355, -0.09, 0.834), bevel=0.002, rot_euler=kb_rot) # ESC blue key
    add_box(bm, (0.055, 0.024, 0.019), (-0.01, -0.125, 0.835), bevel=0.002, rot_euler=kb_rot) # Enter blue key
    objs.append(new_mesh_obj("PC_AccentKeys", bm, m_akey, "Neon", c_accent_key))

    # 10. Studio desk speakers & Ceramic mug
    bm = bmesh.new()
    add_box(bm, (0.11, 0.12, 0.19), (-0.50, 0.25, 0.89), bevel=0.008, rot_euler=(0, 0, math.radians(-16)))
    add_box(bm, (0.11, 0.12, 0.19), (0.36, 0.25, 0.89), bevel=0.008, rot_euler=(0, 0, math.radians(16)))
    objs.append(new_mesh_obj("PC_Speakers", bm, m_bezel, "SmoothPlastic", c_bezel))

    bm = bmesh.new()
    add_cyl(bm, 0.044, 0.105, 16, (0.32, -0.04, 0.848), bevel_caps=0.005)
    add_box(bm, (0.032, 0.02, 0.065), (0.368, -0.04, 0.85), bevel=0.004)
    objs.append(new_mesh_obj("PC_Mug", bm, m_mug, "SmoothPlastic", c_mug, smooth=True))

    return export_glb(objs, "tf_pc_workstation.glb", {
        "expectedHeightStuds": 5.3,
        "asymmetricFeature": "Tower & drawers on +X, side vertical monitor on -X, monitors & keyboard face -Y (Blender)",
    })


# ---------------------------------------------------------
# 2. tf_office_chair.glb (Front facing -Y in Blender, Z up)
# ---------------------------------------------------------
def build_office_chair():
    clear_scene()
    c_steel = (44, 48, 56)
    c_mesh = (26, 30, 38)
    c_accent = (42, 118, 224)

    m_steel = make_mat("CH_Steel", c_steel, 0.78, 0.32)
    m_mesh = make_mat("CH_Mesh", c_mesh, 0.0, 0.75)
    m_acc = make_mat("CH_Acc", c_accent, 0.15, 0.5)

    objs = []

    # Base + 5 star legs + wheels + gas cylinder + spine
    bm = bmesh.new()
    hub = (0, 0, 0.13)
    add_cyl(bm, 0.048, 0.10, 14, (0, 0, 0.16))
    add_cyl(bm, 0.028, 0.30, 14, (0, 0, 0.30)) # gas lift
    for k in range(5):
        ang = k * (2 * math.pi / 5) + math.pi * 0.5
        ex = math.cos(ang) * 0.31
        ey = math.sin(ang) * 0.31
        add_strut(bm, (0, 0, 0.13), (ex, ey, 0.06), radius=0.020, joint_ends=True)
        add_cyl(bm, 0.032, 0.030, 12, (ex, ey, 0.032), rot_euler=(0, math.radians(90), ang))
    # Under-seat mechanism & backrest spine
    add_box(bm, (0.24, 0.26, 0.06), (0, 0, 0.45), bevel=0.008)
    add_strut(bm, (0, 0.10, 0.45), (0, 0.25, 0.62), radius=0.024)
    add_strut(bm, (0, 0.25, 0.62), (0, 0.26, 0.96), radius=0.022)
    objs.append(new_mesh_obj("Chair_Base", bm, m_steel, "Metal", c_steel, smooth=True))

    # Seat & curved high backrest & headrest
    bm = bmesh.new()
    add_box(bm, (0.50, 0.48, 0.085), (0, -0.02, 0.50), bevel=0.022)
    add_box(bm, (0.44, 0.075, 0.56), (0, 0.23, 0.84), bevel=0.020, rot_euler=(math.radians(8), 0, 0))
    add_box(bm, (0.28, 0.070, 0.16), (0, 0.24, 1.18), bevel=0.018, rot_euler=(math.radians(-6), 0, 0))
    objs.append(new_mesh_obj("Chair_Cushion", bm, m_mesh, "Fabric", c_mesh, smooth=True))

    # Blue lumbar & wing accents
    bm = bmesh.new()
    add_box(bm, (0.46, 0.03, 0.14), (0, 0.20, 0.72), bevel=0.008, rot_euler=(math.radians(8), 0, 0))
    objs.append(new_mesh_obj("Chair_Accent", bm, m_acc, "Fabric", c_accent, smooth=True))

    # Dual T-armrests
    bm = bmesh.new()
    for sx in (-0.28, 0.28):
        add_strut(bm, (sx * 0.72, -0.02, 0.46), (sx, -0.02, 0.48), radius=0.018)
        add_strut(bm, (sx, -0.02, 0.48), (sx, -0.02, 0.67), radius=0.018)
        add_box(bm, (0.075, 0.27, 0.036), (sx, -0.05, 0.68), bevel=0.010)
    objs.append(new_mesh_obj("Chair_Arms", bm, m_steel, "SmoothPlastic", c_steel, smooth=True))

    return export_glb(objs, "tf_office_chair.glb", {
        "expectedHeightStuds": 4.4,
        "asymmetricFeature": "Backrest at +Y, Seat opens toward -Y (Blender)",
    })


# ---------------------------------------------------------
# 3. tf_lab_psu_scope.glb (Dual benchtop instruments, Z >= 0)
# ---------------------------------------------------------
def build_lab_psu_scope():
    clear_scene()
    c_psu = (228, 232, 238)
    c_scope = (205, 214, 224)
    c_dark = (32, 36, 44)
    c_lcd = (16, 22, 28)
    c_red = (220, 48, 48)
    c_black = (30, 32, 38)
    c_knob = (70, 78, 92)

    m_psu = make_mat("INST_PSU", c_psu, 0.2, 0.42)
    m_scope = make_mat("INST_Scope", c_scope, 0.25, 0.42)
    m_dark = make_mat("INST_Dark", c_dark, 0.3, 0.45)
    m_lcd = make_mat("INST_LCD", c_lcd, 0.0, 0.15)
    m_red = make_mat("INST_Red", c_red, 0.1, 0.35)
    m_blk = make_mat("INST_Blk", c_black, 0.1, 0.4)
    m_knob = make_mat("INST_Knob", c_knob, 0.5, 0.35)

    objs = []

    # A. Lab Bench Power Supply (centered at X = -0.35, Y = 0, Z: 0..0.22)
    px = -0.35
    bm = bmesh.new()
    add_box(bm, (0.34, 0.28, 0.20), (px, 0, 0.105), bevel=0.010)
    # Handle on top
    add_strut(bm, (px - 0.14, 0.0, 0.215), (px - 0.14, 0.0, 0.245), radius=0.012)
    add_strut(bm, (px - 0.14, 0.0, 0.245), (px + 0.14, 0.0, 0.245), radius=0.012)
    add_strut(bm, (px + 0.14, 0.0, 0.245), (px + 0.14, 0.0, 0.215), radius=0.012)
    objs.append(new_mesh_obj("PSU_Body", bm, m_psu, "Metal", c_psu))

    bm = bmesh.new()
    add_box(bm, (0.30, 0.022, 0.16), (px, -0.142, 0.105), bevel=0.004)
    objs.append(new_mesh_obj("PSU_Bezel", bm, m_dark, "SmoothPlastic", c_dark))

    bm = bmesh.new()
    add_box(bm, (0.17, 0.018, 0.10), (px - 0.045, -0.152, 0.125))
    objs.append(new_mesh_obj("PSU_Screen", bm, m_lcd, "Glass", c_lcd))

    bm = bmesh.new()
    add_cyl(bm, 0.022, 0.026, 14, (px + 0.095, -0.155, 0.145), rot_euler=(math.radians(90), 0, 0))
    add_cyl(bm, 0.022, 0.026, 14, (px + 0.095, -0.155, 0.090), rot_euler=(math.radians(90), 0, 0))
    objs.append(new_mesh_obj("PSU_Knobs", bm, m_knob, "Metal", c_knob, smooth=True))

    bm = bmesh.new()
    add_cyl(bm, 0.014, 0.028, 12, (px + 0.01, -0.156, 0.048), rot_euler=(math.radians(90), 0, 0))
    objs.append(new_mesh_obj("PSU_RedPost", bm, m_red, "SmoothPlastic", c_red, smooth=True))

    bm = bmesh.new()
    add_cyl(bm, 0.014, 0.028, 12, (px - 0.06, -0.156, 0.048), rot_euler=(math.radians(90), 0, 0))
    add_box(bm, (0.028, 0.022, 0.034), (px - 0.115, -0.154, 0.052), bevel=0.003) # power rocker
    objs.append(new_mesh_obj("PSU_BlackPost", bm, m_blk, "SmoothPlastic", c_black, smooth=True))

    # B. Digital Oscilloscope (centered at X = +0.35, Y = 0, Z: 0..0.24)
    ox = 0.35
    bm = bmesh.new()
    add_box(bm, (0.40, 0.24, 0.22), (ox, 0, 0.115), bevel=0.010)
    add_strut(bm, (ox - 0.14, 0.0, 0.23), (ox - 0.14, 0.0, 0.265), radius=0.012)
    add_strut(bm, (ox - 0.14, 0.0, 0.265), (ox + 0.14, 0.0, 0.265), radius=0.012)
    add_strut(bm, (ox + 0.14, 0.0, 0.265), (ox + 0.14, 0.0, 0.23), radius=0.012)
    objs.append(new_mesh_obj("Scope_Body", bm, m_scope, "SmoothPlastic", c_scope))

    bm = bmesh.new()
    add_box(bm, (0.37, 0.022, 0.18), (ox, -0.122, 0.115), bevel=0.004)
    objs.append(new_mesh_obj("Scope_Bezel", bm, m_dark, "SmoothPlastic", c_dark))

    bm = bmesh.new()
    add_box(bm, (0.20, 0.018, 0.135), (ox - 0.065, -0.132, 0.12))
    objs.append(new_mesh_obj("Scope_Screen", bm, m_lcd, "Glass", c_lcd))

    bm = bmesh.new()
    for kz in (0.165, 0.120, 0.075):
        add_cyl(bm, 0.016, 0.024, 12, (ox + 0.095, -0.136, kz), rot_euler=(math.radians(90), 0, 0))
        add_cyl(bm, 0.014, 0.024, 12, (ox + 0.145, -0.136, kz), rot_euler=(math.radians(90), 0, 0))
    # 2 BNC connectors bottom right
    add_cyl(bm, 0.013, 0.030, 12, (ox + 0.085, -0.138, 0.042), rot_euler=(math.radians(90), 0, 0))
    add_cyl(bm, 0.013, 0.030, 12, (ox + 0.145, -0.138, 0.042), rot_euler=(math.radians(90), 0, 0))
    objs.append(new_mesh_obj("Scope_Knobs", bm, m_knob, "Metal", c_knob, smooth=True))

    return export_glb(objs, "tf_lab_psu_scope.glb", {
        "expectedHeightStuds": 0.9,
        "asymmetricFeature": "PSU at -X, Scope at +X, screens face -Y (Blender)",
    })


# ---------------------------------------------------------
# 4. tf_workbench_props.glb (Fixed Lamp, Peg tools, Bins, Chem, Stool)
# ---------------------------------------------------------
def build_workbench_props():
    clear_scene()
    c_lamp = (38, 42, 50)
    c_bulb = (255, 224, 175)
    c_metal = (178, 186, 198)
    c_steel = (54, 60, 72)
    c_red = (214, 48, 48)
    c_blue = (42, 118, 224)
    c_amber = (232, 148, 36)
    c_green = (38, 176, 86)
    c_solder = (205, 212, 222)
    c_leather = (34, 38, 46)

    m_lamp = make_mat("WP_Lamp", c_lamp, 0.65, 0.35)
    m_bulb = make_mat("WP_Bulb", c_bulb, 0.0, 0.2)
    m_metal = make_mat("WP_Metal", c_metal, 0.88, 0.24)
    m_steel = make_mat("WP_Steel", c_steel, 0.72, 0.36)
    m_red = make_mat("WP_Red", c_red, 0.0, 0.42)
    m_blue = make_mat("WP_Blue", c_blue, 0.0, 0.42)
    m_amber = make_mat("WP_Amber", c_amber, 0.0, 0.25)
    m_green = make_mat("WP_Green", c_green, 0.0, 0.38)
    m_solder = make_mat("WP_Solder", c_solder, 0.85, 0.28)
    m_seat = make_mat("WP_Seat", c_leather, 0.0, 0.62)

    objs = []

    # 1. Fixed articulated Desk Lamp (origin at X=-1.20, Y=0, base bottom Z=0)
    lx = -1.20
    p_base = (lx, 0, 0.018)
    p_elbow = (lx + 0.04, 0.08, 0.34)
    p_wrist = (lx - 0.24, -0.14, 0.56)
    p_head = (lx - 0.34, -0.18, 0.54)
    bm = bmesh.new()
    add_cyl(bm, 0.090, 0.036, 18, p_base, bevel_caps=0.005)
    add_strut(bm, p_base, p_elbow, radius=0.017)
    add_strut(bm, p_elbow, p_wrist, radius=0.015)
    add_strut(bm, p_wrist, p_head, radius=0.014)
    objs.append(new_mesh_obj("LampFixed_Arm", bm, m_lamp, "Metal", c_lamp, smooth=True))

    head_rot = (math.radians(16), math.radians(-12), math.radians(15))
    bm = bmesh.new()
    add_box(bm, (0.34, 0.13, 0.052), p_head, bevel=0.010, rot_euler=head_rot)
    objs.append(new_mesh_obj("LampFixed_Shade", bm, m_lamp, "Metal", c_lamp))

    bm = bmesh.new()
    add_box(bm, (0.28, 0.085, 0.018), (p_head[0], p_head[1] - 0.005, p_head[2] - 0.022), bevel=0.003, rot_euler=head_rot)
    objs.append(new_mesh_obj("LampFixed_Bulb", bm, m_bulb, "Neon", c_bulb))

    # 2. Pegboard Organizer Rail + 4 Screwdrivers + 2 Pliers (at X=-0.50, Y=0, Z: 0..0.28)
    px = -0.50
    bm = bmesh.new()
    add_box(bm, (0.56, 0.06, 0.024), (px, 0, 0.20), bevel=0.004)
    objs.append(new_mesh_obj("Peg_Rail", bm, m_steel, "Metal", c_steel))

    bm = bmesh.new()
    for sx in (-0.22, -0.15, -0.08, -0.01):
        add_cyl(bm, 0.010, 0.17, 10, (px + sx, -0.01, 0.10))
    # Pliers jaws
    for sx in (0.10, 0.20):
        add_strut(bm, (px + sx - 0.012, -0.01, 0.19), (px + sx, -0.01, 0.25), radius=0.010, joint_ends=False)
        add_strut(bm, (px + sx + 0.012, -0.01, 0.19), (px + sx, -0.01, 0.25), radius=0.010, joint_ends=False)
    objs.append(new_mesh_obj("Peg_Blades", bm, m_metal, "Metal", c_metal, smooth=True))

    bm = bmesh.new()
    for sx in (-0.22, -0.08):
        add_cyl(bm, 0.018, 0.10, 12, (px + sx, -0.01, 0.23), bevel_caps=0.004)
    add_strut(bm, (px + 0.085, -0.01, 0.07), (px + 0.090, -0.01, 0.19), radius=0.012)
    add_strut(bm, (px + 0.115, -0.01, 0.07), (px + 0.110, -0.01, 0.19), radius=0.012)
    objs.append(new_mesh_obj("Peg_RedHandles", bm, m_red, "SmoothPlastic", c_red, smooth=True))

    bm = bmesh.new()
    for sx in (-0.15, -0.01):
        add_cyl(bm, 0.018, 0.10, 12, (px + sx, -0.01, 0.23), bevel_caps=0.004)
    add_strut(bm, (px + 0.185, -0.01, 0.07), (px + 0.190, -0.01, 0.19), radius=0.012)
    add_strut(bm, (px + 0.215, -0.01, 0.07), (px + 0.210, -0.01, 0.19), radius=0.012)
    objs.append(new_mesh_obj("Peg_BlueHandles", bm, m_blue, "SmoothPlastic", c_blue, smooth=True))

    # 3. Solder Wire Spool Dispenser (X=+0.15, Z>=0)
    sx0 = 0.15
    bm = bmesh.new()
    add_box(bm, (0.14, 0.14, 0.020), (sx0, 0, 0.010), bevel=0.004)
    add_strut(bm, (sx0 - 0.055, 0, 0.018), (sx0 - 0.055, 0, 0.12), radius=0.010)
    add_strut(bm, (sx0 + 0.055, 0, 0.018), (sx0 + 0.055, 0, 0.12), radius=0.010)
    add_strut(bm, (sx0 - 0.06, 0, 0.12), (sx0 + 0.06, 0, 0.12), radius=0.010)
    objs.append(new_mesh_obj("Spool_Stand", bm, m_steel, "Metal", c_steel, smooth=True))

    bm = bmesh.new()
    add_cyl(bm, 0.044, 0.085, 16, (sx0, 0, 0.12), rot_euler=(0, math.radians(90), 0), bevel_caps=0.004)
    objs.append(new_mesh_obj("Spool_Wire", bm, m_solder, "Metal", c_solder, smooth=True))

    # 4. Flux & IPA Chemical Bottles (X=+0.45, Z>=0)
    cx0 = 0.45
    bm = bmesh.new()
    add_cyl(bm, 0.036, 0.11, 14, (cx0 - 0.05, 0, 0.055), bevel_caps=0.004)
    objs.append(new_mesh_obj("Chem_FluxBottle", bm, m_amber, "Glass", c_amber, smooth=True))

    bm = bmesh.new()
    add_cyl(bm, 0.042, 0.14, 14, (cx0 + 0.05, 0, 0.070), bevel_caps=0.005)
    objs.append(new_mesh_obj("Chem_IPABottle", bm, m_blue, "SmoothPlastic", c_blue, smooth=True))

    bm = bmesh.new()
    add_cyl(bm, 0.018, 0.030, 12, (cx0 - 0.05, 0, 0.120))
    add_cyl(bm, 0.020, 0.030, 12, (cx0 + 0.05, 0, 0.150))
    objs.append(new_mesh_obj("Chem_Caps", bm, m_steel, "SmoothPlastic", c_steel, smooth=True))

    # 5. Desktop Charcoal Fume Extractor (X=+0.82, Z>=0)
    fx0 = 0.82
    bm = bmesh.new()
    add_box(bm, (0.20, 0.15, 0.21), (fx0, 0, 0.105), bevel=0.008)
    objs.append(new_mesh_obj("Fume_Body", bm, m_steel, "Metal", c_steel))

    bm = bmesh.new()
    add_box(bm, (0.16, 0.020, 0.16), (fx0, -0.072, 0.115), bevel=0.004)
    objs.append(new_mesh_obj("Fume_Filter", bm, m_seat, "Fabric", c_leather))

    # 6. 5 Storage Organizer Bins for Workbench Upper Shelf (X=+1.35, Z>=0)
    bx0 = 1.35
    bin_colors = [("Bins_Blue", m_blue, c_blue), ("Bins_Red", m_red, c_red), ("Bins_Green", m_green, c_green)]
    for idx, (bname, bmat, bcol) in enumerate(bin_colors):
        bm = bmesh.new()
        for copy_i in (0, 1) if idx < 2 else (0,):
            pos_idx = idx + copy_i * 2 if idx < 2 else 4
            ox = bx0 + (pos_idx - 2) * 0.135
            add_box(bm, (0.115, 0.18, 0.095), (ox, 0, 0.048), bevel=0.004)
            add_box(bm, (0.08, 0.02, 0.022), (ox, -0.088, 0.06), bevel=0.002)
        objs.append(new_mesh_obj(bname, bm, bmat, "SmoothPlastic", bcol))

    # 7. Workshop Stool (X=+2.15, Z: 0..0.64)
    stx = 2.15
    bm = bmesh.new()
    add_cyl(bm, 0.030, 0.34, 14, (stx, 0, 0.42))
    for k in range(5):
        ang = k * (2 * math.pi / 5)
        ex = stx + math.cos(ang) * 0.26
        ey = math.sin(ang) * 0.26
        add_strut(bm, (stx, 0, 0.25), (ex, ey, 0.04), radius=0.018)
        add_cyl(bm, 0.024, 0.026, 10, (ex, ey, 0.015))
    # Footrest ring segments
    for k in range(10):
        a1 = k * (2 * math.pi / 10)
        a2 = (k + 1) * (2 * math.pi / 10)
        add_strut(
            bm,
            (stx + math.cos(a1) * 0.18, math.sin(a1) * 0.18, 0.22),
            (stx + math.cos(a2) * 0.18, math.sin(a2) * 0.18, 0.22),
            radius=0.011,
            joint_ends=False,
        )
    objs.append(new_mesh_obj("Stool_Frame", bm, m_steel, "Metal", c_steel, smooth=True))

    bm = bmesh.new()
    add_cyl(bm, 0.195, 0.075, 20, (stx, 0, 0.61), bevel_caps=0.016)
    objs.append(new_mesh_obj("Stool_Seat", bm, m_seat, "Leather", c_leather, smooth=True))

    return export_glb(objs, "tf_workbench_props.glb", {
        "expectedHeightStuds": 2.3,
        "asymmetricFeature": "Packed props along X axis: LampFixed(-1.2), Peg(-0.5), Spool(+0.15), Chem(+0.45), Fume(+0.82), Bins(+1.35), Stool(+2.15)",
    })


# ---------------------------------------------------------
# 5. tf_garage_props.glb (Breaker panel, Trash bin, Crates)
# ---------------------------------------------------------
def build_garage_props():
    clear_scene()
    c_grey = (124, 134, 148)
    c_dark = (36, 40, 48)
    c_red = (214, 48, 48)
    c_blue = (36, 108, 198)
    c_cardboard = (164, 128, 86)

    m_grey = make_mat("GP_Grey", c_grey, 0.6, 0.42)
    m_dark = make_mat("GP_Dark", c_dark, 0.4, 0.5)
    m_red = make_mat("GP_Red", c_red, 0.1, 0.4)
    m_blue = make_mat("GP_Blue", c_blue, 0.05, 0.45)
    m_card = make_mat("GP_Card", c_cardboard, 0.0, 0.78)

    objs = []

    # 1. Electrical Breaker Panel (X = -0.90)
    bx = -0.90
    bm = bmesh.new()
    add_box(bm, (0.52, 0.14, 0.72), (bx, 0, 0.36), bevel=0.010)
    add_box(bm, (0.44, 0.025, 0.62), (bx, -0.072, 0.36), bevel=0.004)
    objs.append(new_mesh_obj("Breaker_Body", bm, m_grey, "Metal", c_grey))

    bm = bmesh.new()
    add_box(bm, (0.34, 0.020, 0.24), (bx, -0.082, 0.26), bevel=0.003)
    for sx in (-0.11, -0.05, 0.01, 0.07, 0.13):
        add_box(bm, (0.036, 0.024, 0.055), (bx + sx, -0.092, 0.26), bevel=0.002)
    objs.append(new_mesh_obj("Breaker_Switches", bm, m_dark, "SmoothPlastic", c_dark))

    bm = bmesh.new()
    add_box(bm, (0.06, 0.030, 0.08), (bx - 0.12, -0.094, 0.43), bevel=0.003) # main red breaker
    objs.append(new_mesh_obj("Breaker_MainRed", bm, m_red, "SmoothPlastic", c_red))

    # 2. Metal Workshop Trash Bin (X = -0.20)
    tx = -0.20
    bm = bmesh.new()
    add_cyl(bm, 0.16, 0.38, 16, (tx, 0, 0.19), radius2=0.13, bevel_caps=0.006)
    objs.append(new_mesh_obj("Trash_Body", bm, m_dark, "Metal", c_dark, smooth=True))

    bm = bmesh.new()
    add_cyl(bm, 0.168, 0.026, 16, (tx, 0, 0.385))
    objs.append(new_mesh_obj("Trash_Rim", bm, m_grey, "Metal", c_grey, smooth=True))

    # 3. Blue ESD Storage Tote Crate (X = +0.45)
    cx = 0.45
    bm = bmesh.new()
    add_box(bm, (0.48, 0.36, 0.24), (cx, 0, 0.12), bevel=0.010)
    add_box(bm, (0.51, 0.38, 0.032), (cx, 0, 0.248), bevel=0.006)
    objs.append(new_mesh_obj("CrateBlue_Body", bm, m_blue, "SmoothPlastic", c_blue))

    # 4. Sealed Shipping Cardboard Box (X = +1.10)
    kx = 1.10
    bm = bmesh.new()
    add_box(bm, (0.44, 0.38, 0.30), (kx, 0, 0.15), bevel=0.006)
    objs.append(new_mesh_obj("CrateCard_Body", bm, m_card, "Cardboard", c_cardboard))

    bm = bmesh.new()
    add_box(bm, (0.445, 0.065, 0.020), (kx, 0, 0.302)) # packing tape
    objs.append(new_mesh_obj("CrateCard_Tape", bm, m_grey, "Plastic", c_grey))

    return export_glb(objs, "tf_garage_props.glb", {
        "expectedHeightStuds": 2.5,
        "asymmetricFeature": "Packed along X: Breaker(-0.9), TrashBin(-0.2), BlueCrate(+0.45), Cardboard(+1.10)",
    })


def main():
    manifest = {
        "tf_pc_workstation": build_pc_workstation(),
        "tf_office_chair": build_office_chair(),
        "tf_lab_psu_scope": build_lab_psu_scope(),
        "tf_workbench_props": build_workbench_props(),
        "tf_garage_props": build_garage_props(),
    }
    manifest_path = os.path.join(OUT_DIR, "manifest_workspace.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print("EXPORTED_WORKSPACE_OK", manifest_path)


if __name__ == "__main__":
    main()
