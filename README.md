# Blender-in-html

Plants (and other things) drawn as WebGL point clouds and glowing line strands —
each piece is a single, dependency-free HTML file.

## Pieces

| Piece | Path | Notes |
|-------|------|-------|
| Lily  | [`pieces/lily/`](pieces/lily/index.html) | The starting point — sketch by [Kenzamn/lily](https://github.com/Kenzamn/lily), plus **Download 3D (.glb)**; ready-made [`lily.glb`](pieces/lily/lily.glb) |
| Tulip | [`pieces/tulip/`](pieces/tulip/index.html) | Bouquet of tulips: tepals swept around the axis, six varieties (red, flame, pink, purple, white picotee, bud), satin sheen |
| Bonsai | [`pieces/bonsai/`](pieces/bonsai/index.html) | Juniper in a glazed pot: fluted bark with shari and jin, nebari roots, cloud-pad foliage, moss and pebbles; sway grows with height. **Download 3D (.glb)** button; ready-made [`bonsai.glb`](pieces/bonsai/bonsai.glb) |
| Herbario de luz | [`pieces/herbario/`](pieces/herbario/index.html) | Gallery of 13 flowers (poppy, rose, sunflower, tulip, iris, daisy, dahlia, calla, cosmos, anemone, hibiscus, narcissus, lily) with an index, drag to orbit, ← → to switch, and a **Descargar GLB** for the selected flower |

## Running

Open any `index.html` directly in a browser, or serve the folder:

```bash
python -m http.server 5191
# → http://localhost:5191/pieces/lily/
```

Press space to pause the animation.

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
