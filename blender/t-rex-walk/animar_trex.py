"""Rig and animate the T-rex skeleton: a looping walk cycle, exported as an animated .glb.

Run headless:
  blender -b --factory-startup --python animar_trex.py -- <entrada.glb> <carpeta-salida>

Every bone of the model is a separate rigid mesh, so the rig is a hierarchy of empties placed at the
joints (hip, knee, ankle, toes, each tail and neck segment, jaw, shoulders). The legs are solved with
planar IK every frame; the rest is procedural (body bob and sway, tail wave, head nod, jaw, arms).
"""
import bpy, sys, os, math, re
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = argv[0], argv[1]
os.makedirs(OUT, exist_ok=True)

FRAMES = 48            # one stride cycle (both legs) — 1.6 s at 30 fps
FPS = 30
STANCE = 0.62          # share of the cycle a foot spends on the ground

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
scene = bpy.context.scene
O = bpy.data.objects
root = O['Esqueleto de Tyrannosaurus rex']
upd = lambda: bpy.context.view_layer.update()


def wverts(o):
    mw = o.matrix_world
    return np.array([tuple(mw @ v.co) for v in o.data.vertices])


def centroid(o):
    return Vector(wverts(o).mean(axis=0))


def ends(o, frac=0.07):
    """Centroids of the two end caps of a long bone, along its principal axis."""
    p = wverts(o); c = p.mean(axis=0)
    w, v = np.linalg.eigh(np.cov((p - c).T)); ax = v[:, np.argmax(w)]
    t = (p - c) @ ax; lo, hi = t.min(), t.max(); span = hi - lo
    a = Vector(p[t > hi - frac * span].mean(axis=0)); b = Vector(p[t < lo + frac * span].mean(axis=0))
    return (a, b) if a.z >= b.z else (b, a)          # (upper end, lower end)


def ang(d):                                          # sagittal angle; rotating about +Y by b adds b
    return math.atan2(d.x, d.z)


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def empty(name, pos, parent):
    e = O.new(name, None); scene.collection.objects.link(e)
    e.empty_display_type = 'SPHERE'; e.empty_display_size = 0.06
    e.parent = parent; upd()
    e.matrix_world = Matrix.Translation(pos); upd()
    e.rotation_mode = 'XYZ'
    return e


def attach(o, parent):
    mw = o.matrix_world.copy()
    o.parent = parent; o.matrix_parent_inverse = Matrix.Identity(4); upd()
    o.matrix_world = mw


# ── body ────────────────────────────────────────────────────────────────────
legs = {}
for side, lat in (('L', 'izquierda'), ('R', 'derecha')):
    fem_top, fem_bot = ends(O[f'Fémur {lat}'])
    tib_top, tib_bot = ends(O[f'Tibia {lat}'])
    mt_top, mt_bot = ends(O[f'Metatarsiano III {lat}'])
    claw = wverts(O[f'Garra pedal III {lat}'])
    tip = Vector(claw[np.argmax(((claw - np.array(mt_bot)) ** 2).sum(1))])
    legs[side] = dict(lat=lat, hip=fem_top, knee=(fem_bot + tib_top) / 2,
                      ankle=centroid(O[f'Astrágalo y calcáneo {lat}']), mtp=mt_bot, tip=tip)


# The right leg's bones are mirror copies of the left ones in another pose. Estimating its joints from its own
# end caps gives inconsistent lengths, so carry the left joints across, bone by bone, with a best-fit rigid map.
def mirror_map(name):
    A = wverts(O[f'{name} izquierda']) * np.array([1, -1, 1]); B = wverts(O[f'{name} derecha'])
    ca, cb = A.mean(0), B.mean(0)
    U, _, Vt = np.linalg.svd((A - ca).T @ (B - cb)); D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))])
    R = Vt.T @ D @ U.T
    err = np.sqrt((((A - ca) @ R.T + cb - B) ** 2).sum(1).mean())
    print('RESULT mirror fit', name, 'rms', round(float(err), 4))
    return lambda p: Vector((R @ (np.array([p.x, -p.y, p.z]) - ca)) + cb)


Lf = legs['L']
fem, tib, mt, cl = (mirror_map(n) for n in ('Fémur', 'Tibia', 'Metatarsiano III', 'Garra pedal III'))
legs['R'].update(hip=fem(Lf['hip']), knee=(fem(Lf['knee']) + tib(Lf['knee'])) / 2,
                 ankle=(tib(Lf['ankle']) + mt(Lf['ankle'])) / 2, mtp=mt(Lf['mtp']), tip=cl(Lf['tip']))

hipC = (legs['L']['hip'] + legs['R']['hip']) / 2
body = empty('rig · cuerpo', hipC, root)
for g in ('Pelvis', 'Sacro', 'Dorso', 'Caja torácica', 'Cesta abdominal', 'Cintura escapular'):
    attach(O[g], body)

# ── legs ────────────────────────────────────────────────────────────────────
for side, L in legs.items():
    lat = L['lat']
    L['e_hip'] = empty(f'rig · cadera {side}', L['hip'], body)
    L['e_knee'] = empty(f'rig · rodilla {side}', L['knee'], L['e_hip'])
    L['e_ankle'] = empty(f'rig · tobillo {side}', L['ankle'], L['e_knee'])
    L['e_mtp'] = empty(f'rig · dedos {side}', L['mtp'], L['e_ankle'])
    for o in list(O[f'Extremidad posterior {lat}'].children):
        n = o.name
        if n.startswith('Fémur'): attach(o, L['e_hip'])
        elif n.startswith(('Tibia', 'Fíbula')): attach(o, L['e_knee'])
        elif n.startswith(('Falange pedal', 'Garra pedal')): attach(o, L['e_mtp'])
        else: attach(o, L['e_ankle'])                    # astragalus, tarsals, metatarsals, hallux
    xz = lambda v: Vector((v.x, 0, v.z))
    L['L1'] = (xz(L['knee']) - xz(L['hip'])).length
    L['L2'] = (xz(L['ankle']) - xz(L['knee'])).length
    L['L3'] = (xz(L['mtp']) - xz(L['ankle'])).length
    L['r'] = [ang(L['knee'] - L['hip']), ang(L['ankle'] - L['knee']), ang(L['mtp'] - L['ankle']), ang(L['tip'] - L['mtp'])]
    print('RESULT leg', side, 'hip', [round(x, 3) for x in L['hip']], 'L1..3', round(L['L1'], 3), round(L['L2'], 3), round(L['L3'], 3))

ground = legs['L']['mtp'].z                              # the left foot is planted in the model's pose
for s_, L_ in legs.items(): print('RESULT joints', s_, {k: [round(x, 2) for x in L_[k]] for k in ('hip', 'knee', 'ankle', 'mtp', 'tip')}, 'rest hip-ankle', round((L_['ankle'] - L_['hip']).length, 3))
toe_flat = legs['L']['r'][3]

# ── arms ────────────────────────────────────────────────────────────────────
arms = {}
for side, lat in (('L', 'izquierda'), ('R', 'derecha')):
    top, _ = ends(O[f'Húmero {lat}'])
    arms[side] = empty(f'rig · hombro {side}', top, body)
    attach(O[f'Extremidad anterior {lat}'], arms[side])

# ── tail: one joint per vertebra, each chevron rides with its nearest vertebra ──
caud = sorted([o for o in O if o.name.startswith('Caudal ')], key=lambda o: o.name)
cc = [centroid(o) for o in caud]
tail, prev = [], body
first = cc[0] - (cc[1] - cc[0]) / 2
for i, o in enumerate(caud):
    pos = first if i == 0 else (cc[i - 1] + cc[i]) / 2
    prev = empty(f'rig · cola {i + 1:02d}', pos, prev); tail.append(prev)
    attach(o, prev)
for o in [o for o in O if o.name.startswith('Chevron ')]:
    c = centroid(o); k = min(range(len(cc)), key=lambda i: (cc[i] - c).length)
    attach(o, tail[k])

# ── neck and head ──────────────────────────────────────────────────────────
cerv = {}
for o in O:
    m = re.match(r'(?:Vértebra cervical|Cervical) (\d+)$', o.name)
    if m: cerv[int(m.group(1))] = o
order = sorted(cerv, reverse=True)                       # 10 (base) … 1 (atlas)
groups = [order[i:i + 2] for i in range(0, len(order), 2)]
d1 = centroid(O['Vértebra dorsal 01'])
neck, prev, last_c = [], body, d1
for g in groups:
    pos = (last_c + centroid(cerv[g[0]])) / 2
    prev = empty(f'rig · cuello {len(neck) + 1}', pos, prev); neck.append(prev)
    for n in g: attach(cerv[n], prev)
    last_c = centroid(cerv[g[-1]])
head = empty('rig · cabeza', last_c + Vector((-0.1, 0, 0.02)), prev)
attach(O['Cráneo y dentición superior'], head)
jaw_src = O['Mandíbula articulada']
jaw = empty('rig · mandíbula', jaw_src.matrix_world.translation.copy(), head)
attach(jaw_src, jaw)

for g in ('Extremidad posterior izquierda', 'Extremidad posterior derecha', 'Cola', 'Arcos hemales', 'Cuello', 'Cervicales',
          'Extremidad anterior izquierda', 'Extremidad anterior derecha'):
    o = O.get(g)
    if o and o.type == 'EMPTY' and not o.children: bpy.data.objects.remove(o)   # emptied groups
for o in list(O):
    if o.type == 'EMPTY' and o.parent is None and o is not root and not o.children: bpy.data.objects.remove(o)
upd()

# ── gait: pick the longest stride the legs can reach comfortably ─────────────
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))


def foot(p, S, hx):
    """MTP target (x, z), metatarsus tilt from vertical, toe curl, for leg phase p in [0,1)."""
    xf, xb = hx - 0.42 * S, hx + 0.58 * S                # forward is -X
    # tilt > 0: ankle behind the toes (flat-footed landing); < 0: ankle rolls forward as the heel lifts at push-off
    if p < STANCE:
        s = p / STANCE
        return xf + (xb - xf) * s, ground, math.radians(14 - 50 * sm(0.35, 1, s)), 0.0
    s = (p - STANCE) / (1 - STANCE)
    x = xb + (xf - xb) * sm(0, 1, s)
    z = ground + 0.55 * math.sin(math.pi * min(1, s * 1.08)) ** 0.9
    tilt = math.radians(-36 + 50 * sm(0, 1, s) + 22 * math.sin(math.pi * s))
    return x, z, tilt, -0.75 * math.sin(math.pi * s)


def body_at(ph):
    bob = -0.2 - 0.055 * math.cos(4 * math.pi * ph)     # walk a little crouched: knees keep some bend
    sway = -0.05 * math.sin(2 * math.pi * (ph + 0.06))
    return Vector((0, sway, bob))


def solve(L, p, S, off):
    x, z, tilt, curl = foot(p, S, hipC.x)
    hip = L['hip'] + off
    mtp = Vector((x, 0, z))
    ankle = mtp + L['L3'] * Vector((math.sin(tilt), 0, math.cos(tilt)))
    h = Vector((hip.x, 0, hip.z)); d = ankle - h; dist = d.length
    ratio = dist / (L['L1'] + L['L2'])
    dist = min(dist, 0.999 * (L['L1'] + L['L2']))
    base = ang(d)
    g = math.acos(max(-1, min(1, (L['L1'] ** 2 + dist ** 2 - L['L2'] ** 2) / (2 * L['L1'] * dist))))
    knees = [h + L['L1'] * Vector((math.sin(base + s * g), 0, math.cos(base + s * g))) for s in (1, -1)]
    knee = min(knees, key=lambda k: k.x)                 # T-rex knees point forward (-X)
    ankle = h + d.normalized() * dist
    a = [ang(knee - h), ang(ankle - knee), ang(mtp - ankle), toe_flat + curl]
    return [wrap(a[i] - L['r'][i]) for i in range(4)], ratio


S = 2.3
while S > 0.6:
    worst = max(solve(L, ((f / FRAMES) + (0.5 if s == 'R' else 0)) % 1, S, body_at(f / FRAMES))[1]
                for f in range(FRAMES) for s, L in legs.items())
    if worst < 0.975: break
    S -= 0.05
print('RESULT stride', round(S, 2), 'm  max reach', round(worst, 3), ' speed', round(S / (STANCE * FRAMES / FPS), 2), 'm/s')

# ── keyframes ───────────────────────────────────────────────────────────────
scene.render.fps = FPS
scene.frame_start, scene.frame_end = 0, FRAMES


def key(e, f, rot=None, loc=None):
    if rot is not None:
        e.rotation_euler = rot; e.keyframe_insert('rotation_euler', frame=f)
    if loc is not None:
        e.location = loc; e.keyframe_insert('location', frame=f)


rest_loc = {e.name: e.location.copy() for e in O if e.name.startswith('rig · ')}
for f in range(FRAMES + 1):
    ph = (f % FRAMES) / FRAMES
    off = body_at(ph)
    key(body, f, rot=(0.025 * math.sin(2 * math.pi * (ph + 0.06)), 0, 0.02 * math.sin(2 * math.pi * ph)),
        loc=rest_loc[body.name] + off)
    for s, L in legs.items():
        d, _ = solve(L, (ph + (0.5 if s == 'R' else 0)) % 1, S, off)
        key(L['e_hip'], f, rot=(0, d[0], 0)); key(L['e_knee'], f, rot=(0, d[1] - d[0], 0))
        key(L['e_ankle'], f, rot=(0, d[2] - d[1], 0)); key(L['e_mtp'], f, rot=(0, d[3] - d[2], 0))
    for s, e in arms.items():
        key(e, f, rot=(0, 0.14 * math.sin(2 * math.pi * ph + (0 if s == 'L' else 0.6)), 0))
    n = len(tail)
    for i, e in enumerate(tail):
        w = 0.004 + 0.016 * i / n
        key(e, f, rot=(0, 0.006 * math.sin(4 * math.pi * ph - 0.12 * i), w * math.sin(2 * math.pi * ph + 0.35 - 0.11 * i)))
    for i, e in enumerate(neck):
        key(e, f, rot=(0, 0.012 * math.sin(4 * math.pi * ph + 0.9), 0.018 * math.sin(2 * math.pi * ph + 1.9)))
    key(head, f, rot=(0, 0.03 * math.sin(4 * math.pi * ph + 1.2), 0.02 * math.sin(2 * math.pi * ph + 2.2)))
    key(jaw, f, rot=(0, -0.22 * (0.5 - 0.5 * math.cos(2 * math.pi * ph)) ** 3, 0))

for a in bpy.data.actions:
    for fc in getattr(a, 'fcurves', []):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# ── save and export ─────────────────────────────────────────────────────────
blend = os.path.join(OUT, 'esqueleto-t-rex-caminando.blend')
glb = os.path.join(OUT, 'esqueleto-t-rex-caminando.glb')
bpy.ops.wm.save_as_mainfile(filepath=blend)
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_animations=True,
                          export_animation_mode='SCENE', export_frame_range=True, export_force_sampling=True)
print('RESULT saved', blend, glb, os.path.getsize(glb))
