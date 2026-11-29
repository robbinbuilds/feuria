# Feuria: art requests, round 1 (29 Nov 2026)

New pictures the game needs for the logic changes on branch `teo/logic-and-art`.
Same file rules as the art brief: one SVG per picture, pixel art on a whole-pixel grid, flat colours,
`viewBox` = the size below, `shape-rendering="crispEdges"` on the root, no text, no gradients, no filters,
no bitmaps, under 200 KB. Transparent background unless it says "full scene". Names exactly as written.
Drop finished files in `src/ui/public/art/`. The game falls back to a plain box when a file is missing,
so they can arrive in any order.

Every existing picture in the manifest is already delivered except `icon-paper`. Everything below is new.

## 1. In-between map states (12 files): changes visible earlier — do these first

Today a parameter only changes the map once it is in the red, so for most of the game the map looks the same.
These are the step between "in balance" and "in the red": the game shows them as soon as a parameter is
close to its red zone (and fades them in). Draw each as a milder version of the existing
`state-<param>-<side>.svg`, same size, same spot, same viewpoint, so the three steps read as one sequence:
balance → near → red.

| File | Size | What to draw |
|---|---|---|
| `state-roots-low-near.svg` | 48 × 40 | The northern woods thinning: a few fresh stumps at the edge, the stream a little cloudy, one field turning yellow |
| `state-roots-high-near.svg` | 48 × 40 | The woods creeping outward: saplings on the fields, ivy on a fence, a keeper's sign going up |
| `state-orbs-low-near.svg` | 48 × 40 | The town with half its windows dark, one orb lamp out, a thin woodpile |
| `state-orbs-high-near.svg` | 48 × 40 | The town a little too bright: bunting, a heap of orbs by a door, one workshop shut |
| `state-aether-low-near.svg` | 48 × 40 | The aether works with one loom dark and a couple of crates in Ameron's colour at the door |
| `state-aether-high-near.svg` | 48 × 40 | One extra aether tower beside the works, a plume of smoke, two more Hollows |
| `state-unity-low-near.svg` | 48 × 40 | The bridge with a small toll hut going up at one end, two wagons waiting |
| `state-unity-high-near.svg` | 48 × 40 | A table being set up at the bridge end, a few seated figures, a wagon waiting |
| `state-people-low-near.svg` | 48 × 40 | The square with a small knot of people and two banners, one stall shut |
| `state-people-high-near.svg` | 48 × 40 | The square with garlands and a short queue of petitioners at a stall |
| `state-independence-low-near.svg` | 48 × 40 | The harbour with one foreign ship (Ameron's colour) at the quay beside the Feurian ones, a foreign clerk's desk |
| `state-independence-high-near.svg` | 48 × 40 | The harbour quiet: one Feurian ship tied up, a few bales stacking up, no foreign sail |

## 2. What an ambitious Feurian leaves behind (4 files): makes Ambio visible

Ambio is only earned by backing an ambitious Feurian whose idea works. Players do not notice it, because the
result is one line of text. These full scenes appear after the roll, so backing someone becomes a moment.
Use the Ambio colour (the beacon flame) as the thread: it appears when Ambio is won and is missing when it is not.

| File | Size | What to draw |
|---|---|---|
| `ambition-worked.svg` | 320 × 180, full scene | The idea built and working (a new workshop, a mill, a ship on the slip: keep it generic so it fits any idea). A small crowd around the maker. On the ridge behind, a beacon being lit in the Ambio colour |
| `ambition-failed.svg` | 320 × 180, full scene | The same kind of place: the attempt has not worked (a prototype collapsed, a sail torn), the maker sitting on a crate, a neighbour's hand on their shoulder. Dignified, not a disaster. The beacon behind is smoking, not lit |
| `ambition-reckless.svg` | 320 × 180, full scene | The idea did damage: a burst vat or a split dam, a scorched or flooded field, people staring. The beacon behind is dark |
| `ambition-left.svg` | 320 × 180, full scene | A figure with a bundle walking down the quay to a large ship in Ameron's colour. Behind them, a half-built Feurian workshop left empty. Dusk |

## 3. The tide (2 files): explains why standing still loses

Orbs, Independence and Aether slip every season; only Ambio holds the slip back. These two appear in the
briefing and whenever the tide changes.

| File | Size | What to draw |
|---|---|---|
| `tide-pulling.svg` | 320 × 180, full scene | Feuria's coast at evening. The sea is high and eating into the quay; on the horizon the large ships and towers of Ameron and Qinara. On the cliff, three beacon towers, all dark |
| `tide-turned.svg` | 320 × 180, full scene | The same view. All three beacons lit in the Ambio colour, the sea drawn back from the quay, Feurian ships putting out to sea, the foreign towers smaller on the horizon |

## 4. Small pieces (2 files)

| File | Size | What to draw |
|---|---|---|
| `icon-paper.svg` | 16 × 16 | A folded newspaper (The Weekly Orb), readable as a silhouette. Already on the manifest, never delivered |
| `paper-reveal.svg` | 192 × 128, one ink `#2b2118`, transparent | For the last edition, where the game says what Feuria was all along. The outsider (hooded, from behind) at a desk, holding a large round lens over the map of Feuria; inside the lens the coastline is drawn sharper and more familiar. No real names, flags or lettering |

## Order

1. The 12 in-between states (biggest effect on "the world changes too slowly to notice").
2. `ambition-worked`, `ambition-left` (then the other two).
3. `tide-pulling`, `tide-turned`.
4. `icon-paper`, `paper-reveal`.
