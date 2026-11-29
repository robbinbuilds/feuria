#!/usr/bin/env python3
"""Feuria map-terrain pieces, drawn in code (pixl). Each piece is its own standalone SVG;
nothing is placed on the map here.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/map-terrain/terrain_make.py
Out: feuria_art/out/map-terrain/terrain-*.svg
"""
import math
import random

from terrain_common import (P, Canvas, darker, lighter, mix, noise, vnoise, blob, fill_mask, rim, ring,
                            stamp, fits, scatter, peak, save, N4)

FOREST_EDGE = darker(P.green.forest_dark, 0.62)


# --- Franiona fields ----------------------------------------------------------------------------
def fields_franiona():
    W, H = 48, 32
    c = Canvas(W, H)
    mask = blob(W, H, 24, 16.5, 22.5, 14.5, seed=31, rough=0.22, scale=6)
    wheat, wheat_l = P.terrazone.franiona, lighter(P.terrazone.franiona, 1.1)
    plough, plough_d = P.earth.oak, P.earth.wood
    kinds = ["wheat"] * 8 + ["wheat_l"] * 3 + ["green"] * 4 + ["light"] * 2 + ["plough"] * 3
    rnd = random.Random(7)
    plots = c.layer("plots")
    hedge = c.layer("hedgerows")
    hedge_pix = set()
    owner = {}
    y = 1
    r = 0
    while y < H:
        rh = rnd.choice((4, 5, 6, 6, 7))
        x = -rnd.randint(0, 6)
        while x < W:
            pw = rnd.choice((7, 8, 9, 10, 12))
            kind = rnd.choice(kinds)
            for yy in range(y, y + rh):
                for xx in range(x, x + pw):
                    if (xx, yy) in mask:
                        owner[(xx, yy)] = kind
                        if xx == x or yy == y:
                            hedge_pix.add((xx, yy))
            x += pw
        y += rh
        r += 1
    for (x, y), kind in owner.items():
        if kind == "wheat":
            col = wheat if (y % 2) else darker(wheat, 0.9)                 # rows of standing wheat
        elif kind == "wheat_l":
            col = wheat_l if (x + y) % 4 else P.earth.parchment
        elif kind == "green":
            col = P.green.field
        elif kind == "light":
            col = P.green.field_light if x % 3 else P.green.field
        else:
            col = plough if y % 2 else plough_d
        plots.dot(x, y, col)
    rim(plots, mask, 0.85)
    # hedgerows: dark green lines with bushes along them, a few hedge trees at crossings
    edge_of_mask = {p for p in mask if any((p[0] + dx, p[1] + dy) not in mask for dx, dy in N4)}
    for (x, y) in hedge_pix:
        if (x, y) in edge_of_mask:
            continue
        hedge.dot(x, y, P.green.forest if noise(x, y, 3) < 0.7 else P.green.leaf)
    trees = c.layer("hedge-trees")
    colors = {"h": P.green.leaf, "m": P.green.forest, "s": P.green.forest_dark, "t": P.earth.dark}
    cross = sorted(p for p in hedge_pix if p not in edge_of_mask and
                   (p[0] + 1, p[1]) in hedge_pix and (p[0], p[1] + 1) in hedge_pix)
    rnd2 = random.Random(5)
    picked = []
    for p in cross:
        if all(abs(p[0] - q[0]) + abs(p[1] - q[1]) > 11 for q in picked) and rnd2.random() < 0.8:
            picked.append(p)
    for (x, y) in sorted(picked, key=lambda p: p[1]):
        if fits("oak_s", x, y, W, H):
            stamp(trees, "oak_s", x, y, colors, FOREST_EDGE)
    save(c, "terrain-fields-franiona")


# --- woods (Hartmark, Greywood, northern pines) -------------------------------------------------
def woods(name, W, H, seed, floor, kinds, colors, edge, step=(4, 3), clearing=None, trunks=None,
          blob_args=None):
    c = Canvas(W, H)
    cx, cy, rx, ry = blob_args
    mask = blob(W, H, cx, cy, rx, ry, seed=seed, rough=0.3, scale=5)
    gl = c.layer("forest-floor")
    fill_mask(gl, mask, floor)
    for (x, y) in mask:
        if vnoise(x, y, 3, seed + 1) > 0.62:
            gl.dot(x, y, darker(floor, 0.85))
    rim(gl, mask, 0.8)
    inside = lambda p: True
    if clearing:
        ccx, ccy, crx, cry = clearing
        clr = {p for p in mask if ((p[0] + .5 - ccx) / crx) ** 2 + ((p[1] + .5 - ccy) / cry) ** 2 <= 1}
        cl = c.layer("clearing")
        for (x, y) in clr:
            cl.dot(x, y, P.green.field if vnoise(x, y, 3, 9) < 0.6 else P.green.field_light)
        rim(cl, clr, 0.82)
        cl.dot(int(ccx) - 1, int(ccy), P.earth.oak).dot(int(ccx) - 1, int(ccy) + 1, P.earth.dark)  # a stump
        cl.dot(int(ccx) + 2, int(ccy) - 1, P.earth.wood)
        grow = {(x + dx, y + dy) for (x, y) in clr for dx in range(-2, 3) for dy in range(-1, 6)}
        inside = lambda p: p not in grow
    tl = c.layer("trees")
    rnd = random.Random(seed)
    pts = scatter(mask, step[0], step[1], seed, jitter=1, keep=inside)
    for (x, y) in pts:
        kind = rnd.choice(kinds)
        if not fits(kind, x, y, W, H):
            for alt in kinds[::-1]:
                if fits(alt, x, y, W, H):
                    kind = alt
                    break
            else:
                continue
        col = dict(colors)
        if trunks and rnd.random() < 0.3:
            col["m"] = trunks
        stamp(tl, kind, x, y, col, edge)
    save(c, name)


def woods_hartmark():
    colors = {"h": P.green.leaf, "m": P.green.forest, "s": P.green.forest_dark,
              "d": darker(P.green.forest_dark, 0.8), "t": P.earth.darkest}
    woods("terrain-woods-hartmark", 48, 32, 41, P.green.forest_dark, ["oak", "oak", "oak_s"], colors,
          FOREST_EDGE, step=(4, 3), clearing=(27, 17.5, 5.5, 3.6), blob_args=(24, 18, 22, 12.5))


def greywood():
    gw_shade = mix(P.green.greywood, P.green.forest_dark, 0.45)
    colors = {"h": P.green.greywood_light, "m": P.green.greywood, "s": gw_shade,
              "d": mix(P.green.greywood, P.green.forest_dark, 0.75), "t": P.stone.mid}
    woods("terrain-greywood", 48, 32, 53, darker(P.green.forest_dark, 0.8), ["grey", "grey_old", "grey"],
          colors, darker(P.green.forest_dark, 0.55), step=(5, 3), trunks=mix(P.green.greywood, P.green.moss, 0.5),
          blob_args=(24, 21, 22.5, 10))


def pines():
    cold = mix(P.green.forest, P.water.deep, 0.15)
    colors = {"h": mix(P.green.field, P.water.sea, 0.2), "m": cold, "s": darker(cold, 0.75),
              "d": P.green.forest_dark, "t": P.earth.dark}
    woods("terrain-pines", 32, 24, 61, mix(P.green.moss, P.green.forest_dark, 0.5), ["pine", "pine", "pine_s"],
          colors, darker(P.green.forest_dark, 0.6), step=(5, 3), blob_args=(16, 16, 14.5, 7.5))


# --- mountains ----------------------------------------------------------------------------------
def mountain_small():
    c = Canvas(11, 9)
    peak(c.layer("peak"), 5, 7, 7, 4, seed=3)
    save(c, "terrain-mountain-small")


def mountain_large():
    c = Canvas(17, 13)
    peak(c.layer("peak"), 8, 11, 11, 7, seed=5)
    save(c, "terrain-mountain-large")


def mountain_range():
    c = Canvas(56, 18)
    # back to front: (apex x, base row, height, half width)
    spec = [(13, 14, 10, 8), (41, 14, 11, 9), (26, 15, 15, 11), (6, 16, 8, 5), (49, 16, 7, 5)]
    for i, (x, b, h, hw) in enumerate(spec, 1):
        peak(c.layer(f"peak-{i}"), x, b, h, hw, seed=10 + i)
    save(c, "terrain-mountain-range")


# --- river --------------------------------------------------------------------------------------
def river():
    W, H = 48, 16
    c = Canvas(W, H)
    banks = c.layer("banks")
    water = c.layer("water")
    reeds = c.layer("reeds")
    centre = lambda x: 7.5 + 3.2 * math.sin(2 * math.pi * x / W + 0.4)
    half = lambda x: 1.6 + 0.5 * math.sin(2 * math.pi * x / W * 2 + 1.3)
    wet = set()
    for x in range(W):
        cyy, hw = centre(x), half(x)
        for y in range(H):
            if abs(y + 0.5 - cyy) <= hw:
                wet.add((x, y))
    for x in range(W):
        col = sorted(y for (xx, y) in wet if xx == x)
        top, bot = col[0], col[-1]
        banks.dot(x, top - 1, P.earth.tan)                      # lit upper bank
        banks.dot(x, bot + 1, P.earth.oak).dot(x, bot + 2, P.earth.wood)   # lower bank face (3/4 view)
        if noise(x, 1, 4) < 0.5:
            banks.dot(x, top - 2, P.green.leaf)
        if noise(x, 2, 4) < 0.35:
            banks.dot(x, bot + 3, P.green.moss)
        mid = (top + bot) / 2
        for y in col:
            if y == top:
                c_ = P.water.shallow
            elif y > mid:
                c_ = P.water.deep
            else:
                c_ = P.water.sea
            water.dot(x, y, c_)
    rnd = random.Random(9)
    for x in range(2, W - 2):
        col = sorted(y for (xx, y) in wet if xx == x)
        if rnd.random() < 0.12:
            water.dot(x, col[0] + 1, P.water.foam)
        if rnd.random() < 0.09:                                 # reed tufts
            y = col[0] - 2
            reeds.dot(x, y, P.green.moss).dot(x, y - 1, P.green.leaf)
        if rnd.random() < 0.07:
            y = col[-1] + 3
            if y < H:
                reeds.dot(x, y, P.green.forest).dot(x + 1, y, P.green.moss)
    save(c, "terrain-river")


# olive tree shapes: crown rows (h/m/s/d), trunk rows below the crown (t=leather, b=brown), trunk col
OLIVES = [
    {"crown": [" hhm m ",
               "hhmmmss",
               " msdds "], "trunk": ["  t b  ", "   t   "], "tx": 3},
    {"crown": [" hhm ",
               "hmmms",
               " sds "], "trunk": ["  t  ", "  t  "], "tx": 2},
    {"crown": ["hh mm ",
               "hmmmss",
               " msdd "], "trunk": [" t b  ", "  t   "], "tx": 2},
    {"crown": ["  hm  ",
               "hhmmms",
               "hmmsds",
               " sd   "], "trunk": ["   t  ", "   t  "], "tx": 3},
]


# --- dry south ----------------------------------------------------------------------------------
def dry_south():
    W, H = 32, 24
    c = Canvas(W, H)
    mask = blob(W, H, 16, 14, 14.5, 8.5, seed=71, rough=0.35, scale=4)
    g = c.layer("earth")
    for (x, y) in mask:
        v = vnoise(x, y, 4, 72)
        g.dot(x, y, P.earth.tan if v < 0.55 else (P.earth.oak if v > 0.75 else mix(P.earth.tan, P.earth.oak, 0.5)))
    rim(g, mask, 0.82)
    sc = c.layer("scrub")
    rnd = random.Random(73)
    rocks = c.layer("rocks")
    for (x, y) in sorted(mask):
        r = noise(x, y, 74)
        if r < 0.035:
            sc.dot(x, y, P.green.moss)
        elif r < 0.055:
            sc.dot(x, y, mix(P.green.moss, P.earth.tan, 0.4))
        elif r > 0.985:
            rocks.dot(x, y, P.stone.pale).dot(x + 1, y, P.stone.mid)
    # olive trees: wide, flat, irregular sage crowns on a thin 1-px trunk (or 1-px fork) that shows
    # at most 2 px below the crown, a small darker-tan cast shadow on the earth to the lower-right.
    olive = mix(P.green.greywood_light, P.green.field_light, 0.25)
    colors = {"h": lighter(olive, 1.1), "m": olive, "s": P.green.greywood,
              "d": mix(P.green.greywood, P.green.moss, 0.6)}
    crown_edge = darker(P.green.greywood, 0.55)
    shadow = darker(P.earth.tan, 0.7)
    shadows = c.layer("olive-shadows")
    trunks = c.layer("olive-trunks")
    crowns = c.layer("olive-crowns")
    # hand-placed trunk feet, spread out so the tan earth shows between the trees
    pts = [(8, 11), (17, 9), (25, 12), (5, 17), (14, 15), (23, 18)]
    for (x, y) in pts:
        assert (x, y) in mask and (x, y - 1) in mask, (x, y)
    pts.sort(key=lambda p: (p[1], p[0]))
    for n, (x, y) in enumerate(pts):
        kind = OLIVES[n % len(OLIVES)]
        rows, trunk = kind["crown"], kind["trunk"]
        tx = kind["tx"]                                   # trunk column inside the crown grid
        ox = x - tx
        oy = y - len(trunk) - len(rows) + 1
        # cast shadow: one row on the earth, lower-right of the trunk foot
        for i in range(1, 4):
            if (x + i, y) in mask:
                shadows.dot(x + i, y, shadow)
        # trunk / fork (no outline, no filled wedge)
        for j, row in enumerate(trunk):
            for i, ch in enumerate(row):
                if ch != " ":
                    trunks.dot(ox + i, oy + len(rows) + j, P.earth.leather if ch == "t" else P.earth.brown)
        # crown with a thin dark-sage ring (cuts into crowns behind it)
        pix = {}
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != " ":
                    pix[(ox + i, oy + j)] = colors[ch]
        ring(crowns, set(pix), crown_edge,
             over=lambda q, oy=oy, rows=rows: q[1] < oy + len(rows))
        for (px, py), col in pix.items():
            crowns.dot(px, py, col)
    save(c, "terrain-dry-south")


# --- Ameron: ochre plateau, mesas, dark rock ----------------------------------------------------
OCHRE = mix(P.earth.tan, P.warm.orb_deep, 0.3)


def mesa(layer, x, y, w, top_h, cliff_h, seed):
    """Flat-topped butte: lit top face, banded cliff face, talus spreading at the foot, dark ring."""
    pix = {}
    for j in range(top_h):                                  # top face, corners cut
        cut = 1 if j in (0, top_h - 1) else 0
        for i in range(x + cut, x + w - cut):
            pix[(i, y + j)] = P.earth.parchment if (j == 0 or i < x + 2) else mix(P.earth.tan, OCHRE, 0.5)
    for j in range(cliff_h):                                # cliff + talus
        yy = y + top_h + j
        spread = max(0, j - cliff_h + 3)
        for i in range(x - spread, x + w + spread):
            rel = (i - x) / max(1, w)
            if rel > 0.68:
                col = P.earth.rust if j % 3 else darker(P.earth.rust, 0.8)
            else:
                col = P.earth.oak if (j % 3) else P.warm.terracotta
                if noise(i, yy, seed) < 0.15:
                    col = P.earth.wood
            pix[(i, yy)] = col
    ring(layer, set(pix), P.earth.darkest)
    for (px, py), c in pix.items():
        layer.dot(px, py, c)


def shard(layer, x, y, h, seed):
    """Dark angular rock spire: thin, sharp, foreign. Lit left edge, black body."""
    pix = {}
    for j in range(h):
        yy = y - h + 1 + j
        wdt = 1 if j < h * 0.45 else (2 if j < h - 1 else 3)
        x0 = x - (1 if wdt == 3 else 0)
        for i in range(wdt):
            pix[(x0 + i, yy)] = P.stone.mid if i == 0 else P.stone.black
    ring(layer, set(pix), darker(P.stone.black, 0.6))
    for (px, py), c in pix.items():
        layer.dot(px, py, c)


def ameron():
    W, H = 48, 32
    c = Canvas(W, H)
    mask = blob(W, H, 24, 18, 22.5, 12.5, seed=81, rough=0.3, scale=5)
    g = c.layer("plateau")
    for (x, y) in mask:
        v = vnoise(x, y, 5, 82)
        col = OCHRE if v < 0.45 else (P.earth.tan if v < 0.7 else P.earth.oak)
        if (x + 2 * y) % 7 == 0 and v > 0.5:                 # wind-cut strata lines
            col = darker(col, 0.9)
        g.dot(x, y, col)
    rim(g, mask, 0.8)
    gully = c.layer("gully")
    gy = 22
    for x in range(6, 40):
        gy += (1 if noise(x, 3, 83) < 0.25 else 0) - (1 if noise(x, 4, 83) < 0.2 else 0)
        gy = max(20, min(26, gy))
        if (x, gy) in mask:
            gully.dot(x, gy, P.earth.rust).dot(x, gy + 1, darker(P.earth.oak, 0.85))
    m = c.layer("mesas")
    mesa(m, 7, 6, 12, 3, 6, 84)
    mesa(m, 30, 4, 9, 3, 8, 85)
    mesa(m, 22, 15, 7, 2, 5, 86)
    rk = c.layer("dark-rock")
    for (x, y, h) in [(38, 25, 7), (40, 26, 4), (42, 24, 5), (11, 25, 6), (14, 26, 4), (5, 21, 4)]:
        shard(rk, x, y, h, 87)
    save(c, "terrain-ameron")


# --- Qinara: terraced terracotta hills ----------------------------------------------------------
def terraced_hill(layer, cx, base, rx, levels, seed, paddy_levels):
    """Stacked rice-terrace steps: each level a smaller flat ellipse raised 2px, a dark riser lip
    on its front edge; some levels flooded green paddies, upper levels bare terracotta."""
    allpix = {}
    for k in range(levels):
        erx = rx - k * (rx / (levels + 0.6))
        ery = max(1.2, erx * 0.42)
        ecy = base - ery - k * 2
        lvl = {}
        for y in range(int(ecy - ery) - 1, int(ecy + ery) + 3):
            for x in range(int(cx - erx) - 1, int(cx + erx) + 2):
                if ((x + 0.5 - cx) / erx) ** 2 + ((y + 0.5 - ecy) / ery) ** 2 <= 1:
                    lvl[(x, y)] = None
        paddy = k in paddy_levels
        topc = (P.green.field if k % 2 else P.season.new_green) if paddy else (
            P.warm.terracotta if k % 2 == 0 else lighter(P.warm.terracotta, 1.08))
        for (x, y) in lvl:
            below = (x, y + 1) not in lvl
            right = (x + 1, y) not in lvl
            if below:
                col = P.warm.russet                          # riser lip (step face)
            elif right:
                col = darker(topc, 0.82)
            else:
                col = topc
                if paddy and noise(x, y, seed + k) < 0.08:
                    col = P.water.shallow                    # flooded glint
            allpix[(x, y)] = col
        for (x, y) in list(lvl):                             # second riser row: the step has height
            if (x, y + 1) not in lvl and (x, y + 1) not in allpix:
                allpix[(x, y + 1)] = darker(P.warm.russet, 0.8)
    ring(layer, set(allpix), darker(P.qinara.dark, 0.6))
    for (x, y), col in allpix.items():
        layer.dot(x, y, col)


def qinara():
    W, H = 48, 32
    c = Canvas(W, H)
    mask = blob(W, H, 24, 20, 22.5, 10.5, seed=91, rough=0.3, scale=5)
    g = c.layer("terracotta-ground")
    for (x, y) in mask:
        v = vnoise(x, y, 4, 92)
        g.dot(x, y, darker(P.warm.terracotta, 0.9) if v < 0.6 else P.warm.russet)
    rim(g, mask, 0.8)
    h1 = c.layer("terraced-hill-back")
    terraced_hill(h1, 30, 22, 15, 5, 93, paddy_levels={0, 2})
    h2 = c.layer("terraced-hill-front")
    terraced_hill(h2, 14, 29, 12, 4, 94, paddy_levels={0, 1})
    save(c, "terrain-qinara")


if __name__ == "__main__":
    fields_franiona()
    woods_hartmark()
    greywood()
    mountain_small()
    mountain_large()
    mountain_range()
    river()
    pines()
    dry_south()
    ameron()
    qinara()
