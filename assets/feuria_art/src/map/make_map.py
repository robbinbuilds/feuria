#!/usr/bin/env python3
"""Feuria base map: one screen high, 1.25 screens wide (default 400x180 = 1.25 x the 320x180 map window).

Feuria (a Europe-like continent, never named or labelled as such) sits in the middle; the two powers
sit on opposite edges and run off the canvas: Ameron on the left (west), Qinara on the right (east).
Only permanent things are drawn: sea, coasts, land, terrazones, relief, rivers, roads, landmarks.
Everything that changes (ships, banners, states, seasons) goes on later layers.

Run:  feuria_art/.venv/bin/python feuria_art/src/map/make_map.py [--w 400 --h 180] [--details]
      Neutral by default: only sea, coasts, land and terrazone borders. --details adds the old draft's
      fields, woods, mountains, rivers, road and landmarks (kept for reference; elements will be
      generated separately and placed using the anchors in feuria-map.json).
Out:  feuria_art/out/map/feuria-map.svg   (layered, whole-pixel SVG)
      feuria_art/out/map/feuria-map.json  (anchor points of places, for placing elements later)
All shapes are authored on a 400x180 grid and scaled, so a different size keeps the layout.
"""
import json
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, darker, lighter, mix  # noqa: E402

args = sys.argv[1:]
W = int(args[args.index("--w") + 1]) if "--w" in args else 400
H = int(args[args.index("--h") + 1]) if "--h" in args else 180
DETAILS = "--details" in args     # off by default: the base map stays neutral (land, sea, coasts, borders)
SX, SY = W / 400, H / 180
S = lambda pts: [(x * SX, y * SY) for x, y in pts]
OUT = ROOT / "feuria_art" / "out" / "map"


def noise(x, y, seed=0):
    n = (x * 374761393 + y * 668265263 + seed * 982451653) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 0xFFFF


def vnoise(x, y, scale, seed=0):
    """Smooth value noise (0..1): organic blobs instead of blocky squares."""
    gx, gy = x / scale, y / scale
    x0, y0 = int(gx), int(gy)
    fx, fy = gx - x0, gy - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    n = lambda i, j: noise(x0 + i, y0 + j, seed)
    top = n(0, 0) * (1 - fx) + n(1, 0) * fx
    bot = n(0, 1) * (1 - fx) + n(1, 1) * fx
    return top * (1 - fy) + bot * fy


def poly_mask(pts):
    tmp = Canvas(W, H).layer("tmp")
    tmp.poly(S(pts), "#000000")
    return set(tmp.px)


def roughen(mask, seed, passes=2):
    """Natural coastline: nibble and grow boundary pixels with deterministic noise."""
    for p in range(passes):
        edge = [(x, y) for (x, y) in mask
                if any((x + dx, y + dy) not in mask for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        out = [(x + dx, y + dy) for (x, y) in edge for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
               if (x + dx, y + dy) not in mask]
        for q in edge:
            if noise(*q, seed + p) < 0.22:
                mask.discard(q)
        for q in out:
            if noise(*q, seed + 7 + p) < 0.18 and 0 <= q[0] < W and 0 <= q[1] < H:
                mask.add(q)
    return mask


# ---------------------------------------------------------------- shapes (authored on 400x180)
AMERON = [(0, 0), (46, 0), (56, 10), (50, 24), (60, 38), (54, 52), (64, 66), (58, 80), (66, 94),
          (56, 108), (48, 120), (58, 132), (52, 146), (40, 158), (32, 172), (26, 180), (0, 180)]
AMERON_ISLES = [[(70, 28), (76, 24), (80, 30), (74, 34)], [(72, 140), (80, 136), (84, 144), (76, 148)]]
QINARA = [(400, 0), (356, 0), (348, 12), (354, 28), (342, 42), (350, 58), (340, 74), (348, 92),
          (340, 106), (350, 120), (358, 136), (350, 150), (360, 166), (366, 180), (400, 180)]
QINARA_ISLES = [[(330, 128), (336, 124), (340, 132), (334, 136)], [(326, 30), (332, 26), (334, 34)]]

MAINLAND = [  # Iberia SW, north round the Atlantic coast, east to the marches, back by the south seas
    (110, 124), (116, 112), (130, 110), (138, 102), (134, 92), (144, 84), (156, 80), (164, 72), (176, 66),
    (188, 62), (200, 62), (208, 58), (216, 58), (230, 56), (246, 54), (262, 52), (278, 50), (292, 48),
    (300, 56), (306, 70), (304, 86), (306, 100), (300, 112), (292, 118), (282, 120), (274, 118),
    (268, 124), (262, 132), (258, 140), (253, 148), (246, 151), (242, 144), (238, 134), (230, 124),
    (226, 122), (232, 130), (238, 138), (241, 143), (236, 144), (231, 140), (229, 149), (223, 146),
    (217, 136), (211, 126), (205, 116), (196, 112), (186, 114), (176, 116), (166, 120), (158, 126),
    (152, 136), (146, 146), (134, 150), (122, 150), (114, 144), (108, 134)]
NORTH_ARM = [(206, 50), (204, 40), (210, 28), (220, 18), (234, 12), (250, 12), (264, 18), (278, 24),
             (290, 32), (298, 44), (302, 58), (290, 52), (282, 46), (272, 42), (262, 44), (254, 48),
             (246, 46), (240, 38), (232, 34), (224, 38), (218, 46), (212, 52)]
NECK = [(203, 60), (205, 51), (210, 52), (210, 60)]                     # small peninsula pointing north
CARVE = {  # inner seas cut back out of the land
    "inner-south-sea": [(214, 108), (226, 111), (238, 123), (246, 135), (248, 144), (240, 142), (230, 132),
                        (222, 122), (216, 114)],
    "inner-east-sea": [(270, 98), (284, 93), (297, 98), (299, 107), (288, 111), (275, 108)],
    "inner-north-sea": [(213, 55), (224, 47), (236, 44), (247, 50), (259, 50), (272, 45), (285, 49),
                        (292, 54), (276, 54), (258, 56), (240, 57), (222, 58)],
}
WEST_ISLE = [(124, 56), (130, 48), (137, 52), (139, 62), (143, 72), (139, 82), (131, 85), (126, 77), (128, 66)]
FAR_ISLE = [(110, 62), (117, 57), (122, 63), (120, 72), (113, 73)]
SMALL_ISLES = [[(197, 118), (201, 116), (202, 126), (198, 128)],      # mid-sea isles
               [(222, 150), (230, 149), (229, 154), (222, 154)],
               [(246, 158), (258, 157), (257, 161), (247, 161)],
               [(96, 22), (106, 18), (112, 24), (102, 28)]]           # far north isle

# terrazone seeds (nearest seed, with a little noise, decides the region)
SEEDS = {"franiona": [(150, 96), (128, 128), (160, 108)],
         "hartmark": [(194, 82), (184, 72), (206, 76), (198, 98)],
         "lowmere": [(256, 76), (288, 76), (240, 22), (276, 32), (222, 132), (250, 130), (132, 66),
                     (116, 66), (104, 23), (206, 56)]}
ZONE_GROUND = {"franiona": (P.green.field_light, P.terrazone.franiona),   # fields and wind
               "hartmark": (P.green.leaf, P.green.forest),               # stables, forges, forests
               "lowmere": (P.green.greywood_light, P.green.field)}        # weavers, academy, marches

# relief, rivers, roads, places (authored on 400x180)
MOUNTAINS = {  # ranges: list of peak points
    "southern-wall": [(182, 104), (188, 101), (194, 103), (200, 100), (206, 102), (212, 99), (218, 103)],
    "west-ridge": [(146, 118), (152, 116), (158, 117)],
    "north-spine": [(214, 34), (222, 28), (230, 25), (238, 24), (244, 28)],
    "east-arc": [(262, 84), (266, 78), (272, 74), (278, 76)],
    "ameron-heights": [(14, 40), (22, 34), (30, 44), (12, 96), (20, 104), (16, 140)],
    "qinara-terraces": [(376, 46), (384, 40), (390, 52), (372, 110), (382, 118), (388, 104)],
}
RIVERS = {
    "long-river": [(196, 88), (210, 92), (226, 96), (242, 98), (256, 100), (266, 103)],
    "west-river": [(170, 86), (162, 92), (154, 96), (146, 92), (141, 88)],
    "hart-river": [(192, 74), (196, 80), (196, 88)],
}
GREYWOOD = [(206, 72), (214, 68), (222, 70), (226, 78), (222, 88), (212, 90), (206, 84)]
PLACES = {  # name: (x, y, kind)
    "hartmark-town": (196, 80, "town"), "franiona-town": (156, 98, "town"), "lowmere-town": (254, 74, "town"),
    "academy-of-lutes": (264, 66, "academy"), "greywood": (215, 79, "forest"),
    "harbour-west": (145, 83, "harbour"), "harbour-north": (232, 52, "harbour"), "harbour-south": (238, 126, "harbour"),
    "bridge": (226, 96, "bridge"), "marches-watch": (296, 66, "watch"),
    "stables": (186, 86, "stables"), "windmills": (138, 120, "windmills"),
    "ameron-port": (60, 66, "ameron"), "qinara-port": (342, 90, "qinara"),
}
ROAD = [(156, 98), (170, 92), (184, 86), (196, 80), (208, 92), (226, 96), (240, 86), (254, 74)]


def sc(p):
    return int(round(p[0] * SX)), int(round(p[1] * SY))


# ---------------------------------------------------------------- land masks
feuria = set()
for shape, seed in ((MAINLAND, 1), (NORTH_ARM, 2), (WEST_ISLE, 3), (FAR_ISLE, 4)):
    feuria |= roughen(poly_mask(shape), seed)
for i, shape in enumerate(CARVE.values()):
    feuria -= roughen(poly_mask(shape), 50 + i, 1)
feuria |= roughen(poly_mask(NECK), 9, 1)
for i, shape in enumerate(SMALL_ISLES):
    feuria |= roughen(poly_mask(shape), 20 + i, passes=1)
ameron = roughen(poly_mask(AMERON), 5, 3)
for i, shape in enumerate(AMERON_ISLES):
    ameron |= roughen(poly_mask(shape), 30 + i, 1)
qinara = roughen(poly_mask(QINARA), 6, 3)
for i, shape in enumerate(QINARA_ISLES):
    qinara |= roughen(poly_mask(shape), 40 + i, 1)
land = feuria | ameron | qinara

# distance from land, for the shallow-water bands
dist = {p: 0 for p in land}
q = deque(land)
while q:
    x, y = q.popleft()
    for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
        if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in dist:
            dist[(nx, ny)] = dist[(x, y)] + 1
            q.append((nx, ny))


def zone_of(x, y):
    best, bd = None, 1e9
    for z, seeds in SEEDS.items():
        for sx_, sy_ in seeds:
            d = ((x / SX - sx_) ** 2 + (y / SY - sy_) ** 2) ** 0.5 + vnoise(x, y, 7, {'franiona': 61, 'hartmark': 62, 'lowmere': 63}[z]) * 16
            if d < bd:
                best, bd = z, d
    return best


zones = {p: zone_of(*p) for p in feuria}

# ---------------------------------------------------------------- draw
c = Canvas(W, H)
sea = c.layer("sea")
for y in range(H):
    for x in range(W):
        d = dist.get((x, y), 99)
        if d == 0:
            continue
        col = P.water.deep if d > 9 else P.water.sea if d > 3 else P.water.shallow
        sea.dot(x, y, col)
waves = c.layer("sea-waves")
for y in (range(2, H - 2, 6) if DETAILS else []):
    for x in range((y * 7) % 11, W - 3, 13):
        if dist.get((x, y), 0) > 6 and dist.get((x + 2, y), 0) > 6 and noise(x, y, 3) < 0.55:
            waves.dot(x, y, P.water.sea).dot(x + 1, y - 1, P.water.sea).dot(x + 2, y, P.water.sea)
foam = c.layer("coast-foam")
for p, d in dist.items():
    if d == 1 and noise(*p, 4) < 0.7:
        foam.dot(*p, P.water.foam)

# the two powers: foreign ground, clearly not Feurian
am = c.layer("ameron-land")
for (x, y) in ameron:
    am.dot(x, y, P.earth.tan if vnoise(x, y, 9, 9) < 0.5 else P.earth.oak)
am.shade(0.9)
qi = c.layer("qinara-land")
for (x, y) in qinara:
    if DETAILS:
        band = (y // 5) % 2                                # terraced fields
        qi.dot(x, y, P.warm.terracotta if band else mix(P.warm.terracotta, P.earth.oak, 0.5))
    else:
        qi.dot(x, y, P.warm.terracotta if vnoise(x, y, 10, 31) < 0.5 else mix(P.warm.terracotta, P.earth.oak, 0.35))
qi.shade(0.9)

# Feuria, one layer per terrazone
for z, (g1, g2) in ZONE_GROUND.items():
    l = c.layer(f"feuria-{z}")
    for (x, y), zz in zones.items():
        if zz != z:
            continue
        if not DETAILS:                                    # neutral ground, same for every terrazone
            col = P.green.field_light if vnoise(x, y, 10, 30) < 0.55 else mix(P.green.field_light, P.green.field, 0.5)
        elif z == "franiona":                              # patchwork of fields
            col = g1 if ((x // 4) + (y // 3)) % 3 else g2
        elif z == "hartmark":                              # dense woods and clearings
            col = g2 if vnoise(x, y, 4, 11) < 0.58 else g1
        else:                                              # meadows, drier toward east and south
            col = g1 if vnoise(x, y, 7, 12) < 0.62 else g2
            if x / SX > 278 + vnoise(x, y, 6, 21) * 14 or y / SY > 114 + vnoise(x, y, 6, 22) * 14:
                col = P.earth.tan if vnoise(x, y, 6, 13) < 0.5 else P.green.field_light
            if y / SY < 42 + vnoise(x, y, 5, 23) * 8:      # northern pines
                col = P.green.forest if vnoise(x, y, 4, 14) < 0.55 else P.green.greywood
        l.dot(x, y, col)
    l.shade(0.92)

# borders between terrazones: dotted line where zones meet
border = c.layer("terrazone-borders")
for (x, y), z in zones.items():
    for nx, ny in ((x + 1, y), (x, y + 1)):
        if zones.get((nx, ny)) not in (None, z) and (x + y) % 2 == 0:
            border.dot(x, y, P.earth.dark)

# coast edge: a darker rim on the south and east side of every landmass (light from top-left)
rim = c.layer("coast-rim")
for (x, y) in land:
    if (x, y + 1) not in land or (x + 1, y) not in land:
        rim.dot(x, y, P.earth.dark if (x, y) in feuria else P.stone.dark)

# the Greywood: the oldest forest
if DETAILS:
    gw = c.layer("greywood")
    gmask = roughen(poly_mask(GREYWOOD), 15, 2) & feuria
    for (x, y) in gmask:
        gw.dot(x, y, P.green.forest_dark)
    for (x, y) in sorted(gmask):                               # old grey-green crowns, 2x2
        if x % 3 == 0 and (y + x // 3) % 3 == 0:
            gw.rect(x, y, 2, 2, P.green.greywood).dot(x, y, P.green.greywood_light)

# rivers
if DETAILS:
    rv = c.layer("rivers")
    for name, pts in RIVERS.items():
        pts = [sc(p) for p in pts]
        for a, b in zip(pts, pts[1:]):
            rv.line(*a, *b, P.water.shallow)

# the high road
if DETAILS:
    road = c.layer("high-road")
    pts = [sc(p) for p in ROAD]
    for a, b in zip(pts, pts[1:]):
        road.line(*a, *b, P.earth.parchment)


# mountains: little peaks with snow caps
def peak(l, x, y, big=False, base=P.stone.mid, snow=P.season.snow):
    hgt = 5 if big else 4
    for i in range(hgt):
        l.rect(x - i, y - hgt + 1 + i, 2 * i + 1, 1, base)
    l.dot(x, y - hgt + 1, snow).dot(x - 1, y - hgt + 2, snow).dot(x, y - hgt + 2, snow).dot(x + 1, y - hgt + 2, snow)
    for i in range(hgt):                                    # shaded right flank
        l.dot(x + i, y - hgt + 1 + i, darker(base))


mt = c.layer("mountains")
for name, peaks in (MOUNTAINS.items() if DETAILS else []):
    for i, p in enumerate(peaks):
        x, y = sc(p)
        if name.startswith("ameron"):
            peak(mt, x, y, i % 2 == 0, P.stone.dark, P.stone.chalk)
        elif name.startswith("qinara"):
            peak(mt, x, y, i % 2 == 0, P.warm.russet, P.qinara.ivory)
        else:
            peak(mt, x, y, i % 2 == 1)
if DETAILS:
    mt.outline(darker(P.stone.dark))


# landmarks (tiny, permanent)
def town(l, x, y, roof=P.terrazone.hartmark):
    l.rect(x - 2, y - 1, 5, 3, P.earth.parchment).rect(x - 3, y - 2, 7, 1, roof).rect(x - 2, y - 3, 5, 1, roof)
    l.dot(x - 1, y, P.warm.orb).dot(x + 1, y, P.warm.orb)               # lit windows


lm = c.layer("landmarks")
anchors = {}
for name, (ax, ay, kind) in PLACES.items():
    x, y = sc((ax, ay))
    anchors[name] = {"x": x, "y": y, "kind": kind}
    if not DETAILS:
        continue
    if kind == "town":
        roof = {"hartmark-town": P.terrazone.hartmark, "franiona-town": P.terrazone.franiona,
                "lowmere-town": P.terrazone.lowmere}[name]
        town(lm, x, y, roof)
    elif kind == "academy":
        lm.rect(x - 1, y - 5, 3, 7, P.stone.chalk).rect(x - 2, y - 6, 5, 1, P.terrazone.lowmere)
        lm.dot(x, y - 3, P.aether.glow)
    elif kind == "harbour":
        lm.rect(x - 2, y, 5, 1, P.earth.wood).rect(x - 1, y - 2, 3, 2, P.earth.parchment).dot(x, y - 3, P.terrazone.hartmark)
    elif kind == "bridge":
        lm.rect(x - 2, y - 1, 5, 1, P.stone.chalk).dot(x - 2, y, P.stone.chalk).dot(x + 2, y, P.stone.chalk)
    elif kind == "watch":
        lm.rect(x - 1, y - 4, 3, 5, P.stone.light).rect(x - 2, y - 5, 5, 1, P.stone.mid).dot(x, y - 6, P.ambio.flame)
    elif kind == "stables":
        lm.rect(x - 3, y - 1, 7, 3, P.earth.wood).rect(x - 3, y - 2, 7, 1, P.terrazone.hartmark)
    elif kind == "windmills":
        for dx in (-3, 3):
            lm.rect(x + dx, y - 2, 1, 3, P.earth.parchment).dot(x + dx - 1, y - 3, P.earth.oak).dot(x + dx + 1, y - 3, P.earth.oak)
    elif kind == "ameron":                       # angular indigo towers with gold tips
        for dx, hgt in ((-3, 6), (0, 9), (3, 5)):
            lm.rect(x + dx, y - hgt, 2, hgt, P.ameron.main).dot(x + dx, y - hgt - 1, P.ameron.gold)
    elif kind == "qinara":                       # stepped vermilion roofs over ivory walls
        lm.rect(x - 2, y - 2, 5, 3, P.qinara.ivory).rect(x - 3, y - 3, 7, 1, P.qinara.main)
        lm.rect(x - 1, y - 5, 3, 2, P.qinara.ivory).rect(x - 2, y - 6, 5, 1, P.qinara.main)
if DETAILS:
    lm.outline()
for name in ("greywood",):
    anchors[name]["note"] = "forest area, no icon"

# ---------------------------------------------------------------- save
OUT.mkdir(parents=True, exist_ok=True)
c.save(OUT / "feuria-map.svg")
meta = {"size": [W, H], "details": DETAILS,
        "places_note": "anchor points for elements generated separately (no icons drawn on the neutral map)", "note": "1 screen high, 1.25 screens wide (screen = 320x180 map window)",
        "west_power": "ameron", "east_power": "qinara",
        "zones": {z: sum(1 for v in zones.values() if v == z) for z in SEEDS},
        "places": anchors}
(OUT / "feuria-map.json").write_text(json.dumps(meta, indent=1))
print(OUT / "feuria-map.svg", meta["zones"])
