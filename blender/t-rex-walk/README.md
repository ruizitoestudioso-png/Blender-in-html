# T. rex walk — Blender pipeline

Takes the static skeleton from [`pieces/t-rex/esqueleto`](../../pieces/t-rex/esqueleto/index.html)
and makes it walk, headless in Blender 5.3, with no add-ons and no armature.

| File | What it is |
|------|------------|
| [`animar_trex.py`](animar_trex.py) | Rigs and animates the skeleton, saves a `.blend` and an animated `.glb` |
| [`merge_anims.js`](merge_anims.js) | Joins the per-object animations of the export into a single clip |
| [`render_preview.py`](render_preview.py) | Side-view preview renders: stills or a frame sequence |
| [`esqueleto-t-rex-caminando.glb`](esqueleto-t-rex-caminando.glb) | Result: the walking skeleton, one `caminar` clip (48 frames, 30 fps, loops) |
| [`t-rex-caminando.mp4`](t-rex-caminando.mp4) | Result: preview video, four loops |

## How the rig works

Every bone of the model is a separate rigid mesh, so instead of skinning the
script builds a hierarchy of **empties at the joints** and parents the bones to them:

- **Legs** — hip, knee, ankle and toes per side. Joint positions come from the
  bones themselves (end caps along each bone's main axis). The right leg is fitted
  as a mirror of the left (Kabsch) so both have the same lengths.
- **Gait** — each foot follows a stance/swing path (62 % of the cycle on the
  ground, heel roll and toe curl), and a planar 2-bone IK solves hip→knee→ankle
  every frame with the knee pointing forward. The stride is searched from 2.3 m
  down until the legs never over-reach (≈ 2.3 m/s).
- **Body** — pelvis, ribs and gastralia ride a `cuerpo` empty that bobs twice per
  cycle and sways side to side.
- **Tail** — one joint per caudal vertebra (chevrons follow their vertebra), with a
  travelling wave.
- **Neck, head, jaw, arms** — neck joints in pairs, a head nod, a jaw that opens
  now and then, small arm swing.

## Run it

Download the skeleton `.glb` from the skeleton page ("Descargar GLB"), then:

```bash
blender -b --factory-startup --python animar_trex.py -- esqueleto-t-rex.glb salida/
node merge_anims.js salida/esqueleto-t-rex-caminando.glb caminar
```

Blender's glTF exporter writes one animation per animated object (60 here) and
most viewers play only one at a time, hence `merge_anims.js`.

Preview (needs the `.blend` from the first step; ffmpeg for the video):

```bash
blender -b salida/esqueleto-t-rex-caminando.blend --python render_preview.py -- frames/f frames        # 8 stills
blender -b salida/esqueleto-t-rex-caminando.blend --python render_preview.py -- seq/f video           # one cycle, PNG per frame
ffmpeg -stream_loop 3 -framerate 30 -i seq/f_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 20 t-rex-caminando.mp4
```

In background mode `render(animation=True)` crashes Blender 5.3 on this scene, so
the video mode renders frame by frame and the MP4 is assembled with ffmpeg.
