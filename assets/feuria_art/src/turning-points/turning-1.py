#!/usr/bin/env python3
"""turning-1: year 1 turning point "The offer for the stables" (brief List G).

Makes four 320x180 scene cards that share ONE viewpoint (the same Hartmark stable yard):
  tp1-scene  dusk: Corvin Vael beside an open chest of 500 orbs, breeders facing him, drakes in
             the stalls, a Hollow silent behind him
  tp1-bold   build Feurian Hollows: the stable turned workshop, drake carving still over the door,
             a first Feurian Hollow on the bench, breeders learning the craft
  tp1-s1     accept the offer: Ameron guild sign over the stable, the chest carried to the village,
             drakes led away down the road, a guild Hollow at the door
  tp1-s2     refuse: gates shut and barred, drakes in their stalls, Corvin's ship leaving
The three choice cards use the same overcast evening light and the same weight of figures, so none
looks like the hero's option.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/turning-points/turning-1.py
Figures: espresso drawings in feuria_art/work/turning-points/turning-1/esp/*.svg (tools/espresso.py,
see work/.../gen.sh), turned into chibi pixel sprites with tools/pixel_scene.py --fit contain --chibi.
Drakes reuse the espresso drake of feuria_art/work/things/things-a/drake_a.svg.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix, rgb  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "turning-points" / "turning-1"
ESP = WORK / "esp"
OUT = ROOT / "feuria_art" / "out" / "turning-points"
WORK.mkdir(parents=True, exist_ok=True)
INK = P.ink.outline
DRAKE_SRC = ROOT / "feuria_art" / "work" / "things" / "things-a" / "drake_a.svg"

# If espresso could not draw one of this unit's figures (server 502s), borrow a close match drawn
# for another turning-point unit (read only). Delete the fallback once esp/<name>.svg exists.
TP = ROOT / "feuria_art" / "work" / "turning-points"
FALLBACK = {
    "teacher": TP / "turning-4" / "esp" / "smith.svg",
    "learner": TP / "turning-4" / "esp" / "carpenter.svg",
    "porter": TP / "turning-3" / "esp" / "porter.svg",
    "handler": TP / "turning-4" / "esp" / "mason.svg",
    "breeder_a": TP / "turning-4" / "esp" / "reeve.svg",
    "breeder_b": TP / "turning-4" / "esp" / "townswoman.svg",
}

HANDLER_X = 216
GROUND = 120          # the stable stands on this line; the yard is in front of it
HORIZON = 78


# ---------------------------------------------------------------------------------------------
# actors
def actor(name, size, flip=False, chibi=True, src=None):
    """espresso SVG -> pixel sprite (cached in WORK). Returns None if the drawing is missing."""
    src = Path(src) if src else ESP / f"{name}.svg"
    if not src.exists() and name in FALLBACK and FALLBACK[name].exists():
        print("fallback", name, "<-", FALLBACK[name].relative_to(ROOT))
        src, name = FALLBACK[name], name + "-fb"
    if not src.exists():
        print("missing", src)
        return None
    dst = WORK / f"px-{name}-{size}.svg"
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        cmd = [PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst),
               "--size", size, "--fit", "contain", "--name", name]
        subprocess.run(cmd + (["--chibi"] if chibi else []), check=True, capture_output=True)
    s = sprite(dst)
    return s.flipped() if flip else s


def put(c, spr, x, y, prefix, shadow=True):
    """Place a figure by its feet, with a small cast shadow to the lower right (light is top-left)."""
    if spr is None:
        return
    if shadow:
        bx0, _, bx1, _ = spr.bbox()
        rx = max(3, (bx1 - bx0) // 3)
        c.layer(f"{prefix}-shadow").ellipse(x + rx // 3, y - 0.5, rx, max(1.2, rx / 6),
                                            darker(mix(P.earth.brown, P.earth.wood, .45), .68))
    c.place(spr, x, y, prefix=prefix, anchor="feet")


def recolor_parts(spr, words, tones):
    """Repaint parts whose name contains any of `words`: tones listed light -> dark."""
    if spr is None:
        return spr
    for k, pix in spr.parts.items():
        if not any(w in k for w in words):
            continue
        old = sorted(set(pix.values()), key=lambda h: sum(rgb(h)), reverse=True)
        m = {t: tones[min(i, len(tones) - 1)] for i, t in enumerate(old)}
        spr.parts[k] = {p: m[c] for p, c in pix.items()}
    return spr


def dim(spr, k=0.8, words=None):
    """Darken a sprite (figures standing in shadow / far away)."""
    if spr is None:
        return spr
    for key, pix in spr.parts.items():
        if words and not any(w in key for w in words):
            continue
        spr.parts[key] = {p: (c if c == INK else darker(c, k)) for p, c in pix.items()}
    return spr


# ---------------------------------------------------------------------------------------------
# light: one tint per card. The scene is at dusk; the three choices share one overcast evening.
class Light:
    def __init__(self, mood):
        self.mood = mood
        if mood == "dusk":
            self.tint, self.k = P.sky.dusk, 0.28
            self.sky = [mix(P.sky.night, P.sky.dusk, .45), P.sky.dusk, mix(P.sky.dusk, P.sky.autumn_rose, .5),
                        P.sky.autumn_rose, mix(P.sky.autumn_rose, P.sky.autumn_amber, .55)]
        else:
            self.tint, self.k = P.stone.mid, 0.16
            self.sky = [mix(P.stone.mid, P.sky.dusk, .3), mix(P.stone.light, P.sky.dusk, .22),
                        mix(P.sky.winter, P.stone.light, .45), mix(P.sky.winter, P.sky.autumn_rose, .25),
                        mix(P.sky.winter, P.sky.autumn_amber, .35)]

    def __call__(self, c, extra=0.0):
        return mix(c, self.tint, min(1, self.k + extra))


# ---------------------------------------------------------------------------------------------
# hand-drawn props
CARVING = [
    "...........hh..hh...",
    "..........hh..hh....",
    ".........ddddddd.s..",
    ".......dddddddddds..",
    ".....ddddddeddddddd.",
    "...ddddddddddddddds.",
    ".ddddddddddddddddd..",
    "dddddddddddddddddd..",
    "ttt.t.t...dddddddds.",
    "..........ddddddddd.",
    ".mmmmmmmmmdddddddd..",
    "..mmmmmmmdddddddds..",
    "...........ddddddd..",
    "............dddddd..",
]
STAR = ["...g...", ".g.g.g.", "..ggg..", "ggggggg", "..ggg..", ".g.g.g.", "...g..."]


def orb(layer, cx, cy, r=3):
    """One glass orb of warm light: dark warm rim, golden body, pale core, a white-hot highlight pixel."""
    rim = darker(P.warm.orb_deep, .62)
    layer.ellipse(cx, cy, r + 1, r + 1, rim)
    layer.ellipse(cx, cy, r, r, P.warm.orb_deep)
    layer.ellipse(cx - .5, cy - .5, r - .6, r - .6, P.warm.orb)
    layer.ellipse(cx - 1, cy - 1, max(1, r - 2), max(1, r - 2), P.warm.orb_glow)
    layer.dot(int(cx - r * .5), int(cy - r * .5), lighter(P.warm.orb_glow, 1.4))


def orb_chest(c, x, y, lit=True, ground=None):
    """Open chest heaped with distinct glowing orbs; (x, y) = bottom-left of the chest body."""
    W = 31
    if lit:                                     # soft light pool on the ground and a halo over the orbs
        g = ground or mix(P.earth.brown, P.earth.wood, .45)
        pool = c.layer("chest-glow")
        pool.ellipse(x + W // 2, y - 1, 28, 6, mix(g, P.warm.orb, .2))
        pool.ellipse(x + W // 2, y - 1, 21, 4, mix(g, P.warm.orb, .34))
        halo = c.layer("orb-glow-motes")           # a few motes of light rising off the orbs
        for mx, my, col in ((x + 6, y - 29, P.warm.orb_glow), (x + 15, y - 32, P.warm.orb), (x + 24, y - 30, P.warm.orb_glow),
                            (x + 11, y - 36, P.warm.orb_deep), (x + 20, y - 38, P.warm.orb_glow), (x + 2, y - 24, P.warm.orb),
                            (x + 30, y - 24, P.warm.orb), (x + 27, y - 35, P.warm.orb_deep)):
            halo.dot(mx, my, col)
    lid = c.layer("chest-lid")
    lid.poly([(x + 1, y - 13), (x + 4, y - 25), (x + W - 1, y - 25), (x + W - 2, y - 13)], P.earth.leather)
    lid.rect(x + 4, y - 24, W - 5, 2, P.ameron.main).rect(x + 4, y - 22, W - 5, 1, P.ameron.gold)
    lid.shade().outline()
    orbs = c.layer("chest-orbs")
    # back row first, front row last so each orb's rim reads against the one behind it
    for ox, oy, r in ((7, -20, 3), (15, -21, 3), (23, -20, 3), (11, -17, 3), (19, -17, 3), (27, -15, 2.5),
                      (4, -15, 3), (15, -14, 3), (23, -14, 3)):
        orb(orbs, x + ox, y + oy, r)
    body = c.layer("chest-body")
    body.rect(x, y - 12, W, 12, P.earth.wood)
    for bx in (x + 3, x + W - 5):
        body.rect(bx, y - 12, 2, 12, P.ameron.dark)              # Ameron-indigo iron bands
    body.rect(x, y - 12, W, 2, P.ameron.gold)
    body.rect(x + W // 2 - 1, y - 8, 3, 3, P.ameron.gold)       # lock
    body.shade().outline()


def faceless(spr):
    """Hollows have no face: paint eye / slit pixels in the head's own tone."""
    if spr is None:
        return spr
    head = next((v for k, v in spr.parts.items() if k.endswith("head")), None)
    tone = max(set(head.values()), key=list(head.values()).count) if head else P.stone.light
    for k in list(spr.parts):
        if any(w in k for w in ("eye", "slit", "mouth")):
            spr.parts[k] = {p: tone for p in spr.parts[k]}
    return spr


def feurian_hollow():
    """The first Feurian-made Hollow, lying on its back on the bench: the same Hollow as Corvin's,
    rebuilt in warm oak plates and copper joints (not Ameron's pale steel)."""
    h = faceless(actor("hollow_stand", "34x60", chibi=False))
    if h is None:
        return None
    oak = [lighter(P.earth.oak, 1.05), P.earth.oak, P.earth.wood, P.earth.brown]
    cop = [lighter(P.warm.terracotta, 1.08), P.warm.terracotta, P.warm.russet, P.earth.rust]
    recolor_parts(h, ("plate", "head", "face", "foot", "hand", "waist", "collar"), oak)
    recolor_parts(h, ("joint",), cop)
    for k in h.parts:
        if "window" in k and "bezel" not in k:
            h.parts[k] = {p: (P.aether.glow if v != INK else v) for p, v in h.parts[k].items()}
        elif "bezel" in k:
            h.parts[k] = {p: (P.terrazone.hartmark_trim if v != INK else v) for p, v in h.parts[k].items()}
    # rotate a quarter turn counter-clockwise: head to the left, lying along the bench
    from pixl import Sprite
    return Sprite({k: {(y, h.w - 1 - x): col for (x, y), col in v.items()} for k, v in h.parts.items()},
                  h.h, h.w)


def ameron_sign(c, x, y):
    """Guild sign in Ameron colours: indigo board, gold rim, gold eight-point star with a wing."""
    s = c.layer("guild-sign")
    s.line(x + 6, y - 6, x + 6, y, P.stone.dark).line(x + 27, y - 6, x + 27, y, P.stone.dark)
    s.rect(x, y, 34, 18, P.ameron.gold)
    s.rect(x + 1, y + 1, 32, 16, P.ameron.main)
    s.rect(x + 2, y + 13, 30, 3, P.ameron.dark)
    s.grid(STAR, x + 6, y + 5, {"g": P.ameron.gold})
    s.grid(["gggg..", ".ggggg", "..gggg", "...gg."], x + 15, y + 6, {"g": P.ameron.gold})
    s.outline()


def ameron_banner(c, x, y, L):
    b = c.layer("guild-banner")
    b.rect(x, y, 1, 40, P.stone.dark).dot(x, y - 1, P.ameron.gold)
    b.rect(x + 1, y + 2, 12, 18, P.ameron.main)
    b.poly([(x + 1, y + 20), (x + 13, y + 20), (x + 7, y + 25)], P.ameron.main)
    b.rect(x + 1, y + 2, 12, 1, P.ameron.gold)
    b.grid(STAR, x + 4, y + 7, {"g": P.ameron.gold})
    b.shade().outline()


def ship(c, x, y):
    """Corvin's ship, small and far, sailing away to the right: tall angular indigo sails."""
    s = c.layer("corvins-ship")
    s.poly([(x, y), (x + 22, y), (x + 19, y + 4), (x + 3, y + 4)], P.ameron.dark)
    s.rect(x + 1, y, 21, 1, P.ameron.gold)
    for mx, top in ((x + 7, y - 17), (x + 14, y - 14)):
        s.line(mx, y, mx, top, P.earth.darkest)
        s.poly([(mx + 1, top + 2), (mx + 6, y - 3), (mx + 1, y - 3)], P.ameron.light)
    s.dot(x + 7, y - 18, P.ameron.gold)
    s.outline(mix(INK, P.water.sea, .4))
    w = c.layer("ship-wake")
    w.line(x - 8, y + 5, x + 1, y + 5, P.water.foam).line(x - 4, y + 6, x + 4, y + 6, P.water.shallow)


def workbench(c, x, y, w):
    b = c.layer("workbench")
    b.rect(x, y, w, 4, P.earth.oak)
    b.rect(x, y + 4, w, 1, P.earth.brown)
    for lx in (x + 3, x + w - 6):
        b.rect(lx, y + 5, 3, 18, P.earth.brown)
    b.rect(x + 3, y + 16, w - 6, 2, P.earth.brown)
    b.shade().outline()
    t = c.layer("bench-parts")
    # brass gears and pale plates waiting to be fitted
    for gx, gy in ((x + 8, y - 2), (x + 15, y - 1)):
        t.ellipse(gx, gy, 2.5, 2.5, P.terrazone.hartmark_trim).dot(gx, gy, P.earth.dark)
    t.rect(x + w - 16, y - 2, 10, 2, P.stone.chalk).rect(x + w - 14, y - 4, 7, 2, P.earth.oak)
    t.outline()


# ---------------------------------------------------------------------------------------------
# the shared setting (same viewpoint in every card)
STALLS = [(22, 50), (54, 80), (140, 166), (170, 198)]
DOOR = (92, 128)


BAY = [(216, 78), (264, 78), (262, 82), (257, 87), (247, 90), (232, 91), (222, 90), (216, 86)]


def setting(c, L, door="open", stall_doors="shut", carving=True, chimney=False, lit_windows=2, bay=False):
    # sky -----------------------------------------------------------------------------------------
    sky = c.layer("sky")
    bands = [0, 16, 32, 48, 64, HORIZON]
    for i, col in enumerate(L.sky):
        sky.rect(0, bands[i], 320, bands[i + 1] - bands[i], col)
        if i:
            sky.dither(0, bands[i], 320, 2, L.sky[i - 1], 0.5)
    clouds = c.layer("clouds")
    cl = lighter(L.sky[2], 1.06) if L.mood != "dusk" else mix(P.sky.autumn_rose, P.sky.autumn_amber, .4)
    for cx, cy, w in ((40, 22, 60), (150, 12, 80), (250, 30, 70), (300, 50, 40), (200, 56, 34)):
        clouds.rect(cx - w // 2, cy, w, 2, cl).rect(cx - w // 3, cy - 1, w // 2, 1, cl)
        clouds.rect(cx - w // 2 + 4, cy + 2, w - 10, 1, darker(cl, .92))
    if L.mood == "dusk":
        stars = c.layer("first-stars")
        for sx, sy in ((30, 5), (78, 9), (190, 4), (236, 11), (284, 6), (310, 14)):
            stars.dot(sx, sy, P.warm.orb_glow)

    # far hills and the sea -------------------------------------------------------------------------
    hills = c.layer("far-hills")
    hills.poly([(0, 58), (30, 50), (64, 56), (110, 46), (160, 54), (204, 60), (232, 72), (236, HORIZON + 2),
                (0, HORIZON + 2)], L(P.sky.mountain_far, .1))
    hills.poly([(0, 66), (50, 60), (100, 66), (150, 62), (196, 68), (222, 76), (222, HORIZON + 4),
                (0, HORIZON + 4)], L(P.sky.mountain_far_dark, .1))
    sea = c.layer("sea")
    sea.rect(220, HORIZON - 2, 100, 10, L(P.water.sea, .05))
    sea.rect(220, HORIZON - 2, 100, 1, L(P.water.shallow))
    for sx in range(226, 320, 13):
        sea.rect(sx, HORIZON + 2 + (sx // 13) % 3, 5, 1, L(P.water.shallow))

    # fields, village, road ------------------------------------------------------------------------
    land = c.layer("fields")
    land.poly([(0, 76), (120, 74), (220, 80), (320, 84), (320, 124), (0, 124)], L(P.green.moss))
    for k, y in enumerate(range(84, 122, 7)):
        land.rect(0, y, 320, 2, L(P.green.greywood if k % 2 else P.green.leaf, .08))
    if bay:                                   # a small bay of the sea cut into the fields (tp1-s2's ship)
        b = c.layer("bay")
        b.poly(BAY, L(P.water.shallow))
        b.poly([(218, 78), (262, 78), (260, 82), (255, 86), (246, 89), (232, 90), (223, 89), (218, 85)],
               L(P.water.sea, .05))
        for bx, by, bw in ((222, 84, 4), (250, 86, 5), (240, 88, 4), (258, 81, 3)):
            b.rect(bx, by, bw, 1, L(P.water.shallow))
    village_hill = c.layer("village-hill")
    village_hill.poly([(236, 96), (262, 84), (296, 82), (320, 84), (320, 110), (236, 110)], L(P.green.leaf, .04))
    village_hill.shade()
    trees = c.layer("trees")
    for tx, ty, r, col in ((214, 88, 7, P.green.forest), (228, 92, 6, P.season.leaf_brown),
                           (316, 78, 8, P.green.forest_dark), (244, 84, 5, P.season.leaf_orange),
                           (8, 74, 9, P.green.forest_dark), (2, 84, 7, P.season.leaf_brown)):
        if bay and (tx, ty) == (244, 84):     # this tree would stand in the bay
            continue
        trees.ellipse(tx, ty, r, r * .8, L(col))
        trees.ellipse(tx + 2, ty + 2, r * .6, r * .5, L(darker(col, .8)))
        trees.rect(tx, int(ty + r * .7), 1, 4, L(P.earth.dark))
    houses = c.layer("village")
    lit = 0
    for i, (hx, hy, hw) in enumerate(((258, 84, 10), (270, 81, 12), (285, 83, 9), (296, 80, 11), (308, 84, 9))):
        houses.rect(hx, hy, hw, 7, L(P.earth.parchment, .12))
        houses.rect(hx + hw - 2, hy, 2, 7, L(P.earth.tan, .2))
        houses.poly([(hx - 1, hy), (hx + hw // 2, hy - 6), (hx + hw + 1, hy)], L(P.terrazone.hartmark, .05))
        win = P.warm.orb if lit < lit_windows and i % 2 == 0 else L(P.earth.dark)
        lit += win == P.warm.orb
        houses.rect(hx + 3, hy + 3, 2, 2, win)
    houses.outline(L(P.earth.darkest))
    road = c.layer("road")
    road.poly([(226, 180), (244, 150), (256, 128), (266, 108), (276, 94), (282, 92), (286, 108),
               (296, 128), (314, 150), (336, 180)], L(mix(P.earth.tan, P.earth.wood, .45), .05))
    for rx0, rx1 in ((246, 274), (262, 280)):
        road.line(rx0 - 6, 180, rx1 - 1, 96, L(P.earth.wood, .05))
    road.erase(0, 0, 320, 92)

    # yard ---------------------------------------------------------------------------------------
    yard = c.layer("yard")
    base = L(mix(P.earth.brown, P.earth.wood, .45), -.04)
    yard.poly([(0, GROUND), (232, GROUND), (226, 180), (0, 180)], base)
    yard.poly([(232, GROUND), (330, GROUND), (330, 180), (226, 180)], base)
    yard.rect(0, GROUND, 214, 4, darker(base, .82))                    # the stable's shadow
    for mx, my, rx in ((40, 160, 16), (170, 176, 22), (300, 166, 14), (120, 136, 10)):
        yard.ellipse(mx, my, rx, rx * .25, darker(base, .9))
    for hx, hy in ((18, 140), (64, 150), (150, 128), (196, 150), (276, 140), (24, 174), (210, 168), (90, 164)):
        yard.rect(hx, hy, 3, 1, L(P.terrazone.franiona, .1)).dot(hx + 1, hy - 1, L(P.earth.tan, .1))
    road_yard = c.layer("road-in-yard")
    road_yard.poly([(244, GROUND + 2), (288, GROUND + 2), (318, 156), (330, 180), (226, 180), (236, 150)],
                   L(mix(P.earth.tan, P.earth.wood, .55)))
    for rx, ry in ((250, 140), (262, 160), (286, 150), (300, 172), (240, 172), (276, 132)):
        road_yard.rect(rx, ry, 4, 1, L(P.earth.wood)).rect(rx + 1, ry + 1, 2, 1, L(P.earth.oak))
    road_yard.keep_only(0, GROUND + 2, 320, 60)

    # fence on the right ------------------------------------------------------------------------
    fence = c.layer("fence")
    for fx0, fx1 in ((210, 256), (294, 321)):
        fence.rect(fx0, GROUND - 4, fx1 - fx0, 2, L(P.earth.oak)).rect(fx0, GROUND + 2, fx1 - fx0, 2, L(P.earth.oak))
        for px in range(fx0, fx1, 9):
            fence.rect(px, GROUND - 7, 2, 13, L(P.earth.wood))
    fence.rect(254, GROUND - 12, 3, 18, L(P.earth.brown)).rect(292, GROUND - 12, 3, 18, L(P.earth.brown))
    fence.shade().outline(L(INK))

    # stable: interior first (seen through the openings) ------------------------------------------
    inside = c.layer("stable-inside")
    for x0, x1 in STALLS:
        inside.rect(x0, 76, x1 - x0, 44, P.earth.darkest)
        inside.rect(x0, 76, x1 - x0, 3, darker(P.earth.darkest, .8))
    inside.rect(DOOR[0], 66, DOOR[1] - DOOR[0], 54, P.earth.darkest)
    return inside


def stable_front(c, L, door, stall_doors, carving, chimney, interior):
    """Everything of the stable that is in front of the openings (wall, roof, gable, doors)."""
    x0, x1 = 16, 206
    if chimney:
        ch = c.layer("forge-chimney")
        ch.rect(164, 14, 10, 22, L(P.stone.mid)).rect(163, 12, 12, 3, L(P.stone.light))
        for k in range(16, 36, 4):
            ch.rect(164, k, 10, 1, L(P.stone.dark))
        ch.shade().outline()
        smoke = c.layer("forge-smoke")
        for sx, sy, r in ((170, 8, 3), (175, 3, 4), (182, 0, 4)):
            smoke.ellipse(sx, sy, r, r * .7, L(P.stone.chalk, .1))
    roof = c.layer("roof")
    rc = L(darker(P.terrazone.hartmark, .92))
    roof.poly([(6, 61), (30, 28), (192, 28), (216, 61)], rc)
    for (x, y) in list(roof.px):                                     # shingle courses + ridge
        if y in (28, 29):
            roof.px[(x, y)] = darker(rc, .7)
        elif y % 5 == 2 and y < 58:
            roof.px[(x, y)] = darker(rc, .8)
        elif y % 10 in (4, 9) and (x + (y // 5) * 3) % 6 == 0 and y < 58:
            roof.px[(x, y)] = darker(rc, .88)
    roof.rect(8, 59, 207, 2, darker(rc, .6))
    roof.shade().outline()
    roof.erase(0, 0, 320, 0)

    wall = c.layer("stable-wall")
    wc = L(P.earth.wood)
    wall.rect(x0, 61, x1 - x0, GROUND - 61, wc)
    for px in range(x0 + 4, x1, 5):
        wall.rect(px, 61, 1, GROUND - 61, darker(wc, .88))
    beam = L(P.earth.brown, -.05)
    for bx in (16, 50, 84, 128, 136, 166, 198):
        wall.rect(bx, 61, 4 if bx in (16, 198) else 3, GROUND - 61, beam)
    wall.rect(x0, 61, x1 - x0, 3, beam).rect(x0, 72, x1 - x0, 3, beam)
    for bx, bw in ((22, 28), (54, 26), (140, 26), (170, 28)):       # braces above the stalls
        wall.line(bx, 64, bx + bw // 2, 72, beam).line(bx + bw, 64, bx + bw // 2, 72, beam)
    wall.rect(x0, GROUND - 8, x1 - x0, 8, L(P.stone.mid))            # stone plinth
    for k, sx in enumerate(range(x0, x1, 7)):
        wall.rect(sx, GROUND - 8 + (4 if k % 2 else 0), 1, 4, L(P.stone.dark))
    wall.rect(x0, GROUND - 4, x1 - x0, 1, L(P.stone.dark))
    side = L(darker(P.earth.wood, .7))
    wall.poly([(206, 61), (214, 64), (214, GROUND - 1), (206, GROUND)], side)
    for x_0, x_1 in STALLS:                                             # stall openings
        wall.erase(x_0, 76, x_1 - x_0, 20)
    wall.erase(DOOR[0], 66, DOOR[1] - DOOR[0], GROUND - 66)
    wall.shade()

    gable = c.layer("gable")
    gc = L(P.earth.oak, .02)
    gable.poly([(78, 62), (110, 20), (142, 62)], gc)
    for (x, y) in list(gable.px):
        if x % 4 == 0:
            gable.px[(x, y)] = darker(gc, .88)
    gable.rect(103, 36, 14, 16, P.earth.darkest)                       # hayloft door
    gable.frame(102, 35, 16, 18, L(P.earth.brown))
    gable.shade()
    barge = c.layer("bargeboards")
    for d in range(3):
        barge.line(72 + d, 64, 110, 16 + d, L(P.terrazone.hartmark, -.05))
        barge.line(148 - d, 64, 110, 16 + d, L(P.terrazone.hartmark, -.05))
    barge.line(75, 64, 110, 19, L(P.terrazone.hartmark_trim, .05))
    barge.outline()
    if carving:
        cv = c.layer("drake-carving")
        cv.grid(CARVING, 96, 3, {"d": P.earth.brown, "m": darker(P.earth.brown, .7), "e": P.terrazone.hartmark_trim,
                                  "h": P.earth.oak, "t": P.stone.bone, "s": P.earth.oak})
        cv.shade().outline()
        cv.dot(107, 7, P.terrazone.hartmark_trim)

    # stall half-doors
    sd = c.layer("stall-doors")
    for x_0, x_1 in STALLS:
        w = x_1 - x_0
        if stall_doors == "open":                                       # swung open against the wall
            sd.rect(x_0 - 1, 96, 3, GROUND - 96, L(P.earth.brown))
            continue
        sd.rect(x_0, 96, w, GROUND - 96, L(P.earth.oak))
        for px in range(x_0 + 3, x_1, 4):
            sd.rect(px, 96, 1, GROUND - 96, L(darker(P.earth.oak, .85)))
        sd.rect(x_0, 96, w, 2, L(P.earth.brown)).rect(x_0, GROUND - 3, w, 2, L(P.earth.brown))
        sd.line(x_0 + 1, GROUND - 3, x_1 - 2, 98, L(P.earth.brown))
    sd.shade().outline()

    # main door
    dr = c.layer("main-door")
    dx0, dx1 = DOOR
    if door == "barred":
        # two shut leaves with a dark slot between them; through the slot and the two small hatch
        # windows you see the heavy bar lying across the doors on the INSIDE.
        mid = (dx0 + dx1) // 2
        for lx0, lx1 in ((dx0, mid - 1), (mid + 2, dx1)):
            lw = lx1 - lx0
            dr.rect(lx0, 66, lw, GROUND - 66, L(P.earth.oak, -.02))
            for px in range(lx0 + 3, lx0 + lw, 4):
                dr.rect(px, 66, 1, GROUND - 66, L(darker(P.earth.oak, .85)))
            dr.rect(lx0, 70, lw, 2, L(P.earth.brown)).rect(lx0, GROUND - 6, lw, 2, L(P.earth.brown))
            dr.line(lx0 + 1, GROUND - 6, lx0 + lw - 2, 96, L(P.earth.brown))
        hatches = [(dx0 + 5, 82), (dx1 - 12, 82)]
        for hx, hy in hatches:                                    # small hatch windows, open to the dark
            dr.erase(hx, hy, 7, 8)
        dr.shade().outline()
        dr.erase(mid - 1, 66, 3, GROUND - 66)
        inner = c.layer("gate-inside-dark")
        inner.rect(mid - 1, 66, 3, GROUND - 66, P.earth.darkest)
        for hx, hy in hatches:
            inner.rect(hx, hy, 7, 8, P.earth.darkest)
        bar = c.layer("gate-bar-inside")                          # seen only through slot and hatches
        bar_col = L(P.earth.brown)
        for bx, bw in [(mid - 1, 3)] + [(hx, 7) for hx, _ in hatches]:
            bar.rect(bx, 85, bw, 4, bar_col).rect(bx, 85, bw, 1, L(P.earth.oak))
            bar.rect(bx, 89, bw, 1, darker(P.earth.darkest, .8))
        bar.rect(dx0 + 5, 82, 7, 1, darker(P.earth.darkest, .8)).rect(dx1 - 12, 82, 7, 1, darker(P.earth.darkest, .8))
    else:
        dr.poly([(dx0, 66), (dx0 - 10, 70), (dx0 - 10, GROUND + 2), (dx0, GROUND)], L(P.earth.oak, .06))
        dr.poly([(dx1, 66), (dx1 + 10, 70), (dx1 + 10, GROUND + 2), (dx1, GROUND)], L(P.earth.oak, .12))
        for px in (dx0 - 7, dx0 - 4, dx1 + 3, dx1 + 6):
            dr.rect(px, 70, 1, GROUND - 70, L(darker(P.earth.oak, .82)))
        dr.shade().outline()
        frame = c.layer("door-frame")
        frame.rect(dx0 - 1, 64, dx1 - dx0 + 2, 3, L(P.earth.brown, -.05))
        frame.outline()

    lamp = c.layer("door-lantern")
    lamp.rect(131, 76, 5, 1, P.stone.dark).rect(134, 77, 1, 2, P.stone.dark)
    lamp.rect(132, 79, 5, 7, P.stone.dark)
    lamp.rect(133, 80, 3, 5, P.warm.orb).dot(133, 80, P.warm.orb_glow)
    lamp.outline()


def interior_hay(c, L):
    """Scene: warm lamp-lit hay inside the open door, a lantern on a post."""
    it = c.layer("inside-hay")
    it.rect(92, 66, 36, 54, mix(P.earth.darkest, P.warm.orb_deep, .2))
    it.rect(92, 66, 36, 6, P.earth.darkest).rect(92, 66, 4, 54, P.earth.darkest)
    it.rect(96, 104, 28, 16, darker(P.terrazone.franiona, .55))
    it.rect(98, 100, 12, 6, darker(P.terrazone.franiona, .7)).rect(112, 102, 10, 5, darker(P.terrazone.franiona, .62))
    it.rect(102, 74, 2, 30, P.earth.dark)
    it.rect(105, 82, 3, 4, P.warm.orb_deep).dot(106, 83, P.warm.orb)


def interior_forge(c, L):
    """Bold: a forge where the drakes stood. Hearth glow, anvil, hanging tools, Hollow limbs."""
    it = c.layer("inside-forge")
    it.rect(94, 70, 32, 50, mix(P.earth.darkest, P.warm.ember, .12))
    it.rect(96, 96, 16, 24, P.stone.dark)                                # hearth
    it.rect(98, 100, 12, 8, P.warm.ember)
    it.rect(100, 102, 8, 5, P.warm.ember_hot).rect(102, 103, 4, 3, P.ambio.flame_core)
    it.poly([(95, 96), (113, 96), (110, 78), (98, 78)], P.stone.mid)     # hood
    it.rect(98, 74, 12, 4, P.stone.mid)
    it.dither(94, 108, 32, 12, darker(P.ambio.flame, .7), .3)
    it.rect(115, 110, 8, 3, P.stone.light).rect(117, 113, 4, 7, P.stone.mid)   # anvil
    for tx, tl in ((116, 6), (119, 9), (122, 5)):                          # tools on the wall
        it.rect(tx, 76, 1, tl, P.stone.light)
    it.rect(116, 90, 8, 2, P.stone.chalk).rect(118, 86, 2, 4, P.earth.oak)  # a Hollow forearm plate
    for sx, sy in ((104, 94), (108, 91), (101, 90)):
        it.dot(sx, sy, P.ambio.spark)


def interior_guild(c, L):
    """s1: dark, emptied stalls turned store; stacked guild crates in Ameron indigo."""
    it = c.layer("inside-guild-crates")
    for cx, cy in ((98, 106), (110, 106), (104, 94)):
        it.rect(cx, cy, 11, 12, mix(P.ameron.dark, P.earth.darkest, .35))
        it.rect(cx, cy, 11, 1, P.ameron.light)
        it.dot(cx + 5, cy + 5, P.ameron.gold)
    it.dither(94, 70, 32, 50, P.earth.darkest, .0)


def drakes_in_stalls(c, which, flip_right=True):
    """Drake heads looking over the half-doors; bodies are hidden by the wall drawn after them."""
    for i, (x0, x1) in enumerate(STALLS):
        if i not in which:
            continue
        right = i >= 2
        d = actor("drake", "54x40", flip=right and flip_right, chibi=False, src=DRAKE_SRC)
        if d is None:
            continue
        bx0, by0, bx1, by1 = d.bbox()
        # head sits at the facing edge of the sprite: put that edge inside the opening
        if right and flip_right:
            fx = x0 + 6 + (bx1 - bx0) // 2
        else:
            fx = x1 - 6 - (bx1 - bx0) // 2
        c.place(d, fx, GROUND - 2, prefix=f"stall{i + 1}-drake", anchor="feet")
        for l in c.layers:
            if l.name.startswith(f"stall{i + 1}-drake"):
                l.keep_only(x0, 70, x1 - x0, 26)


def _layer_pixels(c, prefix):
    return [p for l in c.layers if l.name.startswith(prefix + "_") for p in l.px]


def bridle(c, drake, handler):
    """Close the gap between the drake's muzzle and the free end of the handler's rope."""
    dp, hp = _layer_pixels(c, drake), _layer_pixels(c, handler)
    if not dp or not hp:
        return
    head = max(dp, key=lambda q: q[0] * 3 - q[1])           # front-top of the drake (its muzzle)
    end = min(hp, key=lambda q: q[0])                       # the rope's free end
    if end[0] > head[0]:
        c.layer("bridle-rope").line(head[0], head[1] + 3, end[0], end[1], P.earth.leather)


def porters(c, spots):
    """Porters carrying the orbs to the village, each with an indigo-and-gold guild chest in his arms."""
    for i, (x, y, size, k) in enumerate(spots):
        pr = actor("porter", size)
        if pr is None:
            continue
        recolor_parts(pr, ("wooden chest",), [P.ameron.light, P.ameron.main, P.ameron.dark])
        recolor_parts(pr, ("chest top",), [P.ameron.gold, darker(P.ameron.gold, .8)])
        recolor_parts(pr, ("chest side",), [P.ameron.dark])
        tops = pr.parts.get("chest top", {})
        for n, q in enumerate(sorted(tops)):                        # orb light leaking at the lid
            if n % 3 == 1:
                tops[q] = P.warm.orb_glow
        put(c, dim(pr, k) if k < 1 else pr, x, y, f"porter-{'ab'[i]}")


# ---------------------------------------------------------------------------------------------
def build(kind):
    c = Canvas(320, 180)
    L = Light("dusk" if kind == "scene" else "evening")
    door = {"scene": "open", "bold": "open", "s1": "open", "s2": "barred"}[kind]
    setting(c, L, bay=kind == "s2")
    if kind == "scene":
        interior_hay(c, L)
        drakes_in_stalls(c, {0, 1, 2, 3})
    elif kind == "bold":
        interior_forge(c, L)
        drakes_in_stalls(c, {0})
        conv = c.layer("converted-stalls")                    # stalls now hold parts and plates
        for x0, x1 in STALLS[1:]:
            conv.rect(x0 + 3, 86, x1 - x0 - 6, 2, P.earth.brown)
            conv.rect(x0 + 5, 82, 4, 4, P.stone.chalk).rect(x0 + 12, 83, 5, 3, P.terrazone.hartmark_trim)
            conv.ellipse(x0 + 20, 84, 2, 2, P.terrazone.hartmark_trim)
    elif kind == "s1":
        interior_guild(c, L)
    else:
        drakes_in_stalls(c, {0, 1, 2, 3})
    stable_front(c, L, door=door, stall_doors="open" if kind == "s1" else "shut",
                 carving=kind != "s1", chimney=kind == "bold", interior=None)
    hay = c.layer("hay-bales")
    for hx, hy in ((200, 112), (212, 112), (206, 104)):
        hay.rect(hx, hy, 12, 8, L(P.terrazone.franiona, .1)).rect(hx, hy + 3, 12, 1, L(P.earth.oak))
    hay.shade().outline(L(INK))
    trough = c.layer("water-trough")
    trough.rect(2, 124, 18, 7, L(P.earth.brown)).rect(3, 124, 16, 2, L(P.water.sea))
    trough.rect(3, 131, 2, 3, L(P.earth.dark)).rect(16, 131, 2, 3, L(P.earth.dark))
    trough.shade().outline(L(INK))

    yard_col = L(mix(P.earth.brown, P.earth.wood, .45), -.04)
    if kind == "scene":
        # the Hollow stands one step behind Corvin, half hidden by his shoulder, silent and dimmed
        hollow = dim(faceless(actor("hollow_stand", "44x84", chibi=False)), .7)
        if hollow:                                           # the Hollow's chest window stays lit
            for k in hollow.parts:
                if "window" in k and "bezel" not in k:
                    hollow.parts[k] = {p: (P.aether.glow if v != INK else v) for p, v in hollow.parts[k].items()}
        put(c, hollow, 52, 160, "hollow")
        corvin = actor("corvin", "54x90")
        put(c, corvin, 70, 174, "corvin")
        orb_chest(c, 96, 172, ground=yard_col)
        # facing him across the yard: two breeders with folded arms
        put(c, actor("breeder_b", "50x84", flip=True), 182, 167, "breeder-b")
        put(c, actor("breeder_a", "54x90", flip=True), 212, 172, "breeder-a")
    elif kind == "bold":
        workbench(c, 120, 150, 70)
        put(c, feurian_hollow(), 155, 150, "feurian-hollow", shadow=False)
        put(c, actor("teacher", "52x86"), 84, 173, "teacher")
        put(c, actor("learner", "50x84", flip=True), 214, 172, "learner")
    elif kind == "s1":
        ameron_sign(c, 93, 24)
        ameron_banner(c, 140, 82, L)
        h = faceless(actor("hollow_stand", "34x60", chibi=False))
        put(c, h, 110, GROUND, "guild-hollow")
        # drakes led away down the road to the village, each with a handler at the bridle
        put(c, dim(actor("drake", "24x18", chibi=False, src=DRAKE_SRC), .9), 272, 104, "far-drake")
        put(c, dim(actor("handler", "16x28"), .9), 283, 103, "far-handler")
        # the chest of orbs carried into the village by a pair of porters, mid-way up the road
        porters(c, [(292, 128, "28x46", .9), (268, 142, "34x58", .96)])
        # the nearest drake, pulled along by its handler who walks backwards toward the road
        put(c, actor("drake", "68x50", chibi=False, src=DRAKE_SRC), 148, 170, "led-drake")
        put(c, actor("handler", "80x88", flip=True), HANDLER_X, 173, "handler")
        bridle(c, "led-drake", "handler")
        put(c, actor("breeder_b", "50x84"), 60, 174, "breeder-b")
    else:
        ship(c, 230, HORIZON + 2)                 # hull rows 80-84, wake 85-86: all inside the bay
        put(c, actor("breeder_b", "50x84"), 70, 172, "breeder-b")
        put(c, actor("breeder_a", "54x90"), 156, 174, "breeder-a")
    name = {"scene": "tp1-scene", "bold": "tp1-bold", "s1": "tp1-s1", "s2": "tp1-s2"}[kind]
    out = c.save(OUT / f"{name}.svg")
    print(out, f"{Path(out).stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    for k in (sys.argv[1:] or ["scene", "bold", "s1", "s2"]):
        build(k)
