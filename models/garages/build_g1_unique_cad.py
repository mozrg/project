"""100% Original Soviet/Post-Soviet GSK CAD Model Pack (Blender 5.3) for Tier1_ConcreteGSK.

Zero reused assets from Workspace.Workshop — all 7 multi-part assemblies are built
from scratch in bmesh with beveled chamfers, rounded profiles, and swept circular ducting.
"""

import math
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import hq_garage_kit as hq
from hq_garage_kit import HQGarageKit, chamfered_rect, circle, export_hq_garage, rot_y


class SeparateRegionKit(HQGarageKit):
    """Keeps every (region, finish) pair as a separate mesh object without cross-prop batching."""

    def batch(self, region, finish):
        key = (region, finish)
        if key not in self.meshes:
            self.meshes[key] = bmesh.new()
        return self.meshes[key]


# Register original untextured flat-PBR CAD finishes (0 embedded PNGs, native Studio materials)
hq.FINISHES.update({
    "OakPlank":       {"rgb": (146, 102, 62),  "metal": 0.00, "rough": 0.62, "rbxMat": "WoodPlanks"},
    "SteelCharcoal":  {"rgb": (48, 53, 59),    "metal": 0.60, "rough": 0.44, "rbxMat": "Metal"},
    "OliveSteel":     {"rgb": (74, 88, 62),    "metal": 0.36, "rough": 0.54, "rbxMat": "CorrodedMetal"},
    "TealHammer":     {"rgb": (52, 84, 102),   "metal": 0.34, "rough": 0.48, "rbxMat": "Metal"},
    "GalvMetal":      {"rgb": (164, 170, 176), "metal": 0.72, "rough": 0.36, "rbxMat": "Metal"},
    "Gunmetal":       {"rgb": (68, 74, 80),    "metal": 0.65, "rough": 0.42, "rbxMat": "Metal"},
    "CastIron":       {"rgb": (118, 122, 118), "metal": 0.48, "rough": 0.68, "rbxMat": "Metal"},
    "RedEnamel":      {"rgb": (168, 40, 34),   "metal": 0.24, "rough": 0.40, "rbxMat": "Metal"},
    "AlumTrim":       {"rgb": (186, 192, 198), "metal": 0.80, "rough": 0.28, "rbxMat": "Metal"},
    "CopperCoil":     {"rgb": (176, 106, 58),  "metal": 0.78, "rough": 0.32, "rbxMat": "Metal"},
    "RubberDark":     {"rgb": (28, 30, 34),    "metal": 0.00, "rough": 0.88, "rbxMat": "Fabric"},
    "FabricCharcoal": {"rgb": (42, 46, 52),    "metal": 0.00, "rough": 0.84, "rbxMat": "Fabric"},
    "CrateWood":      {"rgb": (152, 120, 82),  "metal": 0.00, "rough": 0.78, "rbxMat": "WoodPlanks"},
    "CorkMat":        {"rgb": (158, 118, 74),  "metal": 0.00, "rough": 0.86, "rbxMat": "Cork"},
    "Brass":          {"rgb": (196, 160, 72),  "metal": 0.82, "rough": 0.30, "rbxMat": "Metal"},
    "SlateCase":      {"rgb": (58, 64, 72),    "metal": 0.25, "rough": 0.46, "rbxMat": "Metal"},
    "CreamDial":      {"rgb": (214, 210, 192), "metal": 0.00, "rough": 0.55, "rbxMat": "SmoothPlastic"},
    "PCBGreen":       {"rgb": (28, 96, 52),    "metal": 0.12, "rough": 0.42, "rbxMat": "SmoothPlastic"},
    "GlassSmoked":    {"rgb": (140, 172, 196), "metal": 0.05, "rough": 0.10, "rbxMat": "Glass", "alpha": 0.24, "trans": 0.72, "double": True},
    "ScreenDark":     {"rgb": (20, 26, 34),    "metal": 0.08, "rough": 0.22, "rbxMat": "SmoothPlastic"},
    "ESDTeal":        {"rgb": (34, 84, 98),    "metal": 0.00, "rough": 0.76, "rbxMat": "SmoothPlastic"},
    "LEDGreen":       {"rgb": (64, 210, 108),  "metal": 0.00, "rough": 0.20, "rbxMat": "Neon", "emissive": 0.90},
    "LEDRed":         {"rgb": (214, 58, 48),   "metal": 0.00, "rough": 0.20, "rbxMat": "Neon", "emissive": 0.90},
    "LEDBlue":        {"rgb": (72, 192, 245),  "metal": 0.00, "rough": 0.20, "rbxMat": "Neon", "emissive": 0.90},
    "WarmGlow":       {"rgb": (244, 212, 162), "metal": 0.00, "rough": 0.20, "rbxMat": "Neon", "emissive": 0.95},
    "YellowBin":      {"rgb": (208, 164, 38),  "metal": 0.04, "rough": 0.45, "rbxMat": "SmoothPlastic"},
    "BlueBin":        {"rgb": (48, 106, 176),  "metal": 0.04, "rough": 0.45, "rbxMat": "SmoothPlastic"},
    "RedBin":         {"rgb": (178, 46, 46),   "metal": 0.04, "rough": 0.45, "rbxMat": "SmoothPlastic"},
    "GreenBin":       {"rgb": (52, 142, 74),   "metal": 0.04, "rough": 0.45, "rbxMat": "SmoothPlastic"},
})


def build_g1_unique_cad():
    # Local coords relative to worldCenterXZ = (70.0, 0.0)
    W, H, D = 30.0, 13.12, 24.0
    FLOOR_Y = 0.60
    CEIL_Y = 12.52
    WALL_L = -14.60
    WALL_R = +14.60
    WALL_B = -11.60
    WALL_F = +11.60

    kit = SeparateRegionKit("G1U")

    # =====================================================================
    # 1. WB — Heavy Soviet Welded Oak + Steel Workbench (Right Wall, z = -1.20, facing -X)
    # =====================================================================
    wb_z = -1.20
    TOP_Y = 3.75
    leg_xs = (11.50, 14.30)
    leg_zs = (-5.20, -1.20, 2.80)
    for lx in leg_xs:
        for lz in leg_zs:
            kit.box("WB_Frame", "RubberDark", (lx, FLOOR_Y + 0.04, lz), (0.24, 0.08, 0.24), bevel=0.015)
            kit.box("WB_Frame", "SteelCharcoal", (lx, FLOOR_Y + 0.08 + 1.435, lz), (0.18, 2.87, 0.18), bevel=0.015)
            # Corner gussets near top apron
            kit.box("WB_Frame", "Gunmetal", (lx + (-0.12 if lx < 13 else 0.12), 3.38, lz), (0.12, 0.24, 0.22), bevel=0.01)

    # Side & longitudinal frame stretchers + lower shelf
    for lz in leg_zs:
        kit.box("WB_Frame", "SteelCharcoal", (12.90, 1.18, lz), (2.80, 0.12, 0.14), bevel=0.01)
    kit.box("WB_Frame", "SteelCharcoal", (11.50, 3.44, wb_z), (0.16, 0.20, 8.15), bevel=0.01)
    kit.box("WB_Frame", "SteelCharcoal", (14.30, 3.44, wb_z), (0.16, 0.20, 8.15), bevel=0.01)
    kit.box("WB_Frame", "Gunmetal", (12.90, 1.28, wb_z), (2.75, 0.08, 7.90), bevel=0.015)
    # Front steel bullnose strip
    kit.box("WB_Frame", "Gunmetal", (11.27, 3.65, wb_z), (0.08, 0.21, 8.62), bevel=0.012)

    # Thick oiled laminated oak plank staves (x = 11.30..14.50, y = 3.55..3.75)
    for p_idx in range(6):
        px = 11.58 + p_idx * 0.53
        kit.box("WB_Top", "OakPlank", (px, 3.65, wb_z), (0.515, 0.20, 8.60), bevel=0.018)

    # Under-bench riveted olive-drab 4-drawer tool pedestal (z = -5.15..-2.65)
    kit.box("WB_Pedestal", "OliveSteel", (12.90, 2.42, -3.90), (2.68, 2.22, 2.48), bevel=0.03)
    for d in range(4):
        dy = 3.16 - d * 0.48
        kit.box("WB_Pedestal", "SteelCharcoal", (11.54, dy, -3.90), (0.06, 0.40, 2.18), bevel=0.01)
        kit.box("WB_Pedestal", "OliveSteel", (11.49, dy, -3.90), (0.06, 0.36, 2.12), bevel=0.015)
        kit.box("WB_PedPulls", "AlumTrim", (11.42, dy + 0.06, -3.90), (0.08, 0.055, 1.65), bevel=0.012)
    kit.cyl("WB_PedPulls", "AlumTrim", (11.45, 3.38, -2.92), 0.055, 0.05, axis=(1, 0, 0), segs=14)

    # Louvered heavy dark-steel pegboard + hooded top shelf + SMD bins + hung tools
    kit.box("WB_Pegboard", "SteelCharcoal", (14.44, 5.08, wb_z), (0.10, 2.66, 8.20), bevel=0.015)
    for rail_y in (4.35, 4.95, 5.55):
        kit.box("WB_Pegboard", "Gunmetal", (14.37, rail_y, wb_z), (0.04, 0.09, 7.80), bevel=0.008)
    kit.box("WB_Pegboard", "SteelCharcoal", (14.08, 6.18, wb_z), (0.76, 0.09, 8.20), bevel=0.015)
    kit.box("WB_Pegboard", "Gunmetal", (13.72, 6.32, wb_z), (0.06, 0.22, 8.20), bevel=0.01)

    for b_idx, bfin in enumerate(("YellowBin", "BlueBin", "RedBin", "GreenBin")):
        bz = -4.60 + b_idx * 0.72
        kit.box("WB_Bins", bfin, (14.02, 6.40, bz), (0.58, 0.36, 0.56), bevel=0.025)
        kit.box("WB_Bins", "Gunmetal", (13.72, 6.42, bz), (0.03, 0.14, 0.32), bevel=0.005)

    # Hung combo wrenches (3 sizes) + pliers + 4 screwdrivers + copper solder spool
    for w_idx in range(3):
        wz = -0.35 + w_idx * 0.34
        wh = 0.74 - w_idx * 0.10
        kit.box("WB_HandTools", "AlumTrim", (14.31, 5.10, wz), (0.04, wh, 0.075), bevel=0.008)
        kit.cyl("WB_HandTools", "AlumTrim", (14.31, 5.10 + wh * 0.52, wz), 0.07, 0.04, axis=(1, 0, 0), segs=12)
        kit.cyl("WB_HandTools", "AlumTrim", (14.31, 5.10 - wh * 0.52, wz), 0.065, 0.04, axis=(1, 0, 0), segs=12)

    for s_idx, sfin in enumerate(("RedBin", "YellowBin", "BlueBin", "GreenBin")):
        sz = 0.85 + s_idx * 0.30
        kit.cyl("WB_HandTools", sfin, (14.30, 5.36, sz), 0.055, 0.32, axis=(0, 1, 0), segs=12, bevel=0.01)
        kit.cyl("WB_HandTools", "AlumTrim", (14.30, 4.92, sz), 0.018, 0.56, axis=(0, 1, 0), segs=10)

    # Wire spool bracket + wound copper spool
    kit.box("WB_HandTools", "Gunmetal", (14.20, 5.10, -1.75), (0.48, 0.06, 0.06), bevel=0.008)
    kit.cyl("WB_HandTools", "CopperCoil", (14.08, 5.10, -1.75), 0.17, 0.24, axis=(1, 0, 0), segs=18)
    kit.cyl("WB_HandTools", "AlumTrim", (13.95, 5.10, -1.75), 0.21, 0.03, axis=(1, 0, 0), segs=18)
    kit.cyl("WB_HandTools", "AlumTrim", (14.21, 5.10, -1.75), 0.21, 0.03, axis=(1, 0, 0), segs=18)

    # Bolted Cast-Iron Bench Vise (x = +11.80, z = +2.35, botY = 3.75)
    vx, vz = 11.80, 2.35
    kit.cyl("WB_Vise", "Gunmetal", (vx, TOP_Y + 0.06, vz), 0.34, 0.12, axis=(0, 1, 0), segs=20, bevel=0.015)
    kit.box("WB_Vise", "TealHammer", (vx + 0.14, TOP_Y + 0.32, vz), (0.44, 0.40, 0.28), bevel=0.025)
    kit.box("WB_Vise", "TealHammer", (vx - 0.18, TOP_Y + 0.32, vz), (0.34, 0.40, 0.26), bevel=0.025)
    kit.box("WB_Vise", "AlumTrim", (vx + 0.02, TOP_Y + 0.44, vz), (0.04, 0.14, 0.28), bevel=0.005)
    kit.box("WB_Vise", "AlumTrim", (vx - 0.04, TOP_Y + 0.44, vz), (0.04, 0.14, 0.28), bevel=0.005)
    kit.cyl("WB_Vise", "Gunmetal", (vx - 0.36, TOP_Y + 0.26, vz), 0.06, 0.28, axis=(1, 0, 0), segs=14)
    kit.cyl("WB_Vise", "AlumTrim", (vx - 0.48, TOP_Y + 0.26, vz), 0.025, 0.72, axis=(0, 0, 1), segs=10)
    kit.sphere("WB_Vise", "AlumTrim", (vx - 0.48, TOP_Y + 0.26, vz - 0.36), 0.04, segs=10, rings=8)
    kit.sphere("WB_Vise", "AlumTrim", (vx - 0.48, TOP_Y + 0.26, vz + 0.36), 0.04, segs=10, rings=8)

    # Soviet C1-65 Analog Hooded CRT Oscilloscope (x = 13.55, z = -3.45, facing -X)
    ox, oz = 13.55, -3.45
    kit.box("WB_Scope", "SlateCase", (ox, TOP_Y + 0.46, oz), (1.15, 0.88, 1.38), bevel=0.03)
    kit.box("WB_Scope", "AlumTrim", (ox - 0.56, TOP_Y + 0.46, oz), (0.05, 0.80, 1.30), bevel=0.01)
    # Angled glare-visor hood framing CRT display
    visor_outer = chamfered_rect(0.72, 0.56, 0.04)
    visor_inner = chamfered_rect(0.62, 0.46, 0.03)
    kit.frame("WB_Scope", "Gunmetal", (ox - 0.66, TOP_Y + 0.52, oz - 0.24), "x", 0.22, visor_outer, visor_inner)
    kit.box("WB_ScopeScreen", "ScreenDark", (ox - 0.57, TOP_Y + 0.52, oz - 0.24), (0.04, 0.45, 0.61), bevel=0.005)
    # 8 rotary dials + 4 toggle switches + 3 BNC jacks + carry handle
    for row in range(3):
        for col in range(3):
            if row == 2 and col == 2:
                continue
            kit.cyl("WB_Scope", "SteelCharcoal", (ox - 0.61, TOP_Y + 0.68 - row * 0.16, oz + 0.20 + col * 0.16),
                    0.05, 0.07, axis=(1, 0, 0), segs=14, bevel=0.008)
    for bnc in range(3):
        kit.cyl("WB_Scope", "AlumTrim", (ox - 0.61, TOP_Y + 0.18, oz - 0.42 + bnc * 0.22), 0.032, 0.08, axis=(1, 0, 0), segs=12)
    kit.cyl("WB_Scope", "AlumTrim", (ox, TOP_Y + 0.96, oz), 0.03, 1.05, axis=(0, 0, 1), segs=12)
    for hside in (-0.52, 0.52):
        kit.box("WB_Scope", "Gunmetal", (ox, TOP_Y + 0.93, oz + hside), (0.08, 0.10, 0.05), bevel=0.006)

    # Vintage Twin-Analog-Meter Lab PSU (x = 13.60, z = -4.65, facing -X)
    px, pz = 13.60, -4.65
    kit.box("WB_PSU", "SteelCharcoal", (px, TOP_Y + 0.34, pz), (1.00, 0.64, 0.88), bevel=0.025)
    kit.box("WB_PSU", "AlumTrim", (px - 0.49, TOP_Y + 0.34, pz), (0.04, 0.56, 0.80), bevel=0.01)
    for mz in (pz - 0.18, pz + 0.18):
        kit.box("WB_PSUMeters", "CreamDial", (px - 0.52, TOP_Y + 0.44, mz), (0.03, 0.24, 0.28), bevel=0.005)
        kit.box("WB_PSU", "Gunmetal", (px - 0.52, TOP_Y + 0.20, mz), (0.07, 0.09, 0.09), bevel=0.015)
    kit.cyl("WB_PSU", "RedEnamel", (px - 0.52, TOP_Y + 0.12, pz - 0.26), 0.035, 0.08, axis=(1, 0, 0), segs=12)
    kit.cyl("WB_PSU", "RubberDark", (px - 0.52, TOP_Y + 0.12, pz + 0.26), 0.035, 0.08, axis=(1, 0, 0), segs=12)

    # ESD Soldering Mat + Soldering Station + Spring-Arm Task Lamp
    kit.box("WB_ESDMat", "ESDTeal", (12.55, TOP_Y + 0.018, -0.75), (1.85, 0.036, 2.80), bevel=0.012)
    kit.box("WB_Solder", "SlateCase", (13.45, TOP_Y + 0.19, 1.05), (0.70, 0.36, 0.56), bevel=0.02)
    kit.box("WB_Solder", "ScreenDark", (13.09, TOP_Y + 0.24, 1.05), (0.03, 0.16, 0.34), bevel=0.004)
    kit.box("WB_Solder", "Gunmetal", (12.68, TOP_Y + 0.14, 1.25), (0.34, 0.24, 0.24), bevel=0.015)
    kit.cyl("WB_Solder", "BlueBin", (12.66, TOP_Y + 0.36, 1.25), 0.045, 0.54, axis=(-0.6, 0.8, 0), segs=14, bevel=0.008)
    kit.cyl("WB_Solder", "Brass", (12.75, TOP_Y + 0.10, 0.82), 0.13, 0.18, axis=(0, 1, 0), segs=16, bevel=0.01)

    # Spring-arm clamp lamp on rear bench edge (x = 14.15, z = 0.40)
    lx0, lz0 = 14.15, 0.40
    kit.box("WB_Lamp", "Gunmetal", (lx0, TOP_Y + 0.06, lz0), (0.28, 0.12, 0.28), bevel=0.012)
    kit.strut("WB_Lamp", "SteelCharcoal", (lx0, TOP_Y + 0.12, lz0), (lx0 - 0.15, TOP_Y + 1.25, lz0 - 0.20), radius=0.038, segs=10)
    kit.sphere("WB_Lamp", "Gunmetal", (lx0 - 0.15, TOP_Y + 1.25, lz0 - 0.20), 0.07, segs=12, rings=8)
    kit.strut("WB_Lamp", "SteelCharcoal", (lx0 - 0.15, TOP_Y + 1.25, lz0 - 0.20), (12.65, TOP_Y + 1.65, -0.45), radius=0.034, segs=10)
    kit.round_profile("WB_Lamp", "OliveSteel", (12.65, TOP_Y + 1.56, -0.45), "y", [
        (-0.18, 0.34), (0.04, 0.26), (0.20, 0.12),
    ], segs=22)
    kit.sphere("WB_LampBulb", "WarmGlow", (12.65, TOP_Y + 1.44, -0.45), 0.14, segs=14, rings=8)

    # Heavy 4-leg workshop stool (x = +10.20, z = -1.40, botY = 0.600) + Anti-Fatigue Mat (x = +10.55, z = +0.55)
    st_x, st_z = 10.20, -1.40
    kit.cyl("WB_Stool", "Gunmetal", (st_x, FLOOR_Y + 1.38, st_z), 0.10, 0.72, axis=(0, 1, 0), segs=14)
    kit.cyl("WB_Stool", "AlumTrim", (st_x, FLOOR_Y + 1.62, st_z), 0.08, 0.42, axis=(0, 1, 0), segs=14)
    for k in range(4):
        ang = math.radians(45 + 90 * k)
        dx, dz = math.cos(ang), math.sin(ang)
        foot = (st_x + dx * 0.68, FLOOR_Y + 0.04, st_z + dz * 0.68)
        kit.cyl("WB_Stool", "RubberDark", foot, 0.08, 0.08, axis=(0, 1, 0), segs=12)
        kit.strut("WB_Stool", "SteelCharcoal", foot, (st_x + dx * 0.12, FLOOR_Y + 1.15, st_z + dz * 0.12), radius=0.055, segs=10)
    # Footrest ring
    for k in range(16):
        a1 = math.tau * k / 16
        a2 = math.tau * (k + 1) / 16
        kit.strut("WB_Stool", "AlumTrim",
                  (st_x + math.cos(a1) * 0.50, FLOOR_Y + 0.65, st_z + math.sin(a1) * 0.50),
                  (st_x + math.cos(a2) * 0.50, FLOOR_Y + 0.65, st_z + math.sin(a2) * 0.50), radius=0.032, segs=8)
    kit.round_profile("WB_Stool", "FabricCharcoal", (st_x, FLOOR_Y + 1.90, st_z), "y", [
        (-0.12, 0.54), (0.08, 0.56), (0.14, 0.46),
    ], segs=24)
    kit.box("WB_FloorMat", "RubberDark", (10.55, FLOOR_Y + 0.035, 0.55), (1.70, 0.07, 3.20), bevel=0.025)

    # =====================================================================
    # 2. PC — Retro-Industrial Engineer PC Desk & Swivel Chair (Back-Left, z = -11.60)
    # =====================================================================
    DESK_Y = 3.48
    for dx in (-11.90, -5.30):
        for dz in (-11.30, -8.70):
            kit.box("PC_Desk", "RubberDark", (dx, FLOOR_Y + 0.035, dz), (0.20, 0.07, 0.20), bevel=0.015)
            kit.box("PC_Desk", "SteelCharcoal", (dx, FLOOR_Y + 0.07 + 1.32, dz), (0.15, 2.64, 0.15), bevel=0.015)
    kit.box("PC_Desk", "Gunmetal", (-8.60, 2.55, -11.30), (6.60, 1.10, 0.08), bevel=0.01)
    # Desk oak plank top
    for p_idx in range(4):
        pz_p = -11.05 + p_idx * 0.70
        kit.box("PC_DeskTop", "OakPlank", (-8.60, DESK_Y - 0.09, pz_p), (7.00, 0.18, 0.685), bevel=0.016)
    # Riveted 3-drawer metal pedestal under right side of desk
    kit.box("PC_Desk", "OliveSteel", (-6.05, 2.02, -9.95), (1.45, 2.40, 2.30), bevel=0.025)
    for d in range(3):
        dy = 2.86 - d * 0.64
        kit.box("PC_Desk", "SteelCharcoal", (-6.05, dy, -8.78), (1.28, 0.52, 0.06), bevel=0.012)
        kit.box("PC_Desk", "AlumTrim", (-6.05, dy + 0.08, -8.72), (0.85, 0.05, 0.06), bevel=0.01)

    # Cork Pinboard mounted flush on Back Wall (z = -11.60)
    kit.box("PC_Pinboard", "OakPlank", (-9.40, 5.45, WALL_B + 0.04), (3.40, 2.15, 0.08), bevel=0.012)
    kit.box("PC_Pinboard", "CorkMat", (-9.40, 5.45, WALL_B + 0.07), (3.18, 1.94, 0.04), bevel=0.005)
    kit.box("PC_Pinboard", "CreamDial", (-9.95, 5.55, WALL_B + 0.10), (1.05, 1.25, 0.018), bevel=0.002)
    kit.box("PC_Pinboard", "CreamDial", (-8.60, 5.30, WALL_B + 0.10), (0.95, 0.85, 0.018), bevel=0.002)

    # Industrial Mid-Tower PC with Smoked-Glass Side & Internal Hardware (x = -6.05, z = -9.90, botY = 3.48)
    tx, tz = -6.05, -9.90
    for fx in (-0.30, 0.30):
        for fz in (-0.64, 0.64):
            kit.cyl("PC_Tower", "RubberDark", (tx + fx, DESK_Y + 0.03, tz + fz), 0.07, 0.06, axis=(0, 1, 0), segs=12)
    # Right side, back, top, bottom, front bezel
    kit.box("PC_Tower", "SlateCase", (tx + 0.35, DESK_Y + 0.80, tz), (0.06, 1.48, 1.50), bevel=0.015)
    kit.box("PC_Tower", "SlateCase", (tx, DESK_Y + 0.80, tz - 0.72), (0.76, 1.48, 0.06), bevel=0.015)
    kit.box("PC_Tower", "SlateCase", (tx, DESK_Y + 1.52, tz), (0.76, 0.06, 1.50), bevel=0.015)
    kit.box("PC_Tower", "SlateCase", (tx, DESK_Y + 0.09, tz), (0.76, 0.06, 1.50), bevel=0.015)
    kit.box("PC_Tower", "SteelCharcoal", (tx, DESK_Y + 0.80, tz + 0.72), (0.76, 1.48, 0.08), bevel=0.02)
    # Front louvered vents + optical drives + LEDs
    for v_i in range(5):
        kit.box("PC_Tower", "Gunmetal", (tx, DESK_Y + 0.30 + v_i * 0.13, tz + 0.77), (0.58, 0.05, 0.04), bevel=0.006)
    kit.box("PC_Tower", "Gunmetal", (tx, DESK_Y + 1.26, tz + 0.77), (0.60, 0.14, 0.04), bevel=0.008)
    kit.box("PC_Tower", "LEDGreen", (tx - 0.24, DESK_Y + 1.42, tz + 0.77), (0.06, 0.06, 0.03), bevel=0.005)
    # Left window frame + smoked glass + internals (PCB, copper cooler, dual GPU, 2 RAM sticks)
    win_outer = chamfered_rect(1.48, 1.46, 0.03)
    win_inner = chamfered_rect(1.24, 1.22, 0.02)
    kit.frame("PC_Tower", "SlateCase", (tx - 0.35, DESK_Y + 0.80, tz), "x", 0.06, win_outer, win_inner)
    kit.box("PC_TowerGlass", "GlassSmoked", (tx - 0.35, DESK_Y + 0.80, tz), (0.02, 1.24, 1.26), bevel=0.0)
    kit.box("PC_Internals", "PCBGreen", (tx + 0.22, DESK_Y + 0.86, tz - 0.08), (0.04, 0.94, 0.90), bevel=0.005)
    kit.cyl("PC_Internals", "CopperCoil", (tx + 0.09, DESK_Y + 1.02, tz - 0.08), 0.17, 0.22, axis=(1, 0, 0), segs=18)
    kit.box("PC_Internals", "Gunmetal", (tx + 0.05, DESK_Y + 0.62, tz), (0.28, 0.10, 0.82), bevel=0.012)
    kit.box("PC_TowerLED", "LEDBlue", (tx - 0.09, DESK_Y + 0.62, tz), (0.03, 0.04, 0.56), bevel=0.004)
    for rz in (0.14, 0.21):
        kit.box("PC_Internals", "AlumTrim", (tx + 0.15, DESK_Y + 1.02, tz + rz), (0.09, 0.28, 0.03), bevel=0.004)

    # Monitors + Keyboard + Mouse + Mug
    kit.box("PC_Monitors", "CastIron", (-8.90, DESK_Y + 0.04, -10.60), (1.05, 0.08, 0.64), bevel=0.015)
    kit.box("PC_Monitors", "Gunmetal", (-8.90, DESK_Y + 0.42, -10.70), (0.18, 0.72, 0.14), bevel=0.015)
    kit.box("PC_Monitors", "SlateCase", (-8.90, DESK_Y + 1.12, -10.50), (2.56, 1.42, 0.12), bevel=0.025)
    kit.box("PC_MainScreen", "ScreenDark", (-8.90, DESK_Y + 1.12, -10.43), (2.38, 1.26, 0.03), bevel=0.004)
    # Secondary vertical monitor angled +18 deg toward user
    sc = (-10.85, DESK_Y + 1.06, -10.20)
    kit.box("PC_Monitors", "CastIron", (-10.85, DESK_Y + 0.04, -10.25), (0.62, 0.08, 0.52), bevel=0.012)
    kit.box("PC_Monitors", "Gunmetal", (-10.85, DESK_Y + 0.42, -10.30), (0.14, 0.72, 0.12), bevel=0.012)
    kit.box("PC_Monitors", "SlateCase", sc, (1.05, 1.65, 0.10), bevel=0.02, yaw_deg=18)
    sx, sy, sz = rot_y((0, 0, 0.055), sc, 18)
    kit.box("PC_SideScreen", "ScreenDark", (sx, sy, sz), (0.90, 1.50, 0.03), bevel=0.004, yaw_deg=18)

    kit.box("PC_Desk", "RubberDark", (-8.90, DESK_Y + 0.015, -9.25), (2.50, 0.03, 1.05), bevel=0.01)
    kit.box("PC_Desk", "SteelCharcoal", (-9.15, DESK_Y + 0.06, -9.22), (1.38, 0.07, 0.48), bevel=0.015)
    for row in range(4):
        kit.box("PC_Desk", "Gunmetal", (-9.15, DESK_Y + 0.105, -9.36 + row * 0.095), (1.26, 0.03, 0.07), bevel=0.006)
    kit.box("PC_Desk", "Gunmetal", (-7.95, DESK_Y + 0.07, -9.20), (0.24, 0.09, 0.38), bevel=0.025)
    kit.cyl("PC_Desk", "CreamDial", (-11.35, DESK_Y + 0.16, -9.15), 0.13, 0.32, axis=(0, 1, 0), segs=16, bevel=0.012)

    # Swivel Drafting Chair (x = -8.80, z = -7.25, botY = 0.600, facing -Z)
    chx, chz = -8.80, -7.25
    kit.cyl("PC_Chair", "AlumTrim", (chx, FLOOR_Y + 0.64, chz), 0.08, 0.92, axis=(0, 1, 0), segs=14)
    for k in range(5):
        ang = math.tau * k / 5 - math.pi * 0.5
        dx, dz = math.cos(ang), math.sin(ang)
        tip = (chx + dx * 0.85, FLOOR_Y + 0.10, chz + dz * 0.85)
        kit.cyl("PC_Chair", "RubberDark", tip, 0.10, 0.12, axis=(dz, 0, -dx), segs=14, bevel=0.015)
        kit.strut("PC_Chair", "SteelCharcoal", (tip[0], tip[1] + 0.10, tip[2]), (chx, FLOOR_Y + 0.34, chz), radius=0.05, segs=10)
    kit.box("PC_Chair", "FabricCharcoal", (chx, FLOOR_Y + 1.24, chz), (1.46, 0.24, 1.42), bevel=0.06)
    kit.box("PC_Chair", "SteelCharcoal", (chx, FLOOR_Y + 1.72, chz + 0.74), (0.24, 1.24, 0.10), bevel=0.02)
    kit.box("PC_Chair", "FabricCharcoal", (chx, FLOOR_Y + 2.12, chz + 0.64), (1.32, 1.38, 0.18), bevel=0.06)
    kit.box("PC_Chair", "TealHammer", (chx, FLOOR_Y + 1.66, chz + 0.54), (1.06, 0.34, 0.08), bevel=0.025)
    for ax in (-0.78, 0.78):
        kit.box("PC_Chair", "AlumTrim", (chx + ax, FLOOR_Y + 1.50, chz + 0.04), (0.07, 0.52, 0.08), bevel=0.01)
        kit.box("PC_Chair", "RubberDark", (chx + ax, FLOOR_Y + 1.78, chz), (0.16, 0.08, 0.76), bevel=0.025)

    # =====================================================================
    # 3. Breaker — Soviet Sheet-Metal Electrical Cabinet (x = -0.80, y = 5.45, z = -11.60)
    # =====================================================================
    bx, by, bz = -0.80, 5.45, WALL_B + 0.28
    brk_outer = chamfered_rect(2.12, 2.72, 0.04)
    brk_inner = chamfered_rect(1.80, 2.40, 0.02)
    kit.box("Breaker_Body", "Gunmetal", (bx, by, WALL_B + 0.10), (2.12, 2.72, 0.20), bevel=0.02)
    kit.frame("Breaker_Body", "SteelCharcoal", (bx, by, WALL_B + 0.36), "z", 0.32, brk_outer, brk_inner)
    # Copper busbars + 2 rows of 3D MCB toggles
    kit.box("Breaker_Copper", "CopperCoil", (bx - 0.58, by + 0.10, WALL_B + 0.23), (0.08, 1.70, 0.05), bevel=0.005)
    kit.box("Breaker_Copper", "CopperCoil", (bx + 0.58, by + 0.10, WALL_B + 0.23), (0.08, 1.70, 0.05), bevel=0.005)
    for row_y in (by + 0.42, by - 0.22):
        kit.box("Breaker_Internals", "AlumTrim", (bx, row_y, WALL_B + 0.23), (1.35, 0.14, 0.04), bevel=0.005)
        for sw in range(6):
            sx = bx - 0.50 + sw * 0.20
            kit.box("Breaker_Internals", "CreamDial", (sx, row_y, WALL_B + 0.29), (0.15, 0.42, 0.12), bevel=0.01)
            kit.box("Breaker_Toggles", "RedEnamel" if sw == 0 else "SteelCharcoal", (sx, row_y + 0.04, WALL_B + 0.37), (0.09, 0.10, 0.06), bevel=0.006)
    # Swung-open cabinet door on left hinge (-115 deg) + external red knife-switch handle on right
    door_hinge = (bx - 1.06, by, WALL_B + 0.52)
    kit.box("Breaker_Door", "SteelCharcoal", rot_y((0.95, 0, 0), door_hinge, -115), (1.90, 2.66, 0.06), bevel=0.015, yaw_deg=-115)
    kit.box("Breaker_RedSwitch", "RedEnamel", (bx + 1.15, by - 0.30, WALL_B + 0.32), (0.14, 0.42, 0.18), bevel=0.015)
    kit.cyl("Breaker_Internals", "AlumTrim", (bx, by + 1.40, WALL_B + 0.28), 0.16, 0.10, axis=(0, 1, 0), segs=16)

    # =====================================================================
    # 4. Rack — Heavy Bolted Angle-Iron Storage Rack (Left Wall, z = +2.20, facing +X)
    # =====================================================================
    rack_z = 2.20
    rx0, rx1 = -14.45, -12.15
    rz0, rz1 = -0.60, 5.00
    for rx in (rx0, rx1):
        for rz in (rz0, rz1):
            kit.box("Rack_Frame", "RubberDark", (rx, FLOOR_Y + 0.03, rz), (0.20, 0.06, 0.20), bevel=0.012)
            kit.box("Rack_Frame", "Gunmetal", (rx, FLOOR_Y + 0.06 + 3.60, rz), (0.15, 7.20, 0.15), bevel=0.015)
    shelf_tops = (1.15, 3.05, 4.95, 6.85)
    for sy in shelf_tops:
        kit.box("Rack_Frame", "SteelCharcoal", (-13.30, sy - 0.07, rack_z), (2.42, 0.14, 5.72), bevel=0.015)
        kit.box("Rack_Shelves", "OakPlank", (-13.30, sy - 0.03, rack_z), (2.26, 0.06, 5.56), bevel=0.01)
    # X-bracing on ends
    for rz in (rz0, rz1):
        kit.strut("Rack_Frame", "SteelCharcoal", (rx0, 1.2, rz), (rx1, 6.8, rz), radius=0.032, segs=8)
        kit.strut("Rack_Frame", "SteelCharcoal", (rx1, 1.2, rz), (rx0, 6.8, rz), radius=0.032, segs=8)

    # Flush cargo items: olive metal instrument cases, ribbed wooden Soviet crates, oil tins, cable reel
    def add_wood_crate(x, sy, z, sx, h, sz):
        kit.box("Rack_Crates", "CrateWood", (x, sy + h * 0.5, z), (sx, h, sz), bevel=0.018)
        for band_z in (z - sz * 0.36, z + sz * 0.36):
            kit.box("Rack_CrateSlats", "OakPlank", (x, sy + h * 0.5, band_z), (sx + 0.04, h + 0.02, 0.14), bevel=0.008)

    def add_metal_case(x, sy, z, sx, h, sz, fin="OliveSteel"):
        kit.box("Rack_Cases", fin, (x, sy + h * 0.5, z), (sx, h, sz), bevel=0.025)
        kit.box("Rack_CaseTrim", "Gunmetal", (x, sy + h + 0.02, z), (sx + 0.04, 0.05, sz + 0.04), bevel=0.01)
        kit.box("Rack_CaseTrim", "AlumTrim", (x + sx * 0.51, sy + h * 0.65, z - sz * 0.25), (0.04, 0.14, 0.10), bevel=0.006)
        kit.box("Rack_CaseTrim", "AlumTrim", (x + sx * 0.51, sy + h * 0.65, z + sz * 0.25), (0.04, 0.14, 0.10), bevel=0.006)

    add_metal_case(-13.30, 1.15, 0.65, 1.65, 0.92, 1.85, "OliveSteel")
    add_metal_case(-13.30, 1.15, 3.25, 1.65, 0.92, 1.85, "OliveSteel")
    add_wood_crate(-13.30, 3.05, 0.85, 1.72, 1.10, 1.95)
    add_metal_case(-13.30, 3.05, 3.55, 1.60, 0.88, 1.75, "TealHammer")
    add_wood_crate(-13.30, 4.95, 1.25, 1.55, 0.95, 1.65)
    add_wood_crate(-13.30, 4.95, 3.45, 1.45, 0.82, 1.55)
    # Wooden cable reel on top shelf (botY = 6.85)
    reel_y = 6.85 + 0.44
    kit.cyl("Rack_Crates", "CrateWood", (-13.30, reel_y, 1.35), 0.72, 0.10, axis=(0, 0, 1), segs=22, bevel=0.015)
    kit.cyl("Rack_Crates", "CrateWood", (-13.30, reel_y, 2.25), 0.72, 0.10, axis=(0, 0, 1), segs=22, bevel=0.015)
    kit.cyl("Rack_CaseTrim", "RubberDark", (-13.30, reel_y, 1.80), 0.56, 0.80, axis=(0, 0, 1), segs=20)
    # Oil canisters on top shelf
    for cz_can in (3.45, 4.15):
        kit.cyl("Rack_CaseTrim", "RedEnamel", (-13.20, 6.85 + 0.45, cz_can), 0.24, 0.90, axis=(0, 1, 0), segs=18, bevel=0.015)
        kit.cyl("Rack_CaseTrim", "AlumTrim", (-13.20, 6.85 + 0.94, cz_can), 0.07, 0.08, axis=(0, 1, 0), segs=12)

    # =====================================================================
    # 5. Trolley — Hammer-Tone Teal Heavy Mechanic Trolley (x = +11.20, z = -10.00, facing +Z)
    # =====================================================================
    tcx, tcz = 11.20, -10.00
    for cx_w in (tcx - 1.55, tcx + 1.55):
        for cz_w in (tcz - 0.78, tcz + 0.78):
            kit.cyl("Trolley_Wheels", "RubberDark", (cx_w, FLOOR_Y + 0.18, cz_w), 0.18, 0.14, axis=(1, 0, 0), segs=18, bevel=0.015)
            kit.box("Trolley_Trim", "Gunmetal", (cx_w, FLOOR_Y + 0.34, cz_w), (0.18, 0.22, 0.18), bevel=0.01)
    kit.box("Trolley_Body", "TealHammer", (tcx, FLOOR_Y + 1.92, tcz), (3.80, 2.94, 2.08), bevel=0.04)
    kit.box("Trolley_Wheels", "RubberDark", (tcx, FLOOR_Y + 3.43, tcz), (3.72, 0.08, 2.00), bevel=0.015)
    # 5 graduated drawers + aluminum pulls facing +Z
    for d in range(5):
        dy = FLOOR_Y + 2.98 - d * 0.50
        kit.box("Trolley_Trim", "SteelCharcoal", (tcx, dy, tcz + 1.05), (3.46, 0.40, 0.05), bevel=0.01)
        kit.box("Trolley_Body", "TealHammer", (tcx, dy, tcz + 1.07), (3.40, 0.36, 0.05), bevel=0.015)
        kit.box("Trolley_Pulls", "AlumTrim", (tcx, dy + 0.08, tcz + 1.12), (3.10, 0.055, 0.06), bevel=0.01)
    # Chrome push bar on left (-X)
    kit.cyl("Trolley_Pulls", "AlumTrim", (tcx - 2.08, FLOOR_Y + 3.05, tcz), 0.05, 1.75, axis=(0, 0, 1), segs=14)
    for hz in (-0.75, 0.75):
        kit.box("Trolley_Pulls", "Gunmetal", (tcx - 1.98, FLOOR_Y + 3.05, tcz + hz), (0.20, 0.08, 0.08), bevel=0.01)

    # =====================================================================
    # 6. Vent — Circular Spiral-Duct Axial Fan & Conical Hood (Right Wall)
    # =====================================================================
    fx, fy, fz = WALL_R - 0.38, 8.40, 7.60
    kit.box("Vent_Shroud", "Gunmetal", (WALL_R - 0.14, fy, fz), (0.28, 2.30, 2.30), bevel=0.03)
    kit.cyl("Vent_Shroud", "SlateCase", (fx - 0.08, fy, fz), 0.92, 0.60, axis=(1, 0, 0), segs=28, bevel=0.025)
    kit.rotor("Vent_Rotor", "SteelCharcoal", (fx - 0.20, fy, fz), 0.76, "x", blades=7)
    for r_g in (0.22, 0.42, 0.62, 0.80):
        kit.frame("Vent_Guard", "Gunmetal", (fx - 0.40, fy, fz), "x", 0.03, circle(r_g + 0.016, 28), circle(r_g - 0.016, 28))
    kit.box("Vent_Shroud", "SteelCharcoal", (WALL_R - 0.14, fy - 0.85, fz - 1.35), (0.24, 0.44, 0.32), bevel=0.015)
    kit.sphere("Vent_LED", "LEDGreen", (WALL_R - 0.27, fy - 0.75, fz - 1.35), 0.055, segs=10, rings=8)

    # Swept circular galvanized spiral duct curving from fan top up to Y=10.55 and along -Z to Hood (x=12.90, z=-1.20)
    kit.smooth_pipe("Vent_Duct", "GalvMetal", "Gunmetal", [
        (fx, fy + 0.75, fz),
        (fx - 0.10, 10.55, fz),
        (12.90, 10.55, 6.20),
        (12.90, 10.55, -1.20),
        (12.90, 8.05, -1.20),
    ], radius=0.44, bend_r=1.05, segs=22)

    # 3 twin-rod ceiling hangers bolted flush to CEIL_Y = 12.52
    for hz in (4.50, 1.50, -1.20):
        kit.box("Vent_Hangers", "Gunmetal", (12.90, CEIL_Y - 0.04, hz), (1.28, 0.08, 0.28), bevel=0.01)
        for ox in (-0.52, 0.52):
            kit.cyl("Vent_Hangers", "AlumTrim", (12.90 + ox, (10.55 + CEIL_Y) * 0.5, hz), 0.036, CEIL_Y - 10.55, axis=(0, 1, 0), segs=10)
        kit.box("Vent_Hangers", "Gunmetal", (12.90, 10.08, hz), (1.14, 0.08, 0.16), bevel=0.01)

    # Conical Flared Extractor Hood + Baffle Filter over Workbench (x = 12.90, y = 7.45, z = -1.20)
    kit.round_profile("Vent_Hood", "Gunmetal", (12.90, 7.55, -1.20), "y", [
        (-0.35, 1.55), (-0.12, 1.42), (0.50, 0.48),
    ], segs=28)
    kit.cyl("Vent_Guard", "SteelCharcoal", (12.90, 7.18, -1.20), 1.38, 0.06, axis=(0, 1, 0), segs=24)

    # =====================================================================
    # 7. Props — Soviet M-140 Radiator, OY-5 Extinguisher, Jerrycan, Spare Tire, Trash Bucket, Toolbox
    # =====================================================================
    # 10-rib Cast-Iron M-140 Radiator (x = -14.18, z = -4.80)
    rad_x, rad_z = -14.18, -4.80
    for f_i in range(10):
        fz_i = rad_z - 1.50 + f_i * 0.33
        kit.box("Props_Radiator", "CastIron", (rad_x, 2.00, fz_i), (0.48, 1.98, 0.16), bevel=0.04)
    kit.cyl("Props_Radiator", "CastIron", (rad_x, 2.78, rad_z), 0.10, 3.30, axis=(0, 0, 1), segs=14)
    kit.cyl("Props_Radiator", "CastIron", (rad_x, 1.22, rad_z), 0.10, 3.30, axis=(0, 0, 1), segs=14)
    for pz in (rad_z - 1.72, rad_z + 1.72):
        kit.cyl("Props_Radiator", "Gunmetal", (rad_x, FLOOR_Y + 0.03, pz), 0.16, 0.06, axis=(0, 1, 0), segs=14)
        kit.cyl("Props_Radiator", "SteelCharcoal", (rad_x, (FLOOR_Y + 2.78) * 0.5, pz), 0.05, 2.78 - FLOOR_Y, axis=(0, 1, 0), segs=10)
    for bz in (rad_z - 1.0, rad_z + 1.0):
        kit.box("Props_Radiator", "Gunmetal", (WALL_L + 0.22, 2.78, bz), (0.44, 0.10, 0.10), bevel=0.01)
    kit.cyl("Props_ExtRed", "RedEnamel", (rad_x + 0.16, 2.98, rad_z - 1.72), 0.16, 0.07, axis=(1, 0, 0), segs=16, bevel=0.015)

    # OY-5 CO2 Fire Extinguisher (x = +9.40, y = 3.35, z = +11.60)
    ex, ey, ez = 9.40, 2.80, WALL_F - 0.34
    kit.box("Props_ExtTrim", "SteelCharcoal", (ex, ey + 0.70, WALL_F - 0.06), (0.34, 1.25, 0.12), bevel=0.015)
    kit.round_profile("Props_ExtRed", "RedEnamel", (ex, ey, ez), "y", [
        (0.00, 0.25), (0.08, 0.30), (1.28, 0.30), (1.44, 0.22), (1.52, 0.11), (1.58, 0.11),
    ], segs=24)
    kit.cyl("Props_ExtBrass", "Brass", (ex, ey + 1.66, ez), 0.10, 0.18, axis=(0, 1, 0), segs=16)
    kit.smooth_pipe("Props_ExtHose", "RubberDark", None, [
        (ex - 0.08, ey + 1.68, ez),
        (ex - 0.38, ey + 1.58, ez),
        (ex - 0.42, ey + 0.78, ez - 0.08),
    ], radius=0.042, bend_r=0.14, segs=10)
    kit.round_profile("Props_ExtHose", "RubberDark", (ex - 0.42, ey + 0.56, ez - 0.08), "y", [
        (-0.24, 0.16), (0.12, 0.06),
    ], segs=16)

    # 20L Stamped Soviet Jerrycan HeroProp (x = -12.20, botY = 0.60, z = +9.20, yaw = 18 deg)
    jc = (-12.20, FLOOR_Y, 9.20)
    kit.box("Hero_Jerrycan", "OliveSteel", rot_y((0, 0.72, 0), jc, 18), (0.70, 1.44, 1.20), bevel=0.05, yaw_deg=18)
    kit.box("Hero_JerryTrim", "SteelCharcoal", rot_y((0, 0.045, 0), jc, 18), (0.74, 0.09, 1.24), bevel=0.02, yaw_deg=18)
    for hx in (-0.22, 0.0, 0.22):
        kit.box("Hero_JerryTrim", "OliveSteel", rot_y((hx, 1.60, -0.14), jc, 18), (0.075, 0.075, 0.76), bevel=0.015, yaw_deg=18)
    for hz in (-0.46, 0.18):
        kit.box("Hero_JerryTrim", "OliveSteel", rot_y((0, 1.50, hz), jc, 18), (0.54, 0.18, 0.08), bevel=0.015, yaw_deg=18)
    kit.cyl("Hero_JerryTrim", "AlumTrim", rot_y((0, 1.54, 0.38), jc, 18), 0.10, 0.22, axis=(0, 1, 0), segs=14)
    kit.cyl("Hero_JerryCap", "RedEnamel", rot_y((0, 1.66, 0.38), jc, 18), 0.12, 0.10, axis=(0, 1, 0), segs=14, bevel=0.012)

    # Radial Spare Tire (x = -13.90, botY = 0.600, z = +8.60)
    tire_r = 1.22
    tp = (-13.90, FLOOR_Y + tire_r, 8.60)
    kit.round_profile("Props_Tire", "RubberDark", tp, "x", [
        (-0.38, 0.80), (-0.34, 1.12), (-0.20, 1.22), (0.20, 1.22), (0.34, 1.12), (0.38, 0.80),
    ], segs=28)
    kit.cyl("Props_TireRim", "OliveSteel", tp, 0.80, 0.72, axis=(1, 0, 0), segs=24, bevel=0.02)
    kit.cyl("Props_TireRim", "AlumTrim", (tp[0] + 0.36, tp[1], tp[2]), 0.22, 0.12, axis=(1, 0, 0), segs=16, bevel=0.015)
    for b_i in range(5):
        ang = math.tau * b_i / 5
        kit.cyl("Props_TireBolts", "AlumTrim", (tp[0] + 0.38, tp[1] + math.sin(ang) * 0.38, tp[2] + math.cos(ang) * 0.38),
                0.05, 0.08, axis=(1, 0, 0), segs=6)

    # Tapered Galvanized Trash Bucket (x = +13.30, botY = 0.600, z = +4.40)
    kit.round_profile("Props_Bucket", "GalvMetal", (13.30, FLOOR_Y + 0.78, 4.40), "y", [
        (-0.78, 0.50), (0.70, 0.66), (0.78, 0.69), (0.78, 0.62), (0.68, 0.60),
    ], segs=24)
    kit.cyl("Props_BucketInner", "RubberDark", (13.30, FLOOR_Y + 1.48, 4.40), 0.59, 0.04, axis=(0, 1, 0), segs=20)

    # Cantilever 3-Tier Steel Toolbox (x = +13.50, botY = 0.600, z = +8.20)
    tb_x, tb_z = 13.50, 8.20
    kit.box("Props_Toolbox", "TealHammer", (tb_x, FLOOR_Y + 0.34, tb_z), (1.14, 0.68, 2.08), bevel=0.03)
    kit.box("Props_Toolbox", "TealHammer", (tb_x - 0.28, FLOOR_Y + 0.80, tb_z), (0.55, 0.24, 2.08), bevel=0.025)
    kit.box("Props_Toolbox", "TealHammer", (tb_x + 0.28, FLOOR_Y + 0.80, tb_z), (0.55, 0.24, 2.08), bevel=0.025)
    for hx in (tb_x - 0.18, tb_x + 0.18):
        kit.cyl("Props_ToolboxTrim", "AlumTrim", (hx, FLOOR_Y + 1.06, tb_z), 0.045, 1.56, axis=(0, 0, 1), segs=12)
    for cz_c in (tb_z - 0.55, tb_z + 0.55):
        kit.box("Props_ToolboxTrim", "AlumTrim", (tb_x - 0.58, FLOOR_Y + 0.64, cz_c), (0.06, 0.22, 0.14), bevel=0.01)

    meta = {
        "worldCenterXZ": [70.0, 0.0],
        "width": W,
        "height": H,
        "depth": D,
        "orientCheck": "Unique Soviet GSK CAD Pack",
        "shell": {},
        "lights": {},
        "signs": {},
        "markers": {},
    }
    manifest = export_hq_garage(kit, "Tier1_GSK_UniqueCAD", meta)
    print(f"[UNIQUE CAD] minYStuds={manifest['minYStuds']} expectedHeightStuds={manifest['expectedHeightStuds']} meshes={len(manifest['meshes'])}")


if __name__ == "__main__":
    build_g1_unique_cad()
