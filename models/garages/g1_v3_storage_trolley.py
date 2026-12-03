"""Pack 3: Hammer-Tone Teal 5-Drawer Mechanic Trolley + Slotted Angle-Iron Storage Rack."""

import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from g1_v3_common import FLOOR_Y, SeparateRegionKit, WALL_L, base_meta, register_v3_finishes
from hq_garage_kit import export_hq_garage


def build_storage_trolley():
    register_v3_finishes()
    kit = SeparateRegionKit("G1S")

    # =====================================================================
    # 1. Hammer-Tone Teal 5-Drawer Mechanic Trolley (x=+9.80, z=-9.10, botY=0.600)
    # =====================================================================
    tcx, tcz = 9.80, -9.10
    for cx_w in (tcx - 1.50, tcx + 1.50):
        for cz_w in (tcz - 0.78, tcz + 0.78):
            kit.cyl("Trolley_Wheels", "RubberDark", (cx_w, FLOOR_Y + 0.18, cz_w), 0.18, 0.14, axis=(1, 0, 0), segs=18, bevel=0.015)
            kit.box("Trolley_Trim", "Gunmetal", (cx_w, FLOOR_Y + 0.34, cz_w), (0.18, 0.22, 0.18), bevel=0.01)
    kit.box("Trolley_Body", "TealHammer", (tcx, FLOOR_Y + 1.92, tcz), (3.70, 2.94, 2.06), bevel=0.04)
    # Vertical corner protector bumpers + recessed rubber top organizer mat
    for bx in (tcx - 1.84, tcx + 1.84):
        for bz in (tcz - 1.02, tcz + 1.02):
            kit.box("Trolley_Trim", "RubberDark", (bx, FLOOR_Y + 1.92, bz), (0.09, 2.90, 0.09), bevel=0.012)
    kit.box("Trolley_Wheels", "RubberDark", (tcx, FLOOR_Y + 3.43, tcz), (3.58, 0.08, 1.94), bevel=0.015)
    # 5 graduated drawers + aluminum pulls + central barrel lock facing +Z
    for d in range(5):
        dy = FLOOR_Y + 2.98 - d * 0.50
        kit.box("Trolley_Trim", "SteelCharcoal", (tcx, dy, tcz + 1.04), (3.36, 0.40, 0.05), bevel=0.01)
        kit.box("Trolley_Body", "TealHammer", (tcx, dy, tcz + 1.06), (3.30, 0.36, 0.05), bevel=0.015)
        kit.box("Trolley_Pulls", "AlumTrim", (tcx, dy + 0.08, tcz + 1.11), (3.00, 0.055, 0.06), bevel=0.01)
    kit.cyl("Trolley_Pulls", "AlumTrim", (tcx + 1.56, FLOOR_Y + 3.30, tcz + 1.06), 0.055, 0.05, axis=(0, 0, 1), segs=12)
    # Chrome push bar + folding steel side drop tray on -X
    kit.cyl("Trolley_Pulls", "AlumTrim", (tcx - 2.04, FLOOR_Y + 3.05, tcz), 0.05, 1.72, axis=(0, 0, 1), segs=14)
    for hz in (-0.74, 0.74):
        kit.box("Trolley_Pulls", "Gunmetal", (tcx - 1.94, FLOOR_Y + 3.05, tcz + hz), (0.20, 0.08, 0.08), bevel=0.01)
    kit.box("Trolley_Trim", "SteelCharcoal", (tcx - 2.28, FLOOR_Y + 2.40, tcz), (0.85, 0.06, 1.75), bevel=0.015)
    kit.box("Trolley_Pulls", "Gunmetal", (tcx - 2.68, FLOOR_Y + 2.46, tcz), (0.05, 0.14, 1.75), bevel=0.008)

    # =====================================================================
    # 2. Heavy Bolted Slotted Angle-Iron Storage Rack (Left Wall x=-12.60, z=+2.10, facing +X)
    # =====================================================================
    rack_z = 2.10
    rx0, rx1 = WALL_L + 0.15, WALL_L + 2.45  # -12.45 .. -10.15
    rz0, rz1 = -0.60, 4.80
    rcx = (rx0 + rx1) * 0.5  # -11.30

    for rx in (rx0, rx1):
        for rz in (rz0, rz1):
            kit.box("Rack_Frame", "RubberDark", (rx, FLOOR_Y + 0.03, rz), (0.20, 0.06, 0.20), bevel=0.012)
            kit.box("Rack_Frame", "Gunmetal", (rx, FLOOR_Y + 0.06 + 3.60, rz), (0.15, 7.20, 0.15), bevel=0.015)
    shelf_tops = (1.15, 3.05, 4.95, 6.85)
    for sy in shelf_tops:
        # Steel perimeter channel frame + recessed oak plank inlay flush at sy (zero Z-fighting!)
        kit.box("Rack_Frame", "SteelCharcoal", (rcx, sy - 0.10, rack_z), (2.40, 0.08, 5.52), bevel=0.01)
        kit.box("Rack_Frame", "SteelCharcoal", (rx0, sy - 0.04, rack_z), (0.10, 0.08, 5.52), bevel=0.008)
        kit.box("Rack_Frame", "SteelCharcoal", (rx1, sy - 0.04, rack_z), (0.10, 0.08, 5.52), bevel=0.008)
        kit.box("Rack_Frame", "SteelCharcoal", (rcx, sy - 0.04, rz0), (2.40, 0.08, 0.10), bevel=0.008)
        kit.box("Rack_Frame", "SteelCharcoal", (rcx, sy - 0.04, rz1), (2.40, 0.08, 0.10), bevel=0.008)
        kit.box("Rack_Shelves", "OakPlank", (rcx, sy - 0.03, rack_z), (2.18, 0.06, 5.28), bevel=0.008)
    for rz in (rz0, rz1):
        kit.strut("Rack_Frame", "SteelCharcoal", (rx0, 1.2, rz), (rx1, 6.8, rz), radius=0.032, segs=8)
        kit.strut("Rack_Frame", "SteelCharcoal", (rx1, 1.2, rz), (rx0, 6.8, rz), radius=0.032, segs=8)

    # Shelf Cargo Helpers (all botY == sy exact!)
    def add_wood_crate(x, sy, z, sx, h, sz):
        kit.box("Rack_Crates", "CrateWood", (x, sy + h * 0.5, z), (sx, h, sz), bevel=0.018)
        for band_z in (z - sz * 0.36, z + sz * 0.36):
            kit.box("Rack_CrateSlats", "OakPlank", (x, sy + h * 0.5, band_z), (sx + 0.04, h + 0.01, 0.14), bevel=0.008)
        for corner_z in (z - sz * 0.48, z + sz * 0.48):
            kit.box("Rack_CaseTrim", "Gunmetal", (x + sx * 0.50, sy + h * 0.5, corner_z), (0.04, h - 0.08, 0.07), bevel=0.005)

    def add_metal_case(x, sy, z, sx, h, sz, fin="OliveSteel"):
        kit.box("Rack_Cases", fin, (x, sy + h * 0.5, z), (sx, h, sz), bevel=0.025)
        kit.box("Rack_CaseTrim", "Gunmetal", (x, sy + h + 0.02, z), (sx + 0.04, 0.05, sz + 0.04), bevel=0.01)
        for clz in (z - sz * 0.28, z + sz * 0.28):
            kit.box("Rack_CaseTrim", "AlumTrim", (x + sx * 0.51, sy + h * 0.66, clz), (0.04, 0.16, 0.10), bevel=0.006)
        kit.box("Rack_CaseTrim", "AlumTrim", (x + sx * 0.51, sy + h * 0.40, z), (0.04, 0.06, 0.38), bevel=0.005)

    # Tier 1 (1.15): 2 Olive Stamped Metal Cases
    add_metal_case(rcx, 1.15, 0.65, 1.65, 0.94, 1.85, "OliveSteel")
    add_metal_case(rcx, 1.15, 3.30, 1.65, 0.94, 1.85, "OliveSteel")
    # Tier 2 (3.05): Steel-blue instrument case + Slatted wooden shipping crate
    add_metal_case(rcx, 3.05, 0.80, 1.60, 0.90, 1.75, "TealHammer")
    add_wood_crate(rcx, 3.05, 3.35, 1.72, 1.12, 1.95)
    # Tier 3 (4.95): 2 Slatted wooden crates
    add_wood_crate(rcx, 4.95, 1.05, 1.55, 0.96, 1.65)
    add_wood_crate(rcx, 4.95, 3.35, 1.48, 0.84, 1.55)
    # Tier 4 (6.85): Cable reel strictly tangential at y = 6.85 + 0.68 = 7.530 + 2 Detailed Tin Oil Canisters
    reel_r = 0.68
    reel_y = 6.85 + reel_r
    kit.cyl("Rack_Crates", "CrateWood", (rcx, reel_y, 1.30), reel_r, 0.10, axis=(0, 0, 1), segs=24, bevel=0.015)
    kit.cyl("Rack_Crates", "CrateWood", (rcx, reel_y, 2.20), reel_r, 0.10, axis=(0, 0, 1), segs=24, bevel=0.015)
    kit.cyl("Rack_CaseTrim", "RubberDark", (rcx, reel_y, 1.75), 0.52, 0.80, axis=(0, 0, 1), segs=20)
    kit.cyl("Rack_CaseTrim", "AlumTrim", (rcx, reel_y, 1.75), 0.16, 1.04, axis=(0, 0, 1), segs=12)

    for cz_can in (3.35, 4.10):
        kit.box("Rack_OilCans", "RedEnamel", (rcx, 6.85 + 0.46, cz_can), (0.48, 0.92, 0.56), bevel=0.03)
        kit.box("Rack_CaseTrim", "Gunmetal", (rcx, 6.85 + 0.93, cz_can), (0.42, 0.04, 0.48), bevel=0.008)
        kit.cyl("Rack_CaseTrim", "AlumTrim", (rcx, 6.85 + 0.98, cz_can + 0.14), 0.065, 0.08, axis=(0, 1, 0), segs=12)
        kit.box("Rack_CaseTrim", "AlumTrim", (rcx, 6.85 + 0.99, cz_can - 0.08), (0.06, 0.10, 0.24), bevel=0.008)

    m = export_hq_garage(kit, "G1V3_StorageTrolley", base_meta("V3 Storage and Trolley Pack"))
    print(f"[G1V3_StorageTrolley] minY={m['minYStuds']} expH={m['expectedHeightStuds']} meshes={len(m['meshes'])}")


if __name__ == "__main__":
    build_storage_trolley()
