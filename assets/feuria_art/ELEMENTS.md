# Feuria: elements to generate

Every element is made on its own as an editable SVG, then combined at the end. Elements that sit on the
map are placed with `out/map/feuria-map.json` (one place per anchor). The map is 400 × 180.

How each element is made:
- **espresso**: espresso draws it → converted to pixel layers (characters, objects, buildings, ships, creatures)
- **code**: drawn in code with the shared palette (terrain, overlays, icons, UI frames, settings of scenes)
- **scene**: code-drawn setting + espresso figures placed on it

## Part 1: on the map

### 1. Terrain (permanent, transparent overlays on the base map) · 400 × 180 · code

| # | Element | Where | Notes |
|---|---|---|---|
| 1 | `terrain-franiona-fields` | Franiona | Wheat and green field patchwork |
| 2 | `terrain-hartmark-woods` | Hartmark | Dense woods with clearings |
| 3 | `terrain-greywood` | Hartmark/Lowmere edge | The oldest forest; Roots lives here |
| 4 | `terrain-mountains` | Southern wall, north spine, east arc, west ridge | Peaks with snow caps |
| 5 | `terrain-rivers` | Long river, west river, Hartmark river | Thin water lines |
| 6 | `terrain-north-pines` / `terrain-dry-south` | North arm, south peninsulas, far east | Regional colour |
| 7 | `terrain-ameron` / `terrain-qinara` | Left / right edges | Foreign land detail, clearly not Feurian |

### 2. Places (small sprites placed on anchors) · about 12–24 px · espresso or code

| # | Element | Anchor | Notes |
|---|---|---|---|
| 8 | `place-town-hartmark` | hartmark-town | Timber, red-brown roofs, lit windows (Orbs) |
| 9 | `place-town-franiona` | franiona-town | Wheat-gold roofs |
| 10 | `place-town-lowmere` | lowmere-town | Slate-blue roofs, weavers |
| 11 | `place-stables` | stables | Hartmark drake stables |
| 12 | `place-windmills` | windmills | Franiona |
| 13 | `place-academy-of-lutes` | academy-of-lutes | Tower, aether glow |
| 14 | `place-aether-works` | (new anchor near Hartmark) | Old workshops + one aether works (Aether) |
| 15 | `place-mine` | (Greywood edge) | Small mine entrance (Roots) |
| 16 | `place-harbour` ×3 | harbour-west / north / south | Quay, crates, hut (Independence) |
| 17 | `place-bridge` + `place-high-road` | bridge, road | Stone bridge, road between the 3 towns (Unity) |
| 18 | `place-square` | at a town | Square with well and stalls (People) |
| 19 | `place-watchtower` | marches-watch | Eastern marches |
| 20 | `place-beacons` | (ridge near the centre) | Ambio beacons |
| 21 | `place-port-ameron` / `place-port-qinara` | ameron-port / qinara-port | Their cities, own style |

### 3. Things that move or change on the map · map scale · espresso

| # | Element | Notes |
|---|---|---|
| 22 | `unit-ship-feuria` / `unit-ship-ameron` / `unit-ship-qinara` | Three ship styles, told apart at a glance |
| 23 | `unit-drake` / `unit-hollow` / `unit-wagon` | Tiny map figures |
| 24 | `banner-hartmark` / `-franiona` / `-lowmere` / `-ameron` / `-qinara` | Small banners on poles |
| 25 | `ambio-none` / `ambio-some` / `ambio-ready` | Beacons unlit / one lit / all lit |

### 4. Seasons (transparent overlays) · 400 × 180 · code

| # | Element | Notes |
|---|---|---|
| 26 | `season-winter` / `-spring` / `-summer` / `-autumn` | Snow, blossom, light, leaves; plus a sea/land tint. Thin, never hides the patches |

### 5. Parameter states (one patch per parameter in the red, covering only its own region) · 400 × 180 · code + espresso

| # | Parameter | Region on the map | Too low | Too high |
|---|---|---|---|---|
| 27 | Roots | Greywood, fields, mine | Stumps, grey rivers, open pit | Forest over roads and fields |
| 28 | Orbs | The towns | Dark windows, empty stores | Gilded, piled orbs, idle workshops |
| 29 | Aether | Aether works | Dark works, Ameron crates | Towers and smoke everywhere |
| 30 | Unity | Borders, road, bridge | Toll gates, queues, closed bridge | One table blocking the bridge |
| 31 | People | The square | Crowds, torches, tents | Endless festival, queues |
| 32 | Independence | Harbours + sea | Ameron/Qinara ships at the quays, soldiers | Empty sea, chain across the harbour |
| 33 | `presence-ameron` / `presence-qinara` | Sea near each power | Their ships closing in when Independence is low |

## Part 2: separate pictures (not on the map)

| # | Group | Count | Size | Method |
|---|---|---|---|---|
| 34 | Crises | 12 | 320 × 180 | scene |
| 35 | Portraits: letter writers, ambitious Feurians, Corvin, envoy, banker | 30 | 64 × 64 | espresso (face crop) |
| 36 | Things: orb, dim orb, drake, Hollow, aether loom, ember, leyline, crystal, stable door, letter, 2 banners | 12 | 48 × 48 | espresso |
| 37 | Icons: 7 parameters, 4 seasons, conversation, crisis | 13 | 16 × 16 | code |
| 38 | Year scenes | 4 | 320 × 180 | scene |
| 39 | Troubles (good / bad pairs) | 26 | 320 × 180 | scene |
| 40 | Turning points (scene + 3 choices per year) | 16 | 320 × 180 | scene |
| 41 | Newspaper emblem + 5 front pages | 6 | 96 × 48 / 192 × 128 | code + ink |
| 42 | Interface: frame, slots, buttons, sockets, meter, banner, scroll, title | 16 | various | code |

## Suggested order

1. Terrain (1–7), so the map looks alive again in a controlled way
2. Places (8–21), placed on the anchors
3. Banners, ships, units, beacons (22–25)
4. Seasons (26)
5. Parameter patches (27–33)
6. Separate pictures: icons and things first (36–37), then portraits (35), crises (34), the rest last

## Open point

The brief describes the world view as a 320 × 180 **view from a hill** with six fixed areas
(`world-base.svg`, `patch-*.svg`, `sky-*.svg`, `top-*.svg`). We are building a **top-down map** at
400 × 180 instead. The patches and seasons above are adapted to map regions; the game's layer names
and sizes in the brief need to be updated to match, or the hill view made as well.
