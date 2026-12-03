"""Export compact (<0.4 MB, 0 PNG) CAD Hero Props GLB for Tier1_ConcreteGSK."""

import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import hq_garage_kit as hq
from hq_garage_kit import HQGarageKit, chamfered_rect, circle, export_hq_garage, rot_y

# Add flat untextured CAD variants so GLB contains zero PNGs (<0.4 MB, instant Studio load)
hq.FINISHES.update({
    "CADSteelDark": {"rgb": (54, 59, 65),   "metal": 0.58, "rough": 0.44, "rbxMat": "Metal"},
    "CADRed":       {"rgb": (166, 46, 38),  "metal": 0.22, "rough": 0.42, "rbxMat": "Metal"},
    "CADRustBlue":  {"rgb": (78, 96, 108),  "metal": 0.35, "rough": 0.56, "rbxMat": "CorrodedMetal"},
    "CADCastIron":  {"rgb": (62, 65, 70),   "metal": 0.48, "rough": 0.72, "rbxMat": "CorrodedMetal"},
})
hq.KEEP_SEPARATE_REGIONS.update({"FanRotor", "DuctHood"})


def build_g1_cad_props():
    cx, cz, w, h, d = 70.0, 0.0, 28.0, 11.4, 24.0
    hw, hd = w * 0.5, d * 0.5
    FLOOR_Y = 0.60
    CEIL_Y = h - 0.60  # 10.80
    WALL_L = -hw + 0.40  # -13.60
    WALL_B = -hd + 0.40  # -11.60
    WALL_F = hd - 0.40   # +11.60

    kit = HQGarageKit("G1")

    # 1. Axial Exhaust Fan + Swept Galvanized Duct + Flared Hood + Ceiling Hangers (bolted to CEIL_Y=10.80)
    fx, fy, fz = 6.2, 8.5, WALL_B + 0.48
    outer_sq = [(u / max(abs(u), abs(v)) * 0.90, v / max(abs(u), abs(v)) * 0.90) for u, v in circle(1, 32)]
    kit.box("FanCabinet", "CADSteelDark", (fx, fy, fz - 0.35), (1.85, 1.85, 0.35), bevel=0.025)
    kit.frame("FanCabinet", "CADSteelDark", (fx, fy, fz + 0.10), "z", 0.58, outer_sq, circle(0.68, 32))
    kit.frame("FanCollar", "Gunmetal", (fx, fy, fz + 0.32), "z", 0.14, circle(0.72, 32), circle(0.62, 32))
    kit.rotor("FanRotor", "MatteBlack", (fx, fy, fz + 0.24), 0.58, "z", blades=7)
    for r in (0.16, 0.30, 0.44, 0.58):
        kit.frame("FanGuard", "Gunmetal", (fx, fy, fz + 0.41), "z", 0.025, circle(r + 0.012, 32), circle(r - 0.012, 32))
    kit.cyl("FanLed", "LEDGreen", (fx + 0.72, fy - 0.72, fz + 0.40), 0.05, 0.04, axis=(0, 0, 1), segs=12)

    kit.smooth_pipe("VentDuct", "AlumBright", "Gunmetal", [
        (fx, fy + 0.88, fz),
        (fx, 9.55, fz),
        (fx, 9.55, -8.5),
        (11.1, 9.55, -3.2),
        (11.1, 7.65, -3.2),
    ], radius=0.40, bend_r=0.95, segs=20)
    kit.round_profile("DuctHood", "Gunmetal", (11.1, 7.25, -3.2), "y", [
        (-0.42, 1.08), (-0.15, 0.96), (0.42, 0.42)
    ], segs=24)
    kit.box("HoodFilter", "MatteBlack", (11.1, 6.84, -3.2), (1.28, 0.05, 1.28), bevel=0.01)
    for hx, hz in ((6.2, -9.2), (8.6, -5.8), (11.1, -3.2)):
        kit.box("DuctCeilingAnchors", "CADSteelDark", (hx, CEIL_Y - 0.04, hz), (0.45, 0.08, 1.25), bevel=0.01)
        for side in (-0.48, 0.48):
            kit.cyl("DuctHangers", "AlumBright", (hx, (9.55 + CEIL_Y) * 0.5, hz + side),
                    0.035, CEIL_Y - 9.55, axis=(0, 1, 0), segs=10)
        kit.box("DuctSaddles", "Gunmetal", (hx, 9.10, hz), (0.14, 0.08, 1.05), bevel=0.01)

    # 2. 10-Fin Cast-Iron Radiator (left wall, pipes down to floor plates at FLOOR_Y=0.60)
    rad_x, rad_z = WALL_L + 0.36, -4.5
    for i in range(10):
        fz_i = rad_z - 1.8 + i * 0.40
        kit.box("Radiator", "CADCastIron", (rad_x, 2.15, fz_i), (0.50, 2.0, 0.16), bevel=0.03)
    kit.cyl("Radiator", "CADCastIron", (rad_x, 2.95, rad_z), 0.11, 3.9, axis=(0, 0, 1), segs=14)
    kit.cyl("Radiator", "CADCastIron", (rad_x, 1.35, rad_z), 0.11, 3.9, axis=(0, 0, 1), segs=14)
    kit.cyl("Radiator", "CADCastIron", (rad_x, 1.75, rad_z - 2.15), 0.07, 2.35, axis=(0, 1, 0), segs=12)
    kit.cyl("Radiator", "CADCastIron", (rad_x, 1.00, rad_z + 2.15), 0.07, 0.80, axis=(0, 1, 0), segs=12)
    kit.cyl("RadiatorPlates", "Gunmetal", (rad_x, FLOOR_Y + 0.03, rad_z - 2.15), 0.16, 0.06, axis=(0, 1, 0), segs=14)
    kit.cyl("RadiatorPlates", "Gunmetal", (rad_x, FLOOR_Y + 0.03, rad_z + 2.15), 0.16, 0.06, axis=(0, 1, 0), segs=14)
    kit.cyl("RadValve", "CADRed", (rad_x + 0.20, 2.95, rad_z - 2.15), 0.18, 0.07, axis=(1, 0, 0), segs=16)

    # 3. Wall Fire Extinguisher near right front pillar
    ex_x, ex_z = 8.8, WALL_F - 0.28
    kit.box("ExtBracket", "CADSteelDark", (ex_x, 3.5, WALL_F - 0.08), (0.35, 1.15, 0.14), bevel=0.015)
    kit.round_profile("ExtTank", "CADRed", (ex_x, 2.75, ex_z), "y", [
        (0.0, 0.24), (0.06, 0.28), (1.15, 0.28), (1.28, 0.20), (1.35, 0.10), (1.42, 0.10)
    ], segs=24)
    kit.cyl("ExtValve", "AlumBright", (ex_x, 4.25, ex_z), 0.10, 0.16, axis=(0, 1, 0), segs=16)
    kit.smooth_pipe("ExtHose", "Rubber", None, [
        (ex_x - 0.08, 4.28, ex_z), (ex_x - 0.34, 4.20, ex_z), (ex_x - 0.36, 3.40, ex_z - 0.05)
    ], radius=0.042, bend_r=0.14, segs=10)

    # 4. CAD Tempered-Glass PC Tower sitting flush on PC Desk top (y=3.46)
    tx, ty, tz = -10.25, 3.46, -9.70
    kit.box("PCTower", "Rubber", (tx, ty + 0.04, tz), (0.90, 0.08, 1.75), bevel=0.015)
    kit.box("PCTower", "CADSteelDark", (tx, ty + 0.88, tz), (0.98, 1.62, 1.88), bevel=0.03)
    kit.vented_plate("PCTowerMesh", "Gunmetal", (tx, ty + 0.90, tz + 0.96), "z", 6, 10, 0.13)
    kit.box("PCTowerGlass", "ClearGlass", (tx + 0.51, ty + 0.92, tz), (0.04, 1.28, 1.45), bevel=0.005)
    kit.box("PCTowerInside", "GreenAcc", (tx + 0.36, ty + 0.92, tz - 0.15), (0.08, 1.05, 1.10), bevel=0.01)
    kit.box("PCTowerCooler", "Copper", (tx + 0.38, ty + 1.05, tz - 0.10), (0.22, 0.36, 0.36), bevel=0.015)
    kit.cyl("PCTowerLed", "LEDGreen", (tx + 0.30, ty + 1.68, tz + 0.95), 0.04, 0.05, axis=(0, 0, 1), segs=12)

    # 5. Workbench CAD Tools: Swing-arm task lamp + Bench Vise + Pegboard Screwdrivers + 5-star Industrial Stool
    wb_x, wb_z = 11.75, -3.2
    wb_yaw = -90.0
    top_y = 3.07  # rel to FLOOR_Y=0.60 -> 3.67
    def wb_p(lx, ly, lz):
        return rot_y((lx, FLOOR_Y + ly, lz), (wb_x, 0.0, wb_z), wb_yaw)

    kit.box("BenchVise", "CADCastIron", wb_p(-4.0, top_y + 0.34, 1.10), (1.05, 0.68, 0.78), bevel=0.03, yaw_deg=wb_yaw)
    kit.cyl("BenchViseHandle", "AlumBright", wb_p(-4.0, top_y + 0.42, 1.55), 0.06, 0.78, axis=(0, 0, 1), segs=12)
    for sx_i in range(-3, 1):
        handle_fin = "CADRed" if sx_i % 2 == 0 else "YellowTool"
        kit.cyl("BenchTools", handle_fin, wb_p(-1.4 + sx_i * 0.38, top_y + 1.85, -1.28), 0.075, 0.42, axis=(0, 1, 0), segs=12)
        kit.cyl("BenchTools", "AlumBright", wb_p(-1.4 + sx_i * 0.38, top_y + 1.38, -1.28), 0.024, 0.58, axis=(0, 1, 0), segs=10)
    kit.strut("BenchLamp", "CADSteelDark", wb_p(-3.8, top_y + 0.12, -1.25), wb_p(-3.5, top_y + 1.65, -0.95), radius=0.055)
    kit.strut("BenchLamp", "CADSteelDark", wb_p(-3.5, top_y + 1.65, -0.95), wb_p(-2.2, top_y + 1.95, -0.10), radius=0.045)
    kit.box("BenchLamp", "CADSteelDark", wb_p(-2.1, top_y + 1.85, -0.05), (1.30, 0.24, 0.44), bevel=0.025, yaw_deg=wb_yaw)
    kit.box("BenchBulb", "WarmBulb", wb_p(-2.1, top_y + 1.70, -0.05), (1.10, 0.08, 0.30), bevel=0.008, yaw_deg=wb_yaw)

    # Stool grounded at FLOOR_Y=0.60
    sx, sz = 8.95, -3.2
    kit.cyl("Stool", "CADSteelDark", (sx, FLOOR_Y + 0.96, sz), 0.12, 1.80, axis=(0, 1, 0), segs=14)
    kit.cyl("Stool", "Rubber", (sx, FLOOR_Y + 1.96, sz), 0.66, 0.24, axis=(0, 1, 0), segs=22, bevel=0.035)
    kit.frame("Stool", "AlumBright", (sx, FLOOR_Y + 0.56, sz), "y", 0.08, circle(0.56, 24), circle(0.48, 24))
    for k in range(5):
        a = math.radians(72 * k)
        kit.strut("Stool", "CADSteelDark", (sx, FLOOR_Y + 0.32, sz),
                  (sx + math.cos(a) * 0.78, FLOOR_Y + 0.07, sz + math.sin(a) * 0.78), radius=0.05)

    # 6. CAD Grounded Floor Props (ALL touching EXACT FLOOR_Y=0.60!)
    # Spare Tire (-13.05, 1.72, 8.8) -> outer radius 1.12 -> bottom = 0.60
    tr_x, tr_y, tr_z = WALL_L + 0.55, FLOOR_Y + 1.12, 8.8
    kit.frame("SpareTire", "Rubber", (tr_x, tr_y, tr_z), "x", 0.76, circle(1.12, 32), circle(0.62, 32))
    kit.cyl("SpareRim", "CADRustBlue", (tr_x, tr_y, tr_z), 0.63, 0.42, axis=(1, 0, 0), segs=24, bevel=0.04)
    kit.cyl("SpareHub", "CADCastIron", (tr_x + 0.16, tr_y, tr_z), 0.16, 0.24, axis=(1, 0, 0), segs=16, bevel=0.02)
    for k in range(5):
        ang = math.tau * k / 5.0
        kit.cyl("SpareLugs", "AlumBright", (tr_x + 0.22, tr_y + math.sin(ang) * 0.30, tr_z + math.cos(ang) * 0.30),
                0.042, 0.09, axis=(1, 0, 0), segs=8)

    # Galvanized Waste Bin (12.2, 0.60, 2.6) - body uses Gunmetal so keep-separate WasteBin_Gunmetal matches orientCheck!
    bx_bin, bz_bin = 12.2, 2.6
    kit.round_profile("WasteBin", "Gunmetal", (bx_bin, FLOOR_Y, bz_bin), "y", [
        (0.00, 0.54), (1.58, 0.68), (1.66, 0.70)
    ], segs=24)
    kit.frame("WasteBinRim", "AlumBright", (bx_bin, FLOOR_Y + 1.66, bz_bin), "y", 0.08, circle(0.73, 24), circle(0.64, 24))
    kit.cyl("WasteBinInner", "MatteBlack", (bx_bin, FLOOR_Y + 1.56, bz_bin), 0.63, 0.12, axis=(0, 1, 0), segs=20)

    # Cantilever Steel Toolbox (11.6, 0.60, 5.2)
    tb_x, tb_z = 11.6, 5.2
    kit.box("ToolBox", "CADRustBlue", (tb_x, FLOOR_Y + 0.28, tb_z), (1.88, 0.56, 0.96), bevel=0.025)
    for lz_off in (-0.24, 0.24):
        kit.box("ToolBox", "CADRustBlue", (tb_x, FLOOR_Y + 0.68, tb_z + lz_off), (1.84, 0.24, 0.45), bevel=0.02)
        kit.strut("ToolBoxHandles", "AlumBright", (tb_x - 0.62, FLOOR_Y + 0.90, tb_z + lz_off),
                  (tb_x + 0.62, FLOOR_Y + 0.90, tb_z + lz_off), radius=0.032)
        for lx_off in (-0.56, 0.56):
            kit.strut("ToolBoxHandles", "AlumBright", (tb_x + lx_off, FLOOR_Y + 0.78, tb_z + lz_off),
                      (tb_x + lx_off, FLOOR_Y + 0.90, tb_z + lz_off), radius=0.028)
    for cx_off in (-0.55, 0.55):
        kit.box("ToolBoxClasps", "AlumBright", (tb_x + cx_off, FLOOR_Y + 0.50, tb_z - 0.50), (0.16, 0.22, 0.06), bevel=0.008)

    meta = {
        "worldCenterXZ": [cx, cz], "width": w, "height": h, "depth": d,
        "orientCheck": {"meshA": "G1_SpareTire_Rubber", "meshB": "G1_WasteBin_Gunmetal"},
        "shell": {}, "lights": [], "signs": [], "markers": {},
    }
    return export_hq_garage(kit, "Tier1_GSK_CADProps", meta)


if __name__ == "__main__":
    build_g1_cad_props()
