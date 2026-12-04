"""Render preview frames / video of the walking T-rex (.blend from animar_trex.py).
  blender -b esqueleto-t-rex-caminando.blend --python render_preview.py -- <salida> <frames|video> [cam]
"""
import bpy, sys, math
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
out, mode = argv[0], argv[1]
camname = argv[2] if len(argv) > 2 else 'side'
sc = bpy.context.scene

bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.06))
ground = bpy.context.object
m = bpy.data.materials.new('suelo'); m.use_nodes = True
m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.09, 0.085, 0.08, 1)
m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
ground.data.materials.append(m)

cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam)
if camname == 'side':
    cam.location = (0.4, -17.5, 2.6); target = Vector((0.4, 0, 2.2)); cam.data.lens = 40
else:
    cam.location = (-11, -11, 4.5); target = Vector((0, 0, 2.0)); cam.data.lens = 35
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam

sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 4; sun.data.angle = math.radians(3)
sun.rotation_euler = (math.radians(55), math.radians(-20), math.radians(-35))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.16, 0.17, 0.19, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.8

sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = (960, 540) if mode == 'frames' else (1280, 720)
if mode == 'frames':
    sc.render.image_settings.file_format = 'PNG'
    for f in (0, 6, 12, 18, 24, 30, 36, 42):
        sc.frame_set(f); sc.render.filepath = f'{out}_{f:02d}.png'
        bpy.ops.render.render(write_still=True)
else:
    # secuencia PNG de un ciclo (el bucle se arma con ffmpeg; el encoder interno se cae en -b)
    sc.render.image_settings.file_format = 'PNG'
    for f in range(sc.frame_start, sc.frame_end):                     # render(animation=True) se cae en -b
        sc.frame_set(f); sc.render.filepath = f'{out}_{f:04d}.png'
        bpy.ops.render.render(write_still=True)
print('RESULT done', sc.render.engine)
