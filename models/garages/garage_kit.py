"""Shared Blender 5.3 authoring toolkit for Tech Foundry's 9 bespoke garages."""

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

from build_workspace_pack import add_box, add_cyl, add_sphere, add_strut, make_mat, new_mesh_obj

OUT_DIR = Path(__file__).resolve().parent / "exports"
OUT_DIR.mkdir(parents=True, exist_ok=True)
STUD = 0.28

# Finish definitions: (sRGB tuple, metallic, roughness, roblox Material name, transparency)
FINISHES = {
    "RawConcrete":   ((112, 116, 120), 0.00, 0.88, "Concrete", 0.0),
    "DampConcrete":  ((82, 86, 90),    0.00, 0.72, "Concrete", 0.0),
    "RustIron":      ((98, 66, 50),    0.45, 0.76, "CorrodedMetal", 0.0),
    "PeelingBlue":   ((76, 88, 96),    0.25, 0.68, "CorrodedMetal", 0.0),
    "RedBrick":      ((146, 76, 58),   0.00, 0.84, "Brick", 0.0),
    "WarmTimber":    ((148, 106, 68),  0.00, 0.66, "WoodPlanks", 0.0),
    "DarkOak":       ((108, 76, 50),   0.00, 0.58, "WoodPlanks", 0.0),
    "Walnut":        ((134, 92, 58),   0.00, 0.52, "Wood", 0.0),
    "OSBHoney":      ((192, 156, 102), 0.00, 0.74, "Wood", 0.0),
    "WhiteSandwich": ((214, 218, 222), 0.05, 0.42, "SmoothPlastic", 0.0),
    "GraphiteSteel": ((56, 60, 66),    0.58, 0.46, "Metal", 0.0),
    "GalvZinc":      ((154, 162, 166), 0.72, 0.44, "Metal", 0.0),
    "Gunmetal":      ((82, 92, 98),    0.52, 0.48, "Metal", 0.0),
    "AlumFrame":     ((176, 182, 188), 0.68, 0.36, "Metal", 0.0),
    "AnodizedAlum":  ((188, 194, 200), 0.72, 0.34, "Metal", 0.0),
    "YellowCrane":   ((212, 160, 38),  0.22, 0.44, "Metal", 0.0),
    "HazardYellow":  ((208, 164, 42),  0.04, 0.48, "SmoothPlastic", 0.0),
    "EnamelGreen":   ((44, 92, 58),    0.16, 0.34, "Metal", 0.0),
    "LabOffWhite":   ((218, 222, 226), 0.04, 0.44, "SmoothPlastic", 0.0),
    "LabBlue":       ((48, 94, 134),   0.08, 0.46, "SmoothPlastic", 0.0),
    "MatteBlack":    ((34, 36, 40),    0.20, 0.54, "SmoothPlastic", 0.0),
    "Brass":         ((184, 154, 92),  0.78, 0.32, "Metal", 0.0),
    "Copper":        ((158, 102, 58),  0.66, 0.38, "Metal", 0.0),
    "DarkFabric":    ((54, 58, 66),    0.00, 0.86, "Fabric", 0.0),
    "BurgundyRug":   ((96, 48, 42),    0.00, 0.88, "Fabric", 0.0),
    "Rubber":        ((34, 36, 38),    0.00, 0.88, "Rubber", 0.0),
    "ClearGlass":    ((176, 204, 218), 0.04, 0.14, "Glass", 0.62),
    "FrostedGlass":  ((196, 206, 210), 0.02, 0.35, "Glass", 0.42),
    "WarmGlass":     ((224, 198, 156), 0.00, 0.22, "Neon", 0.0),
    "Cardboard":     ((158, 128, 88),  0.00, 0.84, "Cardboard", 0.0),
    "OliveTote":     ((104, 114, 84),  0.04, 0.58, "SmoothPlastic", 0.0),
    "BlueTote":      ((74, 118, 146),  0.06, 0.52, "SmoothPlastic", 0.0),
    "RedTool":       ((166, 52, 42),   0.18, 0.42, "Metal", 0.0),
    "CircuitGreen":  ((34, 92, 62),    0.08, 0.48, "SmoothPlastic", 0.0),
    "PaperCream":    ((222, 212, 182), 0.00, 0.78, "SmoothPlastic", 0.0),
    "Foliage":       ((62, 104, 58),   0.00, 0.74, "Grass", 0.0),
    "ScreenGlow":    ((74, 118, 156),  0.00, 0.20, "Neon", 0.0),
    "WarmBulb":      ((224, 196, 152), 0.00, 0.20, "Neon", 0.0),
    "CoolBulb":      ((198, 216, 232), 0.00, 0.20, "Neon", 0.0),
    "NeutralBulb":   ((214, 222, 228), 0.00, 0.20, "Neon", 0.0),
}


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


def rot_size_y(size, yaw_deg):
    ang = round(yaw_deg) % 180
    if ang == 90:
        return (size[2], size[1], size[0])
    return size


class GarageKit:
    """Builds multi-part architectural & mechanical meshes in Roblox stud coordinates."""

    def __init__(self, prefix):
        self.prefix = prefix
        self.meshes = {}

    def batch(self, region, finish):
        key = (region, finish)
        if key not in self.meshes:
            self.meshes[key] = bmesh.new()
        return self.meshes[key]

    def box(self, region, finish, center, size, bevel=0.015, yaw_deg=0.0, rot_bl=None):
        bl_sz = (size[0], size[2], size[1])
        euler = None
        if rot_bl is not None:
            euler = rot_bl
        elif abs(yaw_deg) > 1e-4:
            euler = (0.0, 0.0, math.radians(yaw_deg))
        add_box(self.batch(region, finish), bl_sz, to_blender(center), bevel, euler)

    def cyl(self, region, finish, center, radius, depth, axis=(0, 1, 0), segs=18, bevel=0.0, radius2=None):
        rot = Vector((0, 0, 1)).rotation_difference(to_blender(axis).normalized()).to_euler()
        add_cyl(self.batch(region, finish), radius, depth, segs=segs, center=to_blender(center),
                rot_euler=rot, bevel_caps=bevel, radius2=radius2)

    def strut(self, region, finish, p1, p2, radius=0.04, segs=10):
        add_strut(self.batch(region, finish), to_blender(p1), to_blender(p2), radius, segs, joint_ends=False)

    def sphere(self, region, finish, center, radius, segs=14, rings=10):
        add_sphere(self.batch(region, finish), radius, to_blender(center), segs=segs, rings=rings)

    def pipe_elbow_duct(self, region, finish, flange_finish, points, radius, segs=18, flange_every=True):
        """Extrude a smooth cylindrical duct along 3D stud waypoints with bolted flanges."""
        pts = [to_blender(p) for p in points]
        bm = self.batch(region, finish)
        rings = []
        for i, pt in enumerate(pts):
            t_prev = pts[max(0, i - 1)]
            t_next = pts[min(len(pts) - 1, i + 1)]
            tang = (t_next - t_prev)
            if tang.length < 1e-5:
                tang = Vector((1, 0, 0))
            tang.normalize()
            up = Vector((0, 0, 1)) if abs(tang.z) < 0.9 else Vector((1, 0, 0))
            across = tang.cross(up).normalized()
            ortho = across.cross(tang).normalized()
            ring = [
                bm.verts.new(pt + (across * math.cos(math.tau * k / segs) + ortho * math.sin(math.tau * k / segs)) * radius)
                for k in range(segs)
            ]
            rings.append((ring, pt, tang))
            if flange_every and 0 < i < len(pts) - 1:
                self.cyl(region, flange_finish, to_world(pt), radius * 1.14, 0.14, axis=to_world(tang), segs=segs, bevel=0.01)

        bm.faces.new(rings[0][0][::-1])
        bm.faces.new(rings[-1][0])
        for i in range(len(rings) - 1):
            r0, r1 = rings[i][0], rings[i + 1][0]
            for k in range(segs):
                kn = (k + 1) % segs
                bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]])

    def louver_panel(self, region, frame_fin, blade_fin, center, width, height, axis="z", blades=6):
        self.box(region, frame_fin, center, (width, height, 0.22) if axis == "z" else (0.22, height, width), bevel=0.02)
        step = (height - 0.3) / max(1, blades)
        for i in range(blades):
            y = center[1] - (height - 0.3) * 0.5 + (i + 0.5) * step
            c = (center[0], y, center[2])
            if axis == "z":
                self.box(region, blade_fin, c, (width - 0.3, 0.08, 0.28), bevel=0.008, rot_bl=(math.radians(28), 0, 0))
            else:
                self.box(region, blade_fin, c, (0.28, 0.08, width - 0.3), bevel=0.008, rot_bl=(0, math.radians(28), 0))


# ---- Bespoke Furniture & Equipment Builders (per-garage variety!) ----

def build_custom_workbench(kit, region, anchor, yaw_deg, style="welded"):
    """Build a detailed bespoke workbench at floor Y=0.6 facing local +Z."""
    def p(lx, ly, lz):
        return rot_y((lx, 0.6 + ly, lz), anchor, yaw_deg)

    def rbox(fin, lx, ly, lz, sx, sy, sz, bev=0.02):
        kit.box(region, fin, p(lx, ly, lz), (sx, sy, sz), bevel=bev, yaw_deg=yaw_deg)

    w, d, h = 8.4, 3.2, 2.85
    if style == "welded":
        top_fin, leg_fin, draw_fin = "Gunmetal", "RustIron", "PeelingBlue"
    elif style == "timber":
        w, d, h = 8.8, 3.4, 2.90
        top_fin, leg_fin, draw_fin = "WarmTimber", "MatteBlack", "DarkOak"
    elif style == "modular":
        w, d, h = 8.4, 3.2, 2.88
        top_fin, leg_fin, draw_fin = "LabBlue", "AlumFrame", "GraphiteSteel"
    elif style == "loft":
        w, d, h = 9.0, 3.6, 2.95
        top_fin, leg_fin, draw_fin = "Walnut", "MatteBlack", "GraphiteSteel"
    elif style == "cleanlab":
        w, d, h = 9.2, 3.4, 2.92
        top_fin, leg_fin, draw_fin = "LabOffWhite", "AnodizedAlum", "LabBlue"
    elif style == "studio":
        w, d, h = 9.4, 3.5, 2.95
        top_fin, leg_fin, draw_fin = "GraphiteSteel", "Brass", "Walnut"
    else:  # industrial / depot
        w, d, h = 9.0, 3.4, 2.90
        top_fin, leg_fin, draw_fin = "GraphiteSteel", "HazardYellow", "Gunmetal"

    # Frame legs & crossbars
    for lx in (-w * 0.45, w * 0.45):
        for lz in (-d * 0.40, d * 0.40):
            rbox(leg_fin, lx, h * 0.5, lz, 0.28, h, 0.28, 0.02)
            rbox("Rubber", lx, 0.06, lz, 0.38, 0.12, 0.38, 0.01)
    rbox(leg_fin, 0, 0.65, -d * 0.36, w * 0.88, 0.18, 0.18, 0.01)
    rbox(leg_fin, -1.8, 1.35, 0, 4.2, 0.14, d * 0.8, 0.01)  # lower storage shelf
    # Side drawer pedestal on right end
    rbox(draw_fin, w * 0.28, 1.48, 0.05, 2.7, 2.3, d * 0.82, 0.03)
    for idx, dy in enumerate((0.68, 1.24, 1.80, 2.32)):
        rbox("GalvZinc" if style != "studio" else "Brass", w * 0.28, dy, d * 0.48, 2.2, 0.42, 0.10, 0.015)
        rbox("AlumFrame" if style != "studio" else "Brass", w * 0.28, dy + 0.08, d * 0.55, 1.3, 0.07, 0.12, 0.01)

    # Benchtop + rubber soldering mat + back riser/pegboard/rail (varied per style!)
    rbox(top_fin, 0, h, 0, w, 0.24, d, 0.035)
    rbox("LabBlue" if style != "timber" else "Rubber", 0.0, h + 0.15, 0.15, 4.4, 0.06, 2.1, 0.015)

    # Solder iron dock + oscilloscope/PSU unit on bench (distinct per style!)
    rbox("GraphiteSteel", -2.9, h + 0.42, -0.5, 1.4, 0.64, 0.9, 0.025)
    rbox("ScreenGlow", -2.9, h + 0.46, -0.02, 0.8, 0.36, 0.06, 0.005)
    rbox("RedTool" if style in ("welded", "industrial") else "LabBlue", -1.6, h + 0.24, -0.75, 0.75, 0.26, 0.55, 0.02)
    # Articulated swing-arm task lamp
    kit.strut(region, leg_fin, p(-3.5, h + 0.12, -1.1), p(-3.2, h + 1.45, -0.9), radius=0.055)
    kit.strut(region, leg_fin, p(-3.2, h + 1.45, -0.9), p(-2.1, h + 1.75, -0.1), radius=0.045)
    rbox(leg_fin, -2.0, h + 1.65, -0.05, 1.25, 0.24, 0.42, 0.025)
    rbox("WarmBulb", -2.0, h + 1.50, -0.05, 1.05, 0.08, 0.28, 0.01)

    if style in ("welded", "industrial"):
        # Cast bench vise on front-left corner + tool rail
        rbox("RustIron", -w * 0.38, h + 0.26, d * 0.34, 0.95, 0.32, 0.65, 0.03)
        rbox("GalvZinc", -w * 0.38, h + 0.32, d * 0.56, 0.16, 0.16, 0.45, 0.01)
    if style in ("timber", "welded", "industrial"):
        # Back tool rail with upper shelf
        rbox(leg_fin, 0, h + 1.2, -d * 0.46, w * 0.95, 2.2, 0.14, 0.02)
        rbox(top_fin, 0, h + 2.25, -d * 0.34, w * 0.96, 0.14, 0.78, 0.02)
    elif style in ("modular", "cleanlab", "studio"):
        # Sleek open gantry bar with bins/LED rail (no heavy wall block so windows/walls stay open!)
        for gx in (-w * 0.43, w * 0.43):
            rbox(leg_fin, gx, h + 1.15, -d * 0.42, 0.22, 2.1, 0.22, 0.02)
        rbox(leg_fin, 0, h + 2.15, -d * 0.42, w * 0.90, 0.18, 0.24, 0.02)
        rbox("NeutralBulb", 0, h + 2.02, -d * 0.34, w * 0.80, 0.08, 0.14, 0.008)

    # Bench stool tucked slightly in front
    kit.cyl(region, "MatteBlack", p(-0.2, 0.9, d * 0.82), 0.14, 1.5, axis=(0, 1, 0), segs=12)
    kit.cyl(region, "DarkFabric" if style != "timber" else "WarmTimber", p(-0.2, 1.72, d * 0.82), 0.68, 0.22, axis=(0, 1, 0), segs=18, bevel=0.03)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        kit.strut(region, "MatteBlack", p(-0.2, 0.28, d * 0.82), p(-0.2 + math.cos(a) * 0.75, 0.08, d * 0.82 + math.sin(a) * 0.75), radius=0.05)


def build_custom_pc(kit, region, anchor, yaw_deg, style="old"):
    """Build a bespoke PC workstation desk, dual/single monitors, PC tower & chair facing local +Z."""
    def p(lx, ly, lz):
        return rot_y((lx, 0.6 + ly, lz), anchor, yaw_deg)

    def rbox(fin, lx, ly, lz, sx, sy, sz, bev=0.02):
        kit.box(region, fin, p(lx, ly, lz), (sx, sy, sz), bevel=bev, yaw_deg=yaw_deg)

    w, d, h = 5.6, 2.8, 2.65
    if style == "old":
        top_fin, leg_fin, dual = "WarmTimber", "RustIron", False
    elif style == "modular":
        top_fin, leg_fin, dual = "WhiteSandwich", "GraphiteSteel", True
    elif style == "loft":
        top_fin, leg_fin, dual = "Walnut", "MatteBlack", True
    elif style == "cleanlab":
        top_fin, leg_fin, dual = "LabOffWhite", "AnodizedAlum", True
    elif style == "studio":
        top_fin, leg_fin, dual = "Walnut", "Brass", True
    else:
        top_fin, leg_fin, dual = "DarkOak", "Gunmetal", True

    rbox(top_fin, 0, h, 0, w, 0.20, d, 0.03)
    for lx in (-w * 0.44, w * 0.44):
        for lz in (-d * 0.40, d * 0.40):
            rbox(leg_fin, lx, h * 0.5, lz, 0.22, h, 0.22, 0.02)

    # PC Tower
    rbox("GraphiteSteel" if style != "cleanlab" else "LabOffWhite", -w * 0.34, h + 0.82, -0.2, 0.92, 1.44, 1.75, 0.03)
    rbox("ScreenGlow" if style != "old" else "WarmBulb", -w * 0.34, h + 0.82, 0.68, 0.08, 0.42, 0.06, 0.008)

    # Monitor(s) + Stand
    rbox("MatteBlack", 0.35, h + 0.20, -0.65, 0.8, 0.10, 0.65, 0.015)
    rbox("MatteBlack", 0.35, h + 0.55, -0.78, 0.18, 0.72, 0.16, 0.015)
    if dual:
        rbox("MatteBlack", -0.35, h + 1.25, -0.72, 2.15, 1.28, 0.12, 0.02)
        rbox("ScreenGlow", -0.35, h + 1.25, -0.64, 1.98, 1.12, 0.04, 0.005)
        rbox("MatteBlack", 1.75, h + 1.25, -0.65, 1.75, 1.15, 0.12, 0.02)
        rbox("ScreenGlow", 1.75, h + 1.25, -0.57, 1.60, 1.00, 0.04, 0.005)
    else:
        rbox("MatteBlack", 0.45, h + 1.18, -0.68, 2.1, 1.35, 0.24, 0.025)
        rbox("ScreenGlow", 0.45, h + 1.18, -0.54, 1.85, 1.10, 0.05, 0.005)

    # Keyboard + Mouse
    rbox("MatteBlack", 0.2, h + 0.14, 0.45, 1.55, 0.08, 0.52, 0.012)
    rbox("MatteBlack", 1.35, h + 0.14, 0.48, 0.28, 0.08, 0.42, 0.015)

    # Office Chair
    rbox("DarkFabric", 0.3, 1.55, d * 0.76, 1.65, 0.24, 1.55, 0.04)
    rbox("DarkFabric", 0.3, 2.55, d * 0.98, 1.55, 1.85, 0.26, 0.04)
    kit.cyl(region, "MatteBlack", p(0.3, 0.85, d * 0.76), 0.14, 1.2, axis=(0, 1, 0), segs=12)
    for k in range(5):
        a = math.radians(72 * k)
        kit.strut(region, "MatteBlack", p(0.3, 0.28, d * 0.76), p(0.3 + math.cos(a) * 0.85, 0.08, d * 0.76 + math.sin(a) * 0.85), radius=0.05)


def build_storage_rack(kit, region, anchor, yaw_deg, width=6.2, height=6.4, tiers=3, style="metal"):
    """Build bolted industrial/wood/lab storage rack with totes and boxes at floor Y=0.6."""
    def p(lx, ly, lz):
        return rot_y((lx, 0.6 + ly, lz), anchor, yaw_deg)

    def rbox(fin, lx, ly, lz, sx, sy, sz, bev=0.02):
        kit.box(region, fin, p(lx, ly, lz), (sx, sy, sz), bevel=bev, yaw_deg=yaw_deg)

    d = 2.2
    post_fin = "Walnut" if style == "wood" else ("AnodizedAlum" if style == "lab" else "Gunmetal")
    shelf_fin = "WarmTimber" if style == "wood" else ("LabOffWhite" if style == "lab" else "GalvZinc")

    for lx in (-width * 0.46, width * 0.46):
        for lz in (-d * 0.44, d * 0.44):
            rbox(post_fin, lx, height * 0.5, lz, 0.20, height, 0.20, 0.015)

    for t in range(tiers):
        sy = 0.65 + t * ((height - 1.2) / max(1, tiers - 1))
        rbox(shelf_fin, 0, sy, 0, width - 0.1, 0.14, d, 0.018)
        # Populate each shelf differently with totes/boxes
        for k, bx in enumerate((-width * 0.28, 0.0, width * 0.28)):
            kind = (t + k) % 3
            if kind == 0:
                rbox("BlueTote" if style != "wood" else "Cardboard", bx, sy + 0.52, 0, 1.5, 0.88, 1.65, 0.035)
                rbox("GraphiteSteel", bx, sy + 0.98, 0, 1.56, 0.10, 1.70, 0.02)
            elif kind == 1:
                rbox("OliveTote" if style != "lab" else "LabBlue", bx, sy + 0.48, 0, 1.45, 0.80, 1.6, 0.035)
            else:
                rbox("Cardboard", bx, sy + 0.56, 0, 1.55, 0.96, 1.65, 0.025)


def build_tool_chest(kit, region, anchor, yaw_deg, chest_fin="RedTool"):
    """Build custom wheeled tool drawer chest at floor Y=0.6 facing local +Z."""
    def p(lx, ly, lz):
        return rot_y((lx, 0.6 + ly, lz), anchor, yaw_deg)

    def rbox(fin, lx, ly, lz, sx, sy, sz, bev=0.025):
        kit.box(region, fin, p(lx, ly, lz), (sx, sy, sz), bevel=bev, yaw_deg=yaw_deg)

    rbox(chest_fin, 0, 1.85, 0, 3.6, 2.7, 2.0, 0.05)
    rbox("Rubber", 0, 3.24, 0, 3.66, 0.12, 2.08, 0.02)
    for dy in (0.85, 1.38, 1.90, 2.40, 2.88):
        rbox(chest_fin, 0, dy, 1.02, 3.25, 0.42, 0.10, 0.015)
        rbox("AlumFrame", 0, dy + 0.10, 1.10, 2.75, 0.07, 0.12, 0.01)
    for wx in (-1.4, 1.4):
        for wz in (-0.7, 0.7):
            kit.cyl(region, "Rubber", p(wx, 0.25, wz), 0.22, 0.18, axis=(1, 0, 0), segs=14, bevel=0.02)


def build_breaker_box(kit, region, anchor, yaw_deg=0.0, big=False):
    """Build detailed electrical panel with switches & conduits facing local +Z."""
    def p(lx, ly, lz):
        return rot_y((lx, ly, lz), anchor, yaw_deg)

    def rbox(fin, lx, ly, lz, sx, sy, sz, bev=0.02):
        kit.box(region, fin, p(lx, ly, lz), (sx, sy, sz), bevel=bev, yaw_deg=yaw_deg)

    w = 2.8 if big else 1.85
    h = 4.2 if big else 2.6
    rbox("Gunmetal" if not big else "GraphiteSteel", 0, 0, 0, w, h, 0.55, 0.03)
    rbox("AlumFrame", 0, 0, 0.28, w - 0.3, h - 0.35, 0.08, 0.015)
    rbox("RedTool", -w * 0.26, -h * 0.22, 0.35, 0.35, 0.35, 0.14, 0.015)
    rbox("CircuitGreen", w * 0.24, h * 0.22, 0.34, 0.18, 0.18, 0.10, 0.01)


def export_garage(kit, garage_id, meta):
    """Build Blender scene for one garage, verify budgets & export .blend/.glb/manifest.json."""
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
        rgb, metal, rough, rbx_mat, trans = FINISHES[finish]
        name = f"{kit.prefix}_{region}_{finish}"

        xs = [v.co.x for v in bm.verts]
        ys = [v.co.y for v in bm.verts]
        zs = [v.co.z for v in bm.verts]
        # Track world-up (Blender Z -> Roblox Y) across full scene
        min_y_all = min(min_y_all, min(zs))
        max_y_all = max(max_y_all, max(zs))

        mid = Vector(((min(xs) + max(xs)) * 0.5, (min(ys) + max(ys)) * 0.5, (min(zs) + max(zs)) * 0.5))
        ext = Vector((max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)))

        for v in bm.verts:
            v.co = (v.co - mid) * STUD

        mat = make_mat(f"{kit.prefix}_{finish}", rgb, metal, rough)
        if trans > 0:
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            bsdf.inputs["Alpha"].default_value = 1.0 - trans

        obj = new_mesh_obj(name, bm, mat, rbx_mat, rgb, smooth=False)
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
            "rgb": list(rgb),
            "material": rbx_mat,
            "transparency": trans,
            "doubleSided": (finish in ("ClearGlass", "FrostedGlass", "WarmGlass")),
        }
        objs.append(obj)

    manifest["expectedHeightStuds"] = round(max_y_all - min_y_all, 5)
    manifest["minYStuds"] = round(min_y_all, 5)

    bpy.ops.object.select_all(action="DESELECT")
    for obj in objs:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.context.preferences.filepaths.save_version = 0

    blend_path = OUT_DIR / f"{garage_id}.blend"
    glb_path = OUT_DIR / f"{garage_id}.glb"
    man_path = OUT_DIR / f"{garage_id}_manifest.json"

    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_yup=True,
        export_lights=False,
        export_cameras=False,
    )
    size_mb = glb_path.stat().st_size / (1024 * 1024)
    if size_mb > 18.0:
        raise ValueError(f"{glb_path} exceeds 18 MB limit: {size_mb:.2f} MB")

    man_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[EXPORT OK] {garage_id}: {len(objs)} meshes, {total_tris} tris, {size_mb:.2f} MB -> {glb_path.name}")
    return manifest
