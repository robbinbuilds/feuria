#!/usr/bin/env python3
"""Shared helpers for the Feuria map-terrain pieces (fields, woods, mountains, river, lands).

All map pieces share one scale and look: 3/4 strategy-map icon view, light from the top-left,
trees 3-7 px wide, mountains 9-15 px wide, ground patches without a charcoal outline (only a darker
rim of their own tone on the lower-right), objects (trees, peaks, mesas, terraces) ringed by a dark
tone of themselves so they read at 1x on the 400x180 map.
"""
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, darker, lighter, mix  # noqa: E402,F401

OUT = ROOT / "feuria_art" / "out" / "map-terrain"
WORK = ROOT / "feuria_art" / "work" / "map-terrain" / "terrain"
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


# --- noise --------------------------------------------------------------------------------------
def noise(x, y, seed=0):
    n = (x * 374761393 + y * 668265263 + seed * 982451653) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 0xFFFF


def vnoise(x, y, scale, seed=0):
    gx, gy = x / scale, y / scale
    x0, y0 = int(gx), int(gy)
    fx, fy = gx - x0, gy - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    n = lambda i, j: noise(x0 + i, y0 + j, seed)
    top = n(0, 0) * (1 - fx) + n(1, 0) * fx
    bot = n(0, 1) * (1 - fx) + n(1, 1) * fx
    return top * (1 - fy) + bot * fy


# --- masks --------------------------------------------------------------------------------------
def clean(mask, w, h):
    """Drop lonely pixels, fill pinholes: tidy pixel-art edges."""
    for _ in range(2):
        mask = {p for p in mask if sum((p[0] + dx, p[1] + dy) in mask for dx, dy in N4) >= 2}
        holes = {(x, y) for y in range(h) for x in range(w) if (x, y) not in mask
                 and sum((x + dx, y + dy) in mask for dx, dy in N4) >= 3}
        mask |= holes
    return mask


def blob(w, h, cx, cy, rx, ry, seed, rough=0.35, scale=4):
    """Organic patch: an ellipse with a noisy edge, kept 1 px inside the canvas."""
    m = set()
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            d = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2
            if d <= 1 + rough * (vnoise(x, y, scale, seed) - 0.5) * 2:
                m.add((x, y))
    return clean(m, w, h)


def fill_mask(layer, mask, color):
    for x, y in mask:
        layer.dot(x, y, color)
    return layer


def rim(layer, mask, k=0.82):
    """Ground patch edge: darken the lower-right silhouette (no charcoal outline on ground)."""
    for x, y in mask:
        if (x + 1, y) not in mask or (x, y + 1) not in mask:
            c = layer.px.get((x, y))
            if c:
                layer.px[(x, y)] = darker(c, k)
    return layer


def ring(layer, pixels, color, over=None):
    """1px ring around a pixel set, drawn into layer (over: only where this returns True)."""
    for x, y in list(pixels):
        for dx, dy in N4:
            q = (x + dx, y + dy)
            if q not in pixels and (over is None or over(q)):
                layer.dot(q[0], q[1], color)
    return layer


# --- tree stamps (3/4 view: crown + trunk). h=highlight, m=mid, s=shade, d=deep, t=trunk ---------
TREES = {
    "oak": [" hhm ",
            "hhmms",
            "hmmss",
            " mss ",
            "  t  "],
    "oak_s": [" hm ",
              "hmms",
              " ms ",
              " t  "],
    "grey": ["  h  ",
             " hhm ",
             " hms ",
             "hhmms",
             "hmmss",
             "hmmds",
             " mds ",
             "  t  ",
             "  t  "],
    "grey_old": ["  hh  ",
                 " hhmm ",
                 "hhmmms",
                 "hmmmss",
                 "hmmsss",
                 "hmmsds",
                 " mdsd ",
                 "  tt  ",
                 "  t   "],
    "pine": ["  h  ",
             " hm  ",
             " hms ",
             "  m  ",
             " hms ",
             "hhmss",
             " hms ",
             "hmmss",
             "  t  "],
    "pine_s": [" h ",
               " m ",
               "hms",
               " m ",
               "hms",
               "hms",
               " t "],
    "olive": [" hhm ",
              "hhmms",
              "hmmss",
              " t t ",
              "  t  "],
    "olive_s": [" hm ",
                "hmms",
                " tt ",
                " t  "],
    "bush": ["hm",
             "ms"],
}


def stamp(layer, kind, x, y, colors, edge):
    """Draw a tree with its bottom-centre at (x, y): a dark ring first (cuts into trees behind it),
    then the crown. colors: dict h/m/s/d/t -> hex."""
    rows = TREES[kind]
    w, h = len(rows[0]), len(rows)
    ox, oy = x - w // 2, y - h + 1
    pix = {}
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != " ":
                pix[(ox + i, oy + j)] = colors.get(ch, colors["m"])
    ring(layer, set(pix), edge)
    for (px, py), c in pix.items():
        layer.dot(px, py, c)
    return pix


def fits(kind, x, y, w, h):
    rows = TREES[kind]
    tw, th = len(rows[0]), len(rows)
    ox, oy = x - tw // 2, y - th + 1
    return ox >= 1 and oy >= 1 and ox + tw <= w - 1 and oy + th <= h - 1


def scatter(mask, step_x, step_y, seed, jitter=1, keep=lambda p: True):
    """Jittered grid points inside mask, sorted back-to-front (by y) for painter order."""
    rnd = random.Random(seed)
    xs = [p[0] for p in mask]; ys = [p[1] for p in mask]
    pts = []
    row = 0
    for y in range(min(ys), max(ys) + 1, step_y):
        off = (step_x // 2) if row % 2 else 0
        for x in range(min(xs) + off, max(xs) + 1, step_x):
            p = (x + rnd.randint(-jitter, jitter), y + rnd.randint(-jitter, jitter))
            if p in mask and keep(p):
                pts.append(p)
        row += 1
    return sorted(pts, key=lambda p: (p[1], p[0]))


# --- mountains ----------------------------------------------------------------------------------
def peak(layer, cx, base, hgt, hw, seed, rock=None, snow=None, edge=None, snow_frac=0.38, lean=0):
    """One mountain: lit left flank, shaded right flank, jagged snow cap, dark ring.
    cx = apex column, base = last filled row, hgt = filled rows, hw = half width at the base."""
    rock = rock or P.stone.mid
    snow = snow or P.season.snow
    edge = edge or darker(P.stone.dark, 0.75)
    lit, mid, shd, deep = lighter(rock, 1.22), rock, darker(rock, 0.72), darker(rock, 0.58)
    rnd = random.Random(seed)
    top = base - hgt + 1
    pix = {}
    ridge = cx
    for y in range(top, base + 1):
        t = (y - top) / max(1, hgt - 1)
        half = max(0, round(t * hw))
        if y > top + 1 and rnd.random() < 0.4:
            ridge += 1 if rnd.random() < 0.6 + lean else -1
            ridge = max(cx - 1, min(cx + 2, ridge))
        left, right = cx - half, cx + half
        for x in range(left, right + 1):
            if x < ridge:
                c = lit if (x - left) <= max(0, (ridge - left) * 2 // 3) else mid
            elif x == ridge:
                c = mid
            else:
                c = shd if (right - x) > max(0, half // 3) else deep
            pix[(x, y)] = c
    # snow cap with a jagged lower edge
    line = top + max(2, round(hgt * snow_frac)) + 1
    for (x, y) in list(pix):
        cut = line + (1 if noise(x, 7, seed) < 0.35 else 0) - (1 if noise(x, 9, seed) < 0.25 else 0)
        if y < cut:
            pix[(x, y)] = snow if x <= ridge else P.season.snow_shade
    # big peaks only: one clean gully running down-left from the snow, parallel to the lit edge
    if hgt >= 10:
        gx, gy = ridge - 2, line + 1
        for k in range(hgt // 3):
            if pix.get((gx - k, gy + k * 2)) == lit:
                pix[(gx - k, gy + k * 2)] = mid
            if pix.get((gx - k, gy + k * 2 + 1)) == lit:
                pix[(gx - k, gy + k * 2 + 1)] = mid
    ring(layer, set(pix), edge)
    for (x, y), c in pix.items():
        layer.dot(x, y, c)
    return pix


def save(c, name):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.svg"
    c.save(path)
    print("wrote", path.relative_to(ROOT))
    return path
