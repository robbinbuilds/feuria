#!/usr/bin/env python3
"""Turning point, year 3: the soldiers' pact (brief List G, stand-in).

  tp3-scene  A border post in the marches. An Ameron commander lays a contract on a drumhead.
             Behind him, ranks of well-armed soldiers. In front, a handful of tired Feurian guards.
  tp3-bold   Raise a Feurian guard: guards of all three terrazones in one line, one new uniform,
             Feurian-forged blades, a forge glowing behind them.
  tp3-s1     Sign the pact: a peaceful village, children playing, two Ameron soldiers under
             Ameron's banner at the gate, crates of Ameron blades being unloaded.
  tp3-s2     Refuse, each terrazone guards itself: three separate small walls, three separate small
             watches, each looking only at its own stretch.

The three choice cards share the same marches light (overcast late afternoon), the same horizon and a
similar weight of figures, so none of them reads as the hero's option.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/turning-points/turning-3.py [names...]
"""
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "turning-points" / "turning-3"
ESP = WORK / "esp"
PX = WORK / "px"
OUT = ROOT / "feuria_art" / "out" / "turning-points"
PX.mkdir(parents=True, exist_ok=True)

INK = P.ink.outline
HORIZON = 98

STAR = ["...g...",
        ".g.g.g.",
        "..ggg..",
        "ggggggg",
        "..ggg..",
        ".g.g.g.",
        "...g..."]
STAR_S = ["g.g.g",          # small eight-point star (crate stamps)
          ".ggg.",
          "ggggg",
          ".ggg.",
          "g.g.g"]


def figure(name, w, h, chibi=True, flip=False):
    """espresso drawing -> Feuria pixel sprite sized w x h (cached in work/px)."""
    src = ESP / f"{name}.svg"
    dst = PX / f"{name}_{w}x{h}.svg"
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        cmd = [PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst),
               "--size", f"{w}x{h}", "--fit", "contain", "--name", name]
        if chibi:
            cmd.append("--chibi")
        subprocess.run(cmd, check=True, capture_output=True)
    s = sprite(dst)
    return s.flipped() if flip else s


def recolored(spr, mapping, parts=None):
    """Copy of a sprite with some colours swapped (used for uniforms and terrazone colours).
    parts: only recolour parts whose name contains one of these words."""
    from pixl import Sprite
    hit = lambda k: parts is None or any(w in k for w in parts)
    return Sprite({k: ({p: mapping.get(c, c) for p, c in v.items()} if hit(k) else dict(v))
                   for k, v in spr.parts.items()}, spr.w, spr.h)


# espresso's olive beards/hair (green.moss after snapping) -> real hair tones
OLIVE = ("#4f5a35", "#3d4629")
HAIR_DARK = (P.earth.dark, darker(P.earth.dark))                 # dark brown
HAIR_MID = (P.earth.leather, darker(P.earth.leather))            # mid brown
HAIR_GREY = ("#8a8478", "#6b665d")                               # greying (stone greys of the palette)


def haired(spr, tones, parts=("beard", "hair", "hood trim")):
    """Recolour the olive beard/hair layers of a sprite to brown or grey hair tones."""
    return recolored(spr, dict(zip(OLIVE, tones)), parts=parts)


def commander_face(spr):
    """Repaint the (flipped, left-facing) commander's face: clean skin, two matching 2px eyes under
    grey brows, a 1px mouth and a charcoal outline down the cheeks and chin. Works on sprite pixels so
    every feature stays its own part (-> layers ameron-commander_brows / _eyes-open / _mouth ...)."""
    from pixl import Sprite
    parts = {k: dict(v) for k, v in spr.parts.items()}
    owner = {p: k for k, v in parts.items() for p in v}
    face = parts["face"]
    skin, shade = "#f5c29f", "#bf977c"
    mask = set()
    for y in sorted({y for _, y in face}):
        xs = [x for x, yy in face if yy == y]
        for x in range(min(xs), max(xs) + 1):
            k = owner.get((x, y))
            if k in ("face", "outline", "eye", "nose") or (k == "hair" and y >= 17):
                mask.add((x, y))
    top = min(y for _, y in mask)
    for k in parts:                                               # take the face area out of every part
        if k != "nose":
            parts[k] = {p: c for p, c in parts[k].items() if p not in mask or p in parts["nose"]}
    newface = {p: skin for p in mask if p not in parts["nose"]}
    rim = {}
    for (x, y) in mask:
        if y < 17 or (x, y) in parts["nose"]:
            continue
        if any((x + dx, y + dy) not in mask and owner.get((x + dx, y + dy)) not in ("outline", "nose")
               for dx, dy in ((1, 0), (-1, 0), (0, 1))):
            rim[(x, y)] = INK
    for p in rim:
        newface.pop(p, None)
    for y in range(top, max(y for _, y in mask) + 1):              # shade just inside the right edge
        row = [x for x, yy in newface if yy == y]
        if row and y >= 12:
            newface[(max(row), y)] = shade
    xs = sorted({x for x, y in mask if y == 17})
    fx0 = min(xs)                                                 # front (left) edge of the face at eye level
    parts["face"] = newface
    parts["face outline"] = rim
    for x in range(fx0, fx0 + 4):                                 # brush the temple hair off the far brow
        parts["hair"].pop((x, 16), None)
        if (x, 16) in mask or owner.get((x, 16)) == "hair":
            newface[(x, 16)] = skin
    parts["brows"] = {(fx0 + dx, 16): "#4a4a50" for dx in (1, 2, 3, 8, 9, 10, 11)}
    parts["eyes-open"] = {(fx0 + 2, 18): INK, (fx0 + 3, 18): P.stone.bone,
                          (fx0 + 9, 18): INK, (fx0 + 10, 18): P.stone.bone}
    parts["nose shadow"] = {(fx0 + 4, 20): shade, (fx0 + 4, 21): shade, (fx0 + 3, 21): shade}
    parts["mouth"] = {(fx0 + dx, 23): "#6b2d22" for dx in (5, 6, 7)}
    parts.pop("eye", None)
    return Sprite({k: v for k, v in parts.items() if v}, spr.w, spr.h)


def part_box(spr, word, x, y):
    """Canvas bbox of the sprite part(s) named like `word`, for a sprite placed feet-anchored at x, y."""
    bx0, by0, bx1, by1 = spr.bbox()
    ox, oy = x - (bx0 + bx1) // 2, y - by1
    pts = [p for k, v in spr.parts.items() if word in k for p in v]
    xs = [a for a, _ in pts]; ys = [b for _, b in pts]
    return min(xs) + ox, min(ys) + oy, max(xs) + ox + 1, max(ys) + oy + 1


# ------------------------------------------------------------------------------------------------
# shared marches setting
def sky(c):
    s = c.layer("sky")
    top = mix(P.sky.mountain_far, P.sky.winter, 0.45)
    bands = [(0, top), (18, mix(top, P.sky.winter, 0.5)), (38, P.sky.winter),
             (60, mix(P.sky.winter, P.sky.autumn_amber, 0.18)), (80, mix(P.sky.winter, P.sky.autumn_amber, 0.32))]
    for (y0, col), nxt in zip(bands, bands[1:] + [(HORIZON + 10, None)]):
        s.rect(0, y0, 320, nxt[0] - y0, col)
    for (y0, col), (y1, _) in zip(bands, bands[1:]):
        s.dither(0, y1, 320, 3, col, 0.5)
    cl = c.layer("clouds")
    cloud = mix(P.sky.winter_light, P.stone.bone, 0.5)
    for (x, y, w) in ((18, 22, 54), (120, 12, 70), (230, 30, 64), (186, 54, 40), (60, 60, 30)):
        cl.rect(x, y, w, 4, cloud)
        cl.rect(x + 8, y - 3, w - 22, 3, cloud)
        cl.rect(x + 4, y + 4, w - 6, 2, mix(cloud, P.sky.mountain_far, 0.35))


def far_land(c, seed=3):
    m = c.layer("far-mountains")
    m.poly([(0, 86), (40, 70), (70, 80), (118, 60), (160, 78), (204, 66), (250, 84), (290, 70), (320, 78),
            (320, HORIZON + 6), (0, HORIZON + 6)], P.sky.mountain_far)
    m.poly([(118, 60), (128, 70), (120, 72), (140, 80), (160, 78), (118, 78)], P.sky.mountain_far_dark)
    m.poly([(204, 66), (214, 74), (206, 76), (232, 82), (250, 84), (204, 84)], P.sky.mountain_far_dark)
    m.poly([(290, 70), (298, 76), (292, 78), (320, 80), (320, 84), (290, 84)], P.sky.mountain_far_dark)
    h = c.layer("far-hills")
    h.poly([(0, 94), (60, 88), (130, 94), (200, 86), (260, 92), (320, 88), (320, 112), (0, 112)], P.green.greywood)
    f = c.layer("far-forest")
    rnd = random.Random(seed)
    for x in range(0, 320, 4):
        hgt = rnd.randrange(3, 8)
        base = HORIZON + rnd.randrange(0, 2)
        f.poly([(x, base), (x + 2, base - hgt), (x + 4, base)], P.green.forest_dark)
    f.rect(0, HORIZON, 320, 6, P.green.forest_dark)


def grass(c, top=104, seed=5, name="ground"):
    g = c.layer(name)
    g.poly([(0, top), (90, top - 3), (190, top + 2), (320, top - 2), (320, 180), (0, 180)], P.green.leaf)
    g.poly([(0, 140), (70, 136), (160, 142), (250, 138), (320, 144), (320, 180), (0, 180)], P.green.forest)
    g.poly([(0, 164), (100, 160), (200, 166), (320, 162), (320, 180), (0, 180)], P.green.moss)
    rnd = random.Random(seed)
    for _ in range(60):
        x, y = rnd.randrange(0, 320), rnd.randrange(top + 4, 178)
        col = P.green.field if y < 140 else P.green.leaf
        g.dot(x, y, col).dot(x + 1, y - 1, col).dot(x + 2, y, col)
    return g


def banner(c, name, x, top, h_mast, cloth, trim, emblem=None, w=12, hgt=18, tatter=False):
    """A mast with one hanging banner; emblem is a grid drawn in trim colour."""
    l = c.layer(name)
    l.rect(x, top, 2, h_mast, P.earth.wood)
    l.rect(x - 1, top - 2, 4, 2, trim)
    l.rect(x + 2, top + 2, w, hgt, cloth)
    l.rect(x + 2, top + 2, w, 1, trim)
    if tatter:
        for k in range(0, w, 3):
            l.rect(x + 2 + k, top + 2 + hgt - (k % 2) * 2 - 1, 2, 3, None)
        l.px = {p: v for p, v in l.px.items() if v}
    else:
        l.poly([(x + 2, top + 2 + hgt), (x + 2 + w // 2, top + hgt - 2), (x + 2 + w, top + 2 + hgt)], None)
        l.px = {p: v for p, v in l.px.items() if v}
    if emblem:
        ew = len(emblem[0])
        l.grid(emblem, x + 2 + (w - ew) // 2, top + 5, {"g": trim})
    l.shade().outline()
    return l


def tri_banner(c, name, x, top, h_mast, tatter=False):
    """Feuria: the three terrazone banners on one mast."""
    l = c.layer(name)
    l.rect(x, top, 2, h_mast, P.earth.wood)
    l.rect(x - 1, top - 2, 4, 2, P.terrazone.hartmark_trim)
    cols = (P.terrazone.hartmark, P.terrazone.franiona, P.terrazone.lowmere)
    for i, col in enumerate(cols):
        y = top + 2 + i * 8
        l.rect(x + 2, y, 14 - (3 if tatter and i == 1 else 0), 7, col)
        if tatter:
            l.dot(x + 15, y + 6, None)
    l.px = {p: v for p, v in l.px.items() if v}
    l.shade().outline()
    return l


def crate(l, x, y, w, h, star=True):
    l.rect(x, y, w, h, P.earth.oak)
    l.frame(x, y, w, h, P.earth.wood)
    l.line(x, y, x + w - 1, y + h - 1, P.earth.wood)
    if star:
        stamp(l, x + w // 2, y + h // 2)


def stamp(l, cx, cy):
    """Ameron's mark on a crate: a small gold eight-point star on an indigo field."""
    l.rect(cx - 3, cy - 3, 7, 7, P.ameron.main)
    l.grid(STAR_S, cx - 2, cy - 2, {"g": P.ameron.gold})


def sword(l, x, y, dx, n=9):
    """A sword stood point-down in a crate, hilt up: pommel, grip, dark crossguard, a bit of blade.
    (x, y) = pommel; dx = lean per 3 rows (-1, 0, 1)."""
    l.rect(x, y, 2, 2, P.ameron.gold)                                  # pommel
    gx = x + (dx if dx else 0)
    l.rect(gx, y + 2, 2, 3, P.earth.leather)                           # grip
    l.rect(gx - 2, y + 5, 6, 1, INK)                                   # crossguard
    l.dot(gx - 2, y + 5, P.stone.dark).dot(gx + 3, y + 5, P.stone.dark)
    for k in range(n):                                                 # blade
        bx = gx + (dx * (k + 2)) // 4
        l.dot(bx, y + 6 + k, P.stone.bone).dot(bx + 1, y + 6 + k, P.stone.light)


# ------------------------------------------------------------------------------------------------
def tp3_scene():
    c = Canvas(320, 180)
    sky(c)
    far_land(c, seed=3)
    g = grass(c, top=104, seed=5)
    # trampled yard and the road through the post
    y = c.layer("yard")
    y.poly([(132, 106), (176, 106), (300, 180), (20, 180)], P.earth.tan)
    y.poly([(150, 106), (160, 106), (180, 140), (196, 180), (150, 180), (146, 140)], P.earth.oak)
    y.keep_only(0, 104, 320, 76)
    # trampled yard keeps only inside its polygon
    yard_shape = set()
    tmp = Canvas(320, 180).layer("t")
    tmp.poly([(132, 106), (176, 106), (300, 180), (20, 180)], "#000000")
    yard_shape = set(tmp.px)
    y.px = {p: v for p, v in y.px.items() if p in yard_shape}

    # --- border post: palisade and gate tower on the left
    pal = c.layer("palisade")
    for x in range(0, 96, 5):
        top = 70 + (x * 7) % 5
        pal.rect(x, top, 4, 120 - top, P.earth.wood)
        pal.poly([(x, top), (x + 2, top - 4), (x + 4, top)], P.earth.wood)
        pal.rect(x + 3, top, 1, 120 - top, P.earth.brown)
    pal.rect(0, 86, 96, 2, P.earth.brown).rect(0, 106, 96, 2, P.earth.brown)
    pal.outline()
    tw = c.layer("gate-tower")
    tw.rect(22, 38, 40, 84, P.earth.oak)
    for yy in range(42, 122, 6):
        tw.rect(22, yy, 40, 1, P.earth.wood)
    tw.rect(30, 52, 8, 10, P.earth.darkest).rect(46, 52, 8, 10, P.earth.darkest)   # dark lookouts
    tw.rect(32, 92, 20, 30, P.earth.darkest)                                        # gate passage
    tw.rect(18, 36, 48, 4, P.earth.wood)
    tw.shade().outline()
    rf = c.layer("gate-tower-roof")
    rf.poly([(14, 38), (42, 16), (70, 38)], P.terrazone.lowmere)
    rf.poly([(42, 16), (70, 38), (56, 38)], darker(P.terrazone.lowmere))
    for yy in range(22, 38, 4):
        rf.line(42 - (yy - 16) * 28 // 22 + 2, yy, 42 + (yy - 16) * 28 // 22 - 2, yy, darker(P.terrazone.lowmere, 0.88))
    rf.outline()
    tri_banner(c, "feuria-banners", 4, 44, 76, tatter=True)
    # --- Ameron: their banner and ranks on the right
    banner(c, "ameron-banner", 300, 22, 100, P.ameron.main, P.ameron.gold, STAR, w=14, hgt=22)
    sol = {}
    rows = [(110, 30, 13), (118, 34, 14), (127, 40, 16), (137, 46, 18)]
    for ri, (feet, h, step) in enumerate(rows):
        spr = figure("soldier", int(h * 0.7), h, flip=True)
        x0 = 222 + (ri % 2) * (step // 2) - ri * 8
        for k, x in enumerate(range(x0, 330, step)):
            c.place(spr, x, feet, prefix=f"ameron-rank{ri + 1}-soldier{k + 1}", anchor="feet")
        sol[ri] = spr

    # --- drum with the contract on its head
    DX, DY = 196, 184                                                 # in the foreground, at his hands
    drum = figure("drum", 36, 34, chibi=False)
    c.place(drum, DX, DY, prefix="drum", anchor="feet")
    bx0, by0, bx1, by1 = drum.bbox()
    top = by0 + DY - by1                                             # rim of the drumhead
    ct = c.layer("contract")
    ct.poly([(DX - 14, top + 3), (DX + 12, top + 1), (DX + 16, top + 6), (DX - 10, top + 8)], P.earth.parchment_light)
    ct.rect(DX - 14, top + 8, 7, 16, P.earth.parchment)                  # the long scroll spills over the rim
    ct.rect(DX - 15, top + 23, 9, 3, P.earth.tan)                        # its roll on the ground side
    ct.rect(DX - 13, top + 10, 5, 1, P.earth.tan).rect(DX - 13, top + 13, 4, 1, P.earth.tan)
    ct.rect(DX - 13, top + 16, 5, 1, P.earth.tan).rect(DX - 13, top + 19, 3, 1, P.earth.tan)
    for k in range(3):
        ct.line(DX - 8 + k * 4, top + 4, DX + 2 + k * 3, top + 3, P.earth.tan)
    ct.rect(DX + 8, top + 3, 3, 3, P.ameron.gold).dot(DX + 9, top + 6, P.ameron.main)   # gold seal + ribbon
    ct.outline()

    # --- commander (flipped: faces the Feurians) and the tired guards
    com = commander_face(figure("commander2", 72, 108, flip=True))   # close to us: cut at the knee
    CX, CY = 242, 186
    c.place(com, CX, CY, prefix="ameron-commander", anchor="feet")
    g1 = haired(figure("guard_tired", 62, 92, flip=True), HAIR_DARK)   # turned to face Ameron
    g2 = haired(figure("guard_tired", 48, 72, flip=True), HAIR_GREY)
    g3 = haired(figure("guard_tired", 44, 66), HAIR_MID)
    c.place(g3, 74, 146, prefix="feurian-guard3", anchor="feet")
    c.place(g2, 46, 160, prefix="feurian-guard2", anchor="feet")
    c.place(g1, 112, 174, prefix="feurian-guard1", anchor="feet")
    return c


# ------------------------------------------------------------------------------------------------
def tp3_bold():
    c = Canvas(320, 180)
    sky(c)
    far_land(c, seed=7)
    grass(c, top=104, seed=9)
    yd = c.layer("forge-yard")
    yd.poly([(40, 120), (280, 120), (320, 150), (320, 180), (0, 180), (0, 150)], P.earth.tan)
    yd.dither(0, 150, 320, 30, darker(P.earth.tan, 0.88), 0.18)
    yd.keep_only(0, 0, 320, 180)
    # forge hall
    fh = c.layer("forge-hall")
    fh.rect(70, 50, 180, 74, P.stone.mid)
    for yy in range(52, 124, 7):
        off = 0 if (yy // 7) % 2 else 7
        fh.rect(70, yy + 6, 180, 1, P.stone.dark)
        for k in range(70 + off, 250, 14):
            fh.rect(k, yy, 1, 6, P.stone.dark)
    fh.shade()
    fh.rect(72, 52, 3, 70, lighter(P.stone.mid))
    fh.outline()
    roof = c.layer("forge-roof")
    roof.poly([(60, 52), (90, 28), (230, 28), (260, 52)], P.terrazone.hartmark)
    roof.poly([(230, 28), (260, 52), (244, 52)], darker(P.terrazone.hartmark))
    for yy in range(32, 52, 5):
        roof.rect(62, yy, 196, 1, darker(P.terrazone.hartmark, 0.85))
    roof.keep_only(0, 0, 320, 180)
    shape = Canvas(320, 180).layer("t").poly([(60, 52), (90, 28), (230, 28), (260, 52)], "#000000").px
    roof.px = {p: v for p, v in roof.px.items() if p in shape}
    roof.outline()
    ch = c.layer("chimney")
    ch.rect(206, 8, 16, 24, P.stone.dark).rect(204, 6, 20, 3, P.stone.mid)
    ch.shade().outline()
    sm = c.layer("smoke")
    for i, (x, y, r) in enumerate(((214, 0, 6), (222, 2, 4), (230, 0, 3))):
        sm.ellipse(x, y, r, r - 1, mix(P.stone.pale, P.sky.winter, 0.4))
    # the open forge mouth: strong dark around a hot core
    arch = c.layer("forge-mouth")
    arch.rect(118, 70, 84, 54, P.earth.darkest)
    arch.ellipse(160, 72, 42, 14, P.earth.darkest)
    arch.ellipse(160, 104, 22, 12, P.warm.ember)
    arch.ellipse(160, 106, 15, 8, P.warm.ember_hot)
    arch.ellipse(160, 107, 8, 4, P.ambio.flame_core)
    arch.rect(136, 110, 48, 14, P.stone.dark)                    # hearth
    arch.rect(136, 110, 48, 1, P.warm.ember)
    arch.outline()
    gl = c.layer("forge-glow")
    gl.rect(118, 124, 84, 1, mix(P.earth.tan, P.warm.orb_deep, 0.45))
    gl.dither(104, 125, 112, 8, mix(P.earth.tan, P.warm.orb_deep, 0.45), 0.25)
    # blade rack on the hall wall: the first Feurian-forged blades
    rk = c.layer("blade-rack")
    rk.rect(212, 78, 30, 3, P.earth.wood).rect(212, 104, 30, 3, P.earth.wood)
    for k in range(5):
        x = 215 + k * 6
        rk.rect(x, 70, 2, 30, P.stone.chalk).rect(x, 70, 1, 30, P.stone.bone)
        rk.rect(x - 1, 100, 4, 2, P.earth.brown)
        rk.rect(x, 102, 2, 4, P.earth.leather)
    rk.outline()
    # anvil + quench trough at the hall front
    an = c.layer("anvil")
    an.poly([(82, 112), (106, 112), (102, 117), (98, 117), (98, 124), (104, 128), (84, 128), (90, 124),
             (90, 117), (86, 117)], P.stone.dark)
    an.rect(82, 112, 24, 1, P.stone.light)
    an.outline()
    tr = c.layer("quench-trough")
    tr.rect(232, 116, 30, 12, P.earth.wood).rect(234, 116, 26, 3, P.water.deep)
    tr.shade().outline()
    # what it cost: old iron given by the villages (pots, a ploughshare, horseshoes) waiting to be melted
    sc = c.layer("scrap-iron")
    sc.poly([(282, 124), (290, 116), (300, 114), (312, 116), (318, 124)], P.stone.mid)     # the heap
    sc.ellipse(292, 117, 6, 4, P.stone.dark).rect(286, 113, 12, 2, P.stone.light)         # an old pot
    sc.rect(285, 115, 2, 3, P.stone.light)                                                 # its handle
    sc.poly([(302, 120), (314, 110), (316, 113), (305, 122)], P.stone.light)               # a ploughshare
    sc.rect(306, 116, 4, 2, P.earth.rust).dot(296, 121, P.earth.rust).dot(288, 121, P.earth.rust)
    sc.outline()
    bx = c.layer("scrap-crate")
    bx.rect(280, 122, 40, 16, P.earth.wood)
    bx.rect(280, 122, 40, 2, P.earth.oak)
    for k in range(284, 320, 8):
        bx.rect(k, 124, 1, 14, P.earth.brown)
    bx.shade().outline()
    hs = c.layer("horseshoes")
    for (x, y) in ((270, 136), (277, 139)):                    # two horseshoes dropped at the crate's foot
        hs.rect(x, y, 5, 1, P.stone.light).rect(x, y, 1, 3, P.stone.light).rect(x + 4, y, 1, 3, P.stone.light)
    tri_banner(c, "feuria-banners", 28, 30, 92)

    # one line of guards, one uniform; each terrazone shown by a small shoulder cloth
    zones = [P.terrazone.hartmark, P.terrazone.franiona, P.terrazone.lowmere,
             P.terrazone.hartmark, P.terrazone.lowmere]
    xs = [34, 90, 148, 204, 258]
    skins = [{}, {"#f5c29f": P.skin.warm, "#bf977c": P.skin.tan}, {"#f5c29f": P.skin.mid, "#bf977c": P.skin.warm},
             {"#f5c29f": P.skin.tan, "#bf977c": P.skin.deep}, {}]
    base = figure("guard_new2", 54, 84)
    # the new Feurian uniform: forest green, the same for everyone
    base = recolored(base, {"#5a6f8f": P.green.forest, "#46566f": darker(P.green.forest)})
    for i, (x, zc) in enumerate(zip(xs, zones)):
        # ...with a belt-sash in the colour of the terrazone each guard comes from
        spr = recolored(base, {"#7c4d2b": zc, "#603c21": darker(zc)}, parts=("belt",))
        spr = recolored(spr, skins[i], parts=("face", "hand", "neck", "nose", "strap"))
        spr = spr if i % 2 == 0 else spr.flipped()
        c.place(spr, x, 172, prefix=f"guard{i + 1}", anchor="feet")
    return c


# ------------------------------------------------------------------------------------------------
def house(c, name, x, base, w, h, roof, wall=None):
    wall = wall or P.earth.parchment
    l = c.layer(name)
    l.rect(x, base - h, w, h, wall)
    for k in range(x, x + w, 8):
        l.rect(k, base - h, 1, h, P.earth.wood)
    l.rect(x, base - h // 2, w, 1, P.earth.wood)
    l.rect(x + 3, base - h + 3, 4, 4, P.earth.darkest)
    if w > 18:
        l.rect(x + w - 10, base - 9, 5, 9, P.earth.brown)
    l.shade()
    rl = c.layer(name + "-roof")
    rl.poly([(x - 3, base - h), (x + w // 2, base - h - w // 2 - 2), (x + w + 3, base - h)], roof)
    rl.poly([(x + w // 2, base - h - w // 2 - 2), (x + w + 3, base - h), (x + w // 2 + 4, base - h)], darker(roof))
    l.outline()
    rl.outline()


def tp3_s1():
    c = Canvas(320, 180)
    sky(c)
    far_land(c, seed=11)
    grass(c, top=104, seed=13)
    # village behind a low wall, the gate on the right
    houses = [("house1", 6, 118, 30, 22, P.terrazone.lowmere), ("house2", 44, 112, 26, 18, P.terrazone.hartmark),
              ("house3", 96, 116, 34, 24, P.terrazone.lowmere), ("house4", 140, 110, 24, 16, P.earth.rust),
              ("house5", 170, 116, 28, 20, P.terrazone.lowmere)]
    for n, x, b, w, h, r in houses:
        house(c, n, x, b, w, h, r)
    tr = c.layer("trees")
    for (x, y, r) in ((84, 104, 8), (132, 104, 6), (204, 104, 7)):
        tr.ellipse(x, y, r, r + 2, P.green.forest)
        tr.ellipse(x - 2, y - 2, r - 3, r - 2, P.green.leaf)
        tr.rect(x, y + r, 2, 6, P.earth.brown)
    tr.outline()
    wl = c.layer("village-wall")
    wl.rect(0, 118, 226, 8, P.stone.light)
    for k in range(0, 226, 9):
        wl.rect(k, 118, 1, 8, P.stone.mid)
    wl.rect(0, 121, 226, 1, P.stone.mid)
    wl.shade().outline()
    gt = c.layer("village-gate")
    gt.rect(226, 76, 12, 54, P.stone.light).rect(286, 76, 12, 54, P.stone.light)
    gt.rect(226, 70, 72, 10, P.stone.mid)
    gt.shade()
    gt.rect(238, 80, 48, 50, mix(P.earth.tan, P.green.field, 0.3))        # the road beyond the gate
    gt.rect(298, 118, 22, 8, P.stone.light)
    gt.outline()
    banner(c, "ameron-banner", 261, 34, 38, P.ameron.main, P.ameron.gold, STAR, w=14, hgt=22)
    rd = c.layer("road")
    rd.poly([(238, 130), (286, 130), (320, 160), (320, 180), (150, 180)], P.earth.tan)
    rd.poly([(254, 130), (270, 130), (272, 180), (220, 180)], P.earth.oak)
    # cart with Ameron crates
    ca = c.layer("cart")
    ca.rect(176, 132, 52, 14, P.earth.wood)
    ca.rect(176, 132, 52, 2, P.earth.oak)
    ca.rect(228, 138, 16, 2, P.earth.brown)
    ca.shade().outline()
    wh = c.layer("cart-wheels")
    for wx in (186, 218):
        wh.ellipse(wx, 148, 7, 7, P.earth.brown)
        wh.ellipse(wx, 148, 5, 5, None)
        wh.px = {p: v for p, v in wh.px.items() if v}
        wh.line(wx - 4, 148, wx + 4, 148, P.earth.brown).line(wx, 144, wx, 152, P.earth.brown)
    wh.outline()
    cr = c.layer("ameron-crates")
    crate(cr, 180, 120, 14, 12); crate(cr, 196, 120, 14, 12); crate(cr, 212, 122, 12, 10)
    crate(cr, 188, 109, 14, 11)
    cr.outline()
    cg = c.layer("unloaded-crates")
    crate(cg, 134, 150, 16, 14)
    cg.outline()
    bl = c.layer("ameron-blades")                                       # swords stood hilt-up, leaning
    sword(bl, 151, 139, -1); sword(bl, 157, 137, 0); sword(bl, 162, 140, 1)
    bl.outline()
    oc = c.layer("opened-crate")
    oc.rect(150, 150, 16, 14, P.earth.oak).frame(150, 150, 16, 14, P.earth.wood)
    oc.rect(150, 150, 16, 2, P.earth.wood)
    stamp(oc, 158, 157)
    oc.outline()
    ly = c.layer("ameron-blade-lid")                                    # one sword laid on the closed crate
    ly.rect(131, 147, 2, 2, P.ameron.gold).rect(133, 147, 4, 2, P.earth.leather)
    ly.rect(137, 145, 1, 6, INK)
    ly.rect(138, 147, 12, 2, P.stone.light).rect(138, 147, 12, 1, P.stone.bone).dot(150, 148, P.stone.light)
    ly.outline()
    # soldiers at the gate, porter, children
    sol = figure("soldier", 36, 54)
    c.place(sol, 246, 132, prefix="ameron-soldier1", anchor="feet")
    c.place(sol.flipped(), 280, 132, prefix="ameron-soldier2", anchor="feet")
    por = recolored(figure("porter", 60, 90), {"#d9822b": P.earth.oak, "#a96521": P.earth.wood})
    por = haired(por, HAIR_DARK)
    c.place(por, 118, 174, prefix="porter", anchor="feet")
    x0, y0, x1, y1 = part_box(por, "box", 118, 174)
    stl = c.layer("porter-crate-star")
    stamp(stl, (x0 + x1) // 2, (y0 + y1) // 2)
    ka = figure("child_a2", 40, 56)
    kb = figure("child_b", 40, 56)
    c.place(ka, 30, 166, prefix="child1", anchor="feet")
    c.place(kb, 78, 162, prefix="child2", anchor="feet")
    return c


# ------------------------------------------------------------------------------------------------
def wall_segment(c, name, x0, x1, base, h, merlon, stone=None):
    stone = stone or P.stone.light
    l = c.layer(name)
    l.rect(x0, base - h, x1 - x0, h, stone)
    course = max(3, h // 4)
    for yy in range(base - h + course, base, course):
        l.rect(x0, yy, x1 - x0, 1, P.stone.mid)
        off = 0 if (yy // course) % 2 else merlon
        for k in range(x0 + off, x1, merlon * 2):
            l.rect(k, yy - course + 1, 1, course - 1, P.stone.mid)
    for k in range(x0, x1, merlon * 2):
        l.rect(k, base - h - merlon, merlon, merlon, stone)
    l.shade()
    l.rect(x0, base - h, 2, h, lighter(stone))
    l.outline()
    return l


def tp3_s2():
    c = Canvas(320, 180)
    sky(c)
    far_land(c, seed=17)
    grass(c, top=104, seed=19)
    rd = c.layer("road")
    rd.poly([(176, 104), (184, 104), (196, 140), (214, 180), (150, 180), (164, 140)], P.earth.tan)
    rd.poly([(180, 104), (184, 104), (196, 140), (214, 180), (194, 180), (182, 140)], P.earth.oak)
    # far wall: Lowmere, on the ridge; its watch looks east along its own stretch
    w_far = haired(figure("watchman", 12, 18, flip=True), HAIR_GREY)    # faces west, away from the road
    c.place(w_far, 116, 101, prefix="watch-lowmere", anchor="feet")
    wall_segment(c, "wall-lowmere", 98, 160, 106, 7, 2)
    banner(c, "banner-lowmere", 152, 78, 22, P.terrazone.lowmere, P.terrazone.lowmere_trim, None, w=8, hgt=10)
    # middle wall: Franiona, left of the road; its watch looks west
    # (huts are sized to the watchmen: a door is about head-to-knee on a person)
    fh = c.layer("franiona-hut")
    HX, HB = 8, 124                                                   # hut left, ground line behind the wall
    fh.rect(HX, HB - 30, 34, 30, P.earth.oak)
    for yy in range(HB - 28, HB, 4):
        fh.rect(HX, yy, 34, 1, P.earth.wood)
    fh.rect(HX + 9, HB - 24, 10, 24, P.earth.darkest)
    fh.rect(HX + 25, HB - 22, 5, 5, P.earth.darkest)
    fh.poly([(HX - 5, HB - 28), (HX + 17, HB - 48), (HX + 39, HB - 28)], P.terrazone.franiona)
    fh.poly([(HX + 17, HB - 48), (HX + 39, HB - 28), (HX + 26, HB - 28)], darker(P.terrazone.franiona))
    for yy in range(HB - 44, HB - 28, 3):
        fh.rect(HX - 3, yy, 40, 1, darker(P.terrazone.franiona, 0.86))
    roofshape = Canvas(320, 180).layer("t").poly(
        [(HX - 5, HB - 28), (HX + 17, HB - 48), (HX + 39, HB - 28)], "#000").px
    fh.px = {p: v for p, v in fh.px.items() if p[1] >= HB - 28 or p in roofshape}
    fh.outline()
    w_mid = haired(figure("watchman", 22, 33, flip=True), HAIR_MID)     # faces west along its own wall
    c.place(w_mid, 64, 125, prefix="watch-franiona", anchor="feet")
    wall_segment(c, "wall-franiona", 0, 134, 142, 18, 4)
    banner(c, "banner-franiona", 44, 84, 42, P.terrazone.franiona, P.terrazone.franiona_trim, None, w=10, hgt=14)
    # near wall: Hartmark, the foreground right; its watch looks east, away from the gap
    hut = c.layer("hartmark-hut")
    hut.rect(272, 108, 44, 44, P.earth.oak)
    for yy in range(110, 152, 4):
        hut.rect(272, yy, 44, 1, P.earth.wood)
    hut.rect(282, 118, 13, 34, P.earth.darkest)
    hut.rect(301, 120, 8, 7, P.earth.darkest)
    hut.poly([(266, 110), (294, 84), (322, 110)], P.terrazone.hartmark)
    hut.poly([(294, 84), (322, 110), (306, 110)], darker(P.terrazone.hartmark))
    hut.rect(292, 81, 5, 4, P.terrazone.hartmark_trim)                       # carved drake-head finial
    hut.outline()
    w_near = haired(figure("watchman", 34, 50), HAIR_DARK)               # faces east along its own wall
    c.place(w_near, 246, 154, prefix="watch-hartmark", anchor="feet")
    wall_segment(c, "wall-hartmark", 204, 320, 178, 26, 5)
    banner(c, "banner-hartmark", 205, 70, 84, P.terrazone.hartmark, P.terrazone.hartmark_trim, None, w=10, hgt=20)
    # foreground: stones in the open gap that nobody watches
    st = c.layer("stones")
    for (x, y, w) in ((150, 160, 9), (236, 176, 7), (168, 176, 8), (140, 150, 6)):
        st.ellipse(x, y, w / 2, w / 3, P.stone.light)
    st.shade().outline()
    return c


SCENES = {"tp3-scene": tp3_scene, "tp3-bold": tp3_bold, "tp3-s1": tp3_s1, "tp3-s2": tp3_s2}

if __name__ == "__main__":
    names = sys.argv[1:] or list(SCENES)
    for n in names:
        out = SCENES[n]().save(OUT / f"{n}.svg")
        print(out, f"{Path(out).stat().st_size / 1024:.0f} KB")
