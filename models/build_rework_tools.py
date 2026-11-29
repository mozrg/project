"""Build the three bench tool sets in millimetres; each handpiece starts at its tip."""
import bpy
import json
import math
from pathlib import Path
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
out = Path(__file__).parent
palette = {"steel": (.42,.46,.48), "tin": (.72,.74,.72), "rubber": (.055,.062,.068),
           "teal": (.08,.29,.29), "blue": (.12,.20,.31), "amber": (.70,.32,.07),
           "screen": (.035,.085,.10), "green": (.25,.65,.45)}
layout = []

def finish(obj, name, color):
    obj.name = group + "_" + name
    mat = bpy.data.materials.get(color) or bpy.data.materials.new(color)
    mat.diffuse_color = (*palette[color], 1)
    obj.data.materials.append(mat)
    pts = [obj.matrix_world @ Vector(p) for p in obj.bound_box]
    lo, hi = [Vector([op(p[i] for p in pts) for i in range(3)]) for op in (min,max)]
    mid, size = (hi+lo)/2, hi-lo
    layout.append(dict(group=group,name=name,mesh=obj.name,center=[mid.x,mid.z,-mid.y],
                       size=[size.x,size.z,size.y],color=[round(255*v) for v in palette[color]]))
    obj.location.y += offset

def turn(name, rings, color):
    n = 32
    verts = [(x,r*math.cos(i*math.tau/n),r*math.sin(i*math.tau/n)) for x,r in rings for i in range(n)]
    faces = [[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(len(rings)-1) for i in range(n)]
    faces += [list(reversed(range(n))),list(range(len(verts)-n,len(verts)))]
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    for p in mesh.polygons: p.use_smooth=len(p.vertices)==4
    bpy.context.view_layer.update()
    finish(obj,name,color)

def block(name, pos, size, bevel, color):
    bpy.ops.mesh.primitive_cube_add(size=1,location=pos)
    obj=bpy.context.object
    obj.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    mod=obj.modifiers.new("Edge radii","BEVEL")
    mod.width=bevel
    mod.segments=3
    bpy.ops.object.modifier_apply(modifier=mod.name)
    finish(obj,name,color)

for index, group in enumerate(("MainsIron","StationPencil","AirHandpiece")):
    offset=index*180
    if group=="AirHandpiece":
        # Return through the bore to form an open nozzle and a recessed bore floor.
        turn("IronTip",[(10,2.7),(0,2.7),(0,3.4),(13,3.4),(19,7.2),(30,7.2)],"steel")
        turn("HeaterTube",[(29,7),(32,9.0),(72,10),(78,11)],"tin")
        turn("HeatGuard",[(76,11),(79,13),(82,13),(83,12),(86,12),(87,13),(90,13),(93,12)],"rubber")
        turn("Grip",[(91,12),(100,15),(120,16),(155,14.6),(179,12),(189,10)],"blue")
        block("AirSwitch",(132,0,15),(16,7,4),1,"amber")
        turn("StrainRelief",[(186,9),(192,10),(198,8),(205,7),(216,4.8)],"rubber")
    elif group=="MainsIron":
        turn("IronTip",[(0,.18),(1,.38),(7,1.15),(15,2.2),(24,2.2)],"tin")
        turn("HeaterTube",[(23,2.4),(25,4.1),(54,4.1),(57,4.8),(65,4.8)],"steel")
        turn("FingerGuard",[(63,4.6),(66,10),(70,10),(74,7.5)],"rubber")
        turn("Grip",[(72,7.3),(79,8.4),(104,9.4),(130,8.6),(145,6.3)],"blue")
        turn("StrainRelief",[(144,6),(148,5.8),(160,4.2),(167,2.3)],"rubber")
    else:
        turn("IronTip",[(0,.07),(.4,.20),(5,.62),(10,1.35)],"tin")
        turn("Cartridge",[(9.8,1.35),(12,1.8),(31,1.8),(34,2.9),(37,2.9)],"steel")
        turn("FingerGrip",[(36,3),(39,5.6),(42,5.7)]+[(44+i,4.9+.16*math.cos(i*math.pi)) for i in range(30)]+[(79,4.6)],"rubber")
        turn("Body",[(78,4.6),(83,5.1),(114,4.9),(124,3.3)],"teal")
        turn("StrainRelief",[(123,3.2),(128,3.3),(140,1.7)],"rubber")

for index, group in enumerate(("MainsRest","PencilBase","AirBase")):
    offset=600+index*210
    if group=="MainsRest":
        block("Foot",(0,0,4),(100,78,8),3,"rubber")
        for i,x in enumerate((-25,25)):
            for j,y in enumerate((-10,10)):
                block(f"Fork{i}{j}",(x,y,16),(7,7,23),3,"steel")
    else:
        air=group=="AirBase"
        w,d,h=(151,133,83) if air else (111,105,57)
        block("Feet",(0,0,3),(w-11,d-10,6),2,"rubber")
        block("Chassis",(0,0,h/2+5),(w,d,h),5,"blue" if air else "teal")
        block("Fascia",(0,-d/2,h*.53),(w-8,4,h-10),3,"rubber")
        block("Display",(-w*.17,-d/2-2,h*.64),(w*.48,3,h*.36),1,"screen")
        for i in range(2 if air else 1):
            block("Dial"+str(i),(w*.26,-d/2-5,h*(.75-i*.39)),(16,10,15),4,"amber" if air else "teal")
        for i in range(6):
            block("Vent"+str(i),(w/2, -d*.21+i*8,h*.55),(2,3,h*.45),1,"rubber")

bpy.context.scene.unit_settings.system="METRIC"
bpy.context.scene.unit_settings.scale_length=.001
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/"rework_tools.blend"))
bpy.ops.export_scene.gltf(filepath=str(out/"rework_tools.glb"),export_format="GLB")
(out/"rework_tools.json").write_text(json.dumps(layout,indent=1))
