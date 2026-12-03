"""Pack 4: Mechanical Spiral-Duct Ventilation + M-140 Radiator + OY-5 Extinguisher + Bucket & Toolbox."""

import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from g1_v3_common import CEIL_Y, FLOOR_Y, SeparateRegionKit, WALL_F, WALL_L, WALL_R, base_meta, register_v3_finishes
from hq_garage_kit import chamfered_rect, circle, export_hq_garage


def build_hvac_props():
    register_v3_finishes()
    kit = SeparateRegionKit("G1H")

    # =====================================================================
    # 1. Mechanical Spiral-Duct Ventilation (Right Wall x=+12.60, z=+7.10 -> Hood x=+10.95, z=-1.10)
    # =====================================================================
    fx, fy, fz = WALL_R - 0.36, 7.90, 7.10
    kit.box("Vent_Shroud", "Gunmetal", (WALL_R - 0.14, fy, fz), (0.28, 2.25, 2.25), bevel=0.03)
    kit.cyl("Vent_Shroud", "SlateCase", (fx - 0.08, fy, fz), 0.90, 0.60, axis=(1, 0, 0), segs=28, bevel=0.025)
    kit.rotor("Vent_Rotor", "SteelCharcoal", (fx - 0.20, fy, fz), 0.74, "x", blades=7)
    for r_g in (0.22, 0.42, 0.62, 0.78):
        kit.frame("Vent_Guard", "Gunmetal", (fx - 0.40, fy, fz), "x", 0.03, circle(r_g + 0.016, 28), circle(r_g - 0.016, 28))
    for ang_d in (0, 90):
        kit.box("Vent_Guard", "Gunmetal", (fx - 0.40, fy, fz), (0.03, 1.56 if ang_d == 0 else 0.03, 0.03 if ang_d == 0 else 1.56), bevel=0.005)
    kit.box("Vent_Shroud", "SteelCharcoal", (WALL_R - 0.14, fy - 0.85, fz - 1.35), (0.24, 0.44, 0.32), bevel=0.015)
    kit.sphere("Vent_LED", "LEDGreen", (WALL_R - 0.27, fy - 0.75, fz - 1.35), 0.055, segs=10, rings=8)

    # Top square-to-round transition plenum box on fan top -> zero ugly pipe clipping into drum!
    kit.box("Vent_Shroud", "Gunmetal", (fx - 0.08, 8.95, fz), (0.98, 0.60, 1.06), bevel=0.03)
    kit.cyl("Vent_Shroud", "AlumTrim", (fx - 0.08, 9.28, fz), 0.48, 0.12, axis=(0, 1, 0), segs=24, bevel=0.015)

    # Swept circular galvanized spiral duct cleanly below roof trusses (y = 9.75 < truss botY 10.70!)
    kit.smooth_pipe("Vent_Duct", "GalvMetal", "Gunmetal", [
        (fx - 0.08, 9.28, fz),
        (fx - 0.08, 9.75, fz),
        (10.95, 9.75, 5.75),
        (10.95, 9.75, -1.10),
        (10.95, 7.65, -1.10),
    ], radius=0.42, bend_r=0.95, segs=22)

    # 3 Real Circular U-Clamp Band Hangers hugging the round duct + threaded rods to CEIL_Y = 11.80
    for hz in (4.00, 1.40, -1.10):
        ring_outer = circle(0.47, 24)
        ring_inner = circle(0.425, 24)
        kit.frame("Vent_Hangers", "Gunmetal", (10.95, 9.75, hz), "z", 0.14, ring_outer, ring_inner)
        for ox in (-0.50, 0.50):
            kit.box("Vent_Hangers", "Gunmetal", (10.95 + ox, 9.75, hz), (0.14, 0.08, 0.16), bevel=0.01)
            kit.cyl("Vent_Hangers", "AlumTrim", (10.95 + ox, (9.75 + CEIL_Y) * 0.5, hz), 0.034, CEIL_Y - 9.75, axis=(0, 1, 0), segs=10)
        kit.box("Vent_Hangers", "Gunmetal", (10.95, CEIL_Y - 0.04, hz), (1.22, 0.08, 0.26), bevel=0.01)

    # Conical Flared Extractor Hood over Workbench (x=+10.95, y=7.25, z=-1.10)
    kit.round_profile("Vent_Hood", "Gunmetal", (10.95, 7.25, -1.10), "y", [
        (-0.35, 1.52), (-0.12, 1.38), (0.50, 0.46),
    ], segs=28)
    kit.cyl("Vent_Guard", "SteelCharcoal", (10.95, 6.88, -1.10), 1.36, 0.06, axis=(0, 1, 0), segs=24)

    # =====================================================================
    # 2. 10-Rib Soviet M-140 Cast-Iron Radiator (Left Wall x=-12.18, z=-4.90)
    # =====================================================================
    rad_x, rad_z = WALL_L + 0.42, -4.90
    for f_i in range(10):
        fz_i = rad_z - 1.50 + f_i * 0.33
        kit.box("Props_Radiator", "CastIron", (rad_x, 2.00, fz_i), (0.48, 1.98, 0.16), bevel=0.045)
        kit.cyl("Props_Radiator", "CastIron", (rad_x, 2.00, fz_i), 0.22, 0.12, axis=(0, 0, 1), segs=12)
    kit.cyl("Props_Radiator", "CastIron", (rad_x, 2.78, rad_z), 0.10, 3.30, axis=(0, 0, 1), segs=14)
    kit.cyl("Props_Radiator", "CastIron", (rad_x, 1.22, rad_z), 0.10, 3.30, axis=(0, 0, 1), segs=14)
    for pz in (rad_z - 1.72, rad_z + 1.72):
        kit.cyl("Props_Radiator", "Gunmetal", (rad_x, FLOOR_Y + 0.03, pz), 0.16, 0.06, axis=(0, 1, 0), segs=14)
        kit.cyl("Props_Radiator", "SteelCharcoal", (rad_x, (FLOOR_Y + 2.78) * 0.5, pz), 0.05, 2.78 - FLOOR_Y, axis=(0, 1, 0), segs=10)
    for bz in (rad_z - 1.0, rad_z + 1.0):
        kit.box("Props_Radiator", "Gunmetal", (WALL_L + 0.22, 2.78, bz), (0.44, 0.10, 0.10), bevel=0.01)
    kit.cyl("Props_ExtRed", "RedEnamel", (rad_x + 0.16, 2.98, rad_z - 1.72), 0.16, 0.07, axis=(1, 0, 0), segs=16, bevel=0.015)
    kit.cyl("Props_ExtBrass", "Brass", (rad_x + 0.12, 2.78, rad_z + 1.78), 0.05, 0.08, axis=(1, 0, 0), segs=10)

    # =====================================================================
    # 3. Soviet OY-5 CO2 Fire Extinguisher (Front-Right Inner Wall x=+8.60, z=+10.60)
    # =====================================================================
    ex, ey, ez = 8.60, 2.65, WALL_F - 0.34
    kit.box("Props_ExtTrim", "SteelCharcoal", (ex, ey + 0.70, WALL_F - 0.06), (0.34, 1.25, 0.12), bevel=0.015)
    kit.box("Props_ExtTrim", "Gunmetal", (ex, ey + 0.65, ez), (0.64, 0.08, 0.64), bevel=0.01)
    kit.round_profile("Props_ExtRed", "RedEnamel", (ex, ey, ez), "y", [
        (0.00, 0.25), (0.08, 0.30), (1.28, 0.30), (1.44, 0.22), (1.52, 0.11), (1.58, 0.11),
    ], segs=24)
    kit.cyl("Props_ExtBrass", "Brass", (ex, ey + 1.66, ez), 0.10, 0.18, axis=(0, 1, 0), segs=16)
    kit.box("Props_ExtTrim", "AlumTrim", (ex + 0.12, ey + 1.72, ez), (0.28, 0.04, 0.07), bevel=0.006)
    kit.smooth_pipe("Props_ExtHose", "RubberDark", None, [
        (ex - 0.08, ey + 1.68, ez),
        (ex - 0.38, ey + 1.58, ez),
        (ex - 0.42, ey + 0.78, ez - 0.08),
    ], radius=0.042, bend_r=0.14, segs=10)
    kit.round_profile("Props_ExtHose", "RubberDark", (ex - 0.42, ey + 0.56, ez - 0.08), "y", [
        (-0.24, 0.16), (0.12, 0.06),
    ], segs=16)

    # =====================================================================
    # 4. Tapered Galvanized Trash Bucket (x=+11.40, botY=0.600, z=+3.70)
    # =====================================================================
    kit.round_profile("Props_Bucket", "GalvMetal", (11.40, FLOOR_Y + 0.78, 3.70), "y", [
        (-0.78, 0.50), (0.70, 0.66), (0.78, 0.69), (0.78, 0.62), (0.68, 0.60),
    ], segs=24)
    kit.cyl("Props_BucketInner", "RubberDark", (11.40, FLOOR_Y + 1.48, 3.70), 0.59, 0.04, axis=(0, 1, 0), segs=20)
    for hz_b in (3.02, 4.38):
        kit.box("Props_ExtTrim", "AlumTrim", (11.40, FLOOR_Y + 1.32, hz_b), (0.24, 0.05, 0.06), bevel=0.008)

    # =====================================================================
    # 5. Detailed 3-Tier Cantilever Steel Toolbox (x=+11.45, botY=0.600, z=+7.40)
    # =====================================================================
    tb_x, tb_z = 11.45, 7.40
    kit.box("Props_Toolbox", "TealHammer", (tb_x, FLOOR_Y + 0.24, tb_z), (1.14, 0.48, 2.08), bevel=0.025)
    kit.box("Props_Toolbox", "TealHammer", (tb_x, FLOOR_Y + 0.60, tb_z), (1.10, 0.24, 2.04), bevel=0.02)
    kit.box("Props_Toolbox", "TealHammer", (tb_x - 0.27, FLOOR_Y + 0.84, tb_z), (0.54, 0.22, 2.04), bevel=0.02)
    kit.box("Props_Toolbox", "TealHammer", (tb_x + 0.27, FLOOR_Y + 0.84, tb_z), (0.54, 0.22, 2.04), bevel=0.02)
    for hx in (tb_x - 0.18, tb_x + 0.18):
        kit.cyl("Props_ToolboxTrim", "AlumTrim", (hx, FLOOR_Y + 1.08, tb_z), 0.045, 1.56, axis=(0, 0, 1), segs=12)
    for cz_c in (tb_z - 0.55, tb_z + 0.55):
        kit.box("Props_ToolboxTrim", "AlumTrim", (tb_x - 0.58, FLOOR_Y + 0.62, cz_c), (0.06, 0.22, 0.14), bevel=0.01)
    for ez_l in (tb_z - 1.04, tb_z + 1.04):
        kit.strut("Props_ToolboxTrim", "AlumTrim", (tb_x - 0.30, FLOOR_Y + 0.35, ez_l), (tb_x + 0.30, FLOOR_Y + 0.80, ez_l), radius=0.024, segs=8)

    m = export_hq_garage(kit, "G1V3_HVACProps", base_meta("V3 HVAC and Props Pack"))
    print(f"[G1V3_HVACProps] minY={m['minYStuds']} expH={m['expectedHeightStuds']} meshes={len(m['meshes'])}")


if __name__ == "__main__":
    build_hvac_props()
