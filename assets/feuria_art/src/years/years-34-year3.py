#!/usr/bin/env python3
"""Feuria years, unit "years-34": year-3.svg (320x180 full scene card).

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/years/years-34-year3.py
Brief (List F): The eastern marches at dawn. A burnt farmhouse, a thin line of Feurian watchmen on a
ridge, and behind them a much larger, better equipped column in Ameron's colour, waiting to be asked.

Method: setting drawn back to front with pixl; the foreground watchman (and an Ameron officer, if
espresso made one) come from espresso via pixel_scene.py --fit contain --chibi, placed feet-first.
Small watchmen and the column are drawn in code so they stay crisp at 8-14 px.
Composition: ruin left, watchman left-of-centre looking right; his gaze leads over the thin
Feurian line on the near ridge to the dense indigo column on the far field. Sun low at the left.
"""
import importlib.util
import random
from pathlib import Path

_spec = importlib.util.spec_from_file_location("y34", Path(__file__).with_name("years-34-common.py"))
y34 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(y34)
Canvas, P, darker, lighter, mix, OUTLINE = y34.Canvas, y34.P, y34.darker, y34.lighter, y34.mix, y34.OUTLINE
W, H = y34.W, y34.H

rng = random.Random(34)
c = Canvas(W, H)

# --- sky: dawn, violet above to gold at the horizon ------------------------------------------
sky = c.layer("sky")
rose, amber, glow = P.sky.autumn_rose, P.sky.autumn_amber, P.warm.orb_glow
y34.bands(sky, 0,
          [P.sky.dusk, mix(P.sky.dusk, rose, 0.5), rose, mix(rose, amber, 0.5), amber, mix(amber, glow, 0.45)],
          [16, 14, 16, 16, 18, 24])

sun = c.layer("sun")
sun.ellipse(116, 92, 12, 12, mix(glow, amber, 0.25)).ellipse(116, 92, 9, 9, glow)

clouds = c.layer("clouds")
for (x, y, w) in [(120, 22, 70), (150, 25, 40), (10, 36, 50), (205, 44, 80), (240, 47, 50), (95, 58, 46), (260, 66, 44)]:
    lit = mix(rose, glow, 0.35) if y > 30 else mix(P.sky.dusk, rose, 0.8)
    clouds.rect(x, y, w, 2, darker(lit, 0.92)).rect(x + 4, y - 1, w - 12, 1, lit)
    clouds.rect(x + 6, y + 2, w - 16, 1, mix(lit, P.sky.dusk, 0.35))

# --- far mountains in dawn haze ----------------------------------------------------------------
far = c.layer("far-mountains")
far.poly([(0, 96), (20, 90), (44, 93), (90, 86), (120, 90), (150, 84), (176, 89), (214, 82), (250, 88),
          (282, 84), (320, 90), (320, 104), (0, 104)], mix(P.sky.mountain_far, rose, 0.35))
far2 = c.layer("far-mountains-near")
far2.poly([(0, 99), (36, 96), (70, 99), (110, 95), (160, 98), (200, 94), (240, 97), (290, 93), (320, 96),
           (320, 106), (0, 106)], mix(P.sky.mountain_far_dark, rose, 0.25))

# --- far field: where Ameron's column waits -------------------------------------------------------
field = c.layer("far-field")
plain = mix(P.green.greywood_light, rose, 0.3)
field.poly([(0, 102), (320, 100), (320, 180), (0, 180)], plain)
field.rect(0, 101, 320, 1, mix(plain, glow, 0.35))
for x in range(0, 320, 23):                    # furrow lines catching the low light
    field.rect(x + rng.randint(0, 8), 110 + rng.randint(0, 12), rng.randint(6, 14), 1, darker(plain, 0.9))

trees = c.layer("far-trees")                    # hedgerow and copses on the far field
tcol = mix(P.green.forest, P.sky.dusk, 0.35)
for (tx, ty, n) in [(4, 106, 5), (40, 104, 3), (98, 107, 6), (134, 103, 2)]:
    for k in range(n):
        r = 3 + (k * 7) % 3
        trees.ellipse(tx + k * 5 + r, ty - r + 2, r, r + 1, tcol)
    trees.rect(tx, ty + 1, n * 5 + 6, 1, darker(tcol, 0.85))
trees.shade(0.85)

# camp of tall angular tents behind the column
camp = c.layer("ameron-camp")
for tx in (190, 236, 282):
    camp.poly([(tx, 102), (tx + 9, 91), (tx + 18, 102)], P.ameron.light)       # lit left half
    camp.poly([(tx + 9, 91), (tx + 18, 102), (tx + 9, 102)], P.ameron.main)     # shaded right half
    camp.rect(tx + 8, 97, 2, 5, P.ameron.dark).rect(tx, 101, 19, 1, P.ameron.gold)
    camp.line(tx + 9, 91, tx + 9, 87, P.earth.darkest).rect(tx + 10, 87, 3, 2, P.ameron.gold)
camp.outline(P.ameron.dark)


# --- Ameron's column: three tight ranks, steel and gold, banners -----------------------------------
SOLDIER = [".hh.",
           "hHhh",
           ".ss.",
           "cgcc",
           "cGcc",
           "cccc",
           "c..c",
           "d..d"]
col_cols = {"h": P.stone.pale, "H": P.stone.bone, "s": P.skin.mid, "c": P.ameron.main,
            "g": P.ameron.gold, "G": P.stone.chalk, "d": P.ameron.dark}
column = c.layer("ameron-column")
spears = c.layer("ameron-spears")
flags = c.layer("ameron-banners")
for rank, (fy, x0, x1) in enumerate([(104, 158, 314), (108, 152, 316), (112, 146, 318)]):
    for i, x in enumerate(range(x0 + (rank % 2) * 3, x1, 6)):
        top = fy - 8
        spears.line(x + 3, top - 7, x + 3, top + 4, P.stone.light).dot(x + 3, top - 8, P.ameron.gold)
        column.grid(SOLDIER, x, top, col_cols)
for bx in (190, 258, 300):                  # standards: indigo with a gold star
    flags.line(bx, 79, bx, 102, P.earth.darkest)
    flags.rect(bx + 1, 80, 9, 7, P.ameron.main).rect(bx + 1, 86, 9, 1, P.ameron.dark)
    flags.dot(bx + 5, 81, P.ameron.gold).dot(bx + 5, 85, P.ameron.gold).rect(bx + 3, 83, 5, 1, P.ameron.gold)
    flags.rect(bx + 4, 82, 3, 3, P.ameron.gold).dot(bx, 78, P.ameron.gold)
flags.outline(P.ameron.dark)

# --- near ridge: the thin Feurian line --------------------------------------------------------------
near = c.layer("near-ridge")
rcol = mix(P.green.forest_dark, P.sky.dusk, 0.3)
crest = [(0, 138), (40, 136), (90, 134), (130, 132), (170, 131), (210, 132), (250, 130), (290, 131), (320, 129)]
near.poly(crest + [(320, 180), (0, 180)], rcol)
rim = c.layer("near-ridge-rim")                 # dawn light along the crest
for (xa, ya), (xb, yb) in zip(crest, crest[1:]):
    rim.line(xa, ya, xb, yb, mix(rcol, amber, 0.45))

WATCH = ["...h...",
         "..hhh..",
         ".hhhhh.",
         "..sSs..",
         "..sss..",
         ".cbbbc.",
         "ccbbbcc",
         "ccbbbcc",
         "ccbbbcc",
         "ccbBbcc",
         "ccbbbcc",
         ".ccccc.",
         "..l.l..",
         "..l.l..",
         "..l.l..",
         ".dd.dd."]
w_cols = {"h": P.stone.light, "s": P.skin.warm, "S": P.skin.light, "c": P.terrazone.lowmere,
          "b": P.earth.leather, "B": P.earth.brown, "l": P.earth.dark, "d": P.earth.darkest}
watch = c.layer("feurian-watchmen")
wspears = c.layer("feurian-spears")
fbanner = c.layer("feuria-banner")


def crest_y(x):
    for (xa, ya), (xb, yb) in zip(crest, crest[1:]):
        if xa <= x <= xb:
            return round(ya + (yb - ya) * (x - xa) / (xb - xa))
    return crest[-1][1]


for wx in (206, 244, 282, 308):                 # a thin line: four watchmen, wide gaps
    fy = crest_y(wx + 3) + 1
    top = fy - len(WATCH)
    wspears.line(wx + 7, top - 6, wx + 7, fy - 3, P.earth.wood).dot(wx + 7, top - 7, P.stone.pale)
    watch.grid(WATCH, wx, top, w_cols)
# their one standard: Feuria's three banners on one mast
mx = 230
mtop = crest_y(mx) - 30
fbanner.line(mx, mtop, mx, crest_y(mx), P.earth.wood).dot(mx, mtop - 1, P.warm.orb)
for k, col in enumerate((P.terrazone.hartmark, P.terrazone.franiona, P.terrazone.lowmere)):
    fbanner.rect(mx + 1, mtop + 1 + k * 4, 7, 4, col)
fbanner.rect(mx + 1, mtop + 13, 3, 1, P.terrazone.lowmere).rect(mx + 5, mtop + 13, 3, 1, P.terrazone.lowmere)
watch.shade(0.85).outline()
wspears.outline()
fbanner.outline()

# --- foreground ground with frost and the road ---------------------------------------------------------
ground = c.layer("ground")
gcol = mix(P.green.moss, P.earth.dark, 0.3)
gpts = [(0, 146), (60, 147), (120, 150), (180, 146), (240, 143), (320, 140)]
ground.poly(gpts + [(320, 180), (0, 180)], gcol)
ground.dither(0, 166, 320, 14, darker(gcol, 0.85), 0.35)
frost = c.layer("frost")
fcol = mix(gcol, P.season.snow_shade, 0.55)
for (xa, ya), (xb, yb) in zip(gpts, gpts[1:]):
    frost.line(xa, ya, xb, yb, fcol)
for _ in range(90):
    fx, fy = rng.randint(0, 319), rng.randint(150, 178)
    frost.dot(fx, fy, fcol)
    if rng.random() < 0.4:
        frost.dot(fx + 1, fy, mix(fcol, P.season.snow, 0.5))

road = c.layer("road")
rd = mix(P.earth.tan, P.sky.autumn_rose, 0.15)
road.poly([(150, 180), (214, 180), (206, 168), (200, 156), (204, 146), (214, 138), (226, 130), (232, 126),
           (228, 126), (216, 132), (198, 142), (188, 152), (180, 166)], rd)
road.dither(160, 164, 50, 16, darker(rd, 0.86), 0.25)
road.shade(0.88)

# --- the burnt farmhouse ------------------------------------------------------------------------------
GROUND_Y = 150
smoke = c.layer("smoke")
for i, (sx, sy, rx, ry) in enumerate([(64, 104, 6, 5), (68, 93, 7, 5), (74, 82, 8, 5), (83, 71, 9, 5),
                                      (95, 61, 10, 4), (109, 53, 11, 4), (124, 47, 12, 3)]):
    base = mix(P.stone.pale, rose, 0.25 + i * 0.07)
    smoke.ellipse(sx, sy, rx, ry + 2, darker(base, 0.9)).ellipse(sx - 1, sy - 1, rx - 2, ry, base)

chimney = c.layer("farmhouse-chimney")
chimney.rect(20, 76, 9, GROUND_Y - 76, P.stone.mid)
for yy in range(78, GROUND_Y, 5):
    chimney.rect(20, yy, 9, 1, P.stone.dark)
    chimney.dot(24 if (yy // 5) % 2 else 21, yy + 2, P.stone.dark)
chimney.rect(19, 74, 11, 3, P.stone.dark).rect(20, 77, 9, 8, P.stone.black)
chimney.shade().outline()

walls = c.layer("farmhouse-walls")
wall = P.stone.mid
walls.poly([(14, 112), (30, 108), (44, 114), (54, 106), (66, 113), (80, 110), (92, 115), (102, 112),
            (102, GROUND_Y), (14, GROUND_Y)], wall)
for yy in range(114, GROUND_Y, 6):              # stone courses
    for xx in range(14 + (yy // 6 % 2) * 5, 102, 10):
        walls.rect(xx, yy, 1, 5, darker(wall, 0.85))
    walls.rect(14, yy, 88, 1, darker(wall, 0.85))
walls.shade()
soot = c.layer("farmhouse-soot")                # scorch marks climbing from the openings
soot.poly([(14, 112), (30, 108), (44, 114), (54, 106), (66, 113), (80, 110), (92, 115), (102, 112),
           (102, 120), (88, 122), (70, 118), (52, 121), (36, 117), (14, 121)], P.stone.black)
soot.dither(14, 120, 88, 5, P.stone.black, 0.4)
for ox, ow in ((30, 8), (60, 10), (84, 8)):    # flame-licked soot above each opening
    for k in range(ow):
        soot.rect(ox + k, 122 + (3 if k % 3 == 1 else 0) + (k % 2), 1, 5, darker(P.stone.dark, 0.85))
holes = c.layer("farmhouse-openings")
holes.rect(30, 126, 8, 9, P.earth.darkest).rect(84, 126, 8, 9, P.earth.darkest)
holes.rect(60, 128, 10, GROUND_Y - 128, P.earth.darkest)
holes.rect(30, 126, 8, 1, OUTLINE).rect(84, 126, 8, 1, OUTLINE).rect(60, 128, 10, 1, OUTLINE)
embers = c.layer("embers")
for (ex, ey) in [(32, 133), (35, 134), (86, 133), (62, 146), (66, 145), (68, 147), (89, 134)]:
    embers.dot(ex, ey, P.warm.ember_hot)
embers.dot(63, 147, P.warm.ember).dot(65, 147, P.ambio.flame_core)

beams = c.layer("farmhouse-charred-beams")
ch = P.earth.darkest
for (x0, y0, x1, y1) in [(16, 112, 16, 98), (44, 114, 44, 92), (72, 112, 72, 96), (100, 112, 100, 102),
                         (16, 98, 40, 84), (40, 84, 58, 92), (44, 92, 66, 80), (72, 96, 86, 88),
                         (58, 92, 52, 100)]:
    beams.line(x0, y0, x1, y1, ch).line(x0 + 1, y0, x1 + 1, y1, darker(P.earth.rust, 0.8))
beams.outline()

rubble = c.layer("farmhouse-rubble")
for (rx, ry, rw) in [(8, 147, 10), (40, 148, 8), (96, 147, 14), (104, 149, 6), (52, 149, 6)]:
    rubble.ellipse(rx + rw / 2, ry + 2, rw / 2, 2.5, P.stone.dark)
rubble.shade().outline()

fence = c.layer("broken-fence")
for fx, fy in ((252, 152), (274, 154), (296, 156)):
    fence.rect(fx, fy, 2, 13, P.earth.wood).rect(fx, fy, 1, 13, P.earth.oak).rect(fx, fy, 2, 1, P.earth.darkest)
fence.rect(252, 157, 24, 2, P.earth.wood).rect(252, 157, 24, 1, P.earth.oak)
fence.line(276, 158, 294, 167, P.earth.wood).line(276, 159, 294, 168, darker(P.earth.wood))   # broken rail
fence.outline()
crow = c.layer("crow")
crow.grid([".kk..",
           "kkkkb",
           ".kkk.",
           "..k.."], 273, 150, {"k": P.stone.black, "b": P.warm.orb_deep})

tufts = c.layer("foreground-grass")                 # dark frosted tufts framing the bottom corners
for tx in list(range(0, 70, 5)) + list(range(232, 320, 6)):
    th = rng.randint(4, 9)
    base = 180 - rng.randint(0, 3)
    for k in range(-2, 3):
        tufts.line(tx + k * 2, base, tx + k * 2 + (k > 0) - (k < 0), base - th + abs(k) * 2,
                   darker(P.green.moss, 0.75))
    tufts.dot(tx, base - th, mix(P.green.moss, P.season.snow_shade, 0.5))

# --- actors -----------------------------------------------------------------------------------------
officer = y34.actor("ameron-soldier", "32x48", flip=False)
y34.put(c, officer, 262, 146, "ameron-officer")
watchman = y34.actor("watchman", "64x96")
y34.put(c, watchman, 150, 177, "watchman")

out = c.save(y34.OUT / "year-3.svg")
print(out)
