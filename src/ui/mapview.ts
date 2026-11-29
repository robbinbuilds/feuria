// Draws the map of Feuria from the pieces in src/art/scene.ts. Used by the game and by the art check page.
// Everything is placed in the pixels of the base map and shown through a 16 by 9 window on its middle.
import { KITS, MAP, sizeOf } from '../art/manifest.ts';
import { BEACONS, PRESENCE, SCENERY, SEASON_LAYER, STATE_SPOT } from '../art/scene.ts';
import type { Side, WorldParam } from '../engine/types.ts';

const SHOWN = (MAP.h * 16) / 9; // the width of the map that fits the window
const LEFT = (MAP.w - SHOWN) / 2;
const pct = (n: number, of: number) => `${((n / of) * 100).toFixed(3)}%`;

/** The place of a picture of `w` by `h` map pixels, standing on (x, y) or centred on it. */
export function boxStyle(x: number, y: number, w: number, h: number, at: 'feet' | 'center' = 'feet', z = 0): string {
  const left = Math.round(x - w / 2) - LEFT;
  const top = at === 'center' ? Math.round(y - h / 2) : y - h;
  return `left:${pct(left, SHOWN)};top:${pct(top, MAP.h)};width:${pct(w, SHOWN)};height:${pct(h, MAP.h)};z-index:${z}`;
}

export interface MapState {
  season: string; // winter, spring, summer, autumn
  red: Partial<Record<WorldParam, Side>>; // the parameters in a red zone
  near?: Partial<Record<WorldParam, Side>>; // close to a red zone: the map already starts to show it
  ambio: 'none' | 'some' | 'ready';
  presence: boolean; // the ships of the two powers are closing in
}

/** The map as a stack of pictures. `has` says which pictures exist; a missing one is simply left out. */
export interface Extra { src: string; x: number; y: number; w: number; h: number; title: string }
export function drawMap(m: MapState, has: (name: string) => boolean, extra: Extra[] = []): string {
  const out: string[] = [];
  const piece = (art: string, x: number, y: number, at: 'feet' | 'center' = 'feet', z = 0, cls = '') => {
    if (!has(art)) return;
    const [fw, fh] = sizeOf(art);
    // Scenery is drawn a little smaller than the states, so what changes stands out from what is always there.
    const k = art.startsWith('presence') ? 0.7 : cls.includes('state') || z <= 1 || art.startsWith('ambio') ? 1 : 0.8; // the foreign fleets are a warning at the edge, not the subject
    const w = Math.round(fw * k), h = Math.round(fh * k);
    const two = has(`${art}-frame2`); // a piece with a second frame moves: the two are shown in turn
    // pieces do not all move at the same moment: each starts its turn a little later, by where it stands
    const delay = two ? `;animation-delay:-${((x * 7 + y * 13) % 12) / 10}s` : '';
    out.push(`<img class="px mp ${cls} ${two ? 'f1' : ''}" src="/art/${art}.svg" alt="" style="${boxStyle(x, y, w, h, at, z)}${delay}">`);
    if (two) out.push(`<img class="px mp ${cls} f2" src="/art/${art}-frame2.svg" alt="" style="${boxStyle(x, y, w, h, at, z)}${delay}">`);
  };
  const base = has(`world-base-${m.season}`) ? `world-base-${m.season}` : 'world-base'; // the land itself changes with the season
  if (has(base)) out.push(`<img class="px mapbase" src="/art/${base}.svg" alt="">`);
  // a state that has a picture takes the place of the pieces it replaces
  const shown = (Object.keys(m.red) as WorldParam[]).filter((p) => has(`state-${p}-${m.red[p]}`));
  // Close to the red, the place already changes: its own in-between picture, or else the red picture, faded.
  const near = (Object.keys(m.near ?? {}) as WorldParam[]).filter((p) => !m.red[p]).map((p) => {
    const side = m.near![p]!;
    const own = `state-${p}-${side}-near`;
    return has(own) ? { p, art: own, cls: 'state' } : has(`state-${p}-${side}`) ? { p, art: `state-${p}-${side}`, cls: 'state nearred' } : null;
  }).filter((x): x is { p: WorldParam; art: string; cls: string } => x !== null);
  const hidden = new Set([...shown, ...near.filter((n) => n.cls === 'state').map((n) => n.p)].flatMap((p) => STATE_SPOT[p].hides));
  for (const p of SCENERY) if (!p.id || !hidden.has(p.id)) piece(p.art, p.x, p.y, p.at ?? 'feet', p.ground ? 1 : 10 + p.y);
  piece(`ambio-${m.ambio}`, BEACONS.x, BEACONS.y, 'feet', 10 + BEACONS.y);
  const kit = `season-${m.season}`;
  if (has(kit))
    for (const s of SEASON_LAYER[m.season] ?? []) {
      const b = KITS[m.season]?.[s.sprite];
      if (!b) continue;
      const [sx, sy, w, h] = b;
      // one sprite cut out of the season's sheet
      out.push(`<span class="px mp kit" style="${boxStyle(s.x, s.y, w, h, 'feet', 12 + s.y)};background-image:url(/art/${kit}.svg);background-size:${pct(64, w)} ${pct(32, h)};background-position:${64 === w ? 0 : pct(sx, 64 - w)} ${32 === h ? 0 : pct(sy, 32 - h)}"></span>`);
    }
  for (const p of shown) piece(`state-${p}-${m.red[p]}`, STATE_SPOT[p].x, STATE_SPOT[p].y, 'feet', 10 + STATE_SPOT[p].y, 'state');
  for (const n of near) piece(n.art, STATE_SPOT[n.p].x, STATE_SPOT[n.p].y, 'feet', 10 + STATE_SPOT[n.p].y, n.cls);
  // what the player's own decisions left standing: drawn while the game was played
  for (const e of extra) out.push(`<img class="px mp monument" src="${e.src}" alt="" title="${e.title.replace(/"/g, '&quot;')}" style="${boxStyle(e.x, e.y, e.w, e.h, 'feet', 12 + e.y)}">`);
  if (m.presence) { piece('presence-ameron', PRESENCE.ameron.x, PRESENCE.ameron.y, 'center', 300); piece('presence-qinara', PRESENCE.qinara.x, PRESENCE.qinara.y, 'center', 300); }
  out.push(`<span class="seasontint ${m.season}"></span>`);
  return out.join('');
}
