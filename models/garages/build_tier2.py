"""Author the 3 Tier 2 (Medium) unique garages in Blender 5.3 and export .blend/.glb + manifests."""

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


def build_g4_industrial_autobox():
    cx, cz, w, h, d = 70.0, -65.0, 40.0, 14.2, 32.0
    hw, hd = w * 0.5, d * 0.5
    kit = GarageKit("G4")

    # Steel I-Columns & Bar-Joist Roof Trusses + Hazard Safety Stripes & Floor Drain Grate
    for z in (-10.0, 0.0, 10.0):
        kit.box("SteelCols", "GraphiteSteel", (-hw + 0.65, h * 0.5, z), (0.65, h - 0.6, 0.65), bevel=0.02)
        kit.box("SteelCols", "GraphiteSteel", (hw - 0.65, h * 0.5, z), (0.65, h - 0.6, 0.65), bevel=0.02)
        kit.box("RoofTruss", "GraphiteSteel", (0.0, h - 1.5, z), (w - 1.4, 0.45, 0.42), bevel=0.02)
        kit.box("RoofTruss", "GraphiteSteel", (0.0, h - 0.65, z), (w - 1.4, 0.35, 0.35), bevel=0.02)
        for tx in (-14.0, -7.0, 0.0, 7.0, 14.0):
            kit.box("RoofTruss", "Gunmetal", (tx, h - 1.05, z), (0.18, 0.85, 0.24), bevel=0.01)

    kit.box("HazardStripe", "HazardYellow", (0.0, 4.45, -hd + 0.50), (w - 1.2, 0.24, 0.08), bevel=0.005)
    kit.box("HazardStripe", "HazardYellow", (-hw + 0.50, 4.45, 0.0), (0.08, 0.24, d - 1.2), bevel=0.005)
    kit.box("HazardStripe", "HazardYellow", (hw - 0.50, 4.45, 0.0), (0.08, 0.24, d - 1.2), bevel=0.005)
    kit.box("BayLines", "HazardYellow", (-8.5, 0.618, 2.0), (0.26, 0.03, d - 8.0), bevel=0.005)
    kit.box("BayLines", "HazardYellow", (9.5, 0.618, 2.0), (0.26, 0.03, d - 8.0), bevel=0.005)
    kit.box("DrainGrate", "Gunmetal", (0.5, 0.62, 3.0), (2.2, 0.04, 14.0), bevel=0.01)

    # Raised Wide Ribbed Sectional Gate + Yellow Crash Bollards + Side Steel Ped Door
    kit.box("RaisedGate", "Gunmetal", (0.0, 8.6, hd - 0.15), (20.0, 1.4, 0.25), bevel=0.02)
    for wx in (-6.0, -2.0, 2.0, 6.0):
        kit.box("GateGlass", "ClearGlass", (wx, 8.6, hd - 0.15), (2.6, 0.7, 0.30), bevel=0.01)
    kit.box("RaisedGate", "Gunmetal", (0.0, 10.1, hd - 4.2), (20.0, 0.22, 7.2), bevel=0.02)
    kit.box("PedDoor", "GraphiteSteel", (-14.5, 4.3, hd - 0.28), (3.8, 7.4, 0.26), bevel=0.02)
    for bx in (-10.8, 10.8, -10.5):
        bz = hd + 1.0 if bx != -10.5 else 4.0
        kit.cyl("Bollards", "HazardYellow", (bx, 2.1, bz), 0.36, 3.0, axis=(0, 1, 0), segs=16, bevel=0.02)
        kit.cyl("BollardCap", "MatteBlack", (bx, 3.1, bz), 0.38, 0.45, axis=(0, 1, 0), segs=16)

    # FLOORPLAN D (Industrial AutoBox): Bench on RIGHT wall; Diagnostic Bench on BACK wall; PC FRONT-LEFT!
    build_custom_workbench(kit, "Workbench", (16.0, 0.0, -3.0), yaw_deg=-90, style="industrial")
    build_custom_workbench(kit, "DiagBench", (-3.0, 0.0, -12.8), yaw_deg=0, style="modular")
    build_custom_pc(kit, "PCDesk", (-14.8, 0.0, 7.2), yaw_deg=90, style="industrial")
    build_tool_chest(kit, "ToolChest", (16.2, 0.0, 3.6), yaw_deg=-90, chest_fin="RedTool")
    build_storage_rack(kit, "RackR", (17.6, 0.0, 9.8), yaw_deg=0, width=6.4, height=6.6, tiers=3, style="metal")
    build_storage_rack(kit, "RackL", (-17.6, 0.0, -5.5), yaw_deg=180, width=6.4, height=6.6, tiers=3, style="metal")

    # 3-Phase Switchgear (380V / 16 kW) + Red Air Compressor Tank + Floor Cyclone Dust Collector
    build_breaker_box(kit, "Switchgear", (-14.2, 4.5, -hd + 0.75), yaw_deg=0, big=True)
    kit.cyl("CompressorTank", "RedTool", (15.5, 1.5, -12.6), 0.75, 3.4, axis=(1, 0, 0), segs=18, bevel=0.03)
    kit.box("CompressorHead", "GraphiteSteel", (15.5, 2.6, -12.6), (1.3, 0.85, 1.0), bevel=0.02)
    kit.cyl("CycloneBody", "GalvZinc", (10.5, 3.2, -13.2), 1.15, 3.8, axis=(0, 1, 0), segs=20, bevel=0.02)
    kit.cyl("CycloneCone", "Gunmetal", (10.5, 1.1, -13.2), 1.12, 1.4, axis=(0, 1, 0), segs=20, radius2=0.35)

    # Unique Ventilation: Central Overhead Spiral Round Galvanized Duct with Curved Branch Drops!
    kit.pipe_elbow_duct("SpiralMain", "GalvZinc", "Gunmetal", [
        (-3.0, 6.2, -12.8), (-3.0, 10.6, -12.8), (6.5, 10.6, -12.8), (10.5, 10.6, -12.8), (10.5, 5.2, -13.2)
    ], radius=0.52, segs=16, flange_every=True)
    kit.pipe_elbow_duct("SpiralBranch", "GalvZinc", "Gunmetal", [
        (6.5, 10.6, -12.8), (6.5, 10.6, -3.0), (15.0, 10.6, -3.0), (15.2, 6.6, -3.0)
    ], radius=0.42, segs=16, flange_every=True)

    # 4 Industrial Shop Twin-Batten LED Fixtures
    for bx in (-9.0, 9.0):
        for bz in (-7.5, 5.5):
            kit.box("Fixtures", "Gunmetal", (bx, h - 1.9, bz), (1.0, 0.24, 6.6), bevel=0.02)
            kit.box("FixtureBulbs", "NeutralBulb", (bx, h - 2.04, bz), (0.72, 0.06, 6.0), bevel=0.005)

    meta = {
        "worldCenterXZ": [cx, cz], "width": w, "height": h, "depth": d,
        "orientCheck": {"meshA": "G4_CompressorTank_RedTool", "meshB": "G4_PCDesk_DarkOak"},
        "shell": {
            "floorCol": [72, 78, 86], "floorMat": "SmoothPlastic",
            "wallCol": [96, 104, 114], "wallMat": "DiamondPlate",
            "ceilCol": [46, 50, 56], "ceilMat": "Metal",
            "roofCol": [52, 56, 62], "roofMat": "Metal",
            "dadoCol": [60, 66, 74], "dadoMat": "Metal", "dadoH": 3.8,
            "doorW": 20.0, "doorH": 9.0,
        },
        "lights": [
            {"type": "Point", "pos": [0.0, 10.5, -5.0], "b": 0.40, "r": 26, "col": [228, 238, 248]},
            {"type": "Point", "pos": [0.0, 10.5, 7.0], "b": 0.40, "r": 26, "col": [228, 238, 248]},
            {"type": "Spot", "pos": [-9.0, h - 2.2, -7.5], "b": 1.55, "r": 24, "ang": 106, "col": [228, 240, 252]},
            {"type": "Spot", "pos": [9.0, h - 2.2, -7.5], "b": 1.55, "r": 24, "ang": 106, "col": [228, 240, 252]},
            {"type": "Spot", "pos": [-9.0, h - 2.2, 5.5], "b": 1.55, "r": 24, "ang": 106, "col": [228, 240, 252]},
            {"type": "Spot", "pos": [9.0, h - 2.2, 5.5], "b": 1.55, "r": 24, "ang": 106, "col": [228, 240, 252]},
            {"type": "Spot", "pos": [15.0, 5.8, -3.0], "b": 1.75, "r": 12, "ang": 95, "col": [255, 226, 186]},
        ],
        "signs": [
            {"kind": "Facade", "y": 11.4, "tag": "ТИР 2 · ПРОМЗОНА", "title": "АВТОБОКС В ПРОМЗОНЕ", "sub": "40×32 · 3 фазы до 16 кВт · 2 поста"},
            {"kind": "Wall", "pos": [-14.2, 7.6, -hd + 0.55], "size": [3.4, 1.4, 0.08], "face": "Back", "bg": [36, 40, 46], "col": [228, 178, 52],
             "title": "ВРУ 380В · 16 кВт", "body": "3 ФАЗЫ · РЕЗЕРВ OK"},
        ],
        "markers": {
            "SpawnAnchor": [0, 0.6, 11.5], "WorkbenchAnchor": [16.0, 0.6, -3.0],
            "SecondBenchAnchor": [-3.0, 0.6, -12.8], "OrderPCAnchor": [-14.8, 0.6, 7.2],
            "ToolCartAnchor": [16.2, 0.6, 3.6], "BreakerAnchor": [-14.2, 4.5, -hd + 1.0],
            "StorageAnchor": [17.6, 0.6, 9.8], "MenuCamPos": [11.5, 8.2, 12.0], "MenuCamFocus": [-2.5, 4.0, -5.0],
        },
    }
    return export_garage(kit, "Tier2_IndustrialAutoBox", meta)


def build_g5_brick_loft():
    cx, cz, w, h, d = 135.0, -65.0, 40.0, 16.0, 32.0
    hw, hd = w * 0.5, d * 0.5
    kit = GarageKit("G5")

    # Black Steel Columns & Open-Web Roof Trusses + Tall Black-Mullioned Loft Windows on LEFT Wall!
    for z in (-10.0, 0.0, 10.0):
        kit.box("LoftCols", "MatteBlack", (-hw + 0.65, h * 0.5, z), (0.6, h - 0.6, 0.6), bevel=0.02)
        kit.box("LoftCols", "MatteBlack", (hw - 0.65, h * 0.5, z), (0.6, h - 0.6, 0.6), bevel=0.02)
        kit.box("LoftTrusses", "MatteBlack", (0.0, h - 1.7, z), (w - 1.4, 0.45, 0.38), bevel=0.015)
        for tx in (-14.0, -7.0, 0.0, 7.0, 14.0):
            kit.box("LoftTrusses", "MatteBlack", (tx, h - 1.15, z), (0.18, 0.95, 0.24), bevel=0.01)

    for wz in (-9.5, 0.0, 9.5):
        wx = -hw + 0.55
        kit.box("WindowFrames", "MatteBlack", (wx, 7.8, wz), (0.24, 7.6, 6.2), bevel=0.02)
        kit.box("LoftWinPanes", "WarmGlass", (wx + 0.13, 7.8, wz), (0.10, 7.1, 5.7), bevel=0.005)
        for my in (-1.8, 0.0, 1.8):
            kit.box("WindowMullions", "MatteBlack", (wx + 0.14, 7.8 + my, wz), (0.14, 0.14, 5.9), bevel=0.01)
        for mz in (-1.5, 1.5):
            kit.box("WindowMullions", "MatteBlack", (wx + 0.14, 7.8, wz + mz), (0.14, 7.2, 0.14), bevel=0.01)

    # Raised Glass-Paneled Black Loft Gate
    kit.box("LoftGate", "MatteBlack", (0.0, 8.7, hd - 0.15), (18.0, 1.35, 0.25), bevel=0.02)
    kit.box("LoftGate", "MatteBlack", (0.0, 10.3, hd - 4.0), (18.0, 0.22, 6.8), bevel=0.02)

    # Oak Floor Reception Inlay + Walnut Slats on Right-Back Wall
    kit.box("OakReceptionFloor", "DarkOak", (-11.8, 0.62, 7.5), (14.4, 0.04, 13.5), bevel=0.01)
    for sx in range(12):
        kit.box("WalnutSlats", "Walnut", (6.0 + sx * 0.52, 6.2, -hd + 0.54), (0.24, 9.6, 0.16), bevel=0.01)

    # Client Reception Corner (Front-Left): L-counter, mini-vitrine, ribbed sofa, planter + glass partition!
    kit.box("RecepCounter", "Walnut", (-12.5, 2.15, 4.2), (7.6, 3.1, 1.8), bevel=0.03)
    kit.box("RecepTop", "MatteBlack", (-12.5, 3.76, 4.2), (7.9, 0.16, 2.1), bevel=0.02)
    kit.box("MiniVitrine", "ClearGlass", (-10.2, 4.5, 4.2), (2.2, 1.35, 1.4), bevel=0.01)
    kit.box("MiniSample", "AlumFrame", (-10.2, 4.1, 4.2), (1.1, 0.45, 0.7), bevel=0.02)
    kit.box("Sofa", "DarkFabric", (-14.2, 1.35, 11.4), (6.2, 1.5, 2.4), bevel=0.05)
    kit.box("Sofa", "DarkFabric", (-14.2, 2.55, 12.3), (6.2, 1.5, 0.6), bevel=0.04)
    kit.box("Planter", "MatteBlack", (-18.0, 1.55, 11.5), (1.6, 1.9, 1.6), bevel=0.03)
    kit.box("FicusLeaves", "Foliage", (-18.0, 3.25, 11.5), (2.0, 1.7, 2.0), bevel=0.05)
    kit.box("GlassPartFrame", "MatteBlack", (-5.5, 3.6, 6.5), (0.24, 6.0, 0.24), bevel=0.015)
    kit.box("GlassPartition", "ClearGlass", (-5.5, 3.6, 9.6), (0.14, 5.6, 6.0), bevel=0.01)

    # FLOORPLAN E (Brick Loft): Semi-Island Walnut Bench in RIGHT-CENTER facing left windows; PC BACK-LEFT; Wood Rack RIGHT!
    build_custom_workbench(kit, "IslandBench", (5.5, 0.0, -4.5), yaw_deg=-90, style="loft")
    build_custom_pc(kit, "PCDesk", (-14.0, 0.0, -10.5), yaw_deg=90, style="loft")
    build_tool_chest(kit, "ToolChest", (14.2, 0.0, -12.0), yaw_deg=0, chest_fin="MatteBlack")
    build_storage_rack(kit, "LoftRack", (17.4, 0.0, 2.5), yaw_deg=0, width=6.8, height=6.8, tiers=4, style="wood")
    build_breaker_box(kit, "Breaker", (-8.2, 4.8, -hd + 0.65), yaw_deg=0, big=False)

    # Unique Ventilation: Exposed Matte-Black Architectural Spiral Loft Duct hugging back-left steel truss!
    kit.pipe_elbow_duct("BlackLoftDuct", "MatteBlack", "Brass", [
        (5.5, 5.8, -4.5), (5.5, 11.2, -4.5), (5.5, 11.2, -12.0), (-15.5, 11.2, -12.0), (-15.5, 11.2, -hd + 0.7)
    ], radius=0.46, segs=16, flange_every=True)

    # 4 Warm Linear Matte-Black Architectural Pendants
    for bx in (-8.5, 8.5):
        for bz in (-7.5, 5.0):
            kit.cyl("PendRods", "MatteBlack", (bx, h - 2.6, bz), 0.06, 2.2, axis=(0, 1, 0), segs=10)
            kit.box("PendFixtures", "MatteBlack", (bx, h - 3.8, bz), (6.2, 0.24, 0.52), bevel=0.02)
            kit.box("FixtureBulbs", "WarmBulb", (bx, h - 3.94, bz), (5.6, 0.06, 0.36), bevel=0.005)

    meta = {
        "worldCenterXZ": [cx, cz], "width": w, "height": h, "depth": d,
        "orientCheck": {"meshA": "G5_RecepCounter_Walnut", "meshB": "G5_IslandBench_Walnut"},
        "shell": {
            "floorCol": [84, 80, 76], "floorMat": "Concrete",
            "wallCol": [138, 74, 58], "wallMat": "Brick",
            "ceilCol": [104, 72, 48], "ceilMat": "WoodPlanks",
            "roofCol": [50, 44, 42], "roofMat": "Slate",
            "doorW": 18.0, "doorH": 9.0,
        },
        "lights": [
            {"type": "Point", "pos": [-4.0, 10.5, -5.0], "b": 0.44, "r": 28, "col": [255, 224, 186]},
            {"type": "Point", "pos": [4.0, 10.5, 6.0], "b": 0.42, "r": 26, "col": [255, 224, 186]},
            {"type": "Spot", "pos": [-8.5, h - 4.1, -7.5], "b": 1.50, "r": 24, "ang": 106, "col": [255, 220, 178]},
            {"type": "Spot", "pos": [8.5, h - 4.1, -7.5], "b": 1.50, "r": 24, "ang": 106, "col": [255, 220, 178]},
            {"type": "Spot", "pos": [-8.5, h - 4.1, 5.0], "b": 1.50, "r": 24, "ang": 106, "col": [255, 220, 178]},
            {"type": "Spot", "pos": [8.5, h - 4.1, 5.0], "b": 1.50, "r": 24, "ang": 106, "col": [255, 220, 178]},
            {"type": "Spot", "pos": [4.5, 6.0, -4.5], "b": 1.70, "r": 12, "ang": 95, "col": [255, 226, 184]},
        ],
        "signs": [
            {"kind": "Facade", "y": 12.2, "tag": "ТИР 2 · ЛОФТ-СТУДИЯ", "title": "КИРПИЧНЫЙ ЛОФТ-ГАРАЖ", "sub": "40×32 · зона приёмки · +10% оплата и рейтинг"},
        ],
        "markers": {
            "SpawnAnchor": [0, 0.6, 11.5], "WorkbenchAnchor": [5.5, 0.6, -4.5],
            "OrderPCAnchor": [-14.0, 0.6, -10.5], "ToolCartAnchor": [14.2, 0.6, -12.0],
            "BreakerAnchor": [-8.2, 4.8, -hd + 1.0], "StorageAnchor": [17.4, 0.6, 2.5],
            "MenuCamPos": [11.5, 8.6, 12.0], "MenuCamFocus": [-3.0, 4.2, -5.0],
        },
    }
    return export_garage(kit, "Tier2_BrickLoft", meta)


def build_g6_radio_depot():
    cx, cz, w, h, d = 200.0, -65.0, 40.0, 14.0, 32.0
    hw, hd = w * 0.5, d * 0.5
    kit = GarageKit("G6")

    # Exposed Galvanized Roof Purlins + Warehouse Floor Stencil Lines + Roll-up Shutter Drum
    for x in (-14.0, -7.0, 0.0, 7.0, 14.0):
        kit.box("Purlins", "GalvZinc", (x, h - 1.0, 0.0), (0.30, 0.52, d - 1.0), bevel=0.015)
    kit.box("ShutterDrum", "GalvZinc", (0.0, 9.6, hd - 0.55), (19.4, 1.35, 1.35), bevel=0.03)
    kit.box("ShutterEdge", "Gunmetal", (0.0, 8.6, hd - 0.15), (19.0, 0.65, 0.25), bevel=0.015)
    kit.box("AisleTape", "HazardYellow", (-10.5, 0.618, 1.0), (0.20, 0.025, d - 8.0), bevel=0.005)
    kit.box("AisleTape", "HazardYellow", (10.5, 0.618, 1.0), (0.20, 0.025, d - 8.0), bevel=0.005)

    # FLOORPLAN F (Radio Market Depot): High Racks lining BOTH walls (4 bays)! Central Donor Sorting Island!
    for rz in (-3.0, 5.5):
        build_storage_rack(kit, "DepotRackL", (-17.4, 0.0, rz), yaw_deg=180, width=7.0, height=7.2, tiers=4, style="metal")
        build_storage_rack(kit, "DepotRackR", (17.4, 0.0, rz), yaw_deg=0, width=7.0, height=7.2, tiers=4, style="metal")

    # Central Donor Teardown & Sorting Island (middle of room!) with donor PCBs, scale & totes
    kit.box("SortIsland", "DarkOak", (0.0, 3.3, -1.5), (9.6, 0.22, 4.4), bevel=0.03)
    for lx in (-4.4, 4.4):
        for lz in (-3.3, 0.3):
            kit.box("SortIslandLegs", "Gunmetal", (lx, 1.9, lz), (0.26, 2.6, 0.26), bevel=0.02)
    kit.box("SortIslandShelf", "GalvZinc", (0.0, 1.3, -1.5), (8.6, 0.16, 3.6), bevel=0.015)
    kit.box("DonorPCBs", "CircuitGreen", (-2.2, 3.48, -1.5), (1.8, 0.10, 1.3), bevel=0.01, yaw_deg=14)
    kit.box("DonorPCBs", "CircuitGreen", (0.4, 3.48, -1.2), (1.6, 0.10, 1.5), bevel=0.01, yaw_deg=-18)
    kit.box("IslandScale", "AlumFrame", (3.0, 3.56, -1.6), (1.4, 0.28, 1.4), bevel=0.02)
    kit.box("IslandBins", "BlueTote", (0.2, 2.0, -1.5), (2.2, 1.2, 2.0), bevel=0.03)

    # Compact Bench in BACK-RIGHT, Manifest PC Desk in BACK-LEFT
    build_custom_workbench(kit, "Workbench", (9.5, 0.0, -12.6), yaw_deg=0, style="industrial")
    build_custom_pc(kit, "PCDesk", (-10.5, 0.0, -12.6), yaw_deg=0, style="industrial")
    build_tool_chest(kit, "ToolChest", (15.5, 0.0, -12.6), yaw_deg=0, chest_fin="BlueTote")
    build_breaker_box(kit, "Breaker", (-1.5, 4.8, -hd + 0.65), yaw_deg=0, big=False)

    # Unique Ventilation: Flush Ceiling Exhaust Louvers + Tabletop Charcoal Fume Extractor right on the Sorting Island!
    kit.louver_panel(kit and "CeilExhaust" or "CeilExhaust", "Gunmetal", "AlumFrame", (9.5, h - 0.72, -12.6), 3.6, 2.8, axis="z", blades=5)
    kit.box("TableCharcoalUnit", "MatteBlack", (3.2, 3.85, -2.8), (1.1, 0.9, 0.75), bevel=0.03)
    kit.box("CharcoalGrille", "GalvZinc", (3.2, 3.85, -2.40), (0.85, 0.65, 0.08), bevel=0.01)

    # Pallets + Yellow Hydraulic Pallet Jack (рохля) near front + Hanging Sign Frames
    kit.box("PalletF", "WarmTimber", (-11.5, 0.76, 11.2), (4.2, 0.32, 3.4), bevel=0.015)
    kit.box("PalletBoxes", "Cardboard", (-12.3, 1.65, 11.2), (1.9, 1.45, 1.8), bevel=0.02)
    kit.box("PalletBoxes", "BlueTote", (-10.2, 1.42, 11.2), (1.8, 1.0, 1.8), bevel=0.03)
    # Yellow Pallet Jack
    kit.box("PalletJack", "HazardYellow", (5.2, 0.78, 9.2), (0.45, 0.24, 3.2), bevel=0.02)
    kit.box("PalletJack", "HazardYellow", (6.5, 0.78, 9.2), (0.45, 0.24, 3.2), bevel=0.02)
    kit.box("JackMast", "MatteBlack", (5.85, 2.25, 10.9), (0.9, 2.8, 0.45), bevel=0.02)
    kit.box("JackMast", "MatteBlack", (5.85, 3.65, 11.2), (1.2, 0.22, 0.22), bevel=0.02)
    # Hanging Aisle Sign Plaques (SurfaceGui added in Studio)
    kit.box("SignFrameL", "LabBlue", (-13.5, 9.2, 0.5), (4.4, 1.4, 0.16), bevel=0.015)
    kit.box("SignFrameR", "LabBlue", (13.5, 9.2, 0.5), (4.4, 1.4, 0.16), bevel=0.015)

    # 4 Bright Technical Warehouse LED Battens
    for bx in (-9.0, 9.0):
        for bz in (-7.5, 5.5):
            kit.box("Fixtures", "Gunmetal", (bx, h - 1.5, bz), (1.0, 0.22, 6.8), bevel=0.02)
            kit.box("FixtureBulbs", "NeutralBulb", (bx, h - 1.64, bz), (0.72, 0.06, 6.2), bevel=0.005)

    meta = {
        "worldCenterXZ": [cx, cz], "width": w, "height": h, "depth": d,
        "orientCheck": {"meshA": "G6_PalletJack_HazardYellow", "meshB": "G6_PCDesk_DarkOak"},
        "shell": {
            "floorCol": [90, 94, 98], "floorMat": "Concrete",
            "wallCol": [122, 126, 130], "wallMat": "Concrete",
            "ceilCol": [60, 64, 68], "ceilMat": "Metal",
            "roofCol": [58, 62, 66], "roofMat": "Metal",
            "dadoCol": [84, 90, 98], "dadoH": 3.8,
            "doorW": 19.0, "doorH": 8.8,
        },
        "lights": [
            {"type": "Point", "pos": [0.0, 10.5, -5.0], "b": 0.42, "r": 28, "col": [232, 240, 248]},
            {"type": "Point", "pos": [0.0, 10.5, 7.0], "b": 0.42, "r": 28, "col": [232, 240, 248]},
            {"type": "Spot", "pos": [-9.0, h - 1.9, -7.5], "b": 1.55, "r": 24, "ang": 108, "col": [234, 244, 255]},
            {"type": "Spot", "pos": [9.0, h - 1.9, -7.5], "b": 1.55, "r": 24, "ang": 108, "col": [234, 244, 255]},
            {"type": "Spot", "pos": [-9.0, h - 1.9, 5.5], "b": 1.55, "r": 24, "ang": 108, "col": [234, 244, 255]},
            {"type": "Spot", "pos": [9.0, h - 1.9, 5.5], "b": 1.55, "r": 24, "ang": 108, "col": [234, 244, 255]},
            {"type": "Spot", "pos": [0.0, 8.5, -1.5], "b": 1.60, "r": 14, "ang": 98, "col": [244, 248, 255]},
        ],
        "signs": [
            {"kind": "Facade", "y": 11.4, "tag": "ТИР 2 · БАРАХОЛКА+", "title": "СКЛАД-БОКС У РАДИОРЫНКА", "sub": "40×32 · +12 слотов склада · -15% на детали и доноры"},
            {"kind": "Wall", "pos": [-13.5, 9.2, 0.62], "size": [4.2, 1.2, 0.04], "face": "Back", "bg": [36, 72, 106], "col": [248, 214, 96],
             "title": "СЕКЦИЯ A · ДОНОРЫ", "body": "+12 СЛОТОВ · Б/У ПЛАТЫ"},
            {"kind": "Wall", "pos": [13.5, 9.2, 0.62], "size": [4.2, 1.2, 0.04], "face": "Back", "bg": [36, 72, 106], "col": [248, 214, 96],
             "title": "СЕКЦИЯ B · ДЕТАЛИ", "body": "КОМПЛЕКТУЮЩИЕ · ЛОТЫ"},
        ],
        "markers": {
            "SpawnAnchor": [0, 0.6, 12.0], "WorkbenchAnchor": [9.5, 0.6, -12.6],
            "SecondBenchAnchor": [0.0, 0.6, -1.5], "OrderPCAnchor": [-10.5, 0.6, -12.6],
            "ToolCartAnchor": [15.5, 0.6, -12.6], "BreakerAnchor": [-1.5, 4.8, -hd + 1.0],
            "StorageAnchor": [17.4, 0.6, 1.5], "MenuCamPos": [11.0, 8.2, 12.5], "MenuCamFocus": [-2.0, 4.0, -5.0],
        },
    }
    return export_garage(kit, "Tier2_RadioMarketDepot", meta)


if __name__ == "__main__":
    build_g4_industrial_autobox()
    build_g5_brick_loft()
    build_g6_radio_depot()
