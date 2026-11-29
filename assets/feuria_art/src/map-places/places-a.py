#!/usr/bin/env python3
"""Feuria map places, unit "places-a": three towns, stables, windmills, academy, aether works, mine.

Each place is its own small, transparent SVG in 3/4 "strategy map icon" view, standing on the bottom
row, light from the top-left, 1px charcoal outline per building. All pieces share one scale:
a small house is about 6-9 px wide with a 3 px wall, so they sit together on the 400x180 map later.
Nothing is placed on the map here.

Layers (each its own <g id>, so Teo can edit them):
  ground   : a faint trodden-earth patch under towns (hide it if the map already has ground)
  <building>: one layer per building, outlined
  orb-windows / aether-glow / forge-fire / smoke: lights and effects on their own layers, so a state
             (cold homes, dark workshops) can switch them off

Run:  feuria_art/.venv/bin/python feuria_art/src/map-places/places-a.py
Out:  feuria_art/out/map-places/<name>.svg
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, darker, lighter, mix  # noqa: E402

OUT = ROOT / "feuria_art" / "out" / "map-places"
OUTLINE = P.ink.outline

# shared tones ---------------------------------------------------------------------------------
ORB = P.warm.orb
ORB_HI = P.warm.orb_glow
DOOR = P.earth.darkest
TIMBER = P.earth.brown
SMOKE = P.stone.chalk
SMOKE_D = P.stone.pale


def house(L, x, base, w, h, rh, d, wall, roof, side=None, gable=None, overhang=1):
    """3/4-view house: long front wall facing the viewer, gable end on the right (in shade).

    x      : left edge of the front wall      base: bottom row of the walls
    w, h   : front wall width / height        rh  : roof height in rows (eave row included)
    d      : depth = width of the gable end   wall/roof: base colours
    Returns a dict of useful points (wall box) for windows and doors.
    """
    side = side or darker(wall, 0.8)
    gable = gable or darker(wall, 0.72)
    top = base - h + 1
    L.rect(x, top, w, h, wall)                           # lit front wall
    L.rect(x + w, top, d, h, side)                       # shaded gable-end wall
    # gable triangle over the end wall, peak in its middle
    for i in range(1, rh + 1):
        y = top - i
        inset = round(i * (d / 2) / rh)
        L.rect(x + w + inset, y, max(1, d - 2 * inset), 1, gable)
    # front roof slope: parallelogram from the eave up to the ridge, leaning to the gable peak
    for i in range(rh):
        y = top - 1 - i
        x0 = x - overhang + round(i * (d / 2 + overhang) / rh)
        x1 = x + w - 1 + round(i * (d / 2) / rh)
        c = roof if i < rh - 1 else lighter(roof, 1.12)  # ridge row catches the light
        if i == 0:
            c = darker(roof, 0.82)                       # eave row in shadow
        L.rect(x0, y, x1 - x0 + 1, 1, c)
    return dict(x=x, top=top, w=w, h=h, base=base, ridge=top - rh, d=d)


def windows(L, hs, xs, row=None, c=ORB, hi=None):
    """Orb windows on a house front: xs relative to the wall's left edge."""
    y = hs["top"] + (1 if row is None else row)
    for i in xs:
        L.dot(hs["x"] + i, y, c)
        if hi:
            L.dot(hs["x"] + i, y, hi)


def door(L, hs, i, c=DOOR, tall=2):
    for k in range(tall):
        L.dot(hs["x"] + i, hs["base"] - k, c)


def timber_frame(L, hs, xs, c=TIMBER):
    """Vertical timber posts and a beam on a front wall (Hartmark half-timbering)."""
    for i in xs:
        L.rect(hs["x"] + i, hs["top"], 1, hs["h"], c)
    L.rect(hs["x"], hs["top"], hs["w"], 1, c)


def puff(L, x, y):
    L.dot(x, y, SMOKE).dot(x + 1, y, SMOKE_D).dot(x, y - 1, SMOKE_D)


def ground(c, cx, base, rx, color=None):
    """Soft earth patch the buildings stand on (no outline: it is ground)."""
    g = c.layer("ground")
    color = color or mix(P.green.field, P.earth.tan, 0.55)
    g.ellipse(cx, base - 1.5, rx, 2.6, color)
    return g


# ===================================================================================================
def town_hartmark():
    c = Canvas(24, 20)
    W_ = P.earth.parchment
    R = P.terrazone.hartmark
    ground(c, 12, 19, 11.5)

    back = c.layer("house-back")
    hb = house(back, 4, 11, 7, 3, 4, 4, W_, R)
    timber_frame(back, hb, [0, 3, 6]); back.outline()

    forge = c.layer("forge")                         # stone forge with a tall chimney
    fg = house(forge, 15, 13, 5, 3, 3, 2, P.stone.pale, darker(R, 0.8))
    forge.rect(fg["x"] + 3, 4, 2, fg["ridge"] - 4 + 2, P.stone.light)   # chimney
    forge.rect(fg["x"] + 4, 4, 1, fg["ridge"] - 4 + 2, P.stone.mid)
    forge.outline()
    fire = c.layer("forge-fire")
    fire.dot(fg["x"] + 3, 4, P.warm.ember_hot).dot(fg["x"] + 4, 4, P.warm.ember)
    fire.rect(fg["x"] + 1, fg["base"] - 1, 2, 2, P.warm.ember_hot).dot(fg["x"] + 1, fg["base"] - 1, P.ambio.flame_core)
    smoke = c.layer("smoke")
    puff(smoke, fg["x"] + 4, 2); smoke.dot(fg["x"] + 6, 0, SMOKE_D)

    left = c.layer("house-left")
    hl = house(left, 1, 17, 6, 3, 3, 3, W_, R)
    timber_frame(left, hl, [0, 5]); left.outline()

    front = c.layer("house-front")
    hf = house(front, 9, 18, 8, 3, 4, 4, W_, lighter(R, 1.05))
    timber_frame(front, hf, [0, 4, 7]); front.outline()

    win = c.layer("orb-windows")
    windows(win, hb, [1, 4], hi=None); windows(win, hb, [2], c=ORB_HI)
    windows(win, hl, [2, 4])
    windows(win, hf, [2, 5])
    d = c.layer("doors")
    door(d, hl, 1); door(d, hf, 6); door(d, hb, 5, tall=1)
    return c


def town_franiona():
    c = Canvas(24, 20)
    R = P.terrazone.franiona
    STONE = P.stone.chalk
    ground(c, 12, 19, 11.5, mix(P.green.field_light, P.earth.tan, 0.5))

    gran = c.layer("granary")                       # round stone granary with a conical wheat roof
    gx, gb = 16, 14
    gran.rect(gx, gb - 5, 6, 6, P.earth.parchment)
    gran.rect(gx + 4, gb - 5, 2, 6, darker(P.earth.parchment, 0.82))
    gran.rect(gx, gb - 3, 6, 1, P.earth.tan)           # stone band
    gran.poly([(gx - 1, gb - 5), (gx + 7, gb - 5), (gx + 3, gb - 11)], R)
    gran.poly([(gx + 3, gb - 5), (gx + 7, gb - 5), (gx + 3, gb - 11)], darker(R, 0.82))
    gran.rect(gx + 2, gb - 12, 1, 1, P.earth.wood)      # finial
    gran.rect(gx + 2, gb - 1, 2, 2, DOOR)              # granary door
    gran.outline()

    back = c.layer("house-back")
    hb = house(back, 3, 11, 8, 2, 3, 4, STONE, R)
    back.outline()

    left = c.layer("house-left")
    hl = house(left, 1, 17, 7, 2, 3, 3, STONE, R)
    left.outline()

    front = c.layer("house-front")
    hf = house(front, 11, 18, 7, 2, 3, 4, STONE, lighter(R, 1.04))
    front.outline()

    sheaf = c.layer("wheat-sheaf")                   # one bound sheaf by the granary
    sheaf.grid(["y.y",
                "yyy",
                "bbb",
                "yYy"], 20, 15,
               {"y": P.terrazone.franiona, "Y": darker(P.terrazone.franiona, 0.82), "b": P.earth.brown})
    sheaf.dot(21, 15, P.warm.orb)
    sheaf.outline()

    win = c.layer("orb-windows")
    windows(win, hb, [1, 6], row=0); windows(win, hl, [4], row=0); windows(win, hf, [1, 4], row=0)
    d = c.layer("doors")
    door(d, hb, 3, tall=1); door(d, hl, 1); door(d, hf, 6)
    return c


def town_lowmere():
    c = Canvas(24, 20)
    R = P.terrazone.lowmere
    W_ = P.terrazone.lowmere_trim
    ground(c, 12, 19, 11.5)

    hall = c.layer("weavers-hall")                   # long hall with tall loom windows
    wh = house(hall, 3, 12, 12, 4, 4, 4, W_, R)
    hall.outline()

    cloth = c.layer("drying-cloth")                  # dyed cloth hung out to dry by the hall
    cloth.rect(19, 5, 1, 8, P.earth.wood).rect(23, 5, 1, 8, P.earth.wood).rect(19, 5, 5, 1, P.earth.oak)
    cloth.rect(20, 6, 1, 3, P.terrazone.hartmark).rect(21, 6, 1, 4, R).rect(22, 6, 1, 3, P.terrazone.franiona)

    right = c.layer("house-right")
    hr = house(right, 16, 16, 5, 3, 3, 3, W_, lighter(R, 1.05))
    right.outline()

    left = c.layer("house-left")
    hl = house(left, 1, 18, 6, 3, 3, 3, W_, R)
    left.outline()

    mid = c.layer("house-front")
    hm = house(mid, 9, 18, 5, 3, 3, 3, mix(W_, P.earth.tan, 0.3), lighter(R, 1.08))
    mid.outline()

    win = c.layer("loom-windows")                    # tall windows of the hall, orb-lit
    for i in (1, 4, 7, 10):
        win.rect(wh["x"] + i, wh["top"] + 1, 1, 2, ORB)
    win.dot(wh["x"] + 4, wh["top"] + 1, ORB_HI)
    ow = c.layer("orb-windows")
    windows(ow, hr, [2]); windows(ow, hl, [3, 5]); windows(ow, hm, [1])
    d = c.layer("doors")
    door(d, hl, 1); door(d, hm, 3); door(d, hr, 4, tall=1)
    return c


def stables():
    c = Canvas(22, 14)
    R = P.terrazone.hartmark
    WOOD = P.earth.wood
    ground(c, 11, 13, 10.5)

    st = c.layer("stable")
    sh = house(st, 1, 12, 12, 4, 4, 4, P.earth.oak, R)
    st.rect(sh["x"], sh["top"], sh["w"], 1, WOOD)    # top beam
    st.outline()

    head = c.layer("drake-head")                     # carved drake head on the gable peak, gold trim
    G, Gd = P.terrazone.hartmark_trim, darker(P.terrazone.hartmark_trim, 0.78)
    px, py = sh["x"] + sh["w"] + 2, sh["ridge"] - 1  # gable peak
    head.grid(["h.....",
               ".GGG..",
               ".GeGGG",
               "..GdDd",
               "..G..."], px - 2, py - 3, {"G": G, "h": Gd, "d": Gd, "D": P.earth.rust, "e": P.earth.darkest})
    head.outline()

    doors = c.layer("stall-doors")                   # row of open stall doors, a drake inside one
    for i in (1, 4, 7, 10):
        doors.rect(sh["x"] + i, sh["top"] + 1, 2, 3, P.earth.darkest)
        doors.dot(sh["x"] + i, sh["top"] + 1, P.earth.dark)
    doors.dot(sh["x"] + 5, sh["top"] + 2, P.green.moss)          # a drake looking out
    win = c.layer("orb-windows")
    win.dot(sh["x"] + sh["w"] + 1, sh["top"] + 1, ORB).dot(sh["x"] + sh["w"] + 2, sh["top"] + 1, ORB)

    fence = c.layer("paddock-fence")                 # small paddock rail beside the stable
    for fx in (18, 21):
        fence.rect(fx, 10, 1, 3, P.earth.brown)
    fence.rect(18, 10, 4, 1, P.earth.oak).rect(18, 11, 4, 1, darker(P.earth.oak, 0.85))
    return c


def windmill(L, x, base, s, sails_c, tower_c, cap_c):
    """Windmill: tapered tower, gold cap, four sails as an X centred on the cap."""
    th = 5 + s
    L.poly([(x, base + 1), (x + 5, base + 1), (x + 4, base - th + 1), (x + 1, base - th + 1)], tower_c)
    L.poly([(x + 3, base + 1), (x + 5, base + 1), (x + 4, base - th + 1), (x + 3, base - th + 1)],
           darker(tower_c, 0.82))
    cy = base - th
    L.rect(x, cy - 1, 5, 2, cap_c).rect(x + 1, cy - 2, 3, 1, lighter(cap_c, 1.1))
    L.rect(x + 3, cy - 1, 2, 2, darker(cap_c, 0.82))
    L.dot(x + 2, base, P.earth.darkest).dot(x + 2, base - 1, P.earth.darkest)
    return x + 2, cy - 1


def sails(L, cx, cy, r, c):
    for k in range(1, r + 1):
        for sx, sy in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
            L.dot(cx + sx * k, cy + sy * k, c)
    # cloth on one side of each arm
    for k in range(2, r + 1):
        L.dot(cx + k + 1, cy - k, P.earth.parchment_light)
        L.dot(cx - k - 1, cy + k, P.earth.parchment_light)
        L.dot(cx - k, cy - k - 1, P.earth.parchment_light)
        L.dot(cx + k, cy + k + 1, P.earth.parchment_light)
    L.dot(cx, cy, P.earth.dark)


def windmills():
    c = Canvas(22, 16)
    ground(c, 11, 15, 10.5, mix(P.green.field_light, P.earth.tan, 0.5))
    back = c.layer("windmill-back")
    cx, cy = windmill(back, 13, 11, 1, P.earth.wood, P.earth.parchment, P.terrazone.franiona)
    back.outline()
    bs = c.layer("sails-back")
    sails(bs, cx, cy, 4, P.earth.brown)
    front = c.layer("windmill-front")
    cx2, cy2 = windmill(front, 4, 14, 3, P.earth.wood, P.earth.parchment, P.terrazone.franiona)
    front.outline()
    fs = c.layer("sails-front")
    sails(fs, cx2, cy2, 5, P.earth.brown)
    win = c.layer("orb-windows")
    win.dot(cx2, cy2 + 4, ORB)
    return c


def academy():
    c = Canvas(14, 24)
    STONE = P.stone.bone
    R = P.terrazone.lowmere
    glow = c.layer("aether-halo")                    # faint aether light around the spire tip
    glow.grid(["..a.a..",
               ".a...a.",
               "a.....a",
               ".a...a."], 4, 0, {"a": P.aether.glow})

    wing = c.layer("wing")
    wh = house(wing, 1, 22, 5, 3, 3, 2, P.stone.chalk, R)
    wing.outline()

    tw = c.layer("tower")
    x0, top, base = 5, 8, 23
    tw.rect(x0, top, 5, base - top + 1, STONE)
    tw.rect(x0 + 3, top, 2, base - top + 1, P.stone.chalk)          # shaded side
    tw.rect(x0 + 4, top, 1, base - top + 1, P.stone.pale)
    for y in (12, 17):                                               # string courses
        tw.rect(x0, y, 5, 1, P.stone.chalk).rect(x0 + 3, y, 2, 1, P.stone.pale)
    tw.rect(x0 - 1, top - 1, 7, 2, P.stone.chalk)                    # parapet
    tw.dot(x0 - 1, top - 2, P.stone.chalk).dot(x0 + 1, top - 2, P.stone.chalk)
    tw.dot(x0 + 3, top - 2, P.stone.pale).dot(x0 + 5, top - 2, P.stone.pale)
    tw.poly([(x0, top - 2), (x0 + 5, top - 2), (x0 + 2.5, top - 7)], R)    # slate spire
    tw.poly([(x0 + 2.5, top - 2), (x0 + 5, top - 2), (x0 + 2.5, top - 7)], darker(R, 0.8))
    tw.dot(x0 + 2, top - 8, P.aether.crystal)
    tw.outline()

    ae = c.layer("aether-glow")                      # aether-lit windows and the crystal tip
    ae.dot(x0 + 2, top - 8, P.aether.glow)
    ae.rect(x0 + 1, top + 1, 1, 2, P.aether.light).dot(x0 + 1, top + 1, P.aether.glow)
    ae.rect(x0 + 1, 14, 1, 2, P.aether.light)
    ae.rect(x0 + 3, top + 1, 1, 2, P.aether.crystal)
    d = c.layer("doors")
    d.rect(x0 + 1, base - 2, 2, 3, DOOR).dot(x0 + 1, base - 2, P.earth.dark)
    ow = c.layer("orb-windows")
    windows(ow, wh, [2])
    return c


def aether_works():
    c = Canvas(24, 18)
    ground(c, 12, 17, 11.5)
    R = P.terrazone.hartmark

    w1 = c.layer("workshop-old-1")                   # old timber workshop, behind
    h1 = house(w1, 1, 11, 6, 3, 3, 3, P.earth.parchment, R)
    timber_frame(w1, h1, [0, 5])
    w1.rect(h1["x"] + 2, h1["ridge"] - 2, 2, 4, P.stone.light).rect(h1["x"] + 3, h1["ridge"] - 2, 1, 4, P.stone.mid)
    w1.outline()

    w2 = c.layer("workshop-old-2")                   # old stone workshop, in front
    h2 = house(w2, 3, 17, 6, 3, 3, 3, P.stone.pale, darker(R, 0.9))
    w2.rect(h2["x"] + 7, h2["ridge"] - 2, 2, 4, P.stone.light).rect(h2["x"] + 8, h2["ridge"] - 2, 1, 4, P.stone.mid)
    w2.outline()

    tall = c.layer("aether-works")                  # tall dark-stone works, crowned by a coil
    tx, tb = 15, 17
    th = house(tall, tx, tb, 5, 11, 2, 2, P.stone.mid, P.stone.dark)
    for y in (th["top"] + 4, th["top"] + 8):
        tall.rect(tx, y, 5, 1, darker(P.stone.mid, 0.88))             # stone courses
    tall.outline()
    cx = tx + 3                                                       # coil sits on the ridge

    coil = c.layer("aether-coil")                    # softly glowing coil of light
    top = th["ridge"] - 4
    coil.grid([".g.",
               "lCl",
               "Cgl",
               "lCC"], cx - 1, top,
              {"g": P.aether.glow, "l": P.aether.light, "C": P.aether.crystal})
    coil.outline(P.aether.crystal_deep)
    halo = c.layer("aether-halo")                    # a few motes of aether light
    halo.grid(["a.....a",
               ".......",
               ".a...a."], cx - 3, top + 1, {"a": P.aether.glow})

    ae = c.layer("aether-windows")                   # tall glass windows full of aether light
    ae.rect(tx + 1, th["top"] + 1, 2, 3, P.aether.light).rect(tx + 1, th["top"] + 1, 2, 1, P.aether.glow)
    ae.rect(tx + 1, th["top"] + 5, 2, 2, P.aether.light).dot(tx + 2, th["top"] + 6, P.aether.crystal)
    ae.rect(tx + 5, th["top"] + 2, 1, 2, P.aether.crystal)

    smoke = c.layer("smoke")
    puff(smoke, h1["x"] + 3, h1["ridge"] - 3); smoke.dot(h1["x"] + 4, h1["ridge"] - 5, SMOKE_D)
    puff(smoke, h2["x"] + 8, h2["ridge"] - 3); smoke.dot(h2["x"] + 9, h2["ridge"] - 5, SMOKE_D)

    win = c.layer("orb-windows")
    windows(win, h1, [2, 4]); windows(win, h2, [1, 4])
    d = c.layer("doors")
    door(d, h2, 2); d.rect(tx + 2, tb - 2, 2, 3, DOOR)
    return c


def mine():
    c = Canvas(16, 12)
    hill = c.layer("hillside")                       # grassy hill shoulder, shaded lower-right
    hill.poly([(0, 12), (1, 8), (3, 4), (6, 2), (9, 2), (12, 5), (14, 9), (15, 12)], P.green.leaf)
    hill.poly([(9, 2), (12, 5), (14, 9), (15, 12), (11, 12), (11, 6)], P.green.forest)
    hill.rect(5, 2, 4, 1, P.green.field)
    hill.rect(3, 4, 2, 1, P.green.field)
    for x, y, col in ((3, 7, P.stone.light), (12, 8, P.stone.mid), (2, 10, P.stone.mid), (8, 3, P.earth.wood)):
        hill.dot(x, y, col)
    hill.outline()

    spoil = c.layer("spoil-heap")                    # grey spoil spilled from the mine
    spoil.poly([(9, 12), (11, 10), (16, 12)], P.stone.mid)
    spoil.rect(11, 11, 3, 1, P.stone.light)

    ent = c.layer("mine-entrance")                   # timber-framed dark mouth
    ent.rect(4, 6, 6, 1, P.earth.oak)                # lintel
    ent.rect(4, 7, 1, 5, P.earth.wood).rect(9, 7, 1, 5, P.earth.brown)
    ent.rect(5, 7, 4, 5, P.earth.darkest)
    ent.rect(5, 7, 4, 1, P.stone.black)
    ent.outline()

    rail = c.layer("rails")
    rail.rect(5, 11, 11, 1, P.stone.dark)

    cart = c.layer("ore-cart")
    cart.grid([".olp.",
               "BWWWB",
               ".BBB.",
               ".k.k."], 10, 7, {"o": P.stone.light, "l": P.stone.pale, "p": P.stone.mid,
                                "W": P.earth.wood, "B": P.earth.brown, "k": P.stone.black})
    cart.outline()
    lamp = c.layer("orb-lamp")
    lamp.dot(3, 7, ORB).dot(3, 8, P.earth.dark)
    return c


PIECES = {
    "place-town-hartmark": town_hartmark,
    "place-town-franiona": town_franiona,
    "place-town-lowmere": town_lowmere,
    "place-stables": stables,
    "place-windmills": windmills,
    "place-academy-of-lutes": academy,
    "place-aether-works": aether_works,
    "place-mine": mine,
}

if __name__ == "__main__":
    for name, fn in PIECES.items():
        print(fn().save(OUT / f"{name}.svg"))
