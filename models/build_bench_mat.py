"""Original silicone service mat. Dimensions are in millimetres."""
import bpy
from pathlib import Path

out = Path(__file__).parent
bpy.ops.wm.read_factory_settings(use_empty=True)
layers = {}

def pad(layer, x, y, z, width, depth, height, radius):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
    obj = bpy.context.object
    obj.dimensions = (width, depth, height)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bevel = obj.modifiers.new("Mould radius", "BEVEL")
    bevel.width = radius
    bevel.segments = 4
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    layers.setdefault(layer, []).append(obj)

pad("Backing", 0, 0, -12.12, 926, 612, 19.76, 9)
pad("WorkFace", 0, -12, -1.12, 913, 558, 2.24, .65)
# Rear screw pockets share a floor with the mat. All dividers stay outside the assembly area.
pad("PocketFloor", 0, 284, -.2, 901, 34, 1.6, .7)
for y in (266, 302):
    pad("Lip", 0, y, 1.2, 905, 3.6, 4.4, 1.7)
for x in (-450, -365, -280, -195, -110, 30, 170, 310, 450):
    pad("Lip", x, 284, 1.2, 3.6, 36, 4.4, 1.7)
# Metre-scale accuracy: centimetre divisions, longer every fifth mark.
for i in range(89):
    length = 10 if i % 5 == 0 else 5
    pad("Scale", -440 + 10*i, -290 + length/2, .14, 1.2, length, .28, .1)

colors = {"Backing": (.022,.085,.125), "WorkFace": (.035,.16,.22),
          "PocketFloor": (.026,.115,.165), "Lip": (.052,.20,.265), "Scale": (.16,.34,.39)}
for name, items in layers.items():
    bpy.ops.object.select_all(action="DESELECT")
    for obj in items:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = items[0]
    bpy.ops.object.join()
    obj = bpy.context.object
    obj.name = obj.data.name = name
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*colors[name], 1)
    obj.data.materials.append(mat)
bpy.context.scene.unit_settings.system = "METRIC"
bpy.context.scene.unit_settings.scale_length = .001
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out / "bench_mat.blend"))
bpy.ops.export_scene.gltf(filepath=str(out / "bench_mat.glb"), export_format="GLB")
