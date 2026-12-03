"""HQ CAD + packed-PBR Blender 5.3 authoring toolkit for Tech Foundry garages."""

import json
import math
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

sys.dont_write_bytecode = True
MODELS_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MODELS_ROOT))

from build_workspace_pack import add_box, add_cyl, add_sphere, add_strut

TEX_DIR = Path(__file__).resolve().parent / "textures"
OUT_DIR = Path(__file__).resolve().parent / "exports"
OUT_DIR.mkdir(parents=True, exist_ok=True)
STUD = 0.28

# Finish registry: either PBR texture prefix ("tex": ...) or flat PBR scalar ("rgb", "metal", "rough", ...)
FINISHES = {
    # Textured PBR finishes (auto-packed _albedo, _orm, _normal into GLB -> SurfaceAppearance in Studio!)
    "WoodBench":    {"tex": "gsk_wood_bench",  "rbxMat": "WoodPlanks",    "rgb": (148, 106, 68)},
    "SteelDark":    {"tex": "gsk_steel_dark",  "rbxMat": "Metal",         "rgb": (54, 59, 65)},
    "RustBlue":     {"tex": "gsk_rust_blue",   "rbxMat": "CorrodedMetal", "rgb": (78, 96, 108)},
    "GalvDuct":     {"tex": "gsk_galv_duct",   "rbxMat": "Metal",         "rgb": (158, 165, 171)},
    "RedChest":     {"tex": "gsk_red_chest",   "rbxMat": "Metal",         "rgb": (166, 46, 38)},
    "CardboardTex": {"tex": "gsk_cardboard",   "rbxMat": "Cardboard",     "rgb": (160, 128, 86)},
    "ToteBlueTex":  {"tex": "gsk_tote_blue",   "rbxMat": "SmoothPlastic", "rgb": (66, 114, 148)},
    "ToteOliveTex": {"tex": "gsk_tote_olive",  "rbxMat": "SmoothPlastic", "rgb": (96, 112, 78)},
    "ESDMatTex":    {"tex": "gsk_esd_mat",     "rbxMat": "Rubber",        "rgb": (38, 86, 126), "planar": True},
    "CastIron":     {"tex": "gsk_cast_iron",   "rbxMat": "CorrodedMetal", "rgb": (66, 68, 72)},
    "BreakerFace":  {"tex": "gsk_breaker_face","rbxMat": "SmoothPlastic", "rgb": (212, 216, 220), "planar": True},
    "OsclFace":     {"tex": "gsk_oscl_face",   "rbxMat": "SmoothPlastic", "rgb": (62, 68, 74), "planar": True},
    "MonitorUITex": {"tex": "gsk_monitor_ui",  "rbxMat": "Neon",          "rgb": (32, 42, 54), "planar": True, "emissive": 0.45},
    # Non-textured hardware accents / fasteners / bulbs / glass
    "AlumBright":   {"rgb": (182, 188, 194), "metal": 0.78, "rough": 0.30, "rbxMat": "Metal"},
    "Gunmetal":     {"rgb": (74, 82, 88),    "metal": 0.62, "rough": 0.44, "rbxMat": "Metal"},
    "Copper":       {"rgb": (156, 98, 56),   "metal": 0.75, "rough": 0.34, "rbxMat": "Metal"},
    "Rubber":       {"rgb": (30, 32, 34),    "metal": 0.00, "rough": 0.88, "rbxMat": "Rubber"},
    "MatteBlack":   {"rgb": (28, 30, 34),    "metal": 0.12, "rough": 0.56, "rbxMat": "SmoothPlastic"},
    "ConcreteJoint":{"rgb": (48, 51, 55),    "metal": 0.00, "rough": 0.90, "rbxMat": "Concrete"},
    "LabBlue":      {"rgb": (44, 92, 134),   "metal": 0.06, "rough": 0.46, "rbxMat": "SmoothPlastic"},
    "YellowTool":   {"rgb": (206, 162, 40),  "metal": 0.08, "rough": 0.42, "rbxMat": "SmoothPlastic"},
    "GreenAcc":     {"rgb": (46, 118, 68),   "metal": 0.12, "rough": 0.44, "rbxMat": "SmoothPlastic"},
    "Ivory":        {"rgb": (212, 204, 180), "metal": 0.00, "rough": 0.68, "rbxMat": "SmoothPlastic"},
    "ClearGlass":   {"rgb": (176, 204, 218), "metal": 0.04, "rough": 0.12, "rbxMat": "Glass", "alpha": 0.24, "trans": 0.74, "double": True},
    "WarmBulb":     {"rgb": (224, 194, 148), "metal": 0.00, "rough": 0.20, "rbxMat": "Neon", "emissive": 0.95},
    "CoolBulb":     {"rgb": (198, 216, 232), "metal": 0.00, "rough": 0.20, "rbxMat": "Neon", "emissive": 0.95},
    "LEDGreen":     {"rgb": (64, 188, 102),  "metal": 0.00, "rough": 0.22, "rbxMat": "Neon", "emissive": 0.90},
    "LEDRed":       {"rgb": (198, 62, 52),   "metal": 0.00, "rough": 0.22, "rbxMat": "Neon", "emissive": 0.90},
}


def srgb_to_lin(c):
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def to_blender(world):
    x, y, z = world
    return Vector((float(x), -float(z), float(y)))


def to_world(bl_vec):
    return (float(bl_vec.x), float(bl_vec.z), -float(bl_vec.y))


def rot_y(local_pt, anchor, yaw_deg):
    rad = math.radians(yaw_deg)
    c, s = math.cos(rad), math.sin(rad)
    lx, ly, lz = local_pt
    return (
        anchor[0] + lx * c + lz * s,
        anchor[1] + ly,
        anchor[2] - lx * s + lz * c,
    )


def plane_point(center, axis, depth, u, v):
    x, y, z = center
    if axis == "x":
        return (x + depth, y + v, z + u)
    if axis == "y":
        return (x + u, y + depth, z + v)
    return (x + u, y + v, z + depth)


def circle(radius, segments):
    return [(radius * math.cos(math.tau * i / segments), radius * math.sin(math.tau * i / segments))
            for i in range(segments)]


def chamfered_rect(w, h, r):
    a, b = w * 0.5, h * 0.5
    return [(-a + r, -b), (a - r, -b), (a, -b + r), (a, b - r),
            (a - r, b), (-a + r, b), (-a, b - r), (-a, -b + r)]


def make_pbr_material(mat_name, fin):
    existing = bpy.data.materials.get(mat_name)
    if existing:
        return existing
    mat = bpy.data.materials.new(name=mat_name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = nodes.get("Principled BSDF")

    tex_prefix = fin.get("tex")
    if tex_prefix:
        alb_p = TEX_DIR / f"{tex_prefix}_albedo.png"
        orm_p = TEX_DIR / f"{tex_prefix}_orm.png"
        nrm_p = TEX_DIR / f"{tex_prefix}_normal.png"

        if alb_p.exists():
            img = bpy.data.images.load(str(alb_p), check_existing=True)
            img.colorspace_settings.name = "sRGB"
            img.pack()
            tex = nodes.new("ShaderNodeTexImage")
            tex.image = img
            tex.location = (-500, 260)
            links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
            if fin.get("emissive"):
                links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
                bsdf.inputs["Emission Strength"].default_value = fin["emissive"]

        if orm_p.exists():
            img_o = bpy.data.images.load(str(orm_p), check_existing=True)
            img_o.colorspace_settings.name = "Non-Color"
            img_o.pack()
            tex_o = nodes.new("ShaderNodeTexImage")
            tex_o.image = img_o
            tex_o.location = (-680, -40)
            sep = nodes.new("ShaderNodeSeparateColor")
            sep.location = (-320, -40)
            links.new(tex_o.outputs["Color"], sep.inputs["Color"])
            links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
            links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])

        if nrm_p.exists():
            img_n = bpy.data.images.load(str(nrm_p), check_existing=True)
            img_n.colorspace_settings.name = "Non-Color"
            img_n.pack()
            tex_n = nodes.new("ShaderNodeTexImage")
            tex_n.image = img_n
            tex_n.location = (-680, -340)
            nmap = nodes.new("ShaderNodeNormalMap")
            nmap.inputs["Strength"].default_value = 0.65
            nmap.location = (-320, -340)
            links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
            links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        rgb = fin["rgb"]
        bsdf.inputs["Base Color"].default_value = [srgb_to_lin(v / 255.0) for v in rgb] + [1.0]
        bsdf.inputs["Metallic"].default_value = fin.get("metal", 0.0)
        bsdf.inputs["Roughness"].default_value = fin.get("rough", 0.5)
        if "alpha" in fin:
            bsdf.inputs["Alpha"].default_value = fin["alpha"]
        if fin.get("emissive"):
            bsdf.inputs["Emission Color"].default_value = [srgb_to_lin(v / 255.0) for v in rgb] + [1.0]
            bsdf.inputs["Emission Strength"].default_value = fin["emissive"]

    return mat


def box_project_uvs(bm, scale=0.22):
    """Triplanar cubic UV projection in stud coordinates for distortion-free PBR tiling."""
    uv_layer = bm.loops.layers.uv.active or bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            p = loop.vert.co
            if az >= ax and az >= ay:
                u, v = p.x * scale, p.y * scale
            elif ax >= ay and ax >= az:
                u, v = p.y * scale, p.z * scale
            else:
                u, v = p.x * scale, p.z * scale
            loop[uv_layer].uv = (u, v)


KEEP_SEPARATE_REGIONS = {
    "ChestBody", "PCTop", "FloorJoints", "BenchFloorMat", "ESDMat",
    "PCTowerGlass", "FixTubes", "BenchBulb", "FanLed", "SolderLed",
    "PCTowerLed", "BreakerFace", "ScopeFace", "PCMonitorUI",
    "SpareTire", "WasteBin", "ToolBox",
}


class HQGarageKit:
    """Builds CAD-detailed Blender meshes grounded flush on stud surfaces."""

    def __init__(self, prefix):
        self.prefix = prefix
        self.meshes = {}

    def batch(self, region, finish):
        batch_region = region if region in KEEP_SEPARATE_REGIONS else "Batch"
        key = (batch_region, finish)
        if key not in self.meshes:
            self.meshes[key] = bmesh.new()
        return self.meshes[key]

    def box(self, region, finish, center, size, bevel=0.015, yaw_deg=0.0, rot_bl=None):
        bl_sz = (size[0], size[2], size[1])
        euler = rot_bl if rot_bl is not None else ((0.0, 0.0, math.radians(yaw_deg)) if abs(yaw_deg) > 1e-4 else None)
        add_box(self.batch(region, finish), bl_sz, to_blender(center), bevel, euler)

    def cyl(self, region, finish, center, radius, depth, axis=(0, 1, 0), segs=22, bevel=0.0, radius2=None):
        rot = Vector((0, 0, 1)).rotation_difference(to_blender(axis).normalized()).to_euler()
        add_cyl(self.batch(region, finish), radius, depth, segs=segs, center=to_blender(center),
                rot_euler=rot, bevel_caps=bevel, radius2=radius2)

    def strut(self, region, finish, p1, p2, radius=0.035, segs=10):
        add_strut(self.batch(region, finish), to_blender(p1), to_blender(p2), radius, segs, joint_ends=False)

    def sphere(self, region, finish, center, radius, segs=14, rings=10):
        add_sphere(self.batch(region, finish), radius, to_blender(center), segs=segs, rings=rings)

    def connect_profiles(self, region, finish, profiles, cap=True, closed=False):
        bm = self.batch(region, finish)
        rings = [[bm.verts.new(to_blender(v)) for v in prof] for prof in profiles]
        if cap:
            bm.faces.new(rings[0][::-1])
            bm.faces.new(rings[-1])
        pairs = list(zip(rings, rings[1:] + rings[:1] if closed else rings[1:]))
        for r0, r1 in pairs:
            for i in range(len(r0)):
                j = (i + 1) % len(r0)
                bm.faces.new([r0[i], r0[j], r1[j], r1[i]])

    def plate(self, region, finish, center, axis, thickness, profile):
        self.connect_profiles(region, finish, [
            [plane_point(center, axis, side, u, v) for u, v in profile]
            for side in (-thickness * 0.5, thickness * 0.5)
        ])

    def frame(self, region, finish, center, axis, thickness, outer, inner):
        assert len(outer) == len(inner)
        self.connect_profiles(region, finish, [
            [plane_point(center, axis, d, u, v) for u, v in prof]
            for d, prof in ((-thickness * 0.5, outer), (thickness * 0.5, outer),
                            (thickness * 0.5, inner), (-thickness * 0.5, inner))
        ], cap=False, closed=True)

    def round_profile(self, region, finish, center, axis, rings, segs=28):
        self.connect_profiles(region, finish, [
            [plane_point(center, axis, d, u, v) for u, v in circle(r, segs)]
            for d, r in rings
        ])

    def vented_plate(self, region, finish, center, axis, cols, rows, pitch):
        bm = self.batch(region, finish)
        square = [(u / max(abs(u), abs(v)), v / max(abs(u), abs(v))) for u, v in circle(1, 8)]
        hole = circle(pitch * 0.34, 8)
        for row in range(rows):
            v = (row - (rows - 1) * 0.5) * pitch
            for col in range(cols):
                u = (col - (cols - 1) * 0.5) * pitch
                rim = [bm.verts.new(to_blender(plane_point(center, axis, 0, u + a * pitch * 0.5, v + b * pitch * 0.5)))
                       for a, b in square]
                loops = [[bm.verts.new(to_blender(plane_point(center, axis, -d, u + a, v + b)))
                          for a, b in hole] for d in (0, 0.015)]
                for i in range(8):
                    j = (i + 1) % 8
                    bm.faces.new([rim[i], rim[j], loops[0][j], loops[0][i]])
                    bm.faces.new([loops[0][i], loops[0][j], loops[1][j], loops[1][i]])

    def rotor(self, region, finish, center, radius, axis, blades=7):
        self.round_profile(region, finish, center, axis, [
            (-radius * 0.14, radius * 0.30),
            (radius * 0.10, radius * 0.30),
            (radius * 0.18, radius * 0.25),
        ], segs=24)
        for n in range(blades):
            ang = math.tau * n / blades
            outline = [
                (math.cos(ang + a) * radius * r, math.sin(ang + a) * radius * r)
                for r, a in ((0.27, -0.34), (0.58, -0.25), (0.87, -0.06), (1.0, 0.18),
                             (0.94, 0.40), (0.78, 0.43), (0.52, 0.31), (0.28, 0.20))
            ]
            self.connect_profiles(region, finish, [
                [plane_point(center, axis, d + u * 0.08, u, v) for u, v in outline]
                for d in (-0.016, 0.016)
            ])

    def planar_panel(self, region, finish, center, facing, width, height, thickness=0.04):
        """Create a rectangular graphic panel with upright 1:1 UVs facing "+z", "-z", "+x", "-x", or "+y"."""
        bm = self.batch(region, finish)
        uv_layer = bm.loops.layers.uv.active or bm.loops.layers.uv.new("UVMap")
        cx, cy, cz = center
        hw, hh, ht = width * 0.5, height * 0.5, thickness * 0.5

        if facing == "+z":
            u_ax, v_ax, n_ax = (1, 0, 0), (0, 1, 0), (0, 0, 1)
        elif facing == "-z":
            u_ax, v_ax, n_ax = (-1, 0, 0), (0, 1, 0), (0, 0, -1)
        elif facing == "-x":
            u_ax, v_ax, n_ax = (0, 0, 1), (0, 1, 0), (-1, 0, 0)
        elif facing == "+x":
            u_ax, v_ax, n_ax = (0, 0, -1), (0, 1, 0), (1, 0, 0)
        else:  # "+y" (horizontal tabletop mat viewed from front/above -Z/+Z)
            u_ax, v_ax, n_ax = (0, 0, 1), (-1, 0, 0), (0, 1, 0)

        def pt(su, sv, sn):
            return to_blender((
                cx + u_ax[0] * su * hw + v_ax[0] * sv * hh + n_ax[0] * sn * ht,
                cy + u_ax[1] * su * hw + v_ax[1] * sv * hh + n_ax[1] * sn * ht,
                cz + u_ax[2] * su * hw + v_ax[2] * sv * hh + n_ax[2] * sn * ht,
            ))

        # Front (+1) and Back (-1) quads
        f0 = bm.verts.new(pt(-1, -1, 1))
        f1 = bm.verts.new(pt(1, -1, 1))
        f2 = bm.verts.new(pt(1, 1, 1))
        f3 = bm.verts.new(pt(-1, 1, 1))
        b0 = bm.verts.new(pt(-1, -1, -1))
        b1 = bm.verts.new(pt(1, -1, -1))
        b2 = bm.verts.new(pt(1, 1, -1))
        b3 = bm.verts.new(pt(-1, 1, -1))

        front = bm.faces.new([f0, f1, f2, f3])
        back = bm.faces.new([b3, b2, b1, b0])
        sides = [
            bm.faces.new([b0, b1, f1, f0]),
            bm.faces.new([b1, b2, f2, f1]),
            bm.faces.new([b2, b3, f3, f2]),
            bm.faces.new([b3, b0, f0, f3]),
        ]
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for f_face in (front, back):
            for loop, uv in zip(f_face.loops, uvs):
                loop[uv_layer].uv = uv
        for sf in sides:
            for loop in sf.loops:
                loop[uv_layer].uv = (0.02, 0.02)

    def smooth_pipe(self, region, finish, flange_finish, waypoints, radius, bend_r=0.9, segs=18):
        """Swept cylindrical duct with rounded elbow fillets & parallel-transport (Bishop) frames."""
        pts = [to_blender(p) for p in waypoints]
        sampled = [pts[0]]
        flange_pts = []
        for i in range(1, len(pts) - 1):
            p_prev, p_cur, p_next = pts[i - 1], pts[i], pts[i + 1]
            v1 = p_prev - p_cur
            v2 = p_next - p_cur
            l1, l2 = v1.length, v2.length
            d = min(bend_r, l1 * 0.42, l2 * 0.42)
            t1 = p_cur + v1.normalized() * d
            t2 = p_cur + v2.normalized() * d
            flange_pts.append((t1, (-v1).normalized()))
            flange_pts.append((t2, v2.normalized()))
            # Quadratic Bezier arc along corner fillet
            for k in range(7):
                t = k / 6.0
                q = ((1 - t) ** 2) * t1 + (2 * (1 - t) * t) * p_cur + (t ** 2) * t2
                sampled.append(q)
        sampled.append(pts[-1])

        bm = self.batch(region, finish)
        # Compute parallel-transport frames (Bishop) so tube never twists at turns
        t0 = (sampled[1] - sampled[0]).normalized()
        up = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
        n_vec = t0.cross(up).normalized()
        b_vec = t0.cross(n_vec).normalized()

        rings = []
        for idx, pt in enumerate(sampled):
            if idx == 0:
                tang = (sampled[1] - sampled[0]).normalized()
            elif idx == len(sampled) - 1:
                tang = (sampled[-1] - sampled[-2]).normalized()
            else:
                tang = (sampled[idx + 1] - sampled[idx - 1]).normalized()
            if idx > 0:
                rot_q = prev_t.rotation_difference(tang)
                n_vec = (rot_q @ n_vec).normalized()
                b_vec = tang.cross(n_vec).normalized()
            prev_t = tang
            ring = [
                bm.verts.new(pt + (n_vec * math.cos(math.tau * k / segs) + b_vec * math.sin(math.tau * k / segs)) * radius)
                for k in range(segs)
            ]
            rings.append(ring)

        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
        for i in range(len(rings) - 1):
            r0, r1 = rings[i], rings[i + 1]
            for k in range(segs):
                kn = (k + 1) % segs
                bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]])

        if flange_finish:
            for fpt, ftang in flange_pts:
                self.cyl(region, flange_finish, to_world(fpt), radius * 1.16, 0.14, axis=to_world(ftang), segs=segs, bevel=0.012)


def export_hq_garage(kit, garage_id, meta):
    """Bake UVs, clean geometry, enforce <=18k tris, pack PBR textures, export .blend/.glb/manifest."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"

    objs = []
    manifest = {
        "garageId": garage_id,
        "metersPerStud": STUD,
        "worldCenterXZ": meta["worldCenterXZ"],
        "width": meta["width"],
        "height": meta["height"],
        "depth": meta["depth"],
        "expectedHeightStuds": None,
        "minYStuds": None,
        "orientCheck": meta["orientCheck"],
        "meshes": {},
        "shell": meta["shell"],
        "lights": meta["lights"],
        "signs": meta["signs"],
        "markers": meta["markers"],
    }

    min_y_all = 1e9
    max_y_all = -1e9
    total_tris = 0

    for (region, finish), bm in kit.meshes.items():
        if len(bm.verts) == 0:
            bm.free()
            continue
        fin = FINISHES[finish]
        name = f"{kit.prefix}_{region}_{finish}"

        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-4)
        ngons = [f for f in bm.faces if len(f.verts) > 4]
        if ngons:
            bmesh.ops.triangulate(bm, faces=ngons)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

        if fin.get("tex") and not fin.get("planar"):
            box_project_uvs(bm, scale=0.22)

        xs = [v.co.x for v in bm.verts]
        ys = [v.co.y for v in bm.verts]
        zs = [v.co.z for v in bm.verts]
        min_y_all = min(min_y_all, min(zs))
        max_y_all = max(max_y_all, max(zs))

        mid = Vector(((min(xs) + max(xs)) * 0.5, (min(ys) + max(ys)) * 0.5, (min(zs) + max(zs)) * 0.5))
        ext = Vector((max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)))

        for v in bm.verts:
            v.co = (v.co - mid) * STUD

        mat = make_pbr_material(f"{kit.prefix}_{finish}", fin)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.data.materials.append(mat)
        obj.location = mid * STUD
        obj.data.calc_loop_triangles()
        tris = len(obj.data.loop_triangles)
        if tris > 18000:
            raise ValueError(f"Mesh {name} exceeds triangle budget: {tris} > 18000")
        total_tris += tris

        manifest["meshes"][name] = {
            "positionStuds": [round(v, 4) for v in to_world(mid)],
            "sizeStuds": [round(float(ext.x), 4), round(float(ext.z), 4), round(float(ext.y), 4)],
            "triangles": tris,
            "hasTex": bool(fin.get("tex")),
            "rgb": list(fin["rgb"]),
            "material": fin["rbxMat"],
            "transparency": fin.get("trans", 0.0),
            "doubleSided": fin.get("double", False),
        }
        objs.append(obj)

    manifest["minYStuds"] = round(min_y_all, 5)
    manifest["expectedHeightStuds"] = round(max_y_all - min_y_all, 5)

    blend_path = OUT_DIR / f"{garage_id}.blend"
    glb_path = OUT_DIR / f"{garage_id}.glb"
    manifest_path = OUT_DIR / f"{garage_id}_manifest.json"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objs:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        use_selection=True,
        export_materials="EXPORT",
        export_normals=True,
        export_texcoords=True,
        export_apply=True,
    )
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    size_mb = glb_path.stat().st_size / (1024 * 1024)
    print(f"[EXPORT HQ OK] {garage_id}: {len(objs)} meshes, {total_tris} tris, {size_mb:.2f} MB -> {glb_path.name}")
    return manifest
