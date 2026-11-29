// Turns a flat vector drawing (as Espresso makes them) into Feuria pixel art: whole pixels, Teo's palette, a dark outline.
// It follows what Teo's own converter does (assets/feuria_art/tools/pixel_scene.py), written again here so the game needs no Python.
import { INK, OUTLINE, PALETTE } from '../art/palette.ts';

interface Shape { fill: [number, number, number]; polys: number[][]; box: [number, number, number, number] }

const rgb = (hex: string): [number, number, number] | null => {
  const m = hex.trim().match(/^#([0-9a-f]{3}|[0-9a-f]{6})$/i);
  if (!m) return null;
  const h = m[1].length === 3 ? m[1].split('').map((c) => c + c).join('') : m[1];
  return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
};
const PAL = PALETTE.map((p) => rgb(p)!);
function snap(c: [number, number, number]): string {
  let best = 0, bd = Infinity;
  PAL.forEach((p, i) => { const d = (p[0] - c[0]) ** 2 * 0.3 + (p[1] - c[1]) ** 2 * 0.59 + (p[2] - c[2]) ** 2 * 0.11; if (d < bd) { bd = d; best = i; } });
  return PALETTE[best];
}

/** One path's outline as closed polygons: lines kept, curves cut into short straight pieces. */
function flatten(d: string): number[][] {
  const tokens = d.match(/[a-zA-Z]|-?\d*\.?\d+(?:e[-+]?\d+)?/g) ?? [];
  const polys: number[][] = [];
  let cur: number[] = [], x = 0, y = 0, sx = 0, sy = 0, i = 0, cmd = '', px = 0, py = 0;
  const num = () => Number(tokens[i++]);
  const close = () => { if (cur.length >= 6) polys.push(cur); cur = []; };
  while (i < tokens.length) {
    if (/[a-zA-Z]/.test(tokens[i])) cmd = tokens[i++];
    const rel = cmd === cmd.toLowerCase(), ox = rel ? x : 0, oy = rel ? y : 0;
    switch (cmd.toUpperCase()) {
      case 'M': close(); x = ox + num(); y = oy + num(); sx = x; sy = y; cur.push(x, y); cmd = rel ? 'l' : 'L'; break;
      case 'L': x = ox + num(); y = oy + num(); cur.push(x, y); break;
      case 'H': x = ox + num(); cur.push(x, y); break;
      case 'V': y = oy + num(); cur.push(x, y); break;
      case 'C': case 'S': case 'Q': case 'T': {
        const C = cmd.toUpperCase();
        let x1: number, y1: number, x2: number, y2: number;
        if (C === 'C') { x1 = ox + num(); y1 = oy + num(); x2 = ox + num(); y2 = oy + num(); }
        else if (C === 'S') { x1 = 2 * x - px; y1 = 2 * y - py; x2 = ox + num(); y2 = oy + num(); }
        else if (C === 'Q') { const qx = ox + num(), qy = oy + num(); x1 = qx; y1 = qy; x2 = qx; y2 = qy; }
        else { x1 = x2 = 2 * x - px; y1 = y2 = 2 * y - py; }
        const ex = ox + num(), ey = oy + num();
        const quad = C === 'Q' || C === 'T';
        for (let k = 1; k <= 6; k++) {
          const t = k / 6, u = 1 - t;
          if (quad) cur.push(u * u * x + 2 * u * t * x1 + t * t * ex, u * u * y + 2 * u * t * y1 + t * t * ey);
          else cur.push(u ** 3 * x + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t ** 3 * ex, u ** 3 * y + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t ** 3 * ey);
        }
        px = x2; py = y2; x = ex; y = ey; break;
      }
      case 'A': { i += 5; x = ox + num(); y = oy + num(); cur.push(x, y); break; } // an arc is drawn as a straight line: rare, and small at this size
      case 'Z': x = sx; y = sy; close(); break;
      default: i++; // an unknown command: skip one token and go on
    }
    if (!'CSQT'.includes(cmd.toUpperCase())) { px = x; py = y; }
  }
  close();
  return polys;
}

function shapes(svg: string): { list: Shape[]; view: [number, number, number, number] } {
  const vb = svg.match(/viewBox="([^"]+)"/)?.[1].split(/[\s,]+/).map(Number) ?? [0, 0, 1024, 688];
  const list: Shape[] = [];
  let groupFill = '#000000';
  for (const tag of svg.matchAll(/<(g|path)\b([^>]*)>/g)) {
    const fill = tag[2].match(/\bfill="([^"]+)"/)?.[1];
    if (tag[1] === 'g') { if (fill) groupFill = fill; continue; }
    const d = tag[2].match(/\bd="([^"]+)"/)?.[1];
    const c = rgb(fill ?? groupFill);
    if (!d || !c) continue; // "none" or a paint we do not know: not drawn
    const polys = flatten(d);
    if (!polys.length) continue;
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const p of polys) for (let k = 0; k < p.length; k += 2) { x0 = Math.min(x0, p[k]); x1 = Math.max(x1, p[k]); y0 = Math.min(y0, p[k + 1]); y1 = Math.max(y1, p[k + 1]); }
    list.push({ fill: c, polys, box: [x0, y0, x1, y1] });
  }
  // a white or near-white sheet behind everything is the paper, not part of the drawing
  const [, , vw, vh] = vb;
  const paper = list[0];
  if (paper && paper.fill.every((v) => v > 235) && paper.box[2] - paper.box[0] > vw * 0.95 && paper.box[3] - paper.box[1] > vh * 0.95) list.shift();
  return { list, view: vb as [number, number, number, number] };
}

/** Is the point inside the shape? Nonzero winding over all its polygons, as SVG fills by default. */
function inside(s: Shape, x: number, y: number): boolean {
  if (x < s.box[0] || x > s.box[2] || y < s.box[1] || y > s.box[3]) return false;
  let wind = 0;
  for (const p of s.polys) {
    const n = p.length;
    for (let k = 0; k < n; k += 2) {
      const ax = p[k], ay = p[k + 1], bx = p[(k + 2) % n], by = p[(k + 3) % n];
      if (ay <= y) { if (by > y && (bx - ax) * (y - ay) - (x - ax) * (by - ay) > 0) wind++; }
      else if (by <= y && (bx - ax) * (y - ay) - (x - ax) * (by - ay) < 0) wind--;
    }
  }
  return wind !== 0;
}

export interface PixelOptions { w: number; h: number; ink?: boolean; outline?: boolean; margin?: number; colours?: number; trim?: boolean } // trim: cut the empty edges off, so the picture is as large as what was drawn // colours: at most this many, so a small drawing stays calm

/** The drawing as pixel art of w by h pixels, on a transparent ground, fitted inside with its proportions kept. */
export function pixelize(svg: string, o: PixelOptions): string {
  const { list } = shapes(svg);
  if (!list.length) throw new Error('nothing to draw');
  const margin = o.margin ?? 1;
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const s of list) { x0 = Math.min(x0, s.box[0]); y0 = Math.min(y0, s.box[1]); x1 = Math.max(x1, s.box[2]); y1 = Math.max(y1, s.box[3]); }
  const scale = Math.min((o.w - 2 * margin) / (x1 - x0), (o.h - 2 * margin) / (y1 - y0));
  const offX = (o.w - (x1 - x0) * scale) / 2, offY = o.h - margin - (y1 - y0) * scale; // centred, standing on the bottom
  const N = 3; // samples per pixel side
  const grid: (string | null)[] = new Array(o.w * o.h).fill(null);
  for (let py = 0; py < o.h; py++)
    for (let px = 0; px < o.w; px++) {
      const votes = new Map<number, number>();
      let hit = 0;
      for (let a = 0; a < N; a++)
        for (let b = 0; b < N; b++) {
          const sx = (px + (a + 0.5) / N - offX) / scale + x0, sy = (py + (b + 0.5) / N - offY) / scale + y0;
          for (let k = list.length - 1; k >= 0; k--) if (inside(list[k], sx, sy)) { votes.set(k, (votes.get(k) ?? 0) + 1); hit++; break; }
        }
      if (hit * 2 < N * N) continue; // less than half covered: left open
      const top = [...votes].sort((p, q) => q[1] - p[1])[0][0];
      grid[py * o.w + px] = snap(list[top].fill);
    }
  if (o.colours && !o.ink) {
    // keep the colours that cover most of the drawing; every other pixel takes the nearest of those
    const count = new Map<string, number>();
    for (const c of grid) if (c) count.set(c, (count.get(c) ?? 0) + 1);
    const keep = [...count].sort((a, b) => b[1] - a[1]).slice(0, o.colours).map(([c]) => c);
    const near = (c: string) => { const [r, g, b] = rgb(c)!; let best = keep[0], bd = Infinity; for (const k of keep) { const [kr, kg, kb] = rgb(k)!; const d = (kr - r) ** 2 + (kg - g) ** 2 + (kb - b) ** 2; if (d < bd) { bd = d; best = k; } } return best; };
    for (let k = 0; k < grid.length; k++) if (grid[k] && !keep.includes(grid[k]!)) grid[k] = near(grid[k]!);
    // a single pixel that differs from all four neighbours is noise at this size: it takes its neighbours' colour
    const copy = [...grid];
    for (let y = 1; y < o.h - 1; y++) for (let x = 1; x < o.w - 1; x++) {
      const c = copy[y * o.w + x], l = copy[y * o.w + x - 1];
      if (c && l && c !== l && l === copy[y * o.w + x + 1] && l === copy[(y - 1) * o.w + x] && l === copy[(y + 1) * o.w + x]) grid[y * o.w + x] = l;
    }
  }
  const at = (x: number, y: number) => (x < 0 || y < 0 || x >= o.w || y >= o.h ? null : grid[y * o.w + x]);
  const out: (string | null)[] = [...grid];
  if (o.ink) {
    // newspaper print: one ink, dark tones solid, middle tones as a pattern of dots, light tones left as paper
    const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
    for (let y = 0; y < o.h; y++) for (let x = 0; x < o.w; x++) {
      const c = grid[y * o.w + x];
      if (!c) continue;
      const [r, g, b] = rgb(c)!;
      const light = (0.3 * r + 0.59 * g + 0.11 * b) / 255;
      out[y * o.w + x] = light < (BAYER[(y % 4) * 4 + (x % 4)] + 0.5) / 16 * 0.75 + 0.12 ? INK : null;
    }
  }
  if (o.outline !== false) {
    const line = o.ink ? INK : OUTLINE;
    for (let y = 0; y < o.h; y++) for (let x = 0; x < o.w; x++) {
      if (grid[y * o.w + x]) { if (o.ink && (!at(x - 1, y) || !at(x + 1, y) || !at(x, y - 1) || !at(x, y + 1))) out[y * o.w + x] = line; continue; } // in ink, the edge of the drawing itself is the line
      if (!o.ink && (at(x - 1, y) || at(x + 1, y) || at(x, y - 1) || at(x, y + 1))) out[y * o.w + x] = line;
    }
  }
  // one path per colour, each run of pixels in a row as one rectangle
  const runs = new Map<string, string[]>();
  for (let y = 0; y < o.h; y++) {
    let x = 0;
    while (x < o.w) {
      const c = out[y * o.w + x];
      if (!c) { x++; continue; }
      let e = x;
      while (e < o.w && out[y * o.w + e] === c) e++;
      (runs.get(c) ?? runs.set(c, []).get(c)!).push(`M${x} ${y}h${e - x}v1h${x - e}z`);
      x = e;
    }
  }
  if (!runs.size) throw new Error('the drawing came out empty');
  let bx = 0, by = 0, bw = o.w, bh = o.h;
  if (o.trim) {
    let x0 = o.w, y0 = o.h, x1 = 0, y1 = 0;
    for (let y = 0; y < o.h; y++) for (let x = 0; x < o.w; x++) if (out[y * o.w + x]) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    bx = Math.max(0, x0 - 1); by = Math.max(0, y0 - 1); bw = Math.min(o.w, x1 + 2) - bx; bh = Math.min(o.h, y1 + 2) - by;
  }
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${bx} ${by} ${bw} ${bh}" width="${bw * 4}" height="${bh * 4}" shape-rendering="crispEdges">${[...runs].map(([c, d]) => `<path fill="${c}" d="${d.join('')}"/>`).join('')}</svg>`;
}
