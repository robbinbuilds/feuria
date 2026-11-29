#!/usr/bin/env python3
"""Feuria years, unit "years-34": year-4.svg (320x180 full scene card).

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/years/years-34-year4.py
Brief (List F): The square of a Hartmark town, full of people. On the moot hall steps a speaker
points away from the other terrazones' banners. One banner of Hartmark flies alone, higher than the rest.

Method: setting drawn back to front with pixl (sky, half-timbered houses, moot hall, steps, square);
the speaker and two foreground townsfolk come from espresso via pixel_scene.py --fit contain --chibi,
placed feet-first (the speaker stands behind a draped lectern). The crowd is drawn in code, seen
from behind, in depth rows (each person outlined so the mass stays readable).
Composition: Franiona's and Lowmere's banners hang limp on low poles at the left; the speaker
points right, toward Hartmark's banner streaming alone from the hall's turret, highest in the frame.
"""
import importlib.util
import random
from pathlib import Path

_spec = importlib.util.spec_from_file_location("y34", Path(__file__).with_name("years-34-common.py"))
y34 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(y34)
Canvas, P, darker, lighter, mix, OUTLINE = y34.Canvas, y34.P, y34.darker, y34.lighter, y34.mix, y34.OUTLINE
Layer = y34.sys.modules["pixl"].Layer
W, H = y34.W, y34.H

rng = random.Random(4)
c = Canvas(W, H)
HM, HM_TRIM = P.terrazone.hartmark, P.terrazone.hartmark_trim

# --- sky: pale late-autumn afternoon -------------------------------------------------------------
sky = c.layer("sky")
y34.bands(sky, 0, [P.sky.winter, mix(P.sky.winter, P.sky.winter_light, 0.5), P.sky.winter_light],
          [22, 22, 76])
clouds = c.layer("clouds")
for (x, y, w) in [(14, 12, 54), (24, 9, 30), (226, 18, 70), (240, 15, 38), (110, 30, 40)]:
    clouds.rect(x, y, w, 3, P.stone.bone).rect(x + 3, y + 3, w - 6, 1, P.season.snow_shade)

# --- houses around the square --------------------------------------------------------------------
GROUND = 120


def house(name, x, w, top, roof, wall, seed):
    r = random.Random(seed)
    roofh = w // 2 + 2
    L = c.layer(name)
    L.rect(x, top, w, GROUND - top, wall)
    beam = P.earth.dark
    L.rect(x, top, w, 1, beam).rect(x, top + (GROUND - top) // 2, w, 2, beam)
    for bx in range(x, x + w, 7):                           # half-timber posts and braces
        L.rect(bx, top, 1, GROUND - top, beam)
    for bx in range(x, x + w - 7, 14):
        L.line(bx, top + (GROUND - top) // 2 - 1, bx + 6, top + 1, beam)
    for wy in (top + 5, top + (GROUND - top) // 2 + 6):    # windows
        for wx in range(x + 2, x + w - 4, 7):
            if r.random() < 0.75 and wy + 6 < GROUND - 4:
                L.rect(wx + 1, wy, 4, 5, P.stone.dark).rect(wx + 1, wy, 4, 1, OUTLINE)
                L.dot(wx + 2, wy + 1, P.water.foam)
    L.rect(x + w // 2 - 2, GROUND - 9, 5, 9, P.earth.darkest)          # door
    L.shade(0.9)
    R = c.layer(name + "-roof")
    R.poly([(x - 2, top + 1), (x + w // 2, top - roofh), (x + w + 2, top + 1)], roof)
    for (px_, py_), col in list(R.px.items()):              # tile courses, inside the roof only
        if (py_ - top) % 3 == 0 and py_ > top - roofh + 3:
            R.px[(px_, py_)] = darker(roof, 0.85)
    R.poly([(x + w // 2, top - roofh), (x + w + 2, top + 1), (x + w // 2 + 1, top + 1)], darker(roof, 0.88))
    R.outline()
    L.outline()


house("house-left-back", 30, 30, 52, P.warm.russet, P.earth.parchment, 1)
house("house-left-a", -6, 30, 62, HM, P.earth.parchment_light, 2)
house("house-left-b", 56, 28, 70, P.earth.rust, P.earth.tan, 3)
house("house-right-back", 252, 30, 50, P.earth.rust, P.earth.parchment, 4)
house("house-right-a", 230, 28, 66, P.warm.russet, P.earth.tan, 5)
house("house-right-b", 288, 34, 58, HM, P.earth.parchment_light, 6)

# --- the other terrazones' banners: low poles, hanging limp, left of the hall ---------------------------
others = c.layer("banners-franiona-lowmere")
for px_, cloth, trim, emblem in ((70, P.terrazone.franiona, P.terrazone.franiona_trim, "sheaf"),
                                 (86, P.terrazone.lowmere, P.terrazone.lowmere_trim, "shuttle")):
    others.rect(px_, 40, 2, GROUND - 40, P.earth.wood).rect(px_, 40, 1, GROUND - 40, P.earth.oak)
    others.dot(px_, 38, P.warm.orb_deep).dot(px_ + 1, 38, P.warm.orb_deep).rect(px_ - 5, 42, 12, 1, P.earth.dark)
    y34.banner(others, px_ - 4, 43, 10, 17, cloth)
    if emblem == "sheaf":                       # wheat sheaf
        for k in (-2, 0, 2):
            others.line(px_ + 1 + k // 2, 52, px_ + 1 + k, 48, trim).dot(px_ + 1 + k, 47, P.warm.orb)
        others.rect(px_ - 1, 51, 5, 1, P.earth.brown).line(px_ + 1, 52, px_ + 1, 56, trim)
    else:                                       # loom shuttle
        others.rect(px_ - 1, 50, 5, 2, trim).dot(px_ - 2, 51, trim).dot(px_ + 4, 50, trim)
        others.rect(px_, 51, 3, 1, darker(cloth, 0.8))
others.shade(0.88).outline()

# --- the moot hall -------------------------------------------------------------------------------------
roof = c.layer("moot-hall-roof")
roof.poly([(90, 37), (108, 13), (212, 13), (230, 37)], HM)
for (px_, py_), col in list(roof.px.items()):
    if py_ % 3 == 1 and py_ > 14:
        roof.px[(px_, py_)] = darker(HM, 0.82)
roof.poly([(90, 37), (108, 13), (112, 13), (95, 37)], lighter(HM, 1.06))
roof.poly([(212, 13), (230, 37), (224, 37), (208, 13)], darker(HM, 0.8))
roof.rect(108, 12, 104, 1, darker(HM, 0.7))
roof.outline()

turret = c.layer("moot-hall-turret")            # small turret, right of centre, carrying the high pole
turret.rect(190, 4, 12, 14, P.earth.parchment).frame(190, 4, 12, 14, P.earth.dark)
turret.rect(195, 8, 2, 5, P.stone.dark)
turret.poly([(188, 5), (196, -6), (204, 5)], darker(HM, 0.9))
turret.shade(0.9).outline()

hm_banner = c.layer("banner-hartmark")          # streaming in the wind, alone and highest
hm_banner.rect(196, 0, 1, 7, P.earth.darkest)
hm_banner.poly([(197, 1), (222, 2), (218, 6), (223, 10), (197, 10)], HM)
hm_banner.rect(197, 1, 24, 1, HM_TRIM).rect(197, 9, 22, 1, darker(HM, 0.8))
hm_banner.grid([".gg..",
                "gggg.",
                ".gggg",
                "..g.g",
                "..g.."], 203, 3, {"g": HM_TRIM})
hm_banner.outline()

upper = c.layer("moot-hall-upper")
upper.rect(92, 37, 136, 26, P.earth.parchment_light)
beam = P.earth.dark
upper.rect(92, 37, 136, 2, beam).rect(92, 61, 136, 2, beam)
for bx in range(92, 229, 10):
    upper.rect(bx, 37, 2, 26, beam)
for bx in range(92, 222, 20):
    upper.line(bx + 2, 60, bx + 10, 39, beam).line(bx + 10, 39, bx + 18, 60, beam)
for wx in (104, 134, 176, 206):                 # leaded windows
    upper.rect(wx, 44, 10, 11, P.stone.dark).frame(wx - 1, 43, 12, 13, beam)
    upper.rect(wx + 4, 44, 1, 11, beam).rect(wx, 49, 10, 1, beam).dot(wx + 1, 45, P.water.foam)
upper.shade(0.9).outline()

base = c.layer("moot-hall-arcade")
stone = P.stone.chalk
base.rect(96, 63, 128, 42, stone)
for yy in range(66, 105, 5):
    base.rect(96, yy, 128, 1, darker(stone, 0.88))
for ax in (100, 146, 192):                      # three arches, dark inside
    aw = 28
    base.rect(ax, 74, aw, 31, P.earth.darkest)
    base.ellipse(ax + aw / 2, 75, aw / 2, 7, P.earth.darkest)
    base.rect(ax - 1, 73, 1, 32, darker(stone, 0.75))
base.shade(0.88).outline()

steps = c.layer("moot-hall-steps")
for k, (sx, sw) in enumerate([(108, 104), (102, 116), (96, 128), (90, 140), (84, 152)]):
    sy = 103 + k * 4
    steps.rect(sx, sy, sw, 4, P.stone.pale).rect(sx, sy, sw, 1, P.stone.bone)
    steps.rect(sx, sy + 3, sw, 1, P.stone.mid)
steps.outline()

square = c.layer("square-cobbles")
square.rect(0, GROUND, W, H - GROUND, P.stone.mid)
for yy in range(GROUND + 2, H, 4):
    for xx in range((yy // 4 % 2) * 3, W, 6):
        square.rect(xx, yy, 5, 1, P.stone.light)

# --- the speaker behind a draped lectern ------------------------------------------------------------------
speaker = y34.actor("speaker", "48x72")
y34.put(c, speaker, 150, 104, "speaker")
lect = c.layer("lectern")
lect.rect(134, 90, 28, 13, P.earth.wood).rect(134, 90, 28, 2, P.earth.oak)
lect.rect(138, 92, 20, 10, HM).rect(138, 92, 20, 1, HM_TRIM).rect(138, 101, 20, 1, HM_TRIM)
lect.grid([".gg..",
           "gggg.",
           ".gggg",
           "..g.g"], 146, 95, {"g": HM_TRIM})
lect.shade(0.9).outline()

# --- the crowd, seen from behind, back rows first -------------------------------------------------------------
CLOTH = [P.earth.leather, P.earth.brown, P.green.forest, HM, P.stone.mid, P.terrazone.lowmere,
         P.earth.wood, P.warm.russet, P.green.moss, P.earth.rust, darker(HM, 0.85), P.stone.dark]
HAIR = [P.earth.darkest, P.earth.brown, P.warm.terracotta, P.stone.pale, P.earth.tan, P.earth.leather,
        P.earth.dark]
ROWS = [  # shoulder-top y, head radius, shoulder width, spacing, body height
    (114, 2, 5, 5, 10),
    (119, 2, 6, 6, 10),
    (125, 3, 8, 7, 12),
    (132, 3, 9, 9, 14),
    (141, 4, 12, 11, 16),
    (152, 5, 15, 14, 20),
    (166, 6, 19, 18, 18),
]


def person(L, cx, st, hr, sw, bh, r):
    t = Layer(c, "tmp")
    cloth = r.choice(CLOTH)
    t.rect(cx - sw // 2, st + 1, sw, bh, cloth).rect(cx - sw // 2 + 1, st, sw - 2, 1, cloth)
    hood = r.random() < 0.25
    head = cloth if hood else r.choice(HAIR)
    t.ellipse(cx, st - hr + 1, hr, hr + 0.5, head)
    if not hood and r.random() < 0.25:                         # cap
        t.rect(cx - hr, st - 2 * hr, 2 * hr + 1, max(1, hr // 2), darker(r.choice(CLOTH), 0.85))
    if not hood:                                                # ears / neck
        t.dot(cx - hr, st - hr + 1, P.skin.warm).dot(cx + hr, st - hr + 1, P.skin.warm)
    roll = r.random()
    if roll < 0.15:                                             # raised fist
        ax = cx + (sw // 2 - 1) * r.choice((-1, 1))
        t.rect(ax, st - bh // 2 - hr, max(1, hr // 2), bh // 2 + hr + 1, cloth)
        t.rect(ax - hr // 2, st - bh // 2 - hr - max(1, hr // 2) - 1, max(2, hr), max(2, hr), P.skin.mid)
    elif roll < 0.23:                                           # small Hartmark pennant
        ax = cx + sw // 2 - 1
        top = st - bh - 2 * hr
        t.rect(ax, top, 1, bh + 2 * hr, P.earth.wood)
        t.poly([(ax + 1, top), (ax + 3 + 2 * hr, top + hr + 1), (ax + 1, top + 2 * hr + 2)], HM)
    t.shade(0.85).outline()
    for p, col in t.px.items():
        L.px[p] = col


for i, (st, hr, sw, sp, bh) in enumerate(ROWS):
    L = c.layer(f"crowd-row-{i + 1}")
    r = random.Random(100 + i)
    x = -r.randint(0, sp)
    while x < W + sp:
        if not (i < 2 and 92 <= x <= 228):     # keep the hall steps clear
            person(L, x, st + r.randint(-1, 1), hr, sw, bh, r)
        x += sp + r.randint(-1, 2)

# --- foreground townsfolk ----------------------------------------------------------------------------------------
old = y34.actor("oldman", "72x100")
y34.put(c, old, 40, 182, "townsman-pennant")
young = y34.actor("protester", "72x100", flip=True)
y34.put(c, young, 282, 182, "townswoman-fist")

out = c.save(y34.OUT / "year-4.svg")
print(out)
