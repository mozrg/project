import bpy
import bmesh
import math
import json
import os
from mathutils import Vector, Matrix, Euler

TEX_V5 = r"C:\Users\Miver\OneDrive\Документы\GitHub\project\models\textures_v5"
TEX_V4 = r"C:\Users\Miver\OneDrive\Документы\GitHub\project\models\textures_v4"
TEX_V3 = r"C:\Users\Miver\OneDrive\Документы\GitHub\project\models\textures_v3"
OUT_DIR = r"C:\Users\Miver\OneDrive\Документы\GitHub\project\models"
RENDER_DIR = r"C:\Users\Miver\OneDrive\Документы\GitHub\project\models\renders_v5"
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
        bsdf.inputs["Emission Strength"].default_value = 0.90
    return mat


def find_tex(filename):
    for d in (TEX_V5, TEX_V4, TEX_V3):
        p = os.path.join(d, filename)
        if os.path.exists(p):
            return p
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


def add_lathe_x(bm, x_rad_pairs, offset=(0, 0, 0), segs=20, uv_pt=(0.5, 0.5), flute_amp=0.0, flute_n=0):
    uv = ensure_uv_layer(bm)
    ox, oy, oz = offset
    rings = []
    for xpos, rad in x_rad_pairs:
        ring = []
        for k in range(segs):
            a = (2.0 * math.pi * k) / segs
            r = rad * (1.0 + flute_amp * math.cos(flute_n * a)) if flute_n > 0 else rad
            ring.append(bm.verts.new((ox + xpos, oy + math.cos(a) * r, oz + math.sin(a) * r)))
        rings.append(ring)
    faces = []
    for i in range(len(rings) - 1):
        for k in range(segs):
            nk = (k + 1) % segs
            faces.append(bm.faces.new((rings[i][k], rings[i][nk], rings[i + 1][nk], rings[i + 1][k])))
    faces.append(bm.faces.new(list(reversed(rings[0]))))
    faces.append(bm.faces.new(rings[-1]))
    for f in faces:
        for l in f.loops:
            l[uv].uv = uv_pt
    return faces


def add_lathe_z(bm, z_rad_pairs, offset=(0, 0, 0), segs=20, uv_pt=(0.5, 0.5), flute_amp=0.0, flute_n=0):
    uv = ensure_uv_layer(bm)
    ox, oy, oz = offset
    rings = []
    for zpos, rad in z_rad_pairs:
        ring = []
        for k in range(segs):
            a = (2.0 * math.pi * k) / segs
            r = rad * (1.0 + flute_amp * math.cos(flute_n * a)) if flute_n > 0 else rad
            ring.append(bm.verts.new((ox + math.cos(a) * r, oy + math.sin(a) * r, oz + zpos)))
        rings.append(ring)
    faces = []
    for i in range(len(rings) - 1):
        for k in range(segs):
            nk = (k + 1) % segs
            faces.append(bm.faces.new((rings[i][k], rings[i][nk], rings[i + 1][nk], rings[i + 1][k])))
    faces.append(bm.faces.new(list(reversed(rings[0]))))
    faces.append(bm.faces.new(rings[-1]))
    for f in faces:
        for l in f.loops:
            l[uv].uv = uv_pt
    return faces


def add_prism_extrude(bm, pts_2d, z0, z1, uv_top=None, uv_side=(0.1, 0.1)):
    uv = ensure_uv_layer(bm)
    bot = [bm.verts.new((x, y, z0)) for x, y in pts_2d]
    top = [bm.verts.new((x, y, z1)) for x, y in pts_2d]
    n = len(pts_2d)
    f_bot = bm.faces.new(list(reversed(bot)))
    f_top = bm.faces.new(top)
    sides = []
    for i in range(n):
        ni = (i + 1) % n
        sides.append(bm.faces.new((bot[i], bot[ni], top[ni], top[i])))
    for l in f_bot.loops:
        l[uv].uv = uv_side
    if uv_top:
        ux0, uy0, uw, uh, u0, v0, u1, v1 = uv_top
        for l in f_top.loops:
            tx = max(0.0, min(1.0, (l.vert.co.x - ux0) / uw))
            ty = max(0.0, min(1.0, (l.vert.co.y - uy0) / uh))
            l[uv].uv = (u0 + tx * (u1 - u0), v0 + ty * (v1 - v0))
    else:
        for l in f_top.loops:
            l[uv].uv = uv_side
    for f in sides:
        for l in f.loops:
            l[uv].uv = uv_side
    return f_top, sides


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
# 1. 4 NEW COMPONENTS v5 (SMDFuse @ -1.2, GaNFet @ -0.4, TransformerHF @ +0.4, GyroIMU @ +1.2)
# ---------------------------------------------------------
def build_components_v5():
    clear_scene()
    m_fuse = make_pbr_mat("Mat_SMDFuse_v5", "comp_smbfuse_v5")
    m_gan = make_pbr_mat("Mat_GaNFet_v5", "comp_ganfet_v5")
    m_tr = make_pbr_mat("Mat_TransHF_v5", "comp_transhf_v5")
    m_imu = make_pbr_mat("Mat_GyroIMU_v5", "comp_gyro_v5")
    objs = []

    # 1) SMDFuse 2410 (fx = -1.2)
    fx = -1.2
    bm = bmesh.new()
    uv = ensure_uv_layer(bm)
    add_box_uv(bm, (0.048, 0.032, 0.028), (fx, 0, 0.0155), bevel=0.0022, segs=2, uv_rect=(0.03, 0.05, 0.58, 0.95))
    clean_bmesh(bm)
    for f in bm.faces:
        if f.normal.z > 0.7:
            for l in f.loops:
                tx = (l.vert.co.x - (fx - 0.024)) / 0.048
                ty = (l.vert.co.y + 0.016) / 0.032
                l[uv].uv = (0.03 + max(0, min(1, tx)) * 0.55, 0.14 + max(0, min(1, ty)) * 0.72)
        else:
            for l in f.loops:
                l[uv].uv = (0.10, 0.10)
    objs.append(new_mesh_obj("Comp_SMDFuse_Body", bm, m_fuse, "SmoothPlastic"))

    bm = bmesh.new()
    for cx in (fx - 0.028, fx + 0.028):
        add_box_uv(bm, (0.016, 0.0355, 0.0315), (cx, 0, 0.016), bevel=0.0020, segs=2, uv_rect=(0.68, 0.15, 0.95, 0.85))
        # Bottom solder foot lip reaching z = 0.000
        add_box_uv(bm, (0.019, 0.036, 0.004), (cx + (0.002 if cx < fx else -0.002), 0, 0.002), bevel=0.0006, uv_rect=(0.68, 0.15, 0.95, 0.85))
    objs.append(new_mesh_obj("Comp_SMDFuse_Caps", bm, m_fuse, "Metal"))

    # 2) GaNFet (gx = -0.4; Chamfered TOLL / GaNPX power switch + metallic thermal pad + wing leads)
    gx = -0.4
    bm = bmesh.new()
    hw, hd, ch = 0.046, 0.049, 0.015
    # 7-point polygon w/ crisp 45 deg Pin-1 chamfer at (-X, +Y)
    poly_gan = [
        (gx - hw, -hd + 0.004),
        (gx + hw - 0.004, -hd),
        (gx + hw, -hd + 0.004),
        (gx + hw, hd - 0.004),
        (gx + hw - 0.004, hd),
        (gx - hw + ch, hd),
        (gx - hw, hd - ch),
    ]
    add_prism_extrude(bm, poly_gan, 0.003, 0.021, uv_top=(gx - hw, -hd, 2 * hw, 2 * hd, 0.02, 0.04, 0.58, 0.96), uv_side=(0.30, 0.10))
    # Stepped beveled upper crown cap
    poly_cap = [
        (gx - hw + 0.005, -hd + 0.007),
        (gx + hw - 0.005, -hd + 0.005),
        (gx + hw - 0.005, hd - 0.005),
        (gx - hw + ch + 0.002, hd - 0.005),
        (gx - hw + 0.005, hd - ch - 0.002),
    ]
    add_prism_extrude(bm, poly_cap, 0.021, 0.026, uv_top=(gx - hw, -hd, 2 * hw, 2 * hd, 0.02, 0.04, 0.58, 0.96), uv_side=(0.30, 0.10))
    objs.append(new_mesh_obj("Comp_GaNFet_Body", bm, m_gan, "SmoothPlastic"))

    bm = bmesh.new()
    # Recessed brushed-nickel top thermal tab shifted right (+X) so GS66508T laser print is 100% clear!
    add_box_uv(bm, (0.022, 0.068, 0.0035), (gx + 0.029, 0.0, 0.027), bevel=0.001, uv_rect=(0.68, 0.55, 0.96, 0.95))
    objs.append(new_mesh_obj("Comp_GaNFet_ThermalPad", bm, m_gan, "Metal"))

    bm = bmesh.new()
    # Heavy Drain tab on +Y side & 4 Source/Gate/Kelvin gull-wing leads on -Y side reaching z=0.000
    add_box_uv(bm, (0.068, 0.012, 0.0055), (gx + 0.004, 0.049, 0.0028), bevel=0.0008, uv_rect=(0.68, 0.05, 0.96, 0.45))
    for lx, lw in ((-0.032, 0.010), (-0.014, 0.010), (0.008, 0.014), (0.030, 0.018)):
        add_box_uv(bm, (lw, 0.013, 0.0055), (gx + lx, -0.050, 0.0028), bevel=0.0007, uv_rect=(0.68, 0.05, 0.96, 0.45))
    # Side wing heat tabs
    for sy in (-0.016, 0.018):
        add_box_uv(bm, (0.008, 0.020, 0.005), (gx + 0.047, sy, 0.0025), bevel=0.0006, uv_rect=(0.68, 0.05, 0.96, 0.45))
    objs.append(new_mesh_obj("Comp_GaNFet_Leads", bm, m_gan, "Metal"))

    # 3) TransformerHF ETD24 (tx = +0.4; open E-core ferrite + amber Kapton bobbin drum + phenolic base + 10 pins)
    tx = 0.4
    bm = bmesh.new()
    # Uniform matte ferrite UV swatch (0.15, 0.72, 0.35, 0.88) on limbs & yokes so zero UV stretching occurs!
    add_box_uv(bm, (0.122, 0.054, 0.017), (tx, 0, 0.0885), bevel=0.0024, segs=2, uv_rect=(0.15, 0.72, 0.35, 0.88))
    add_box_uv(bm, (0.122, 0.054, 0.017), (tx, 0, 0.0255), bevel=0.0024, segs=2, uv_rect=(0.15, 0.72, 0.35, 0.88))
    add_box_uv(bm, (0.017, 0.054, 0.078), (tx - 0.0525, 0, 0.057), bevel=0.0022, segs=2, uv_rect=(0.15, 0.72, 0.35, 0.88))
    add_box_uv(bm, (0.017, 0.054, 0.078), (tx + 0.0525, 0, 0.057), bevel=0.0022, segs=2, uv_rect=(0.15, 0.72, 0.35, 0.88))
    objs.append(new_mesh_obj("Comp_TransHF_Core", bm, m_tr, "SmoothPlastic"))

    bm = bmesh.new()
    uv = ensure_uv_layer(bm)
    # Cylindrical Kapton-wrapped coil bobbin between legs protruding clearly +/-Y!
    n_seg = 24
    r_coil = 0.042
    z_bot_c, z_top_c = 0.034, 0.080
    rb = [bm.verts.new((tx + math.cos(2 * math.pi * k / n_seg) * r_coil, math.sin(2 * math.pi * k / n_seg) * r_coil, z_bot_c)) for k in range(n_seg)]
    rt = [bm.verts.new((tx + math.cos(2 * math.pi * k / n_seg) * r_coil, math.sin(2 * math.pi * k / n_seg) * r_coil, z_top_c)) for k in range(n_seg)]
    f_b = bm.faces.new(list(reversed(rb)))
    f_t = bm.faces.new(rt)
    for l in f_b.loops: l[uv].uv = (0.75, 0.85)
    for l in f_t.loops: l[uv].uv = (0.75, 0.85)
    for k in range(n_seg):
        nk = (k + 1) % n_seg
        f = bm.faces.new((rb[k], rb[nk], rt[nk], rt[k]))
        u0 = 0.52 + (k / n_seg) * 0.46
        u1 = 0.52 + ((k + 1) / n_seg) * 0.46
        f.loops[0][uv].uv = (u0, 0.28)
        f.loops[1][uv].uv = (u1, 0.28)
        f.loops[2][uv].uv = (u1, 0.95)
        f.loops[3][uv].uv = (u0, 0.95)
    objs.append(new_mesh_obj("Comp_TransHF_Winding", bm, m_tr, "SmoothPlastic", smooth=True))

    bm = bmesh.new()
    # Phenolic bobbin base & top collar flanges
    add_box_uv(bm, (0.126, 0.106, 0.012), (tx, 0, 0.016), bevel=0.0018, uv_rect=(0.04, 0.04, 0.46, 0.46))
    for py in (-0.046, 0.046):
        add_box_uv(bm, (0.118, 0.016, 0.008), (tx, py, 0.012), bevel=0.001, uv_rect=(0.04, 0.04, 0.46, 0.46))
    objs.append(new_mesh_obj("Comp_TransHF_Bobbin", bm, m_tr, "Plastic"))

    bm = bmesh.new()
    for py in (-0.046, 0.046):
        for px in (-0.044, -0.022, 0.0, 0.022, 0.044):
            add_cyl(bm, 0.0030, 0.014, 8, (tx + px, py, 0.007), uv_rect=(0.54, 0.04, 0.96, 0.20))
    objs.append(new_mesh_obj("Comp_TransHF_Pins", bm, m_tr, "Metal", smooth=True))

    # 4) GyroIMU ICM-42688-P (ix = +1.2; dark graphite LGA-14 + metallic shield rails + 14 gold ENIG pads)
    ix = 1.2
    bm = bmesh.new()
    uv = ensure_uv_layer(bm)
    add_box_uv(bm, (0.090, 0.090, 0.018), (ix, 0, 0.011), bevel=0.0020, segs=2, uv_rect=(0.02, 0.05, 0.58, 0.95))
    clean_bmesh(bm)
    for f in bm.faces:
        if f.normal.z > 0.7:
            for l in f.loops:
                uval = (l.vert.co.x - (ix - 0.045)) / 0.090 * 0.58 + 0.01
                vval = (l.vert.co.y + 0.045) / 0.090 * 0.90 + 0.05
                l[uv].uv = (max(0.01, min(0.59, uval)), max(0.04, min(0.96, vval)))
        else:
            for l in f.loops:
                l[uv].uv = (0.30, 0.12)
    objs.append(new_mesh_obj("Comp_Gyro_Body", bm, m_imu, "SmoothPlastic"))

    bm = bmesh.new()
    for ry in (-0.041, 0.041):
        add_box_uv(bm, (0.068, 0.0055, 0.0035), (ix + 0.004, ry, 0.0205), bevel=0.0006, uv_rect=(0.66, 0.56, 0.96, 0.94))
    objs.append(new_mesh_obj("Comp_Gyro_Shield", bm, m_imu, "Metal"))

    bm = bmesh.new()
    for p in (-0.027, -0.009, 0.009, 0.027):
        add_box_uv(bm, (0.010, 0.0085, 0.006), (ix - 0.044, p, 0.003), bevel=0.0006, uv_rect=(0.66, 0.04, 0.96, 0.44))
        add_box_uv(bm, (0.010, 0.0085, 0.006), (ix + 0.044, p, 0.003), bevel=0.0006, uv_rect=(0.66, 0.04, 0.96, 0.44))
    for p in (-0.022, 0.0, 0.022):
        add_box_uv(bm, (0.0085, 0.010, 0.006), (ix + p, -0.044, 0.003), bevel=0.0006, uv_rect=(0.66, 0.04, 0.96, 0.44))
        add_box_uv(bm, (0.0085, 0.010, 0.006), (ix + p, 0.044, 0.003), bevel=0.0006, uv_rect=(0.66, 0.04, 0.96, 0.44))
    objs.append(new_mesh_obj("Comp_Gyro_Pads", bm, m_imu, "Metal"))

    return objs


# ---------------------------------------------------------
# 2. 2 NEW PCBs v5 (PCB_GaN100W @ -0.5, PCB_DroneFC @ +0.5)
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


def build_pcbs_v5():
    clear_scene()
    m_gan = make_pbr_mat("Mat_PCB_GaN_v5", "pcb_gan_v5")
    m_fc = make_pbr_mat("Mat_PCB_FC_v5", "pcb_drone_v5")
    m_fer = make_flat_mat("Mat_Fer5", (34, 38, 46), 0.15, 0.42)
    m_tin = make_flat_mat("Mat_Tin5", (210, 218, 228), 0.92, 0.18)
    m_gold = make_flat_mat("Mat_Gold5", (228, 186, 74), 0.95, 0.20)
    m_y1b = make_flat_mat("Mat_Y1Blue5", (28, 92, 212), 0.0, 0.22)
    m_wht = make_flat_mat("Mat_JstWht5", (236, 238, 240), 0.0, 0.40)
    m_cer = make_flat_mat("Mat_Cer5", (184, 148, 96), 0.05, 0.35)
    m_ledc = make_flat_mat("Mat_LedC5", (56, 212, 248), 0.0, 0.22, emission=(56, 212, 248))
    m_ledg = make_flat_mat("Mat_LedG5", (68, 236, 148), 0.0, 0.22, emission=(68, 236, 148))
    objs = []

    # 1) PCB_GaN100W (ox = -0.5)
    ox = -0.5
    bm = bmesh.new()
    make_pcb_plate(bm, ox, ensure_uv_layer(bm))
    objs.append(new_mesh_obj("PCB_GaN_Board", bm, m_gan, "SmoothPlastic"))

    bm = bmesh.new()
    # Y1 blue safety disc capacitor straddling HV creepage slot
    add_cyl(bm, 0.018, 0.011, 20, (ox + 0.045, -0.025, 0.040), rot_euler=(0, math.pi * 0.5, 0), bevel_caps=0.002)
    objs.append(new_mesh_obj("PCB_GaN_YCap", bm, m_y1b, "Plastic", smooth=True))

    bm = bmesh.new()
    # PC817 Optocoupler straddling slot + MB10F bridge rectifier + SMD resistors
    add_box_uv(bm, (0.032, 0.024, 0.014), (ox + 0.045, -0.105, 0.029), bevel=0.002)
    add_box_uv(bm, (0.038, 0.030, 0.016), (ox - 0.240, -0.005, 0.030), bevel=0.002)
    for rx, ry in ((-0.155, -0.155), (0.068, -0.165), (0.205, -0.155)):
        add_box_uv(bm, (0.016, 0.009, 0.007), (ox + rx, ry, 0.025))
    objs.append(new_mesh_obj("PCB_GaN_SMDs", bm, m_fer, "SmoothPlastic"))

    bm = bmesh.new()
    add_cyl(bm, 0.003, 0.016, 8, (ox + 0.045, -0.040, 0.026))
    add_cyl(bm, 0.003, 0.016, 8, (ox + 0.045, -0.010, 0.026))
    for py in (-0.007, 0.007):
        add_box_uv(bm, (0.044, 0.005, 0.004), (ox + 0.045, -0.105 + py, 0.024))
    for lx in (-0.012, 0.012):
        add_box_uv(bm, (0.006, 0.040, 0.004), (ox - 0.240 + lx, -0.005, 0.024))
    objs.append(new_mesh_obj("PCB_GaN_Pins", bm, m_tin, "Metal"))

    bm = bmesh.new()
    add_box_uv(bm, (0.014, 0.009, 0.006), (ox + 0.145, -0.155, 0.025))
    objs.append(new_mesh_obj("PCB_GaN_LED", bm, m_ledc, "Glass"))

    # 2) PCB_DroneFC (ox = +0.5)
    ox = 0.5
    bm = bmesh.new()
    make_pcb_plate(bm, ox, ensure_uv_layer(bm))
    objs.append(new_mesh_obj("PCB_FC_Board", bm, m_fc, "SmoothPlastic"))

    bm = bmesh.new()
    # JST-SH 6-pin ESC/RX housing
    add_box_uv(bm, (0.054, 0.028, 0.020), (ox + 0.248, 0.138, 0.032), bevel=0.0018)
    objs.append(new_mesh_obj("PCB_FC_JST", bm, m_wht, "Plastic"))

    bm = bmesh.new()
    # 8MHz crystal oscillator + tactile BOOT button shell + gold JST pins
    add_box_uv(bm, (0.028, 0.018, 0.009), (ox - 0.058, 0.132, 0.0265), bevel=0.0015)
    add_box_uv(bm, (0.026, 0.020, 0.011), (ox - 0.148, -0.150, 0.027), bevel=0.001)
    objs.append(new_mesh_obj("PCB_FC_Metals", bm, m_tin, "Metal"))

    bm = bmesh.new()
    for px in (-0.018, -0.011, -0.004, 0.004, 0.011, 0.018):
        add_box_uv(bm, (0.003, 0.024, 0.004), (ox + 0.248 + px, 0.130, 0.026))
    objs.append(new_mesh_obj("PCB_FC_JSTPins", bm, m_gold, "Metal"))

    bm = bmesh.new()
    add_cyl(bm, 0.006, 0.007, 12, (ox - 0.148, -0.150, 0.034))
    for rx, ry in ((-0.200, -0.025), (-0.075, -0.155), (0.045, 0.145)):
        add_box_uv(bm, (0.015, 0.008, 0.007), (ox + rx, ry, 0.025))
    objs.append(new_mesh_obj("PCB_FC_SMDs", bm, m_fer, "SmoothPlastic"))

    bm = bmesh.new()
    for tx, ty in ((-0.095, -0.155), (-0.042, 0.160)):
        add_box_uv(bm, (0.016, 0.010, 0.008), (ox + tx, ty, 0.0255), bevel=0.001)
    objs.append(new_mesh_obj("PCB_FC_Caps", bm, m_cer, "SmoothPlastic"))

    bm = bmesh.new()
    add_box_uv(bm, (0.013, 0.008, 0.006), (ox + 0.125, -0.162, 0.0255))
    add_box_uv(bm, (0.013, 0.008, 0.006), (ox + 0.152, -0.162, 0.0255))
    objs.append(new_mesh_obj("PCB_FC_LEDs", bm, m_ledg, "Glass"))

    return objs


# ---------------------------------------------------------
# 3. 5 RADICALLY DISTINCT CASES v5 (PB@-2.0, Amp@-1.0, UPS@0.0, GaN@+1.0, Drone@+2.0)
#    All fit 0.640x0.400m PCB w/ >=0.114m height clearance & screw bosses at (ox +-0.288, +-0.165, 0.114)
# ---------------------------------------------------------
def add_corner_bosses(bm, ox, z_bot, z_top, size_xy=0.048, uv_rect=(0.1, 0.04, 0.9, 0.10)):
    h = z_top - z_bot
    zc = (z_bot + z_top) * 0.5
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx, by = ox + sx * 0.288, sy * 0.165
            add_cyl(bm, size_xy * 0.5, h, 12, (bx, by, zc), bevel_caps=0.0015, uv_rect=uv_rect)


def build_cases_v5():
    clear_scene()
    m_pb = make_pbr_mat("Mat_Case_PB_v5", "case_pb_v5")
    m_amp = make_pbr_mat("Mat_Case_Amp_v5", "case_amp_v5")
    m_ups = make_pbr_mat("Mat_Case_UPS_v5", "case_ups_v5")
    m_gan = make_pbr_mat("Mat_Case_GaN_v5", "case_gan_v5")
    m_drone = make_pbr_mat("Mat_Case_Drone_v5", "case_drone_v5")
    objs = []

    # Outer hollow wall ring coordinates wrapping PCB 0.640x0.400m cleanly:
    # Inner X = +-0.326, Inner Y = +-0.206; Screw corners (+-0.288, +-0.165) sit neatly inside!

    # 1) Case_Powerbank (ox = -2.0): Pill-capsule rounded silver aluminum unibody + charcoal USB-C end bezel
    ox = -2.0
    bm = bmesh.new()
    # Stadium smooth swept outer capsule (built from straight sides + rounded ends + floor pan + inner collar)
    # Build smooth capsule bottom & stepped walls via curved end arcs so outer silhouette is rounded capsule!
    add_box_uv(bm, (0.680, 0.440, 0.012), (ox, 0, -0.001), bevel=0.004, segs=2, uv_rect=(0.05, 0.42, 0.95, 0.95))
    # Left rounded aluminum nose cap + front/back extruded walls
    add_cyl(bm, 0.220, 0.115, 24, (ox - 0.300, 0, 0.056), bevel_caps=0.006, uv_rect=(0.05, 0.42, 0.95, 0.95))
    # Wait: don't make a solid cylinder covering inner left bay! Build U-shaped half-ring + straight rails + upper trim collar!
    bm.free()
    bm = bmesh.new()
    uv = ensure_uv_layer(bm)
    add_box_uv(bm, (0.684, 0.440, 0.011), (ox, 0, -0.0015), bevel=0.003, segs=2, uv_rect=(0.05, 0.42, 0.95, 0.95))
    # Curved -X rounded aluminum end bow wrapping outside PCB [-0.320] cleanly!
    n_arc = 14
    z0, z1 = 0.002, 0.114
    r_in, r_out = 0.204, 0.232
    bow_pts_out = [(ox - 0.312 - math.sin(a) * 0.058, math.cos(a) * r_out) for a in [math.pi * i / n_arc for i in range(n_arc + 1)]]
    bow_pts_in = [(ox - 0.312 - math.sin(a) * 0.016, math.cos(a) * r_in) for a in reversed([math.pi * i / n_arc for i in range(n_arc + 1)])]
    # Add continuous rounded pill-perimeter ring loop!
    outer_loop = []
    inner_loop = []
    # Front straight -Y from -0.28 to +0.34, +X semicircle/rounded corner, back +Y, -X semicircle arc:
    for i in range(n_arc + 1):
        ang = -math.pi * 0.5 + math.pi * (i / n_arc)  # +X arc
        outer_loop.append((ox + 0.328 + math.cos(ang) * 0.042, math.sin(ang) * 0.228))
        inner_loop.append((ox + 0.324 + math.cos(ang) * 0.014, math.sin(ang) * 0.204))
    for i in range(n_arc + 1):
        ang = math.pi * 0.5 + math.pi * (i / n_arc)  # -X arc
        outer_loop.append((ox - 0.328 + math.cos(ang) * 0.042, math.sin(ang) * 0.228))
        inner_loop.append((ox - 0.324 + math.cos(ang) * 0.014, math.sin(ang) * 0.204))
    m_ring = len(outer_loop)
    vb_o = [bm.verts.new((p[0], p[1], 0.003)) for p in outer_loop]
    vt_o = [bm.verts.new((p[0], p[1], 0.114)) for p in outer_loop]
    vb_i = [bm.verts.new((p[0], p[1], 0.003)) for p in inner_loop]
    vt_i = [bm.verts.new((p[0], p[1], 0.114)) for p in inner_loop]
    rfaces = []
    for i in range(m_ring):
        ni = (i + 1) % m_ring
        rfaces.append(bm.faces.new((vb_o[i], vb_o[ni], vt_o[ni], vt_o[i])))
        rfaces.append(bm.faces.new((vb_i[ni], vb_i[i], vt_i[i], vt_i[ni])))
        rfaces.append(bm.faces.new((vt_i[i], vt_i[ni], vt_o[ni], vt_o[i])))
        rfaces.append(bm.faces.new((vb_o[i], vb_i[i], vb_i[ni], vb_o[ni])))
    for f in rfaces:
        for l in f.loops:
            l[uv].uv = (0.08 + max(0, min(1, (l.vert.co.x - (ox - 0.37)) / 0.74)) * 0.84, 0.52 + max(0, min(1, (l.vert.co.y + 0.23) / 0.46)) * 0.42)
    # Side power button & subtle top lip trim
    add_box_uv(bm, (0.056, 0.012, 0.018), (ox - 0.10, -0.232, 0.072), bevel=0.002, uv_rect=(0.1, 0.5, 0.9, 0.9))
    objs.append(new_mesh_obj("Case_PB_Unibody", bm, m_pb, "Metal", smooth=True))

    bm = bmesh.new()
    # Charcoal USB-C front faceplate bezel (+X end) & top legend accent strip
    add_box_uv(bm, (0.014, 0.260, 0.088), (ox + 0.366, 0.0, 0.058), bevel=0.003, uv_rect=(0.08, 0.18, 0.92, 0.36))
    add_box_uv(bm, (0.360, 0.036, 0.008), (ox, -0.214, 0.116), bevel=0.001, uv_rect=(0.06, 0.16, 0.94, 0.38))
    objs.append(new_mesh_obj("Case_PB_Bezel", bm, m_pb, "SmoothPlastic"))

    bm = bmesh.new()
    add_corner_bosses(bm, ox, 0.006, 0.112, 0.044, uv_rect=(0.15, 0.02, 0.85, 0.10))
    objs.append(new_mesh_obj("Case_PB_Bosses", bm, m_pb, "Metal", smooth=True))

    # 2) Case_AudioAmp (ox = -1.0): Pure matte black CNC heatsink chassis + 12 cooling fins + champagne gold trim & front fascia
    ox = -1.0
    bm = bmesh.new()
    add_box_uv(bm, (0.710, 0.456, 0.012), (ox, 0, -0.001), bevel=0.0025, uv_rect=(0.08, 0.62, 0.92, 0.92))
    add_box_uv(bm, (0.022, 0.456, 0.118), (ox - 0.344, 0, 0.056), bevel=0.0025, uv_rect=(0.08, 0.62, 0.92, 0.92))
    add_box_uv(bm, (0.022, 0.456, 0.118), (ox + 0.344, 0, 0.056), bevel=0.0025, uv_rect=(0.08, 0.62, 0.92, 0.92))
    add_box_uv(bm, (0.680, 0.018, 0.118), (ox, -0.218, 0.056), bevel=0.002, uv_rect=(0.08, 0.62, 0.92, 0.92))
    add_box_uv(bm, (0.680, 0.018, 0.118), (ox, 0.218, 0.056), bevel=0.002, uv_rect=(0.08, 0.62, 0.92, 0.92))
    for fz in (0.022, 0.044, 0.066, 0.088, 0.108):
        add_box_uv(bm, (0.650, 0.022, 0.009), (ox, -0.232, fz), bevel=0.0012, uv_rect=(0.08, 0.62, 0.92, 0.92))
        add_box_uv(bm, (0.650, 0.022, 0.009), (ox, 0.232, fz), bevel=0.0012, uv_rect=(0.08, 0.62, 0.92, 0.92))
    # Dedicated etched nameplate fascia badge on top-front rim ONLY (V = 0.39..0.54)
    add_box_uv(bm, (0.440, 0.032, 0.007), (ox, -0.216, 0.116), bevel=0.001, uv_rect=(0.04, 0.39, 0.96, 0.54))
    objs.append(new_mesh_obj("Case_Amp_Chassis", bm, m_amp, "Metal"))

    bm = bmesh.new()
    add_box_uv(bm, (0.714, 0.014, 0.012), (ox, -0.228, 0.117), bevel=0.0018, uv_rect=(0.1, 0.20, 0.9, 0.34))
    add_box_uv(bm, (0.714, 0.014, 0.012), (ox, 0.228, 0.117), bevel=0.0018, uv_rect=(0.1, 0.20, 0.9, 0.34))
    add_cyl(bm, 0.024, 0.014, 18, (ox + 0.354, -0.043, 0.036), rot_euler=(0, math.pi * 0.5, 0), bevel_caps=0.002, uv_rect=(0.1, 0.20, 0.9, 0.34))
    add_corner_bosses(bm, ox, 0.006, 0.112, 0.044, uv_rect=(0.1, 0.02, 0.9, 0.14))
    objs.append(new_mesh_obj("Case_Amp_GoldTrim", bm, m_amp, "Metal", smooth=True))

    # 3) Case_MiniUPS (ox = 0.0): Dual-tone industrial vented utility enclosure w/ 14 side louver slats & wall ears
    ox = 0.0
    bm = bmesh.new()
    add_box_uv(bm, (0.710, 0.456, 0.014), (ox, 0, -0.001), bevel=0.003, uv_rect=(0.1, 0.20, 0.9, 0.42))
    add_box_uv(bm, (0.020, 0.456, 0.054), (ox - 0.345, 0, 0.025), bevel=0.002, uv_rect=(0.1, 0.20, 0.9, 0.42))
    add_box_uv(bm, (0.020, 0.456, 0.054), (ox + 0.345, 0, 0.025), bevel=0.002, uv_rect=(0.1, 0.20, 0.9, 0.42))
    add_box_uv(bm, (0.690, 0.022, 0.054), (ox, -0.217, 0.025), bevel=0.002, uv_rect=(0.1, 0.20, 0.9, 0.42))
    add_box_uv(bm, (0.690, 0.022, 0.054), (ox, 0.217, 0.025), bevel=0.002, uv_rect=(0.1, 0.20, 0.9, 0.42))
    for mx in (-0.376, 0.376):
        for my in (-0.115, 0.115):
            add_box_uv(bm, (0.054, 0.088, 0.012), (ox + mx, my, 0.002), bevel=0.003, uv_rect=(0.1, 0.20, 0.9, 0.42))
    objs.append(new_mesh_obj("Case_UPS_BaseSkirt", bm, m_ups, "SmoothPlastic"))

    bm = bmesh.new()
    # Pure gray ABS zone (V = 0.65..0.94) + crisp front badge plate (V = 0.47..0.60)
    add_box_uv(bm, (0.024, 0.456, 0.064), (ox - 0.343, 0, 0.084), bevel=0.005, segs=2, uv_rect=(0.10, 0.65, 0.90, 0.94))
    add_box_uv(bm, (0.024, 0.456, 0.064), (ox + 0.343, 0, 0.084), bevel=0.005, segs=2, uv_rect=(0.10, 0.65, 0.90, 0.94))
    add_box_uv(bm, (0.690, 0.026, 0.024), (ox, -0.216, 0.104), bevel=0.004, uv_rect=(0.10, 0.65, 0.90, 0.94))
    add_box_uv(bm, (0.690, 0.026, 0.024), (ox, 0.216, 0.104), bevel=0.004, uv_rect=(0.10, 0.65, 0.90, 0.94))
    add_box_uv(bm, (0.380, 0.028, 0.008), (ox, -0.216, 0.116), bevel=0.001, uv_rect=(0.04, 0.47, 0.96, 0.60))
    for li in range(7):
        lx = ox - 0.210 + li * 0.070
        add_box_uv(bm, (0.044, 0.028, 0.011), (lx, -0.217, 0.074), rot_euler=(0, 0.28, 0), bevel=0.001, uv_rect=(0.10, 0.65, 0.90, 0.94))
        add_box_uv(bm, (0.044, 0.028, 0.011), (lx, 0.217, 0.074), rot_euler=(0, 0.28, 0), bevel=0.001, uv_rect=(0.10, 0.65, 0.90, 0.94))
    objs.append(new_mesh_obj("Case_UPS_UpperCowl", bm, m_ups, "SmoothPlastic"))

    bm = bmesh.new()
    add_corner_bosses(bm, ox, 0.006, 0.112, 0.046, uv_rect=(0.1, 0.02, 0.9, 0.10))
    objs.append(new_mesh_obj("Case_UPS_Bosses", bm, m_ups, "Metal", smooth=True))

    # 4) Case_GaN100W (ox = +1.0): Deeply chamfered Anker Prime obsidian brick + metallic silver PD collar
    ox = 1.0
    bm = bmesh.new()
    # Pure matte obsidian stipple zone (V = 0.65..0.94) + clean front shoulder badge (V = 0.47..0.60)
    add_box_uv(bm, (0.560, 0.448, 0.012), (ox - 0.065, 0, -0.001), bevel=0.004, segs=2, uv_rect=(0.08, 0.65, 0.92, 0.94))
    add_box_uv(bm, (0.024, 0.448, 0.116), (ox - 0.340, 0, 0.056), bevel=0.006, segs=2, uv_rect=(0.08, 0.65, 0.92, 0.94))
    add_box_uv(bm, (0.550, 0.022, 0.116), (ox - 0.065, -0.214, 0.056), bevel=0.005, segs=2, uv_rect=(0.08, 0.65, 0.92, 0.94))
    add_box_uv(bm, (0.550, 0.022, 0.116), (ox - 0.065, 0.214, 0.056), bevel=0.005, segs=2, uv_rect=(0.08, 0.65, 0.92, 0.94))
    add_box_uv(bm, (0.340, 0.026, 0.007), (ox - 0.08, -0.214, 0.115), bevel=0.001, uv_rect=(0.04, 0.47, 0.96, 0.60))
    for gi in range(9):
        gx_r = ox - 0.270 + gi * 0.052
        add_box_uv(bm, (0.014, 0.008, 0.088), (gx_r, -0.226, 0.056), bevel=0.001, uv_rect=(0.08, 0.65, 0.92, 0.94))
        add_box_uv(bm, (0.014, 0.008, 0.088), (gx_r, 0.226, 0.056), bevel=0.001, uv_rect=(0.08, 0.65, 0.92, 0.94))
    objs.append(new_mesh_obj("Case_GaN_Body", bm, m_gan, "SmoothPlastic"))

    bm = bmesh.new()
    add_box_uv(bm, (0.140, 0.452, 0.013), (ox + 0.285, 0, -0.001), bevel=0.004, segs=2, uv_rect=(0.1, 0.16, 0.9, 0.40))
    add_box_uv(bm, (0.024, 0.452, 0.118), (ox + 0.344, 0, 0.056), bevel=0.006, segs=2, uv_rect=(0.1, 0.16, 0.9, 0.40))
    add_box_uv(bm, (0.145, 0.024, 0.118), (ox + 0.282, -0.215, 0.056), bevel=0.005, segs=2, uv_rect=(0.1, 0.16, 0.9, 0.40))
    add_box_uv(bm, (0.145, 0.024, 0.118), (ox + 0.282, 0.215, 0.056), bevel=0.005, segs=2, uv_rect=(0.1, 0.16, 0.9, 0.40))
    objs.append(new_mesh_obj("Case_GaN_SilverCollar", bm, m_gan, "Metal"))

    bm = bmesh.new()
    add_corner_bosses(bm, ox, 0.006, 0.112, 0.044, uv_rect=(0.1, 0.02, 0.9, 0.10))
    objs.append(new_mesh_obj("Case_GaN_Bosses", bm, m_gan, "Metal", smooth=True))

    # 5) Case_DroneFC (ox = +2.0): Clean 3K Carbon Fiber FPV Stack Cage + Gleaming Crimson Hex CNC Standoffs!
    ox = 2.0
    bm = bmesh.new()
    # Bottom X-truss carbon plate
    add_box_uv(bm, (0.670, 0.068, 0.009), (ox, 0, -0.002), rot_euler=(0, 0, 0.52), bevel=0.002, uv_rect=(0.05, 0.40, 0.95, 0.95))
    add_box_uv(bm, (0.670, 0.068, 0.009), (ox, 0, -0.002), rot_euler=(0, 0, -0.52), bevel=0.002, uv_rect=(0.05, 0.40, 0.95, 0.95))
    # Flush corner carbon perimeter rails around open center (exact flush corner joints at ox+-0.320, +-0.205!)
    add_box_uv(bm, (0.674, 0.032, 0.009), (ox, -0.205, 0.112), bevel=0.002, uv_rect=(0.05, 0.40, 0.95, 0.95))
    add_box_uv(bm, (0.674, 0.032, 0.009), (ox, 0.205, 0.112), bevel=0.002, uv_rect=(0.05, 0.40, 0.95, 0.95))
    add_box_uv(bm, (0.036, 0.440, 0.009), (ox - 0.320, 0, 0.112), bevel=0.002, uv_rect=(0.05, 0.40, 0.95, 0.95))
    add_box_uv(bm, (0.036, 0.440, 0.009), (ox + 0.320, 0, 0.112), bevel=0.002, uv_rect=(0.05, 0.40, 0.95, 0.95))
    objs.append(new_mesh_obj("Case_Drone_Carbon", bm, m_drone, "Plastic"))

    bm = bmesh.new()
    # 4 Crimson-Red Anodized Hexagonal CNC Aluminum Standoffs exposed top to bottom!
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx, by = ox + sx * 0.288, sy * 0.165
            add_cyl(bm, 0.023, 0.106, 6, (bx, by, 0.060), bevel_caps=0.0018, uv_rect=(0.1, 0.18, 0.9, 0.30))
            add_cyl(bm, 0.028, 0.016, 16, (bx, by, 0.060), bevel_caps=0.001, uv_rect=(0.1, 0.18, 0.9, 0.30))
    objs.append(new_mesh_obj("Case_Drone_Standoffs", bm, m_drone, "Metal"))

    bm = bmesh.new()
    # Slim black silicone O-ring vibration grommets cleanly hugging bottom & top necks of the crimson standoffs
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx, by = ox + sx * 0.288, sy * 0.165
            add_cyl(bm, 0.027, 0.008, 16, (bx, by, 0.013), bevel_caps=0.002, uv_rect=(0.1, 0.02, 0.9, 0.10))
            add_cyl(bm, 0.027, 0.008, 16, (bx, by, 0.102), bevel_caps=0.002, uv_rect=(0.1, 0.02, 0.9, 0.10))
    objs.append(new_mesh_obj("Case_Drone_Grommets", bm, m_drone, "SmoothPlastic", smooth=True))

    return objs


# ---------------------------------------------------------
# 4. 4 WORKBENCH TOOLS v5 (SolderStationPencil@-1.2, HotAirWand@-0.4, HotAirCradle@+0.4, PrecisionScrewdriver@+1.2)
# ---------------------------------------------------------
def build_tools_v5():
    clear_scene()
    m_tool = make_pbr_mat("Mat_Tools_v5", "tools_v5")
    m_cyan = make_flat_mat("Mat_CyanGlow5", (34, 211, 238), 0.0, 0.2, emission=(34, 211, 238))
    m_amber = make_flat_mat("Mat_AmberGlow5", (245, 158, 11), 0.0, 0.2, emission=(245, 158, 11))
    objs = []

    # 1) SolderStationPencil (JBC T245 along X, tip at -X ~ -0.108 -> -0.40 studs)
    px = -1.2
    bm = bmesh.new()
    # Contoured JBC foam thermal grip (x from +0.02 to +0.20) + rear strain relief (+0.20..+0.25)
    add_lathe_x(bm, [
        (0.012, 0.011), (0.018, 0.018), (0.036, 0.020), (0.068, 0.0165),
        (0.110, 0.016), (0.165, 0.0145), (0.198, 0.013), (0.202, 0.010), (0.238, 0.0075),
    ], offset=(px, 0, 0), segs=24, uv_pt=(0.50, 0.91))
    objs.append(new_mesh_obj("Tool_Pencil_Grip", bm, m_tool, "SmoothPlastic", smooth=True))

    bm = bmesh.new()
    add_cyl(bm, 0.0185, 0.007, 24, (px + 0.015, 0, 0), rot_euler=(0, math.pi * 0.5, 0))
    objs.append(new_mesh_obj("Tool_Pencil_PidRing", bm, m_cyan, "Neon", smooth=True))

    bm = bmesh.new()
    # C245 cartridge barrel (-0.075 .. +0.012)
    add_lathe_x(bm, [
        (-0.075, 0.0055), (-0.042, 0.0068), (-0.012, 0.0080), (0.012, 0.0095)
    ], offset=(px, 0, 0), segs=18, uv_pt=(0.50, 0.75))
    objs.append(new_mesh_obj("Tool_Pencil_Barrel", bm, m_tool, "Metal", smooth=True))

    bm = bmesh.new()
    # Precision bevel chisel C245 IronTip (-0.112 .. -0.075)
    add_lathe_x(bm, [
        (-0.112, 0.0014), (-0.095, 0.0042), (-0.075, 0.0054)
    ], offset=(px, 0, 0), segs=16, uv_pt=(0.50, 0.58))
    objs.append(new_mesh_obj("Tool_Pencil_IronTip", bm, m_tool, "Metal", smooth=True))

    # 2) HotAirWand (Quick 861DW along X, nozzle at -X ~ -0.105)
    hx = -0.4
    bm = bmesh.new()
    add_lathe_x(bm, [
        (0.018, 0.020), (0.032, 0.026), (0.080, 0.027), (0.145, 0.025),
        (0.195, 0.021), (0.215, 0.018), (0.248, 0.013),
    ], offset=(hx, 0, 0), segs=24, uv_pt=(0.50, 0.91))
    objs.append(new_mesh_obj("Tool_HotAir_Handle", bm, m_tool, "SmoothPlastic", smooth=True))

    bm = bmesh.new()
    add_cyl(bm, 0.0265, 0.008, 24, (hx + 0.022, 0, 0), rot_euler=(0, math.pi * 0.5, 0))
    objs.append(new_mesh_obj("Tool_HotAir_GlowRing", bm, m_amber, "Neon", smooth=True))

    bm = bmesh.new()
    # Stainless heater barrel & knurled collar (-0.070 .. +0.018)
    add_lathe_x(bm, [
        (-0.072, 0.0145), (-0.062, 0.0175), (-0.052, 0.0145),
        (0.0, 0.0155), (0.018, 0.0185),
    ], offset=(hx, 0, 0), segs=20, uv_pt=(0.50, 0.75))
    objs.append(new_mesh_obj("Tool_HotAir_Barrel", bm, m_tool, "Metal", smooth=True))

    bm = bmesh.new()
    # Precision converging 6mm air nozzle (-0.110 .. -0.072)
    add_lathe_x(bm, [
        (-0.110, 0.0075), (-0.088, 0.0095), (-0.072, 0.0135)
    ], offset=(hx, 0, 0), segs=18, uv_pt=(0.50, 0.58))
    objs.append(new_mesh_obj("Tool_HotAir_IronTip", bm, m_tool, "Metal", smooth=True))

    # 3) HotAirCradle (cx = +0.4; heavy Z-up bench stand w/ rubber feet + angled holder cup)
    cx = 0.4
    bm = bmesh.new()
    add_box_uv(bm, (0.115, 0.148, 0.024), (cx, 0, 0.014), bevel=0.004, segs=2, uv_rect=(0.1, 0.03, 0.4, 0.14))
    # Heavy rubber base pads underneath
    for sx in (-0.044, 0.044):
        for sy in (-0.058, 0.058):
            add_cyl(bm, 0.010, 0.005, 12, (cx + sx, sy, 0.0025), uv_rect=(0.1, 0.88, 0.9, 0.96))
    objs.append(new_mesh_obj("Tool_Cradle_Base", bm, m_tool, "SmoothPlastic"))

    bm = bmesh.new()
    # Inclined fork arms + perforated stainless nozzle catch collar
    add_box_uv(bm, (0.012, 0.020, 0.068), (cx - 0.028, 0.0, 0.048), rot_euler=(0, -0.35, 0), bevel=0.002, uv_rect=(0.1, 0.70, 0.9, 0.80))
    add_box_uv(bm, (0.012, 0.020, 0.068), (cx + 0.028, 0.0, 0.048), rot_euler=(0, -0.35, 0), bevel=0.002, uv_rect=(0.1, 0.70, 0.9, 0.80))
    # Angled cylindrical wand cradle sleeve
    rot_cup = Euler((0, -0.45, 0)).to_matrix().to_4x4()
    mc = Matrix.Translation(Vector((cx, 0.0, 0.082))) @ rot_cup
    n_c = 20
    uv = ensure_uv_layer(bm)
    r_o, r_i, half_l = 0.034, 0.028, 0.038
    ro0 = [bm.verts.new(mc @ Vector((math.cos(2*math.pi*k/n_c)*r_o, math.sin(2*math.pi*k/n_c)*r_o, -half_l))) for k in range(n_c)]
    ro1 = [bm.verts.new(mc @ Vector((math.cos(2*math.pi*k/n_c)*r_o, math.sin(2*math.pi*k/n_c)*r_o,  half_l))) for k in range(n_c)]
    ri1 = [bm.verts.new(mc @ Vector((math.cos(2*math.pi*k/n_c)*r_i, math.sin(2*math.pi*k/n_c)*r_i,  half_l))) for k in range(n_c)]
    ri0 = [bm.verts.new(mc @ Vector((math.cos(2*math.pi*k/n_c)*r_i, math.sin(2*math.pi*k/n_c)*r_i, -half_l))) for k in range(n_c)]
    for k in range(n_c):
        nk = (k + 1) % n_c
        for f in (
            bm.faces.new((ro0[k], ro0[nk], ro1[nk], ro1[k])),
            bm.faces.new((ro1[k], ro1[nk], ri1[nk], ri1[k])),
            bm.faces.new((ri1[k], ri1[nk], ri0[nk], ri0[k])),
            bm.faces.new((ri0[k], ri0[nk], ro0[nk], ro0[k])),
        ):
            for l in f.loops: l[uv].uv = (0.50, 0.75)
    objs.append(new_mesh_obj("Tool_Cradle_Holder", bm, m_tool, "Metal", smooth=True))

    # 4) PrecisionScrewdriver (sx = +1.2; Wiha/iFixit Z-up -> tip at z = 0.000, swivel cap at z = 0.165)
    sx = 1.2
    bm = bmesh.new()
    # Fluted cobalt-blue handle (z = 0.072 .. 0.148)
    add_lathe_z(bm, [
        (0.074, 0.011), (0.082, 0.014), (0.105, 0.013), (0.132, 0.0145), (0.148, 0.013)
    ], offset=(sx, 0, 0), segs=24, uv_pt=(0.50, 0.25), flute_amp=0.07, flute_n=6)
    objs.append(new_mesh_obj("Tool_Screw_Handle", bm, m_tool, "SmoothPlastic", smooth=True))

    bm = bmesh.new()
    # Dark cushion bolster grip (z = 0.062 .. 0.074) & Phillips #1 dark oxide tip (z = 0.000 .. 0.014)
    add_lathe_z(bm, [(0.062, 0.008), (0.074, 0.0125)], offset=(sx, 0, 0), segs=18, uv_pt=(0.50, 0.91))
    add_lathe_z(bm, [(0.000, 0.0012), (0.010, 0.0042), (0.014, 0.0044)], offset=(sx, 0, 0), segs=12, uv_pt=(0.25, 0.08), flute_amp=0.14, flute_n=4)
    objs.append(new_mesh_obj("Tool_Screw_BolsterTip", bm, m_tool, "Metal"))

    bm = bmesh.new()
    # Brushed chrome shaft (z = 0.014 .. 0.062) & spinning knurled swivel cap (z = 0.148 .. 0.166)
    add_cyl(bm, 0.0044, 0.048, 16, (sx, 0, 0.038), uv_rect=(0.1, 0.70, 0.9, 0.80))
    add_lathe_z(bm, [(0.148, 0.013), (0.158, 0.0125), (0.165, 0.008)], offset=(sx, 0, 0), segs=20, uv_pt=(0.50, 0.75))
    objs.append(new_mesh_obj("Tool_Screw_ShaftCap", bm, m_tool, "Metal", smooth=True))

    return objs


# ---------------------------------------------------------
# STUDIO RENDERING + 11 UI THUMBNAILS
# ---------------------------------------------------------
def setup_studio_cam(pos, target, res=(1280, 760), focal=55.0):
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
        bg.inputs["Color"].default_value = (0.86, 0.89, 0.93, 1.0)
        bg.inputs["Strength"].default_value = 1.0

    for name, loc, energy, size in [
        ("Key", (pos[0] + 0.8, pos[1] - 0.7, pos[2] + 1.1), 52.0, 1.8),
        ("Fill", (pos[0] - 0.9, pos[1] - 0.8, pos[2] + 0.7), 30.0, 2.2),
        ("Rim", (target[0], target[1] + 1.0, target[2] + 1.0), 34.0, 1.6),
    ]:
        ldata = bpy.data.lights.new(name=name, type='AREA')
        ldata.energy = energy
        ldata.size = size
        lobj = bpy.data.objects.new(name, ldata)
        sc.collection.objects.link(lobj)
        lobj.location = Vector(loc)
        lobj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

    cam_d = bpy.data.cameras.new("Cam")
    cam_d.lens = focal
    cam_d.clip_start = 0.01
    cam_o = bpy.data.objects.new("Cam", cam_d)
    sc.collection.objects.link(cam_o)
    cam_o.location = Vector(pos)
    cam_o.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam_o


def render_to(filepath):
    bpy.context.scene.render.filepath = filepath
    bpy.ops.render.render(write_still=True)


def main():
    meta = {}

    objs_comp = build_components_v5()
    meta["tf_components_v5"] = export_glb(objs_comp, "tf_components_v5.glb", {"layout": "SMDFuse@-1.2, GaNFet@-0.4, TransformerHF@+0.4, GyroIMU@+1.2"})
    setup_studio_cam((0.0, -2.55, 1.35), (0.0, 0.0, 0.03), (1600, 640), 36.0)
    render_to(os.path.join(RENDER_DIR, "preview_components_v5.png"))
    for fname, tx_pos, look_z, cam_off in [
        ("thumb_smbfuse_v5.png", -1.2, 0.016, (0.055, -0.095, 0.065)),
        ("thumb_ganfet_v5.png", -0.4, 0.015, (0.075, -0.140, 0.115)),
        ("thumb_transhf_v5.png", 0.4, 0.050, (0.115, -0.180, 0.125)),
        ("thumb_gyro_v5.png", 1.2, 0.012, (0.070, -0.130, 0.110)),
    ]:
        setup_studio_cam((tx_pos + cam_off[0], cam_off[1], look_z + cam_off[2]), (tx_pos, 0.0, look_z), (512, 512), 54.0)
        render_to(os.path.join(UI_DIR, fname))

    objs_pcbs = build_pcbs_v5()
    meta["tf_pcbs_v5"] = export_glb(objs_pcbs, "tf_pcbs_v5.glb", {"layout": "PCB_GaN100W@-0.5, PCB_DroneFC@+0.5"})
    setup_studio_cam((0.0, -1.55, 1.25), (0.0, 0.0, 0.01), (1600, 720), 42.0)
    render_to(os.path.join(RENDER_DIR, "preview_pcbs_v5.png"))
    setup_studio_cam((-0.5, -0.48, 0.44), (-0.5, 0.0, 0.01), (512, 512), 48.0)
    render_to(os.path.join(UI_DIR, "thumb_pcb_gan_v5.png"))
    setup_studio_cam((0.5, -0.48, 0.44), (0.5, 0.0, 0.01), (512, 512), 48.0)
    render_to(os.path.join(UI_DIR, "thumb_pcb_drone_v5.png"))

    objs_cases = build_cases_v5()
    meta["tf_cases_v5"] = export_glb(objs_cases, "tf_cases_v5.glb", {"layout": "PB@-2.0, Amp@-1.0, UPS@0.0, GaN@+1.0, Drone@+2.0"})
    setup_studio_cam((0.0, -4.45, 2.55), (0.0, 0.0, 0.05), (1800, 680), 36.0)
    render_to(os.path.join(RENDER_DIR, "preview_cases_v5.png"))
    for fname, cx_pos in [
        ("thumb_case_pb_v5.png", -2.0),
        ("thumb_case_amp_v5.png", -1.0),
        ("thumb_case_ups_v5.png", 0.0),
        ("thumb_case_gan_v5.png", 1.0),
        ("thumb_case_drone_v5.png", 2.0),
    ]:
        setup_studio_cam((cx_pos + 0.38, -0.68, 0.56), (cx_pos, 0.0, 0.05), (512, 512), 50.0)
        render_to(os.path.join(UI_DIR, fname))

    objs_tools = build_tools_v5()
    meta["tf_tools_v5"] = export_glb(objs_tools, "tf_tools_v5.glb", {"layout": "Pencil@-1.2, Wand@-0.4, Cradle@+0.4, Screw@+1.2"})
    setup_studio_cam((0.0, -2.55, 1.25), (0.0, 0.0, 0.04), (1600, 640), 36.0)
    render_to(os.path.join(RENDER_DIR, "preview_tools_v5.png"))

    print("=== V5 BLENDER EXPORT COMPLETE ===")
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
