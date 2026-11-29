// Every picture the game expects, by file name and size in pixels. This is the long list of the art brief.
// The game finds a picture by its name, so this file is the contract between the art and the code.
import { WORLD_PARAMS } from '../engine/types.ts';
import { names } from '../names.ts';

export interface Asset {
  name: string; // file name without .svg
  list: string; // A to I, as in the brief
  group: string;
  w: number;
  h: number;
}
/**
 * The map of Feuria, seen from above. Positions are in the pixels of the map file (world-base.svg, 400 x 180):
 * Ameron's coast on the left edge, Qinara's on the right, Feuria in the middle.
 * They were read off the map Teo drew on 29 November. If the map changes, these change with it.
 */
export const MAP = { w: 400, h: 180 };
/** Where a point of the map lands in a 16 by 9 window that shows the middle of the map, in percent. */
export function mapPos(x: number, y: number): string {
  const shown = (MAP.h * 16) / 9; // the width of the map that fits the window
  return `left:${(((x - (MAP.w - shown) / 2) / shown) * 100).toFixed(2)}%;top:${((y / MAP.h) * 100).toFixed(2)}%`;
}
/** REGIONS: where the Feurians of a terrazone stand when they want to talk. Chosen on open ground, clear of the towns. */
export const REGIONS: Record<string, [number, number][]> = {
  // Free spots on each terrazone's land, clear of the six stages, the beacons and the names, spread apart (29 November layout).
  franiona: [[113, 135], [173, 110], [145, 144]],
  hartmark: [[184, 111], [207, 110]],
  lowmere: [[281, 41], [293, 51], [135, 80]],
};
/** Where the names of the lands are written. */
export const LABELS: Record<string, [number, number]> = { franiona: [128, 154], hartmark: [190, 56], lowmere: [292, 122], ameron: [60, 98], qinara: [346, 120] };
export const SEASONS = ['winter', 'spring', 'summer', 'autumn'] as const;
const slug = (s: string) => s.toLowerCase().replace(/[^a-z]+/g, '-').replace(/^-|-$/g, '');

// The list follows the art as Teo delivered it on 29 November (assets/feuria_art/out), plus the one icon still to come.
// The map is built from pieces: terrain, places, units and season sprites are small pictures placed on the base map.
export const assets: Asset[] = [
  { name: 'place-academy-of-lutes', list: 'A', group: 'Map: places', w: 14, h: 24 },
  { name: 'place-aether-works', list: 'A', group: 'Map: places', w: 24, h: 18 },
  { name: 'place-beacons', list: 'A', group: 'Map: places', w: 26, h: 16 },
  { name: 'place-bridge', list: 'A', group: 'Map: places', w: 22, h: 10 },
  { name: 'place-harbour', list: 'A', group: 'Map: places', w: 26, h: 16 },
  { name: 'place-mine', list: 'A', group: 'Map: places', w: 16, h: 12 },
  { name: 'place-port-ameron', list: 'A', group: 'Map: places', w: 30, h: 26 },
  { name: 'place-port-qinara', list: 'A', group: 'Map: places', w: 30, h: 26 },
  { name: 'place-road', list: 'A', group: 'Map: places', w: 32, h: 8 },
  { name: 'place-square', list: 'A', group: 'Map: places', w: 22, h: 16 },
  { name: 'place-stables', list: 'A', group: 'Map: places', w: 22, h: 14 },
  { name: 'place-town-franiona', list: 'A', group: 'Map: places', w: 24, h: 20 },
  { name: 'place-town-hartmark', list: 'A', group: 'Map: places', w: 24, h: 20 },
  { name: 'place-town-lowmere', list: 'A', group: 'Map: places', w: 24, h: 20 },
  { name: 'place-watchtower', list: 'A', group: 'Map: places', w: 10, h: 20 },
  { name: 'place-windmills', list: 'A', group: 'Map: places', w: 22, h: 16 },
  { name: 'ambio-none', list: 'A', group: 'Map: ships, units, banners, beacons', w: 26, h: 20 },
  { name: 'ambio-ready', list: 'A', group: 'Map: ships, units, banners, beacons', w: 26, h: 20 },
  { name: 'ambio-some', list: 'A', group: 'Map: ships, units, banners, beacons', w: 26, h: 20 },
  { name: 'banner-ameron', list: 'A', group: 'Map: ships, units, banners, beacons', w: 8, h: 14 },
  { name: 'banner-feuria', list: 'A', group: 'Map: ships, units, banners, beacons', w: 12, h: 16 },
  { name: 'banner-franiona', list: 'A', group: 'Map: ships, units, banners, beacons', w: 8, h: 14 },
  { name: 'banner-hartmark', list: 'A', group: 'Map: ships, units, banners, beacons', w: 8, h: 14 },
  { name: 'banner-lowmere', list: 'A', group: 'Map: ships, units, banners, beacons', w: 8, h: 14 },
  { name: 'banner-qinara', list: 'A', group: 'Map: ships, units, banners, beacons', w: 8, h: 14 },
  { name: 'unit-drake', list: 'A', group: 'Map: ships, units, banners, beacons', w: 10, h: 8 },
  { name: 'unit-hollow', list: 'A', group: 'Map: ships, units, banners, beacons', w: 7, h: 10 },
  { name: 'unit-ship-ameron', list: 'A', group: 'Map: ships, units, banners, beacons', w: 20, h: 16 },
  { name: 'unit-ship-feuria', list: 'A', group: 'Map: ships, units, banners, beacons', w: 18, h: 14 },
  { name: 'unit-ship-qinara', list: 'A', group: 'Map: ships, units, banners, beacons', w: 24, h: 14 },
  { name: 'unit-wagon', list: 'A', group: 'Map: ships, units, banners, beacons', w: 14, h: 8 },
  { name: 'terrain-ameron', list: 'A', group: 'Map: terrain', w: 48, h: 32 },
  { name: 'terrain-dry-south', list: 'A', group: 'Map: terrain', w: 32, h: 24 },
  { name: 'terrain-fields-franiona', list: 'A', group: 'Map: terrain', w: 48, h: 32 },
  { name: 'terrain-greywood', list: 'A', group: 'Map: terrain', w: 48, h: 32 },
  { name: 'terrain-mountain-large', list: 'A', group: 'Map: terrain', w: 17, h: 13 },
  { name: 'terrain-mountain-range', list: 'A', group: 'Map: terrain', w: 56, h: 18 },
  { name: 'terrain-mountain-small', list: 'A', group: 'Map: terrain', w: 11, h: 9 },
  { name: 'terrain-pines', list: 'A', group: 'Map: terrain', w: 32, h: 24 },
  { name: 'terrain-qinara', list: 'A', group: 'Map: terrain', w: 48, h: 32 },
  { name: 'terrain-river', list: 'A', group: 'Map: terrain', w: 48, h: 16 },
  { name: 'terrain-woods-hartmark', list: 'A', group: 'Map: terrain', w: 48, h: 32 },
  { name: 'world-base', list: 'A', group: 'The map', w: 400, h: 180 },
  { name: 'presence-ameron', list: 'B', group: 'Map: parameter states', w: 70, h: 25 },
  { name: 'presence-qinara', list: 'B', group: 'Map: parameter states', w: 70, h: 25 },
  { name: 'state-aether-high', list: 'B', group: 'Map: parameter states', w: 48, h: 40 },
  { name: 'state-aether-low', list: 'B', group: 'Map: parameter states', w: 48, h: 40 },
  { name: 'state-independence-high', list: 'B', group: 'Map: parameter states', w: 48, h: 40 },
  { name: 'state-independence-low', list: 'B', group: 'Map: parameter states', w: 48, h: 40 },
  { name: 'state-orbs-high', list: 'B', group: 'Map: parameter states', w: 48, h: 40 },
  { name: 'state-orbs-low', list: 'B', group: 'Map: parameter states', w: 48, h: 40 },
  { name: 'state-people-high', list: 'B', group: 'Map: parameter states', w: 48, h: 40 },
  { name: 'state-people-low', list: 'B', group: 'Map: parameter states', w: 48, h: 40 },
  { name: 'state-roots-high', list: 'B', group: 'Map: parameter states', w: 48, h: 40 },
  { name: 'state-roots-low', list: 'B', group: 'Map: parameter states', w: 48, h: 40 },
  { name: 'state-unity-high', list: 'B', group: 'Map: parameter states', w: 48, h: 40 },
  { name: 'state-unity-low', list: 'B', group: 'Map: parameter states', w: 48, h: 40 },
  { name: 'season-autumn', list: 'B', group: 'Map: season kits', w: 64, h: 32 },
  { name: 'season-spring', list: 'B', group: 'Map: season kits', w: 64, h: 32 },
  { name: 'season-summer', list: 'B', group: 'Map: season kits', w: 64, h: 32 },
  { name: 'season-winter', list: 'B', group: 'Map: season kits', w: 64, h: 32 },
  { name: 'crisis-aether-high', list: 'C', group: 'Crises', w: 320, h: 180 },
  { name: 'crisis-aether-low', list: 'C', group: 'Crises', w: 320, h: 180 },
  { name: 'crisis-independence-high', list: 'C', group: 'Crises', w: 320, h: 180 },
  { name: 'crisis-independence-low', list: 'C', group: 'Crises', w: 320, h: 180 },
  { name: 'crisis-orbs-high', list: 'C', group: 'Crises', w: 320, h: 180 },
  { name: 'crisis-orbs-low', list: 'C', group: 'Crises', w: 320, h: 180 },
  { name: 'crisis-people-high', list: 'C', group: 'Crises', w: 320, h: 180 },
  { name: 'crisis-people-low', list: 'C', group: 'Crises', w: 320, h: 180 },
  { name: 'crisis-roots-high', list: 'C', group: 'Crises', w: 320, h: 180 },
  { name: 'crisis-roots-low', list: 'C', group: 'Crises', w: 320, h: 180 },
  { name: 'crisis-unity-high', list: 'C', group: 'Crises', w: 320, h: 180 },
  { name: 'crisis-unity-low', list: 'C', group: 'Crises', w: 320, h: 180 },
  { name: 'icon-aether', list: 'D', group: 'Icons', w: 16, h: 16 },
  { name: 'icon-ambio', list: 'D', group: 'Icons', w: 16, h: 16 },
  { name: 'icon-autumn', list: 'D', group: 'Icons', w: 16, h: 16 },
  { name: 'icon-conversation', list: 'D', group: 'Icons', w: 16, h: 16 },
  { name: 'icon-crisis', list: 'D', group: 'Icons', w: 16, h: 16 },
  { name: 'icon-independence', list: 'D', group: 'Icons', w: 16, h: 16 },
  { name: 'icon-orbs', list: 'D', group: 'Icons', w: 16, h: 16 },
  { name: 'icon-paper', list: 'D', group: 'Icons', w: 16, h: 16 },
  { name: 'icon-people', list: 'D', group: 'Icons', w: 16, h: 16 },
  { name: 'icon-roots', list: 'D', group: 'Icons', w: 16, h: 16 },
  { name: 'icon-spring', list: 'D', group: 'Icons', w: 16, h: 16 },
  { name: 'icon-summer', list: 'D', group: 'Icons', w: 16, h: 16 },
  { name: 'icon-unity', list: 'D', group: 'Icons', w: 16, h: 16 },
  { name: 'icon-winter', list: 'D', group: 'Icons', w: 16, h: 16 },
  { name: 'thing-aether-loom', list: 'D', group: 'Things', w: 48, h: 48 },
  { name: 'thing-banner-ameron', list: 'D', group: 'Things', w: 48, h: 48 },
  { name: 'thing-banner-qinara', list: 'D', group: 'Things', w: 48, h: 48 },
  { name: 'thing-crystal', list: 'D', group: 'Things', w: 48, h: 48 },
  { name: 'thing-drake', list: 'D', group: 'Things', w: 48, h: 48 },
  { name: 'thing-ember', list: 'D', group: 'Things', w: 48, h: 48 },
  { name: 'thing-hollow', list: 'D', group: 'Things', w: 48, h: 48 },
  { name: 'thing-letter', list: 'D', group: 'Things', w: 48, h: 48 },
  { name: 'thing-leyline', list: 'D', group: 'Things', w: 48, h: 48 },
  { name: 'thing-orb', list: 'D', group: 'Things', w: 48, h: 48 },
  { name: 'thing-orb-dim', list: 'D', group: 'Things', w: 48, h: 48 },
  { name: 'thing-stable', list: 'D', group: 'Things', w: 48, h: 48 },
  { name: 'portrait-aldric-thorn', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-ansel-brook', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-banker-qinara', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-berrin-holt', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-brenna-aldermoor', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-corin-ash', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-corvin-vael', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-dunmar-reed', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-edda-quill', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-envoy-ameron', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-garrick-stonehand', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-halvard-stone', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-hobb-underbough', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-idony-vale', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-ilse-marrow', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-joss-marrow', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-keth-arden', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-lysa-thorne', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-maud', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-mirel-tansy', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-nan-oakes', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-odalys-fenn', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-oswin-farrow', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-petra-lind', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-rurik-halloway', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-sela-brightwater', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-tamsin-reed', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-tobren-vale', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-wenna-loom', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'portrait-ysolde', list: 'E', group: 'Portraits', w: 64, h: 64 },
  { name: 'trouble-ageing-bad', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-ageing-good', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-ai-gap-bad', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-ai-gap-good', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-cars-bad', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-cars-good', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-defence-bad', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-defence-good', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-digital-bad', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-digital-good', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-energy-shock-bad', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-energy-shock-good', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-france-debt-bad', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-france-debt-good', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-housing-bad', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-housing-good', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-raw-materials-bad', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-raw-materials-good', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-startups-bad', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-startups-good', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-trade-bad', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-trade-good', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-turning-inward-bad', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-turning-inward-good', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-unrest-bad', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'trouble-unrest-good', list: 'F', group: 'Troubles', w: 320, h: 180 },
  { name: 'year-1', list: 'F', group: 'Year scenes', w: 320, h: 180 },
  { name: 'year-2', list: 'F', group: 'Year scenes', w: 320, h: 180 },
  { name: 'year-3', list: 'F', group: 'Year scenes', w: 320, h: 180 },
  { name: 'year-4', list: 'F', group: 'Year scenes', w: 320, h: 180 },
  { name: 'tp1-bold', list: 'G', group: 'Turning points', w: 320, h: 180 },
  { name: 'tp1-s1', list: 'G', group: 'Turning points', w: 320, h: 180 },
  { name: 'tp1-s2', list: 'G', group: 'Turning points', w: 320, h: 180 },
  { name: 'tp1-scene', list: 'G', group: 'Turning points', w: 320, h: 180 },
  { name: 'tp2-bold', list: 'G', group: 'Turning points', w: 320, h: 180 },
  { name: 'tp2-s1', list: 'G', group: 'Turning points', w: 320, h: 180 },
  { name: 'tp2-s2', list: 'G', group: 'Turning points', w: 320, h: 180 },
  { name: 'tp2-scene', list: 'G', group: 'Turning points', w: 320, h: 180 },
  { name: 'tp3-bold', list: 'G', group: 'Turning points', w: 320, h: 180 },
  { name: 'tp3-s1', list: 'G', group: 'Turning points', w: 320, h: 180 },
  { name: 'tp3-s2', list: 'G', group: 'Turning points', w: 320, h: 180 },
  { name: 'tp3-scene', list: 'G', group: 'Turning points', w: 320, h: 180 },
  { name: 'tp4-bold', list: 'G', group: 'Turning points', w: 320, h: 180 },
  { name: 'tp4-s1', list: 'G', group: 'Turning points', w: 320, h: 180 },
  { name: 'tp4-s2', list: 'G', group: 'Turning points', w: 320, h: 180 },
  { name: 'tp4-scene', list: 'G', group: 'Turning points', w: 320, h: 180 },
  { name: 'paper-balance', list: 'H', group: 'Newspaper', w: 192, h: 128 },
  { name: 'paper-emblem', list: 'H', group: 'Newspaper', w: 96, h: 48 },
  { name: 'paper-out-of-balance', list: 'H', group: 'Newspaper', w: 192, h: 128 },
  { name: 'paper-overreached', list: 'H', group: 'Newspaper', w: 192, h: 128 },
  { name: 'paper-spent', list: 'H', group: 'Newspaper', w: 192, h: 128 },
  { name: 'paper-stood-still', list: 'H', group: 'Newspaper', w: 192, h: 128 },
  { name: 'ui-button', list: 'I', group: 'Interface', w: 112, h: 18 },
  { name: 'ui-button-hover', list: 'I', group: 'Interface', w: 112, h: 18 },
  { name: 'ui-button-locked', list: 'I', group: 'Interface', w: 112, h: 18 },
  { name: 'ui-button-pressed', list: 'I', group: 'Interface', w: 112, h: 18 },
  { name: 'ui-crisis-banner', list: 'I', group: 'Interface', w: 320, h: 20 },
  { name: 'ui-frame', list: 'I', group: 'Interface', w: 480, h: 270 },
  { name: 'ui-meter', list: 'I', group: 'Interface', w: 56, h: 6 },
  { name: 'ui-meter-marker', list: 'I', group: 'Interface', w: 3, h: 8 },
  { name: 'ui-scroll', list: 'I', group: 'Interface', w: 400, h: 240 },
  { name: 'ui-season-now', list: 'I', group: 'Interface', w: 16, h: 16 },
  { name: 'ui-season-socket', list: 'I', group: 'Interface', w: 16, h: 16 },
  { name: 'ui-slot', list: 'I', group: 'Interface', w: 144, h: 32 },
  { name: 'ui-slot-ambitious', list: 'I', group: 'Interface', w: 144, h: 32 },
  { name: 'ui-slot-crisis', list: 'I', group: 'Interface', w: 144, h: 32 },
  { name: 'ui-slot-selected', list: 'I', group: 'Interface', w: 144, h: 32 },
  { name: 'ui-title', list: 'I', group: 'Interface', w: 240, h: 64 },
  // The logo of 29 November: eight frames, 110 ms each, shown in turn on the start screen.
  { name: 'ui-title-orbs', list: 'I', group: 'Interface', w: 232, h: 112 },
  ...[2, 3, 4, 5, 6, 7, 8].map((f) => ({ name: `ui-title-orbs-frame${f}`, list: 'I', group: 'Interface', w: 232, h: 112 })),
];
// Requested on 29 November with the logic changes (docs/art-requests.md and docs/art-requests-2.md).
for (const p of WORLD_PARAMS) for (const side of ['low', 'high']) assets.push({ name: `state-${p}-${side}-near`, list: 'B', group: 'Map: in-between states', w: 48, h: 40 });
for (const n of ['ambition-worked', 'ambition-failed', 'ambition-reckless', 'ambition-left', 'tide-pulling', 'tide-turned']) assets.push({ name: n, list: 'C', group: 'Moments', w: 320, h: 180 });
assets.push({ name: 'paper-reveal', list: 'H', group: 'Newspaper', w: 192, h: 128 }, { name: 'thing-wise-note', list: 'D', group: 'Things', w: 48, h: 48 });
// The Wise, who rises from the bottom of the screen after a season in which something happened (docs/art-requests-3.md).
assets.push({ name: 'wise-man', list: 'E', group: 'The Wise', w: 128, h: 128 }, { name: 'wise-man-frame2', list: 'E', group: 'The Wise', w: 128, h: 128 });
for (const who of ['ysolde', 'maud', 'sela-brightwater', 'ansel-brook', 'tamsin-reed', 'keth-arden', 'petra-lind', 'joss-marrow', 'idony-vale', 'berrin-holt', 'lysa-thorne', 'corin-ash']) assets.push({ name: `idea-${who}`, list: 'C', group: 'Scenes: ideas', w: 320, h: 180 });
for (const id of ['tolls', 'cheap-hollows', 'dry-summer', 'drake-sickness', 'ember-road', 'dark-leyline', 'closed-road', 'march', 'fleet-price', 'flood', 'old-debt', 'masters-leave', 'pamphlets', 'crystal-buyers', 'makers-return', 'common-chest', 'new-leyline', 'learn-from-us', 'backed-returns', 'sent-returns']) assets.push({ name: `event-${id}`, list: 'C', group: 'Scenes: urgent letters', w: 320, h: 180 });
// Teo's second delivery: a second frame for pieces that move, a walking figure for every character, and the map in each season.
export const SECOND_FRAME: string[] = ['ambio-none', 'ambio-ready', 'ambio-some', 'banner-ameron', 'banner-feuria', 'banner-franiona', 'banner-hartmark', 'banner-lowmere', 'banner-qinara', 'place-academy-of-lutes', 'place-aether-works', 'place-bridge', 'place-harbour', 'place-mine', 'place-port-ameron', 'place-port-qinara', 'place-square', 'place-stables', 'place-town-franiona', 'place-town-hartmark', 'place-town-lowmere', 'place-watchtower', 'place-windmills', 'presence-ameron', 'presence-qinara', 'state-aether-high', 'state-aether-low', 'state-independence-high', 'state-independence-low', 'state-orbs-high', 'state-orbs-low', 'state-people-high', 'state-people-low', 'state-roots-high', 'state-roots-low', 'state-unity-high', 'state-unity-low', 'terrain-dry-south', 'terrain-fields-franiona', 'terrain-greywood', 'terrain-pines', 'terrain-qinara', 'terrain-river', 'terrain-woods-hartmark', 'unit-drake', 'unit-hollow', 'unit-ship-ameron', 'unit-ship-feuria', 'unit-ship-qinara', 'unit-wagon'];
export const BODIES: string[] = ['aldric-thorn', 'ansel-brook', 'banker-qinara', 'berrin-holt', 'brenna-aldermoor', 'corin-ash', 'corvin-vael', 'dunmar-reed', 'edda-quill', 'envoy-ameron', 'garrick-stonehand', 'halvard-stone', 'hobb-underbough', 'idony-vale', 'ilse-marrow', 'joss-marrow', 'keth-arden', 'lysa-thorne', 'maud', 'mirel-tansy', 'nan-oakes', 'odalys-fenn', 'oswin-farrow', 'petra-lind', 'rurik-halloway', 'sela-brightwater', 'tamsin-reed', 'tobren-vale', 'wenna-loom', 'ysolde'];
for (const name of SECOND_FRAME) { const base = assets.find((a) => a.name === name); if (base) assets.push({ ...base, name: `${name}-frame2` }); }
for (const who of BODIES) for (const f of ['', '-frame2']) assets.push({ name: `body-${who}${f}`, list: 'C', group: 'Characters: walking figures', w: 64, h: 64 });
for (const season of ['winter', 'summer', 'autumn']) assets.push({ ...assets.find((a) => a.name === 'world-base')!, name: `world-base-${season}` });

const byName = new Map(assets.map((a) => [a.name, a]));
export const sizeOf = (name: string): [number, number] => { const a = byName.get(name); return a ? [a.w, a.h] : [0, 0]; };

/** The sprites inside each season kit: left, top, width, height on the 64 x 32 sheet. */
export const KITS: Record<string, Record<string, [number, number, number, number]>> = {"winter": {"snow-cap-town-roof": [0, 1, 9, 3], "snow-cap-roof-12": [10, 1, 14, 5], "snow-cap-roof-16": [25, 1, 18, 6], "snow-cap-tree-small": [44, 1, 7, 3], "snow-cap-tree-large": [52, 1, 9, 4], "snow-cap-pine": [44, 7, 7, 5], "smoke-puff-small": [2, 8, 4, 5], "smoke-puff-medium": [8, 6, 6, 7], "smoke-puff-drift": [15, 7, 9, 7], "frozen-coast-edge-h": [1, 18, 24, 5], "frozen-coast-edge-v": [27, 16, 5, 14], "frozen-coast-corner": [34, 18, 7, 7], "ice-floes": [34, 27, 7, 3], "snow-drift-small": [44, 18, 4, 2], "snow-drift-wide": [50, 18, 10, 3], "snow-drift-patch": [44, 24, 12, 4], "snow-drift-specks": [58, 25, 4, 3]}, "spring": {"blossom-tree-small": [0, 2, 7, 7], "blossom-tree-large": [8, 0, 9, 9], "blossom-tree-white": [18, 2, 7, 7], "blossom-tree-leafing": [26, 0, 9, 9], "young-green-tree": [36, 2, 7, 7], "bird-single": [46, 2, 3, 2], "bird-pair": [51, 1, 7, 3], "bird-flock": [46, 6, 11, 5], "field-edge-h": [1, 13, 20, 4], "field-edge-v": [1, 19, 3, 12], "field-edge-corner": [6, 19, 8, 8], "sprouting-field": [16, 19, 15, 7], "meadow-flowers": [33, 22, 8, 4], "fresh-grass-tufts": [43, 22, 12, 5], "petals-drift": [56, 22, 4, 4]}, "summer": {"water-glint-star": [2, 3, 3, 3], "water-glint-dash": [8, 4, 3, 1], "water-glint-sun": [14, 2, 5, 5], "water-glints-scatter": [22, 2, 8, 5], "water-glints-row": [33, 4, 15, 2], "swallow-single": [2, 12, 5, 3], "swallows-pair": [10, 11, 8, 3], "gull-single": [21, 12, 5, 2], "gulls-group": [28, 10, 11, 5], "heat-haze-small": [2, 20, 9, 5], "heat-haze-wide": [14, 19, 17, 7], "heat-haze-tall": [34, 17, 3, 10]}, "autumn": {"autumn-tree-orange-small": [0, 2, 7, 7], "autumn-tree-orange-large": [8, 0, 9, 9], "autumn-tree-brown": [18, 2, 7, 7], "autumn-tree-mixed": [26, 0, 9, 9], "autumn-tree-thinning": [36, 2, 7, 7], "falling-leaves": [45, 2, 4, 5], "leaf-pile": [50, 4, 6, 4], "road-leaves-h": [1, 13, 20, 4], "road-leaves-diag": [24, 12, 14, 8], "leaves-scatter": [1, 19, 6, 4], "amber-field-patch": [9, 18, 16, 8], "amber-field-small": [28, 22, 8, 5], "stubble-rows": [39, 19, 12, 8], "haystack": [53, 20, 6, 5]}};

export interface Checked { name: string; known: boolean; problems: string[]; kb: number }

/** Checks one SVG file against the file rules of the brief. */
export function checkSvg(name: string, svg: string): Checked {
  const asset = assets.find((a) => a.name === name);
  const problems: string[] = [];
  const kb = Math.round(svg.length / 1024);
  if (!asset) problems.push('this name is not on the list: check the spelling');
  const root = svg.match(/<svg\b[^>]*>/i)?.[0];
  if (!root) return { name, known: !!asset, problems: ['not an SVG file'], kb };
  const vb = root.match(/viewBox\s*=\s*["']\s*([-\d.]+)[\s,]+([-\d.]+)[\s,]+([-\d.]+)[\s,]+([-\d.]+)/i);
  if (!vb) problems.push('no viewBox');
  else if (false) {
  } else if (asset && (Number(vb[3]) !== asset.w || Number(vb[4]) !== asset.h || Number(vb[1]) !== 0 || Number(vb[2]) !== 0))
    problems.push(`viewBox is ${vb.slice(1).join(' ')}, expected 0 0 ${asset.w} ${asset.h}`);
  if (!/shape-rendering\s*=\s*["']crispEdges["']/i.test(root) && !/shape-rendering\s*:\s*crispEdges/i.test(svg)) problems.push('no shape-rendering="crispEdges" on the root (the game adds it, but pixels may blur elsewhere)');
  if (/<image\b/i.test(svg)) problems.push('contains an embedded bitmap');
  if (/<text\b/i.test(svg)) problems.push('contains text: lettering must be drawn as pixels');
  if (/<script\b/i.test(svg)) problems.push('contains a script');
  if (/<(linearGradient|radialGradient|filter)\b/i.test(svg)) problems.push('contains a gradient or filter');
  if (/(href|src)\s*=\s*["']https?:/i.test(svg)) problems.push('links to an outside file');
  if (kb > 200) problems.push(`${kb} KB: over the 200 KB guide`);
  return { name, known: !!asset, problems, kb };
}
