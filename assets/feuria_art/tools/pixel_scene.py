#!/usr/bin/env python3
"""espresso SVG -> Feuria pixel-art SVG of any size, keeping espresso's labeled parts as layers.

Usage:
  python pixel_scene.py IN.svg OUT.svg --size 320x180 [--fit cover|contain] [--name ID]
                        [--ink] [--no-outline] [--portrait] [--chibi]

  --fit cover    full scene: fill the whole canvas, crop the overflow (scene cards)      [default]
  --fit contain  object/portrait: fit inside the canvas on transparent, centred         (things, portraits)
  --ink          newspaper print: one ink colour (#2b2118) on transparent, ordered dither for mid tones
  --portrait     head-and-shoulders crop from the labeled head parts (64x64 portraits)
  --chibi        Feuria figure style: enlarge the labeled head parts to a 1:2 head:body ratio
  --no-outline   skip the 1px charcoal silhouette outline in contain mode

Every colour is snapped to feuria_art/style/palette.json so all files share one palette.
Output: <svg viewBox="0 0 W H" shape-rendering="crispEdges"> > <g id=ID> > one <g> per part > one
<path data-tone fill> per colour: whole-pixel rectangles as 'M x y h w v h h -w z'. No text, filters or gradients.
Reuses the semantic rasterizer in pixel_semantic.py (imported, not modified).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'feuria_art' / 'tools'))
import pixel_semantic as ps  # noqa: E402
from pixl import _path  # noqa: E402

PALETTE_FILE = ROOT / "feuria_art" / "style" / "palette.json"
INK = "#2b2118"
BAYER4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def load_palette():
    data = json.loads(PALETTE_FILE.read_text())
    return sorted({v for k, grp in data.items() if not k.startswith("_") for v in grp.values()})


def redmean(a, b):
    (r1, g1, b1), (r2, g2, b2) = ps.hex2rgb(a), ps.hex2rgb(b)
    rm = (r1 + r2) / 2
    return ((2 + rm / 256) * (r1 - r2) ** 2 + 4 * (g1 - g2) ** 2 + (2 + (255 - rm) / 256) * (b1 - b2) ** 2) ** 0.5


def snap(color, palette, cache={}):
    if color not in cache:
        cache[color] = min(palette, key=lambda p: redmean(color, p))
    return cache[color]


def lum(hexc):
    r, g, b = ps.hex2rgb(hexc)
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255


def drop_white_background(comps):
    """espresso sometimes paints a white/near-white full-canvas backdrop: remove it for objects."""
    if not comps:
        return comps
    x0, y0, x1, y1 = ps.bbox(comps)
    keep = []
    for c in comps:
        cx0, cy0, cx1, cy1 = ps.bbox([c])
        big = (cx1 - cx0) > 0.9 * (x1 - x0) and (cy1 - cy0) > 0.9 * (y1 - y0)
        if big and lum(c["fill"]) > 0.9:
            continue
        keep.append(c)
    return keep


def fill_holes(cl, w, h):
    """Pixels inside the canvas that no part claimed (gaps between espresso shapes) take the most
    common neighbouring part, so scenes have no stray dark dots."""
    for _ in range(6):
        todo = {}
        for y in range(h):
            for x in range(w):
                if (x, y) in cl:
                    continue
                votes = {}
                for dx, dy in N4:
                    v = cl.get((x + dx, y + dy))
                    if v:
                        votes[tuple(v)] = votes.get(tuple(v), 0) + 1
                if len(votes) and sum(votes.values()) >= 3:
                    todo[(x, y)] = list(max(votes, key=votes.get))
        if not todo:
            break
        cl.update(todo)


def render(in_path, size, fit="cover", name=None, ink=False, outline=True, portrait=False, chibi=False):
    W, H = size
    ps.PORTRAIT = portrait
    comps = ps.parse_components(Path(in_path).read_text())
    for c in comps:
        c["polys"] = ps.subpaths(c["d"])
    comps = [c for c in comps if c["polys"]]
    if chibi:                                # Feuria figure style: head:body about 1:2
        ps.chibi_transform(comps)
    if fit == "contain":
        comps = drop_white_background(comps)
    x0, y0, x1, y1 = ps.portrait_box(comps) if portrait else ps.bbox(comps)
    bw, bh = x1 - x0, y1 - y0
    if fit == "cover":                       # crop the drawing to the canvas aspect, centred
        if bw / bh > W / H:
            nw = bh * W / H; x0 += (bw - nw) / 2; bw = nw
        else:
            nh = bw * H / W; y0 += (bh - nh) / 2; bh = nh
        height = H
    else:                                    # fit inside, leave 1px for the outline on each side
        pad = 2 if outline else 0
        height = int(min(H - pad, (W - pad) * bh / bw))
    box = (x0, y0, x0 + bw, y0 + bh)
    grid = ps.downsample(ps.rasterize(comps, height, box), comps)
    cl = ps.cells(grid, comps)
    ps.cleanup(cl)
    gh, gw = grid.shape
    if fit == "cover":
        fill_holes(cl, gw, gh)
    palette = load_palette()
    pal = {f: snap(f, palette) for f in {v[1] for v in cl.values()}}
    px = ps.style(cl, pal) if (fit == "contain" and outline) else _style_no_outline(cl, pal)
    # place on the canvas
    if fit == "cover":
        px = {(x, y): v for (x, y), v in px.items() if 0 <= x < W and 0 <= y < H}
    else:
        xs = [x for x, _ in px]; ys = [y for _, y in px]
        ox = (W - (max(xs) - min(xs) + 1)) // 2 - min(xs)
        oy = (H - (max(ys) - min(ys) + 1)) // 2 - min(ys)
        px = {(x + ox, y + oy): v for (x, y), v in px.items() if 0 <= x + ox < W and 0 <= y + oy < H}
    if ink:
        px = to_ink(px)
    name = name or Path(in_path).stem
    return W, H, group(name, px)


def _style_no_outline(cl, pal):
    px = ps.style(cl, pal)
    return {p: v for p, v in px.items() if v[0] != "outline" or p in cl}


def to_ink(px):
    """One ink colour, ordered dither: dark = solid ink, mid = pattern, light = paper."""
    out = {}
    for (x, y), (part, tone, color) in px.items():
        l = lum(color)
        t = (BAYER4[y % 4][x % 4] + 0.5) / 16
        if part == "outline" or l < 0.30 or (l < 0.72 and (l - 0.30) / 0.42 < t):
            out[(x, y)] = (part, "ink", INK)
    return out


def group(name, px):
    parts = {}
    for (x, y), (part, tone, color) in px.items():
        parts.setdefault(part, {}).setdefault((tone, color), []).append((x, y))
    lines = [f'<g id="{name}">']
    order = ["outline"] + sorted(p for p in parts if p != "outline")
    for part in order:
        if part not in parts:
            continue
        lines.append(f'  <g id="{name}_{ps.slug(part)}" data-part="{part}">')
        for (tone, color), cells in sorted(parts[part].items()):
            lines.append(f'    <path data-tone="{tone}" fill="{color}" d="{_path(cells)}"/>')
        lines.append("  </g>")
    lines.append("</g>")
    return "\n".join(lines)


def svg_doc(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w * 4}" height="{h * 4}" '
            f'shape-rendering="crispEdges">\n{body}\n</svg>\n')


def main():
    a = sys.argv[1:]
    src, dst = a[0], a[1]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    W, H = map(int, opt("--size", "320x180").split("x"))
    w, h, body = render(src, (W, H), fit=opt("--fit", "cover"), name=opt("--name"), ink="--ink" in a,
                        outline="--no-outline" not in a, portrait="--portrait" in a, chibi="--chibi" in a)
    Path(dst).parent.mkdir(parents=True, exist_ok=True)
    Path(dst).write_text(svg_doc(w, h, body))
    kb = Path(dst).stat().st_size / 1024
    print(f"{dst}: {w}x{h}, {body.count('data-part=')} parts, {kb:.0f} KB")


if __name__ == "__main__":
    main()
