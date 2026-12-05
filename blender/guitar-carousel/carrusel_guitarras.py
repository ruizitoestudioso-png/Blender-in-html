"""Studio carousel of the three guitars (clásica, eléctrica, Midnight), as a seamless loop.

  blender -b --factory-startup --python carrusel_guitarras.py -- <carpeta-glb> <carpeta-salida> [preview|frames]

<carpeta-glb> holds clasica.glb, electrica.glb and midnight.glb (the "Descargar GLB" of each page).
Saves <salida>/carrusel-guitarras.blend; "preview" renders a few stills, "frames" renders every frame
as PNG (render(animation=True) crashes Blender 5.3 in -b, so frames are rendered one by one and the
MP4 is assembled with ffmpeg).
"""
import bpy, sys, os, math
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = argv[0], argv[1]
MODE = argv[2] if len(argv) > 2 else 'preview'
os.makedirs(OUT, exist_ok=True)

FPS = 30
HOLD, MOVE = 45, 45                   # frames resting on each guitar, frames turning to the next
SEG = HOLD + MOVE
FRAMES = 3 * SEG                      # 270 frames = 9 s, loops seamlessly
R = 1.15                              # carousel radius (m)
PED_H = 0.09                          # pedestal height

GUITARS = [('clasica', 'Clásica'), ('electrica', 'Eléctrica'), ('midnight', 'Midnight')]

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 0, FRAMES - 1


# ── materials ────────────────────────────────────────────────────────────────────────────────
def principled(mat):
    return next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def material(name, color, rough=0.5, metal=0.0, emit=None, strength=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = principled(m)
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if coat:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = 0.05
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = strength
    return m


def gradient_floor_material():
    """Glossy dark floor that fades into the backdrop with distance from the centre."""
    m = bpy.data.materials.new('Suelo estudio'); m.use_nodes = True
    nt = m.node_tree; b = principled(m)
    b.inputs['Roughness'].default_value = 0.38
    b.inputs['Coat Weight'].default_value = 0.15
    tc = nt.nodes.new('ShaderNodeTexCoord')
    grad = nt.nodes.new('ShaderNodeTexGradient'); grad.gradient_type = 'SPHERICAL'
    mapn = nt.nodes.new('ShaderNodeMapping'); mapn.inputs['Scale'].default_value = (0.16, 0.16, 0.16)
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.004, 0.004, 0.005, 1)
    ramp.color_ramp.elements[1].color = (0.012, 0.011, 0.013, 1)
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[1].position = 0.85
    nt.links.new(tc.outputs['Object'], mapn.inputs['Vector'])
    nt.links.new(mapn.outputs['Vector'], grad.inputs['Vector'])
    nt.links.new(grad.outputs['Color'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return m


# ── studio: floor, cyclorama backdrop, world ────────────────────────────────────────────────
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
floor = bpy.context.object; floor.name = 'Suelo'
floor.data.materials.append(gradient_floor_material())

# curved backdrop (cyclorama) behind the carousel
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
cyc = bpy.context.object; cyc.name = 'Ciclorama'
me = cyc.data; me.clear_geometry()
verts, faces, W, NB = [], [], 9.0, 24
for i in range(NB + 1):                                          # quarter-circle bend from floor to wall
    a = i / NB * math.pi / 2; rr = 1.6
    y, z = 3.2 + rr * math.sin(a), rr * (1 - math.cos(a))
    verts += [(-W, y, z), (W, y, z)]
for z in (rr + 2.5, rr + 6):
    verts += [(-W, 3.2 + rr, z), (W, 3.2 + rr, z)]
rows = len(verts) // 2
for i in range(rows - 1):
    faces.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
me.from_pydata(verts, [], faces); me.update()
for p in me.polygons: p.use_smooth = True
cyc.data.materials.append(material('Fondo', (0.006, 0.006, 0.008), rough=0.95))

world = bpy.data.worlds.new('Estudio'); sc.world = world; world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs['Color'].default_value = (0.006, 0.007, 0.010, 1)
bg.inputs['Strength'].default_value = 1.0


# ── lights ───────────────────────────────────────────────────────────────────────────────────
def area(name, loc, target, energy, size, color=(1, 1, 1), shape='RECTANGLE', size_y=None, spec=1.0):
    L = bpy.data.lights.new(name, 'AREA')
    L.energy = energy; L.color = color; L.shape = shape
    try:
        L.specular_factor = spec
    except AttributeError:
        pass
    L.size = size; L.size_y = size_y if size_y is not None else size
    o = bpy.data.objects.new(name, L); sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


FRONT = Vector((0, -R, 0.55))                                     # the guitar on show stands here
area('Key · softbox', (-2.2, -3.4, 2.6), FRONT, 230, 1.6, (1.0, 0.93, 0.84), spec=0.35)
area('Fill', (2.6, -3.0, 1.0), FRONT, 40, 2.4, (0.80, 0.88, 1.0), spec=0.2)
area('Rim izquierda', (-1.6, 0.4, 1.3), FRONT + Vector((0, 0, 0.1)), 300, 0.18, (0.50, 0.72, 1.0), 'RECTANGLE', 2.4)
area('Rim derecha', (1.7, 0.2, 1.4), FRONT + Vector((0, 0, 0.1)), 340, 0.18, (1.0, 0.60, 0.30), 'RECTANGLE', 2.4)
area('Cenital', (0, -0.6, 3.6), (0, -0.6, 0), 70, 2.0, (1.0, 0.97, 0.92), spec=0.1)
area('Halo fondo', (0, 2.6, 0.25), (0, 5, 1.5), 90, 4.5, (0.30, 0.38, 0.70), 'RECTANGLE', 0.6, spec=0.0)


# ── carousel: turntable + pedestals + guitars ───────────────────────────────────────────────
turn = bpy.data.objects.new('Carrusel', None); sc.collection.objects.link(turn)

bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=R + 0.62, depth=0.04, location=(0, 0, 0.02))
deck = bpy.context.object; deck.name = 'Plataforma'
deck.data.materials.append(material('Plataforma', (0.010, 0.010, 0.012), rough=0.32, coat=0.25))
deck.parent = turn
bpy.ops.object.shade_smooth()

ped_mat = material('Pedestal', (0.020, 0.019, 0.022), rough=0.45, metal=0.5)
ring_cols = [(1.0, 0.62, 0.30), (1.0, 0.45, 0.18), (0.45, 0.62, 1.0)]


def import_glb(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    return [o for o in new if o.parent is None], new


for i, (key, label) in enumerate(GUITARS):
    ang = -math.pi / 2 + i * 2 * math.pi / 3                     # guitar 0 starts at the front
    pos = Vector((R * math.cos(ang), R * math.sin(ang), 0))
    slot = bpy.data.objects.new(f'Puesto {label}', None); sc.collection.objects.link(slot)
    slot.parent = turn; slot.location = pos
    slot.rotation_euler = (0, 0, ang + math.pi / 2)             # face outwards (local -Y points away from centre)

    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.36, depth=PED_H, location=(0, 0, 0))
    ped = bpy.context.object; ped.name = f'Pedestal {label}'
    ped.data.materials.append(ped_mat); bpy.ops.object.shade_smooth()
    ped.parent = slot; ped.location = (0, 0, 0.04 + PED_H / 2)

    bpy.ops.mesh.primitive_torus_add(major_radius=0.36, minor_radius=0.006, major_segments=128, minor_segments=8)
    ring = bpy.context.object; ring.name = f'Aro {label}'
    ring.data.materials.append(material(f'Aro {label}', (0, 0, 0), emit=ring_cols[i], strength=4.5))
    ring.parent = slot; ring.location = (0, 0, 0.04 + PED_H)

    roots, objs = import_glb(os.path.join(SRC, f'{key}.glb'))
    holder = bpy.data.objects.new(f'Guitarra {label}', None); sc.collection.objects.link(holder)
    for r in roots:
        r.parent = holder
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == 'MESH' for c in o.bound_box]
    lo = Vector([min(p[k] for p in pts) for k in range(3)]); hi = Vector([max(p[k] for p in pts) for k in range(3)])
    s = 1.0 / (hi.z - lo.z)                                       # every guitar 1 m tall
    holder.scale = (s, s, s)
    centre = (lo + hi) / 2
    holder.location = (-centre.x * s, -centre.y * s, -lo.z * s)
    holder.parent = slot
    holder.location = Vector(holder.location) + Vector((0, 0, 0.04 + PED_H + 0.004))
    holder.rotation_euler = (math.radians(-4), 0, 0)               # lean back a touch, like on a stand
    for o in objs:
        if o.type == 'MESH':
            o.visible_shadow = True

    # name plate, flat on the deck in front of the pedestal
    bpy.ops.object.text_add(location=(0, 0, 0))
    t = bpy.context.object; t.name = f'Rótulo {label}'
    t.data.body = label.upper(); t.data.align_x = 'CENTER'; t.data.size = 0.075
    t.data.space_character = 1.25; t.data.extrude = 0.002
    t.data.materials.append(material(f'Rótulo {label}', (0.8, 0.8, 0.8), emit=(1, 0.93, 0.85), strength=1.4))
    t.parent = slot; t.location = (0, -0.52, 0.041); t.rotation_euler = (0, 0, 0)

# carousel motion: rest on each guitar, then turn 120° with ease-in-out (Bezier) → seamless loop
turn.rotation_euler = (0, 0, 0)
for k in range(4):
    for f, rot in ((k * SEG, -k * 2 * math.pi / 3), (k * SEG + HOLD, -k * 2 * math.pi / 3)):
        if f > FRAMES:
            continue
        turn.rotation_euler.z = rot
        turn.keyframe_insert('rotation_euler', index=2, frame=f)


def keyframe_points(obj):
    act = obj.animation_data.action
    try:
        return [kp for fc in act.fcurves for kp in fc.keyframe_points]
    except AttributeError:                                         # layered actions (Blender 4.4+)
        return [kp for layer in act.layers for strip in layer.strips
                for cb in strip.channelbags for fc in cb.fcurves for kp in fc.keyframe_points]


for kp in keyframe_points(turn):
    kp.interpolation = 'BEZIER'; kp.easing = 'AUTO'
    kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'


# ── camera: slow breathing dolly so the holds don't feel frozen ──────────────────────────────
cam = bpy.data.objects.new('Cámara', bpy.data.cameras.new('Cámara')); sc.collection.objects.link(cam)
cam.data.lens = 46; cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 2.8
sc.camera = cam
focus = bpy.data.objects.new('Foco', None); sc.collection.objects.link(focus)
focus.location = FRONT + Vector((0, 0, 0.05)); cam.data.dof.focus_object = focus
for f in range(0, FRAMES + 1, 15):
    t = f / FRAMES * 2 * math.pi
    cam.location = (0.35 * math.sin(t), -4.6 + 0.12 * math.cos(2 * t), 1.05 + 0.06 * math.sin(2 * t))
    cam.rotation_euler = (FRONT + Vector((0, 0, 0.05)) - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)


# ── render settings ─────────────────────────────────────────────────────────────────────────
for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try:
        sc.render.engine = eng; break
    except TypeError:
        pass
ev = sc.eevee
for attr, val in (('use_raytracing', True), ('taa_render_samples', 48), ('use_shadows', True),
                  ('use_fast_gi', True), ('ray_tracing_method', 'SCREEN')):
    try:
        setattr(ev, attr, val)
    except (AttributeError, TypeError):
        pass
try:
    ev.ray_tracing_options.resolution_scale = '1'
except Exception:
    pass
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.film_transparent = False
try:
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
except TypeError:
    pass
sc.view_settings.exposure = 0.0

# glare (bloom) on the emissive rings and highlights, via the compositor
def add_glare():
    if hasattr(sc, 'compositing_node_group'):                    # Blender 5.x
        tree = bpy.data.node_groups.new('Composición', 'CompositorNodeTree')
        tree.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        out = tree.nodes.new('NodeGroupOutput')
        sc.compositing_node_group = tree
        dst = out.inputs[0]
    else:                                                        # Blender 4.x
        sc.use_nodes = True; tree = sc.node_tree
        dst = next(n for n in tree.nodes if n.type == 'COMPOSITE').inputs['Image']
    rl = tree.nodes.new('CompositorNodeRLayers')
    glare = tree.nodes.new('CompositorNodeGlare')
    for attr, val in (('glare_type', 'BLOOM'), ('quality', 'HIGH'), ('threshold', 1.0), ('size', 7)):
        try:
            setattr(glare, attr, val)
        except (AttributeError, TypeError):
            pass
    for name, val in (('Type', 'Bloom'), ('Quality', 'High'), ('Threshold', 1.0), ('Strength', 0.6), ('Size', 0.6)):
        sock = glare.inputs.get(name)                            # 5.x exposes options as inputs
        if sock is not None:
            try:
                sock.default_value = val
            except Exception:
                pass
    tree.links.new(rl.outputs['Image'], glare.inputs['Image'])
    tree.links.new(glare.outputs['Image'], dst)


try:
    add_glare()
except Exception as e:                                             # compositor API differs across versions
    print('RESULT glare skipped:', repr(e))

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'carrusel-guitarras.blend'))
sc.render.image_settings.file_format = 'PNG'
frames = (0, 60, 100, 160, 200) if MODE == 'preview' else range(FRAMES)
for f in frames:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, 'frames' if MODE == 'frames' else 'preview', f'f_{f:04d}.png')
    bpy.ops.render.render(write_still=True)
print('RESULT done', MODE, len(list(frames)), 'frames', sc.render.engine)
