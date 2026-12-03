"""Pack 1: High-Detail Soviet Workbench Station (Right Wall x=+12.60, z=-1.10, facing -X)."""

import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from g1_v3_common import CEIL_Y, FLOOR_Y, SeparateRegionKit, WALL_R, base_meta, register_v3_finishes
from hq_garage_kit import chamfered_rect, export_hq_garage


def build_workbench():
    register_v3_finishes()
    kit = SeparateRegionKit("G1W")

    wb_z = -1.10
    TOP_Y = 3.75
    leg_xs = (9.65, 12.30)
    leg_zs = (-5.00, -1.10, 2.80)

    # 1. Heavy Welded Steel Frame + Corner Gussets + Rubber Pads (botY = 0.600)
    for lx in leg_xs:
        for lz in leg_zs:
            kit.box("WB_Frame", "RubberDark", (lx, FLOOR_Y + 0.04, lz), (0.24, 0.08, 0.24), bevel=0.015)
            kit.box("WB_Frame", "SteelCharcoal", (lx, FLOOR_Y + 0.08 + 1.435, lz), (0.18, 2.87, 0.18), bevel=0.016)
            kit.box("WB_Frame", "Gunmetal", (lx + (-0.12 if lx < 11 else 0.12), 3.38, lz), (0.12, 0.24, 0.22), bevel=0.01)
    for lz in leg_zs:
        kit.box("WB_Frame", "SteelCharcoal", (10.975, 1.18, lz), (2.65, 0.12, 0.14), bevel=0.01)
    kit.box("WB_Frame", "SteelCharcoal", (9.65, 3.44, wb_z), (0.16, 0.20, 7.95), bevel=0.01)
    kit.box("WB_Frame", "SteelCharcoal", (12.30, 3.44, wb_z), (0.16, 0.20, 7.95), bevel=0.01)
    kit.box("WB_Frame", "Gunmetal", (10.975, 1.28, wb_z), (2.60, 0.08, 7.70), bevel=0.015)
    kit.box("WB_Frame", "Gunmetal", (9.42, 3.65, wb_z), (0.08, 0.21, 8.42), bevel=0.012)

    # 2. Laminated Oak Plank Top (x = 9.45..12.50, z = -5.30..+3.10, y = 3.55..3.75)
    for p_idx in range(6):
        px = 9.72 + p_idx * 0.505
        kit.box("WB_Top", "OakPlank", (px, 3.65, wb_z), (0.49, 0.20, 8.40), bevel=0.018)

    # 3. Recessed Olive-Painted 4-Drawer Pedestal (z = -5.00..-2.55)
    kit.box("WB_Pedestal", "OliveSteel", (10.95, 2.42, -3.78), (2.52, 2.22, 2.44), bevel=0.03)
    for d in range(4):
        dy = 3.16 - d * 0.48
        kit.box("WB_Pedestal", "SteelCharcoal", (9.68, dy, -3.78), (0.05, 0.40, 2.14), bevel=0.01)
        kit.box("WB_Pedestal", "OliveSteel", (9.63, dy, -3.78), (0.06, 0.36, 2.08), bevel=0.016)
        kit.box("WB_PedPulls", "AlumTrim", (9.56, dy + 0.06, -3.78), (0.08, 0.055, 1.60), bevel=0.012)
    kit.cyl("WB_PedPulls", "AlumTrim", (9.59, 3.38, -2.84), 0.055, 0.05, axis=(1, 0, 0), segs=14)

    # 4. Louvered Steel Pegboard + Hooded Shelf + Angled Bins + Detailed Tools
    kit.box("WB_Pegboard", "SteelCharcoal", (12.44, 5.06, wb_z), (0.10, 2.62, 8.00), bevel=0.015)
    for rail_y in (4.32, 4.92, 5.52):
        kit.box("WB_Pegboard", "Gunmetal", (12.37, rail_y, wb_z), (0.04, 0.09, 7.60), bevel=0.008)
    kit.box("WB_Pegboard", "SteelCharcoal", (12.08, 6.14, wb_z), (0.76, 0.09, 8.00), bevel=0.015)
    kit.box("WB_Pegboard", "Gunmetal", (11.72, 6.28, wb_z), (0.06, 0.22, 8.00), bevel=0.01)

    for b_idx, bfin in enumerate(("YellowBin", "BlueBin", "RedBin", "GreenBin")):
        bz = -4.45 + b_idx * 0.72
        kit.box("WB_Bins", bfin, (12.02, 6.36, bz), (0.58, 0.36, 0.56), bevel=0.025)
        kit.box("WB_Bins", "CreamDial", (11.72, 6.38, bz), (0.03, 0.14, 0.32), bevel=0.004)

    # Combo wrenches with jaw heads + needle-nose pliers + 4 fluted screwdrivers + wire spool
    for w_idx in range(3):
        wz = -0.35 + w_idx * 0.34
        wh = 0.74 - w_idx * 0.10
        kit.box("WB_HandTools", "AlumTrim", (12.31, 5.08, wz), (0.035, wh, 0.075), bevel=0.008)
        kit.frame("WB_HandTools", "AlumTrim", (12.31, 5.08 + wh * 0.52, wz), "x", 0.035,
                  chamfered_rect(0.14, 0.14, 0.03), chamfered_rect(0.07, 0.07, 0.015))
        kit.cyl("WB_HandTools", "AlumTrim", (12.31, 5.08 - wh * 0.52, wz), 0.065, 0.035, axis=(1, 0, 0), segs=12)

    # Pliers at z = +0.55
    kit.box("WB_HandTools", "RedBin", (12.31, 4.92, 0.50), (0.035, 0.34, 0.055), bevel=0.01)
    kit.box("WB_HandTools", "RedBin", (12.31, 4.92, 0.58), (0.035, 0.34, 0.055), bevel=0.01)
    kit.cyl("WB_HandTools", "Gunmetal", (12.31, 5.12, 0.54), 0.045, 0.045, axis=(1, 0, 0), segs=12)
    kit.box("WB_HandTools", "AlumTrim", (12.31, 5.26, 0.54), (0.03, 0.24, 0.06), bevel=0.008)

    for s_idx, sfin in enumerate(("RedBin", "YellowBin", "BlueBin", "GreenBin")):
        sz = 0.95 + s_idx * 0.30
        kit.cyl("WB_HandTools", sfin, (12.30, 5.36, sz), 0.055, 0.32, axis=(0, 1, 0), segs=12, bevel=0.012)
        kit.cyl("WB_HandTools", "Gunmetal", (12.30, 5.18, sz), 0.062, 0.05, axis=(0, 1, 0), segs=12)
        kit.cyl("WB_HandTools", "AlumTrim", (12.30, 4.90, sz), 0.018, 0.54, axis=(0, 1, 0), segs=10)

    # Wire spool on bracket
    kit.box("WB_HandTools", "Gunmetal", (12.20, 5.08, -1.70), (0.48, 0.06, 0.06), bevel=0.008)
    kit.cyl("WB_HandTools", "CopperCoil", (12.08, 5.08, -1.70), 0.17, 0.24, axis=(1, 0, 0), segs=18)
    kit.cyl("WB_HandTools", "AlumTrim", (11.95, 5.08, -1.70), 0.21, 0.03, axis=(1, 0, 0), segs=18)
    kit.cyl("WB_HandTools", "AlumTrim", (12.21, 5.08, -1.70), 0.21, 0.03, axis=(1, 0, 0), segs=18)

    # 5. Soviet C1-65 CRT Oscilloscope (x = 11.55, z = -3.35, botY = 3.75, facing -X)
    ox, oz = 11.55, -3.35
    kit.box("WB_Scope", "SlateCase", (ox, TOP_Y + 0.46, oz), (1.15, 0.88, 1.38), bevel=0.03)
    for lv in range(4):
        kit.box("WB_Scope", "Gunmetal", (ox - 0.10 + lv * 0.18, TOP_Y + 0.56, oz + 0.70), (0.06, 0.42, 0.025), bevel=0.004)
    kit.box("WB_Scope", "AlumTrim", (ox - 0.56, TOP_Y + 0.46, oz), (0.05, 0.80, 1.30), bevel=0.01)
    visor_outer = chamfered_rect(0.72, 0.56, 0.04)
    visor_inner = chamfered_rect(0.62, 0.46, 0.03)
    kit.frame("WB_Scope", "Gunmetal", (ox - 0.66, TOP_Y + 0.52, oz - 0.24), "x", 0.22, visor_outer, visor_inner)
    kit.box("WB_ScopeScreen", "ScreenDark", (ox - 0.57, TOP_Y + 0.52, oz - 0.24), (0.04, 0.45, 0.61), bevel=0.005)
    for row in range(3):
        for col in range(3):
            kit.cyl("WB_Scope", "SteelCharcoal", (ox - 0.61, TOP_Y + 0.68 - row * 0.16, oz + 0.20 + col * 0.16),
                    0.048, 0.07, axis=(1, 0, 0), segs=14, bevel=0.008)
    for bnc in range(3):
        kit.cyl("WB_Scope", "AlumTrim", (ox - 0.61, TOP_Y + 0.18, oz - 0.42 + bnc * 0.22), 0.032, 0.08, axis=(1, 0, 0), segs=12)
    kit.cyl("WB_Scope", "AlumTrim", (ox, TOP_Y + 0.96, oz), 0.03, 1.05, axis=(0, 0, 1), segs=12)
    for hside in (-0.52, 0.52):
        kit.box("WB_Scope", "Gunmetal", (ox, TOP_Y + 0.93, oz + hside), (0.08, 0.10, 0.05), bevel=0.006)

    # 6. Twin-Analog-Meter Lab PSU (x = 11.60, z = -4.50, botY = 3.75, facing -X)
    px, pz = 11.60, -4.50
    kit.box("WB_PSU", "SteelCharcoal", (px, TOP_Y + 0.34, pz), (1.00, 0.64, 0.88), bevel=0.025)
    kit.box("WB_PSU", "AlumTrim", (px - 0.49, TOP_Y + 0.34, pz), (0.04, 0.56, 0.80), bevel=0.01)
    for mz in (pz - 0.18, pz + 0.18):
        kit.box("WB_PSUDials", "CreamDial", (px - 0.52, TOP_Y + 0.44, mz), (0.03, 0.24, 0.28), bevel=0.005)
        kit.cyl("WB_PSU", "Gunmetal", (px - 0.52, TOP_Y + 0.20, mz), 0.05, 0.07, axis=(1, 0, 0), segs=14, bevel=0.01)
    kit.cyl("WB_PSU", "RedEnamel", (px - 0.52, TOP_Y + 0.11, pz - 0.26), 0.035, 0.08, axis=(1, 0, 0), segs=12)
    kit.cyl("WB_PSU", "RubberDark", (px - 0.52, TOP_Y + 0.11, pz + 0.26), 0.035, 0.08, axis=(1, 0, 0), segs=12)

    # 7. ESD Mat + Detailed Soldering Station + Bottle Dispensers + Spring-Arm Domed Lamp
    kit.box("WB_ESDMat", "ESDTeal", (10.65, TOP_Y + 0.018, -0.75), (1.85, 0.036, 2.80), bevel=0.012)
    kit.box("WB_Solder", "SlateCase", (11.55, TOP_Y + 0.19, 1.05), (0.70, 0.36, 0.56), bevel=0.025)
    kit.box("WB_Solder", "ScreenDark", (11.19, TOP_Y + 0.24, 1.05), (0.03, 0.16, 0.34), bevel=0.004)
    kit.box("WB_Solder", "Gunmetal", (10.82, TOP_Y + 0.14, 1.25), (0.34, 0.24, 0.24), bevel=0.015)
    kit.cyl("WB_Solder", "BlueBin", (10.80, TOP_Y + 0.36, 1.25), 0.045, 0.54, axis=(-0.6, 0.8, 0), segs=14, bevel=0.008)
    kit.cyl("WB_Solder", "Brass", (10.88, TOP_Y + 0.10, 0.82), 0.13, 0.18, axis=(0, 1, 0), segs=16, bevel=0.01)
    # Flux & IPA dropper bottles
    kit.cyl("WB_Solder", "YellowBin", (10.50, TOP_Y + 0.13, 0.72), 0.08, 0.26, axis=(0, 1, 0), segs=14, bevel=0.01)
    kit.cyl("WB_Solder", "AlumTrim", (10.50, TOP_Y + 0.30, 0.72), 0.022, 0.10, axis=(0, 1, 0), segs=10)
    kit.cyl("WB_Solder", "BlueBin", (10.50, TOP_Y + 0.15, 0.96), 0.09, 0.30, axis=(0, 1, 0), segs=14, bevel=0.01)
    kit.cyl("WB_Solder", "CreamDial", (10.50, TOP_Y + 0.34, 0.96), 0.03, 0.09, axis=(0, 1, 0), segs=10)

    # Articulated spring-arm lamp
    lx0, lz0 = 12.15, 0.40
    kit.box("WB_Lamp", "Gunmetal", (lx0, TOP_Y + 0.06, lz0), (0.28, 0.12, 0.28), bevel=0.012)
    for oz_s in (-0.04, 0.04):
        kit.strut("WB_Lamp", "SteelCharcoal", (lx0, TOP_Y + 0.12, lz0 + oz_s), (lx0 - 0.18, TOP_Y + 1.25, lz0 - 0.20 + oz_s), radius=0.026, segs=8)
    kit.sphere("WB_Lamp", "AlumTrim", (lx0 - 0.18, TOP_Y + 1.25, lz0 - 0.20), 0.065, segs=12, rings=8)
    kit.strut("WB_Lamp", "SteelCharcoal", (lx0 - 0.18, TOP_Y + 1.25, lz0 - 0.20), (10.75, TOP_Y + 1.65, -0.45), radius=0.034, segs=10)
    kit.round_profile("WB_Lamp", "OliveSteel", (10.75, TOP_Y + 1.56, -0.45), "y", [
        (-0.18, 0.34), (0.04, 0.26), (0.20, 0.12),
    ], segs=22)
    kit.sphere("WB_LampBulb", "WarmGlow", (10.75, TOP_Y + 1.44, -0.45), 0.14, segs=14, rings=8)

    # 8. Heavy 4-Leg Workshop Stool + Anti-Fatigue Floor Mat (botY = 0.600)
    st_x, st_z = 8.30, -1.30
    kit.cyl("WB_Stool", "Gunmetal", (st_x, FLOOR_Y + 1.38, st_z), 0.10, 0.72, axis=(0, 1, 0), segs=14)
    kit.cyl("WB_Stool", "AlumTrim", (st_x, FLOOR_Y + 1.62, st_z), 0.08, 0.42, axis=(0, 1, 0), segs=14)
    for k in range(4):
        ang = math.radians(45 + 90 * k)
        dx, dz = math.cos(ang), math.sin(ang)
        foot = (st_x + dx * 0.68, FLOOR_Y + 0.04, st_z + dz * 0.68)
        kit.cyl("WB_Stool", "RubberDark", foot, 0.08, 0.08, axis=(0, 1, 0), segs=12)
        kit.strut("WB_Stool", "SteelCharcoal", foot, (st_x + dx * 0.12, FLOOR_Y + 1.15, st_z + dz * 0.12), radius=0.055, segs=10)
    for k in range(16):
        a1 = math.tau * k / 16
        a2 = math.tau * (k + 1) / 16
        kit.strut("WB_Stool", "AlumTrim",
                  (st_x + math.cos(a1) * 0.50, FLOOR_Y + 0.65, st_z + math.sin(a1) * 0.50),
                  (st_x + math.cos(a2) * 0.50, FLOOR_Y + 0.65, st_z + math.sin(a2) * 0.50), radius=0.032, segs=8)
    kit.round_profile("WB_Stool", "FabricCharcoal", (st_x, FLOOR_Y + 1.90, st_z), "y", [
        (-0.12, 0.54), (0.08, 0.56), (0.14, 0.46),
    ], segs=24)
    kit.box("WB_FloorMat", "RubberDark", (8.65, FLOOR_Y + 0.035, 0.50), (1.70, 0.07, 3.20), bevel=0.025)

    m = export_hq_garage(kit, "G1V3_Workbench", base_meta("V3 Workbench Pack"))
    print(f"[G1V3_Workbench] minY={m['minYStuds']} expH={m['expectedHeightStuds']} meshes={len(m['meshes'])}")


if __name__ == "__main__":
    build_workbench()
