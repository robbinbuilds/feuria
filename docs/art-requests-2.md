# Feuria: art requests, round 2 (29 Nov 2026)

Full-screen scenes for the characters who bring a moment of their own. While the player reads their letter,
the map window (exactly 320 × 180) is replaced by their scene, so these are the same size and kind as the
crisis scenes (list C of the brief). The 12 crisis scenes already exist and are used for crisis letters.

Same file rules as before: one SVG each, pixel art on a whole-pixel grid, flat colours, `viewBox` = the size,
`shape-rendering="crispEdges"` on the root, no text, gradients, filters or bitmaps, under 200 KB, full scene
(no transparency). Names exactly as written. Drop them in `src/ui/public/art/`; a missing one simply shows the map.

The game puts a caption bar along the bottom-left (about 1/4 of the width, 12 px high), so keep the bottom-left
corner calm. One or two figures in the foreground carry each scene; the person speaking should match their portrait.

## 1. The ambitious Feurians' ideas (12 files): do these first

Each scene shows the person with their idea as it would look if it were tried: a promise, not a result. It must
not show whether the idea is sound or reckless (the player has to find out), so: hopeful, a little uncertain,
never triumphant, never doomed. Put a small spark of the Ambio colour on the idea itself.

| File | Who | The idea, as the game tells it | What to draw |
|---|---|---|---|
| `idea-ysolde.svg` | Ysolde of Hartmark | Cross the old drake stock with aether craft: a drake that outworks any Hollow | A stable yard at dawn. Ysolde with goggles beside a young drake wearing a harness threaded with pale aether light. A Hollow watches from the road |
| `idea-maud.svg` | Maud the ferrywoman | Bring the river towns into one league, so goods move like water | A wide river with three small river towns along it, each with a different toll post. Maud on her ferry, pointing downstream, a rope over her shoulder |
| `idea-sela-brightwater.svg` | Sela Brightwater, crystal cutter | Cut crystal fine enough for aether work, the first in Feuria | A small dark workshop, a cold furnace. Sela at a bench with a lens over one eye, holding up a raw crystal with a blue core to the window light |
| `idea-ansel-brook.svg` | Ansel Brook, miller of Franiona | Windmills on every ridge of Franiona, feeding the leylines for ever | Franiona's ridges at sunset. Ansel in the foreground with a small model sail; on every ridge behind him, a windmill sketched in as a bare frame |
| `idea-tamsin-reed.svg` | Tamsin Reed, ember trader | Buy ember for all terrazones at once, to pay one price | A harbour quay. Tamsin with a tally stick before three terrazone banners side by side, and one great ember ship coming in |
| `idea-keth-arden.svg` | Keth Arden, tinkerer (high risk) | Draw warmth from the deep rock: no ember, no smoke | A hillside with a tall wooden drill tower. Keth with a miner's lamp at the mouth of a deep shaft, warm red light rising from below |
| `idea-petra-lind.svg` | Petra Lind, shipwright | Fast ships to guard our own coast, from our own yards | A Feurian shipyard. A sleek hull on the slip, half planked. Petra with a carpenter's pencil and plans, wood shavings everywhere |
| `idea-joss-marrow.svg` | Joss Marrow, signaller | A chain of signal towers linking every terrazone | A hilltop at dusk. Joss with signal flags on a new tower; on the far hills, two more towers answering with small fires |
| `idea-idony-vale.svg` | Idony Vale, alchemist (high risk) | Grow crystal in a vat: no mine, no Qinara | A cluttered alchemist's cellar. Idony leaning over a large glass vat in which a crystal is growing, bubbling, blue-lit |
| `idea-berrin-holt.svg` | Berrin Holt, clerk | One book of law for all terrazones: one seal, one court | A moot hall doorway. Berrin holding up a thick bound book before three moot benches with three different banners |
| `idea-lysa-thorne.svg` | Lysa Thorne, teacher | A school on wheels, bringing aether craft to every village | A village green. A large wagon converted into a classroom, a slate board on its side, children climbing in, Lysa at the steps |
| `idea-corin-ash.svg` | Corin Ash, surveyor (high risk) | A canal from the northern lakes to the southern harbours | A wide valley seen from above. Corin with a sighting tool on a tripod; a line of stakes running across the whole land to the sea |

## 2. Urgent letters: what just happened (20 files)

Each event arrives as one urgent letter that waits one season. Draw the moment it happened, at street level.
Ameron's and Qinara's colours where they appear. Events 14 to 18 are chances (good news that comes because
Feuria dares): give them warmer light than the troubles.

| File | Title in the game | What to draw |
|---|---|---|
| `event-tolls.svg` | Ameron doubles its harbour tolls | Ameron's quay: a toll board being repainted with a bigger price, Feurian carts waiting, an Ameron clerk with a hand out |
| `event-cheap-hollows.svg` | Qinara sells Hollows for less than they cost to make | A Feurian quay stacked with crates of Hollows in Qinara's colour; a smith staring at a price tag pinned to one |
| `event-dry-summer.svg` | The rains have failed | Franiona's fields cracked and yellow under a white sky; a half-empty granary, a farmer with an empty bucket |
| `event-drake-sickness.svg` | A sickness among the riding drakes | A Hartmark stable: drakes lying in straw, a breeder with a lantern kneeling by one, a closed gate with a cloth tied to it |
| `event-ember-road.svg` | The eastern ember road is closed | A mountain road in the eastern marches blocked by a barrier and guards; ember carts turned back in the snow |
| `event-dark-leyline.svg` | A leyline goes dark | Night. A leyline marker stone gone dark, its line of light broken; two towns behind it without a lit window |
| `event-closed-road.svg` | Hartmark closes its road | The high road with a new gate in Hartmark's colours; carts from Franiona turned back, drivers arguing |
| `event-march.svg` | Stablehands march on the Council | A long line of stablehands on a country road toward a distant Council hall, more joining from a village |
| `event-fleet-price.svg` | Ameron names a price for its ships | Ameron's warships off the Feurian coast; an Ameron envoy on the quay unrolling a bill before the harbour master |
| `event-flood.svg` | The river has broken its banks in Lowmere | A Lowmere village under water, looms floating, weavers carrying bolts of cloth on their heads |
| `event-old-debt.svg` | Qinara's lenders call in an old debt | A Council chamber; Qinara's lenders with a very old scroll and a counting frame, the treasury keeper opening an almost empty chest |
| `event-masters-leave.svg` | Ameron courts the masters of the Academy of Lutes | The Academy steps; an Ameron envoy offering a purse to an old master in a scholar's gown, students watching from the windows |
| `event-pamphlets.svg` | Pamphlets nobody signed | A market square at night, pamphlets pasted on every wall and blowing in the street, a figure in a hood slipping away |
| `event-crystal-buyers.svg` | Qinara's buyers ask for Feurian crystal (chance) | A Feurian workshop door; Qinara buyers in fine robes bowing, a crate of cut crystal glowing between them and the cutters |
| `event-makers-return.svg` | Feurian makers want to come home from Ameron (chance) | A Feurian ship arriving; makers with tool rolls coming down the gangplank, families waiting on the quay |
| `event-common-chest.svg` | The terrazones propose a common chest (chance) | Three stewards with three terrazone banners carrying one large chest together into a hall |
| `event-new-leyline.svg` | A Feurian design for a better leyline (chance) | A Lowmere workshop; a new leyline marker on the bench, its light line bright and steady, makers gathered round |
| `event-learn-from-us.svg` | Ameron sends pupils, not buyers (chance) | Young smiths in Ameron's colour arriving at a Feurian forge with notebooks, a Feurian master showing them the anvil |
| `event-backed-returns.svg` | Ameron wants to buy what a backed Feurian built | A Feurian workshop that clearly works (a new machine, smoke, apprentices); an Ameron envoy at the door with an open chest of orbs. Keep the maker generic: it can be any backed Feurian |
| `event-sent-returns.svg` | Someone turned away now sells from Ameron | An Ameron market stall selling a clever Feurian-looking invention, a queue of buyers; on the stall a small Feurian charm, turned upside down. Generic maker |

## 3. The Wise (1 file)

| File | Size | What to draw |
|---|---|---|
| `thing-wise-note.svg` | 48 × 48, transparent | A folded note sealed with dark blue wax pressed with a small eye or star. It sits beside the note from the Wise at the start of each year |

## Order

1. The 12 ideas.
2. `thing-wise-note`.
3. The 20 events, troubles first (they come more often), then the chances.
