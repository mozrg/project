"""Pack 2: High-Detail Engineer PC Station + Soviet Electrical Breaker Cabinet."""

import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from g1_v3_common import FLOOR_Y, SeparateRegionKit, WALL_B, base_meta, register_v3_finishes
from hq_garage_kit import chamfered_rect, circle, export_hq_garage, rot_y


def build_pc_breaker():
    register_v3_finishes()
    kit = SeparateRegionKit("G1P")

    DESK_Y = 3.48
    # =====================================================================
    # 1. Engineer PC Desk (Back-Left z=-10.60, centered x=-7.60, span -10.90..-4.30)
    # =====================================================================
    for dx in (-10.70, -4.50):
        for dz in (-10.30, -7.75):
            kit.box("PC_Desk", "RubberDark", (dx, FLOOR_Y + 0.035, dz), (0.20, 0.07, 0.20), bevel=0.015)
            kit.box("PC_Desk", "SteelCharcoal", (dx, FLOOR_Y + 0.07 + 1.32, dz), (0.15, 2.64, 0.15), bevel=0.015)
    kit.box("PC_Desk", "Gunmetal", (-7.60, 2.55, -10.30), (6.20, 1.10, 0.08), bevel=0.01)
    for p_idx in range(4):
        pz_p = -10.05 + p_idx * 0.68
        kit.box("PC_DeskTop", "OakPlank", (-7.60, DESK_Y - 0.09, pz_p), (6.60, 0.18, 0.665), bevel=0.016)
    kit.cyl("PC_Desk", "Gunmetal", (-9.40, DESK_Y - 0.01, -9.90), 0.16, 0.06, axis=(0, 1, 0), segs=16)

    # Riveted Olive 3-Drawer File Pedestal under right side
    kit.box("PC_Pedestal", "OliveSteel", (-5.20, 2.02, -9.05), (1.42, 2.40, 2.25), bevel=0.025)
    for d in range(3):
        dy = 2.86 - d * 0.64
        kit.box("PC_Pedestal", "SteelCharcoal", (-5.20, dy, -7.90), (1.24, 0.52, 0.06), bevel=0.012)
        kit.box("PC_Desk", "AlumTrim", (-5.20, dy + 0.08, -7.84), (0.85, 0.05, 0.06), bevel=0.01)

    # Framed Cork Pinboard + 3 Angled Notes + Pushpins (z = -10.54)
    kit.box("PC_Pinboard", "OakPlank", (-8.20, 5.45, WALL_B + 0.04), (3.40, 2.15, 0.08), bevel=0.012)
    kit.box("PC_Pinboard", "CorkMat", (-8.20, 5.45, WALL_B + 0.07), (3.18, 1.94, 0.04), bevel=0.005)
    kit.box("PC_Notes", "CreamDial", (-8.90, 5.55, WALL_B + 0.10), (1.02, 1.22, 0.018), bevel=0.002, rot_bl=(0, 0, math.radians(-3)))
    kit.box("PC_Notes", "CreamDial", (-7.65, 5.35, WALL_B + 0.10), (0.95, 0.90, 0.018), bevel=0.002, rot_bl=(0, 0, math.radians(4)))
    kit.box("PC_Notes", "YellowBin", (-6.95, 5.75, WALL_B + 0.105), (0.48, 0.48, 0.016), bevel=0.002)
    for pin_x, pin_y, pfin in ((-8.90, 6.08, "RedBin"), (-7.65, 5.74, "BlueBin"), (-6.95, 5.95, "GreenBin")):
        kit.cyl("PC_Desk", pfin, (pin_x, pin_y, WALL_B + 0.12), 0.035, 0.04, axis=(0, 0, 1), segs=10)

    # =====================================================================
    # 2. High-Detail PC Mid-Tower with CPU Fin Stack, Dual-Fan GPU & Cables
    # =====================================================================
    tx, tz = -5.15, -9.05
    for fx in (-0.30, 0.30):
        for fz in (-0.64, 0.64):
            kit.cyl("PC_Tower", "RubberDark", (tx + fx, DESK_Y + 0.03, tz + fz), 0.07, 0.06, axis=(0, 1, 0), segs=12)
    kit.box("PC_Tower", "SlateCase", (tx + 0.35, DESK_Y + 0.80, tz), (0.06, 1.48, 1.50), bevel=0.015)
    kit.box("PC_Tower", "SlateCase", (tx, DESK_Y + 0.80, tz - 0.72), (0.76, 1.48, 0.06), bevel=0.015)
    kit.box("PC_Tower", "SlateCase", (tx, DESK_Y + 1.52, tz), (0.76, 0.06, 1.50), bevel=0.015)
    kit.box("PC_Tower", "SlateCase", (tx, DESK_Y + 0.09, tz), (0.76, 0.06, 1.50), bevel=0.015)
    kit.box("PC_Tower", "SteelCharcoal", (tx, DESK_Y + 0.80, tz + 0.72), (0.76, 1.48, 0.08), bevel=0.02)
    for v_i in range(5):
        kit.box("PC_Tower", "Gunmetal", (tx, DESK_Y + 0.28 + v_i * 0.13, tz + 0.77), (0.58, 0.05, 0.04), bevel=0.006)
    kit.box("PC_Tower", "Gunmetal", (tx, DESK_Y + 1.24, tz + 0.77), (0.60, 0.14, 0.04), bevel=0.008)
    kit.box("PC_Tower", "LEDGreen", (tx - 0.24, DESK_Y + 1.42, tz + 0.77), (0.06, 0.06, 0.03), bevel=0.005)
    # Left window frame + smoked glass
    win_outer = chamfered_rect(1.48, 1.46, 0.03)
    win_inner = chamfered_rect(1.24, 1.22, 0.02)
    kit.frame("PC_Tower", "SlateCase", (tx - 0.35, DESK_Y + 0.80, tz), "x", 0.06, win_outer, win_inner)
    kit.box("PC_TowerGlass", "GlassSmoked", (tx - 0.35, DESK_Y + 0.80, tz), (0.02, 1.24, 1.26), bevel=0.0)
    # Detailed internals: PSU shroud, PCB, VRM heatsinks, 10-fin CPU tower + fan, Dual-Fan GPU, RAM, ATX/GPU cables
    kit.box("PC_Internals", "SteelCharcoal", (tx + 0.02, DESK_Y + 0.24, tz), (0.62, 0.26, 1.32), bevel=0.01)
    kit.box("PC_Internals", "PCBGreen", (tx + 0.23, DESK_Y + 0.88, tz - 0.08), (0.04, 0.94, 0.90), bevel=0.005)
    kit.box("PC_Internals", "AlumTrim", (tx + 0.18, DESK_Y + 1.24, tz - 0.20), (0.10, 0.12, 0.36), bevel=0.006)
    for fin in range(8):
        kit.box("PC_Internals", "AlumTrim", (tx + 0.08, DESK_Y + 0.94 + fin * 0.032, tz - 0.12), (0.24, 0.014, 0.28), bevel=0.002)
    kit.cyl("PC_Internals", "CopperCoil", (tx + 0.15, DESK_Y + 1.04, tz - 0.12), 0.035, 0.26, axis=(0, 1, 0), segs=10)
    kit.cyl("PC_Internals", "Gunmetal", (tx - 0.05, DESK_Y + 1.04, tz - 0.12), 0.13, 0.05, axis=(1, 0, 0), segs=14)
    # Dual-fan GPU shroud
    kit.box("PC_Internals", "Gunmetal", (tx + 0.05, DESK_Y + 0.62, tz + 0.02), (0.28, 0.10, 0.84), bevel=0.012)
    kit.box("PC_TowerLED", "LEDBlue", (tx - 0.10, DESK_Y + 0.62, tz + 0.02), (0.03, 0.04, 0.56), bevel=0.004)
    for gfz in (-0.18, 0.22):
        kit.cyl("PC_Internals", "SteelCharcoal", (tx + 0.05, DESK_Y + 0.56, tz + gfz), 0.11, 0.03, axis=(0, 1, 0), segs=14)
    for rz in (0.14, 0.21):
        kit.box("PC_Internals", "AlumTrim", (tx + 0.16, DESK_Y + 1.04, tz + rz), (0.09, 0.28, 0.03), bevel=0.004)
    kit.smooth_pipe("PC_Internals", "RubberDark", None, [
        (tx + 0.12, DESK_Y + 0.36, tz + 0.35),
        (tx + 0.02, DESK_Y + 0.72, tz + 0.36),
        (tx + 0.16, DESK_Y + 1.00, tz + 0.34),
    ], radius=0.03, bend_r=0.10, segs=8)

    # =====================================================================
    # 3. Dual Monitors + 64-Key Sculpted Keyboard + Mouse + Hollow Ceramic Mug
    # =====================================================================
    kit.box("PC_Monitors", "CastIron", (-7.90, DESK_Y + 0.04, -9.60), (1.05, 0.08, 0.64), bevel=0.015)
    kit.box("PC_Monitors", "Gunmetal", (-7.90, DESK_Y + 0.42, -9.70), (0.18, 0.72, 0.14), bevel=0.015)
    kit.box("PC_Monitors", "SlateCase", (-7.90, DESK_Y + 1.12, -9.50), (2.56, 1.42, 0.12), bevel=0.025)
    kit.box("PC_MainScreen", "ScreenDark", (-7.90, DESK_Y + 1.12, -9.43), (2.38, 1.26, 0.03), bevel=0.004)
    # Secondary vertical monitor angled +18 deg
    sc = (-9.85, DESK_Y + 1.06, -9.20)
    kit.box("PC_Monitors", "CastIron", (-9.85, DESK_Y + 0.04, -9.25), (0.62, 0.08, 0.52), bevel=0.012)
    kit.box("PC_Monitors", "Gunmetal", (-9.85, DESK_Y + 0.42, -9.30), (0.14, 0.72, 0.12), bevel=0.012)
    kit.box("PC_Monitors", "SlateCase", sc, (1.05, 1.65, 0.10), bevel=0.02, yaw_deg=18)
    sx, sy, sz = rot_y((0, 0, 0.055), sc, 18)
    kit.box("PC_SideScreen", "ScreenDark", (sx, sy, sz), (0.90, 1.50, 0.03), bevel=0.004, yaw_deg=18)

    # 64-Key Mechanical Keyboard + Mouse + Hollow Ceramic Mug
    kit.box("PC_Desk", "RubberDark", (-7.90, DESK_Y + 0.015, -8.35), (2.50, 0.03, 1.05), bevel=0.01)
    kx0, kz0 = -8.10, -8.32
    kit.box("PC_Desk", "SteelCharcoal", (kx0, DESK_Y + 0.055, kz0), (1.42, 0.06, 0.52), bevel=0.014)
    for r_i in range(4):
        n_keys = 12 if r_i < 3 else 6
        for k_i in range(n_keys):
            kw = 0.088 if r_i < 3 else (0.42 if k_i == 2 else 0.10)
            kx_i = kx0 - 0.58 + k_i * 0.105 if r_i < 3 else (kx0 - 0.56 + k_i * 0.22)
            kit.box("PC_Keys", "CreamDial" if (r_i == 0 and k_i == 0) else "Gunmetal",
                    (kx_i, DESK_Y + 0.10, kz0 - 0.16 + r_i * 0.105), (kw, 0.036, 0.075), bevel=0.008)
    kit.box("PC_Desk", "Gunmetal", (-6.95, DESK_Y + 0.07, -8.30), (0.24, 0.09, 0.38), bevel=0.025)

    # Hollow Mug with coffee inside + curved C-handle
    mx, mz = -10.30, -8.25
    mug_outer = circle(0.14, 18)
    mug_inner = circle(0.105, 18)
    kit.frame("PC_Mug", "CeramicWhite", (mx, DESK_Y + 0.16, mz), "y", 0.30, mug_outer, mug_inner)
    kit.cyl("PC_Mug", "CeramicWhite", (mx, DESK_Y + 0.02, mz), 0.14, 0.04, axis=(0, 1, 0), segs=18)
    kit.cyl("PC_Desk", "RubberDark", (mx, DESK_Y + 0.24, mz), 0.102, 0.02, axis=(0, 1, 0), segs=16)
    kit.smooth_pipe("PC_Mug", "CeramicWhite", None, [
        (mx + 0.13, DESK_Y + 0.24, mz),
        (mx + 0.22, DESK_Y + 0.22, mz),
        (mx + 0.22, DESK_Y + 0.09, mz),
        (mx + 0.13, DESK_Y + 0.08, mz),
    ], radius=0.022, bend_r=0.05, segs=8)

    # =====================================================================
    # 4. Soviet Sheet-Metal Electrical Cabinet (x = -0.80, y = 5.45, z = -10.60)
    # =====================================================================
    bx, by = -0.80, 5.45
    brk_outer = chamfered_rect(2.16, 2.76, 0.04)
    brk_inner = chamfered_rect(1.84, 2.44, 0.02)
    kit.box("Breaker_Body", "Gunmetal", (bx, by, WALL_B + 0.10), (2.16, 2.76, 0.20), bevel=0.02)
    kit.frame("Breaker_Body", "SteelCharcoal", (bx, by, WALL_B + 0.36), "z", 0.32, brk_outer, brk_inner)
    # Ceramic insulators + 3-phase copper busbars + curved wire looms + kWh meter + 12 MCB breakers
    for ins_x in (bx - 0.62, bx, bx + 0.62):
        for ins_y in (by + 0.85, by - 0.90):
            kit.cyl("Breaker_Internals", "CeramicWhite", (ins_x, ins_y, WALL_B + 0.22), 0.055, 0.06, axis=(0, 0, 1), segs=12)
        kit.box("Breaker_Copper", "CopperCoil", (ins_x, by - 0.02, WALL_B + 0.25), (0.075, 1.75, 0.04), bevel=0.005)
    # Curved insulated wire looms
    kit.smooth_pipe("Breaker_WiresRed", "RedEnamel", None, [
        (bx - 0.62, by + 0.72, WALL_B + 0.28),
        (bx - 0.62, by + 0.56, WALL_B + 0.33),
        (bx - 0.42, by + 0.56, WALL_B + 0.33),
    ], radius=0.026, bend_r=0.08, segs=8)
    kit.smooth_pipe("Breaker_WiresBlue", "WireBlue", None, [
        (bx + 0.62, by - 0.60, WALL_B + 0.28),
        (bx + 0.62, by - 0.32, WALL_B + 0.33),
        (bx + 0.42, by - 0.32, WALL_B + 0.33),
    ], radius=0.026, bend_r=0.08, segs=8)
    kit.smooth_pipe("Breaker_WiresYellow", "WireYellow", None, [
        (bx, by + 0.70, WALL_B + 0.28),
        (bx + 0.20, by + 0.58, WALL_B + 0.33),
    ], radius=0.026, bend_r=0.06, segs=8)

    # Analog kWh meter top-right inside panel
    kit.box("Breaker_Internals", "SteelCharcoal", (bx + 0.50, by + 0.72, WALL_B + 0.29), (0.58, 0.52, 0.16), bevel=0.015)
    kit.box("Breaker_Meter", "ScreenDark", (bx + 0.50, by + 0.76, WALL_B + 0.38), (0.44, 0.30, 0.02), bevel=0.004)

    for row_y in (by + 0.24, by - 0.38):
        kit.box("Breaker_Internals", "AlumTrim", (bx, row_y, WALL_B + 0.23), (1.38, 0.14, 0.04), bevel=0.005)
        for sw in range(6):
            sx = bx - 0.50 + sw * 0.20
            kit.box("Breaker_Internals", "CreamDial", (sx, row_y, WALL_B + 0.29), (0.15, 0.42, 0.12), bevel=0.01)
            kit.box("Breaker_Toggles", "RedEnamel" if sw == 0 else "SteelCharcoal", (sx, row_y + 0.04, WALL_B + 0.37), (0.09, 0.10, 0.06), bevel=0.006)

    # Swung-open door with 2 barrel hinges + inner stiffening lip + T-handle latch + brass glands
    door_hinge = (bx - 1.08, by, WALL_B + 0.52)
    kit.box("Breaker_Door", "SteelCharcoal", rot_y((0.96, 0, 0), door_hinge, -112), (1.92, 2.70, 0.06), bevel=0.015, yaw_deg=-112)
    kit.box("Breaker_Internals", "Gunmetal", rot_y((1.78, 0, 0.04), door_hinge, -112), (0.12, 0.32, 0.06), bevel=0.01, yaw_deg=-112)
    for hy in (by - 0.85, by + 0.85):
        kit.cyl("Breaker_Internals", "AlumTrim", (bx - 1.08, hy, WALL_B + 0.52), 0.055, 0.26, axis=(0, 1, 0), segs=12)
    # External rotary knife switch on right + brass cable glands top & bottom
    kit.box("Breaker_RedSwitch", "RedEnamel", (bx + 1.18, by - 0.30, WALL_B + 0.34), (0.16, 0.44, 0.20), bevel=0.018)
    kit.cyl("Breaker_Internals", "Brass", (bx, by + 1.42, WALL_B + 0.26), 0.14, 0.12, axis=(0, 1, 0), segs=14)
    kit.cyl("Breaker_Internals", "Brass", (bx, by - 1.42, WALL_B + 0.26), 0.14, 0.12, axis=(0, 1, 0), segs=14)

    m = export_hq_garage(kit, "G1V3_PCBreaker", base_meta("V3 PC and Breaker Pack"))
    print(f"[G1V3_PCBreaker] minY={m['minYStuds']} expH={m['expectedHeightStuds']} meshes={len(m['meshes'])}")


if __name__ == "__main__":
    build_pc_breaker()
