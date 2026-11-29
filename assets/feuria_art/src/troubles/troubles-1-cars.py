#!/usr/bin/env python3
"""Feuria troubles, unit "troubles-1": trouble-cars-good / trouble-cars-bad (320x180 full scenes).

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/troubles/troubles-1-cars.py [good] [bad]
Writes feuria_art/out/troubles/trouble-cars-good.svg and trouble-cars-bad.svg

The trouble: Hartmark's stables are emptying, because the Hollows never tire and cost almost nothing.
Both cards share one viewpoint: a Hartmark stable yard on an autumn afternoon, the cook-house on the
left, the long red-brown stable block across the back, the yard, then the road along the bottom edge.
  good: a working yard. Two of five stalls in use (a drake looks out of one), a drake being groomed,
        the breeder showing a child how, hay and a full trough, smoke from the kitchen chimney.
  bad:  the same yard abandoned. Stall doors hanging open, weeds, a plain board on a post (for sale),
        cold chimney, shutters closed, and a Hollow walking past on the road.
Method: setting drawn in code with pixl (back to front); figures from espresso through
pixel_scene.py --fit contain --chibi, placed with anchor="feet". Light: top-left.
"""
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix, OUTLINE  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "troubles" / "troubles-1"
ESP = WORK / "esp"
OUT = ROOT / "feuria_art" / "out" / "troubles"
W, H = 320, 180


def actor(name, size, chibi=True, flip=False):
    """espresso SVG -> Feuria pixel sprite sized for the scene (cached in WORK/px)."""
    src = ESP / f"{name}.svg"
    dst = WORK / "px" / f"cars-{name}-{size}.svg"
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        args = [PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst),
                "--size", size, "--fit", "contain", "--name", name]
        if chibi:
            args.append("--chibi")
        subprocess.run(args, check=True, stdout=subprocess.DEVNULL)
    s = sprite(dst)
    return s.flipped() if flip else s


def put(c, spr, x, y, prefix):
    """Place a figure (feet on the ground line) and lift its face details (eye, nose) on top, so the
    two-pixel eye is never hidden under the hair or face layers."""
    c.place(spr, x, y, prefix=prefix, anchor="feet")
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


GROUND = 132          # foot of the stable wall / back of the yard
ROAD = 163            # top edge of the road
STALLS = [112, 154, 196, 238, 280]   # stall door x (each 28 wide)
SW, SY0, SY1 = 28, 92, 132           # stall door width, top, bottom


def draw(mode):
    good = mode == "good"
    rnd = random.Random(7)
    c = Canvas(W, H)

    # ---- sky: cool autumn afternoon, warm haze at the horizon ------------------------------------
    sky = c.layer("sky")
    bands(sky, 0, 0, W, 84, [P.sky.spring, mix(P.sky.spring, P.sky.spring_light, 0.5), P.sky.spring_light,
                             mix(P.sky.spring_light, P.sky.winter_light, 0.6),
                             mix(P.sky.winter_light, P.sky.autumn_amber, 0.18)])
    clouds = c.layer("clouds")
    for x, y, n in ((16, 14, 40), (30, 11, 18), (206, 20, 54), (224, 17, 24), (122, 8, 30)):
        clouds.rect(x, y, n, 3, P.sky.winter_light).rect(x + 4, y + 3, n - 8, 1, P.sky.winter)
        clouds.rect(x + 6, y - 2, n // 2, 2, P.sky.winter_light)

    # ---- far: the dark woods of Hartmark on rolling hills ---------------------------------------
    far = c.layer("far-hills")
    far.poly([(0, 62), (40, 52), (90, 58), (150, 46), (210, 54), (270, 44), (320, 52), (320, 100), (0, 100)],
             mix(P.sky.mountain_far, P.green.forest, 0.35))
    woods = c.layer("dark-woods")
    woods.poly([(0, 74), (60, 66), (130, 72), (200, 64), (260, 70), (320, 62), (320, 134), (0, 134)],
               P.green.forest_dark)
    for x in range(-2, 322, 7):                       # pine tips along the wood's edge
        base = 74 - int(4 * ((x * 37) % 11) / 11) - (4 if 120 < x < 230 else 0)
        h = 8 + (x * 13) % 7
        woods.poly([(x - 3, base + 2), (x + 0.5, base - h), (x + 4, base + 2)], P.green.forest_dark)
    woods.dither(0, 76, 320, 10, P.green.forest, 0.18)

    # ---- autumn trees behind the buildings (same in both cards) --------------------------------
    trees = c.layer("autumn-trees")
    for cx, cy, r in ((24, 52, 16), (44, 46, 14), (296, 34, 18), (276, 40, 13), (316, 44, 12)):
        trees.ellipse(cx, cy, r, r - 3, P.season.leaf_orange)
    for cx, cy, r in ((30, 58, 9), (300, 42, 10), (282, 46, 7)):
        trees.ellipse(cx, cy, r, r - 2, P.season.leaf_brown)
    for (x, y), col in list(trees.px.items()):         # leaf texture, only inside the crowns
        if col == P.season.leaf_orange and (x * 3 + y * 5) % 11 == 0:
            trees.px[(x, y)] = P.season.leaf_brown
    for cx, cy in ((22, 44), (40, 38), (290, 26), (306, 34)):
        trees.rect(cx, cy, 4, 2, P.ambio.spark)
    trees.outline(darker(P.season.leaf_brown, 0.6))

    # ---- the cook-house on the left (timber-framed, Hartmark red roof) --------------------------
    house = c.layer("cook-house")
    plaster = P.earth.parchment
    house.rect(6, 70, 86, GROUND - 70, plaster)
    beam = P.earth.dark
    for x in (6, 34, 62, 90):
        house.rect(x, 70, 2, GROUND - 70, beam)
    house.rect(6, 70, 86, 2, beam).rect(6, 100, 86, 2, beam)
    for x0 in (8, 36, 64):                            # diagonal braces
        house.line(x0, 72, x0 + 25, 99, beam).line(x0 + 1, 72, x0 + 26, 99, beam)
    house.shade(0.9)
    roof = c.layer("cook-house-roof")
    rcol = darker(P.terrazone.hartmark, 0.85)
    roof.poly([(0, 72), (49, 34), (98, 72)], rcol)
    for (x, y) in list(roof.px):                      # shingle rows, inside the roof only
        if y % 5 == 0 and y > 38:
            roof.px[(x, y)] = darker(rcol, 0.85)
    roof.shade().outline()
    chim = c.layer("chimney")
    chim.rect(66, 36, 10, 26, P.stone.mid).rect(65, 34, 12, 3, P.stone.light)
    for y in range(40, 62, 4):
        chim.rect(67 + (y // 4) % 2 * 4, y, 3, 1, P.stone.dark)
    chim.shade().outline()
    hwin = c.layer("cook-house-window")
    if good:
        hwin.rect(46, 78, 14, 14, P.warm.orb).rect(52, 78, 2, 14, P.earth.dark).rect(46, 84, 14, 2, P.earth.dark)
        hwin.rect(47, 79, 4, 4, P.warm.orb_glow)
    else:                                             # shutters closed, a plank nailed across
        hwin.rect(46, 78, 14, 14, P.earth.wood).rect(52, 78, 2, 14, darker(P.earth.wood))
        for y in (81, 85, 89):
            hwin.rect(46, y, 14, 1, darker(P.earth.wood, 0.85))
        hwin.line(43, 90, 62, 80, P.earth.oak).line(43, 91, 62, 81, darker(P.earth.oak))
    hwin.outline()
    hdoor = c.layer("cook-house-door")
    hdoor.rect(14, 106, 14, GROUND - 106, P.earth.brown).rect(14, 105, 14, 1, P.earth.dark)
    hdoor.rect(25, 118, 2, 2, P.terrazone.hartmark_trim)
    hdoor.shade().outline()
    if good:
        step = c.layer("door-light")
        step.rect(14, 106, 4, GROUND - 106, P.warm.orb_deep)   # door ajar: warm light inside
    smoke = c.layer("chimney-smoke")
    if good:
        for i, (dx, dy, r) in enumerate(((1, -6, 4), (4, -13, 5), (9, -21, 6), (16, -28, 6), (25, -33, 5),
                                         (34, -36, 4))):
            col = P.stone.chalk if i < 3 else P.sky.winter
            smoke.ellipse(71 + dx, 34 + dy, r, r - 1, col)
            smoke.ellipse(71 + dx - 1, 34 + dy - 1, max(1, r - 2), max(1, r - 3), P.sky.winter_light)

    # ---- the long stable block across the back -------------------------------------------------
    st = c.layer("stable-wall")
    plank = P.terrazone.hartmark
    st.rect(100, 76, 220, GROUND - 76, plank)
    for x in range(100, 320, 6):                      # vertical boards
        st.rect(x, 76, 1, GROUND - 76, darker(plank, 0.86))
    st.rect(100, 76, 220, 3, darker(plank, 0.7))      # eaves shadow
    st.rect(100, GROUND - 4, 220, 4, P.stone.mid)     # stone plinth
    for x in range(100, 320, 9):
        st.rect(x, GROUND - 4, 1, 4, P.stone.dark)
    st.shade(0.9)
    sroof = c.layer("stable-roof")
    scol = P.earth.leather
    sroof.poly([(94, 78), (114, 52), (320, 52), (320, 78)], scol)
    for y in range(56, 78, 4):
        sroof.line(94 + (78 - y) * 20 // 26, y, 320, y, darker(scol, 0.85))
    if not good:                                       # missing shingles: a dark hole
        sroof.poly([(236, 60), (256, 58), (262, 66), (244, 70)], P.earth.darkest)
        sroof.rect(246, 62, 2, 6, P.earth.wood).rect(252, 61, 2, 6, P.earth.wood)   # bare rafters
    sroof.rect(114, 51, 206, 2, darker(scol, 0.7))
    sroof.shade().outline()
    loft = c.layer("hayloft")
    loft.poly([(186, 54), (203, 38), (220, 54)], darker(P.terrazone.hartmark, 0.85))
    loft.rect(190, 54, 26, 22, plank).rect(196, 58, 14, 18, P.earth.darkest if not good else P.earth.oak)
    if good:
        loft.rect(196, 68, 14, 8, P.earth.tan).dither(196, 66, 14, 3, P.earth.tan, 0.5)    # hay in the loft
    loft.rect(203, 42, 1, 12, P.earth.dark)
    loft.shade().outline()
    emblem = c.layer("drake-head-carving")             # Hartmark's carved drake head on the gable
    emblem.grid([
        "...gg....",
        "..gwwg...",
        ".gwwwwgg.",
        "gwwkwwwwg",
        ".gwwwwwwg",
        "..ggwwgg.",
        "....gwg..",
        "....gg...",
    ], 199, 28, {"g": P.terrazone.hartmark_trim, "w": P.earth.oak, "k": P.ink.outline})
    emblem.outline()

    # stall doors (Dutch doors: top and bottom halves)
    doors = c.layer("stall-doors")
    inside = c.layer("stall-dark")
    heads = c.layer("stall-drake")
    dcol = P.earth.wood
    open_top = {1, 4} if good else {0, 1, 2, 3, 4}
    for i, x in enumerate(STALLS):
        doors.frame(x - 2, SY0 - 2, SW + 4, SY1 - SY0 + 2, P.terrazone.hartmark_trim if good else P.earth.oak)
        top_h = 18
        if i in open_top:
            inside.rect(x, SY0, SW, top_h, P.earth.darkest)
            if good:
                inside.rect(x + 2, SY0 + 10, SW - 4, 8, P.earth.dark)     # straw glimpsed in the gloom
                inside.dither(x + 2, SY0 + 12, SW - 4, 6, P.earth.tan, 0.3)
            else:
                inside.rect(x + 3, SY0 + 2, SW - 6, 2, darker(P.earth.darkest, 0.8))
            # the opened top leaf, swung back against the wall
            if good or i not in (1, 3):
                doors.rect(x + SW + 2, SY0, 5, top_h, darker(dcol, 0.82))
            else:                                       # hanging by one hinge, skewed
                doors.poly([(x, SY0 + 2), (x + SW - 4, SY0 + 10), (x + SW - 6, SY0 + 24), (x - 2, SY0 + 16)],
                           darker(dcol, 0.85))
                doors.line(x + 2, SY0 + 6, x + SW - 6, SY0 + 13, darker(dcol, 0.7))
        else:
            doors.rect(x, SY0, SW, top_h, dcol)
            doors.line(x, SY0, x + SW - 1, SY0 + top_h - 1, darker(dcol, 0.85))
        # bottom leaf
        if good or i in (0, 2):
            doors.rect(x, SY0 + top_h, SW, SY1 - SY0 - top_h, dcol)
            for bx in range(x + 4, x + SW, 6):
                doors.rect(bx, SY0 + top_h, 1, SY1 - SY0 - top_h, darker(dcol, 0.88))
            doors.rect(x, SY0 + top_h, SW, 2, darker(dcol, 0.75))
            doors.rect(x + SW - 5, SY0 + top_h + 8, 3, 2, P.stone.dark)    # latch
        else:                                          # bottom leaf swung wide open onto the yard
            inside.rect(x, SY0 + top_h, SW, SY1 - SY0 - top_h, P.earth.darkest)
            doors.poly([(x - 10, SY0 + top_h + 2), (x, SY0 + top_h), (x, SY1), (x - 10, SY1 + 3)],
                       darker(dcol, 0.8))
    doors.shade(0.88)
    if good:
        # a drake's head looking out over the half door of stall 5
        x = STALLS[4]
        heads.grid([
            "..h........",
            ".hhh.......",
            "hgggg......",
            "gggggggg...",
            "gegggggggg.",
            "gggggggglgg",
            ".ggggggllll",
            "..gggg.lll.",
            "..gggg.....",
            ".ggggg.....",
            ".gggggg....",
        ], x + 6, SY0 + 7, {"g": P.green.moss, "h": P.earth.tan, "e": P.ink.outline, "l": P.green.leaf})
        heads.outline()

    # weeds / climbing growth on the stable (bad) and a few lean props
    lean = c.layer("stable-props")
    if good:
        # pitchfork and broom leaning on the wall, a lantern hook
        lean.line(144, 98, 148, GROUND, P.earth.oak).line(142, 96, 146, 96, P.stone.light)
        lean.line(142, 94, 142, 96, P.stone.light).line(144, 94, 144, 96, P.stone.light).line(146, 94, 146, 96, P.stone.light)
        lean.line(186, 100, 189, GROUND - 4, P.earth.oak)
        lean.poly([(186, GROUND - 6), (193, GROUND - 6), (195, GROUND), (184, GROUND)], P.earth.tan)
        lean.outline()

    # ---- the yard -------------------------------------------------------------------------------
    yard = c.layer("yard")
    ycol = P.earth.oak
    yard.rect(0, GROUND, W, ROAD - GROUND, ycol)
    yard.rect(0, GROUND, W, 2, darker(ycol, 0.8))                   # shadow under the eaves
    yard.dither(0, GROUND + 2, W, 6, darker(ycol, 0.9), 0.35)
    for _ in range(60):                                              # pebbles and hoof-marks
        x, y = rnd.randrange(0, W), rnd.randrange(GROUND + 4, ROAD - 1)
        yard.rect(x, y, 2, 1, darker(ycol, 0.85))
    if good:
        straw = c.layer("straw")
        for _ in range(26):
            x, y = rnd.randrange(100, 300), rnd.randrange(GROUND + 3, ROAD - 4)
            straw.line(x, y, x + 3, y - 1, P.earth.parchment)
    road = c.layer("road")
    rcol2 = P.earth.brown
    road.rect(0, ROAD, W, H - ROAD, rcol2)
    road.rect(0, ROAD, W, 1, lighter(rcol2, 1.08))
    road.rect(0, 168, W, 1, darker(rcol2, 0.85)).rect(0, 176, W, 1, darker(rcol2, 0.85))   # cart ruts
    for _ in range(40):
        x, y = rnd.randrange(0, W), rnd.randrange(ROAD + 2, H)
        road.dot(x, y, darker(rcol2, 0.8))
    verge = c.layer("road-verge")
    for x in range(0, W, 3):
        hgt = 1 + (x * 7) % 3
        verge.rect(x, ROAD - hgt + 1, 1, hgt, P.green.leaf if good else P.green.moss)

    # trough by the stable wall (full in good, dry and split in bad)
    tr = c.layer("water-trough")
    tr.rect(104, 140, 30, 9, P.earth.brown).rect(106, 149, 3, 4, P.earth.dark).rect(129, 149, 3, 4, P.earth.dark)
    if good:
        tr.rect(106, 140, 26, 2, P.water.shallow).rect(108, 140, 6, 1, P.water.foam)
    else:
        tr.rect(106, 140, 26, 2, P.earth.darkest).line(118, 141, 121, 148, P.earth.darkest)
    tr.shade().outline()

    # hay bales (good) / a slumped rotten bale (bad)
    hay = c.layer("hay-bales")
    if good:
        for x, y in ((276, 140), (292, 140), (284, 130)):
            hay.rect(x, y, 15, 10, P.earth.tan).rect(x, y + 3, 15, 1, P.earth.leather)
            hay.rect(x, y + 7, 15, 1, P.earth.leather)
            hay.dither(x, y, 15, 10, P.earth.parchment, 0.15)
    else:
        hay.poly([(278, 150), (284, 141), (300, 142), (306, 150)], darker(P.earth.tan, 0.6))
        hay.dither(279, 143, 26, 7, P.green.moss, 0.3)
    hay.shade().outline()

    # fences either side of the open gate
    fence = c.layer("fence")
    fcol = P.earth.wood
    for (x0, x1) in ((0, 78), (276, 320)):
        for x in range(x0 + 2, x1, 12):
            if not good and x in (26,):
                fence.poly([(x, 148), (x + 2, 147), (x + 9, 160), (x + 7, 161)], fcol)   # a fallen post
                continue
            fence.rect(x, 146, 3, 16, fcol)
        fence.rect(x0, 149, x1 - x0, 2, fcol)
        if good or x0 > 0:
            fence.rect(x0, 155, x1 - x0, 2, fcol)
        else:
            fence.rect(x0, 155, 20, 2, fcol)
            fence.poly([(38, 155), (40, 155), (64, 160), (62, 161)], fcol)
    fence.shade().outline()
    gate = c.layer("gate-posts")
    gate.rect(84, 136, 4, 27, P.earth.brown).rect(268, 136, 4, 27, P.earth.brown)
    gate.rect(83, 134, 6, 2, P.terrazone.hartmark_trim).rect(267, 134, 6, 2, P.terrazone.hartmark_trim)
    gate.shade().outline()

    # ---- what changed: weeds and the sale board (bad) -------------------------------------------
    if not good:
        weeds = c.layer("weeds")
        rw = random.Random(3)
        for _ in range(46):                              # clumps of 3 blades fanning out
            x = rw.randrange(0, W)
            y = rw.choice([GROUND + 1, GROUND + 2, ROAD - 1, ROAD - 2, rw.randrange(GROUND + 2, ROAD)])
            h = rw.randrange(4, 10)
            col = rw.choice([P.green.leaf, P.green.moss, P.green.field])
            weeds.line(x, y, x, y - h, col)
            weeds.line(x - 1, y, x - 3, y - h + 3, col).line(x + 1, y, x + 3, y - h + 2, col)
            if rw.random() < 0.3:                         # a seed head
                weeds.dot(x, y - h - 1, P.earth.tan).dot(x - 1, y - h, P.earth.tan)
        for x, y in ((236, 132), (150, 132), (110, 132)):             # tufts up the wall and doors
            weeds.poly([(x, y), (x + 3, y - 12), (x + 6, y - 4), (x + 9, y - 10), (x + 11, y)], P.green.moss)
        weeds.outline(darker(P.green.forest_dark, 0.9))
        sign = c.layer("sale-board")
        sign.rect(166, 112, 3, 36, P.earth.brown)
        sign.rect(150, 106, 36, 20, P.earth.parchment)
        sign.rect(150, 106, 36, 2, P.earth.oak).rect(150, 124, 36, 2, P.earth.oak)
        # no words: a drake-head mark, an arrow to a gold orb (the stable for orbs)
        sign.grid([
            "..bb.....",
            ".bbbbb...",
            "bbkbbbbb.",
            ".bbbbbbbb",
            "..bbb....",
            "..bbbb...",
        ], 154, 111, {"b": P.terrazone.hartmark, "k": P.earth.parchment})
        sign.rect(165, 114, 7, 1, P.earth.dark).dot(171, 113, P.earth.dark).dot(171, 115, P.earth.dark)
        sign.ellipse(178, 115, 3.5, 3.5, P.warm.orb).dot(177, 113, P.warm.orb_glow)
        sign.shade(0.9).outline()
        nail = c.layer("sale-board-nails")
        nail.dot(152, 108, P.stone.dark).dot(183, 108, P.stone.dark)

    # ---- figures --------------------------------------------------------------------------------
    if good:
        drake = actor("ref_drake_ta", "116x92", chibi=False, flip=True)
        c.place(drake, 214, 160, prefix="drake", anchor="feet")
        child = actor("child", "52x70")
        put(c, child, 108, 162, "child")
        breeder = actor("breeder_a", "60x88")
        put(c, breeder, 140, 166, "breeder")
        # a short cast shadow under each figure (light from top-left)
        shadow = c.layer("figure-shadows")
        for x0, x1, y in ((100, 120, 162), (128, 154, 166), (176, 262, 160)):
            for x in range(x0, x1):
                if (x, y) not in shadow.px:
                    shadow.dot(x, y, darker(ycol, 0.8))
        # move shadows under the figures (layer order: insert before the actors)
        c.layers.remove(shadow)
        idx = next(i for i, l in enumerate(c.layers) if l.name.startswith("drake"))
        c.layers.insert(idx, shadow)
    else:
        hollow = actor("hollow_a", "60x96")
        put(c, hollow, 222, 178, "hollow")
        # Hollows are faceless: paint the eye / nose / mouth pixels over in the plain face-plate
        # metal (emptying them left holes that showed the red wall behind, reading as a red eye),
        # then close any remaining pinholes inside the silhouette.
        hl = [l for l in c.layers if l.name.startswith("hollow_")]
        face = c.layer("hollow_face")
        plate = "#a2a2a4"
        for part in ("eye", "nose", "mouth"):
            for l in [l for l in hl if l.name == f"hollow_{part}"]:
                for p in l.px:
                    face.px[p] = plate
                l.px = {}
        owned = {p: col for l in hl for p, col in l.px.items()}
        owned.update(face.px)
        hx0, hx1 = min(x for x, _ in owned), max(x for x, _ in owned)
        hy0 = min(y for _, y in owned)
        for y in range(hy0, hy0 + 24):                     # the head
            for x in range(hx0, hx1 + 1):
                if (x, y) in owned:
                    continue
                if all(any(q in owned for q in ((x + d * dx, y + d * dy) for d in (1, 2)))
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    up, dn = owned.get((x, y - 1)), owned.get((x, y + 1))
                    col = up if up and up == dn else owned.get((x - 1, y), "#7e7e7f")
                    face.px[(x, y)] = col
                    owned[(x, y)] = col
        shadow = c.layer("hollow-shadow")
        c.layers.remove(shadow)
        idx = next(i for i, l in enumerate(c.layers) if l.name.startswith("hollow"))
        c.layers.insert(idx, shadow)
        for x in range(206, 244):
            shadow.dot(x, 178, darker(rcol2, 0.75)).dot(x + 2, 179, darker(rcol2, 0.8))
    return c


def main(which):
    for mode in which:
        c = draw(mode)
        out = c.save(OUT / f"trouble-cars-{mode}.svg")
        print(out)


if __name__ == "__main__":
    main(sys.argv[1:] or ["good", "bad"])
