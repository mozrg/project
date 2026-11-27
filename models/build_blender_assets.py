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
    sx, sy, sz = size
    mat = Matrix.Translation(Vector(center))
    if rot_euler:
        mat = mat @ Euler(rot_euler).to_matrix().to_4x4()
    mat = mat @ Matrix.Diagonal((sx, sy, sz, 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=mat)
    verts = ret["verts"]
    if bevel > 0:
        edges = list({e for v in verts for e in v.link_edges})
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=2, affect='EDGES')
    return verts


def add_cyl(bm, radius, depth, segs=20, center=(0, 0, 0), rot_euler=None, bevel_caps=0.0):
    mat = Matrix.Translation(Vector(center))
    if rot_euler:
        mat = mat @ Euler(rot_euler).to_matrix().to_4x4()
    ret = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=radius,
        radius2=radius,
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
                    if abs(n1.dot(n2)) < 0.35:
                        cap_edges.append(e)
        if cap_edges:
            bmesh.ops.bevel(bm, geom=list(set(cap_edges)), offset=bevel_caps, segments=2, affect='EDGES')
    return verts


def join_parts(parts, name):
    if len(parts) == 1:
        parts[0].name = name
        return parts[0]
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = name
    return obj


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
# 1. tf_workbench.glb (Blender Z-up: X width, Y depth, Z height)
# ---------------------------------------------------------
def build_workbench():
    clear_scene()
    c_steel = (50, 56, 66)
    c_cab = (34, 38, 46)
    c_drawer = (46, 52, 62)
    c_wood = (128, 92, 60)
    c_mat = (22, 64, 88)
    c_tray = (160, 170, 184)
    c_lamp = (38, 42, 48)
    c_bulb = (255, 224, 175)

    m_steel = make_mat("WB_Steel", c_steel, 0.75, 0.38)
    m_cab = make_mat("WB_Cab", c_cab, 0.35, 0.55)
    m_drawer = make_mat("WB_Drawer", c_drawer, 0.45, 0.45)
    m_wood = make_mat("WB_Wood", c_wood, 0.0, 0.58)
    m_mat = make_mat("WB_Mat", c_mat, 0.0, 0.72)
    m_tray = make_mat("WB_Tray", c_tray, 0.85, 0.28)
    m_lamp = make_mat("WB_Lamp", c_lamp, 0.65, 0.35)
    m_bulb = make_mat("WB_Bulb", c_bulb, 0.0, 0.2)

    objs = []

    # Steel legs & frame (Z: 0..0.85m, X: -1.15..1.15m, Y: -0.52..0.52m)
    bm = bmesh.new()
    for lx in (-1.08, 1.08):
        for ly in (-0.46, 0.46):
            add_box(bm, (0.07, 0.07, 0.84), (lx, ly, 0.42), bevel=0.008)
            add_cyl(bm, 0.045, 0.025, 12, (lx, ly, 0.0125))
    add_box(bm, (2.16, 0.05, 0.05), (0, 0.46, 0.16), bevel=0.005)
    add_box(bm, (0.05, 0.92, 0.05), (-1.08, 0, 0.16), bevel=0.005)
    add_box(bm, (0.05, 0.92, 0.05), (1.08, 0, 0.16), bevel=0.005)
    add_box(bm, (2.16, 0.05, 0.05), (0, -0.46, 0.80), bevel=0.005)
    add_box(bm, (2.16, 0.05, 0.05), (0, 0.46, 0.80), bevel=0.005)
    # Back pegboard posts & panel (Y = +0.47, Z: 0.90..1.55)
    add_box(bm, (0.05, 0.05, 0.72), (-1.05, 0.48, 1.24), bevel=0.006)
    add_box(bm, (0.05, 0.05, 0.72), (1.05, 0.48, 1.24), bevel=0.006)
    add_box(bm, (2.12, 0.03, 0.56), (0, 0.48, 1.26), bevel=0.006)
    # Top tool shelf on back
    add_box(bm, (2.10, 0.20, 0.03), (0, 0.39, 1.54), bevel=0.005)
    objs.append(new_mesh_obj("WB_Frame", bm, m_steel, "Metal", c_steel))

    # Left drawer cabinet (-X side)
    bm = bmesh.new()
    add_box(bm, (0.56, 0.84, 0.62), (-0.75, 0.0, 0.51), bevel=0.01)
    objs.append(new_mesh_obj("WB_Cabinet", bm, m_cab, "Metal", c_cab))

    bm = bmesh.new()
    for dz in (0.31, 0.51, 0.71):
        add_box(bm, (0.50, 0.03, 0.16), (-0.75, -0.425, dz), bevel=0.008)
        add_box(bm, (0.18, 0.025, 0.02), (-0.75, -0.45, dz), bevel=0.004)
    objs.append(new_mesh_obj("WB_Drawers", bm, m_drawer, "Metal", c_drawer))

    # Oak tabletop (Z: 0.84..0.90m)
    bm = bmesh.new()
    add_box(bm, (2.34, 1.08, 0.065), (0, 0, 0.872), bevel=0.012)
    objs.append(new_mesh_obj("WB_Top", bm, m_wood, "WoodPlanks", c_wood))

    # Antistatic silicone mat in center (X: -0.42..0.48)
    bm = bmesh.new()
    add_box(bm, (0.94, 0.62, 0.012), (0.04, -0.05, 0.910), bevel=0.004)
    # Raised border strips around mat
    add_box(bm, (0.94, 0.025, 0.018), (0.04, 0.25, 0.915), bevel=0.003)
    add_box(bm, (0.94, 0.025, 0.018), (0.04, -0.35, 0.915), bevel=0.003)
    add_box(bm, (0.025, 0.62, 0.018), (-0.42, -0.05, 0.915), bevel=0.003)
    add_box(bm, (0.025, 0.62, 0.018), (0.50, -0.05, 0.915), bevel=0.003)
    objs.append(new_mesh_obj("WB_Mat", bm, m_mat, "Plastic", c_mat))

    # Steel magnetic parts tray to the left of mat (X: -0.82)
    bm = bmesh.new()
    add_box(bm, (0.52, 0.56, 0.014), (-0.78, -0.04, 0.911), bevel=0.004)
    add_box(bm, (0.52, 0.02, 0.028), (-0.78, 0.23, 0.918), bevel=0.004)
    add_box(bm, (0.52, 0.02, 0.028), (-0.78, -0.31, 0.918), bevel=0.004)
    add_box(bm, (0.02, 0.56, 0.028), (-1.03, -0.04, 0.918), bevel=0.004)
    add_box(bm, (0.02, 0.56, 0.028), (-0.53, -0.04, 0.918), bevel=0.004)
    objs.append(new_mesh_obj("WB_Tray", bm, m_tray, "Metal", c_tray))

    # Articulated Desk Lamp on right back corner (+X)
    bm = bmesh.new()
    add_cyl(bm, 0.085, 0.03, 18, (0.86, 0.34, 0.92))
    add_cyl(bm, 0.018, 0.42, 12, (0.86, 0.28, 1.12), Vector((-0.25, 0, 0)))
    add_cyl(bm, 0.016, 0.46, 12, (0.66, 0.14, 1.38), Vector((0.35, 0.85, 0)))
    objs.append(new_mesh_obj("WB_LampArm", bm, m_lamp, "Metal", c_lamp, smooth=True))

    bm = bmesh.new()
    add_box(bm, (0.34, 0.14, 0.055), (0.45, 0.06, 1.44), bevel=0.012, rot_euler=Vector((0.28, -0.15, 0)))
    objs.append(new_mesh_obj("WB_LampShade", bm, m_lamp, "Metal", c_lamp))

    bm = bmesh.new()
    add_box(bm, (0.28, 0.09, 0.015), (0.45, 0.055, 1.415), bevel=0.003, rot_euler=Vector((0.28, -0.15, 0)))
    objs.append(new_mesh_obj("WB_LampBulb", bm, m_bulb, "Neon", c_bulb))

    return export_glb(objs, "tf_workbench.glb", {
        "expectedHeightStuds": 5.6,
        "asymmetricFeature": "Cabinet on -X, Lamp on +X, Front facing -Y (in Blender)",
    })


# ---------------------------------------------------------
# 2. tf_solder_station.glb
# ---------------------------------------------------------
def build_solder_station():
    clear_scene()
    c_body = (44, 54, 72)
    c_screen = (16, 20, 28)
    c_knob = (175, 185, 200)
    c_switch = (210, 58, 58)
    c_stand = (65, 72, 84)

    objs = []
    bm = bmesh.new()
    add_box(bm, (0.26, 0.30, 0.16), (0, 0, 0.08), bevel=0.015)
    add_box(bm, (0.24, 0.06, 0.13), (0, -0.15, 0.075), bevel=0.008, rot_euler=Vector((0.22, 0, 0)))
    objs.append(new_mesh_obj("SS_Body", bm, make_mat("SS_Body", c_body, 0.3, 0.45), "Metal", c_body))

    bm = bmesh.new()
    add_box(bm, (0.14, 0.015, 0.07), (-0.03, -0.175, 0.095), bevel=0.003, rot_euler=Vector((0.22, 0, 0)))
    objs.append(new_mesh_obj("SS_Display", bm, make_mat("SS_Scr", c_screen, 0.1, 0.2), "SmoothPlastic", c_screen))

    bm = bmesh.new()
    add_cyl(bm, 0.026, 0.028, 18, (0.075, -0.178, 0.085), Vector((math.pi / 2 + 0.22, 0, 0)), bevel_caps=0.004)
    objs.append(new_mesh_obj("SS_Knob", bm, make_mat("SS_Knob", c_knob, 0.85, 0.25), "Metal", c_knob, smooth=True))

    bm = bmesh.new()
    add_box(bm, (0.025, 0.02, 0.035), (-0.09, -0.17, 0.045), bevel=0.003)
    objs.append(new_mesh_obj("SS_Switch", bm, make_mat("SS_Sw", c_switch, 0.0, 0.35), "Plastic", c_switch))

    bm = bmesh.new()
    add_box(bm, (0.14, 0.18, 0.02), (0.23, 0, 0.01), bevel=0.005)
    add_cyl(bm, 0.032, 0.14, 14, (0.23, 0.02, 0.085), Vector((-0.45, 0, 0)), bevel_caps=0.003)
    objs.append(new_mesh_obj("SS_Stand", bm, make_mat("SS_St", c_stand, 0.75, 0.35), "Metal", c_stand))

    return export_glb(objs, "tf_solder_station.glb", {
        "expectedHeightStuds": 0.75,
        "asymmetricFeature": "Stand on +X, Front display facing -Y",
    })


# ---------------------------------------------------------
# 3. tf_solder_iron.glb (Oriented along +X; IronTip at +X)
# ---------------------------------------------------------
def build_solder_iron():
    clear_scene()
    c_handle = (52, 130, 215)
    c_grip = (26, 28, 34)
    c_barrel = (190, 198, 210)
    c_tip = (210, 175, 135)

    objs = []
    # Handle (-0.22..0.04 along X)
    bm = bmesh.new()
    add_cyl(bm, 0.022, 0.22, 16, (-0.11, 0, 0), Vector((0, math.pi / 2, 0)), bevel_caps=0.004)
    objs.append(new_mesh_obj("IronHandle", bm, make_mat("Iron_H", c_handle, 0.0, 0.45), "Plastic", c_handle, smooth=True))

    # Ergonomic dark grip collar
    bm = bmesh.new()
    add_cyl(bm, 0.027, 0.065, 16, (-0.01, 0, 0), Vector((0, math.pi / 2, 0)), bevel_caps=0.005)
    objs.append(new_mesh_obj("IronGrip", bm, make_mat("Iron_G", c_grip, 0.0, 0.75), "Plastic", c_grip, smooth=True))

    # Steel barrel (0.02..0.18 along X)
    bm = bmesh.new()
    add_cyl(bm, 0.011, 0.16, 14, (0.10, 0, 0), Vector((0, math.pi / 2, 0)), bevel_caps=0.002)
    add_cyl(bm, 0.015, 0.018, 14, (0.04, 0, 0), Vector((0, math.pi / 2, 0)))
    objs.append(new_mesh_obj("IronBarrel", bm, make_mat("Iron_B", c_barrel, 0.9, 0.22), "Metal", c_barrel, smooth=True))

    # Conical tip (0.18..0.24 along X) — turns Neon orange on heat!
    bm = bmesh.new()
    mat = Matrix.Translation(Vector((0.21, 0, 0))) @ Euler((0, math.pi / 2, 0)).to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=14, radius1=0.010, radius2=0.002, depth=0.065, matrix=mat)
    objs.append(new_mesh_obj("IronTip", bm, make_mat("Iron_T", c_tip, 0.92, 0.2), "Metal", c_tip, smooth=True))

    return export_glb(objs, "tf_solder_iron.glb", {
        "expectedLengthStuds": 1.35,
        "axis": "Length along X; IronTip at +X",
        "asymmetricFeature": "IronTip cone at +X",
    })


# ---------------------------------------------------------
# 4. tf_multimeter.glb
# ---------------------------------------------------------
def build_multimeter():
    clear_scene()
    c_yellow = (232, 174, 34)
    c_body = (34, 38, 46)
    c_lcd = (138, 168, 146)
    c_dial = (24, 26, 32)
    c_jacks = (185, 50, 50)

    objs = []
    bm = bmesh.new()
    add_box(bm, (0.18, 0.30, 0.055), (0, 0, 0.0275), bevel=0.014)
    objs.append(new_mesh_obj("MeterBumper", bm, make_mat("MM_Y", c_yellow, 0.0, 0.62), "Plastic", c_yellow))

    bm = bmesh.new()
    add_box(bm, (0.155, 0.275, 0.06), (0, 0, 0.031), bevel=0.008)
    objs.append(new_mesh_obj("MeterBody", bm, make_mat("MM_B", c_body, 0.1, 0.5), "SmoothPlastic", c_body))

    bm = bmesh.new()
    add_box(bm, (0.125, 0.085, 0.01), (0, -0.078, 0.061), bevel=0.002)
    objs.append(new_mesh_obj("MeterLCD", bm, make_mat("MM_L", c_lcd, 0.0, 0.2), "SmoothPlastic", c_lcd))

    bm = bmesh.new()
    add_cyl(bm, 0.046, 0.016, 22, (0, 0.018, 0.065), bevel_caps=0.003)
    add_box(bm, (0.014, 0.075, 0.014), (0, 0.018, 0.075), bevel=0.003)
    objs.append(new_mesh_obj("MeterDial", bm, make_mat("MM_D", c_dial, 0.1, 0.4), "Plastic", c_dial))

    bm = bmesh.new()
    for jx in (-0.042, 0.0, 0.042):
        add_cyl(bm, 0.013, 0.014, 14, (jx, 0.105, 0.060))
    objs.append(new_mesh_obj("MeterJacks", bm, make_mat("MM_J", c_jacks, 0.4, 0.35), "Metal", c_jacks))

    return export_glb(objs, "tf_multimeter.glb", {
        "expectedHeightStuds": 0.28,
        "expectedLengthStuds": 1.45,
        "asymmetricFeature": "MeterLCD at -Y top, MeterJacks at +Y bottom",
    })


# ---------------------------------------------------------
# 5. tf_pcb_powerbank.glb (0.64m x 0.40m -> 2.4 x 1.5 studs)
# ---------------------------------------------------------
def build_pcb():
    clear_scene()
    c_pcb = (22, 102, 54)
    c_gold = (224, 184, 72)
    c_silk = (232, 238, 236)

    objs = []
    bm = bmesh.new()
    add_box(bm, (0.64, 0.40, 0.022), (0, 0, 0.011), bevel=0.004)
    objs.append(new_mesh_obj("PCB_Substrate", bm, make_mat("PCB_G", c_pcb, 0.05, 0.36), "SmoothPlastic", c_pcb))

    bm = bmesh.new()
    for hx in (-0.29, 0.29):
        for hy in (-0.17, 0.17):
            add_cyl(bm, 0.018, 0.025, 14, (hx, hy, 0.011))
    # Subtle trace ribs
    add_box(bm, (0.36, 0.012, 0.004), (-0.05, 0.06, 0.023))
    add_box(bm, (0.36, 0.012, 0.004), (-0.05, -0.06, 0.023))
    add_box(bm, (0.012, 0.20, 0.004), (0.12, 0.0, 0.023))
    objs.append(new_mesh_obj("PCB_Copper", bm, make_mat("PCB_Au", c_gold, 0.92, 0.22), "Metal", c_gold))

    bm = bmesh.new()
    # Silkscreen outline boxes for 2 batteries (left), IC (center), USB-C (right edge)
    add_box(bm, (0.23, 0.006, 0.002), (-0.15, 0.135, 0.0225))
    add_box(bm, (0.23, 0.006, 0.002), (-0.15, -0.135, 0.0225))
    add_box(bm, (0.11, 0.006, 0.002), (0.12, 0.06, 0.0225))
    add_box(bm, (0.11, 0.006, 0.002), (0.12, -0.06, 0.0225))
    objs.append(new_mesh_obj("PCB_Silkscreen", bm, make_mat("PCB_S", c_silk, 0.0, 0.5), "SmoothPlastic", c_silk))

    return export_glb(objs, "tf_pcb_powerbank.glb", {
        "expectedWidthStuds": 2.4,
        "expectedDepthStuds": 1.5,
        "asymmetricFeature": "Battery silkscreen on -X, traces to +X",
    })


# ---------------------------------------------------------
# 6. tf_components_pack.glb (5 realistic components spaced cleanly along X)
# ---------------------------------------------------------
def build_components_pack():
    clear_scene()
    c_blue = (36, 118, 212)
    c_white = (240, 242, 246)
    c_metal = (205, 212, 222)
    c_ic = (24, 26, 30)
    c_navy = (26, 48, 92)
    c_stripe = (218, 226, 238)
    c_gold = (225, 185, 76)
    c_rock = (118, 122, 128)

    objs = []

    # 1) Battery 18650 centered around (-1.6, 0, 0) along X; + cap at +X!
    bx = -1.6
    bm = bmesh.new()
    add_cyl(bm, 0.032, 0.19, 18, (bx - 0.006, 0, 0.032), Vector((0, math.pi / 2, 0)), bevel_caps=0.004)
    objs.append(new_mesh_obj("Comp_Battery18650_Body", bm, make_mat("C_Bat", c_blue, 0.1, 0.35), "SmoothPlastic", c_blue, smooth=True))

    bm = bmesh.new()
    add_cyl(bm, 0.031, 0.022, 18, (bx + 0.092, 0, 0.032), Vector((0, math.pi / 2, 0)))
    objs.append(new_mesh_obj("Comp_Battery18650_Ring", bm, make_mat("C_W", c_white, 0.0, 0.5), "Plastic", c_white, smooth=True))

    bm = bmesh.new()
    add_cyl(bm, 0.018, 0.020, 16, (bx + 0.104, 0, 0.032), Vector((0, math.pi / 2, 0)), bevel_caps=0.002)
    objs.append(new_mesh_obj("Comp_Battery18650_Cap", bm, make_mat("C_Met", c_metal, 0.92, 0.2), "Metal", c_metal, smooth=True))

    # 2) Controller IC centered around (-0.8, 0, 0)
    ix = -0.8
    bm = bmesh.new()
    add_box(bm, (0.095, 0.095, 0.026), (ix, 0, 0.016), bevel=0.003)
    objs.append(new_mesh_obj("Comp_ControllerIC_Body", bm, make_mat("C_IC", c_ic, 0.05, 0.4), "SmoothPlastic", c_ic))

    bm = bmesh.new()
    for p in (-0.03, -0.01, 0.01, 0.03):
        add_box(bm, (0.022, 0.012, 0.018), (ix - 0.055, p, 0.010))
        add_box(bm, (0.022, 0.012, 0.018), (ix + 0.055, p, 0.010))
        add_box(bm, (0.012, 0.022, 0.018), (ix + p, -0.055, 0.010))
        add_box(bm, (0.012, 0.022, 0.018), (ix + p, 0.055, 0.010))
    objs.append(new_mesh_obj("Comp_ControllerIC_Pins", bm, make_mat("C_Met", c_metal, 0.92, 0.2), "Metal", c_metal))

    # 3) Electrolytic Capacitor centered around (0.0, 0, 0); silver minus stripe on -X side!
    cx = 0.0
    bm = bmesh.new()
    add_cyl(bm, 0.032, 0.085, 18, (cx, 0, 0.045), bevel_caps=0.004)
    objs.append(new_mesh_obj("Comp_Capacitor_Body", bm, make_mat("C_Cap", c_navy, 0.1, 0.35), "SmoothPlastic", c_navy, smooth=True))

    bm = bmesh.new()
    add_box(bm, (0.018, 0.024, 0.076), (cx - 0.026, 0, 0.044), bevel=0.002)
    objs.append(new_mesh_obj("Comp_Capacitor_Stripe", bm, make_mat("C_Str", c_stripe, 0.65, 0.3), "Metal", c_stripe))

    bm = bmesh.new()
    add_cyl(bm, 0.029, 0.018, 18, (cx, 0, 0.088))
    objs.append(new_mesh_obj("Comp_Capacitor_Top", bm, make_mat("C_Met", c_metal, 0.92, 0.2), "Metal", c_metal, smooth=True))

    # 4) USB-C Port centered around (0.8, 0, 0)
    ux = 0.8
    bm = bmesh.new()
    add_box(bm, (0.085, 0.095, 0.038), (ux, 0, 0.019), bevel=0.008)
    add_box(bm, (0.018, 0.020, 0.018), (ux - 0.02, -0.052, 0.009))
    add_box(bm, (0.018, 0.020, 0.018), (ux - 0.02, 0.052, 0.009))
    objs.append(new_mesh_obj("Comp_USBC_Shell", bm, make_mat("C_Met", c_metal, 0.92, 0.2), "Metal", c_metal))

    bm = bmesh.new()
    add_box(bm, (0.045, 0.06, 0.020), (ux + 0.025, 0, 0.019), bevel=0.002)
    objs.append(new_mesh_obj("Comp_USBC_Tongue", bm, make_mat("C_Au", c_gold, 0.85, 0.25), "Metal", c_gold))

    # 5) Scam Rock centered around (1.6, 0, 0)
    rx = 1.6
    bm = bmesh.new()
    ret = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.062, matrix=Matrix.Translation(Vector((rx, 0, 0.048))))
    for i, v in enumerate(ret["verts"]):
        jitter = 0.82 + 0.34 * ((math.sin(i * 2.3) + 1.0) * 0.5)
        offset = v.co - Vector((rx, 0, 0.048))
        v.co = Vector((rx, 0, 0.048)) + Vector((offset.x * jitter, offset.y * (1.1 - 0.2 * math.cos(i)), offset.z * 0.72 * jitter))
    objs.append(new_mesh_obj("Comp_Rock_Mesh", bm, make_mat("C_Rock", c_rock, 0.0, 0.9), "Rock", c_rock, smooth=False))

    return export_glb(objs, "tf_components_pack.glb", {
        "note": "Multi-component pack split into 5 Models in ReplicatedStorage.Shared.Assets.Components",
        "expectedHeightsStuds": {
            "Battery18650": 0.24,
            "ControllerIC": 0.10,
            "Capacitor": 0.36,
            "USBC": 0.16,
            "Rock": 0.35,
        },
        "asymmetricFeature": "Battery at -X, Rock at +X",
    })


def main():
    manifest = {
        "workbench": build_workbench(),
        "solder_station": build_solder_station(),
        "solder_iron": build_solder_iron(),
        "multimeter": build_multimeter(),
        "pcb_powerbank": build_pcb(),
        "components_pack": build_components_pack(),
    }
    manifest_path = os.path.join(OUT_DIR, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print("DONE_EXPORT:", manifest_path)


if __name__ == "__main__":
    main()
