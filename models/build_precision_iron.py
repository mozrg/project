import bpy,math
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
def turn(name,rings,color):
    n=32; verts=[(x/280,r*math.cos(i*math.tau/n)/280,r*math.sin(i*math.tau/n)/280) for x,r in rings for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rings)-1) for i in range(n)]
    faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
    for p in mesh.polygons:p.use_smooth=len(p.vertices)==4
    mat=bpy.data.materials.new(name);mat.diffuse_color=(*color,1);mesh.materials.append(mat)
turn("IronTip",[(0,.05),(.12,.18),(.40,.23),(3,.47),(9.5,1.35)],(.46,.48,.49))
turn("Cartridge",[(9.5,1.35),(11,1.65),(27,1.65),(29,2.35),(39,2.35)],(.25,.28,.29))
turn("Collet",[(37,2.6),(39,3.7),(43,3.7),(44,3.3)],(.15,.18,.20))
turn("Grip",[(43,3.3),(45,5.0),(47,5.5)]+[(49+i*.9,4.8+.20*math.cos(i*math.pi)) for i in range(32)]+[(84,4.4)],(.06,.12,.12))
turn("Barrel",[(80,4.4),(85,4.8),(118,4.5),(127,3.6)],(.11,.14,.15))
turn("CordBoot",[(127,3.6),(132,3),(142,2.0),(146,1.55)],(.04,.045,.046))
bpy.ops.export_scene.gltf(filepath=str(Path(__file__).parent/'precision_iron.glb'),export_format='GLB')
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.28;bpy.context.scene.unit_settings.length_unit='MILLIMETERS'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).parent/'precision_iron.blend'))
