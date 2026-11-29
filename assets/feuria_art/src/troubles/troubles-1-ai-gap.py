#!/usr/bin/env python3
"""Feuria troubles, unit "troubles-1": trouble-ai-gap-good / trouble-ai-gap-bad (320x180 full scenes).

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/troubles/troubles-1-ai-gap.py [good] [bad]
Writes feuria_art/out/troubles/trouble-ai-gap-good.svg and trouble-ai-gap-bad.svg

The trouble: Ameron and Qinara master aether many times faster than Feuria.
Both cards share one viewpoint: inside a Feurian aether workshop at night, a tall arched window in the
back wall looking out over the sea, three aether looms (two left, one right), a workbench in front.
  good: the workshop lit and busy. Orb lamps burning, the three looms running with threads of aether
        light, three young makers at work. Out of the window: a calm night sea, a few small far lights.
  bad:  the same workshop dark. Looms under dust sheets, lamps out, bench bare. Out of the window, across
        the sea, the glow of far greater works (Ameron's tall towers, Qinara's long stepped halls)
        throwing cold light into the empty room.
Method: setting drawn in code with pixl (back to front); figures from espresso through
pixel_scene.py --fit contain --chibi, placed with anchor="feet". Light: top-left (lamps) and the window.
"""
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "troubles" / "troubles-1"
ESP = WORK / "esp"
OUT = ROOT / "feuria_art" / "out" / "troubles"
W, H = 320, 180
FLOOR = 132                       # where the back wall meets the floor
WIN = (118, 202, 30, 98)          # window x0, x1, arch-spring y, sill y
LOOMS = [(10, 54), (66, 50), (220, 54)]   # loom x, width


def actor(name, size, chibi=True, flip=False):
    src = ESP / f"{name}.svg"
    dst = WORK / "px" / f"gap-{name}-{size}.svg"
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        args = [PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst),
                "--size", size, "--fit", "contain", "--name", name]
        if chibi:
            args.append("--chibi")
        subprocess.run(args, check=True, stdout=subprocess.DEVNULL)
    s = sprite(dst)
    return s.flipped() if flip else s


def put(c, spr, x, y, prefix, anchor="feet"):
    """Place a figure and lift its face details (eye, nose) on top of hair and face layers."""
    c.place(spr, x, y, prefix=prefix, anchor=anchor)
    for part in ("eye", "nose"):
        for l in [l for l in c.layers if l.name == f"{prefix}_{part}"]:
            c.layers.remove(l)
            c.layers.append(l)


def bands(l, x, y, w, h, cols):
    n = len(cols)
    for i, col in enumerate(cols):
        y0, y1 = y + i * h // n, y + (i + 1) * h // n
        l.rect(x, y0, w, y1 - y0, col)
    return l


def in_window(x, y):
    x0, x1, ys, ysill = WIN
    cx, r = (x0 + x1) / 2, (x1 - x0) / 2
    if y >= ys:
        return x0 <= x < x1 and y < ysill
    return ((x + 0.5 - cx) / r) ** 2 + ((y + 0.5 - ys) / 20) ** 2 <= 1


def draw(mode):
    good = mode == "good"
    rnd = random.Random(11)
    c = Canvas(W, H)

    def dim(col, k=0.5):
        """The room with the lamps out: darker and cooled toward night blue."""
        return col if good else mix(darker(col, k), P.sky.night, 0.35)

    # ---- the view through the window (drawn first, the wall is cut around it) ------------------
    view = c.layer("window-view-sky")
    x0, x1, ys, ysill = WIN
    sea_y = 78
    bands(view, x0, ys - 22, x1 - x0, sea_y - ys + 22,
          [P.sky.night, P.sky.night, mix(P.sky.night, P.sky.dusk, 0.3), mix(P.sky.night, P.sky.dusk, 0.55)])
    stars = c.layer("window-stars")
    for x, y in ((128, 22), (142, 14), (150, 30), (171, 20), (190, 36), (134, 42), (160, 12), (196, 50)):
        stars.dot(x, y, P.sky.winter_light)
    moon = c.layer("moon")
    moon.ellipse(186, 26, 5, 5, P.sky.winter_light).ellipse(188, 25, 4, 4, P.sky.night)
    far = c.layer("far-shore")
    far.rect(x0, sea_y - 3, x1 - x0, 3, darker(P.sky.night, 0.8))
    far.poly([(x0, sea_y - 2), (132, sea_y - 6), (150, sea_y - 4), (x1, sea_y - 5), (x1, sea_y), (x0, sea_y)],
             darker(P.sky.night, 0.8))
    if good:
        for x in (136, 158, 181, 193):                     # a few small, ordinary far lights
            far.dot(x, sea_y - 4 + (x % 3) // 2, P.warm.orb_deep)
    else:
        glow = c.layer("far-glow")                         # the glow over the greater works
        glow.ellipse(160, sea_y - 4, 50, 26, mix(P.sky.night, P.aether.crystal_deep, 0.55))
        glow.ellipse(160, sea_y - 3, 40, 18, mix(P.sky.night, P.aether.crystal, 0.55))
        glow.ellipse(160, sea_y - 2, 30, 10, mix(P.sky.night, P.aether.light, 0.6))
        glow.keep_only(x0, 0, x1 - x0, sea_y)
        base = sea_y - 3                                   # the far shore line the works stand on
        land = c.layer("far-shore-works-ground")
        lcol = mix(P.sky.night, P.green.forest_dark, 0.45)
        land.poly([(x0, base + 1), (124, base - 1), (150, base - 1), (x1, base - 1),
                   (x1, sea_y), (x0, sea_y)], darker(lcol, 0.8))
        land.poly([(144, sea_y), (149, base - 4), (154, base - 6), (x1, base - 6), (x1, sea_y)], lcol)  # headland
        land.line(149, base - 4, 154, base - 6, mix(lcol, P.aether.crystal, 0.5))       # glow-lit rim
        land.line(154, base - 6, x1, base - 6, mix(lcol, P.aether.crystal, 0.5))
        # Ameron (left pane): tall, angular indigo towers with needle spires, gold tips, a gold star
        am = c.layer("ameron-towers")
        lit, shade_ = P.ameron.light, P.ameron.dark
        for tx, th, tw, sp in ((121, 30, 6, 10), (130, 44, 8, 16), (140, 34, 6, 12)):
            top = base - th
            am.rect(tx, top, tw, th, P.ameron.main)
            am.rect(tx, top, 1, th, lit)                    # glow-lit edge
            am.rect(tx + tw // 2, top, tw - tw // 2, th, shade_)   # angular dark facet
            am.poly([(tx, top), (tx + tw // 2, top - sp), (tx + tw, top)], P.ameron.main)
            am.line(tx + tw // 2, top - sp, tx + tw - 1, top - 1, shade_)
            am.line(tx, top - 1, tx + tw // 2, top - sp, lit)
            am.dot(tx + tw // 2, top - sp - 1, P.ameron.gold)
            # stepped, angled shoulders instead of window grids
            am.poly([(tx - 1, top + th // 3 + 3), (tx + tw // 2, top + th // 3), (tx + tw + 1, top + th // 3 + 3)],
                    shade_)
            am.rect(tx + tw // 2, top + 2, 1, th - 4, P.aether.light)      # one seam of aether light
            am.dot(tx + tw // 2, top + 2, P.aether.glow)
        # the gold eight-point star on the tallest tower
        sx, sy = 134, base - 30
        for dx, dy in ((0, 0), (0, -1), (0, -2), (0, 1), (0, 2), (-1, 0), (-2, 0), (1, 0), (2, 0),
                       (-1, -1), (1, -1), (-1, 1), (1, 1)):
            am.dot(sx + dx, sy + dy, P.ameron.gold)
        am.dot(sx, sy, lighter(P.ameron.gold, 1.2))
        # Qinara (right): low, wide halls stepping back in three tiers on the shore, black lacquer
        # and ivory walls under thick vermilion roofs with upturned eaves, an ivory gear-sun on top
        qn = c.layer("qinara-halls")
        lac, ivo, verm, vdark = P.qinara.lacquer, P.qinara.ivory, P.qinara.main, P.qinara.dark
        g0 = base - 6                                       # top of the headland
        qn.rect(150, g0 - 2, 52, 2, P.stone.dark).rect(152, g0 - 4, 47, 2, P.stone.mid)   # stone terraces
        qn.rect(176, g0 - 4, 8, 4, P.stone.light)                                       # front steps
        for yy in (g0 - 3, g0 - 1):
            qn.rect(176, yy, 8, 1, P.stone.mid)

        def roof(bx0, bx1, by, h):
            """a sweeping vermilion hip roof: wide at the eave, narrower at the ridge, tips turned up"""
            for r in range(h):
                inset = (h - 1 - r) * 2
                qn.rect(bx0 + inset, by - h + 1 + r, bx1 - bx0 - 2 * inset, 1, verm)
            qn.rect(bx0, by, bx1 - bx0, 1, vdark)                    # shadowed eave edge
            qn.rect(bx0 + 2 * (h - 1), by - h + 1, bx1 - bx0 - 4 * (h - 1), 1, lac)   # lacquer ridge
            qn.dot(bx0 - 1, by - 1, verm).dot(bx0 - 2, by - 2, verm)  # upturned eave ends
            qn.dot(bx1, by - 1, verm).dot(bx1 + 1, by - 2, verm)

        def walls(wx0, wx1, wy, wh, lights):
            qn.rect(wx0, wy, wx1 - wx0, wh, ivo)                      # ivory walls
            for px_ in range(wx0, wx1, 5):                            # black lacquer pillars
                qn.rect(px_, wy, 1, wh, lac)
            qn.rect(wx1 - 1, wy, 1, wh, lac)
            qn.rect(wx0, wy, wx1 - wx0, 1, lac)                       # lacquer beam under the eave
            for lx_ in lights:                                        # aether glow in a few windows
                qn.rect(lx_, wy + 2, 2, max(1, wh - 3), P.aether.glow)

        y1 = g0 - 4
        walls(152, 162, y1 - 5, 5, (156,))                            # a low side wing: the halls run wide
        roof(150, 164, y1 - 6, 3)
        walls(163, 197, y1 - 5, 5, (166, 186, 191))
        qn.rect(178, y1 - 4, 4, 4, P.aether.light)                    # the lit main door
        roof(159, 201, y1 - 6, 4)
        y2 = y1 - 10
        walls(168, 192, y2 - 4, 4, (171, 181, 186))
        roof(165, 195, y2 - 5, 4)
        y3 = y2 - 9
        walls(173, 187, y3 - 3, 3, (178,))
        roof(170, 190, y3 - 4, 4)
        # the ivory gear-sun disc crowning the top roof
        gx, gy = 179, y3 - 12
        qn.rect(gx, gy + 3, 1, 5, lac)
        qn.ellipse(gx + 0.5, gy + 0.5, 2, 2, ivo)
        for dx, dy in ((0, -3), (0, 3), (-3, 0), (3, 0), (-2, -2), (2, -2), (-2, 2), (2, 2)):
            qn.dot(gx + dx, gy + dy, ivo)
        qn.dot(gx, gy, verm)
        # threads of aether light coiling up from both works into the sky (no searchlights)
        import math
        wisps = c.layer("aether-wisps")
        for bx, y0, y1, ph in ((134, base - 64, base - 48, 0.0), (179, base - 60, base - 44, 1.7),
                               (125, base - 50, base - 42, 3.1)):
            for y in range(y0, y1):
                if (y - y0) < 4 and y % 2:                                 # fade out at the top
                    continue
                wisps.dot(bx + round(2 * math.sin(y / 2.6 + ph)), y,
                          P.aether.glow if (y - y0) > (y1 - y0) // 2 else P.aether.light)
        for l in (land, am, qn, wisps):
            l.px = {pp: col for pp, col in l.px.items() if in_window(*pp)}
    sea = c.layer("sea")
    sea.rect(x0, sea_y, x1 - x0, ysill - sea_y, darker(P.water.deep, 0.7))
    for y in range(sea_y + 2, ysill, 3):
        for x in range(x0 + (y * 7) % 9, x1, 11):
            sea.rect(x, y, 4, 1, darker(P.water.deep, 0.9))
    for y in range(sea_y + 1, ysill, 2):                    # moon path on the water
        sea.rect(185 + (y % 4) - 2, y, 3, 1, mix(P.water.deep, P.sky.winter_light, 0.5))
    if not good:
        for y in range(sea_y + 1, ysill, 2):                # the far glow mirrored in the sea
            w = max(2, 26 - (y - sea_y) * 1)
            sea.rect(160 - w // 2 + (y % 3) - 1, y, w, 1, mix(P.water.deep, P.aether.light, 0.55))
    for l in (view, stars, moon, sea):
        l.px = {p: col for p, col in l.px.items() if in_window(*p)}

    # ---- back wall (timber planks over a stone base), cut around the window --------------------
    wall = c.layer("back-wall")
    wcol = mix(P.earth.leather, P.earth.dark, 0.3)
    wall.rect(0, 0, W, FLOOR, dim(wcol))
    for x in range(0, W, 8):
        wall.rect(x, 0, 1, FLOOR, dim(darker(wcol, 0.85)))
    wall.rect(0, FLOOR - 16, W, 16, dim(P.stone.dark))
    for y in (FLOOR - 16, FLOOR - 8):
        for x in range((y // 8) % 2 * 6, W, 12):
            wall.rect(x, y, 1, 8, dim(darker(P.stone.dark, 0.8)))
    wall.rect(0, FLOOR - 16, W, 1, dim(P.stone.mid))
    if good:                                                # lamp light pooling on the wall
        for lx in (60, 262):
            for r, t in ((44, 0.16), (30, 0.3), (18, 0.45)):
                for (x, y) in list(wall.px):
                    if ((x - lx) / r) ** 2 + ((y - 36) / (r * 0.8)) ** 2 <= 1:
                        base = wcol if y < FLOOR - 16 else P.stone.dark
                        if (x % 8 == 0) and y < FLOOR - 16:
                            base = darker(wcol, 0.85)
                        wall.px[(x, y)] = mix(base, P.warm.orb_deep, t)
    wall.px = {p: col for p, col in wall.px.items() if not in_window(*p)}
    beams_l = c.layer("ceiling-beams")
    beams_l.rect(0, 0, W, 7, dim(P.earth.dark)).rect(0, 7, W, 1, dim(darker(P.earth.dark, 0.7)))
    for x in (0, 106, 210, 314):
        beams_l.rect(x, 0, 6, FLOOR, dim(P.earth.brown))
        beams_l.rect(x + 5, 0, 1, FLOOR, dim(darker(P.earth.brown, 0.75)))
    beams_l.px = {p: col for p, col in beams_l.px.items() if not in_window(*p)}
    frame = c.layer("window-frame")
    fcol = dim(P.earth.oak)
    for (x, y) in [(x, y) for x in range(x0 - 4, x1 + 4) for y in range(ys - 26, ysill + 1)]:
        if not in_window(x, y) and any(in_window(x + dx, y + dy) for dx in (-3, 0, 3) for dy in (-3, 0, 3)):
            frame.dot(x, y, fcol)
    for mx in (146, 173):
        frame.rect(mx, ys - 18, 2, ysill - ys + 18, fcol)
    frame.rect(x0, 60, x1 - x0, 2, fcol)
    frame.px = {p: col for p, col in frame.px.items() if p[1] < ysill}
    frame.rect(x0 - 6, ysill, x1 - x0 + 12, 4, dim(P.earth.wood)).rect(x0 - 6, ysill + 4, x1 - x0 + 12, 1,
                                                                        dim(P.earth.dark))
    frame.shade(0.85)
    sill = c.layer("window-sill-things")
    sill.rect(123, ysill - 2, 9, 2, dim(P.earth.oak)).rect(125, ysill - 3, 5, 1, dim(P.earth.wood))
    if good:                                                # a small orb on a stand, a spare crystal
        sill.ellipse(127.5, ysill - 7, 3, 3, P.warm.orb).dot(126, ysill - 9, P.warm.orb_glow)
        sill.rect(126, ysill - 4, 3, 1, P.warm.orb_deep)
        sill.poly([(190, ysill), (193, ysill - 7), (196, ysill)], P.aether.crystal).dot(192, ysill - 4, P.aether.glow)
    else:                                                   # the same orb, gone cold and grey
        sill.ellipse(127.5, ysill - 7, 3, 3, dim(P.warm.orb_dim, 0.8)).dot(126, ysill - 9, dim(P.stone.pale, 0.8))
    sill.outline(dim(P.ink.outline))

    # cold light spilling from the window onto the floor (moonlight in good, far glow in bad)
    # ---- floor -----------------------------------------------------------------------------------
    floor = c.layer("floor")
    fl = P.earth.wood
    floor.rect(0, FLOOR, W, H - FLOOR, dim(darker(fl, 0.85)))
    for i, y in enumerate(range(FLOOR, H, 6)):
        floor.rect(0, y, W, 1, dim(darker(fl, 0.62)))
        for x in range((i * 23) % 40, W, 40):
            floor.rect(x, y, 1, 6, dim(darker(fl, 0.62)))
    if good:
        for lx in (60, 262):
            for (x, y) in list(floor.px):
                if ((x - lx) / 70) ** 2 + ((y - FLOOR) / 26) ** 2 <= 1 and floor.px[(x, y)] == darker(fl, 0.85):
                    floor.px[(x, y)] = fl
    pool = c.layer("window-light-on-floor")
    pcol = mix(dim(darker(fl, 0.85)), P.sky.winter if good else P.aether.light, 0.25 if good else 0.45)
    pool.poly([(x0 + 4, FLOOR), (x1 - 4, FLOOR), (x1 + 34, H), (x0 + 30, H)], pcol)
    if not good:
        pool.poly([(x0 + 22, FLOOR), (x1 - 22, FLOOR), (x1 + 12, H), (x0 + 46, H)],
                  mix(dim(darker(fl, 0.85)), P.aether.glow, 0.55))
    for (x, y) in list(pool.px):                            # keep the board seams
        if y % 6 == FLOOR % 6:
            pool.px[(x, y)] = darker(pool.px[(x, y)], 0.8)

    # ---- the three aether looms -----------------------------------------------------------------
    for i, (lx, lw) in enumerate(LOOMS):
        loom = c.layer(f"loom-{i + 1}-frame")
        wood = dim(P.earth.oak)
        top = 58
        loom.rect(lx, top, 4, FLOOR + 6 - top, wood).rect(lx + lw - 4, top, 4, FLOOR + 6 - top, wood)
        loom.rect(lx - 2, top, lw + 4, 4, wood)                       # top beam
        loom.rect(lx, 106, lw, 4, wood)                               # breast beam
        loom.rect(lx - 4, FLOOR + 2, 10, 4, wood).rect(lx + lw - 6, FLOOR + 2, 10, 4, wood)   # feet
        loom.rect(lx + 4, 82, lw - 8, 2, darker(wood, 0.8))           # heddle bar
        loom.shade().outline(dim(P.ink.outline))
        warp = c.layer(f"loom-{i + 1}-threads")
        if good:
            for x in range(lx + 6, lx + lw - 5, 2):
                warp.rect(x, top + 4, 1, 102 - top - 4, P.aether.light)
            for x in range(lx + 6, lx + lw - 5, 6):
                warp.rect(x, top + 4, 1, 102 - top - 4, P.aether.glow)
            cloth = c.layer(f"loom-{i + 1}-woven-light")
            cloth.rect(lx + 4, 92, lw - 8, 14, P.aether.crystal)
            for y in range(93, 106, 3):
                cloth.rect(lx + 4, y, lw - 8, 1, P.aether.light)
            cloth.rect(lx + 4, 92, lw - 8, 1, P.aether.glow)
            shuttle = c.layer(f"loom-{i + 1}-shuttle")
            sx = lx + 8 + (i * 13) % (lw - 20)
            if i == 2:                                     # loom 3's shuttle is in the weaver's hands
                sx = None
            if sx is not None:
                shuttle.rect(sx, 88, 10, 3, P.earth.parchment).rect(sx + 2, 87, 6, 1, P.earth.parchment)
                shuttle.outline()
            gem = c.layer(f"loom-{i + 1}-crystal")
            cx = lx + lw // 2
            gem.poly([(cx - 4, top), (cx, top - 9), (cx + 4, top)], P.aether.crystal)
            gem.line(cx - 1, top - 6, cx - 1, top - 2, P.aether.glow)
            gem.outline()
            halo = c.layer(f"loom-{i + 1}-halo")
            for (x, y) in [(x, y) for x in range(cx - 10, cx + 11) for y in range(top - 16, top + 4)]:
                if ((x - cx) / 10) ** 2 + ((y - top + 5) / 9) ** 2 <= 1 and (x + y) % 2 == 0:
                    halo.dot(x, y, mix(wcol, P.aether.glow, 0.45))
            c.layers.remove(halo)
            c.layers.insert(c.layers.index(loom), halo)
        else:
            # the dust sheet over the whole loom: flat on top, falling in folds to the floor
            sheet = c.layer(f"loom-{i + 1}-dust-sheet")
            sc = mix(P.stone.chalk, P.sky.night, 0.5)
            cx = lx + lw // 2
            # draped over the frame: peaks on the two posts and the crystal, sagging between,
            # a bulge over the breast beam, flaring out to a ragged hem on the floor
            pts = [(lx - 3, top + 3), (lx + 1, top - 4), (lx + 5, top - 3), (cx - 7, top + 3),
                   (cx - 2, top - 9), (cx + 2, top - 9), (cx + 7, top + 3), (lx + lw - 5, top - 3),
                   (lx + lw - 1, top - 4), (lx + lw + 3, top + 3), (lx + lw + 5, 104), (lx + lw + 7, 110),
                   (lx + lw + 5, 116), (lx + lw + 9, FLOOR + 4)]
            for k in range(8, -1, -1):                              # ragged hem
                pts.append((lx - 9 + (lw + 18) * k / 8, FLOOR + 4 + (2 if k % 2 else -1)))
            pts += [(lx - 5, 116), (lx - 7, 110), (lx - 5, 104)]
            sheet.poly(pts, sc)
            for a, b in (((lx + 2, top), (lx - 3, FLOOR + 1)), ((lx + 3, top + 2), (lx + 9, FLOOR + 1)),
                         ((cx, top - 4), (cx - 8, FLOOR + 2)), ((cx, top - 4), (cx + 6, FLOOR + 2)),
                         ((lx + lw - 3, top + 2), (lx + lw - 10, FLOOR + 1)),
                         ((lx + lw - 2, top), (lx + lw + 4, FLOOR + 1))):
                sheet.line(a[0], a[1], b[0], b[1], darker(sc, 0.8))   # folds falling from the peaks
            sheet.line(lx - 5, 109, lx + lw + 5, 109, darker(sc, 0.85))
            # the side toward the window catches the far glow
            near_right = lx < x0
            for (x, y) in list(sheet.px):
                edge = (x + 1, y) not in sheet.px if near_right else (x - 1, y) not in sheet.px
                if edge and y > top:
                    sheet.px[(x, y)] = mix(sc, P.aether.glow, 0.5)
            for (x, y) in list(sheet.px):                         # top-left light on the upper edge
                if (x, y - 1) not in sheet.px:
                    sheet.px[(x, y)] = lighter(sc, 1.12)
            sheet.outline(dim(P.ink.outline))
            dust = c.layer(f"loom-{i + 1}-dust")
            for _ in range(10):
                dx = rnd.randrange(lx, lx + lw)
                dust.dot(dx, top - 3, mix(sc, P.stone.pale, 0.5))

    # hanging orb lamps
    for lx in (60, 262):
        lamp = c.layer(f"orb-lamp-{'left' if lx < 160 else 'right'}")
        lamp.rect(lx, 7, 1, 20, dim(P.stone.dark))
        lamp.rect(lx - 4, 27, 9, 2, dim(P.stone.mid))
        if good:
            lamp.ellipse(lx + 0.5, 34, 5, 5, P.warm.orb).ellipse(lx - 1, 32, 2, 2, P.warm.orb_glow)
            lamp.rect(lx - 2, 39, 5, 1, P.warm.orb_deep)
        else:
            lamp.ellipse(lx + 0.5, 34, 5, 5, dim(P.warm.orb_dim, 0.8)).dot(lx - 2, 31, dim(P.stone.pale, 0.8))
        lamp.outline(dim(P.ink.outline))
    if not good:
        web = c.layer("cobweb")
        for k in range(0, 14, 3):
            web.line(6, 8 + k, 6 + k, 8, mix(dim(wcol), P.stone.pale, 0.45))
        web.line(6, 8, 20, 22, mix(dim(wcol), P.stone.pale, 0.45))

    # ---- workers / no workers ---------------------------------------------------------------------
    if good:
        # a young weaver seated on her bench at loom 3, both hands in the warp passing the shuttle
        weaver = actor("maker_a", "60x92")
        put(c, weaver, 222, 131, "weaver")
        held = c.layer("weaver-shuttle")                     # the shuttle in her hands, on top
        held.rect(244, 95, 11, 3, P.earth.parchment).rect(246, 94, 7, 1, P.earth.parchment)
        held.rect(247, 96, 5, 1, P.aether.light)              # its bobbin of light
        held.outline()
        spark = c.layer("weaver-spark")                      # where the thread catches in the warp
        for x, y in ((257, 96), (258, 95), (259, 97), (256, 99)):
            spark.dot(x, y, P.aether.glow)
        bench_w = c.layer("weaver-bench")                    # a weaver's bench hides her legs
        bc_ = P.earth.oak
        bench_w.rect(186, 125, 40, 3, bc_)
        bench_w.rect(188, 128, 36, 8, P.earth.brown).rect(188, 131, 36, 1, darker(P.earth.brown, 0.8))
        bench_w.rect(189, 136, 3, 8, P.earth.brown).rect(220, 136, 3, 8, P.earth.brown)
        bench_w.shade().outline()

    # ---- workbench in the foreground (left) -------------------------------------------------------
    if good:
        # sized so her head matches the other makers (~18 px); the bench hides her below the waist
        maker_c = actor("maker_c", "40x60")
        put(c, maker_c, 66, 160, "crystal-maker")
    bench = c.layer("workbench")
    bc = dim(P.earth.brown)
    bench.rect(14, 146, 104, 5, bc).rect(14, 146, 104, 1, dim(P.earth.oak))
    bench.rect(16, 151, 100, 8, dim(darker(P.earth.brown, 0.8)))
    bench.rect(18, 159, 5, 21, bc).rect(108, 159, 5, 21, bc)
    bench.shade().outline(dim(P.ink.outline))
    tools = c.layer("bench-things")
    if good:
        for k, tx in enumerate((22, 30, 98, 106)):                  # spools of glowing thread
            tools.rect(tx, 139, 6, 7, P.earth.oak).rect(tx + 1, 140, 4, 5, P.aether.light if k % 2 else P.aether.crystal)
            tools.rect(tx, 139, 6, 1, P.earth.wood).rect(tx, 145, 6, 1, P.earth.wood)
        tools.poly([(86, 146), (89, 137), (92, 146)], P.aether.crystal).dot(88, 141, P.aether.glow)
        tools.rect(40, 143, 14, 3, P.stone.light).rect(52, 141, 4, 5, P.earth.leather)    # a hand tool
        tools.outline()
    else:
        tools.rect(26, 139, 6, 7, dim(P.earth.oak)).rect(26, 139, 6, 1, dim(P.earth.wood))
        tools.rect(27, 140, 4, 5, dim(P.stone.mid))                  # one empty spool
        tools.poly([(70, 146), (76, 136), (100, 136), (106, 146)], mix(P.stone.chalk, P.sky.night, 0.55))
        tools.line(80, 137, 78, 145, mix(P.stone.chalk, P.sky.night, 0.7))        # a sheet over the tools
        tools.outline(dim(P.ink.outline))
        dust = c.layer("bench-dust")
        for x in range(16, 116, 5):
            dust.dot(x, 146, dim(P.stone.pale, 0.8))

    if good:
        carrier = actor("maker_b", "60x92")
        put(c, carrier, 286, 178, "spool-carrier")
        # espresso set his eye on the far side of the face: move it to the visible (left) cheek,
        # pupil toward where he is looking
        eye = c.layer("spool-carrier_eye")
        ex, ey = min(eye.px)[0], min(eye.px)[1]
        eye.px = {(ex - 10, ey): P.ink.outline, (ex - 9, ey): P.stone.bone}
        # a basket of finished light-cloth at his feet
        basket = c.layer("cloth-basket")
        basket.rect(236, 164, 28, 12, P.earth.oak).rect(236, 164, 28, 1, P.earth.tan)
        for x in range(238, 264, 4):
            basket.rect(x, 165, 1, 11, darker(P.earth.oak, 0.8))
        basket.poly([(237, 164), (244, 156), (256, 158), (263, 164)], P.aether.light)
        basket.line(242, 160, 258, 161, P.aether.glow)
        basket.shade().outline()
    else:
        crate = c.layer("covered-crate")
        cc = dim(P.earth.wood)
        crate.rect(236, 160, 34, 16, cc)
        crate.rect(236, 167, 34, 1, dim(darker(P.earth.wood, 0.8)))
        crate.poly([(234, 162), (240, 154), (268, 154), (273, 162)], mix(P.stone.chalk, P.sky.night, 0.55))
        crate.shade().outline(dim(P.ink.outline))
    return c


def main(which):
    for mode in which:
        out = draw(mode).save(OUT / f"trouble-ai-gap-{mode}.svg")
        print(out)


if __name__ == "__main__":
    main(sys.argv[1:] or ["good", "bad"])
