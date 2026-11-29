#!/usr/bin/env python3
"""Feuria crises, unit "crisis-roots": the two Roots crisis cards (320x180 full scenes).

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/crises/crisis-roots.py
Writes feuria_art/out/crises/crisis-roots-low.svg and crisis-roots-high.svg

Method (see feuria_art/examples/example_scene.py): the setting is drawn in code with pixl, back to
front, one layer per meaning; figures and props come from espresso (work/.../esp/*.svg) through
pixel_scene.py --fit contain (--chibi for people) and are placed with anchor="feet".
Both cards share one street-level viewpoint (horizon ~y 70, ground plane below). Light: top-left.
Values are built for a one-ink print: pale sky/road/water against dark ground, forest and figures.
"""
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix, OUTLINE  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "crises" / "crisis-roots"
ESP = WORK / "esp"
OUT = ROOT / "feuria_art" / "out" / "crises"
W, H = 320, 180


def actor(name, size, chibi=True, flip=False):
    """espresso SVG -> Feuria pixel sprite sized for the scene (cached in WORK/px)."""
    dst = WORK / "px" / f"{name}.svg"
    if not (ESP / f"{name}.svg").exists():
        print(f"  (missing espresso {name}, skipped)")
        return None
    args = [PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(ESP / f"{name}.svg"), str(dst),
            "--size", size, "--fit", "contain", "--name", name]
    if chibi:
        args.append("--chibi")
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL)
    s = sprite(dst)
    return s.flipped() if flip else s


def actor_from(src, name, size, flip=False):
    """Same as actor() but from an existing espresso figure (sprites/batch10/body)."""
    dst = WORK / "px" / f"{name}.svg"
    subprocess.run([PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst), "--size", size,
                    "--fit", "contain", "--chibi", "--name", name], check=True, stdout=subprocess.DEVNULL)
    s = sprite(dst)
    return s.flipped() if flip else s


def _reoutline(parts):
    """Drop outline pixels that no longer touch the figure, add outline around any new pixels."""
    body = {q for k, v in parts.items() if k != "outline" for q in v}
    keep = {}
    for (x, y), col in parts.get("outline", {}).items():
        if any((x + dx, y + dy) in body for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            keep[(x, y)] = col
    for (x, y) in body:
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n not in body:
                keep[n] = OUTLINE
    parts["outline"] = {q: col for q, col in keep.items() if q not in body}
    return parts


def keeper_stop_gesture(spr):
    """Edit the espresso keeper: the staff moves to the back hand and the front arm is raised,
    palm out, in a plain 'stop' gesture (the brief's raised hand). Layers stay named by part."""
    pt = spr.parts
    staff_k, grip_k, hand_k = "wooden staff", "hand gripping staff", "hand"   # espresso part names
    sleeve = "#44573a"; sleeve_d = "#35432d"; skin = "#f5c29f"; skin_d = "#e9b28c"
    wood = "#8c6a45"; wood_d = "#6d5235"
    out = {k: v for k, v in pt.items() if k not in (staff_k, grip_k, hand_k)}
    staff = {}
    for y in range(24, 102):                                  # staff now held in the back hand
        staff[(33, y)] = wood; staff[(34, y)] = wood_d
    for x in range(32, 36):
        staff[(x, 23)] = wood_d
    out[staff_k] = staff
    out[hand_k] = pt[hand_k]
    arm = {}
    for i in range(0, 14):                                    # forearm from shoulder up and forward
        x0, y0 = 55 + i * 10 // 13, 40 - i
        for d in range(4):
            arm[(x0 + d, y0)] = sleeve if d < 3 else sleeve_d
    for x in range(64, 70):                                   # cuff
        arm[(x, 27)] = sleeve_d
    out["raised sleeve"] = arm
    palm = {}
    rows = ["s.s.s.",                                         # open palm facing out, fingers up
            "s.s.s.",
            "sssss.",
            "ssssss",
            "sssss.",
            "ssss..",
            "ssss.."]
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch == "s":
                palm[(64 + i, 20 + j)] = skin if (i < 3 or j < 3) else skin_d
    out["raised hand"] = palm
    spr.parts = _reoutline(out)
    return spr


CLOAK_PARTS = ("cloak panel", "cloak shoulder", "hood", "hood lining", "sleeve", "sleeve cuff", "raised sleeve")


def recolor(spr, parts, mapping):
    """Recolour some parts of a sprite (keeps layers); used to lift a figure off a same-value ground."""
    for k in parts:
        if k in spr.parts:
            spr.parts[k] = {q: mapping.get(col, col) for q, col in spr.parts[k].items()}
    return spr


def put(c, spr, x, y, prefix):
    if spr is not None:
        c.place(spr, x, y, prefix=prefix, anchor="feet")


# ------------------------------------------------------------------------------------------------
# shared drawing helpers
# ------------------------------------------------------------------------------------------------
def sky(c, top, low, bands=4, y1=80):
    l = c.layer("sky")
    for i in range(bands):
        y0 = i * y1 // bands
        l.rect(0, y0, W, y1 - y0, mix(top, low, i / (bands - 1)))
    return l


def ridge(l, y_at, y_bot, col):
    """Fill from a ridge line y_at(x) down to y_bot."""
    for x in range(W):
        l.rect(x, int(y_at(x)), 1, y_bot - int(y_at(x)), col)
    return l


def stump(l, x, yb, w, h, bark, cut):
    l.rect(x, yb - h, w, h, bark)
    l.rect(x - 1, yb - 1, w + 2, 1, bark)            # root flare
    l.rect(x, yb - h, w, 1, cut)                      # pale cut face
    if w > 3:
        l.rect(x + 1, yb - h - 1, w - 2, 1, cut)
    return l


def bare_tree(l, x, yb, h, col, rnd):
    l.rect(x, yb - h, 2, h, col)
    for _ in range(3):
        y = yb - h + rnd.randint(1, h // 2)
        d = rnd.choice((-1, 1))
        n = rnd.randint(3, 6)
        for i in range(n):
            l.dot(x + (1 if d > 0 else 0) + d * (i + 1), y - i // 2, col)
    return l


def canopy(l, cx, cy, r, tones, rnd, blobs=9):
    """Round leafy crown from clustered ellipses: dark base, mid body, lit top-left clumps."""
    dark, mid, lit = tones
    l.ellipse(cx, cy, r, r * 0.85, dark)
    for _ in range(blobs):
        a, b = rnd.uniform(-0.6, 0.5) * r, rnd.uniform(-0.6, 0.35) * r
        l.ellipse(cx + a, cy + b, r * 0.45, r * 0.38, mid)
    for _ in range(blobs // 2):
        a, b = rnd.uniform(-0.7, 0.0) * r, rnd.uniform(-0.75, -0.2) * r
        l.ellipse(cx + a, cy + b, r * 0.28, r * 0.22, lit)
    return l


# ------------------------------------------------------------------------------------------------
# crisis-roots-low: the land is exhausted
# ------------------------------------------------------------------------------------------------
def fern(l, x, y, L):
    """Arching fern: fronds rise from (x, y) and droop at the tips, small leaflets along each."""
    import math
    for a in (-70, -45, -22, 0, 22, 45, 70):
        r = math.radians(a)
        col = P.green.leaf if a <= 0 else P.green.forest
        n = int(L * (1 - abs(a) / 160))
        for k in range(n):
            t = k / max(n - 1, 1)
            px = x + math.sin(r) * n * t * 1.1
            py = y - math.cos(r) * n * t + 0.9 * n * t * t * (0.4 + abs(a) / 90)
            l.dot(int(px), int(py), col)
            if k % 3 == 1 and 0.15 < t < 0.85:
                l.dot(int(px) - 1, int(py), col).dot(int(px) + 1, int(py), col)
    return l


def roots_low():
    rnd = random.Random(7)
    c = Canvas(W, H)
    # overcast, washed-out sky (pale: the lightest value of the card)
    sky(c, P.sky.winter, P.sky.winter_light, bands=4, y1=80)
    clouds = c.layer("clouds")
    for cx, cy, rx in ((60, 20, 36), (96, 15, 22), (214, 26, 42), (262, 17, 26), (304, 32, 22)):
        clouds.ellipse(cx, cy, rx, rx * 0.26, P.stone.chalk)
        clouds.rect(cx - rx + 6, int(cy + rx * 0.2), 2 * rx - 12, 1, darker(P.stone.chalk, 0.9))
    # far hills, stripped bare, a few dead trees on the skyline
    far = c.layer("far-hills")
    far.ellipse(40, 72, 90, 22, P.sky.mountain_far)
    far.ellipse(170, 74, 80, 16, P.sky.mountain_far)
    far.ellipse(290, 68, 80, 22, P.sky.mountain_far)
    far.rect(0, 72, W, 20, P.sky.mountain_far)
    far.shade()
    skyline = c.layer("skyline-dead-trees")
    for x, yb, h in ((22, 52, 10), (58, 51, 8), (268, 48, 11), (300, 49, 9)):
        bare_tree(skyline, x, yb, h, P.sky.mountain_far_dark, rnd)
    base = c.layer("ground-base")                       # fills every gap under the slopes and bank
    base.rect(0, 84, W, 60, P.green.greywood)
    # valley slopes: two hills meeting in a V where the road leaves the valley
    left = c.layer("slope-left")
    left.poly([(0, 66), (40, 64), (90, 72), (150, 84), (176, 92), (0, 112)], P.green.greywood)
    left.poly([(0, 80), (60, 78), (120, 88), (150, 96), (0, 112)], mix(P.green.greywood, P.earth.tan, 0.35))
    left.shade()
    right = c.layer("slope-right")
    right.poly([(150, 92), (200, 80), (250, 66), (300, 60), (320, 60), (320, 112), (150, 112)], P.green.greywood)
    right.shade()
    # tired fields: yellowed patchwork with cracks on the right slope
    fields = c.layer("tired-fields")
    fields.poly([(170, 100), (220, 84), (320, 74), (320, 100)], P.earth.tan)
    fields.poly([(188, 96), (236, 84), (282, 82), (270, 98)], P.earth.parchment)
    fields.poly([(272, 98), (284, 82), (320, 78), (320, 96)], P.earth.parchment)
    fields.poly([(170, 106), (236, 98), (320, 98), (320, 112), (180, 112)], P.earth.parchment_light)
    for y in range(100, 112, 3):
        fields.line(186, y + 2, 320, y - 1, P.earth.tan)
    fields.shade()
    cracks = c.layer("field-cracks")
    for _ in range(12):
        x, y = rnd.randint(196, 314), rnd.randint(86, 108)
        cracks.line(x, y, x + rnd.randint(2, 5), y + rnd.choice((-1, 1)), P.earth.brown)
    # mine spoil heap and an open pit on the left ridge, grey run-off down the slope
    spoil = c.layer("mine-spoil")
    spoil.poly([(96, 84), (120, 68), (138, 66), (162, 82)], P.stone.mid)
    spoil.poly([(126, 68), (138, 66), (156, 78), (134, 76)], P.stone.light)
    spoil.rect(116, 75, 10, 8, P.stone.black)
    spoil.frame(115, 74, 12, 9, P.earth.wood)
    spoil.shade().outline(darker(P.stone.dark))
    runoff = c.layer("grey-runoff")
    for i, x in enumerate(range(124, 172, 2)):
        runoff.rect(x, 84 + i // 2 * 1 + i // 2, 3, 1, P.water.grey_stream)
    # stumps everywhere the forest used to be
    stumps_far = c.layer("stumps-far")
    for _ in range(40):
        x, y = rnd.randint(4, 300), rnd.randint(68, 106)
        if (x > 180 and y > 82) or (92 < x < 166 and y < 86) or (196 < x < 276 and y > 112):
            continue
        s = 1 + (y - 64) // 16
        stump(stumps_far, x, y, s + 1, s + 1, P.earth.brown, P.earth.tan)
    dead = c.layer("dead-trees")
    for x, yb, h in ((36, 76, 18), (128, 92, 12), (300, 66, 16)):
        bare_tree(dead, x, yb, h, P.earth.dark, rnd)
    # the road: leaves the frame on the left, climbs into the V of the valley
    road = c.layer("road")
    road.poly([(0, 106), (60, 104), (120, 100), (160, 95), (176, 92), (182, 93), (168, 100), (130, 108),
               (70, 116), (0, 124)], P.earth.tan)
    road.poly([(0, 106), (60, 104), (120, 100), (160, 95), (176, 92), (176, 94), (120, 102), (0, 109)],
              P.earth.parchment)
    road.shade()
    ruts = c.layer("road-ruts")
    ruts.line(0, 118, 120, 105, P.earth.oak).line(0, 114, 110, 103, P.earth.oak)
    # near bank: dark earth with big stumps, frames the stream (darkest band of the card)
    bank = c.layer("near-bank")
    bank.poly([(0, 126), (70, 116), (130, 108), (200, 110), (320, 108), (320, 140), (240, 136), (150, 138),
               (60, 136), (0, 140)], P.earth.darkest)
    bank.poly([(0, 132), (60, 130), (150, 132), (240, 130), (320, 134), (320, 140), (240, 136), (150, 138),
               (60, 136), (0, 140)], darker(P.earth.darkest, 0.8))
    for _ in range(26):
        x, y = rnd.randint(0, 318), rnd.randint(118, 128)
        bank.rect(x, y, rnd.randint(2, 5), 1, P.earth.dark)
    big = c.layer("stumps-near")
    for x, yb, w, h in ((12, 132, 10, 8), (150, 128, 12, 9), (296, 126, 8, 6), (96, 132, 7, 5)):
        stump(big, x, yb, w, h, P.earth.brown, P.earth.parchment)
        big.line(x + 2, yb - h + 2, x + 2, yb - 2, darker(P.earth.brown))
        big.line(x + w // 2 - 1, yb - h, x + w // 2 + 1, yb - h, P.earth.oak)    # tree rings
    big.shade().outline()
    # the grey stream in the foreground: flat bands, no living colour
    st = c.layer("grey-stream")
    st.poly([(0, 140), (60, 136), (150, 138), (240, 136), (320, 140), (320, 180), (0, 180)], P.water.grey_stream)
    st.poly([(0, 140), (60, 136), (150, 138), (240, 136), (320, 140), (320, 144), (0, 144)],
            P.stone.light)                                       # pale band reflecting the sky
    st.rect(0, 166, W, 14, darker(P.water.grey_stream, 0.88))
    ripples = c.layer("stream-ripples")
    for x, y, n in ((150, 150, 18), (218, 158, 14), (262, 148, 16), (40, 170, 20), (176, 174, 16),
                    (290, 168, 14), (8, 156, 10)):
        ripples.rect(x, y, n, 1, P.stone.chalk).rect(x + 3, y + 1, n - 6, 1, P.stone.mid)
    scum = c.layer("stream-scum")
    for x, y in ((232, 172), (300, 154)):
        scum.ellipse(x, y, 7, 1.5, P.earth.tan)
    rocks = c.layer("bank-rocks")
    rocks.ellipse(226, 152, 30, 8, P.stone.dark)
    rocks.ellipse(220, 149, 22, 5, P.stone.mid)
    rocks.ellipse(70, 160, 14, 4, P.stone.dark).ellipse(67, 158, 9, 2, P.stone.mid)
    rocks.shade().outline()
    # dead fish floating belly-up, in front of the forester's hand
    fish = c.layer("dead-fish")
    fish.grid([
        "......kkk...........",
        "...kkkbbbkkkkkk..kkk",
        "..kxbbbbbbbbbbbkkbbk",
        ".kbbbbbbbbbbbbbbbbbk",
        "kbwwwwwwwwwwwwkkkbbk",
        ".kkwwwwwwwwwkk..kkk.",
        "...kkkkkkkkk........",
    ], 260, 147, {"k": OUTLINE, "b": P.stone.light, "w": P.stone.bone, "x": P.stone.black})
    rip = c.layer("fish-ripple")
    rip.rect(256, 155, 30, 1, P.stone.chalk).rect(260, 157, 22, 1, P.stone.mid)
    # actors: family with handcart leaving on the road, forester kneeling at the water
    family = actor("family", "56x40")                   # an old man pulling the family handcart, facing left
    put(c, family, 70, 110, "father-cart")
    mother = actor("mother", "24x36")
    put(c, mother, 112, 106, "mother")
    child = actor_from(ROOT / "sprites/batch10/body/child.svg", "child", "18x24", flip=True)
    put(c, child, 128 if mother else 110, 104, "child")
    forester = actor("forester", "96x96")              # kneeling on the rock, hand over the dead water
    put(c, forester, 222, 152, "forester")
    return c


# ------------------------------------------------------------------------------------------------
# crisis-roots-high: an untouched reserve
# ------------------------------------------------------------------------------------------------
def roots_high():
    rnd = random.Random(11)
    c = Canvas(W, H)
    # a strip of bright sky on the right, the only open space
    sky(c, P.sky.spring, P.sky.spring_light, bands=4, y1=110)
    clouds = c.layer("clouds")
    clouds.ellipse(284, 24, 30, 7, P.sky.winter_light).ellipse(306, 44, 20, 4, P.sky.winter_light)
    hills = c.layer("far-hills")
    hills.ellipse(300, 104, 60, 16, P.sky.mountain_far)
    hills.shade()
    base = c.layer("ground-base")
    base.rect(0, 100, W, 80, P.green.moss)
    # open meadow and the built world the smith came from (right side)
    meadow = c.layer("meadow")
    meadow.poly([(200, 100), (320, 94), (320, 180), (200, 180)], P.green.field)
    meadow.poly([(240, 98), (320, 95), (320, 104), (250, 106)], P.green.field_light)
    village = c.layer("far-village")
    for x, w, h in ((262, 9, 6), (275, 13, 8), (292, 8, 5), (304, 11, 7)):
        village.rect(x, 98 - h, w, h, P.stone.chalk)
        village.poly([(x - 1, 98 - h), (x + w // 2, 98 - h - 5), (x + w + 1, 98 - h)], P.terrazone.hartmark)
    village.shade().outline(darker(P.green.leaf))
    # the forest wall: back crowns, trunks, front crowns (dark mass on the left two thirds)
    tones_back = (P.green.forest_dark, P.green.forest, P.green.leaf)
    tones_front = (darker(P.green.forest_dark, 0.85), P.green.forest_dark, P.green.forest)
    back = c.layer("forest-back")
    back.poly([(0, 0), (230, 0), (236, 40), (246, 80), (250, 128), (0, 128)], P.green.forest_dark)
    for cx, cy, r in ((10, 12, 30), (60, 4, 34), (118, 8, 32), (172, 12, 32), (216, 30, 26),
                      (240, 58, 18), (246, 84, 12)):
        canopy(back, cx, cy, r, tones_back, rnd, blobs=10)
    back.outline(OUTLINE)
    deep = c.layer("forest-depth")                      # far trunks in the gloom between the big ones
    for x in (8, 46, 92, 134, 176, 208, 232):
        deep.rect(x, 60, 4, 70, darker(P.green.greywood, 0.62))
    trunks = c.layer("forest-trunks")
    for x, w, top in ((20, 13, 46), (64, 16, 40), (112, 12, 48), (152, 15, 44), (196, 11, 56), (226, 8, 70)):
        trunks.rect(x, top, w, 132 - top, P.green.greywood)
        trunks.rect(x, top, 2, 132 - top, P.green.greywood_light)                 # lit left side
        trunks.rect(x + w - 3, top, 3, 132 - top, darker(P.green.greywood))        # shade right side
        for y in range(top + 8, 126, 9):
            trunks.line(x + 4, y, x + 5, y + 4, darker(P.green.greywood))
        trunks.poly([(x - 7, 134), (x, 118), (x + w, 118), (x + w + 7, 134)], P.green.greywood)
        trunks.line(x - 5, 133, x + 2, 122, darker(P.green.greywood))
        trunks.line(x + w + 5, 133, x + w - 2, 122, darker(P.green.greywood))
    trunks.outline(OUTLINE)
    front = c.layer("forest-front")
    for cx, cy, r in ((-6, 30, 34), (40, 34, 30), (92, 28, 34), (144, 36, 30), (192, 44, 26),
                      (222, 60, 18)):
        canopy(front, cx, cy, r, tones_front, rnd, blobs=8)
    front.keep_only(0, 0, W, 70)
    front.outline(OUTLINE)
    rays = c.layer("light-shafts")
    for x0 in (40, 126):
        for i in range(0, 46):
            for d in range(0, 6):
                if (i + d) % 3 == 0:
                    rays.dot(x0 + i // 2 + d, 72 + i, P.green.greywood_light)
    # the road: from the bottom-right corner, narrowing, ending flat against the trees
    road = c.layer("road")
    road.poly([(320, 180), (130, 180), (170, 150), (196, 132), (232, 130), (258, 136), (320, 160)],
              P.earth.tan)
    road.poly([(196, 132), (232, 130), (258, 136), (272, 142), (210, 140)], P.earth.parchment)
    road.shade()
    ruts = c.layer("road-ruts")
    ruts.line(168, 180, 206, 136, P.earth.oak).line(262, 180, 238, 136, P.earth.oak)
    # undergrowth at the forest's foot, spilling over the road's end
    under = c.layer("undergrowth")
    under.poly([(0, 116), (40, 112), (90, 116), (150, 110), (200, 114), (236, 118), (252, 124), (256, 134),
                (230, 132), (196, 134), (150, 150), (120, 180), (0, 180)], P.green.moss)
    for _ in range(70):
        x, y = rnd.randint(0, 250), rnd.randint(114, 178)
        if y > 134 + (250 - x) // 3 and x > 120:
            continue
        under.ellipse(x, y, rnd.randint(3, 7), 2.5, rnd.choice((P.green.leaf, P.green.forest, P.green.moss)))
    under.shade()
    ivy = c.layer("road-end-ivy")
    for _ in range(16):
        x, y = rnd.randint(194, 250), rnd.randint(126, 136)
        ivy.ellipse(x, y, 3, 2, rnd.choice((P.green.leaf, P.green.forest)))
    ivy.outline(P.green.forest_dark)
    ferns = c.layer("ferns")
    for x, y, L in ((12, 184, 40), (56, 186, 44), (100, 182, 30), (128, 172, 20), (26, 152, 22),
                    (70, 148, 18), (146, 148, 12)):
        fern(ferns, x, y, L)
        fern(ferns, x + 1, y, L - 2)
    ferns.outline(P.green.forest_dark)
    # barrier across the road's end: two posts and a timber boom with a painted open-hand plank
    bar = c.layer("barrier")
    for px in (164, 232):
        bar.rect(px, 110, 4, 28, P.earth.wood).rect(px, 110, 1, 28, P.earth.oak)
        bar.rect(px - 1, 108, 6, 3, P.earth.brown)
    bar.rect(158, 118, 84, 4, P.earth.oak).rect(158, 118, 84, 1, P.earth.parchment)
    bar.rect(172, 122, 16, 14, P.earth.wood)
    bar.line(174, 122, 172, 118, P.earth.dark).line(186, 122, 188, 118, P.earth.dark)
    bar.grid(["w.w.w",
              "w.w.w",
              "wwwww",
              "wwwww",
              ".www.",
              ".www."], 178, 126, {"w": P.stone.bone})
    bar.shade().outline()
    # actors: keeper at the barrier with a raised hand, smith turned back, cart of bricks behind him
    keeper = keeper_stop_gesture(actor("keeper", "84x104"))   # edit coordinates assume 84x104
    keeper = recolor(keeper, CLOAK_PARTS, {"#44573a": P.earth.oak, "#35432d": P.earth.wood,
                                           "#2f3d2a": P.earth.brown, "#242f20": P.earth.leather})
    smith = actor("smith", "72x84")                  # espresso drew him waist-up: a close foreground figure
    cart = actor("brickcart", "56x36", chibi=False)
    put(c, keeper, 204, 136, "keeper")
    # the barrier boom passes in front of the keeper: move the barrier layer above him
    c.layers.append(c.layers.pop(next(i for i, l in enumerate(c.layers) if l.name == "barrier")))
    put(c, cart, 252, 160, "brick-cart")
    put(c, smith, 290, 181, "smith")
    return c


if __name__ == "__main__":
    which = sys.argv[1:] or ["low", "high"]
    if "low" in which:
        print(roots_low().save(OUT / "crisis-roots-low.svg"))
    if "high" in which:
        print(roots_high().save(OUT / "crisis-roots-high.svg"))
