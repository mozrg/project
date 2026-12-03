"""Author the 3 Tier 1 (Small) unique garages in Blender 5.3 and export .blend/.glb + manifests."""

import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from garage_kit import (
    GarageKit,
    build_breaker_box,
    build_custom_pc,
    build_custom_workbench,
    build_storage_rack,
    build_tool_chest,
    export_garage,
)


def build_g1_concrete_gsk():
    cx, cz, w, h, d = 70.0, 0.0, 26.0, 10.8, 22.0
    hw, hd = w * 0.5, d * 0.5
    kit = GarageKit("G1")

    # Structural concrete ceiling ribs & vertical wall pilasters + dado curb
    for x in (-9.0, -3.0, 3.0, 9.0):
        kit.box("CeilRibs", "RawConcrete", (x, h - 0.85, 0.0), (0.45, 0.55, d - 1.0), bevel=0.02)
    for z in (-5.5, 5.5):
        kit.box("Pilasters", "DampConcrete", (-hw + 0.55, (h - 0.6) * 0.5 + 0.6, z), (0.45, h - 1.0, 0.7), bevel=0.02)
        kit.box("Pilasters", "DampConcrete", (hw - 0.55, (h - 0.6) * 0.5 + 0.6, z), (0.45, h - 1.0, 0.7), bevel=0.02)

    # Damp floor stain & rubber mat under workbench (anchor at Y=0.60!)
    kit.box("FloorPatch", "DampConcrete", (-2.2, 0.62, 2.5), (3.8, 0.04, 2.6), bevel=0.01)
    kit.box("BenchFloorMat", "Rubber", (6.2, 0.625, -4.0), (2.4, 0.05, 5.2), bevel=0.01)

    # Heavy rusted double-leaf hinged iron gates (open inward/outward with angle-iron frame & hinges)
    kit.box("GateFrame", "RustIron", (-6.65, 4.4, hd - 0.1), (0.35, 7.6, 0.9), bevel=0.02)
    kit.box("GateFrame", "RustIron", (6.65, 4.4, hd - 0.1), (0.35, 7.6, 0.9), bevel=0.02)
    # Left leaf swung open 78 deg outward; right leaf ajar 24 deg outward
    for piv_x, ang, fin in ((-6.45, -78, "PeelingBlue"), (6.45, 160, "RustIron")):
        rad = math.radians(ang)
        lx = piv_x + math.cos(rad) * 3.1
        lz = (hd + 0.2) - math.sin(rad) * 3.1
        kit.box("GateLeaves", fin, (lx, 4.4, lz), (6.2, 7.5, 0.24), bevel=0.02, yaw_deg=ang)
        kit.box("GateBraces", "RustIron", (lx, 2.2, lz), (5.8, 0.35, 0.30), bevel=0.015, yaw_deg=ang)
        kit.box("GateBraces", "RustIron", (lx, 6.4, lz), (5.8, 0.35, 0.30), bevel=0.015, yaw_deg=ang)

    # FLOORPLAN A (Concrete GSK): Workbench on RIGHT wall facing -X; PC in BACK-LEFT; Rack on LEFT
    build_custom_workbench(kit, "Workbench", (8.8, 0.0, -4.0), yaw_deg=-90, style="welded")
    build_custom_pc(kit, "PCDesk", (-7.6, 0.0, -7.8), yaw_deg=0, style="old")
    build_tool_chest(kit, "ToolChest", (8.8, 0.0, -9.2), yaw_deg=-90, chest_fin="RedTool")
    build_storage_rack(kit, "StorageRack", (-10.8, 0.0, 1.5), yaw_deg=180, width=6.0, height=6.2, tiers=3, style="metal")
    build_breaker_box(kit, "Breaker", (-1.5, 4.6, -hd + 0.65), yaw_deg=0, big=False)

    # Unique Ventilation: Corrugated Flex Exhaust Hose curving from right workbench wall up to rear-wall round fan
    kit.box("VentHousing", "GraphiteSteel", (6.2, 8.2, -hd + 0.65), (2.1, 2.1, 0.55), bevel=0.03)
    kit.cyl("VentFan", "GalvZinc", (6.2, 8.2, -hd + 0.92), 0.78, 0.16, axis=(0, 0, 1), segs=18)
    kit.pipe_elbow_duct("VentFlex", "GalvZinc", "Gunmetal", [
        (8.8, 5.4, -4.2), (8.8, 7.4, -4.2), (8.5, 8.2, -6.5), (6.2, 8.2, -hd + 0.95)
    ], radius=0.38, segs=14, flange_every=True)

    # Cast-iron wall radiator & vertical water riser pipe (back wall + left corner)
    for rx in range(7):
        kit.box("Radiator", "RustIron", (-10.8 + rx * 0.32, 1.85, -hd + 0.75), (0.20, 1.55, 0.42), bevel=0.02)
    kit.cyl("WaterPipe", "RustIron", (-hw + 0.8, 5.6, -hd + 0.8), 0.22, 9.8, axis=(0, 1, 0), segs=12)

    # Workshop clutter: wooden pallet, cardboard boxes, spare tire & red metal jerrycan in front-left
    kit.box("Pallet", "WarmTimber", (-9.6, 0.74, 7.2), (3.4, 0.28, 2.8), bevel=0.015)
    kit.box("PalletBox", "Cardboard", (-9.8, 1.48, 7.2), (2.0, 1.2, 1.8), bevel=0.02, yaw_deg=12)
    kit.cyl("SpareTire", "Rubber", (-6.8, 1.15, 8.4), 0.95, 0.65, axis=(1, 0.35, 0), segs=18, bevel=0.04)
    kit.box("Jerrycan", "RedTool", (-11.2, 1.35, 5.2), (0.65, 1.5, 0.95), bevel=0.03)

    # 2 Cold Industrial Fluorescent Batten Fixtures
    for fx in (-4.8, 4.8):
        kit.cyl("LightRods", "Gunmetal", (fx, h - 1.1, 0.0), 0.08, 1.1, axis=(0, 1, 0), segs=10)
        kit.box("Fixtures", "Gunmetal", (fx, h - 1.7, 0.0), (1.1, 0.24, 6.2), bevel=0.02)
        kit.box("FixtureBulbs", "CoolBulb", (fx, h - 1.84, 0.0), (0.75, 0.06, 5.6), bevel=0.005)

    meta = {
        "worldCenterXZ": [cx, cz], "width": w, "height": h, "depth": d,
        "orientCheck": {"meshA": "G1_ToolChest_RedTool", "meshB": "G1_PCDesk_WarmTimber"},
        "shell": {
            "floorCol": [66, 69, 73], "floorMat": "Concrete",
            "wallCol": [104, 108, 112], "wallMat": "Concrete",
            "ceilCol": [74, 78, 82], "ceilMat": "Concrete",
            "roofCol": [50, 54, 58], "roofMat": "Metal",
            "dadoCol": [78, 82, 86], "dadoH": 3.0,
            "doorW": 13.0, "doorH": 8.0,
        },
        "lights": [
            {"type": "Point", "pos": [0.0, 7.8, 0.0], "b": 0.42, "r": 24, "col": [205, 224, 244]},
            {"type": "Spot", "pos": [-4.8, h - 2.0, 0.0], "b": 1.45, "r": 20, "ang": 105, "col": [205, 226, 248]},
            {"type": "Spot", "pos": [4.8, h - 2.0, 0.0], "b": 1.45, "r": 20, "ang": 105, "col": [205, 226, 248]},
            {"type": "Spot", "pos": [8.0, 5.4, -4.0], "b": 1.70, "r": 12, "ang": 95, "col": [255, 226, 186]},
        ],
        "signs": [
            {"kind": "Facade", "y": 9.4, "tag": "ТИР 1 · СТАРТ", "title": "БЕТОННЫЙ БОКС В ГСК", "sub": "26×22 · до 8 кВт · базовая аренда"},
            {"kind": "Wall", "pos": [2.2, 6.2, -hd + 0.48], "size": [3.8, 2.3, 0.08], "face": "Back", "bg": [28, 32, 36], "col": [220, 224, 228],
             "title": "ПАМЯТКА ГСК", "body": "1. Мультиметр [2]: проверка КЗ\n2. Полярность [R]: + к метке\n3. Пайка [3+4]: окно смачивания"},
        ],
        "markers": {
            "SpawnAnchor": [0, 0.6, 7.5], "WorkbenchAnchor": [8.8, 0.6, -4.0],
            "OrderPCAnchor": [-7.6, 0.6, -7.8], "ToolCartAnchor": [8.8, 0.6, -9.2],
            "BreakerAnchor": [-1.5, 4.6, -hd + 1.0], "StorageAnchor": [-10.8, 0.6, 1.5],
            "MenuCamPos": [-8.5, 6.4, 8.2], "MenuCamFocus": [4.0, 3.4, -4.5],
        },
    }
    return export_garage(kit, "Tier1_ConcreteGSK", meta)


def build_g2_brick():
    cx, cz, w, h, d = 135.0, 0.0, 28.0, 11.8, 22.0
    hw, hd = w * 0.5, d * 0.5
    kit = GarageKit("G2")

    # Timber wainscoting, corner brick pilasters & exposed pitched/rafter wooden ceiling structure
    for px in (-hw + 0.65, hw - 0.65):
        for pz in (-5.0, 5.0):
            kit.box("BrickPilasters", "RedBrick", (px, h * 0.5, pz), (0.65, h - 1.0, 0.9), bevel=0.02)
    for x in (-10.0, -5.0, 0.0, 5.0, 10.0):
        kit.box("TimberRafters", "DarkOak", (x, h - 1.0, 0.0), (0.42, 0.72, d - 1.0), bevel=0.02)
    kit.box("RidgeBeam", "DarkOak", (0.0, h - 0.8, 0.0), (w - 1.2, 0.75, 0.65), bevel=0.02)

    # Woven workshop rug under back workbench (starts at Y=0.60)
    kit.box("WoolRug", "BurgundyRug", (-1.5, 0.625, -4.6), (6.2, 0.05, 2.8), bevel=0.01)

    # Olive-green wooden-braced double gates swung wide open
    for piv_x, ang in ((-6.5, -80), (6.5, 102)):
        rad = math.radians(ang)
        lx = piv_x + math.cos(rad) * 3.1
        lz = (hd + 0.2) - math.sin(rad) * 3.1
        kit.box("OliveGates", "EnamelGreen", (lx, 4.4, lz), (6.2, 7.6, 0.25), bevel=0.02, yaw_deg=ang)
        kit.box("GateTimber", "WarmTimber", (lx, 2.6, lz), (5.8, 0.35, 0.32), bevel=0.015, yaw_deg=ang)
        kit.box("GateWindow", "FrostedGlass", (lx, 6.4, lz), (4.6, 1.1, 0.28), bevel=0.01, yaw_deg=ang)

    # Recessed barred window high on Back Wall over the workbench
    kit.box("BackWindowFrame", "DarkOak", (-1.5, 7.2, -hd + 0.55), (5.2, 2.2, 0.32), bevel=0.02)
    kit.box("BackWindowGlass", "WarmGlass", (-1.5, 7.2, -hd + 0.48), (4.6, 1.7, 0.12), bevel=0.01)
    for bx in (-3.0, -1.5, 0.0):
        kit.cyl("WindowBars", "MatteBlack", (bx, 7.2, -hd + 0.68), 0.06, 1.9, axis=(0, 1, 0), segs=10)

    # FLOORPLAN B (Old School Brick): Heavy wood bench at BACK wall; PC on RIGHT wall; 3-tier Wood Shelves on LEFT!
    build_custom_workbench(kit, "Workbench", (-1.5, 0.0, -8.2), yaw_deg=0, style="timber")
    build_custom_pc(kit, "PCDesk", (10.2, 0.0, -1.8), yaw_deg=-90, style="old")
    build_tool_chest(kit, "ToolChest", (6.2, 0.0, -8.8), yaw_deg=0, chest_fin="EnamelGreen")
    build_storage_rack(kit, "RadioShelves", (-11.6, 0.0, 1.5), yaw_deg=180, width=7.2, height=6.6, tiers=4, style="wood")
    build_breaker_box(kit, "Breaker", (10.5, 4.8, -hd + 0.65), yaw_deg=0, big=False)

    # Unique Ventilation: Enamel Conical Canopy Hood + Vertical Tin Chimney Pipe through Wooden Roof!
    kit.cyl("CanopyRim", "EnamelGreen", (-1.5, 6.8, -8.0), 1.45, 0.22, axis=(0, 1, 0), segs=24, bevel=0.02)
    kit.cyl("CanopyCone", "EnamelGreen", (-1.5, 7.45, -8.0), 1.42, 1.15, axis=(0, 1, 0), segs=24, radius2=0.44)
    kit.cyl("ChimneyFlue", "GalvZinc", (-1.5, 9.5, -8.0), 0.42, 3.2, axis=(0, 1, 0), segs=18)
    kit.cyl("ChimneyCollar", "MatteBlack", (-1.5, h - 0.72, -8.0), 0.56, 0.22, axis=(0, 1, 0), segs=18)

    # 3 Retro Schematic Poster Boards on Back-Right / Side walls
    for idx, px in enumerate((-8.8, 8.8)):
        kit.box("PosterBoard", "PaperCream", (px, 6.0, -hd + 0.52), (3.6, 2.4, 0.10), bevel=0.015)
        kit.box("PosterFrame", "DarkOak", (px, 6.0, -hd + 0.48), (3.85, 2.65, 0.08), bevel=0.015)

    # Wooden Crate + Workbench Floor Cushion
    kit.box("WoodCrate", "WarmTimber", (-10.8, 1.2, 7.8), (2.4, 1.2, 2.0), bevel=0.02, yaw_deg=8)

    # 3 Green-Enamel Industrial Dome Pendants (Warm Tungsten)
    for pos in ((-6.0, h - 2.9, -2.5), (1.8, h - 2.9, -2.5), (4.5, h - 2.9, 4.5)):
        kit.cyl("LampCords", "MatteBlack", (pos[0], pos[1] + 1.3, pos[2]), 0.06, 2.4, axis=(0, 1, 0), segs=10)
        kit.cyl("EnamelDomes", "EnamelGreen", pos, 1.15, 0.65, axis=(0, 1, 0), segs=20, radius2=0.35, bevel=0.02)
        kit.cyl("FixtureBulbs", "WarmBulb", (pos[0], pos[1] - 0.25, pos[2]), 0.32, 0.14, axis=(0, 1, 0), segs=14)

    meta = {
        "worldCenterXZ": [cx, cz], "width": w, "height": h, "depth": d,
        "orientCheck": {"meshA": "G2_PCDesk_WarmTimber", "meshB": "G2_RadioShelves_WarmTimber"},
        "shell": {
            "floorCol": [88, 80, 72], "floorMat": "Concrete",
            "wallCol": [146, 76, 58], "wallMat": "Brick",
            "ceilCol": [96, 68, 48], "ceilMat": "WoodPlanks",
            "roofCol": [72, 50, 42], "roofMat": "Slate",
            "dadoCol": [104, 70, 46], "dadoMat": "WoodPlanks", "dadoH": 3.2,
            "doorW": 13.0, "doorH": 8.0,
        },
        "lights": [
            {"type": "Point", "pos": [0.0, 8.2, 0.0], "b": 0.44, "r": 24, "col": [255, 212, 162]},
            {"type": "Spot", "pos": [-6.0, h - 3.3, -2.5], "b": 1.45, "r": 20, "ang": 108, "col": [255, 210, 154]},
            {"type": "Spot", "pos": [1.8, h - 3.3, -2.5], "b": 1.45, "r": 20, "ang": 108, "col": [255, 210, 154]},
            {"type": "Spot", "pos": [4.5, h - 3.3, 4.5], "b": 1.40, "r": 20, "ang": 108, "col": [255, 210, 154]},
            {"type": "Spot", "pos": [-1.5, 5.6, -7.2], "b": 1.65, "r": 12, "ang": 95, "col": [255, 218, 168]},
        ],
        "signs": [
            {"kind": "Facade", "y": 9.8, "tag": "ТИР 1 · СТАБИЛЬНОСТЬ", "title": "КИРПИЧНЫЙ ГАРАЖ «СТАРОЙ ШКОЛЫ»", "sub": "28×22 · тёплый свет · аренда ×0.5 рост"},
            {"kind": "Wall", "pos": [-8.8, 6.0, -hd + 0.59], "size": [3.5, 2.2, 0.04], "face": "Back", "bg": [224, 214, 184], "col": [48, 36, 28],
             "title": "СХЕМА БП 12В / 5А", "body": "LM317 + 2N3055\nТрансформатор ТПП-288\nПульсации < 15 мВ"},
            {"kind": "Wall", "pos": [8.8, 6.0, -hd + 0.59], "size": [3.5, 2.2, 0.04], "face": "Back", "bg": [224, 214, 184], "col": [48, 36, 28],
             "title": "ЦОКОЛЁВКА MOSFET", "body": "Pin 1: GATE\nPin 2: DRAIN\nPin 3: SOURCE · <28 mOhm"},
        ],
        "markers": {
            "SpawnAnchor": [0, 0.6, 7.5], "WorkbenchAnchor": [-1.5, 0.6, -8.2],
            "OrderPCAnchor": [10.2, 0.6, -1.8], "ToolCartAnchor": [6.2, 0.6, -8.8],
            "BreakerAnchor": [10.5, 4.8, -hd + 1.0], "StorageAnchor": [-11.6, 0.6, 1.5],
            "MenuCamPos": [8.8, 6.8, 8.2], "MenuCamFocus": [-3.5, 3.6, -5.0],
        },
    }
    return export_garage(kit, "Tier1_OldSchoolBrick", meta)


def build_g3_modular_osb():
    cx, cz, w, h, d = 200.0, 0.0, 28.0, 11.2, 22.0
    hw, hd = w * 0.5, d * 0.5
    kit = GarageKit("G3")

    # Upper White Insulated Sandwich Band + Matte Graphite Aluminum H-profiles framing OSB walls
    kit.box("SandwichBand", "WhiteSandwich", (0.0, h - 1.9, -hd + 0.48), (w - 0.9, 2.4, 0.14), bevel=0.01)
    kit.box("SandwichBand", "WhiteSandwich", (-hw + 0.48, h - 1.9, 0.0), (0.14, 2.4, d - 0.9), bevel=0.01)
    kit.box("SandwichBand", "WhiteSandwich", (hw - 0.48, h - 1.9, 0.0), (0.14, 2.4, d - 0.9), bevel=0.01)
    for x in (-9.0, -4.5, 0.0, 4.5, 9.0):
        kit.box("HProfiles", "GraphiteSteel", (x, h * 0.5, -hd + 0.54), (0.14, h - 0.9, 0.10), bevel=0.01)
        kit.box("CeilTGrid", "AlumFrame", (x, h - 0.65, 0.0), (0.14, 0.08, d - 1.0), bevel=0.008)
    for z in (-6.5, 0.0, 6.5):
        kit.box("HProfiles", "GraphiteSteel", (-hw + 0.54, h * 0.5, z), (0.10, h - 0.9, 0.14), bevel=0.01)
        kit.box("HProfiles", "GraphiteSteel", (hw - 0.54, h * 0.5, z), (0.10, h - 0.9, 0.14), bevel=0.01)

    # Bench Anti-static floor mat (Y=0.60 anchor)
    kit.box("ESDMat", "LabBlue", (-6.8, 0.625, -2.0), (2.4, 0.05, 5.4), bevel=0.01)

    # Raised White Insulated Sandwich Sectional Gate + Guide Tracks + Overhead Opener Motor
    for sx in (-7.1, 7.1):
        kit.box("DoorTracks", "AlumFrame", (sx, 4.5, hd - 0.35), (0.18, 8.0, 0.22), bevel=0.01)
        kit.box("DoorTracks", "AlumFrame", (sx, 8.7, hd - 3.8), (0.18, 0.18, 7.2), bevel=0.01)
    kit.box("SectionalGate", "WhiteSandwich", (0.0, 7.55, hd - 0.15), (14.0, 1.35, 0.24), bevel=0.02)
    for wx in (-3.6, 0.0, 3.6):
        kit.box("GateVisionGlass", "ClearGlass", (wx, 7.55, hd - 0.15), (2.2, 0.68, 0.28), bevel=0.01)
    kit.box("SectionalGate", "WhiteSandwich", (0.0, 8.85, hd - 3.6), (14.0, 0.20, 6.2), bevel=0.02)
    kit.box("GateMotor", "GraphiteSteel", (0.0, 9.25, hd - 7.1), (0.8, 0.45, 1.2), bevel=0.02)

    # FLOORPLAN C (Modular OSB): Modular Bench on LEFT wall facing +X; Corner PC in BACK-RIGHT; Rack in FRONT-RIGHT!
    build_custom_workbench(kit, "Workbench", (-10.2, 0.0, -2.0), yaw_deg=90, style="modular")
    build_custom_pc(kit, "PCDesk", (8.2, 0.0, -7.8), yaw_deg=0, style="modular")
    build_tool_chest(kit, "ToolChest", (-10.4, 0.0, 5.4), yaw_deg=90, chest_fin="GraphiteSteel")
    build_storage_rack(kit, "BinRack", (11.5, 0.0, 2.2), yaw_deg=0, width=5.6, height=6.0, tiers=3, style="lab")

    # Upgraded Electrical Wall (+2 kW feature) on Back Wall + Neat White PVC Trunking!
    build_breaker_box(kit, "MainBreaker", (-5.5, 4.8, -hd + 0.65), yaw_deg=0, big=False)
    build_breaker_box(kit, "SurgeAux", (-8.5, 4.8, -hd + 0.65), yaw_deg=0, big=False)
    kit.box("MeterBox", "WhiteSandwich", (-2.6, 4.8, -hd + 0.62), (1.9, 2.2, 0.35), bevel=0.02)
    kit.box("PVCTrunking", "WhiteSandwich", (-4.8, 3.2, -hd + 0.52), (14.0, 0.24, 0.14), bevel=0.01)
    kit.box("PVCTrunking", "WhiteSandwich", (-hw + 0.52, 3.2, -5.2), (0.14, 0.24, 11.2), bevel=0.01)

    # Unique Ventilation: Wall-mounted Mini-Split AC Unit + Desk Articulated Fume Snorkel Arm (NO ducts!)
    kit.box("MiniSplit", "WhiteSandwich", (1.2, 8.1, -hd + 0.85), (4.6, 1.25, 0.95), bevel=0.04)
    kit.box("MiniSplitVane", "GraphiteSteel", (1.2, 7.55, -hd + 1.22), (4.1, 0.14, 0.22), bevel=0.01)
    # Articulated snorkel extractor arm above left workbench
    kit.pipe_elbow_duct("SnorkelArm", "GraphiteSteel", "AlumFrame", [
        (-10.8, 3.8, -4.5), (-10.8, 5.6, -4.5), (-9.2, 5.9, -3.5), (-8.4, 4.9, -2.5)
    ], radius=0.20, segs=12, flange_every=False)
    kit.cyl("SnorkelBell", "AlumFrame", (-8.3, 4.65, -2.35), 0.42, 0.45, axis=(0.4, 0.8, 0.4), segs=16, radius2=0.20)

    # 4 Flush Neutral LED Ceiling Panels
    for bx in (-6.0, 6.0):
        for bz in (-4.0, 4.0):
            kit.box("Fixtures", "AlumFrame", (bx, h - 0.68, bz), (4.0, 0.14, 2.0), bevel=0.015)
            kit.box("FixtureBulbs", "NeutralBulb", (bx, h - 0.76, bz), (3.5, 0.06, 1.6), bevel=0.005)

    meta = {
        "worldCenterXZ": [cx, cz], "width": w, "height": h, "depth": d,
        "orientCheck": {"meshA": "G3_Workbench_LabBlue", "meshB": "G3_PCDesk_WhiteSandwich"},
        "shell": {
            "floorCol": [98, 104, 110], "floorMat": "SmoothPlastic",
            "wallCol": [192, 156, 102], "wallMat": "Wood",
            "ceilCol": [184, 188, 194], "ceilMat": "SmoothPlastic",
            "roofCol": [64, 68, 74], "roofMat": "Metal",
            "doorW": 14.0, "doorH": 8.0,
        },
        "lights": [
            {"type": "Point", "pos": [0.0, 8.0, 0.0], "b": 0.40, "r": 24, "col": [232, 238, 246]},
            {"type": "Spot", "pos": [-6.0, h - 1.0, -4.0], "b": 0.95, "r": 20, "ang": 105, "col": [236, 242, 250]},
            {"type": "Spot", "pos": [6.0, h - 1.0, -4.0], "b": 0.95, "r": 20, "ang": 105, "col": [236, 242, 250]},
            {"type": "Spot", "pos": [-6.0, h - 1.0, 4.0], "b": 0.95, "r": 20, "ang": 105, "col": [236, 242, 250]},
            {"type": "Spot", "pos": [6.0, h - 1.0, 4.0], "b": 0.95, "r": 20, "ang": 105, "col": [236, 242, 250]},
            {"type": "Spot", "pos": [-8.8, 5.5, -2.0], "b": 1.60, "r": 11, "ang": 95, "col": [244, 246, 252]},
        ],
        "signs": [
            {"kind": "Facade", "y": 9.4, "tag": "ТИР 1 · ЭЛЕКТРИКА+", "title": "УТЕПЛЁННЫЙ МОДУЛЬНЫЙ БОКС", "sub": "28×22 · OSB + LED · +2 кВт со старта"},
            {"kind": "Wall", "pos": [-2.6, 4.8, -hd + 0.82], "size": [1.75, 2.0, 0.04], "face": "Back", "bg": [224, 228, 232], "col": [32, 42, 54],
             "title": "АВР +2 кВт", "body": "6.0 кВт · 230В\nСТАБИЛИЗАТОР OK"},
        ],
        "markers": {
            "SpawnAnchor": [0, 0.6, 7.5], "WorkbenchAnchor": [-10.2, 0.6, -2.0],
            "OrderPCAnchor": [8.2, 0.6, -7.8], "ToolCartAnchor": [-10.4, 0.6, 5.4],
            "BreakerAnchor": [-5.5, 4.8, -hd + 1.0], "StorageAnchor": [11.5, 0.6, 2.2],
            "MenuCamPos": [8.8, 6.6, 8.2], "MenuCamFocus": [-4.5, 3.4, -3.5],
        },
    }
    return export_garage(kit, "Tier1_ModularOSB", meta)


if __name__ == "__main__":
    build_g1_concrete_gsk()
    build_g2_brick()
    build_g3_modular_osb()
