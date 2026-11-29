"""Shared helpers for the newspaper pictures (brief list H, The Weekly Orb).

Pictures are composed in pixl with four tones taken from the palette, then printed in one ink with
tools/ink.py:  K -> solid ink, M -> diagonal hatching, L -> sparse dots, W -> paper (transparent).
Woodcut textures (sky lines, water lines, cracks) are drawn directly in K so they print as solid ink.
After printing, the ink pixels are regrouped under the composition's own layers, so every element
(forest, village, beacon-1, ...) stays its own <g id> with ink-solid / ink-hatch / ink-dots inside.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TOOLS = ROOT / "feuria_art" / "tools"
sys.path.insert(0, str(TOOLS))
from pixl import Canvas, Layer, P, sprite, _path  # noqa: E402,F401

PY = str(ROOT / "feuria_art" / ".venv" / "bin" / "python")
WORK = ROOT / "feuria_art" / "work" / "newspaper" / "newspaper"
OUT = ROOT / "feuria_art" / "out" / "newspaper"
INK = P.ink.newspaper

K = P.ink.newspaper    # solid ink
M = P.stone.mid        # prints as hatching
L = P.stone.pale       # prints as dots
W = P.stone.bone       # paper (blank)


# ---------------------------------------------------------------------------------------------
def print_ink(c, name):
    """Save composition, print it with tools/ink.py, regroup the ink by composition layer."""
    WORK.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    comp = WORK / f"{name}-comp.svg"
    raw = WORK / f"{name}-ink.svg"
    c.save(comp)
    subprocess.run([PY, str(TOOLS / "ink.py"), str(comp), str(raw)], check=True)
    printed = sprite(raw)
    owner = {}
    for l in c.layers:
        for p in l.px:
            owner[p] = l.name
    groups = {}
    for level, pix in printed.parts.items():
        for p in pix:
            groups.setdefault(owner.get(p, "misc"), {}).setdefault(level, []).append(p)
    order = [l.name for l in c.layers] + ["misc"]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {c.w} {c.h}" '
           f'width="{c.w * 4}" height="{c.h * 4}" shape-rendering="crispEdges">',
           f'<g id="{name}" fill="{INK}">']
    for sem in order:
        if sem not in groups:
            continue
        out.append(f'<g id="{sem}">')
        for level in ("ink-solid", "ink-hatch", "ink-dots"):
            cells = groups[sem].get(level)
            if cells:
                out.append(f'<path id="{sem}-{level[4:]}" d="{_path(cells)}"/>')
        out.append("</g>")
    out.append("</g>")
    out.append("</svg>")
    dst = OUT / f"{name}.svg"
    dst.write_text("\n".join(out) + "\n")
    print(dst, f"{dst.stat().st_size // 1024} KB")
    return dst


# --- woodcut textures --------------------------------------------------------------------------
def sky_lines(l, x0, x1, y0, y1, step=3, gap_from=None, seed=1):
    """Horizontal engraved sky lines; below gap_from the lines break up into dashes."""
    import random
    r = random.Random(seed)
    for y in range(y0, y1, step):
        t = 0 if gap_from is None or y < gap_from else (y - gap_from) / max(1, y1 - gap_from)
        x = x0
        while x < x1:
            run = r.randint(6, 30) if t == 0 else max(2, int(r.randint(4, 18) * (1 - t)))
            gap = 0 if t == 0 else int(r.randint(2, 8) + t * 14)
            if t == 0 and r.random() < 0.12:
                gap = r.randint(2, 5)
            l.rect(x, y, min(run, x1 - x), 1, K)
            x += run + gap


def water_lines(l, x0, x1, y0, y1, seed=3, step=2):
    import random
    r = random.Random(seed)
    for y in range(y0, y1, step):
        x = x0 + r.randint(0, 6)
        while x < x1:
            run = r.randint(3, 9)
            l.rect(x, y, min(run, x1 - x), 1, K)
            x += run + r.randint(3, 8)


def clip_to(l, pts, keep_px=None):
    """Drop pixels of layer l outside polygon pts (or outside the given pixel set)."""
    from pixl import Layer
    if keep_px is None:
        tmp = Layer(l.canvas, "_clip")
        tmp.poly(pts, K)
        keep_px = set(tmp.px)
    l.px = {p: c for p, c in l.px.items() if p in keep_px}
    return l


def frame(c):
    f = c.layer("frame")
    f.frame(0, 0, c.w, c.h, K)
    return f


# --- props ---------------------------------------------------------------------------------------
def conifer(l, x, base, h, w=None, c=K):
    w = w or max(5, h // 2)
    l.rect(x, base - 2, 1, 2, c)
    tiers = 3 if h > 10 else 2
    for i in range(tiers):
        top = base - h + i * (h // (tiers + 1))
        bot = base - 2 - (tiers - 1 - i) * (h // (tiers + 2))
        hw = w / 2 * (0.6 + 0.4 * (i + 1) / tiers)
        l.poly([(x + 0.5, top), (x + 0.5 + hw + 0.5, bot), (x + 0.5 - hw - 0.5, bot)], c)


def round_tree(l, x, base, r, fill=M):
    l.rect(x, base - r, 1, r, K)
    l.ellipse(x + 0.5, base - r - r * 0.7, r, r * 0.9, fill)
    l.outline(K)


def house(c, name, x, base, w, h, roof_h, lit=True, chimney=True, dark_walls=True, door=True):
    """Side-view cottage. Dark walls with paper windows when lit; paper walls with dark windows if not."""
    roof = c.layer(f"{name}-roof")
    walls = c.layer(f"{name}-walls")
    walls.rect(x, base - h, w, h, K if dark_walls else W)
    if not dark_walls:
        walls.frame(x, base - h, w, h, K)
    roof.poly([(x - 2, base - h + 1), (x + w / 2, base - h - roof_h), (x + w + 2, base - h + 1)], M)
    roof.line(x - 2, base - h, x + w // 2, base - h - roof_h, K)
    roof.line(x + w // 2, base - h - roof_h, x + w + 1, base - h, K)
    roof.rect(x - 2, base - h, w + 4, 1, K)
    if chimney:
        roof.rect(x + w - 4, base - h - roof_h + 1, 2, roof_h - 1, K)
    win = c.layer(f"{name}-windows")
    wc = W if (lit or not dark_walls) else M
    if not dark_walls:
        wc = W if lit else K
    for wx in range(x + 2, x + w - 3, 5):
        win.rect(wx, base - h + 2, 2, 2, wc)
    if door:
        win.rect(x + w // 2 - 1, base - 4, 2, 4, W if dark_walls else K)
    return walls


def figure(l, x, base, c=K, kind=0):
    """Tiny townsperson (4px wide, 7px tall): head, shoulders, coat, legs. kind varies the pose."""
    rows = {
        0: [".##.", ".##.", "####", "####", "####", ".#.#", ".#.#"],     # standing
        1: [".##.", ".##.", "###.", "####", "###.", ".#.#", "#..#"],     # walking
        2: [".##.", ".##.", "####", "####", "####", "####", ".##."],     # long coat / skirt
        3: ["..##", "..##", ".###", "####", ".###", ".#.#", ".#.#"],     # child-sized lean
    }[kind]
    return l.grid(rows, x, base - len(rows), {"#": c})


def clear_round(l, cx, cy, r):
    """Erase a round hole (e.g. sky lines around a flame) so a shape reads cleanly."""
    l.px = {p: v for p, v in l.px.items() if (p[0] + 0.5 - cx) ** 2 + (p[1] + 0.5 - cy) ** 2 > r * r}
    return l


def beacon(c, name, x, base, lit=True, seed=0, big=False):
    """Hilltop beacon: post with splayed legs and a fire bowl; lit = flame + rays, burnt = cold bowl + smoke."""
    s = c.layer(f"{name}-stand")
    k = 2 if big else 1
    s.rect(x, base - 7 * k, k, 7 * k, K)
    s.line(x - 3 * k, base - 1, x, base - 4 * k, K).line(x + 3 * k + k - 1, base - 1, x + k - 1, base - 4 * k, K)
    s.rect(x - 3 * k, base - 9 * k, 7 * k, 2 * k, K)            # bowl
    s.rect(x - 4 * k, base - 9 * k - 1, 9 * k, 1, K)            # rim
    f = c.layer(f"{name}-fire")
    top = base - 9 * k - 1
    if lit:
        f.poly([(x + 0.5 * k, top - 11 * k), (x + 4 * k, top - 4 * k), (x + 3.5 * k, top),
                (x - 3 * k, top), (x - 3.5 * k + 0.5, top - 4 * k)], K)
        f.poly([(x + 0.5 * k, top - 7 * k), (x + 2 * k, top - 2 * k), (x + 1.5 * k, top), (x - 1 * k, top),
                (x - 1.5 * k + 0.5, top - 2 * k)], W)
        for dx, dy in ((0, -15), (-6, -11), (6, -11), (-8, -5), (8, -5)):
            px, py = x + dx * k, top + dy * k
            if dx == 0:
                f.rect(px, py, k, 2 * k, K)
            else:
                sx = 1 if dx > 0 else -1
                f.dot(px, py, K).dot(px + sx, py - 1, K)
                if big:
                    f.dot(px + 2 * sx, py - 2, K)
    else:                                                       # burnt out: the same flame-cage, empty
        cage = Layer(c, "_cage")
        cage.poly([(x + 0.5 * k, top - 11 * k), (x + 4 * k, top - 4 * k), (x + 3.5 * k, top),
                   (x - 3 * k, top), (x - 3.5 * k + 0.5, top - 4 * k)], K)
        for (px, py) in cage.px:
            if any((px + dx, py + dy) not in cage.px for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                f.dot(px, py, K)
        f.rect(x, top - 8 * k, k, 8 * k, K)                      # the cage's middle rib
        import random
        r = random.Random(seed)
        xx = x
        tip = min(py for (_, py) in f.px)
        for yy in range(tip - 2, tip - 2 - 14 * k, -2):          # one thin thread of smoke
            xx += r.choice((-1, 0, 1, 1))
            f.dot(xx, yy, K)
            if r.random() < 0.3:
                f.dot(xx + 1, yy, K)
    return s


def ship_feurian(c, name, x, base, s=1.0, tall_banners=False):
    """Feurian trading ship (side view): dark hull, one square paper sail, three banners at the mast top."""
    hull = c.layer(f"{name}-hull")
    w = int(round(24 * s))
    hh = max(3, int(round(5 * s)))
    hull.poly([(x - 1, base - hh), (x + w + 1, base - hh), (x + w - 3 * s, base), (x + 3 * s, base)], K)
    hull.rect(x + w - 1, base - hh - 2, 2, 2, K)                # stern castle
    hull.rect(x - 2, base - hh - 1, 2, 1, K)                     # bow
    mx = x + w // 2
    top = base - hh - int(round(20 * s))
    sail = c.layer(f"{name}-sail")
    sw, sh = int(round(8 * s)), int(round(12 * s))
    sy = top + 3
    sail.poly([(mx - sw, sy), (mx + sw + 1, sy), (mx + sw + 2, sy + sh), (mx + 0.5, sy + sh + 2 * s),
               (mx - sw - 1, sy + sh)], W)
    sail.outline(K)
    shade = c.layer(f"{name}-sail-shade")
    shade.poly([(mx + sw * 0.4, sy + 1), (mx + sw + 1, sy + 1), (mx + sw + 1.5, sy + sh - 1),
                (mx + sw * 0.4, sy + sh)], L)
    mast = c.layer(f"{name}-mast")
    mast.rect(mx, top, 1, base - hh - top, K)
    mast.rect(mx - sw - 1, top + 3, 2 * sw + 3, 1, K)              # yard
    fl = c.layer(f"{name}-banners")
    if tall_banners:                                             # Feuria: three pennants above the yard
        mast.rect(mx, top - 7, 1, 7, K)
        for i, n in enumerate((4, 3, 4)):
            fl.rect(mx + 1, top - 7 + i * 2, n, 1, K)
    else:
        for i in range(3):                                       # Feuria: three banners on one mast
            fl.rect(mx + 1, top - 1 + i * 2, 3 + i, 1, K)
        mast.rect(mx, top - 2, 1, 2, K)


# --- shape helpers -------------------------------------------------------------------------------
def shape(l, cells, fill, edge=K):
    """Fill a pixel set with `fill` and ink its 4-neighbour boundary."""
    cells = set(cells)
    for (x, y) in cells:
        inner = all((x + dx, y + dy) in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        l.dot(x, y, fill if inner else edge)
    return l


def poly_cells(c, pts):
    tmp = Layer(c, "_tmp")
    tmp.poly(pts, K)
    return set(tmp.px)


def halo(l, layers, d=2):
    """Erase pixels of l within d (Chebyshev) of any pixel of the given layers, so shapes stand clear."""
    near = set()
    for o in layers:
        for (x, y) in o.px:
            for dy in range(-d, d + 1):
                for dx in range(-d, d + 1):
                    near.add((x + dx, y + dy))
    l.px = {p: v for p, v in l.px.items() if p not in near}
    return l


def gear_cells(r, tl=2):
    """Offsets of a gear-sun: a disc of radius r, 4 straight teeth of length tl and 4 diagonal teeth."""
    import math
    cells = {(dx, dy) for dy in range(-int(r) - 1, int(r) + 2) for dx in range(-int(r) - 1, int(r) + 2)
             if dx * dx + dy * dy <= r * r}
    n = int(r)
    for k in range(1, tl + 1):
        for ux, uy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            cells.add((ux * (n + k), uy * (n + k)))
    dd = round(r / math.sqrt(2))
    for k in range(1, tl):
        for sx in (1, -1):
            for sy in (1, -1):
                cells.add((sx * (dd + k), sy * (dd + k)))
    return cells


def gear_sun_white(l, cx, cy, r, tl=2, hub=True):
    """Qinara's ivory gear-sun as paper on a solid-ink field: white disc, 8 white teeth, ink hub."""
    for dx, dy in gear_cells(r, tl):
        l.dot(cx + dx, cy + dy, W)
    if hub:
        l.dot(cx, cy, K)
    return l
