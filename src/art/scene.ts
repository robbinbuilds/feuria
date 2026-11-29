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

/**
 * What each season lays over the map: sprites from that season's kit, standing on the given points.
 * Placed for the layout of 29 November by a search: ground sprites on land, water sprites on the sea, and none on a stage
 * or a building (so nothing floats where a piece used to be). Roof snow is left out: the winter map already snows the land.
 */
export const SEASON_LAYER: Record<string, { sprite: string; x: number; y: number }[]> = {
  winter: [{ sprite: 'smoke-puff-medium', x: 192, y: 60 }, { sprite: 'smoke-puff-small', x: 162, y: 75 }, { sprite: 'smoke-puff-drift', x: 278, y: 97 }, { sprite: 'snow-drift-wide', x: 116, y: 126 }, { sprite: 'snow-drift-patch', x: 145, y: 139 }, { sprite: 'snow-drift-small', x: 178, y: 112 }, { sprite: 'snow-drift-specks', x: 300, y: 101 }, { sprite: 'snow-drift-patch', x: 214, y: 38 }, { sprite: 'snow-drift-wide', x: 218, y: 130 }, { sprite: 'ice-floes', x: 150, y: 72 }, { sprite: 'ice-floes', x: 202, y: 52 }, { sprite: 'ice-floes', x: 300, y: 130 }, { sprite: 'ice-floes', x: 186, y: 140 }],
  spring: [{ sprite: 'blossom-tree-large', x: 117, y: 121 }, { sprite: 'blossom-tree-small', x: 145, y: 142 }, { sprite: 'blossom-tree-white', x: 176, y: 101 }, { sprite: 'blossom-tree-leafing', x: 217, y: 67 }, { sprite: 'young-green-tree', x: 300, y: 101 }, { sprite: 'blossom-tree-small', x: 212, y: 36 }, { sprite: 'blossom-tree-white', x: 218, y: 132 }, { sprite: 'meadow-flowers', x: 117, y: 138 }, { sprite: 'fresh-grass-tufts', x: 177, y: 114 }, { sprite: 'petals-drift', x: 165, y: 106 }, { sprite: 'bird-flock', x: 200, y: 50 }, { sprite: 'bird-pair', x: 120, y: 90 }, { sprite: 'bird-single', x: 300, y: 40 }],
  summer: [{ sprite: 'water-glints-row', x: 105, y: 120 }, { sprite: 'water-glints-scatter', x: 196, y: 150 }, { sprite: 'water-glint-sun', x: 312, y: 56 }, { sprite: 'water-glint-star', x: 100, y: 60 }, { sprite: 'water-glints-scatter', x: 300, y: 150 }, { sprite: 'water-glint-dash', x: 170, y: 62 }, { sprite: 'water-glints-row', x: 160, y: 160 }, { sprite: 'gulls-group', x: 124, y: 80 }, { sprite: 'gull-single', x: 230, y: 162 }, { sprite: 'swallows-pair', x: 200, y: 58 }, { sprite: 'swallow-single', x: 290, y: 30 }, { sprite: 'heat-haze-small', x: 293, y: 115 }],
  autumn: [{ sprite: 'autumn-tree-orange-large', x: 117, y: 121 }, { sprite: 'autumn-tree-mixed', x: 176, y: 103 }, { sprite: 'autumn-tree-brown', x: 216, y: 66 }, { sprite: 'autumn-tree-orange-small', x: 145, y: 142 }, { sprite: 'autumn-tree-thinning', x: 300, y: 101 }, { sprite: 'autumn-tree-mixed', x: 212, y: 36 }, { sprite: 'haystack', x: 126, y: 147 }, { sprite: 'haystack', x: 140, y: 147 }, { sprite: 'amber-field-small', x: 218, y: 130 }, { sprite: 'leaf-pile', x: 297, y: 112 }, { sprite: 'leaves-scatter', x: 180, y: 113 }, { sprite: 'falling-leaves', x: 214, y: 54 }],
};
