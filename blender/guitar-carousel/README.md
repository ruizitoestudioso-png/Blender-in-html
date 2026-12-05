# Guitar carousel — Blender

The three guitars of the string studio ([clásica](../../pieces/guitarras/clasica/index.html),
[eléctrica](../../pieces/guitarras/electrica/index.html), [Midnight](../../pieces/guitarras/midnight/index.html))
on a turning platform in a dark studio, rendered as a seamless loop.

![Midnight on show](../../docs/screenshots/guitar-carousel-blender.jpg)

| File | What it is |
|------|------------|
| [`carrusel_guitarras.py`](carrusel_guitarras.py) | Builds the whole scene headless in Blender 5.3 and renders it |
| [`carrusel-guitarras.mp4`](carrusel-guitarras.mp4) | Result: 1920×1080, 30 fps, 18 s (two 9 s loops) |

## The scene

- **Carousel** — the guitars stand on dark satin pedestals with a glowing ring (amber, orange, blue)
  and their name lit on the deck. The platform rests 1.5 s on each guitar, then turns 120° with an
  ease-in/out; 270 frames bring it back exactly to the start.
- **Lighting** — warm key softbox and a cool fill (both with reduced specular so they don't print
  squares on the glossy deck), two tall rim strips — blue on the left, amber on the right — that
  outline the lacquer (this is what makes the black Midnight readable), a soft top light and a
  low halo on the curved backdrop.
- **Camera** — 46 mm with shallow depth of field on the guitar in front and a slow drift so the
  holds never feel frozen.
- **Look** — EEVEE with ray-traced reflections, AgX Medium High Contrast, bloom through the
  compositor. Every guitar is normalised to 1 m tall and leans back 4°, like on a stand.

## Run it

Download each guitar's `.glb` from its page ("Descargar GLB" / "Download GLB") and save them as
`clasica.glb`, `electrica.glb` and `midnight.glb` in one folder, then:

```bash
blender -b --factory-startup --python carrusel_guitarras.py -- guitarras/ salida/ preview   # 5 stills
blender -b --factory-startup --python carrusel_guitarras.py -- guitarras/ salida/ frames    # all 270 frames
ffmpeg -stream_loop 1 -framerate 30 -i salida/frames/f_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 -preset slow -movflags +faststart carrusel-guitarras.mp4
```

Frames are rendered one by one (`render(animation=True)` crashes Blender 5.3 in background mode).
At 1080p each frame takes about 15 s on EEVEE, so the full loop is roughly 70 minutes.
