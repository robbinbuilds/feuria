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

export const SCENERY: Piece[] = [
  // the land itself
  ground('terrain-ameron', 52, 38), ground('terrain-ameron', 58, 122),
  ground('terrain-qinara', 368, 40), ground('terrain-qinara', 364, 140),
  ground('terrain-fields-franiona', 140, 128),
  ground('terrain-woods-hartmark', 192, 80),
  ground('terrain-greywood', 232, 76),
  ground('terrain-pines', 236, 28), ground('terrain-pines', 272, 34),
  ground('terrain-dry-south', 222, 134), ground('terrain-dry-south', 252, 124),
  ground('terrain-river', 226, 101),
  ground('place-road', 176, 94),
  stand('terrain-mountain-range', 204, 111), stand('terrain-mountain-large', 290, 47),
  stand('terrain-mountain-small', 300, 90), stand('terrain-mountain-small', 126, 64),
  // towns and places
  stand('place-town-hartmark', 196, 86, 'town-hartmark'), stand('place-town-franiona', 156, 104, 'town-franiona'), stand('place-town-lowmere', 254, 80),
  stand('place-academy-of-lutes', 267, 72), stand('place-stables', 182, 94), stand('place-windmills', 138, 126),
  stand('place-harbour', 145, 88), stand('place-harbour', 232, 56), stand('place-harbour', 248, 136, 'harbour'),
  { art: 'place-bridge', x: 226, y: 100, at: 'center', id: 'bridge' },
  stand('place-watchtower', 296, 72), stand('place-port-ameron', 62, 74), stand('place-port-qinara', 342, 98),
  stand('place-aether-works', 276, 92, 'aether-works'), stand('place-mine', 244, 88, 'mine'), stand('place-square', 164, 116, 'square'),
  // ships, wagons, drakes and banners
  stand('unit-ship-feuria', 130, 88), stand('unit-ship-feuria', 256, 53), stand('unit-ship-feuria', 234, 142),
  stand('unit-ship-ameron', 90, 78), stand('unit-ship-qinara', 320, 108),
  stand('unit-drake', 172, 98), stand('unit-drake', 190, 99), stand('unit-wagon', 170, 100), stand('unit-hollow', 290, 92),
  stand('banner-hartmark', 208, 80), stand('banner-franiona', 168, 98), stand('banner-lowmere', 243, 74),
  stand('banner-ameron', 76, 64), stand('banner-qinara', 328, 88), stand('banner-feuria', 226, 62),
];

/** Where the beacons of Ambio stand. */
export const BEACONS = { x: 212, y: 64 };

/** Where each parameter shows when it is in the red: Teo's 48 x 40 picture stands here and hides the pieces it replaces. */
export const STATE_SPOT: Record<WorldParam, { x: number; y: number; place: string; hides: string[] }> = {
  roots: { x: 252, y: 46, place: 'The northern woods', hides: [] },
  orbs: { x: 196, y: 98, place: 'The towns', hides: ['town-hartmark'] },
  aether: { x: 278, y: 96, place: 'The aether works', hides: ['aether-works'] },
  unity: { x: 226, y: 112, place: 'The bridge', hides: ['bridge'] },
  people: { x: 160, y: 122, place: 'The square', hides: ['square', 'town-franiona'] },
  independence: { x: 246, y: 144, place: 'The harbour', hides: ['harbour'] },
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
