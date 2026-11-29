# Feuria art: style guide and production rules (read this first)

You make pixel-art SVG files for **Feuria**, a strategy game about keeping a fantasy Europe-like
land in balance. The full brief is `feuria_art/brief.md` (read only the section for your files).
The art lead is Teo (the user): every file must stay **vector and editable**, layered by meaning.

## Mood
- Earthy, warm, mid-saturation, small bright accents (glowing orbs, beacon flames, aether light).
- Calm and readable, a little melancholic, never grimdark, never cartoon-silly. Fantasy only:
  timber, stone, fields, drakes. No real flags, landmarks, brands, modern objects, no text or letters.
- Light comes from the **top-left**: shadows on the lower-right of every shape.

## Look (match the existing characters)
- References: render `sprites/batch10/sheet.svg` (10 characters, face + chibi body) and
  `feuria_art/out/map/feuria-map.svg` (neutral base map) with `tools/preview.py` and look at them.
- Figures: chibi 1:2 head:body, 1px charcoal outline `#222020`, flat 2–3 tone cel shading, a two-pixel
  eye (white + dark pupil) in full bodies. Portraits keep espresso's detailed eyes, brows and mouth.
- Objects, buildings, figures: 1px outline `#222020` (or a dark tone of the object) around the
  silhouette. Large backgrounds (walls, sky, ground) have no outline.
- Shading: flat colours, 2–3 tones; `layer.shade()` darkens lower-right edges. Dither only small areas
  (dithering bloats files).
- **Colours: only `feuria_art/style/palette.json`** (use `P.<group>.<role>` in pixl) plus tones made
  from them with `darker()`, `lighter()`, `mix()`. pixel_scene.py snaps espresso colours automatically.

## Identities (keep consistent everywhere)
| Who | Colours | Emblem / shapes |
|---|---|---|
| Hartmark | deep red-brown `terrazone.hartmark` + gold trim | carved drake head; timber, stables, forges, dark woods |
| Franiona | wheat gold `terrazone.franiona` + leaf green | wheat sheaf; fields, windmills |
| Lowmere | slate blue `terrazone.lowmere` + cream | loom shuttle; weavers, academy tower, eastern marches |
| Feuria (all three) | the three colours side by side | three banners on one mast |
| **Ameron** (the US) | indigo `ameron.main/dark` + gold `ameron.gold` | gold eight-point star with an eagle wing; tall, angular, confident ships and towers; high-collared coats (like Corvin) |
| **Qinara** (China) | vermilion `qinara.main/dark` + ivory `qinara.ivory` + black lacquer | ivory gear-sun disc (circle with 8 teeth); low wide cargo ships stacked with crates; layered robes, stepped roofs |
| Ambio | amber flame `ambio.flame/flame_core/spark` | beacon flames; ambitious Feurians wear a 2px amber spark pin |
| Orbs | `warm.orb`, glow `warm.orb_glow`, dim `warm.orb_dim` | glass spheres of warm golden light |
| Aether | pale blue-white `aether.glow/light`, crystal `aether.crystal` | threads/coils of light |
| Hollows | pale metal plates + wood, faceless, a chest window with aether glow | |
| Drakes | green-brown four-legged working dragons, horse-sized, saddle + harness | |

## Scales
- **Map pieces** (sit on the 400×180 top-down map later, drawn in 3/4 "strategy map icon" view):
  buildings 10–20 px wide, towns 14–24 px, ships 10–18 px long, drakes/Hollows/wagons 6–10 px,
  banners 5×9 px, trees 3–7 px, mountains 7–15 px. Canvas = the element's own small square/rect,
  transparent, element centred, standing on the bottom row.
- Scene cards 320×180 full scene; figures in close-ups ~70–120 px tall.
- Portraits 64×64, things 48×48, icons 16×16 (all transparent).

## Tools (run from the repo root `/Users/matteodecenzo/BBH`, Python = `feuria_art/.venv/bin/python`)
- `feuria_art/tools/espresso.py OUT.svg "prompt"`: espresso text→vector drawing (~30–120 s, shared
  throttle; run several in parallel with `&` … `wait`). espresso draws ONE subject well (a figure, a
  creature, an object, a building, a ship). It does NOT compose full scenes and ignores style words.
  Prompt pattern: "<subject>, full body / single object, centered, simple flat shapes, earthy colors,
  plain white background". For people add "facing right in three-quarter view".
- `feuria_art/tools/pixel_scene.py IN.svg OUT.svg --size WxH --fit contain [--chibi] [--portrait] [--name ID]`:
  espresso SVG → Feuria pixel SVG, one layer per labelled part, palette-snapped, outlined.
  `--chibi` for full-body figures, `--portrait` for 64×64 head-and-shoulders crops.
- `feuria_art/tools/pixl.py`: draw in code. `Canvas(w,h)`, `c.layer(name)` → `rect, frame, line, poly,
  ellipse, dither, grid(ASCII rows), dot, shade(), highlight(), outline(), keep_only(), erase()`;
  `sprite(path)` loads a pixel SVG, `c.place(spr, x, y, prefix=, anchor="feet")`; `c.save(path)`.
  Example: `feuria_art/examples/example_scene.py` (setting in code + an espresso figure).
- `feuria_art/tools/ink.py IN.svg OUT.svg --size 192x128`: one-ink newspaper print.
- `feuria_art/tools/preview.py OUT.png SCALE a.svg b.svg ...`: PNG contact sheet. **Always render your
  files and LOOK at the PNG (Read it)** before you call anything done.
- `feuria_art/tools/preview.py --check a.svg ...`: file-rule check (must print OK for every file).

## File rules (from the brief)
- One SVG per element, `viewBox="0 0 W H"` in pixels, `shape-rendering="crispEdges"`, whole pixels only,
  flat colours. No bitmaps, text, fonts, filters, gradients, scripts, links. Under 200 KB.
- Transparent background unless it is a full scene. Names lowercase-hyphen, exactly as listed.
- Layers: every meaningful thing its own `<g id>` (pixl layers / espresso parts) so Teo can edit it.

## Where things go
- Finished files: `feuria_art/out/<category>/<name>.svg` (only finished files there).
- Your scripts: `feuria_art/src/<category>/` (keep them: they make the art re-generatable).
- Intermediates (espresso SVGs, test renders): `feuria_art/work/<category>/`.
- Never edit `pixel_semantic.py`, `hierarchy.py`, `feuria_art/tools/*`, the map, or other categories' files.
