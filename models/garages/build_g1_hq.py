"""Author HQ benchmark Tier1_ConcreteGSK (G1) in Blender 5.3 with CAD detail & packed PBR textures."""

import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from hq_garage_kit import HQGarageKit, chamfered_rect, circle, export_hq_garage, rot_y


def build_g1_concrete_gsk():
    cx, cz, w, h, d = 70.0, 0.0, 28.0, 11.4, 24.0
    hw, hd = w * 0.5, d * 0.5
    FLOOR_Y = 0.60
    CEIL_Y = h - 0.60  # 10.80
    WALL_L = -hw + 0.40  # -13.60
    WALL_R = hw - 0.40   # +13.60
    WALL_B = -hd + 0.40  # -11.60
    WALL_F = hd - 0.40   # +11.60

    kit = HQGarageKit("G1")

    # 1. Floor Expansion Joints (6x6 slab grid flush on floor) + Perimeter Baseboards + Pilasters + Ceiling Ribs
    for jx in (-7.0, 0.0, 7.0):
        kit.box("FloorJoints", "ConcreteJoint", (jx, FLOOR_Y + 0.005, 0.0), (0.10, 0.02, d - 1.0), bevel=0.003)
    for jz in (-6.0, 0.0, 6.0):
        kit.box("FloorJoints", "ConcreteJoint", (0.0, FLOOR_Y + 0.005, jz), (w - 1.0, 0.02, 0.10), bevel=0.003)

    kit.box("Baseboards", "SteelDark", (0.0, FLOOR_Y + 0.28, WALL_B + 0.06), (w - 0.8, 0.56, 0.12), bevel=0.01)
    kit.box("Baseboards", "SteelDark", (WALL_L + 0.06, FLOOR_Y + 0.28, 0.0), (0.12, 0.56, d - 0.8), bevel=0.01)
    kit.box("Baseboards", "SteelDark", (WALL_R - 0.06, FLOOR_Y + 0.28, 0.0), (0.12, 0.56, d - 0.8), bevel=0.01)
    kit.box("Baseboards", "SteelDark", (-10.2, FLOOR_Y + 0.28, WALL_F - 0.06), (6.8, 0.56, 0.12), bevel=0.01)
    kit.box("Baseboards", "SteelDark", (10.2, FLOOR_Y + 0.28, WALL_F - 0.06), (6.8, 0.56, 0.12), bevel=0.01)

    for pz in (-7.5, 0.0, 7.5):
        kit.box("Pilasters", "SteelDark", (WALL_L + 0.26, (FLOOR_Y + CEIL_Y) * 0.5, pz), (0.52, CEIL_Y - FLOOR_Y, 0.65), bevel=0.02)
        kit.box("Pilasters", "SteelDark", (WALL_R - 0.26, (FLOOR_Y + CEIL_Y) * 0.5, pz), (0.52, CEIL_Y - FLOOR_Y, 0.65), bevel=0.02)
        kit.box("CeilBeams", "SteelDark", (0.0, CEIL_Y - 0.30, pz), (w - 0.8, 0.60, 0.62), bevel=0.02)

    # 2. Wall-Mounted Galvanized EMT Electrical Conduits & Outlet Boxes
    conduit_z = WALL_B + 0.07
    kit.box("Conduits", "GalvDuct", (-4.8, 6.9, conduit_z), (7.6, 0.10, 0.10), bevel=0.01)
    kit.box("Conduits", "GalvDuct", (2.4, 6.9, conduit_z), (7.6, 0.10, 0.10), bevel=0.01)
    kit.box("Conduits", "GalvDuct", (-1.4, 8.85, conduit_z), (0.10, 3.8, 0.10), bevel=0.01)
    kit.box("Conduits", "GalvDuct", (-8.2, 4.5, conduit_z), (0.10, 4.8, 0.10), bevel=0.01)
    kit.box("Conduits", "GalvDuct", (6.2, 7.6, conduit_z), (0.10, 1.5, 0.10), bevel=0.01)
    kit.box("Conduits", "GalvDuct", (WALL_R - 0.07, 5.6, -5.2), (0.10, 0.10, 12.6), bevel=0.01)
    kit.box("Conduits", "GalvDuct", (WALL_R - 0.07, 4.7, -3.2), (0.10, 1.8, 0.10), bevel=0.01)
    for ox, oy, oz in ((-8.2, 2.2, WALL_B + 0.12), (WALL_R - 0.12, 3.95, -3.2), (6.2, 6.9, conduit_z)):
        kit.box("Outlets", "AlumBright", (ox, oy, oz), (0.38, 0.52, 0.18), bevel=0.015)

    # 3. 10-Fin Cast-Iron GSK Radiator on Left Wall with Pipes Grounded at FLOOR_Y
    rad_x, rad_z = WALL_L + 0.36, -4.5
    for i in range(10):
        fz = rad_z - 1.8 + i * 0.40
        kit.box("Radiator", "CastIron", (rad_x, 2.15, fz), (0.50, 2.0, 0.16), bevel=0.03)
    kit.cyl("Radiator", "CastIron", (rad_x, 2.95, rad_z), 0.11, 3.9, axis=(0, 0, 1), segs=14)
    kit.cyl("Radiator", "CastIron", (rad_x, 1.35, rad_z), 0.11, 3.9, axis=(0, 0, 1), segs=14)
    kit.cyl("Radiator", "CastIron", (rad_x, 1.75, rad_z - 2.15), 0.07, 2.35, axis=(0, 1, 0), segs=12)
    kit.cyl("Radiator", "CastIron", (rad_x, 1.00, rad_z + 2.15), 0.07, 0.80, axis=(0, 1, 0), segs=12)
    kit.cyl("RadiatorPlates", "Gunmetal", (rad_x, FLOOR_Y + 0.03, rad_z - 2.15), 0.16, 0.06, axis=(0, 1, 0), segs=14)
    kit.cyl("RadiatorPlates", "Gunmetal", (rad_x, FLOOR_Y + 0.03, rad_z + 2.15), 0.16, 0.06, axis=(0, 1, 0), segs=14)
    kit.cyl("RadValve", "RedChest", (rad_x + 0.20, 2.95, rad_z - 2.15), 0.18, 0.07, axis=(1, 0, 0), segs=16)

    # 4. Heavy Hinged Steel Garage Gates (13.6 x 8.2) + Threshold + Swung Ribbed Leaves
    kit.frame("GateFrame", "SteelDark", (0.0, FLOOR_Y + 4.10, hd - 0.12), "z", 0.72,
              [( -7.1, -4.1), (7.1, -4.1), (7.1, 4.1), (-7.1, 4.1)],
              [(-6.8, -4.1), (6.8, -4.1), (6.8, 3.85), (-6.8, 3.85)])
    for side, hx, yaw_leaf in ((-1, -6.75, 130.0), (1, 6.75, 50.0)):
        dir_x = math.cos(math.radians(yaw_leaf))
        dir_z = -math.sin(math.radians(yaw_leaf))
        lx = hx + dir_x * 3.38
        lz = hd + 0.18 + dir_z * 3.38
        kit.box("GateLeaves", "RustBlue", (lx, FLOOR_Y + 4.05, lz), (6.72, 8.0, 0.22), bevel=0.02, yaw_deg=yaw_leaf)
        for rx_loc in (-3.2, -1.6, 0.0, 1.6, 3.2):
            rx = hx + dir_x * (rx_loc + 3.38)
            rz = hd + 0.18 + dir_z * (rx_loc + 3.38)
            kit.box("GateBraces", "SteelDark", (rx, FLOOR_Y + 4.05, rz), (0.14, 7.9, 0.28), bevel=0.01, yaw_deg=yaw_leaf)
        for hy in (1.5, 4.5, 7.5):
            kit.cyl("GateHinges", "Gunmetal", (hx, FLOOR_Y + hy, hd + 0.22), 0.11, 0.42, axis=(0, 1, 0), segs=12)

    # 5. Bespoke CAD Workbench (Right Wall, facing -X, feet grounded at EXACT FLOOR_Y=0.60)
    wb_x, wb_z = 11.75, -3.2
    wb_yaw = -90.0
    def wb_p(lx, ly, lz):
        return rot_y((lx, FLOOR_Y + ly, lz), (wb_x, 0.0, wb_z), wb_yaw)

    bw, bd, bh = 9.4, 3.4, 2.95  # bench top = FLOOR_Y + 2.95 + 0.12 = 3.67
    top_y = bh + 0.12
    for lx in (-bw * 0.46, 0.2, bw * 0.46):
        for lz in (-bd * 0.41, bd * 0.41):
            kit.box("BenchFeet", "Rubber", wb_p(lx, 0.06, lz), (0.36, 0.12, 0.36), bevel=0.015, yaw_deg=wb_yaw)
            kit.box("BenchFrame", "SteelDark", wb_p(lx, 0.12 + (bh - 0.12) * 0.5, lz), (0.24, bh - 0.12, 0.24), bevel=0.015, yaw_deg=wb_yaw)
    kit.box("BenchFrame", "SteelDark", wb_p(0.0, 0.65, -bd * 0.39), (bw * 0.90, 0.18, 0.18), bevel=0.015, yaw_deg=wb_yaw)
    kit.box("BenchShelf", "GalvDuct", wb_p(-2.2, 1.25, 0.0), (4.5, 0.14, bd * 0.82), bevel=0.015, yaw_deg=wb_yaw)
    kit.box("BenchTop", "WoodBench", wb_p(0.0, bh, 0.0), (bw, 0.24, bd), bevel=0.03, yaw_deg=wb_yaw)
    # 4-Drawer Red Side Pedestal (grounded at y=0.60 via legs)
    kit.box("BenchPedestal", "SteelDark", wb_p(bw * 0.27, 1.65, 0.02), (3.1, 2.45, bd * 0.84), bevel=0.02, yaw_deg=wb_yaw)
    for dy in (0.78, 1.36, 1.94, 2.52):
        kit.box("BenchDrawers", "RedChest", wb_p(bw * 0.27, dy, bd * 0.45), (2.75, 0.46, 0.12), bevel=0.015, yaw_deg=wb_yaw)
        kit.box("BenchPulls", "AlumBright", wb_p(bw * 0.27, dy + 0.08, bd * 0.52), (1.65, 0.08, 0.10), bevel=0.01, yaw_deg=wb_yaw)

    # Planar-UV ESD Mat on workbench top (facing +Y)
    kit.planar_panel("ESDMat", "ESDMatTex", wb_p(-0.2, top_y + 0.025, 0.22), "+y", 4.6, 2.2, thickness=0.05)

    # Perforated Pegboard Backpanel + Modeled Tools + SMD Bins
    kit.box("PegFrame", "SteelDark", wb_p(0.0, top_y + 1.50, -bd * 0.47), (bw * 0.94, 2.95, 0.14), bevel=0.02, yaw_deg=wb_yaw)
    kit.box("PegUpperShelf", "SteelDark", wb_p(0.0, top_y + 2.95, -bd * 0.34), (bw * 0.95, 0.14, 0.95), bevel=0.02, yaw_deg=wb_yaw)
    for sx in range(-3, 1):
        handle_fin = "RedChest" if sx % 2 == 0 else "YellowTool"
        kit.cyl("BenchTools", handle_fin, wb_p(-1.4 + sx * 0.38, top_y + 1.85, -bd * 0.38), 0.075, 0.42, axis=(0, 1, 0), segs=12)
        kit.cyl("BenchTools", "AlumBright", wb_p(-1.4 + sx * 0.38, top_y + 1.38, -bd * 0.38), 0.024, 0.58, axis=(0, 1, 0), segs=10)
    for bx, fin in ((1.0, "ToteBlueTex"), (1.9, "ToteBlueTex"), (2.8, "RedChest"), (3.7, "ToteOliveTex")):
        kit.box("PegBins", fin, wb_p(bx, top_y + 1.15, -bd * 0.34), (0.68, 0.48, 0.62), bevel=0.02, yaw_deg=wb_yaw)

    # Oscilloscope + Lab PSU (with planar-UV OsclFace facing -X!) + Soldering Station + Cast-Iron Vise + Articulated Lamp
    kit.box("BenchScope", "SteelDark", wb_p(-3.1, top_y + 0.56, -0.45), (1.75, 1.12, 1.15), bevel=0.03, yaw_deg=wb_yaw)
    kit.planar_panel("ScopeFace", "OsclFace", wb_p(-3.1, top_y + 0.56, 0.14), "-x", 1.56, 0.96, thickness=0.04)
    kit.box("BenchPSU", "LabBlue", wb_p(-3.1, top_y + 1.44, -0.50), (1.35, 0.64, 0.95), bevel=0.025, yaw_deg=wb_yaw)
    kit.box("SolderUnit", "SteelDark", wb_p(2.3, top_y + 0.36, -0.75), (0.92, 0.72, 0.78), bevel=0.025, yaw_deg=wb_yaw)
    kit.box("SolderLed", "LEDGreen", wb_p(2.1, top_y + 0.45, -0.34), (0.28, 0.14, 0.06), bevel=0.005, yaw_deg=wb_yaw)
    kit.box("BenchVise", "CastIron", wb_p(-4.0, top_y + 0.34, 1.10), (1.05, 0.68, 0.78), bevel=0.03, yaw_deg=wb_yaw)
    kit.cyl("BenchViseHandle", "AlumBright", wb_p(-4.0, top_y + 0.42, 1.55), 0.06, 0.78, axis=(0, 0, 1), segs=12)
    # Articulated Swing-Arm Lamp
    kit.strut("BenchLamp", "SteelDark", wb_p(-3.8, top_y + 0.12, -1.25), wb_p(-3.5, top_y + 1.65, -0.95), radius=0.055)
    kit.strut("BenchLamp", "SteelDark", wb_p(-3.5, top_y + 1.65, -0.95), wb_p(-2.2, top_y + 1.95, -0.10), radius=0.045)
    kit.box("BenchLamp", "SteelDark", wb_p(-2.1, top_y + 1.85, -0.05), (1.30, 0.24, 0.44), bevel=0.025, yaw_deg=wb_yaw)
    kit.box("BenchBulb", "WarmBulb", wb_p(-2.1, top_y + 1.70, -0.05), (1.10, 0.08, 0.30), bevel=0.008, yaw_deg=wb_yaw)

    # Anti-fatigue floor mat + Industrial Stool at EXACT FLOOR_Y=0.60
    kit.box("BenchFloorMat", "Rubber", (8.8, FLOOR_Y + 0.03, -3.2), (2.6, 0.06, 6.2), bevel=0.02)
    sx, sz = 8.95, -3.2
    kit.cyl("Stool", "SteelDark", (sx, FLOOR_Y + 0.96, sz), 0.12, 1.80, axis=(0, 1, 0), segs=14)
    kit.cyl("Stool", "Rubber", (sx, FLOOR_Y + 1.96, sz), 0.66, 0.24, axis=(0, 1, 0), segs=22, bevel=0.035)
    kit.frame("Stool", "AlumBright", (sx, FLOOR_Y + 0.56, sz), "y", 0.08, circle(0.56, 24), circle(0.48, 24))
    for k in range(5):
        a = math.radians(72 * k)
        kit.strut("Stool", "SteelDark", (sx, FLOOR_Y + 0.32, sz), (sx + math.cos(a) * 0.78, FLOOR_Y + 0.07, sz + math.sin(a) * 0.78), radius=0.05)

    # 6. Bespoke CAD Order PC Desk (Back-Left x=-8.2, z=-9.6, facing +Z, feet grounded at EXACT FLOOR_Y=0.60)
    pc_x, pc_z = -8.2, -9.6
    dw, dd, dh = 6.2, 3.0, 2.75  # top = FLOOR_Y + 2.75 + 0.11 = 3.46
    dtop = dh + 0.11
    def pc_p(lx, ly, lz):
        return (pc_x + lx, FLOOR_Y + ly, pc_z + lz)

    for lx in (-dw * 0.45, dw * 0.45):
        for lz in (-dd * 0.41, dd * 0.41):
            kit.box("PCFeet", "Rubber", pc_p(lx, 0.05, lz), (0.30, 0.10, 0.30), bevel=0.015)
            kit.box("PCFrame", "SteelDark", pc_p(lx, 0.10 + (dh - 0.10) * 0.5, lz), (0.22, dh - 0.10, 0.22), bevel=0.015)
    kit.box("PCFrame", "SteelDark", pc_p(0.0, 1.4, -dd * 0.38), (dw * 0.88, 0.22, 0.14), bevel=0.015)
    kit.box("PCTop", "WoodBench", pc_p(0.0, dh, 0.0), (dw, 0.22, dd), bevel=0.03)
    kit.box("PCMat", "MatteBlack", pc_p(0.55, dtop + 0.02, 0.25), (3.2, 0.04, 1.55), bevel=0.01)

    # CAD Glass-Side PC Tower sitting flush on desk at pc_p(-2.05, dtop, -0.1)
    tx, ty, tz = pc_x - 2.05, FLOOR_Y + dtop, pc_z - 0.10
    kit.box("PCTower", "Rubber", (tx, ty + 0.04, tz), (0.90, 0.08, 1.75), bevel=0.015)
    kit.box("PCTower", "SteelDark", (tx, ty + 0.88, tz), (0.98, 1.62, 1.88), bevel=0.03)
    kit.vented_plate("PCTowerMesh", "Gunmetal", (tx, ty + 0.90, tz + 0.96), "z", 6, 10, 0.13)
    kit.box("PCTowerGlass", "ClearGlass", (tx + 0.51, ty + 0.92, tz), (0.04, 1.28, 1.45), bevel=0.005)
    kit.box("PCTowerInside", "GreenAcc", (tx + 0.36, ty + 0.92, tz - 0.15), (0.08, 1.05, 1.10), bevel=0.01)
    kit.box("PCTowerCooler", "Copper", (tx + 0.38, ty + 1.05, tz - 0.10), (0.22, 0.36, 0.36), bevel=0.015)
    kit.cyl("PCTowerLed", "LEDGreen", (tx + 0.30, ty + 1.68, tz + 0.95), 0.04, 0.05, axis=(0, 0, 1), segs=12)

    # Widescreen Monitor + Planar-UV OS Screen facing +Z + Mechanical Keyboard + Mouse + Mug
    kit.box("PCMonitorStand", "SteelDark", pc_p(0.55, dtop + 0.06, -0.78), (1.05, 0.12, 0.72), bevel=0.02)
    kit.box("PCMonitorStand", "SteelDark", pc_p(0.55, dtop + 0.55, -0.92), (0.22, 0.92, 0.18), bevel=0.015)
    kit.box("PCMonitor", "MatteBlack", pc_p(0.55, dtop + 1.35, -0.82), (2.85, 1.68, 0.16), bevel=0.03)
    kit.planar_panel("PCMonitorUI", "MonitorUITex", pc_p(0.55, dtop + 1.35, -0.72), "+z", 2.62, 1.46, thickness=0.04)
    kit.box("PCKeyboard", "MatteBlack", pc_p(0.35, dtop + 0.08, 0.42), (1.68, 0.10, 0.58), bevel=0.015)
    kit.box("PCMouse", "MatteBlack", pc_p(1.55, dtop + 0.08, 0.44), (0.28, 0.10, 0.44), bevel=0.02)
    kit.cyl("PCMug", "Ivory", pc_p(2.35, dtop + 0.21, 0.20), 0.19, 0.42, axis=(0, 1, 0), segs=16, bevel=0.02)

    # 7. Bespoke Open-Face Electrical Breaker Panel (Back Wall x=-1.4, y=5.5, z=WALL_B+0.25)
    bx, by, bz = -1.4, 5.5, WALL_B + 0.25
    kit.box("BreakerBox", "SteelDark", (bx, by, bz), (2.2, 3.0, 0.48), bevel=0.03)
    kit.frame("BreakerTrim", "AlumBright", (bx, by, bz + 0.26), "z", 0.08,
              chamfered_rect(2.1, 2.9, 0.04), chamfered_rect(1.82, 2.62, 0.03))
    kit.planar_panel("BreakerFace", "BreakerFace", (bx, by, bz + 0.25), "+z", 1.78, 2.58, thickness=0.04)
    for sw_i in range(5):
        kit.box("BreakerSwitches", "MatteBlack", (bx - 0.56 + sw_i * 0.28, by + 0.12, bz + 0.30), (0.14, 0.18, 0.10), bevel=0.01)
    kit.box("BreakerMain", "RedChest", (bx - 0.56, by + 0.12, bz + 0.32), (0.20, 0.24, 0.12), bevel=0.015)

    # 8. Bespoke Angle-Iron Storage Rack (Left Wall x=WALL_L+1.4=-12.2, z=+3.2, feet grounded at EXACT FLOOR_Y=0.60)
    rx, rz = WALL_L + 1.45, 3.2
    rw, rd = 2.6, 7.6  # width along Z = 7.6
    for dx in (-rw * 0.46, rw * 0.46):
        for dz in (-rd * 0.47, rd * 0.47):
            kit.box("RackFeet", "SteelDark", (rx + dx, FLOOR_Y + 0.03, rz + dz), (0.34, 0.06, 0.34), bevel=0.01)
            kit.box("RackFrame", "SteelDark", (rx + dx, FLOOR_Y + 3.40, rz + dz), (0.20, 6.80, 0.20), bevel=0.012)
    shelf_ys = (FLOOR_Y + 0.65, FLOOR_Y + 2.45, FLOOR_Y + 4.25, FLOOR_Y + 6.05)
    for sy in shelf_ys:
        kit.box("RackShelves", "GalvDuct", (rx, sy, rz), (rw, 0.16, rd), bevel=0.015)
    # Cargo boxes & lidded totes flush on shelf tops (shelf top = sy + 0.08)
    kit.box("RackBoxes", "CardboardTex", (rx, shelf_ys[0] + 0.08 + 0.68, rz - 1.8), (1.9, 1.36, 2.2), bevel=0.02)
    kit.box("RackTotesB", "ToteBlueTex", (rx, shelf_ys[0] + 0.08 + 0.55, rz + 1.6), (1.85, 1.10, 2.3), bevel=0.03)
    kit.box("RackTotesO", "ToteOliveTex", (rx, shelf_ys[1] + 0.08 + 0.55, rz - 1.6), (1.85, 1.10, 2.3), bevel=0.03)
    kit.box("RackBoxes", "CardboardTex", (rx, shelf_ys[1] + 0.08 + 0.65, rz + 1.8), (1.8, 1.30, 2.0), bevel=0.02)
    kit.box("RackTotesB", "ToteBlueTex", (rx, shelf_ys[2] + 0.08 + 0.55, rz), (1.9, 1.10, 2.5), bevel=0.03)
    kit.box("RackBoxes", "CardboardTex", (rx, shelf_ys[3] + 0.08 + 0.58, rz - 1.3), (1.8, 1.16, 2.4), bevel=0.02)

    # 9. Rolling Red Mechanics Tool Chest (Back-Right x=10.8, z=-9.6, wheels touching EXACT FLOOR_Y=0.60)
    cx_t, cz_t = 10.8, -9.6
    for dx in (-1.45, 1.45):
        for dz in (-0.75, 0.75):
            kit.cyl("ChestWheels", "Rubber", (cx_t + dx, FLOOR_Y + 0.22, cz_t + dz), 0.22, 0.18, axis=(1, 0, 0), segs=16, bevel=0.02)
            kit.box("ChestForks", "SteelDark", (cx_t + dx, FLOOR_Y + 0.34, cz_t + dz), (0.24, 0.24, 0.26), bevel=0.015)
    kit.box("ChestBody", "RedChest", (cx_t, FLOOR_Y + 2.00, cz_t), (3.8, 3.10, 2.15), bevel=0.04)
    kit.box("ChestTopMat", "Rubber", (cx_t, FLOOR_Y + 3.58, cz_t), (3.65, 0.08, 2.02), bevel=0.015)
    for idx in range(6):
        dy = FLOOR_Y + 0.80 + idx * 0.45
        kit.box("ChestDrawers", "RedChest", (cx_t, dy, cz_t + 1.09), (3.35, 0.36, 0.10), bevel=0.015)
        kit.box("ChestPulls", "AlumBright", (cx_t, dy + 0.06, cz_t + 1.16), (2.75, 0.07, 0.09), bevel=0.01)
    kit.strut("ChestHandle", "AlumBright", (cx_t - 2.12, FLOOR_Y + 3.25, cz_t - 0.65), (cx_t - 2.12, FLOOR_Y + 3.25, cz_t + 0.65), radius=0.06)
    for dz in (-0.65, 0.65):
        kit.strut("ChestHandle", "AlumBright", (cx_t - 1.90, FLOOR_Y + 3.25, cz_t + dz), (cx_t - 2.12, FLOOR_Y + 3.25, cz_t + dz), radius=0.05)

    # 10. Axial Exhaust Fan + Smooth Ducting + Extractor Hood Anchored to CEIL_Y = 10.80
    fx, fy, fz = 6.2, 8.5, WALL_B + 0.48
    kit.box("FanCabinet", "SteelDark", (fx, fy, fz - 0.35), (1.85, 1.85, 0.35), bevel=0.025)
    outer_sq = [(u / max(abs(u), abs(v)) * 0.90, v / max(abs(u), abs(v)) * 0.90) for u, v in circle(1, 32)]
    kit.frame("FanCabinet", "SteelDark", (fx, fy, fz + 0.10), "z", 0.58,
              outer_sq, circle(0.68, 32))
    kit.frame("FanCollar", "Gunmetal", (fx, fy, fz + 0.32), "z", 0.14, circle(0.72, 32), circle(0.62, 32))
    kit.rotor("FanRotor", "MatteBlack", (fx, fy, fz + 0.24), 0.58, "z", blades=7)
    for r in (0.16, 0.30, 0.44, 0.58):
        kit.frame("FanGuard", "Gunmetal", (fx, fy, fz + 0.41), "z", 0.025, circle(r + 0.012, 32), circle(r - 0.012, 32))
    kit.cyl("FanLed", "LEDGreen", (fx + 0.72, fy - 0.72, fz + 0.40), 0.05, 0.04, axis=(0, 0, 1), segs=12)

    # Swept Galvanized Duct with Smooth Elbow + Twin Ceiling Hanger Rods bolted into CEIL_Y = 10.80!
    kit.smooth_pipe("VentDuct", "GalvDuct", "Gunmetal", [
        (fx, fy + 0.88, fz),
        (fx, 9.55, fz),
        (fx, 9.55, -8.5),
        (11.1, 9.55, -3.2),
        (11.1, 7.65, -3.2),
    ], radius=0.40, bend_r=0.95, segs=20)
    # Flared Galvanized Extractor Hood + Carbon Filter over workbench
    kit.round_profile("VentHood", "GalvDuct", (11.1, 7.25, -3.2), "y", [
        (-0.42, 1.08), (-0.15, 0.96), (0.42, 0.42)
    ], segs=24)
    kit.box("HoodFilter", "MatteBlack", (11.1, 6.84, -3.2), (1.28, 0.05, 1.28), bevel=0.01)
    for hx, hz in ((6.2, -9.2), (8.6, -5.8), (11.1, -3.2)):
        kit.box("DuctCeilingAnchors", "SteelDark", (hx, CEIL_Y - 0.04, hz), (0.45, 0.08, 1.25), bevel=0.01)
        for side in (-0.48, 0.48):
            kit.cyl("DuctHangers", "AlumBright", (hx, (9.55 + CEIL_Y) * 0.5, hz + side), 0.035, CEIL_Y - 9.55, axis=(0, 1, 0), segs=10)
        kit.box("DuctSaddles", "Gunmetal", (hx, 9.10, hz), (0.14, 0.08, 1.05), bevel=0.01)

    # 11. 2 Suspended Industrial Fluorescent Fixtures (bolted to CEIL_Y=10.80) + Wall Fire Extinguisher
    for lfz in (-4.8, 3.8):
        kit.box("FixAnchors", "SteelDark", (0.0, CEIL_Y - 0.04, lfz), (6.2, 0.08, 0.42), bevel=0.01)
        for lx in (-2.5, 2.5):
            kit.cyl("FixRods", "SteelDark", (lx, 10.05, lfz), 0.045, 1.5, axis=(0, 1, 0), segs=10)
        kit.box("Fixtures", "SteelDark", (0.0, 9.35, lfz), (6.8, 0.24, 1.25), bevel=0.025)
        kit.cyl("FixTubes", "CoolBulb", (0.0, 9.18, lfz - 0.28), 0.08, 6.2, axis=(1, 0, 0), segs=14)
        kit.cyl("FixTubes", "CoolBulb", (0.0, 9.18, lfz + 0.28), 0.08, 6.2, axis=(1, 0, 0), segs=14)

    # Wall Fire Extinguisher near Right Front Door Pillar
    ex_x, ex_z = 8.8, WALL_F - 0.28
    kit.box("ExtBracket", "SteelDark", (ex_x, 3.5, WALL_F - 0.08), (0.35, 1.15, 0.14), bevel=0.015)
    kit.round_profile("ExtTank", "RedChest", (ex_x, 2.75, ex_z), "y", [
        (0.0, 0.24), (0.06, 0.28), (1.15, 0.28), (1.28, 0.20), (1.35, 0.10), (1.42, 0.10)
    ], segs=24)
    kit.cyl("ExtValve", "AlumBright", (ex_x, 4.25, ex_z), 0.10, 0.16, axis=(0, 1, 0), segs=16)
    kit.smooth_pipe("ExtHose", "Rubber", None, [
        (ex_x - 0.08, 4.28, ex_z), (ex_x - 0.34, 4.20, ex_z), (ex_x - 0.36, 3.40, ex_z - 0.05)
    ], radius=0.042, bend_r=0.14, segs=10)

    # 12. CAD+PBR Spare Tire on Stamped Steel Rim (front-left wall, grounded at EXACT FLOOR_Y=0.60)
    tr_x, tr_y, tr_z = WALL_L + 0.55, FLOOR_Y + 1.12, 8.8
    kit.frame("SpareTire", "Rubber", (tr_x, tr_y, tr_z), "x", 0.76, circle(1.12, 32), circle(0.62, 32))
    kit.cyl("SpareRim", "RustBlue", (tr_x, tr_y, tr_z), 0.63, 0.42, axis=(1, 0, 0), segs=24, bevel=0.04)
    kit.cyl("SpareHub", "CastIron", (tr_x + 0.16, tr_y, tr_z), 0.16, 0.24, axis=(1, 0, 0), segs=16, bevel=0.02)
    for k in range(5):
        ang = math.tau * k / 5.0
        kit.cyl("SpareLugs", "AlumBright", (tr_x + 0.22, tr_y + math.sin(ang) * 0.30, tr_z + math.cos(ang) * 0.30),
                0.042, 0.09, axis=(1, 0, 0), segs=8)

    # 13. Galvanized Workshop Waste Bin beside workbench (grounded at EXACT FLOOR_Y=0.60)
    wb_x_bin, wb_z_bin = 12.2, 2.6
    kit.round_profile("WasteBin", "GalvDuct", (wb_x_bin, FLOOR_Y, wb_z_bin), "y", [
        (0.00, 0.54), (1.58, 0.68), (1.66, 0.70)
    ], segs=24)
    kit.frame("WasteBinRim", "AlumBright", (wb_x_bin, FLOOR_Y + 1.66, wb_z_bin), "y", 0.08, circle(0.73, 24), circle(0.64, 24))
    kit.cyl("WasteBinInner", "MatteBlack", (wb_x_bin, FLOOR_Y + 1.56, wb_z_bin), 0.63, 0.12, axis=(0, 1, 0), segs=20)

    # 14. Weathered Slate-Blue Steel Cantilever Toolbox (front-right floor, grounded at EXACT FLOOR_Y=0.60)
    tb_x, tb_z = 11.6, 5.2
    kit.box("ToolBox", "RustBlue", (tb_x, FLOOR_Y + 0.28, tb_z), (1.88, 0.56, 0.96), bevel=0.025)
    for lz_off in (-0.24, 0.24):
        kit.box("ToolBox", "RustBlue", (tb_x, FLOOR_Y + 0.68, tb_z + lz_off), (1.84, 0.24, 0.45), bevel=0.02)
        kit.strut("ToolBoxHandles", "AlumBright", (tb_x - 0.62, FLOOR_Y + 0.90, tb_z + lz_off),
                  (tb_x + 0.62, FLOOR_Y + 0.90, tb_z + lz_off), radius=0.032)
        for lx_off in (-0.56, 0.56):
            kit.strut("ToolBoxHandles", "AlumBright", (tb_x + lx_off, FLOOR_Y + 0.78, tb_z + lz_off),
                      (tb_x + lx_off, FLOOR_Y + 0.90, tb_z + lz_off), radius=0.028)
    for cx_off in (-0.55, 0.55):
        kit.box("ToolBoxClasps", "AlumBright", (tb_x + cx_off, FLOOR_Y + 0.50, tb_z - 0.50), (0.16, 0.22, 0.06), bevel=0.008)

    meta = {
        "worldCenterXZ": [cx, cz], "width": w, "height": h, "depth": d,
        "orientCheck": {"meshA": "G1_ChestBody_RedChest", "meshB": "G1_PCTop_WoodBench"},
        "shell": {
            "floorCol": [74, 77, 82], "floorMat": "Concrete", "floorVariant": "TF_GSK_ConcreteFloor",
            "wallCol": [118, 122, 126], "wallMat": "Concrete", "wallVariant": "TF_GSK_ConcreteWall",
            "ceilCol": [82, 86, 90], "ceilMat": "Concrete", "ceilVariant": "TF_GSK_ConcreteCeiling",
            "roofCol": [50, 54, 58], "roofMat": "Metal",
            "dadoCol": [84, 88, 92], "dadoH": 3.0, "doorW": 13.6, "doorH": 8.2,
        },
        "lights": [
            {"type": "Point", "pos": [0.0, 8.6, 0.0], "b": 0.40, "r": 26, "col": [210, 226, 244]},
            {"type": "Spot", "pos": [-5.2, 9.0, -0.5], "b": 1.35, "r": 22, "ang": 106, "col": [214, 232, 250]},
            {"type": "Spot", "pos": [5.2, 9.0, -0.5], "b": 1.35, "r": 22, "ang": 106, "col": [214, 232, 250]},
            {"type": "Spot", "pos": [10.4, 5.6, -3.2], "b": 1.60, "r": 12, "ang": 92, "col": [255, 226, 186]},
        ],
        "signs": [
            {"kind": "Facade", "y": 9.8, "tag": "ТИР 1 · СТАРТ", "title": "БЕТОННЫЙ БОКС В ГСК", "sub": "28×24 · до 8 кВт · базовая аренда"},
            {"kind": "Wall", "pos": [2.2, 5.8, WALL_B + 0.08], "size": [3.8, 2.3, 0.08], "face": "Back", "bg": [26, 30, 34], "col": [220, 224, 228],
             "title": "ПАМЯТКА ГСК", "body": "1. Мультиметр [2]: проверка КЗ\n2. Полярность [R]: + к метке\n3. Пайка [3+4]: окно смачивания"},
        ],
        "markers": {
            "SpawnAnchor": [0.0, 0.6, 8.5],
            "WorkbenchAnchor": [10.2, 0.6, -3.2],
            "OrderPCAnchor": [-8.2, 0.6, -9.6],
            "ToolCartAnchor": [10.8, 0.6, -9.6],
            "BreakerAnchor": [-1.4, 5.5, -11.2],
            "StorageAnchor": [-12.15, 0.6, 3.2],
            "MenuCamPos": [-9.5, 6.4, 9.2],
            "MenuCamFocus": [5.5, 3.4, -4.5],
        },
    }
    return export_hq_garage(kit, "Tier1_ConcreteGSK_HQ", meta)


if __name__ == "__main__":
    build_g1_concrete_gsk()
