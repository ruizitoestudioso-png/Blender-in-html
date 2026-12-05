# Blender-in-html

Anything drawn as WebGL point clouds and glowing line strands —
each piece is a single dependency-free HTML file no MCP needed, it does not does magic but for simple things gets the job done.

## Gallery

<table>
<tr><td align="center"><a href="pieces/lily/index.html"><img src="docs/screenshots/lily.jpg" width="280" alt="Lily"></a><br><sub>Lily</sub></td><td align="center"><a href="pieces/tulip/index.html"><img src="docs/screenshots/tulip.jpg" width="280" alt="Tulip"></a><br><sub>Tulip</sub></td><td align="center"><a href="pieces/bonsai/index.html"><img src="docs/screenshots/bonsai.jpg" width="280" alt="Bonsai"></a><br><sub>Bonsai</sub></td></tr>
<tr><td align="center"><a href="pieces/herbario/index.html"><img src="docs/screenshots/herbario.jpg" width="280" alt="Herbario de luz"></a><br><sub>Herbario de luz</sub></td><td align="center"><a href="pieces/t-rex/esqueleto/index.html"><img src="docs/screenshots/t-rex-esqueleto.jpg" width="280" alt="T. rex · esqueleto"></a><br><sub>T. rex · esqueleto</sub></td><td align="center"><a href="pieces/t-rex/animado/index.html"><img src="docs/screenshots/t-rex-animado.jpg" width="280" alt="T. rex · animado"></a><br><sub>T. rex · animado</sub></td></tr>
<tr><td align="center"><a href="pieces/t-rex/craneo/index.html"><img src="docs/screenshots/t-rex-craneo.jpg" width="280" alt="T. rex · cráneo"></a><br><sub>T. rex · cráneo</sub></td><td align="center"><a href="pieces/guitarras/clasica/index.html"><img src="docs/screenshots/guitarra-clasica.jpg" width="280" alt="Guitarra clásica"></a><br><sub>Guitarra clásica</sub></td><td align="center"><a href="pieces/guitarras/electrica/index.html"><img src="docs/screenshots/guitarra-electrica.jpg" width="280" alt="Guitarra eléctrica"></a><br><sub>Guitarra eléctrica</sub></td></tr>
<tr><td align="center"><a href="blender/t-rex-walk/README.md"><img src="docs/screenshots/t-rex-walk-blender.jpg" width="280" alt="T. rex walk · Blender"></a><br><sub>T. rex walk · Blender</sub></td><td align="center"><a href="pieces/sunskip-armory/index.html"><img src="docs/screenshots/sunskip-armory.jpg" width="280" alt="Sunskip Armory"></a><br><sub>Sunskip Armory</sub></td><td align="center"><a href="pieces/guitarras/midnight/index.html"><img src="docs/screenshots/guitarra-midnight.jpg" width="280" alt="Midnight"></a><br><sub>Midnight</sub></td></tr>
<tr><td align="center"><a href="blender/guitar-carousel/README.md"><img src="docs/screenshots/guitar-carousel-blender.jpg" width="280" alt="Guitar carousel · Blender"></a><br><sub>Guitar carousel · Blender</sub></td></tr>
</table>

## Pieces

| Piece | Path | Notes |
|-------|------|-------|
| Lily  | [`pieces/lily/`](pieces/lily/index.html) | The starting point — sketch by [Kenzamn/lily](https://github.com/Kenzamn/lily), plus **Download 3D (.glb)**; ready-made [`lily.glb`](pieces/lily/lily.glb) |
| Tulip | [`pieces/tulip/`](pieces/tulip/index.html) | Bouquet of tulips: tepals swept around the axis, six varieties (red, flame, pink, purple, white picotee, bud), satin sheen |
| Bonsai | [`pieces/bonsai/`](pieces/bonsai/index.html) | Juniper in a glazed pot: fluted bark with shari and jin, nebari roots, cloud-pad foliage, moss and pebbles; sway grows with height. **Download 3D (.glb)** button; ready-made [`bonsai.glb`](pieces/bonsai/bonsai.glb) |
| Herbario de luz | [`pieces/herbario/`](pieces/herbario/index.html) | Gallery of 13 flowers (poppy, rose, sunflower, tulip, iris, daisy, dahlia, calla, cosmos, anemone, hibiscus, narcissus, lily) with an index, drag to orbit, ← → to switch, and a **Descargar GLB** for the selected flower |

## Gabinete fósil (T. rex)

A second series in a different style: solid fossil models shown in a museum-style
viewer, with a **Fósil / Puntos y líneas** toggle that redraws the bones in the
point-line look of the garden. Each page embeds its `.glb` (base64) plus a
poster image, so it still works as a single offline file — and the
**Descargar GLB** button hands that model out. The jaw slider re-exports the
GLB with the chosen opening.

| Piece | Path | Notes |
|-------|------|-------|
| Esqueleto | [`pieces/t-rex/esqueleto/`](pieces/t-rex/esqueleto/index.html) | Full skeleton, three-quarter view, adjustable jaw |
| Animado | [`pieces/t-rex/animado/`](pieces/t-rex/animado/index.html) | Skinned skeleton playing a walk cycle; pause/play; downloads the animated GLB |
| Cráneo | [`pieces/t-rex/craneo/`](pieces/t-rex/craneo/index.html) | Close-up of the skull with four cervical vertebrae; denser point sampling for the detail |

## Estudio de cuerda (guitarras)

Simple 3D models made **from a photo**: with GPT Astra 6.2 you can send a picture
of an object and it builds a simple 3D model of it — like these classical and
electric guitars. Each page embeds its textured `.glb` and shows it either as solid
wood/lacquer (**Madera**) or redrawn in the garden's **Puntos y líneas** style,
with drag/arrow orbit, zoom and a **Descargar GLB** button.

| Piece | Path | Notes |
|-------|------|-------|
| Guitarra clásica | [`pieces/guitarras/clasica/`](pieces/guitarras/clasica/index.html) | Six strings, slotted headstock, mosaic rosette; opens in points-and-lines mode |
| Guitarra eléctrica | [`pieces/guitarras/electrica/`](pieces/guitarras/electrica/index.html) | Angular body, amber finish, black pickguard, twin humbuckers; opens in solid mode |
| Midnight | [`pieces/guitarras/midnight/`](pieces/guitarras/midnight/index.html) | Pointed metal-style electric in polished black, twin humbuckers; English UI with an auto **Spin** |

## Sunskip Armory (game props)

Stylised, low-poly equipment meant for games such as Roblox: seven props in one
page, each with its own embedded `.glb`, thumbnail and preview. Pick one from the
bottom bar and it opens in the same viewer as the guitars (orbit, zoom, **Spin**,
**Enamel** / **Points + lines**) with a **Download GLB** button ready to import.

| Prop | Kind |
|------|------|
| Sunskip | Arcade sidearm |
| Heliofork | Orrery staff |
| NovaMallet | Comet hammer |
| Vesper | Prism saber |
| Aphelion | Solar shield |
| Tripstar | Orbit disc |
| Astropod | Hover companion |

Page: [`pieces/sunskip-armory/`](pieces/sunskip-armory/index.html)

## Blender pipelines

| Pipeline | Path | Notes |
|----------|------|-------|
| T. rex walk | [`blender/t-rex-walk/`](blender/t-rex-walk/README.md) | Rigs the skeleton with empties + IK legs and bakes a looping walk to an animated `.glb` and an MP4 preview |
| Guitar carousel | [`blender/guitar-carousel/`](blender/guitar-carousel/README.md) | The three guitars on a turning platform in a dark studio (rim lights, glossy deck, bloom); seamless 9 s loop rendered to a 1080p MP4 |


### 3D export

Pieces with a **Download 3D (.glb)** button rebuild the same geometry as real
meshes (petals, stems, bark tubes, needle cards, pot…) with vertex colours or
textures and write a
glTF binary in the browser — no libraries. The `.glb` opens in Blender, Windows
3D Viewer, three.js / `<model-viewer>`, Unity and Godot.

## How it works

Every piece follows the same recipe:

1. A seeded random generator samples points over parametric surfaces
   (petals, stems, bark tubes…) and bakes shading into each point's colour.
2. Short line segments ("hairs") add strands, needles and highlights.
3. A vertex shader adds a gentle flow/wobble so the whole thing breathes.

## Made with

Designed and directed by [ruizitoestudioso-png](https://github.com/ruizitoestudioso-png),
built with AI assistance:

| Model | Reasoning effort |
|-------|------------------|
| Claude Opus 5.5 | medium |
| GPT Astra6.2 | high |

## Credits

`pieces/lily/index.html` is the original by
[Kenzamn](https://github.com/Kenzamn/lily) (first commit of this repo); the only
change since is the added GLB export. The upstream repository does not
declare a license, so that file stays the author's work; the other pieces were
built on top of its technique.
