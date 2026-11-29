#!/usr/bin/env python3
"""The five ending pictures of The Weekly Orb (192x128 each), composed in pixl, printed with ink.py.
Run from the repo root: feuria_art/.venv/bin/python feuria_art/src/newspaper/newspaper_scenes.py [names...]
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from newspaper_lib import (Canvas, K, M, L, W, print_ink, sky_lines, water_lines, frame,  # noqa: E402
                           conifer, round_tree, house, figure, beacon, ship_feurian, clip_to, clear_round,
                           shape, poly_cells, halo, gear_sun_white)
import math  # noqa: E402

WD, HT = 192, 128


def hill(l, pts, fill, edge=K):
    l.poly(pts, fill)
    for a, b in zip(pts, pts[1:]):
        if a[1] < HT - 1 and b[1] < HT - 1 and 0 < a[0] < WD and 0 < b[0] <= WD:
            l.line(a[0], a[1], b[0], b[1], edge)


# ================================================================================================
def windmill(c, name, mx, mb, s=1.0):
    body = c.layer(f"{name}-tower")
    h, bw, tw = int(18 * s), int(5 * s), int(3 * s)
    body.poly([(mx - bw, mb), (mx - tw, mb - h), (mx + tw + 1, mb - h), (mx + bw + 1, mb)], W)
    body.line(mx - bw, mb - 1, mx - tw, mb - h, K).line(mx + bw, mb - 1, mx + tw, mb - h, K)
    body.poly([(mx - tw - 1, mb - h), (mx + 0.5, mb - h - 5 * s), (mx + tw + 2, mb - h)], K)
    body.rect(mx - 1, mb - 5, 3, 5, K).rect(mx, mb - h + 5, 1, 2, K)
    body.poly([(mx + 1, mb - h + 1), (mx + tw, mb - h + 1), (mx + bw, mb), (mx + 2, mb)], L)   # shaded side
    sails = c.layer(f"{name}-sails")
    hx, hy = mx, mb - h - 1
    n = int(13 * s)
    for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        for t in range(1, n):
            sails.dot(hx + dx * t, hy + dy * t, K)
            if t > 3:                                         # lattice blade on one side of each arm
                bx, by = hx + dx * t + (dy if dx * dy > 0 else 0), hy + dy * t - (dx if dx * dy < 0 else 0)
                sails.dot(hx + dx * t + dx, hy + dy * t, K if t % 2 else W)
                sails.dot(hx + dx * t + 2 * dx, hy + dy * t, K if t % 3 == 0 or t == n - 1 else W)
    sails.rect(hx - 1, hy - 1, 3, 3, K)


def balance():
    """Feuria in balance: forest, lit village, works, open bridge, busy square, ships, 3 lit beacons."""
    c = Canvas(WD, HT)
    sky = c.layer("sky")
    sky_lines(sky, 1, WD - 1, 2, 30, step=3, gap_from=8, seed=4)

    far = c.layer("hills-far")
    hill(far, [(0, 56), (18, 46), (32, 43), (48, 50), (70, 51), (96, 40), (120, 49), (146, 51), (164, 42),
               (174, 40), (192, 45), (192, 70), (0, 70)], L)
    for i, (bx, by) in enumerate(((32, 44), (96, 41), (174, 41))):
        clear_round(sky, bx + 0.5, by - 18, 13)
        beacon(c, f"beacon-{i + 1}", bx, by, lit=True)

    land = c.layer("land")
    hill(land, [(0, 66), (40, 62), (92, 64), (120, 60), (150, 62), (192, 58), (192, 127), (0, 127)], W)
    furrows = c.layer("fields-furrows")
    for y in range(64, 80, 3):                                  # ploughed field under the windmill
        for x in range(150 + (y % 2) * 2, 192, 4):
            furrows.rect(x, y, 2, 1, K)
    clip_to(furrows, [(146, 63), (192, 59), (192, 80), (150, 80)])

    forest = c.layer("forest")
    r = random.Random(7)
    for x in range(1, 56, 5):
        conifer(forest, x + r.randint(-1, 1), 70 + r.randint(-4, 4) + x // 10, r.randint(12, 18))
    for x in range(-2, 44, 6):
        conifer(forest, x + r.randint(-1, 1), 96 + r.randint(-3, 3) - x // 8, r.randint(22, 30), w=12)
    forest.poly([(0, 78), (50, 80), (44, 100), (0, 104)], K)

    river = c.layer("river")
    lb = [(127, 60), (125, 70), (127, 80), (124, 92), (118, 104)]
    rb = [(131, 60), (132, 70), (137, 80), (139, 92), (146, 104)]
    river.poly(lb + rb[::-1], W)
    for pts in (lb, rb):
        for a, b in zip(pts, pts[1:]):
            river.line(*a, *b, K)
    rl = c.layer("river-lines")
    water_lines(rl, 118, 146, 62, 104, seed=11, step=3)
    clip_to(rl, [(128, 60), (126, 70), (128, 80), (125, 92), (119, 104), (145, 104), (138, 92), (136, 80),
                 (131, 70), (130, 60)])

    mill = windmill(c, "windmill", 166, 70)
    smithy = c.layer("works")
    smithy.rect(176, 80, 15, 10, K).poly([(174, 81), (183, 74), (192, 81)], M)
    smithy.line(174, 80, 183, 74, K).line(183, 74, 191, 80, K)
    smithy.rect(186, 68, 3, 9, K).rect(179, 84, 3, 6, W).rect(185, 83, 3, 3, W)
    smoke = c.layer("works-smoke")
    for i, (x, y) in enumerate(((187, 65), (188, 62), (187, 59), (189, 56), (190, 53))):
        smoke.rect(x, y, 2 - i % 2, 1, K)

    bridge = c.layer("bridge")
    bridge.rect(114, 81, 36, 10, M)                               # hatched stone face
    bridge.rect(114, 80, 36, 1, K).rect(114, 76, 36, 1, K)
    for x in range(114, 150, 4):
        bridge.rect(x, 76, 1, 4, K)                               # railing posts
    bridge.rect(113, 80, 1, 11, K).rect(150, 80, 1, 11, K)
    arch = c.layer("bridge-arch")
    arch.ellipse(132, 91, 11, 8, K)                               # deep shadow under the arch
    arch.keep_only(0, 82, WD, 9)
    under = c.layer("bridge-water")
    water_lines(under, 122, 143, 88, 91, seed=2, step=2)
    for (x, y) in list(under.px):
        under.px[(x, y)] = W
    clip_to(under, None, set(arch.px))
    walkers = c.layer("bridge-walkers")
    figure(walkers, 124, 80, kind=1)
    figure(walkers, 136, 80, kind=2)
    figure(walkers, 141, 80, kind=3)

    village = [(64, 73, 10, 7, 5), (86, 72, 10, 7, 5), (52, 82, 16, 11, 8), (72, 80, 14, 10, 7),
               (92, 83, 18, 12, 9)]
    for i, (x, b, w, h, rh) in enumerate(village):
        house(c, f"house-{i + 1}", x, b, w, h, rh, lit=True)
    hsm = c.layer("house-smoke")
    for i, (x, y) in enumerate(((66, 64), (67, 61), (66, 58), (68, 55))):
        hsm.rect(x, y, 2 - i % 2, 1, K)

    square = c.layer("square")
    square.poly([(46, 100), (54, 86), (112, 86), (118, 100)], W)
    square.line(46, 100, 54, 86, K).line(112, 86, 118, 100, K)
    for j, y in enumerate((90, 94, 98)):
        for x in range(50, 118, 6):
            square.rect(x + j % 2 * 3, y, 3, 1, L)
    clip_to(square, [(46, 101), (54, 85), (112, 85), (118, 101)])
    well = c.layer("well")
    well.rect(80, 90, 9, 5, L).frame(80, 90, 9, 5, K).rect(80, 89, 9, 1, K)
    well.rect(81, 83, 1, 6, K).rect(87, 83, 1, 6, K).rect(84, 83, 1, 3, K).rect(83, 86, 3, 2, K)
    well.poly([(78, 84), (84.5, 79), (91, 84)], K)
    stall = c.layer("market-stall")
    stall.rect(100, 87, 12, 2, K).rect(100, 89, 1, 6, K).rect(111, 89, 1, 6, K).rect(101, 92, 10, 3, M)
    for x in range(100, 112, 2):
        stall.dot(x, 86, K)
    crowd = c.layer("square-crowd")
    for x, b, k in ((58, 97, 0), (63, 98, 2), (70, 96, 1), (74, 99, 3), (93, 97, 2), (97, 99, 0), (106, 99, 1)):
        figure(crowd, x, b, kind=k)
    path = c.layer("road")
    for i, (x, y) in enumerate(((112, 76), (110, 79), (108, 82))):
        path.rect(x, y, 2, 1, K)

    sea = c.layer("sea")
    sea.poly([(104, 127), (116, 106), (148, 104), (192, 100), (192, 127)], W)
    sea.line(116, 105, 148, 103, K).line(148, 103, 191, 99, K).line(104, 126, 116, 105, K)
    sl = c.layer("sea-lines")
    water_lines(sl, 104, 191, 106, 127, seed=5, step=3)
    clip_to(sl, [(106, 127), (117, 106), (148, 105), (191, 101), (191, 127)])
    ship_feurian(c, "ship-1", 168, 110, 0.65)
    ship_feurian(c, "ship-2", 140, 124, 0.9, tall_banners=True)

    shore = c.layer("shore-front")
    shore.poly([(0, 127), (0, 108), (30, 108), (60, 112), (90, 116), (106, 127)], K)
    rr = random.Random(9)
    for _ in range(26):                                          # carved grass strokes
        x, y = rr.randint(2, 90), rr.randint(112, 125)
        if (x, y) in shore.px and (x + 1, y + 3) in shore.px:
            shore.rect(x, y, 1, 3, W).dot(x + 1, y - 1, W)
    for x in (6, 18, 40, 52, 74):                                # grass tufts on the bank
        shore.dot(x, 107, K).dot(x + 2, 106, K).dot(x + 1, 107, K)
    frame(c)
    return c


def star8(l, cx, cy, r, c=K):
    """Eight-point star (Ameron)."""
    for i in range(-r, r + 1):
        l.dot(cx + i, cy, c).dot(cx, cy + i, c)
        if abs(i) < r * 0.7:
            l.dot(cx + i, cy + i, c).dot(cx + i, cy - i, c)
    return l


def gear_sun(l, cx, cy, r, ring=K, face=W):
    """Ivory gear-sun disc (Qinara): a circle with 8 teeth."""
    import math
    for i in range(8):
        a = math.pi * i / 4
        l.rect(round(cx + math.cos(a) * (r + 1) - 1), round(cy + math.sin(a) * (r + 1) - 1), 2, 2, ring)
    l.ellipse(cx, cy, r + 0.5, r + 0.5, ring)
    l.ellipse(cx, cy, r - 1, r - 1, face)
    l.rect(int(cx) - 1, int(cy) - 1, 2, 2, ring)
    return l


def stone_wall(l, x0, x1, top, h, seed=1):
    r = random.Random(seed)
    l.rect(x0, top, x1 - x0, h, W)
    l.rect(x0, top, x1 - x0, 1, K).rect(x0, top + h - 1, x1 - x0, 1, K)
    for row, y in enumerate(range(top + 3, top + h - 1, 3)):
        l.rect(x0, y, x1 - x0, 1, K)
    for row, y in enumerate(range(top, top + h - 1, 3)):
        x = x0 + r.randint(0, 5)
        while x < x1:
            l.rect(x, y, 1, 3, K)
            l.dot(x - 1, y + 2, L).dot(x - 2, y + 2, L)
            x += r.randint(5, 9)
    l.rect(x1 - 1, top, 1, h, K)


CAT = ["......#..#.",
       "......####.",
       "......#W##.",
       ".....######",
       ".....####..",
       "....#####..",
       "...######..",
       "..#######..",
       "..#######..",
       "..#######..",
       ".########..",
       "#########.."]
CAT_TAIL = ["##", "##", ".#", ".#", ".#", "##", "#."]


def stood_still():
    """Feuria stood still: sleepy village as it was, cat on a wall, sundial; giant foreign ships and
    towers on the horizon."""
    c = Canvas(WD, HT)
    sky = c.layer("sky")
    sky_lines(sky, 1, WD - 1, 2, 40, step=3, gap_from=10, seed=21)

    # --- the sea the giants float on -----------------------------------------------------------
    HZ, WL = 60, 68                                                   # horizon, waterline of the giants
    sea = c.layer("sea")
    sea.rect(1, HZ, WD - 2, 26, W)
    sea.rect(1, HZ, WD - 2, 1, K)
    water_lines(sea, 1, WD - 1, HZ + 3, HZ + 26, seed=23, step=3)

    # --- the two powers, enormous, on the horizon -------------------------------------------
    isl = c.layer("islets")
    isl.poly([(80, 64), (83, 59), (94, 59), (97, 64)], K)
    isl.poly([(101, 64), (104, 59), (122, 59), (125, 64)], K)

    spire = c.layer("ameron-tower")                                   # hatched, solid shadow side
    sx = 88
    body = poly_cells(c, [(sx - 5, 60), (sx - 3, 24), (sx + 0.5, 4), (sx + 4, 24), (sx + 6, 60)])
    for (x, y) in body:
        spire.dot(x, y, M if x < sx + 1 else K)
    for (x, y) in body:
        if any((x + dx, y + dy) not in body for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            spire.dot(x, y, K)
    spire.rect(sx - 5, 28, 12, 2, K).rect(sx - 6, 46, 14, 2, K)       # collars
    for y in (33, 39, 52):
        spire.rect(sx - 1, y, 1, 3, W)                                 # lit window slits

    pagoda = c.layer("qinara-tower")                                   # clearly stepped, solid roofs
    px = 113
    tiers = ((16, 50, 61, 26, 46), (12, 39, 45, 22, 35), (9, 29, 34, 18, 25), (6, 20, 24, 14, 16))
    for bw, bt, bb, rw, rt in tiers:
        pagoda.rect(px - bw // 2, bt, bw, bb - bt + 1, W)
        pagoda.rect(px - bw // 2, bt, 1, bb - bt + 1, K).rect(px - bw // 2 + bw - 1, bt, 1, bb - bt + 1, K)
        pagoda.rect(px + 1, bt, bw // 2 - 1, bb - bt + 1, L)             # shaded right half
        pagoda.rect(px - 1, bb - 3, 2, 4, K)                              # door / window
        rh = bt - rt
        for j in range(rh):                                              # roof: widens downwards
            w = rw - 2 * (rh - 1 - j) - 2
            pagoda.rect(px - w // 2, rt + j, w, 1, K)
        pagoda.dot(px - rw // 2 + 1, bt - 2, K).dot(px - rw // 2, bt - 3, K)   # upturned eaves
        pagoda.dot(px + rw // 2 - 2, bt - 2, K).dot(px + rw // 2 - 1, bt - 3, K)
    pagoda.rect(px - 1, 6, 1, 10, K).rect(px - 2, 9, 3, 1, K).rect(px - 2, 12, 3, 1, K)

    asail = c.layer("ameron-ship-sails")
    amast = c.layer("ameron-ship-masts")
    deck = 54

    def bellied(mx, y0, y1, hw0, hw1, belly=2.0):
        cells = set()
        for y in range(y0, y1 + 1):
            t = (y - y0) / max(1, y1 - y0)
            hw = hw0 + (hw1 - hw0) * t + belly * math.sin(math.pi * t)
            for x in range(round(mx + 1 - hw), round(mx + 1 + hw)):
                cells.add((x, y))
        shape(asail, cells, W)
        for (x, y) in cells:                                            # dotted shade, lee side
            if x > mx + 1 + (hw0 + hw1) * 0.25 and (x + 1, y) in cells and (x, y + 1) in cells \
                    and (x, y - 1) in cells:
                asail.dot(x, y, L)
        asail.rect(round(mx - hw0), y0 - 1, round(2 * hw0) + 2, 1, K)      # yard

    for mx, top, hws in ((16, 14, (4, 5.5, 7)), (38, 4, (5.5, 7, 9)), (60, 16, (4, 5.5, 7))):
        amast.rect(mx, top, 2, deck - top, K)
        y = top + (14 if mx == 38 else 3)
        span = deck - 2 - y
        hts = [round(span * f) for f in (0.28, 0.33, 0.39)]
        for i, (h, hw) in enumerate(zip(hts, hws)):
            bellied(mx, y + 1, y + h - 1, hw - 1.5, hw, belly=0.9)
            y += h
        if mx != 38:
            amast.poly([(mx + 2, top), (mx + 7, top + 1.5), (mx + 2, top + 3)], K)   # pennant
    flag = c.layer("ameron-star-banner")                               # solid banner, white star
    flag.rect(40, 4, 15, 11, K)
    flag.dot(55, 5, K).dot(55, 13, K)
    star8(flag, 47, 9, 4, W)

    ahull = c.layer("ameron-ship-hull")
    hull = poly_cells(c, [(2, 44), (11, 44), (11, deck), (66, deck), (74, 47), (77, 48), (70, WL), (9, WL),
                          (2, 56)])
    shape(ahull, hull, M)
    ahull.rect(11, deck, 58, 1, K).rect(3, 58, 68, 1, K)               # rail, wale
    ahull.rect(3, 44, 1, 12, K).rect(10, 44, 1, 10, K)
    for x in range(14, 66, 6):
        ahull.rect(x, 61, 3, 2, W)                                         # gunports
    ahull.rect(4, 47, 2, 2, W).rect(7, 47, 2, 2, W)                     # stern windows
    ahull.line(74, 47, 79, 42, K)                                      # bowsprit

    qsail = c.layer("qinara-ship-sails")                               # solid junk sails, white battens
    for (mx, pts, disc) in ((144, [(139, 12), (165, 6), (168, 42), (139, 42)], (154, 24)),
                            (174, [(170, 20), (189, 15), (190, 42), (170, 42)], None)):
        cells = poly_cells(c, pts)
        for p_ in cells:
            qsail.dot(*p_, K)
        top = min(y for (_, y) in cells)
        for yy in range(top + 6, 42, 5):
            for (x, y) in cells:
                if y == yy and (x - 1, y) in cells and (x + 1, y) in cells:
                    if disc and (x - disc[0]) ** 2 + (y - disc[1]) ** 2 <= 9 ** 2:
                        continue
                    qsail.dot(x, y, W)
        qsail.rect(mx, top - 6, 1, 6, K)
        qsail.poly([(mx + 1, top - 6), (mx + 5, top - 5), (mx + 1, top - 4)], K)
        if disc:
            gear_sun_white(qsail, disc[0], disc[1], 4.6, tl=2)
    crates = c.layer("qinara-ship-crates")
    for x, n in ((140, 1), (149, 2), (158, 2), (167, 1), (176, 2), (185, 1)):
        for j in range(n):
            y = 56 - (j + 1) * 6
            crates.rect(x, y, 9, 6, W).frame(x, y, 9, 6, K)
            crates.line(x + 1, y + 1, x + 7, y + 4, K)
    qmast = c.layer("qinara-ship-masts")
    qmast.rect(144, 42, 1, 2, K).rect(174, 42, 1, 2, K)
    qhull = c.layer("qinara-ship-hull")
    hull = poly_cells(c, [(131, 53), (138, 56), (191, 56), (191, WL), (139, WL)])
    shape(qhull, hull, M)
    qhull.rect(136, 56, 55, 2, K).rect(137, 62, 54, 1, K)
    for x in range(144, 190, 9):
        qhull.rect(x, 64, 3, 2, W)

    giants = [spire, pagoda, isl, asail, amast, flag, ahull, qsail, crates, qmast, qhull]
    halo(sky, giants, 2)

    # --- the village exactly as it was --------------------------------------------------------
    land = c.layer("land")
    hill(land, [(0, 83), (60, 80), (120, 82), (192, 81), (192, 127), (0, 127)], W)
    trees = c.layer("trees")
    for x, b, r in ((10, 92, 6), (100, 92, 5), (170, 94, 7), (184, 90, 4)):
        trees.rect(x, b - r, 1, r, K)
        trees.ellipse(x + 0.5, b - r - r * 0.6, r, r * 0.8, M)
    trees.outline(K)
    for i, (x, b, w, h, rh) in enumerate(((46, 94, 16, 10, 8), (68, 92, 12, 9, 6), (118, 95, 16, 10, 8),
                                          (140, 93, 12, 8, 6))):
        house(c, f"house-{i + 1}", x, b, w, h, rh, lit=False, dark_walls=False, chimney=i % 2 == 0)

    wall = c.layer("wall")
    stone_wall(wall, 0, 124, 100, 10, seed=3)
    cat = c.layer("cat")
    cat.grid(CAT, 24, 88, {"#": K, "W": W})
    cat.grid(CAT_TAIL, 23, 100, {"#": K})

    ground = c.layer("ground")
    ground.poly([(0, 110), (124, 110), (130, 116), (192, 114), (192, 127), (0, 127)], K)
    rr = random.Random(5)
    for _ in range(34):
        x, y = rr.randint(2, 188), rr.randint(113, 125)
        if (x, y) in ground.px and (x, y + 3) in ground.px:
            ground.rect(x, y, 1, 3, W).dot(x + 1, y - 1, W)
    grass = c.layer("grass")
    for x in range(126, 192, 5):
        grass.dot(x, 105 + (x % 3), K).dot(x + 1, 104 + (x % 3), K)

    dial = c.layer("sundial")
    dx, db = 158, 118
    dial.rect(dx - 4, db - 16, 9, 16, W).frame(dx - 4, db - 16, 9, 16, K)
    dial.rect(dx + 1, db - 15, 3, 14, M)                                         # shaded side
    dial.rect(dx - 3, db - 12, 7, 1, K).rect(dx - 3, db - 5, 7, 1, K)             # carved bands
    dial.rect(dx - 6, db - 2, 13, 2, K)                                           # foot
    dial.rect(dx - 9, db - 19, 19, 3, W).frame(dx - 9, db - 19, 19, 3, K)         # dial plate
    dial.rect(dx + 1, db - 18, 8, 1, K)                                           # the shadow, unmoved
    gn = c.layer("sundial-gnomon")
    gn.poly([(dx - 5, db - 19), (dx + 1, db - 26), (dx + 1, db - 19)], K)
    gn.poly([(dx - 2, db - 20), (dx, db - 23), (dx, db - 20)], W)
    halo(sea, [l for l in c.layers if l.name.startswith(("house-", "trees"))], 1)
    frame(c)
    return c


# ================================================================================================
BENCH = {
    16: ["#..............#", "################", "#..............#", "################", "#.#..........#.#",
         "#.#..........#.#", "..#..........#.."],
    12: ["#..........#", "############", "#..........#", "############", "#.#......#.#", "..#......#.."],
    9: ["#.......#", "#########", "#########", "#.#...#.#", "..#...#.."],
}


def bench(l, x, base, w):
    rows = BENCH[w]
    l.grid(rows, x, base - len(rows), {"#": K})


def great_tower(c, cx, base, top):
    """The great finished work: a monumental tower on a stepped plinth, a solid stepped crown, a cold orb."""
    plinth = c.layer("great-tower-plinth")
    steps = ((44, base - 12), (56, base - 9), (66, base - 6), (78, base - 3))
    for w, y in steps:
        x0 = cx - w // 2
        plinth.rect(x0, y, w + 1, 3, W)
        plinth.rect(x0 + w * 2 // 3, y + 1, w // 3 + 1, 2, M)              # shaded right end
        plinth.rect(x0, y, w + 1, 1, K).rect(x0, y, 1, 3, K).rect(x0 + w, y, 1, 3, K)
    plinth.rect(cx - 39, base, 79, 1, K)
    t = c.layer("great-tower")
    sb, st = base - 12, top + 20                                          # shaft bottom / top
    body = poly_cells(c, [(cx - 14, sb), (cx - 11, st), (cx + 12, st), (cx + 15, sb)])
    for (x, y) in body:
        t.dot(x, y, W if x <= cx + 1 else (M if x < cx + 10 else K))            # lit face, hatch, solid edge
    for (x, y) in body:
        if (x - 1, y) not in body or (x + 1, y) not in body:
            t.dot(x, y, K)
    for (x, y) in body:                                                    # pilasters on the lit face
        if x in (cx - 8, cx - 2) and y > st + 2:
            t.dot(x, y, K)
    for y in range(st + 6, sb - 14, 12):                                   # block joints between pilasters
        t.rect(cx - 7, y, 5, 1, L)
    t.rect(cx - 6, st + 8, 2, 6, K).rect(cx + 4, st + 20, 2, 6, K)          # window slits
    door = c.layer("great-tower-door")
    door.rect(cx - 3, sb - 11, 7, 11, K)
    door.ellipse(cx + 0.5, sb - 11, 3.5, 3, K)
    crown = c.layer("great-tower-crown")                                  # solid stepped top
    for w, y, h in ((28, st - 3, 3), (22, st - 6, 3), (16, st - 9, 3), (10, st - 11, 2)):
        crown.rect(cx - w // 2, y, w + 1, h, K)
    orb = c.layer("great-tower-orb")                                      # plain cold orb, one glint
    oy = st - 11 - 9
    orb.ellipse(cx + 0.5, oy, 9, 9, K)
    orb.ellipse(cx + 0.5, oy, 7.6, 7.6, M)
    for (x, y) in list(orb.px):                                          # solid shadow crescent, lower right
        if (x + 0.5 - (cx - 2)) ** 2 + (y + 0.5 - (oy - 2)) ** 2 > 8.2 ** 2:
            orb.dot(x, y, K)
    orb.rect(cx - 5, oy - 5, 3, 2, W).rect(cx - 5, oy - 3, 2, 1, W)
    return [plinth, t, door, crown, orb]


def spent():
    """Feuria dared and has nothing left to dare with: one great finished tower, empty benches,
    three burnt-out beacons."""
    c = Canvas(WD, HT)
    sky = c.layer("sky")
    sky_lines(sky, 1, WD - 1, 2, 22, step=2, seed=31)
    sky_lines(sky, 1, WD - 1, 23, 62, step=3, gap_from=36, seed=32)

    hills = c.layer("hills")
    hill(hills, [(0, 64), (10, 59), (22, 55), (36, 60), (48, 62), (64, 55), (78, 62), (96, 66), (118, 66),
                 (140, 62), (158, 58), (170, 55), (184, 58), (192, 60), (192, 80), (0, 80)], M)
    beacons = []
    for i, (bx, by) in enumerate(((22, 56), (64, 56), (170, 56))):
        clear_round(sky, bx + 0.5, by - 20, 11)
        beacon(c, f"beacon-{i + 1}", bx, by, lit=False, seed=i * 7 + 1)
        beacons += [c.layer(f"beacon-{i + 1}-stand"), c.layer(f"beacon-{i + 1}-fire")]
    halo(hills, beacons, 1)

    plaza = c.layer("plaza")                                               # paved, joints in perspective
    plaza.rect(1, 74, WD - 2, 53, W)
    plaza.rect(1, 74, WD - 2, 1, K)
    for y in (77, 80, 84, 89, 95, 102, 110, 119):
        plaza.rect(1, y, WD - 2, 1, K)
    vx, vy = 96, 40
    for i in range(-24, 25):
        x75 = vx + i * 7
        for y in range(75, 127):
            x = round(vx + (x75 - vx) * (y - vy) / (75 - vy))
            if 1 <= x < WD - 1:
                plaza.dot(x, y, K)
    tower = great_tower(c, 96, 96, 14)
    halo(sky, tower[1:], 2)
    halo(plaza, tower[:1], 1)

    benches = c.layer("benches")
    for x in (24, 40, 144, 160):
        bench(benches, x, 93, 9)
    for x in (12, 36, 132, 156):
        bench(benches, x, 106, 12)
    for x in (4, 34, 140, 172):
        bench(benches, x, 120, 16)
    halo(plaza, [benches], 1)
    leaves = c.layer("litter")
    for x, y in ((70, 113), (112, 117), (86, 123), (60, 100), (150, 98), (24, 113)):
        leaves.rect(x, y, 2, 1, K)
    halo(plaza, [leaves], 1)
    frame(c)
    return c


# ================================================================================================
def masonry(l, x0, x1, ytop_of, ybot, shade_from, course=6, block=10):
    """Stone tower body between x0..x1; ytop_of(x) gives the (broken) top edge per column."""
    top = min(ytop_of(x) for x in range(x0, x1))
    for x in range(x0, x1):
        for y in range(ytop_of(x), ybot):
            l.dot(x, y, M if x >= shade_from else W)
    for row, y in enumerate(range(ybot - course, top, -course)):
        for x in range(x0, x1):
            if y > ytop_of(x):
                l.dot(x, y, K)
        for x in range(x0 + (row % 2) * (block // 2), x1, block):
            for yy in range(y + 1, y + course):
                if yy > ytop_of(x) and x < shade_from:
                    l.dot(x, yy, K)
    for x in range(x0, x1):                                     # jagged broken top in ink
        l.dot(x, ytop_of(x), K)
        if x > x0 and ytop_of(x - 1) != ytop_of(x):
            for y in range(min(ytop_of(x - 1), ytop_of(x)), max(ytop_of(x - 1), ytop_of(x)) + 1):
                l.dot(x if ytop_of(x) > ytop_of(x - 1) else x - 1, y, K)
    for y in range(top, ybot):
        if y >= ytop_of(x0):
            l.dot(x0, y, K)
        if y >= ytop_of(x1 - 1):
            l.dot(x1 - 1, y, K)


def crack(l, x, y, length, seed=1, c=K, width=3):
    """Zigzag crack running up from (x, y), widest at the bottom."""
    r = random.Random(seed)
    for i in range(length):
        w = max(1, round(width * (1 - i / length)))
        l.rect(x, y, w, 1, c)
        y -= 1
        if i % 3 == 2:
            x += r.choice((-1, 1, 1)) if seed % 2 else r.choice((-1, -1, 1))


def ladder(l, x0, y0, x1, y1, gap=4, c=K):
    l.line(x0, y0, x1, y1, c).line(x0 + gap, y0, x1 + gap, y1, c)
    n = max(abs(y1 - y0), 1)
    for k in range(3, n, 4):
        t = k / n
        xa = round(x0 + (x1 - x0) * t)
        ya = round(y0 + (y1 - y0) * t)
        l.rect(xa, ya, gap + 1, 1, c)


def overreached():
    """Feuria reached too far: half-built towers, cracked foundations, abandoned scaffolding,
    a ladder leading nowhere."""
    c = Canvas(WD, HT)
    sky = c.layer("sky")
    sky_lines(sky, 1, WD - 1, 2, 56, step=3, gap_from=12, seed=41)
    hills = c.layer("hills")
    hill(hills, [(0, 82), (30, 74), (64, 78), (100, 72), (140, 78), (170, 73), (192, 76), (192, 96), (0, 96)], L)

    # --- left tower: stopped half-way, crane still standing on it ---------------------------
    tA = c.layer("tower-left")
    topA = lambda x: 34 + (0 if x < 32 else 7 if x < 38 else 3 if x < 44 else 12 if x < 50 else 6)
    masonry(tA, 24, 58, topA, 98, 44)
    tA.rect(30, 52, 3, 7, K).rect(48, 70, 3, 7, K).rect(30, 78, 3, 7, K)   # empty window holes
    craneA = c.layer("tower-left-crane")
    craneA.rect(28, 16, 2, 18, K)                                     # hoist post left on the top
    craneA.line(29, 16, 6, 26, K).line(29, 17, 7, 27, K)              # jib out over the edge
    craneA.line(29, 16, 36, 40, K)
    craneA.rect(8, 27, 1, 30, K)                                      # rope, nothing on it
    craneA.rect(6, 57, 5, 2, K).dot(6, 56, K).dot(10, 56, K)          # empty hook basket
    scA = c.layer("tower-left-scaffold")                             # abandoned scaffold on the right side
    for px in (62, 70):
        scA.rect(px, 50, 1, 48, K)
    for ly in (58, 70, 82):
        scA.rect(58, ly, 15, 2, K)
    scA.line(62, 82, 70, 70, K).line(62, 70, 70, 58, K)
    scA.line(70, 50, 76, 42, K)                                       # a pole snapped at the top
    scA.line(58, 58, 52, 66, K)                                       # a plank hanging loose
    scA.rect(60, 94, 12, 2, K)

    # --- right tower: reached higher, only a timber skeleton at the top -----------------------
    tB = c.layer("tower-right")
    topB = lambda x: 30 + (0 if x < 124 else 5 if x < 130 else 1 if x < 138 else 10 if x < 144 else 16)
    masonry(tB, 114, 150, topB, 98, 134)
    tB.rect(120, 44, 3, 7, K).rect(140, 62, 3, 7, K).rect(120, 76, 3, 7, K)
    frameB = c.layer("tower-right-frame")                          # timber skeleton of the next floors
    for x in (116, 128):
        frameB.rect(x, 6, 1, 24, K)
    frameB.rect(115, 18, 15, 1, K).rect(115, 6, 15, 1, K)
    frameB.line(116, 30, 128, 18, K).line(116, 18, 128, 6, K)
    frameB.line(129, 6, 136, 2, K)                                    # a beam broken off
    ldr = c.layer("ladder")
    ladder(ldr, 158, 101, 178, 6, gap=4)                              # a ladder leading nowhere

    # --- cracked foundations ---------------------------------------------------------------------
    found = c.layer("foundations")
    found.rect(18, 98, 46, 6, K).poly([(108, 98), (156, 97), (156, 104), (108, 104)], K)
    cracks = c.layer("cracks")
    crack(cracks, 40, 103, 44, seed=3, width=4)
    crack(cracks, 132, 103, 56, seed=4, width=4)
    crack(cracks, 146, 103, 22, seed=7, width=2)
    for (x, y) in list(cracks.px):                                   # gaps in the dark foundation read as paper
        if y >= 98:
            cracks.px[(x, y)] = W

    ground = c.layer("ground")
    ground.rect(1, 104, WD - 2, 23, W)
    ground.rect(1, 104, WD - 2, 5, M)                               # shadowed strip under the works
    rr = random.Random(12)
    for _ in range(40):
        x, y = rr.randint(2, 186), rr.randint(111, 125)
        ground.rect(x, y, rr.randint(3, 6), 1, K if rr.random() < 0.4 else L)
    rubble = c.layer("rubble")
    for x, y, w, h in ((66, 102, 10, 6), (78, 110, 7, 5), (4, 104, 9, 6), (96, 116, 8, 5), (160, 104, 10, 6),
                       (174, 114, 8, 5), (22, 118, 7, 5), (88, 106, 5, 4)):
        rubble.poly([(x, y + 2), (x + 2, y), (x + w, y + 1), (x + w, y + h), (x, y + h)], W)
    rubble.outline(K)
    for x, y, w, h in ((66, 102, 10, 6), (78, 110, 7, 5), (4, 104, 9, 6), (96, 116, 8, 5), (160, 104, 10, 6),
                       (174, 114, 8, 5), (22, 118, 7, 5), (88, 106, 5, 4)):
        rubble.rect(x + w // 2 + 1, y + 2, w - w // 2 - 1, h - 2, M)
    tools = c.layer("abandoned-tools")
    tools.rect(116, 112, 16, 5, W).frame(116, 112, 16, 5, K)            # barrow left tipped
    tools.ellipse(114, 117, 3, 3, K).line(132, 113, 140, 107, K).line(132, 115, 140, 109, K)
    tools.line(40, 124, 54, 116, K).rect(53, 113, 3, 5, K)              # a hammer left lying
    frame(c)
    return c


# ================================================================================================
def thick_line(l, x0, y0, x1, y1, w, c=K):
    for d in range(w):
        l.line(x0, y0 + d, x1, y1 + d, c)


def pan(c, name, cx, rim, rx, chain_from):
    ch = c.layer(f"{name}-chains")
    ch.line(chain_from[0], chain_from[1], cx - rx + 1, rim, K)
    ch.line(chain_from[0], chain_from[1], cx + rx - 1, rim, K)
    ch.line(chain_from[0], chain_from[1], cx, rim, M)
    bowl = c.layer(f"{name}-bowl")
    bowl.ellipse(cx + 0.5, rim, rx, 7, M)
    bowl.keep_only(0, rim, WD, 9)
    bowl.outline(K)
    bowl.keep_only(0, rim, WD, 10)
    bowl.rect(cx - rx - 1, rim, 2 * rx + 3, 2, K)
    bowl.rect(cx - rx + 2, rim + 3, rx, 1, W)                        # a glint along the bowl
    return ch


def cold_orb(l, cx, cy, r, fill=M):
    l.ellipse(cx + 0.5, cy + 0.5, r + 1, r + 1, K)
    l.ellipse(cx + 0.5, cy + 0.5, r - 0.5, r - 0.5, fill)           # cold: hatched or dotted, no light
    l.dot(cx - r // 2, cy - r // 2, W).dot(cx - r // 2 + 1, cy - r // 2, W)


def sign(l, x, y, mark):
    l.rect(x + 5, y + 7, 1, 12, K)
    l.rect(x, y, 11, 8, W).frame(x, y, 11, 8, K)
    if mark == "no":                                               # pictogram: a struck-through orb
        l.ellipse(x + 5.5, y + 4, 3, 3, K, fill=False)
        l.line(x + 3, y + 6, x + 8, y + 1, K)
    else:                                                          # pictogram: a tipped balance
        l.line(x + 2, y + 2, x + 8, y + 5, K)
        l.dot(x + 5, y + 5, K).rect(x + 4, y + 6, 3, 1, K)


def out_of_balance():
    """Feuria ends out of balance: scales tipped hard, the village in the light pan, a heap of cold
    orbs, foreign banners and protest signs in the heavy one."""
    c = Canvas(WD, HT)
    sky = c.layer("sky")
    sky_lines(sky, 1, WD - 1, 2, 34, step=3, gap_from=10, seed=51)

    ground = c.layer("ground")
    hill(ground, [(0, 114), (60, 112), (130, 114), (192, 112), (192, 127), (0, 127)], W)
    ground.rect(1, 116, WD - 2, 4, M)
    rr = random.Random(3)
    for _ in range(18):
        ground.rect(rr.randint(2, 184), rr.randint(121, 125), rr.randint(3, 7), 1, K)

    hills = c.layer("hills-far")
    hill(hills, [(0, 96), (24, 88), (50, 92), (80, 86), (110, 92), (140, 90), (192, 96), (192, 114), (0, 114)], L)
    for x, b in ((20, 100), (60, 98), (72, 101), (120, 100)):        # bare trees on the emptied land
        hills.rect(x, b - 9, 1, 9, K).line(x, b - 6, x - 3, b - 9, K).line(x, b - 5, x + 3, b - 8, K)
    stand = c.layer("scales-stand")
    stand.rect(93, 28, 6, 84, W).frame(93, 28, 6, 84, K).rect(96, 29, 2, 82, M)
    for w, y in ((14, 104), (22, 108), (30, 112)):
        stand.rect(96 - w // 2, y, w, 4, L).frame(96 - w // 2, y, w, 4, K)
    stand.rect(90, 40, 12, 2, K)
    beam = c.layer("scales-beam")
    thick_line(beam, 30, 13, 162, 44, 3)
    beam.rect(28, 11, 4, 4, K).rect(160, 42, 4, 4, K)
    beam.ellipse(96.5, 29, 4.5, 4.5, K).ellipse(96.5, 29, 2, 2, W)
    needle = c.layer("scales-needle")
    needle.line(96, 26, 104, 4, K).line(97, 26, 105, 4, K)            # pointer swung far over

    pan(c, "pan-village", 31, 46, 20, (30, 15))
    pan(c, "pan-heap", 162, 98, 24, (162, 46))

    vil = c.layer("village")
    for i, (x, w, h, rh) in enumerate(((19, 9, 7, 4), (31, 10, 8, 5), (44, 7, 6, 4))):
        house(c, f"village-house-{i + 1}", x, 46, w, h, rh, lit=True, chimney=i == 1, dark_walls=False,
              door=False)
    vil.rect(15, 40, 1, 6, K).ellipse(15.5, 37, 2.5, 3.5, K)          # a small tree

    heap = c.layer("heap-orbs")
    orbs = [(142, 92, 4), (151, 93, 4), (160, 92, 5), (170, 93, 4), (179, 92, 4), (147, 84, 4), (156, 83, 5),
            (166, 84, 4), (175, 85, 4), (152, 75, 4), (162, 74, 4), (170, 77, 3), (158, 66, 4)]
    for i, (x, y, r) in enumerate(orbs):
        cold_orb(heap, x, y, r, M if i % 2 else W)
    flags = c.layer("heap-banners")
    flags.rect(144, 44, 1, 36, K)                                    # Ameron banner
    flags.rect(145, 45, 15, 11, K)
    star8(flags, 152, 50, 4, W)
    flags.rect(175, 47, 1, 33, K)                                    # Qinara banner: solid field,
    flags.rect(176, 48, 15, 13, K)                                   # white gear-sun with 8 teeth
    gear_sun_white(flags, 183, 54, 3.2, tl=2)
    signs = c.layer("heap-signs")
    sign(signs, 129, 60, "no")
    sign(signs, 163, 56, "tipped")
    sign(signs, 135, 73, "tipped")
    frame(c)
    return c


SCENES = {"paper-balance": balance, "paper-stood-still": stood_still, "paper-spent": spent,
          "paper-overreached": overreached, "paper-out-of-balance": out_of_balance}

if __name__ == "__main__":
    names = sys.argv[1:] or list(SCENES)
    for n in names:
        print_ink(SCENES[n](), n)
