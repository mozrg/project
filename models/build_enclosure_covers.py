"""Build original enclosure covers in board-local studs (X, up, depth)."""
import json
import math
import os
from pathlib import Path
import bpy

out = Path(__file__).parent
bpy.ops.wm.read_factory_settings(use_empty=True)
palette = {
    "alloy": (155, 164, 171), "graphite": (48, 57, 64), "inset": (28, 34, 39),
    "ivory": (213, 212, 198), "steel": (108, 119, 126), "teal": (63, 122, 122),
    "amber": (226, 167, 69), "olive": (80, 94, 75), "light": (167, 220, 198),
}
kits = {}
mats = {}
for key, rgb in palette.items():
    mat = bpy.data.materials.new(key)
    mat.diffuse_color = [((c / 255 + 0.055) / 1.055) ** 2.4 for c in rgb] + [1]
    mats[key] = mat

def piece(name, center, size, finish, shape="Block", axis="Y", yaw=0):
    x, y, z = center
    sx, sy, sz = size
    if shape == "Cylinder":
        bpy.ops.mesh.primitive_cylinder_add(vertices=48)
    else:
        bpy.ops.mesh.primitive_cube_add()
    obj = bpy.context.object
    obj.name = kit + "_" + name
    if shape == "Cylinder" and axis == "X":
        obj.rotation_euler.y = math.pi / 2

        # Set scale in local axes for an axial cylinder.
        obj.scale = (sy / 2, sz / 2, sx / 2)
    elif shape == "Cylinder" and axis == "Z":
        obj.rotation_euler.x = math.pi / 2
        obj.scale = (sx / 2, sy / 2, sz / 2)
    else:
        obj.scale = (sx / 2, sz / 2, sy / 2)
    obj.rotation_euler.z += math.radians(yaw)
    obj.location = (x + len(kits) * 3.7, -z, y)
    obj.data.materials.append(mats[finish])
    kits[kit].append([name, center, size, palette[finish], shape, axis, yaw, finish])

def box(name, x,y,z, w,h,d, finish, yaw=0):
    piece(name,(x,y,z),(w,h,d),finish,yaw=yaw)

def drum(name,x,y,z,w,h,d,finish,axis="Y"):
    piece(name,(x,y,z),(w,h,d),finish,"Cylinder",axis)

kit = "Case_Powerbank"
kits[kit] = []
# A shallow drawn-metal lid with elliptical ends matching the shell rim.
box("Sleeve",0,.464,0,2.43,.082,1.70,"alloy")
for side in (-1,1):
    for i in range(20):
        t = (i + 0.5) / 20
        box("RolledEnd",side*(1.215+.165*t),.464,0,.165/20,.082,1.70*math.sqrt(1-t*t),"alloy")
box("ChargeWindow",.72,.510,0,.18,.015,.61,"inset")
for i in range(4):
    box("ChargeSegment",.72,.522,-.195+i*.13,.098,.012,.058,"light")

kit = "Case_AudioAmp"
kits[kit] = []
box("HeatSpreader",0,.466,0,2.65,.09,1.71,"graphite")
for i in range(15):
    x = -.92 + i*.132
    box("CoolingFin",x,.572,0,.052,.13,1.12,"steel")
drum("VolumeSkirt",-.64,.247,.926,.39,.39,.15,"inset","Z")
drum("VolumeKnob",-.64,.247,1.015,.32,.32,.10,"alloy","Z")
box("KnobIndex",-.64,.354,1.068,.021,.079,.009,"inset")

kit = "Case_MiniUPS"
kits[kit] = []
box("BatteryHatch",-.44,.480,0,1.76,.09,1.69,"ivory")
box("VentEdge",1.26,.480,0,.14,.09,1.69,"olive")
for side in (-1,1):
    box("VentRail",.82,.480,side*.724,.78,.09,.24,"olive")
for i in range(9):
    box("Louvre",.461+i*.087,.497,0,.049,.112,1.23,"olive")
box("StatusWindow",-.67,.533,-.36,.64,.021,.19,"inset")
for i in range(3):
    drum("StatusLamp",-.86+.18*i,.553,-.36,.068,.025,.068,"light")

kit = "Case_GaN100W"
kits[kit] = []
box("UpperShell",-.19,.589,0,2.26,.32,1.66,"ivory")
box("ConnectorCap",1.13,.589,0,.39,.32,1.66,"graphite")
for z in (-.31,.31):
    box("OutletBezel",1.335,.51,z,.029,.144,.33,"steel")
    box("OutletRecess",1.353,.51,z,.012,.082,.256,"inset")
    drum("PlugPin",-1.62,.295,z,.67,.094,.094,"alloy","X")
    drum("Insulator",-1.39,.295,z,.23,.12,.12,"graphite","X")

kit = "Case_DroneFC"
kits[kit] = []
for side in (-1,1):
    box("DiagonalGuard",0,.462,0,2.52,.047,.105,"graphite",side*29.8)
    for z in (-.62,.62):
        drum("Isolator",side*1.08,.449,z,.218,.065,.218,"teal")
drum("GuardHub",0,.494,0,.36,.055,.36,"graphite")
box("OrientationMark",.045,.526,0,.13,.012,.031,"amber")

bpy.ops.export_scene.gltf(filepath=str(out / "enclosure_covers.glb"),export_format="GLB")
Path(os.environ["TEMP"],"tech_foundry_covers.json").write_text(json.dumps(kits))


