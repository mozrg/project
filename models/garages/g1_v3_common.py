"""Shared constants, flat-PBR CAD finishes, and kit for Tier1_ConcreteGSK V3."""

import math
from pathlib import Path
import sys

import bmesh

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import hq_garage_kit as hq
from hq_garage_kit import HQGarageKit, chamfered_rect, circle, export_hq_garage, rot_y

# Compact 26 x 22 x 11.8 garage bounds (local to CX=70.0, CZ=0.0)
W, H, D = 26.0, 12.40, 22.0
FLOOR_Y = 0.60
CEIL_Y = 11.80
WALL_L = -12.60
WALL_R = +12.60
WALL_B = -10.60
WALL_F = +10.60


class SeparateRegionKit(HQGarageKit):
    """Keeps every (region, finish) pair as its own crisp named mesh."""

    def batch(self, region, finish):
        key = (region, finish)
        if key not in self.meshes:
            self.meshes[key] = bmesh.new()
        return self.meshes[key]


def register_v3_finishes():
    hq.FINISHES.update({
        "OakPlank":       {"rgb": (146, 102, 62),  "metal": 0.00, "rough": 0.58, "rbxMat": "WoodPlanks"},
        "SteelCharcoal":  {"rgb": (48, 53, 59),    "metal": 0.60, "rough": 0.44, "rbxMat": "Metal"},
        "OliveSteel":     {"rgb": (68, 88, 60),    "metal": 0.36, "rough": 0.50, "rbxMat": "Metal"},
        "TealHammer":     {"rgb": (52, 84, 102),   "metal": 0.34, "rough": 0.48, "rbxMat": "Metal"},
        "GalvMetal":      {"rgb": (164, 170, 176), "metal": 0.72, "rough": 0.36, "rbxMat": "Metal"},
        "Gunmetal":       {"rgb": (68, 74, 80),    "metal": 0.65, "rough": 0.42, "rbxMat": "Metal"},
        "CastIron":       {"rgb": (118, 122, 118), "metal": 0.48, "rough": 0.68, "rbxMat": "Metal"},
        "RedEnamel":      {"rgb": (168, 40, 34),   "metal": 0.24, "rough": 0.40, "rbxMat": "Metal"},
        "AlumTrim":       {"rgb": (186, 192, 198), "metal": 0.80, "rough": 0.28, "rbxMat": "Metal"},
        "CopperCoil":     {"rgb": (176, 106, 58),  "metal": 0.78, "rough": 0.32, "rbxMat": "Metal"},
        "RubberDark":     {"rgb": (28, 30, 34),    "metal": 0.00, "rough": 0.88, "rbxMat": "Fabric"},
        "FabricCharcoal": {"rgb": (42, 46, 52),    "metal": 0.00, "rough": 0.84, "rbxMat": "Fabric"},
        "CrateWood":      {"rgb": (152, 120, 82),  "metal": 0.00, "rough": 0.76, "rbxMat": "WoodPlanks"},
        "CorkMat":        {"rgb": (158, 118, 74),  "metal": 0.00, "rough": 0.86, "rbxMat": "Fabric"},
        "Brass":          {"rgb": (196, 160, 72),  "metal": 0.82, "rough": 0.30, "rbxMat": "Metal"},
        "SlateCase":      {"rgb": (58, 64, 72),    "metal": 0.25, "rough": 0.46, "rbxMat": "Metal"},
        "CreamDial":      {"rgb": (214, 210, 192), "metal": 0.00, "rough": 0.55, "rbxMat": "SmoothPlastic"},
        "CeramicWhite":   {"rgb": (228, 226, 220), "metal": 0.00, "rough": 0.24, "rbxMat": "SmoothPlastic"},
        "PCBGreen":       {"rgb": (28, 96, 52),    "metal": 0.12, "rough": 0.42, "rbxMat": "SmoothPlastic"},
        "GlassSmoked":    {"rgb": (140, 172, 196), "metal": 0.05, "rough": 0.10, "rbxMat": "Glass", "alpha": 0.24, "trans": 0.72, "double": True},
        "ScreenDark":     {"rgb": (20, 26, 34),    "metal": 0.08, "rough": 0.22, "rbxMat": "SmoothPlastic"},
        "ESDTeal":        {"rgb": (34, 84, 98),    "metal": 0.00, "rough": 0.76, "rbxMat": "SmoothPlastic"},
        "LEDGreen":       {"rgb": (64, 210, 108),  "metal": 0.00, "rough": 0.20, "rbxMat": "Neon", "emissive": 0.90},
        "LEDRed":         {"rgb": (214, 58, 48),   "metal": 0.00, "rough": 0.20, "rbxMat": "Neon", "emissive": 0.90},
        "LEDBlue":        {"rgb": (72, 192, 245),  "metal": 0.00, "rough": 0.20, "rbxMat": "Neon", "emissive": 0.90},
        "WarmGlow":       {"rgb": (244, 212, 162), "metal": 0.00, "rough": 0.20, "rbxMat": "Neon", "emissive": 0.95},
        "YellowBin":      {"rgb": (208, 164, 38),  "metal": 0.04, "rough": 0.45, "rbxMat": "SmoothPlastic"},
        "BlueBin":        {"rgb": (48, 106, 176),  "metal": 0.04, "rough": 0.45, "rbxMat": "SmoothPlastic"},
        "RedBin":         {"rgb": (178, 46, 46),   "metal": 0.04, "rough": 0.45, "rbxMat": "SmoothPlastic"},
        "GreenBin":       {"rgb": (52, 142, 74),   "metal": 0.04, "rough": 0.45, "rbxMat": "SmoothPlastic"},
        "WireYellow":     {"rgb": (214, 172, 36),  "metal": 0.00, "rough": 0.50, "rbxMat": "SmoothPlastic"},
        "WireBlue":       {"rgb": (42, 104, 196),  "metal": 0.00, "rough": 0.50, "rbxMat": "SmoothPlastic"},
    })
    return hq.FINISHES


def base_meta(orient_check):
    return {
        "worldCenterXZ": [70.0, 0.0],
        "width": W,
        "height": H,
        "depth": D,
        "orientCheck": orient_check,
        "shell": {},
        "lights": {},
        "signs": {},
        "markers": {},
    }
