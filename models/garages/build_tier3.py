"""Blender 5.3 generator for Tier 3 Large Garages (G7 Hangar, G8 CleanLab, G9 Showroom Studio)."""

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


def build_g7_hangar():
    """54x19.5x40 Industrial Hangar with 2t double-girder bridge crane, Foreman glass office, 2 benches, twin fume manifold."""
    cx, cz, w, h, d = 70.0, -140.0, 54.0, 19.5, 40.0
    hw, hd = w * 0.5, d * 0.5
    kit = GarageKit("G7")

    # Steel H-columns along left/right walls + Crane Runway Rails
    for z in (-14.0, -4.0, 6.0, 16.0):
        kit.box("HCols", "GraphiteSteel", (-hw + 0.65, h * 0.5, z), (0.75, h - 0.8, 0.75), bevel=0.025)
        kit.box("HCols", "GraphiteSteel", (hw - 0.65, h * 0.5, z), (0.75, h - 0.8, 0.75), bevel=0.025)
        # Roof steel Warren-style upper beam + web struts
        kit.box("RoofTruss", "GraphiteSteel", (0.0, h - 1.35, z), (w - 1.6, 0.55, 0.45), bevel=0.02)
        for sx in (-18.0, -9.0, 0.0, 9.0, 18.0):
            kit.box("RoofTruss", "Gunmetal", (sx, h - 0.85, z), (0.25, 0.9, 0.30), bevel=0.01)

    # Runway Rails at y = 14.2
    kit.box("RunwayRails", "Gunmetal", (-hw + 1.15, 14.2, 0.0), (0.55, 0.85, d - 2.0), bevel=0.02)
    kit.box("RunwayRails", "Gunmetal", (hw - 1.15, 14.2, 0.0), (0.55, 0.85, d - 2.0), bevel=0.02)

    # Double-Girder Yellow Overhead Bridge Crane (2T) spanning X=-25.6..25.6 at z=-2.0 & -4.4
    for gz in (-2.0, -4.4):
        kit.box("CraneBridge", "YellowCrane", (0.0, 14.8, gz), (w - 2.8, 1.05, 0.55), bevel=0.03)
    # End Trucks
    for ex in (-hw + 1.8, hw - 1.8):
        kit.box("CraneBridge", "YellowCrane", (ex, 14.85, -3.2), (0.95, 1.1, 3.6), bevel=0.025)
    # Trolley + Electric Hoist + Cables + Hook Block at x=4.5
    tx, tz = 4.5, -3.2
    kit.box("CraneTrolley", "GraphiteSteel", (tx, 15.55, tz), (3.2, 0.48, 2.9), bevel=0.025)
    kit.cyl("HoistMotor", "GraphiteSteel", (tx, 14.1, tz), 0.72, 1.9, axis=(1, 0, 0), segs=16, bevel=0.03)
    for cx_off in (-0.35, 0.35):
        kit.cyl("HoistCables", "GalvZinc", (tx + cx_off, 12.6, tz), 0.06, 2.6, axis=(0, 1, 0), segs=10)
    kit.box("CraneBridge", "YellowCrane", (tx, 11.4, tz), (1.15, 0.9, 0.65), bevel=0.03)
    kit.box("HoistHook", "GraphiteSteel", (tx, 10.65, tz), (0.32, 0.65, 0.25), bevel=0.02)

    # Raised 24-stud Hangar Sectional Door + Side Exit Door + Safety Bollards & Walkway
    kit.box("RaisedGate", "Gunmetal", (0.0, 11.3, hd - 0.15), (24.0, 1.4, 0.30), bevel=0.02)
    kit.box("RaisedGate", "Gunmetal", (0.0, 12.3, hd - 4.8), (24.0, 0.26, 8.8), bevel=0.02)
    kit.box("GateVision", "ClearGlass", (-5.5, 12.14, hd - 4.8), (4.6, 0.08, 1.9), bevel=0.005)
    kit.box("GateVision", "ClearGlass", (5.5, 12.14, hd - 4.8), (4.6, 0.08, 1.9), bevel=0.005)
    # Yellow Safety Bollards flanking hangar portal
    for bx in (-13.2, 13.2):
        kit.cyl("Bollards", "HazardYellow", (bx, 2.1, hd - 1.6), 0.42, 3.0, axis=(0, 1, 0), segs=14, bevel=0.03)
        kit.cyl("BollardCaps", "MatteBlack", (bx, 3.65, hd - 1.6), 0.44, 0.22, axis=(0, 1, 0), segs=14, bevel=0.02)
    # Green Safety Aisle Strip down center + Hazard border stripes
    kit.box("SafetyWalkway", "EnamelGreen", (1.5, 0.618, 2.0), (5.2, 0.028, d - 10.0), bevel=0.005)
    kit.box("WalkwayTape", "HazardYellow", (-1.18, 0.622, 2.0), (0.18, 0.024, d - 10.0), bevel=0.005)
    kit.box("WalkwayTape", "HazardYellow", (4.18, 0.622, 2.0), (0.18, 0.024, d - 10.0), bevel=0.005)
    # Side Emergency Exit Door back-right wall
    kit.box("ExitDoorFrame", "GraphiteSteel", (20.5, 4.4, -hd + 0.45), (4.2, 7.6, 0.35), bevel=0.02)
    kit.box("ExitDoorLeaf", "EnamelGreen", (20.5, 4.3, -hd + 0.58), (3.6, 7.2, 0.18), bevel=0.02)

    # Front-Left Glass-and-Steel Foreman's Office (x=-25..-13, z=4..16, doorway facing +X)
    kit.box("OfficeFloor", "DarkOak", (-19.0, 0.63, 10.0), (12.2, 0.06, 12.2), bevel=0.01)
    # Partition along Z=4.0 (back of office) and X=-13.0 (east wall with wide doorway z=6.5..10.5)
    kit.box("OfficeMullions", "GraphiteSteel", (-19.0, 4.8, 4.0), (12.4, 8.4, 0.28), bevel=0.02)
    kit.box("OfficeGlass", "ClearGlass", (-19.0, 5.4, 4.0), (11.2, 5.2, 0.12), bevel=0.005)
    kit.box("OfficeMullions", "GraphiteSteel", (-13.0, 4.8, 13.25), (0.28, 8.4, 5.5), bevel=0.02)
    kit.box("OfficeMullions", "GraphiteSteel", (-13.0, 4.8, 5.25), (0.28, 8.4, 2.5), bevel=0.02)
    kit.box("OfficeMullions", "GraphiteSteel", (-13.0, 8.2, 8.5), (0.28, 1.6, 4.2), bevel=0.02)
    kit.box("OfficeGlass", "ClearGlass", (-13.0, 5.4, 13.25), (0.12, 5.2, 4.8), bevel=0.005)
    kit.box("OfficeCeiling", "GraphiteSteel", (-19.0, 9.15, 10.0), (12.6, 0.32, 12.6), bevel=0.02)
    build_custom_pc(kit, "ForemanPC", (-20.0, 0.0, 10.5), yaw_deg=90, style="industrial")

    # FLOORPLAN G: 2 Parallel Production Workbenches + 2 Tool Chests + 30kW Main Switchgear (GRSH)
    build_custom_workbench(kit, "WorkbenchA", (-2.0, 0.0, -11.5), yaw_deg=0, style="industrial")
    build_custom_workbench(kit, "WorkbenchB", (11.0, 0.0, -11.5), yaw_deg=0, style="industrial")
    build_tool_chest(kit, "ToolChestA", (-9.5, 0.0, -11.5), yaw_deg=0, chest_fin="RedTool")
    build_tool_chest(kit, "ToolChestB", (18.5, 0.0, -11.5), yaw_deg=0, chest_fin="HazardYellow")

    # Floor-Standing 30 kW Main Switchgear Cabinet (ГРЩ) back-left
    kit.box("MainGRSH", "GraphiteSteel", (-20.5, 3.6, -18.5), (5.2, 6.0, 2.1), bevel=0.03)
    kit.box("MainGRSHTrim", "AlumFrame", (-20.5, 3.6, -17.42), (4.7, 5.4, 0.10), bevel=0.015)
    kit.box("MainGRSHHandle", "RedTool", (-22.0, 3.2, -17.32), (0.45, 0.9, 0.16), bevel=0.015)
    kit.box("MainGRSHLed", "CircuitGreen", (-19.0, 5.6, -17.32), (0.28, 0.28, 0.12), bevel=0.01)

    # 3 Tall Industrial Pallet Racks on Right Wall + Front Pallet & Yellow Pallet Jack
    for rz in (-4.0, 4.5, 12.5):
        build_storage_rack(kit, "HangarRacks", (24.4, 0.0, rz), yaw_deg=0, width=7.2, height=8.2, tiers=4, style="metal")
    kit.box("FrontPallet", "WarmTimber", (16.5, 0.76, 15.0), (4.4, 0.32, 3.6), bevel=0.02)
    kit.box("PalletCrates", "Cardboard", (15.7, 1.85, 15.0), (2.0, 1.85, 2.0), bevel=0.02)
    kit.box("PalletCrates", "BlueTote", (17.8, 1.50, 15.0), (1.7, 1.15, 1.8), bevel=0.025)
    kit.box("PalletJack", "YellowCrane", (10.5, 0.78, 14.5), (0.45, 0.24, 3.2), bevel=0.02)
    kit.box("PalletJack", "YellowCrane", (11.8, 0.78, 14.5), (0.45, 0.24, 3.2), bevel=0.02)
    kit.box("JackMast", "MatteBlack", (11.15, 2.25, 16.2), (0.9, 2.8, 0.45), bevel=0.02)

    # Unique Ventilation #7: Twin-Drop Industrial Fume Extraction Manifold over BOTH Benches!
    kit.box("RoofBlower", "GraphiteSteel", (-14.0, 14.2, -18.2), (3.4, 2.6, 2.4), bevel=0.03)
    kit.pipe_elbow_duct("FumeManifold", "GalvZinc", "Gunmetal", [
        (-14.0, 12.8, -18.2), (-14.0, 12.8, -11.5), (-2.0, 12.8, -11.5), (-2.0, 6.2, -11.5)
    ], radius=0.46, segs=16, flange_every=True)
    kit.pipe_elbow_duct("FumeBranchB", "GalvZinc", "Gunmetal", [
        (-2.0, 12.8, -11.5), (11.0, 12.8, -11.5), (11.0, 6.2, -11.5)
    ], radius=0.42, segs=16, flange_every=True)
    # Conical Suction Hoods over both benches
    kit.cyl("SuctionHoods", "Gunmetal", (-2.0, 5.75, -11.5), 1.35, 0.95, axis=(0, 1, 0), segs=18, radius2=0.46)
    kit.cyl("SuctionHoods", "Gunmetal", (11.0, 5.75, -11.5), 1.35, 0.95, axis=(0, 1, 0), segs=18, radius2=0.44)

    # 6 High-Bay Suspended Fixtures
    for fx in (-14.0, 0.0, 14.0):
        for fz in (-9.0, 6.0):
            kit.cyl("HighBayRods", "Gunmetal", (fx, h - 2.1, fz), 0.07, 2.8, axis=(0, 1, 0), segs=10)
            kit.box("HighBayHousings", "GraphiteSteel", (fx, 16.0, fz), (4.2, 0.35, 2.0), bevel=0.02)
            kit.box("HighBayBulbs", "NeutralBulb", (fx, 15.80, fz), (3.8, 0.06, 1.65), bevel=0.005)

    meta = {
        "worldCenterXZ": [cx, cz], "width": w, "height": h, "depth": d,
        "orientCheck": {"meshA": "G7_CraneBridge_YellowCrane", "meshB": "G7_ForemanPC_DarkOak"},
        "shell": {
            "floorCol": [68, 72, 76], "floorMat": "Concrete",
            "wallCol": [102, 108, 116], "wallMat": "DiamondPlate",
            "ceilCol": [46, 50, 56], "ceilMat": "Metal",
            "roofCol": [44, 48, 54], "roofMat": "Metal",
            "dadoCol": [56, 62, 70], "dadoMat": "Metal", "dadoH": 4.4,
            "doorW": 24.0, "doorH": 11.0,
        },
        "lights": [
            {"type": "Point", "pos": [-10.0, 13.5, -2.0], "b": 0.36, "r": 34, "col": [226, 236, 248]},
            {"type": "Point", "pos": [10.0, 13.5, -2.0], "b": 0.36, "r": 34, "col": [226, 236, 248]},
            {"type": "Spot", "pos": [-14.0, 15.5, -9.0], "b": 1.45, "r": 30, "ang": 108, "col": [230, 240, 252]},
            {"type": "Spot", "pos": [0.0, 15.5, -9.0], "b": 1.45, "r": 30, "ang": 108, "col": [230, 240, 252]},
            {"type": "Spot", "pos": [14.0, 15.5, -9.0], "b": 1.45, "r": 30, "ang": 108, "col": [230, 240, 252]},
            {"type": "Spot", "pos": [-14.0, 15.5, 6.0], "b": 1.45, "r": 30, "ang": 108, "col": [230, 240, 252]},
            {"type": "Spot", "pos": [0.0, 15.5, 6.0], "b": 1.45, "r": 30, "ang": 108, "col": [230, 240, 252]},
            {"type": "Spot", "pos": [14.0, 15.5, 6.0], "b": 1.45, "r": 30, "ang": 108, "col": [230, 240, 252]},
            {"type": "Spot", "pos": [-2.0, 6.2, -10.8], "b": 1.45, "r": 13, "ang": 95, "col": [255, 228, 192]},
            {"type": "Spot", "pos": [11.0, 6.2, -10.8], "b": 1.45, "r": 13, "ang": 95, "col": [255, 228, 192]},
            {"type": "Spot", "pos": [-19.0, 8.8, 10.5], "b": 1.15, "r": 15, "ang": 100, "col": [255, 232, 200]},
        ],
        "signs": [
            {"kind": "Facade", "y": 15.0, "tag": "ТИР 3 · ЦЕХ 30 кВт", "title": "ПРОМЫШЛЕННЫЙ АНГАР", "sub": "54×40 · 2 поста · кран-балка 2т"},
            {"kind": "Wall", "pos": [0.0, 14.8, -1.62], "size": [7.8, 1.3, 0.08], "face": "Back", "bg": [44, 40, 22], "col": [244, 200, 64],
             "title": "КРАН-БАЛКА 2Т", "body": "ГРУЗ ПОДВЕСНОЙ · НЕ СТОЯТЬ ПОД СТРЕЛОЙ"},
            {"kind": "Wall", "pos": [-20.5, 8.2, -19.45], "size": [4.0, 1.5, 0.08], "face": "Back", "bg": [32, 36, 42], "col": [236, 186, 56],
             "title": "ГРЩ 380В · 30 кВт", "body": "3 ФАЗЫ · АВР · ПИТАНИЕ ЦЕХА"},
            {"kind": "Wall", "pos": [20.5, 8.8, -19.45], "size": [3.2, 1.1, 0.08], "face": "Back", "bg": [22, 68, 42], "col": [226, 244, 232],
             "title": "ВЫХОД", "body": "АВАРИЙНЫЙ ПРОХОД"},
        ],
        "markers": {
            "SpawnAnchor": [0.0, 0.6, 15.0], "WorkbenchAnchor": [-2.0, 0.6, -11.5],
            "SecondBenchAnchor": [11.0, 0.6, -11.5], "OrderPCAnchor": [-20.0, 0.6, 10.5],
            "ToolCartAnchor": [-9.5, 0.6, -11.5], "BreakerAnchor": [-20.5, 4.8, -18.6],
            "StorageAnchor": [24.4, 0.6, 4.5],
            "MenuCamPos": [16.0, 10.5, 15.0], "MenuCamFocus": [-4.0, 5.0, -8.0],
        },
    }
    return export_garage(kit, "Tier3_IndustrialHangar", meta)


def build_g8_clean_lab():
    """54x15.5x40 ISO Class 7 CleanTech Lab with glass airlock, metrology island, HEPA diffusers, 19\" racks, climate tower."""
    cx, cz, w, h, d = 135.0, -140.0, 54.0, 15.5, 40.0
    hw, hd = w * 0.5, d * 0.5
    kit = GarageKit("G8")

    # Vertical Anodized Cleanroom Wall Profiles + Ceiling T-Grid + ESD Floor Border
    for z in (-15.0, -7.5, 0.0, 7.5, 15.0):
        kit.box("WallProfiles", "AnodizedAlum", (-hw + 0.50, h * 0.5, z), (0.14, h - 0.8, 0.24), bevel=0.01)
        kit.box("WallProfiles", "AnodizedAlum", (hw - 0.50, h * 0.5, z), (0.14, h - 0.8, 0.24), bevel=0.01)
        kit.box("CeilGrid", "AnodizedAlum", (0.0, h - 0.64, z), (w - 1.2, 0.12, 0.16), bevel=0.008)
    for x in (-18.0, -9.0, 0.0, 9.0, 18.0):
        kit.box("CeilGrid", "AnodizedAlum", (x, h - 0.64, 0.0), (0.16, 0.12, d - 1.2), bevel=0.008)
    kit.box("ESDBorder", "LabBlue", (0.0, 0.618, -1.0), (36.0, 0.025, 26.0), bevel=0.005)
    kit.box("ESDCleanPad", "AnodizedAlum", (0.0, 0.625, -1.0), (34.4, 0.025, 24.4), bevel=0.005)

    # Front Glass Airlock Vestibule (x=-8.5..8.5, z=11.5..19.5, wide open portal x=-3.8..3.8 at z=11.5)
    for ax in (-8.5, 8.5):
        kit.box("AirlockFrames", "AnodizedAlum", (ax, 5.1, 15.5), (0.28, 9.0, 8.0), bevel=0.015)
        kit.box("AirlockGlass", "ClearGlass", (ax, 5.1, 15.5), (0.12, 8.4, 7.4), bevel=0.005)
    kit.box("AirlockFrames", "AnodizedAlum", (-6.15, 5.1, 11.5), (4.7, 9.0, 0.28), bevel=0.015)
    kit.box("AirlockFrames", "AnodizedAlum", (6.15, 5.1, 11.5), (4.7, 9.0, 0.28), bevel=0.015)
    kit.box("AirlockFrames", "AnodizedAlum", (0.0, 9.6, 11.5), (17.2, 1.5, 0.32), bevel=0.02)
    kit.box("AirlockGlass", "ClearGlass", (-6.15, 4.8, 11.5), (4.2, 7.8, 0.12), bevel=0.005)
    kit.box("AirlockGlass", "ClearGlass", (6.15, 4.8, 11.5), (4.2, 7.8, 0.12), bevel=0.005)
    # Sticky ESD Cleanroom Floor Mat inside airlock
    kit.box("StickyMat", "LabBlue", (0.0, 0.622, 15.5), (6.4, 0.03, 5.6), bevel=0.008)

    # Central R&D Metrology & Optical Inspection Island at (1.0, 0.0, -1.0)
    ix, iz = 1.0, -1.0
    kit.box("IslandTop", "LabOffWhite", (ix, 3.45, iz), (11.0, 0.24, 4.6), bevel=0.03)
    kit.box("IslandESDMat", "LabBlue", (ix, 3.59, iz), (8.2, 0.04, 3.0), bevel=0.01)
    for lx in (ix - 4.8, ix + 4.8):
        for lz in (iz - 1.9, iz + 1.9):
            kit.box("IslandLegs", "AnodizedAlum", (lx, 2.0, lz), (0.28, 2.8, 0.28), bevel=0.02)
    # Overhead Instrument Power Gantry on Island
    for gx in (ix - 4.6, ix + 4.6):
        kit.box("IslandGantry", "AnodizedAlum", (gx, 5.05, iz), (0.22, 3.0, 0.22), bevel=0.015)
    kit.box("IslandGantry", "AnodizedAlum", (ix, 6.45, iz), (9.6, 0.34, 0.42), bevel=0.02)
    kit.box("IslandGantryLed", "NeutralBulb", (ix, 6.24, iz), (8.6, 0.06, 0.22), bevel=0.005)
    # Stereo Microscope + Digital Scope on Island
    kit.box("MicroscopeBase", "LabOffWhite", (ix - 2.2, 3.70, iz), (1.35, 0.22, 1.55), bevel=0.02)
    kit.cyl("MicroscopeCol", "AnodizedAlum", (ix - 2.2, 4.45, iz - 0.45), 0.14, 1.45, axis=(0, 1, 0), segs=14)
    kit.box("MicroscopeHead", "MatteBlack", (ix - 2.2, 4.95, iz + 0.05), (0.65, 0.65, 0.85), bevel=0.025)
    kit.box("ScopeMonitor", "GraphiteSteel", (ix + 2.4, 4.05, iz - 0.3), (1.8, 0.95, 1.15), bevel=0.025)
    kit.box("ScopeScreen", "ScreenGlow", (ix + 2.4, 4.10, iz + 0.30), (1.35, 0.62, 0.06), bevel=0.005)
    for sx in (ix - 2.2, ix + 2.2):
        kit.cyl("LabStools", "MatteBlack", (sx, 1.45, iz + 3.2), 0.13, 1.5, axis=(0, 1, 0), segs=12)
        kit.cyl("LabStoolPads", "LabBlue", (sx, 2.26, iz + 3.2), 0.66, 0.20, axis=(0, 1, 0), segs=18, bevel=0.025)

    # FLOORPLAN H: Main ESD Bench back-right + Side Rework Bench right wall + 3x 19" Server Racks left + LabPC
    build_custom_workbench(kit, "MainBench", (14.5, 0.0, -14.5), yaw_deg=0, style="cleanlab")
    build_custom_workbench(kit, "SideBench", (22.0, 0.0, 0.0), yaw_deg=-90, style="cleanlab")
    build_custom_pc(kit, "LabPC", (-22.0, 0.0, 4.5), yaw_deg=90, style="cleanlab")
    build_tool_chest(kit, "CleanChest", (22.5, 0.0, -14.5), yaw_deg=0, chest_fin="LabBlue")
    build_storage_rack(kit, "CleanRack", (23.8, 0.0, 11.5), yaw_deg=0, width=7.0, height=7.4, tiers=4, style="cleanlab")
    build_breaker_box(kit, "Breaker", (-11.0, 4.8, -hd + 0.65), yaw_deg=0, big=True)

    # 3 x 19" Server & Telemetry Racks on Left Wall
    for rz in (-12.5, -8.5, -4.5):
        kit.box("ServerRacks", "MatteBlack", (-24.2, 4.3, rz), (3.4, 7.4, 3.4), bevel=0.03)
        kit.box("RackDoors", "ClearGlass", (-22.46, 4.3, rz), (0.08, 6.6, 2.8), bevel=0.005)
        for ly in (2.2, 3.6, 5.0, 6.4):
            kit.box("RackLeds", "CircuitGreen", (-22.55, ly, rz - 0.8), (0.08, 0.14, 0.45), bevel=0.005)
            kit.box("RackLeds", "ScreenGlow", (-22.55, ly, rz + 0.6), (0.08, 0.14, 0.65), bevel=0.005)

    # Unique Ventilation #8: 6 Flush Ceiling HEPA Laminar-Flow Diffusers + Precision Climate Tower back-left
    for hx in (-10.0, 4.0, 16.0):
        for hz in (-11.0, 1.0):
            kit.louver_panel("HEPADiffusers", "AnodizedAlum", "GalvZinc", (hx, h - 0.68, hz), 4.4, 0.25, axis="z", blades=6)
    kit.box("ClimateTower", "LabOffWhite", (-18.5, 4.4, -17.2), (4.6, 7.6, 3.4), bevel=0.03)
    kit.box("ClimateTrim", "AnodizedAlum", (-18.5, 4.4, -15.46), (4.1, 6.8, 0.10), bevel=0.015)
    kit.box("ClimateScreen", "ScreenGlow", (-18.5, 5.6, -15.38), (1.8, 1.1, 0.08), bevel=0.01)
    kit.box("ClimateRiser", "AnodizedAlum", (-18.5, 11.4, -17.2), (2.8, 6.8, 2.0), bevel=0.025)

    # 6 Recessed Cleanroom Ceiling LED Troffers (gentle toned NeutralBulb)
    for lx in (-14.0, 0.0, 14.0):
        for lz in (-10.0, 4.0):
            kit.box("TrofferFrames", "AnodizedAlum", (lx, h - 0.66, lz), (4.8, 0.18, 2.2), bevel=0.015)
            kit.box("TrofferBulbs", "NeutralBulb", (lx, h - 0.76, lz), (4.3, 0.05, 1.85), bevel=0.005)

    meta = {
        "worldCenterXZ": [cx, cz], "width": w, "height": h, "depth": d,
        "orientCheck": {"meshA": "G8_ClimateTower_LabOffWhite", "meshB": "G8_MainBench_LabBlue"},
        "shell": {
            "floorCol": [138, 148, 158], "floorMat": "SmoothPlastic",
            "wallCol": [186, 192, 198], "wallMat": "SmoothPlastic",
            "ceilCol": [176, 182, 188], "ceilMat": "SmoothPlastic",
            "roofCol": [64, 70, 78], "roofMat": "Metal",
            "dadoCol": [64, 104, 138], "dadoMat": "SmoothPlastic", "dadoH": 3.2,
            "doorW": 16.0, "doorH": 9.0,
        },
        "lights": [
            {"type": "Point", "pos": [-10.0, 11.2, -3.0], "b": 0.28, "r": 32, "col": [230, 238, 248]},
            {"type": "Point", "pos": [10.0, 11.2, -3.0], "b": 0.28, "r": 32, "col": [230, 238, 248]},
            {"type": "Spot", "pos": [-14.0, 13.8, -10.0], "b": 1.05, "r": 26, "ang": 104, "col": [234, 242, 250]},
            {"type": "Spot", "pos": [0.0, 13.8, -10.0], "b": 1.05, "r": 26, "ang": 104, "col": [234, 242, 250]},
            {"type": "Spot", "pos": [14.0, 13.8, -10.0], "b": 1.05, "r": 26, "ang": 104, "col": [234, 242, 250]},
            {"type": "Spot", "pos": [-14.0, 13.8, 4.0], "b": 1.05, "r": 26, "ang": 104, "col": [234, 242, 250]},
            {"type": "Spot", "pos": [0.0, 13.8, 4.0], "b": 1.05, "r": 26, "ang": 104, "col": [234, 242, 250]},
            {"type": "Spot", "pos": [14.0, 13.8, 4.0], "b": 1.05, "r": 26, "ang": 104, "col": [234, 242, 250]},
            {"type": "Spot", "pos": [1.0, 8.8, -1.0], "b": 1.15, "r": 14, "ang": 96, "col": [240, 246, 252]},
        ],
        "signs": [
            {"kind": "Facade", "y": 12.4, "tag": "ТИР 3 · R&D КЛАСС 7", "title": "ЧИСТАЯ ТЕХНОЛАБОРАТОРИЯ", "sub": "54×40 · ESD + климат · 0% брак пыли"},
            {"kind": "Wall", "pos": [0.0, 9.6, 11.32], "size": [6.8, 1.3, 0.08], "face": "Back", "bg": [34, 62, 92], "col": [228, 240, 250],
             "title": "ISO CLASS 7 · ESD CLEANROOM", "body": "ШЛЮЗ · КОНТРОЛЬ ПЫЛИ И СТАТИКИ"},
            {"kind": "Wall", "pos": [-18.5, 8.8, -19.45], "size": [4.4, 1.5, 0.08], "face": "Back", "bg": [220, 228, 236], "col": [34, 62, 92],
             "title": "КЛИМАТ-КОНТРОЛЬ", "body": "22.0°C · 45% RH · HEPA H14 OK"},
        ],
        "markers": {
            "SpawnAnchor": [0.0, 0.6, 15.5], "WorkbenchAnchor": [14.5, 0.6, -14.5],
            "SecondBenchAnchor": [22.0, 0.6, 0.0], "OrderPCAnchor": [-22.0, 0.6, 4.5],
            "ToolCartAnchor": [22.5, 0.6, -14.5], "BreakerAnchor": [-11.0, 4.8, -19.0],
            "StorageAnchor": [23.8, 0.6, 11.5],
            "MenuCamPos": [16.0, 8.5, 10.0], "MenuCamFocus": [-4.0, 3.8, -6.0],
        },
    }
    return export_garage(kit, "Tier3_CleanTechLab", meta)


def build_g9_showroom():
    """54x16.5x40 TechPark Flagship Showroom + Studio divided by full glass wall, 4 museum brass vitrines, acoustic baffles."""
    cx, cz, w, h, d = 200.0, -140.0, 54.0, 16.5, 40.0
    hw, hd = w * 0.5, d * 0.5
    kit = GarageKit("G9")

    # Panoramic Storefront Curtain Wall at front (z=hd-0.35), flanking central open portal x=-6..6
    for sx in (-16.5, 16.5):
        kit.box("StorefrontMullions", "MatteBlack", (sx, 5.6, hd - 0.35), (21.0, 10.0, 0.28), bevel=0.015)
        kit.box("StorefrontGlass", "ClearGlass", (sx, 5.6, hd - 0.35), (19.6, 9.2, 0.10), bevel=0.005)
    for mx in (-24.0, -18.0, -12.0, -6.2, 6.2, 12.0, 18.0, 24.0):
        kit.box("StorefrontMullions", "Brass", (mx, 5.6, hd - 0.32), (0.28, 10.2, 0.34), bevel=0.01)

    # Walnut Showroom Floor Inlay (z=2.5..18.5) + Reception Feature Slats
    kit.box("WalnutFloor", "Walnut", (0.0, 0.625, 10.5), (51.0, 0.05, 16.0), bevel=0.01)
    for sx in range(18):
        kit.box("WallSlats", "Walnut", (-23.0 + sx * 0.72, 6.2, 5.65), (0.28, 10.8, 0.20), bevel=0.01)

    # Floor-to-Ceiling Glass Studio Divider at z=-0.5 with wide open center archway x=-4.5..4.5
    for gx in (-15.5, 15.5):
        kit.box("DividerFrame", "MatteBlack", (gx, 7.2, -0.5), (22.0, 13.2, 0.28), bevel=0.015)
        kit.box("DividerGlass", "ClearGlass", (gx, 6.8, -0.5), (20.8, 11.8, 0.12), bevel=0.005)
        kit.box("DividerBrass", "Brass", (gx, 0.85, -0.5), (22.0, 0.5, 0.32), bevel=0.01)
    kit.box("DividerFrame", "MatteBlack", (0.0, 12.6, -0.5), (9.4, 2.4, 0.32), bevel=0.015)

    # Front-Left Walnut & Brass Reception Counter + Backdrop
    kit.box("RecepCounter", "Walnut", (-16.5, 2.2, 9.5), (8.2, 3.2, 2.1), bevel=0.03)
    kit.box("RecepTop", "MatteBlack", (-16.5, 3.9, 9.5), (8.6, 0.20, 2.5), bevel=0.025)
    kit.box("RecepBrass", "Brass", (-16.5, 0.82, 9.5), (8.4, 0.44, 2.3), bevel=0.015)
    kit.box("RecepBackdrop", "MatteBlack", (-16.5, 6.2, 5.95), (7.6, 2.6, 0.18), bevel=0.02)

    # Front-Right Designer Client Lounge (L-Sofa, Coffee Table, Rug, Planters)
    kit.box("LoungeRug", "BurgundyRug", (16.5, 0.66, 11.2), (10.8, 0.04, 8.6), bevel=0.01)
    kit.box("LoungeSofa", "DarkFabric", (17.2, 1.38, 14.2), (7.8, 1.48, 2.5), bevel=0.05)
    kit.box("LoungeSofa", "DarkFabric", (17.2, 2.58, 15.15), (7.8, 1.48, 0.6), bevel=0.04)
    kit.box("LoungeSofa", "DarkFabric", (20.3, 1.38, 10.6), (2.4, 1.48, 4.8), bevel=0.05)
    kit.box("CoffeeTable", "Walnut", (15.8, 1.75, 10.2), (4.2, 0.18, 2.4), bevel=0.025)
    kit.box("CoffeeLegs", "Brass", (14.2, 1.18, 9.4), (0.16, 1.08, 0.16), bevel=0.01)
    kit.box("CoffeeLegs", "Brass", (17.4, 1.18, 9.4), (0.16, 1.08, 0.16), bevel=0.01)
    kit.box("CoffeeLegs", "Brass", (14.2, 1.18, 11.0), (0.16, 1.08, 0.16), bevel=0.01)
    kit.box("CoffeeLegs", "Brass", (17.4, 1.18, 11.0), (0.16, 1.08, 0.16), bevel=0.01)
    for px, pz in ((11.2, 15.2), (22.6, 15.2)):
        kit.box("Planters", "MatteBlack", (px, 1.65, pz), (1.7, 2.0, 1.7), bevel=0.03)
        kit.sphere("Foliage", "Foliage", (px, 3.45, pz), 1.15, segs=12, rings=8)

    # 4 Museum Brass-and-Glass Product Vitrines (open interior y=3.95..6.35 for mounted hardware models!)
    for vx, vz in ((-8.5, 8.0), (-3.0, 5.2), (3.0, 5.2), (8.5, 8.0)):
        kit.box("VitrinePlinth", "MatteBlack", (vx, 2.20, vz), (2.4, 3.2, 2.4), bevel=0.03)
        kit.box("VitrineCollar", "Brass", (vx, 3.86, vz), (2.56, 0.14, 2.56), bevel=0.015)
        kit.box("VitrineCap", "Brass", (vx, 6.50, vz), (2.56, 0.16, 2.56), bevel=0.015)
        for dx in (-1.16, 1.16):
            for dz in (-1.16, 1.16):
                kit.box("VitrinePosts", "Brass", (vx + dx, 5.18, vz + dz), (0.09, 2.55, 0.09), bevel=0.008)
        # 4 separate ClearGlass panes so interior stays hollow & crystal clear
        kit.box("VitrineGlass", "ClearGlass", (vx, 5.18, vz - 1.14), (2.22, 2.50, 0.06), bevel=0.004)
        kit.box("VitrineGlass", "ClearGlass", (vx, 5.18, vz + 1.14), (2.22, 2.50, 0.06), bevel=0.004)
        kit.box("VitrineGlass", "ClearGlass", (vx - 1.14, 5.18, vz), (0.06, 2.50, 2.22), bevel=0.004)
        kit.box("VitrineGlass", "ClearGlass", (vx + 1.14, 5.18, vz), (0.06, 2.50, 2.22), bevel=0.004)

    # FLOORPLAN I (Rear Engineering Studio, z < -1): 2 Flagship Studio Benches + Executive PC + Rack
    build_custom_workbench(kit, "StudioBenchL", (-11.0, 0.0, -11.5), yaw_deg=0, style="studio")
    build_custom_workbench(kit, "StudioBenchR", (11.0, 0.0, -11.5), yaw_deg=0, style="studio")
    build_custom_pc(kit, "ExecPC", (-21.5, 0.0, -8.0), yaw_deg=90, style="studio")
    build_tool_chest(kit, "StudioChestL", (-1.5, 0.0, -14.5), yaw_deg=0, chest_fin="MatteBlack")
    build_tool_chest(kit, "StudioChestR", (20.5, 0.0, -14.5), yaw_deg=0, chest_fin="MatteBlack")
    build_storage_rack(kit, "StudioRack", (24.0, 0.0, -7.5), yaw_deg=0, width=7.2, height=7.2, tiers=4, style="wood")
    build_breaker_box(kit, "Breaker", (-1.5, 4.8, -hd + 0.65), yaw_deg=0, big=True)

    # Unique Ventilation #9: Architectural Walnut Acoustic Ceiling Baffles concealing Linear HVAC Slot-Diffuser Tracks
    for bz in range(-15, 18, 3):
        kit.box("AcousticBaffles", "Walnut", (0.0, 14.2, float(bz)), (w - 3.0, 1.35, 0.24), bevel=0.015)
    for tx in (-14.0, 0.0, 14.0):
        kit.box("SlotDiffusers", "MatteBlack", (tx, 14.9, -1.0), (0.85, 0.35, d - 6.0), bevel=0.015)
        kit.box("SlotTrim", "Brass", (tx, 14.70, -1.0), (0.95, 0.08, d - 6.0), bevel=0.01)
    # Recessed Warm Architectural Strip Lights between baffles
    for lx in (-14.0, 14.0):
        for lz in (-10.0, 8.0):
            kit.box("CoveBulbs", "WarmBulb", (lx, 14.75, lz), (5.5, 0.06, 0.45), bevel=0.005)

    meta = {
        "worldCenterXZ": [cx, cz], "width": w, "height": h, "depth": d,
        "orientCheck": {"meshA": "G9_RecepCounter_Walnut", "meshB": "G9_StudioBenchR_Brass"},
        "shell": {
            "floorCol": [78, 74, 70], "floorMat": "Concrete",
            "wallCol": [196, 192, 186], "wallMat": "SmoothPlastic",
            "ceilCol": [52, 50, 48], "ceilMat": "SmoothPlastic",
            "roofCol": [44, 44, 48], "roofMat": "Metal",
            "dadoCol": [116, 82, 54], "dadoMat": "Wood", "dadoH": 3.6,
            "doorW": 24.0, "doorH": 10.5,
        },
        "lights": [
            {"type": "Point", "pos": [0.0, 11.5, 9.0], "b": 0.34, "r": 34, "col": [255, 228, 192]},
            {"type": "Point", "pos": [0.0, 11.5, -10.0], "b": 0.34, "r": 34, "col": [255, 228, 192]},
            {"type": "Spot", "pos": [-14.0, 13.4, 8.0], "b": 1.25, "r": 26, "ang": 104, "col": [255, 226, 188]},
            {"type": "Spot", "pos": [14.0, 13.4, 8.0], "b": 1.25, "r": 26, "ang": 104, "col": [255, 226, 188]},
            {"type": "Spot", "pos": [-11.0, 13.4, -10.0], "b": 1.25, "r": 26, "ang": 104, "col": [255, 226, 188]},
            {"type": "Spot", "pos": [11.0, 13.4, -10.0], "b": 1.25, "r": 26, "ang": 104, "col": [255, 226, 188]},
            {"type": "Spot", "pos": [-11.0, 6.2, -11.0], "b": 1.40, "r": 12, "ang": 94, "col": [255, 232, 200]},
            {"type": "Spot", "pos": [11.0, 6.2, -11.0], "b": 1.40, "r": 12, "ang": 94, "col": [255, 232, 200]},
            {"type": "Spot", "pos": [-8.5, 6.3, 8.0], "b": 1.35, "r": 8, "ang": 75, "col": [255, 238, 210]},
            {"type": "Spot", "pos": [-3.0, 6.3, 5.2], "b": 1.35, "r": 8, "ang": 75, "col": [255, 238, 210]},
            {"type": "Spot", "pos": [3.0, 6.3, 5.2], "b": 1.35, "r": 8, "ang": 75, "col": [255, 238, 210]},
            {"type": "Spot", "pos": [8.5, 6.3, 8.0], "b": 1.35, "r": 8, "ang": 75, "col": [255, 238, 210]},
        ],
        "signs": [
            {"kind": "Facade", "y": 13.2, "tag": "ТИР 3 · ФЛАГМАН", "title": "ШОУРУМ-СТУДИЯ В ТЕХНОПАРКЕ", "sub": "54×40 · витрины + студия · +20% оплата и престиж"},
            {"kind": "Wall", "pos": [-16.5, 6.2, 6.08], "size": [6.8, 2.0, 0.08], "face": "Back", "bg": [26, 26, 28], "col": [232, 198, 124],
             "title": "TECH FOUNDRY", "body": "ФЛАГМАНСКАЯ ИНЖЕНЕРНАЯ СТУДИЯ"},
        ],
        "markers": {
            "SpawnAnchor": [0.0, 0.6, 15.5], "WorkbenchAnchor": [-11.0, 0.6, -11.5],
            "SecondBenchAnchor": [11.0, 0.6, -11.5], "OrderPCAnchor": [-21.5, 0.6, -8.0],
            "ToolCartAnchor": [-1.5, 0.6, -14.5], "BreakerAnchor": [-1.5, 4.8, -19.0],
            "StorageAnchor": [24.0, 0.6, -7.5],
            "MenuCamPos": [16.0, 8.2, 15.0], "MenuCamFocus": [-4.0, 3.8, -6.0],
        },
    }
    return export_garage(kit, "Tier3_TechParkShowroom", meta)


if __name__ == "__main__":
    build_g7_hangar()
    build_g8_clean_lab()
    build_g9_showroom()
