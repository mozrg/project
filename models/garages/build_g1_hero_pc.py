"""Zone 02 — High-Detail Engineer Order PC Station (V4) in Blender 5.3.

Rebuilds ONLY the Order PC zone inside Tier1_ConcreteGSK (local cx=-7.40, WALL_B=-10.60)
with rich multi-part sculpted hardware, cable management, lived-in clutter, grounded
file pedestal, unobstructed high pinboard + wall binder shelf, and contoured swivel chair.
"""

import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import hq_garage_kit as hq
from g1_v3_common import FLOOR_Y, SeparateRegionKit, WALL_B, base_meta, register_v3_finishes
from hq_garage_kit import chamfered_rect, circle, export_hq_garage, rot_y


def build_hero_pc():
    register_v3_finishes()
    hq.FINISHES.update({
        "NavyEnamel":  {"rgb": (38, 56, 78),   "metal": 0.10, "rough": 0.30, "rbxMat": "SmoothPlastic"},
        "LeatherDark": {"rgb": (36, 40, 46),   "metal": 0.00, "rough": 0.66, "rbxMat": "Leather"},
        "PaperWarm":   {"rgb": (236, 232, 218),"metal": 0.00, "rough": 0.80, "rbxMat": "SmoothPlastic"},
        "BrassWarm":   {"rgb": (196, 160, 72), "metal": 0.82, "rough": 0.30, "rbxMat": "Metal"},
        "AccentCyan":  {"rgb": (64, 212, 245), "metal": 0.00, "rough": 0.18, "rbxMat": "Neon", "emissive": 0.90},
        "AccentRed":   {"rgb": (212, 54, 48),  "metal": 0.00, "rough": 0.18, "rbxMat": "Neon", "emissive": 0.90},
        "BinderBlue":  {"rgb": (44, 78, 128),  "metal": 0.00, "rough": 0.62, "rbxMat": "SmoothPlastic"},
        "BinderOlive": {"rgb": (68, 92, 62),   "metal": 0.00, "rough": 0.62, "rbxMat": "SmoothPlastic"},
        "BinderRed":   {"rgb": (148, 46, 44),  "metal": 0.00, "rough": 0.62, "rbxMat": "SmoothPlastic"},
    })

    kit = SeparateRegionKit("G1H")

    CX_D = -7.40
    CZ_D = -8.95
    DESK_Y = 3.46

    # =====================================================================
    # 1. HEAVY INDUSTRIAL ENGINEER DESK + FLOOR-GROUNDED PEDESTAL + CABLE TRAY
    # =====================================================================
    leg_xs = (-10.62, -4.18)
    leg_zs = (-10.26, -7.64)
    for lx in leg_xs:
        for lz in leg_zs:
            kit.box("HP_Desk", "RubberDark", (lx, FLOOR_Y + 0.04, lz), (0.22, 0.08, 0.22), bevel=0.015)
            kit.box("HP_Desk", "SteelCharcoal", (lx, FLOOR_Y + 0.08 + 1.29, lz), (0.16, 2.58, 0.16), bevel=0.014)
            # Top corner gussets
            kit.box("HP_Desk", "Gunmetal", (lx, 3.16, lz), (0.24, 0.20, 0.24), bevel=0.01)

    # Lower side stretchers & back apron (dark matte SteelCharcoal)
    kit.box("HP_Desk", "SteelCharcoal", (-10.62, 1.05, CZ_D), (0.12, 0.12, 2.62), bevel=0.01)
    kit.box("HP_Desk", "SteelCharcoal", (-8.15, 2.75, -10.24), (4.85, 0.85, 0.06), bevel=0.01)
    kit.box("HP_Desk", "SteelCharcoal", (CX_D, 3.16, -7.64), (6.44, 0.16, 0.10), bevel=0.01)

    # Laminated oiled oak plank desktop (x = -10.80..-4.00, z = -10.45..-7.45, y = 3.26..3.46)
    for p_i in range(6):
        pz = -10.20 + p_i * 0.50
        kit.box("HP_DeskTop", "OakPlank", (CX_D, 3.36, pz), (6.80, 0.20, 0.485), bevel=0.018)
    # Recessed desk cable grommet
    kit.cyl("HP_Desk", "Gunmetal", (-8.60, DESK_Y - 0.01, -9.95), 0.18, 0.05, axis=(0, 1, 0), segs=18, bevel=0.008)

    # Right-side 3-Drawer File Pedestal GROUNDED STRICTLY AT FLOOR_Y = 0.600
    px_p, pz_p = -5.04, -8.94
    kit.box("HP_Pedestal", "SteelCharcoal", (px_p, FLOOR_Y + 0.07, pz_p), (1.42, 0.14, 2.50), bevel=0.015)
    kit.box("HP_Pedestal", "OliveSteel", (px_p, FLOOR_Y + 0.14 + 1.26, pz_p), (1.44, 2.52, 2.52), bevel=0.028)
    for d_i in range(3):
        dy = 2.84 - d_i * 0.68
        kit.box("HP_Pedestal", "SteelCharcoal", (px_p, dy, pz_p + 1.25), (1.28, 0.56, 0.05), bevel=0.012)
        kit.box("HP_Pedestal", "OliveSteel", (px_p, dy, pz_p + 1.28), (1.22, 0.50, 0.04), bevel=0.014)
        # Label holder frame + card + aluminum U-handle
        kit.box("HP_Desk", "AlumTrim", (px_p, dy - 0.08, pz_p + 1.31), (0.28, 0.12, 0.025), bevel=0.004)
        kit.box("HP_Clutter", "CreamDial", (px_p, dy - 0.08, pz_p + 1.325), (0.22, 0.08, 0.01), bevel=0.001)
        kit.box("HP_Desk", "AlumTrim", (px_p, dy + 0.12, pz_p + 1.33), (0.78, 0.05, 0.07), bevel=0.01)
    kit.cyl("HP_Desk", "AlumTrim", (px_p + 0.56, 3.10, pz_p + 1.28), 0.045, 0.04, axis=(0, 0, 1), segs=12)

    # Under-desk cable management tray + 6-outlet power strip + curved cables
    kit.box("HP_CableTray", "SteelCharcoal", (-8.20, 2.86, -10.05), (3.40, 0.18, 0.42), bevel=0.012)
    kit.box("HP_CableTray", "Gunmetal", (-8.40, 2.98, -10.05), (1.25, 0.12, 0.22), bevel=0.012)
    kit.box("HP_TowerLED", "AccentRed", (-8.94, 3.05, -10.05), (0.07, 0.03, 0.08), bevel=0.004)
    for b_i in range(3):
        kit.box("HP_CableTray", "RubberDark", (-8.65 + b_i * 0.28, 3.08, -10.05), (0.14, 0.14, 0.14), bevel=0.01)
    # Power lead curving left toward wall outlet (-11.75, 2.05, -10.46)
    kit.smooth_pipe("HP_CableTray", "RubberDark", None, [
        (-9.02, 2.98, -10.05),
        (-10.10, 2.85, -10.28),
        (-11.15, 2.25, -10.40),
        (-11.75, 2.05, -10.46),
    ], radius=0.028, bend_r=0.22, segs=8)
    # Power lead curving up through grommet
    kit.smooth_pipe("HP_CableTray", "RubberDark", None, [
        (-8.20, 2.98, -10.05),
        (-8.55, 3.12, -10.00),
        (-8.60, 3.50, -9.95),
    ], radius=0.026, bend_r=0.14, segs=8)

    # =====================================================================
    # 2. DUAL-MONITOR CLAMP ARM + TWO SCULPTED DISPLAYS
    # =====================================================================
    kit.box("HP_MonArm", "Gunmetal", (-8.20, DESK_Y + 0.04, -10.35), (0.36, 0.10, 0.30), bevel=0.015)
    kit.cyl("HP_MonArm", "SteelCharcoal", (-8.20, DESK_Y + 0.95, -10.35), 0.08, 1.84, axis=(0, 1, 0), segs=16)
    kit.cyl("HP_MonArm", "AlumTrim", (-8.20, 4.62, -10.35), 0.11, 0.16, axis=(0, 1, 0), segs=16)
    # Articulated swing arms to Main & Side displays
    kit.strut("HP_MonArm", "SteelCharcoal", (-8.20, 4.62, -10.35), (-7.50, 4.64, -9.72), radius=0.055, segs=10)
    kit.strut("HP_MonArm", "SteelCharcoal", (-8.20, 4.66, -10.35), (-9.48, 4.68, -9.38), radius=0.05, segs=10)
    kit.box("HP_MonArm", "Gunmetal", (-7.50, 4.64, -9.70), (0.34, 0.34, 0.08), bevel=0.012)
    kit.box("HP_MonArm", "Gunmetal", (-9.48, 4.68, -9.35), (0.30, 0.30, 0.08), bevel=0.012, yaw_deg=18)

    # Main 27" Widescreen Display (x=-7.50, y=4.64, z=-9.62)
    kit.box("HP_Monitors", "SlateCase", (-7.50, 4.64, -9.62), (2.74, 1.54, 0.10), bevel=0.025)
    kit.box("HP_MainScreen", "ScreenDark", (-7.50, 4.66, -9.56), (2.56, 1.38, 0.03), bevel=0.004)
    kit.box("HP_Monitors", "AlumTrim", (-7.50, 3.91, -9.56), (0.32, 0.035, 0.02), bevel=0.003)
    kit.box("HP_TowerLED", "LEDGreen", (-6.27, 3.91, -9.56), (0.04, 0.025, 0.02), bevel=0.002)

    # Vertical 22" Diagnostic Display (x=-9.48, y=4.68, z=-9.28, yaw=+18 deg)
    sc = (-9.48, 4.68, -9.28)
    kit.box("HP_Monitors", "SlateCase", sc, (1.08, 1.74, 0.10), bevel=0.022, yaw_deg=18)
    sx, sy, sz = rot_y((0, 0, 0.052), sc, 18)
    kit.box("HP_SideScreen", "ScreenDark", (sx, sy, sz), (0.94, 1.58, 0.03), bevel=0.004, yaw_deg=18)

    # =====================================================================
    # 3. SHOWCASE TEMPERED-GLASS MID-TOWER PC (x=-4.90, z=-9.00, botY=3.46)
    # =====================================================================
    tx, tz = -4.90, -9.00
    for fx in (-0.32, 0.32):
        for fz in (-0.68, 0.68):
            kit.cyl("HP_Tower", "RubberDark", (tx + fx, DESK_Y + 0.03, tz + fz), 0.075, 0.06, axis=(0, 1, 0), segs=14)
            kit.cyl("HP_TowerThumb", "AlumTrim", (tx + fx, DESK_Y + 0.055, tz + fz), 0.08, 0.02, axis=(0, 1, 0), segs=14)

    # Right panel, back, top, bottom, angled louvered front bezel
    kit.box("HP_Tower", "SlateCase", (tx + 0.39, DESK_Y + 0.87, tz), (0.06, 1.62, 1.68), bevel=0.015)
    kit.box("HP_Tower", "SlateCase", (tx, DESK_Y + 0.87, tz - 0.81), (0.84, 1.62, 0.06), bevel=0.015)
    kit.box("HP_Tower", "SlateCase", (tx, DESK_Y + 1.65, tz), (0.84, 0.06, 1.68), bevel=0.015)
    kit.box("HP_Tower", "SlateCase", (tx, DESK_Y + 0.09, tz), (0.84, 0.06, 1.68), bevel=0.015)
    kit.box("HP_Tower", "SteelCharcoal", (tx, DESK_Y + 0.87, tz + 0.80), (0.84, 1.62, 0.10), bevel=0.025)
    # Louvered front slats + optical bays + cyan power ring
    for v_i in range(6):
        kit.box("HP_Tower", "Gunmetal", (tx, DESK_Y + 0.24 + v_i * 0.15, tz + 0.86), (0.64, 0.045, 0.04), bevel=0.006)
    kit.box("HP_Tower", "Gunmetal", (tx, DESK_Y + 1.38, tz + 0.86), (0.66, 0.14, 0.04), bevel=0.008)
    kit.cyl("HP_TowerLED", "AccentCyan", (tx - 0.24, DESK_Y + 1.69, tz + 0.66), 0.045, 0.025, axis=(0, 1, 0), segs=12)

    # Smoked glass left side + 4 knurled thumbscrews
    win_outer = chamfered_rect(1.62, 1.62, 0.03)
    win_inner = chamfered_rect(1.38, 1.38, 0.02)
    kit.frame("HP_Tower", "SlateCase", (tx - 0.39, DESK_Y + 0.87, tz), "x", 0.06, win_outer, win_inner)
    kit.box("HP_TowerGlass", "GlassSmoked", (tx - 0.39, DESK_Y + 0.87, tz), (0.02, 1.40, 1.40), bevel=0.0)
    for tsy in (DESK_Y + 0.24, DESK_Y + 1.50):
        for tsz in (tz - 0.68, tz + 0.68):
            kit.cyl("HP_TowerThumb", "AlumTrim", (tx - 0.43, tsy, tsz), 0.042, 0.04, axis=(1, 0, 0), segs=12)

    # Dense Internal Hardware: PSU shroud, ATX PCB, VRM heatsinks, 10-fin CPU tower cooler + fan, Dual-Fan GPU, 4 RAM DIMMs, braided cables
    kit.box("HP_TowerInternals", "SteelCharcoal", (tx + 0.02, DESK_Y + 0.24, tz), (0.68, 0.28, 1.48), bevel=0.01)
    kit.box("HP_TowerInternals", "PCBGreen", (tx + 0.28, DESK_Y + 0.96, tz - 0.10), (0.04, 1.04, 0.98), bevel=0.005)
    kit.box("HP_TowerThumb", "AlumTrim", (tx + 0.22, DESK_Y + 1.32, tz - 0.24), (0.12, 0.14, 0.40), bevel=0.008)
    for cap in range(5):
        kit.cyl("HP_TowerThumb", "AlumTrim", (tx + 0.22, DESK_Y + 1.20, tz - 0.38 + cap * 0.09), 0.022, 0.06, axis=(1, 0, 0), segs=10)
    # 10-fin stacked CPU cooler + 4 copper heatpipes + fan
    for fin in range(10):
        kit.box("HP_TowerThumb", "AlumTrim", (tx + 0.10, DESK_Y + 0.96 + fin * 0.032, tz - 0.14), (0.28, 0.014, 0.32), bevel=0.002)
    for hp_z in (-0.22, -0.06):
        kit.cyl("HP_TowerCopper", "CopperCoil", (tx + 0.18, DESK_Y + 1.12, tz + hp_z), 0.02, 0.34, axis=(0, 1, 0), segs=8)
    kit.cyl("HP_TowerInternals", "Gunmetal", (tx - 0.06, DESK_Y + 1.12, tz - 0.14), 0.15, 0.05, axis=(1, 0, 0), segs=16)
    # Dual-fan GPU with brushed backplate + glowing cyan accent bar
    kit.box("HP_TowerInternals", "Gunmetal", (tx + 0.06, DESK_Y + 0.66, tz + 0.02), (0.32, 0.12, 0.92), bevel=0.015)
    kit.box("HP_TowerThumb", "AlumTrim", (tx + 0.06, DESK_Y + 0.725, tz + 0.02), (0.31, 0.02, 0.91), bevel=0.004)
    kit.box("HP_TowerLED", "AccentCyan", (tx - 0.11, DESK_Y + 0.66, tz + 0.02), (0.025, 0.04, 0.66), bevel=0.004)
    for gfz in (-0.20, 0.24):
        kit.cyl("HP_TowerInternals", "SteelCharcoal", (tx + 0.06, DESK_Y + 0.59, tz + gfz), 0.12, 0.03, axis=(0, 1, 0), segs=14)
    # 4 RAM sticks
    for rz in (0.12, 0.18, 0.24, 0.30):
        kit.box("HP_TowerThumb", "AlumTrim", (tx + 0.18, DESK_Y + 1.12, tz + rz), (0.10, 0.30, 0.025), bevel=0.003)
    # Curved braided ATX + rear grommet cables
    kit.smooth_pipe("HP_TowerInternals", "RubberDark", None, [
        (tx + 0.14, DESK_Y + 0.38, tz + 0.42),
        (tx + 0.02, DESK_Y + 0.76, tz + 0.42),
        (tx + 0.20, DESK_Y + 1.08, tz + 0.38),
    ], radius=0.032, bend_r=0.10, segs=8)
    # Rear PC power/DisplayPort routing cleanly over back edge into under-desk cable tray
    kit.smooth_pipe("HP_CableTray", "RubberDark", None, [
        (tx, DESK_Y + 0.35, tz - 0.80),
        (tx, DESK_Y + 0.16, -10.48),
        (tx - 0.90, 2.95, -10.42),
        (-7.90, 2.92, -10.10),
    ], radius=0.028, bend_r=0.18, segs=8)

    # =====================================================================
    # 4. PERIPHERALS + ENGINEER CLUTTER (DeskMat, 68-Key Mech KB, Coiled Cable, Speakers, Navy Mug, Notebook+Caliper, Headphones, Lamp)
    # =====================================================================
    kit.box("HP_Peripherals", "RubberDark", (-7.80, DESK_Y + 0.012, -8.32), (3.20, 0.024, 1.25), bevel=0.01)
    # 68-key mechanical keyboard + coiled USB cable
    kx0, kz0 = -8.05, -8.32
    kit.box("HP_Peripherals", "SteelCharcoal", (kx0, DESK_Y + 0.055, kz0), (1.56, 0.06, 0.56), bevel=0.014)
    for r_i in range(4):
        n_keys = 13 if r_i < 3 else 6
        for k_i in range(n_keys):
            kw = 0.088 if r_i < 3 else (0.46 if k_i == 2 else 0.11)
            kx_i = kx0 - 0.64 + k_i * 0.106 if r_i < 3 else (kx0 - 0.60 + k_i * 0.24)
            kfin = "RedBin" if (r_i == 0 and k_i == 0) else ("BlueBin" if (r_i == 2 and k_i == 12) else "Gunmetal")
            kit.box("HP_Keys", kfin, (kx_i, DESK_Y + 0.10, kz0 - 0.16 + r_i * 0.108), (kw, 0.036, 0.076), bevel=0.008)
    # Coiled aviator cable
    coil_pts = [(-8.05, DESK_Y + 0.05, -8.62)]
    for c_i in range(9):
        cx_c = -8.05 - c_i * 0.06
        coil_pts.append((cx_c, DESK_Y + 0.065, -8.72 + (0.04 if c_i % 2 == 0 else -0.04)))
    coil_pts.extend([(-8.60, DESK_Y + 0.04, -9.20), (-8.60, DESK_Y + 0.02, -9.95)])
    kit.smooth_pipe("HP_Peripherals", "SteelCharcoal", None, coil_pts, radius=0.018, bend_r=0.04, segs=8)

    # Sculpted contoured ergonomic mouse
    kit.box("HP_Peripherals", "Gunmetal", (-6.70, DESK_Y + 0.04, -8.30), (0.24, 0.04, 0.40), bevel=0.018)
    kit.round_profile("HP_Peripherals", "SlateCase", (-6.70, DESK_Y + 0.06, -8.28), "z", [
        (-0.18, 0.07), (-0.06, 0.105), (0.06, 0.10), (0.16, 0.06),
    ], segs=14)
    kit.cyl("HP_Peripherals", "AlumTrim", (-6.70, DESK_Y + 0.115, -8.38), 0.022, 0.022, axis=(1, 0, 0), segs=10)

    # Twin compact studio monitor speakers clearly flanking displays
    for sp_x, sp_z, sp_yaw in ((-10.42, -9.30, 22), (-5.78, -9.55, -16)):
        sp_c = (sp_x, DESK_Y + 0.36, sp_z)
        kit.box("HP_Peripherals", "SteelCharcoal", sp_c, (0.46, 0.70, 0.50), bevel=0.025, yaw_deg=sp_yaw)
        w_pos = rot_y((0, -0.10, 0.255), sp_c, sp_yaw)
        t_pos = rot_y((0, 0.18, 0.255), sp_c, sp_yaw)
        kit.cyl("HP_Clutter", "RubberDark", w_pos, 0.15, 0.03, axis=(math.sin(math.radians(sp_yaw)), 0, math.cos(math.radians(sp_yaw))), segs=16)
        kit.cyl("HP_Clutter", "AlumTrim", t_pos, 0.06, 0.025, axis=(math.sin(math.radians(sp_yaw)), 0, math.cos(math.radians(sp_yaw))), segs=14)

    # Dark Navy Enamel Mug on Cork Coaster (-9.85, 3.46, -8.05)
    mx, mz = -9.85, -8.05
    kit.cyl("HP_Clutter", "CorkMat", (mx, DESK_Y + 0.015, mz), 0.18, 0.03, axis=(0, 1, 0), segs=18)
    kit.frame("HP_Clutter", "NavyEnamel", (mx, DESK_Y + 0.18, mz), "y", 0.30, circle(0.145, 18), circle(0.11, 18))
    kit.cyl("HP_Clutter", "NavyEnamel", (mx, DESK_Y + 0.04, mz), 0.145, 0.04, axis=(0, 1, 0), segs=18)
    kit.cyl("HP_Peripherals", "RubberDark", (mx, DESK_Y + 0.26, mz), 0.105, 0.02, axis=(0, 1, 0), segs=16)
    kit.smooth_pipe("HP_Clutter", "NavyEnamel", None, [
        (mx + 0.14, DESK_Y + 0.26, mz),
        (mx + 0.24, DESK_Y + 0.24, mz),
        (mx + 0.24, DESK_Y + 0.10, mz),
        (mx + 0.14, DESK_Y + 0.09, mz),
    ], radius=0.022, bend_r=0.05, segs=8)

    # Open Engineer Spiral Notebook + Pen + Vernier Caliper (-9.95, 3.46, -8.75, yaw=8)
    nb = (-9.95, DESK_Y + 0.02, -8.75)
    kit.box("HP_Clutter", "PaperWarm", nb, (0.76, 0.04, 0.56), bevel=0.008, yaw_deg=8)
    kit.box("HP_Clutter", "SteelCharcoal", rot_y((0, 0.025, 0), nb, 8), (0.04, 0.04, 0.54), bevel=0.004, yaw_deg=8)
    kit.cyl("HP_Desk", "BrassWarm", rot_y((0.18, 0.035, 0.05), nb, 8), 0.016, 0.42, axis=(0, 0, 1), segs=8)
    kit.box("HP_Desk", "AlumTrim", rot_y((0.52, 0.015, -0.10), nb, -22), (0.07, 0.02, 0.62), bevel=0.003, yaw_deg=-22)

    # Articulated Architect Clamp Desk Lamp (-10.55, 3.46, -10.15) -> shade clear left of vertical monitor (-10.35, 4.92, -8.35)
    lx0, lz0 = -10.55, -10.15
    kit.box("HP_DeskLamp", "Gunmetal", (lx0, DESK_Y + 0.06, lz0), (0.28, 0.12, 0.28), bevel=0.012)
    kit.strut("HP_DeskLamp", "SteelCharcoal", (lx0, DESK_Y + 0.12, lz0), (lx0 - 0.05, DESK_Y + 1.38, lz0 + 0.65), radius=0.032, segs=8)
    kit.sphere("HP_DeskLamp", "AlumTrim", (lx0 - 0.05, DESK_Y + 1.38, lz0 + 0.65), 0.06, segs=12, rings=8)
    kit.strut("HP_DeskLamp", "SteelCharcoal", (lx0 - 0.05, DESK_Y + 1.38, lz0 + 0.65), (-10.35, DESK_Y + 1.60, -8.35), radius=0.030, segs=8)
    kit.round_profile("HP_DeskLamp", "OliveSteel", (-10.35, DESK_Y + 1.50, -8.35), "y", [
        (-0.16, 0.28), (0.04, 0.21), (0.18, 0.10),
    ], segs=22)
    kit.sphere("HP_LampBulb", "WarmGlow", (-10.35, DESK_Y + 1.39, -8.35), 0.11, segs=14, rings=8)

    # =====================================================================
    # 5. CONTOURED DARK ERGONOMIC SWIVEL CHAIR + FLOOR MAT (x=-7.75, z=-6.20, botY=0.600, yaw=+12)
    # =====================================================================
    chx, chz, ch_yaw = -7.75, -6.20, 12
    kit.box("HP_ChairMat", "RubberDark", (chx, FLOOR_Y + 0.012, chz), (3.20, 0.024, 3.00), bevel=0.01)

    kit.cyl("HP_ChairTrim", "AlumTrim", (chx, FLOOR_Y + 0.66, chz), 0.085, 0.96, axis=(0, 1, 0), segs=16)
    kit.box("HP_ChairTrim", "Gunmetal", (chx, FLOOR_Y + 1.12, chz), (0.48, 0.16, 0.56), bevel=0.02, yaw_deg=ch_yaw)
    for k in range(5):
        ang = math.tau * k / 5 + math.radians(ch_yaw)
        dx, dz = math.cos(ang), math.sin(ang)
        tip = (chx + dx * 0.92, FLOOR_Y + 0.11, chz + dz * 0.92)
        kit.cyl("HP_Chair", "RubberDark", tip, 0.11, 0.14, axis=(dz, 0, -dx), segs=14, bevel=0.018)
        kit.box("HP_ChairTrim", "AlumTrim", (tip[0], FLOOR_Y + 0.24, tip[2]), (0.14, 0.08, 0.14), bevel=0.015)
        kit.strut("HP_ChairTrim", "AlumTrim", (tip[0], tip[1] + 0.14, tip[2]), (chx, FLOOR_Y + 0.36, chz), radius=0.055, segs=10)

    # Seat cushion + side bolsters + curved contoured backrest with side wings + headrest
    seat_c = (chx, FLOOR_Y + 1.30, chz)
    kit.box("HP_Chair", "LeatherDark", seat_c, (1.44, 0.24, 1.44), bevel=0.08, yaw_deg=ch_yaw)
    for bs in (-0.64, 0.64):
        kit.box("HP_Chair", "LeatherDark", rot_y((bs, 0.08, 0.02), seat_c, ch_yaw), (0.24, 0.22, 1.32), bevel=0.07, yaw_deg=ch_yaw)
    kit.box("HP_ChairTrim", "AlumTrim", rot_y((0, 0.44, 0.74), seat_c, ch_yaw), (0.24, 1.16, 0.10), bevel=0.02, yaw_deg=ch_yaw)
    kit.box("HP_Chair", "LeatherDark", rot_y((0, 0.90, 0.66), seat_c, ch_yaw), (1.16, 1.34, 0.18), bevel=0.08, yaw_deg=ch_yaw)
    for wing in (-0.54, 0.54):
        kit.box("HP_Chair", "LeatherDark", rot_y((wing, 0.90, 0.56), seat_c, ch_yaw), (0.22, 1.12, 0.20), bevel=0.07, yaw_deg=ch_yaw)
    kit.box("HP_Chair", "NavyEnamel", rot_y((0, 0.48, 0.55), seat_c, ch_yaw), (0.96, 0.32, 0.10), bevel=0.04, yaw_deg=ch_yaw)
    kit.cyl("HP_ChairTrim", "AlumTrim", rot_y((0, 1.56, 0.64), seat_c, ch_yaw), 0.045, 0.24, axis=(0, 1, 0), segs=10)
    kit.box("HP_Chair", "LeatherDark", rot_y((0, 1.76, 0.60), seat_c, ch_yaw), (0.80, 0.36, 0.18), bevel=0.07, yaw_deg=ch_yaw)
    for ax in (-0.80, 0.80):
        kit.box("HP_ChairTrim", "Gunmetal", rot_y((ax, 0.28, 0.04), seat_c, ch_yaw), (0.07, 0.56, 0.09), bevel=0.01, yaw_deg=ch_yaw)
        kit.box("HP_Chair", "RubberDark", rot_y((ax, 0.58, 0.0), seat_c, ch_yaw), (0.18, 0.09, 0.82), bevel=0.03, yaw_deg=ch_yaw)

    # =====================================================================
    # 6. UNOBSTRUCTED WALL PINBOARD (y=6.48, ABOVE monitors!) + WALL UTILITY SHELF WITH BINDERS
    # =====================================================================
    kit.box("HP_WallPinboard", "OakPlank", (-8.30, 6.48, WALL_B + 0.04), (3.80, 1.85, 0.08), bevel=0.014)
    kit.box("HP_WallPinboard", "CorkMat", (-8.30, 6.48, WALL_B + 0.07), (3.58, 1.64, 0.04), bevel=0.005)
    for px_pin, py_pin, pfin in ((-9.30, 6.95, "RedBin"), (-8.15, 6.85, "BlueBin"), (-7.15, 6.90, "GreenBin")):
        kit.cyl("HP_Desk", pfin, (px_pin, py_pin, WALL_B + 0.12), 0.035, 0.04, axis=(0, 0, 1), segs=10)

    # Wall Utility Shelf (x=-5.20, y=6.20, z=-10.12) + 5 Engineering Binders + Organizer + Mini Meter
    shx, shy, shz = -5.20, 6.20, WALL_B + 0.46
    kit.box("HP_WallShelf", "SteelCharcoal", (shx, shy, shz), (2.06, 0.08, 0.88), bevel=0.014)
    for br_x in (shx - 0.78, shx + 0.78):
        kit.box("HP_WallShelf", "Gunmetal", (br_x, shy - 0.30, WALL_B + 0.05), (0.08, 0.56, 0.08), bevel=0.008)
        kit.strut("HP_WallShelf", "Gunmetal", (br_x, shy - 0.52, WALL_B + 0.08), (br_x, shy - 0.04, shz + 0.34), radius=0.035, segs=8)

    binders = [
        (shx - 0.78, 0.86, 0.16, "BinderBlue"),
        (shx - 0.58, 0.92, 0.18, "BinderOlive"),
        (shx - 0.38, 0.82, 0.15, "BinderRed"),
        (shx - 0.18, 0.90, 0.17, "SteelCharcoal"),
        (shx + 0.02, 0.86, 0.16, "BinderBlue"),
    ]
    for bx_i, bh, bw, bfin in binders:
        kit.box("HP_WallShelf", bfin, (bx_i, shy + 0.04 + bh * 0.5, shz - 0.04), (bw, bh, 0.64), bevel=0.014)
        kit.box("HP_Clutter", "CreamDial", (bx_i, shy + 0.04 + bh * 0.68, shz + 0.29), (bw * 0.66, 0.18, 0.02), bevel=0.002)

    kit.box("HP_WallShelf", "Gunmetal", (shx + 0.55, shy + 0.04 + 0.18, shz), (0.58, 0.36, 0.56), bevel=0.02)
    kit.box("HP_WallShelf", "YellowBin", (shx + 0.55, shy + 0.40 + 0.07, shz + 0.10), (0.28, 0.14, 0.38), bevel=0.015)

    m = export_hq_garage(kit, "G1_HeroPC_V4", base_meta("V4 Hero Engineer PC Station"))
    print(f"[G1_HeroPC_V4] minY={m['minYStuds']} expH={m['expectedHeightStuds']} meshes={len(m['meshes'])}")


if __name__ == "__main__":
    build_hero_pc()
