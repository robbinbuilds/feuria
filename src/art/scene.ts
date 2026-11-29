// How the map of Feuria is put together from the pieces Teo drew.
// Positions are in the pixels of the base map (400 x 180). A piece stands on its position ("feet": the middle of its
// bottom edge) or is centred on it. Teo's own anchor points (assets/feuria_art/out/map/feuria-map.json) are kept where
// he set them; the rest were placed by eye on a render of the map and can be moved freely.
import type { WorldParam } from '../engine/types.ts';

export interface Piece {
  art: string;
  x: number;
  y: number;
  at?: 'feet' | 'center'; // default: feet
  ground?: boolean; // lies flat under everything that stands
  id?: string; // lets a parameter state take this piece's place
}
const ground = (art: string, x: number, y: number): Piece => ({ art, x, y, at: 'center', ground: true });
const stand = (art: string, x: number, y: number, id?: string): Piece => ({ art, x, y, id });

// The layout of 29 November: six stages that never overlap, one per parameter, each on its own land (checked against
// the land of world-base.svg). Inside a stage stands only what that stage shows in balance; when the parameter nears
// or enters the red, the stage's picture takes its place and everything under it is cleared. Outside the stages: one
// landmark per terrazone, the foreign coasts, the beacons, and free ground for people and monuments.
export const SCENERY: Piece[] = [
  // foreign coasts
  ground('terrain-ameron', 56, 80), ground('terrain-qinara', 366, 90),
  stand('place-port-ameron', 62, 74), stand('place-port-qinara', 342, 98),
  stand('unit-ship-ameron', 90, 78), stand('unit-ship-qinara', 320, 108),
  // stage: roots, the northern woods
  ground('terrain-greywood', 250, 30),
  // stage: orbs, Hartmark's town
  ground('terrain-woods-hartmark', 192, 76), stand('place-town-hartmark', 192, 90),
  // stage: aether, the eastern works
  stand('place-aether-works', 274, 86), stand('place-academy-of-lutes', 290, 84), stand('unit-hollow', 260, 88),
  // stage: unity, the bridge and the three banners side by side
  ground('terrain-river', 234, 100), { art: 'place-bridge', x: 234, y: 104, at: 'center' },
  stand('banner-hartmark', 224, 114), stand('banner-franiona', 234, 114), stand('banner-lowmere', 244, 114),
  // stage: people, Franiona's square among its fields
  ground('terrain-fields-franiona', 142, 114), stand('place-square', 142, 124),
  // stage: independence, the southern harbour
  ground('terrain-dry-south', 248, 128), stand('place-harbour', 250, 146), stand('unit-ship-feuria', 264, 150),
  // one landmark per terrazone, on free ground
  stand('place-town-franiona', 162, 92), stand('place-windmills', 130, 142),
  stand('place-stables', 192, 110), stand('unit-drake', 202, 114),
  stand('place-mine', 284, 48), stand('place-town-lowmere', 264, 106), stand('place-watchtower', 304, 80),
];

/** Where the beacons of Ambio stand: alone, between Hartmark and the north. */
export const BEACONS = { x: 238, y: 74 };

/** The six stages: where each parameter shows. Teo's 48 x 40 picture stands here, drawn at STAGE_SCALE. */
export const STAGE_SCALE = 0.85;
export const STATE_SPOT: Record<WorldParam, { x: number; y: number; place: string }> = {
  roots: { x: 250, y: 44, place: 'The northern woods' },
  orbs: { x: 192, y: 94, place: 'The towns' },
  aether: { x: 276, y: 90, place: 'The aether works' },
  unity: { x: 234, y: 116, place: 'The bridge' },
  people: { x: 142, y: 128, place: 'The square' },
  independence: { x: 250, y: 150, place: 'The harbour' },
};

/** Where the ships of the two powers close in when Independence falls (centre of the 70 x 25 picture). */
export const PRESENCE = { ameron: { x: 118, y: 30 }, qinara: { x: 292, y: 162 } };

/** What each season lays over the map: sprites from that season's kit, standing on the given points. */
export const SEASON_LAYER: Record<string, { sprite: string; x: number; y: number }[]> = {
  winter: [
    { sprite: 'snow-cap-roof-16', x: 196, y: 71 }, { sprite: 'snow-cap-roof-16', x: 156, y: 89 }, { sprite: 'snow-cap-roof-16', x: 254, y: 65 },
    { sprite: 'snow-cap-roof-12', x: 182, y: 84 }, { sprite: 'snow-cap-tree-large', x: 180, y: 70 }, { sprite: 'snow-cap-tree-large', x: 204, y: 72 },
    { sprite: 'snow-cap-tree-small', x: 222, y: 66 }, { sprite: 'snow-cap-tree-small', x: 240, y: 68 }, { sprite: 'snow-cap-pine', x: 232, y: 22 }, { sprite: 'snow-cap-pine', x: 244, y: 26 }, { sprite: 'snow-cap-pine', x: 270, y: 28 },
    { sprite: 'smoke-puff-medium', x: 200, y: 66 }, { sprite: 'smoke-puff-small', x: 160, y: 84 }, { sprite: 'smoke-puff-drift', x: 258, y: 60 },
    { sprite: 'snow-drift-wide', x: 150, y: 132 }, { sprite: 'snow-drift-patch', x: 128, y: 126 }, { sprite: 'snow-drift-wide', x: 274, y: 112 }, { sprite: 'snow-drift-small', x: 214, y: 124 }, { sprite: 'snow-drift-patch', x: 290, y: 48 },
    { sprite: 'ice-floes', x: 216, y: 48 }, { sprite: 'ice-floes', x: 262, y: 20 }, { sprite: 'ice-floes', x: 150, y: 70 },
  ],
  spring: [
    { sprite: 'blossom-tree-large', x: 150, y: 112 }, { sprite: 'blossom-tree-small', x: 170, y: 122 }, { sprite: 'blossom-tree-white', x: 128, y: 134 }, { sprite: 'blossom-tree-leafing', x: 206, y: 96 },
    { sprite: 'blossom-tree-small', x: 262, y: 90 }, { sprite: 'young-green-tree', x: 288, y: 110 }, { sprite: 'blossom-tree-white', x: 244, y: 100 },
    { sprite: 'sprouting-field', x: 146, y: 140 }, { sprite: 'meadow-flowers', x: 272, y: 114 }, { sprite: 'fresh-grass-tufts', x: 218, y: 128 }, { sprite: 'meadow-flowers', x: 186, y: 108 },
    { sprite: 'bird-flock', x: 190, y: 50 }, { sprite: 'bird-pair', x: 120, y: 96 }, { sprite: 'bird-single', x: 300, y: 40 }, { sprite: 'petals-drift', x: 162, y: 108 },
  ],
  summer: [
    { sprite: 'water-glints-row', x: 108, y: 120 }, { sprite: 'water-glints-scatter', x: 196, y: 150 }, { sprite: 'water-glint-sun', x: 312, y: 56 }, { sprite: 'water-glints-row', x: 250, y: 12 },
    { sprite: 'water-glint-star', x: 100, y: 60 }, { sprite: 'water-glints-scatter', x: 300, y: 150 }, { sprite: 'water-glint-dash', x: 170, y: 62 },
    { sprite: 'gulls-group', x: 124, y: 78 }, { sprite: 'gull-single', x: 250, y: 150 }, { sprite: 'swallows-pair', x: 200, y: 60 }, { sprite: 'swallow-single', x: 270, y: 56 },
    { sprite: 'heat-haze-wide', x: 232, y: 142 }, { sprite: 'heat-haze-small', x: 288, y: 128 },
  ],
  autumn: [
    { sprite: 'autumn-tree-orange-large', x: 180, y: 76 }, { sprite: 'autumn-tree-mixed', x: 204, y: 78 }, { sprite: 'autumn-tree-brown', x: 190, y: 70 }, { sprite: 'autumn-tree-orange-small', x: 222, y: 72 },
    { sprite: 'autumn-tree-thinning', x: 240, y: 74 }, { sprite: 'autumn-tree-mixed', x: 262, y: 92 }, { sprite: 'autumn-tree-orange-small', x: 150, y: 114 },
    { sprite: 'amber-field-patch', x: 132, y: 140 }, { sprite: 'stubble-rows', x: 152, y: 138 }, { sprite: 'haystack', x: 124, y: 128 }, { sprite: 'haystack', x: 146, y: 126 }, { sprite: 'amber-field-small', x: 276, y: 116 },
    { sprite: 'road-leaves-h', x: 176, y: 96 }, { sprite: 'leaf-pile', x: 200, y: 92 }, { sprite: 'falling-leaves', x: 214, y: 70 }, { sprite: 'leaves-scatter', x: 232, y: 86 },
  ],
};
