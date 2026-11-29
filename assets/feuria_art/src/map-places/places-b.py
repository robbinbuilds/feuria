#!/usr/bin/env python3
"""Feuria map places, unit "places-b": harbour, bridge, road, square, watchtower, beacons,
and the two foreign port cities (Ameron, Qinara).

Small 3/4 strategy-map icons, transparent, light from the top-left, standing on the bottom row.
Each element is its own SVG; nothing is placed on the map here.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/map-places/places-b.py
Out:  feuria_art/out/map-places/place-*.svg
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, darker, lighter, mix  # noqa: E402

OUT = ROOT / "feuria_art" / "out" / "map-places"
INK = P.ink.outline


# --- shared bits -------------------------------------------------------------------------------
def water_patch(c, name, x, y, w, h, seed=0):
    """A small irregular patch of harbour water (no ink outline, deep-water edge instead)."""
    wl = c.layer(name)
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            edge = (xx == x or xx == x + w - 1)
            if edge and (yy + seed) % 3 == 0:
                continue
            wl.dot(xx, yy, P.water.sea)
    for yy in range(y, y + h):                       # deep tone toward the bottom
        if yy >= y + h - 1:
            for xx in range(x, x + w):
                if (xx, yy) in wl.px:
                    wl.px[(xx, yy)] = P.water.deep
    for i, xx in enumerate(range(x + 2, x + w - 2, 5)):     # small foam ripples
        wl.dot(xx + (i % 2), y + 1 + (i % 2), P.water.foam)
        wl.dot(xx + 1 + (i % 2), y + 1 + (i % 2), P.water.shallow)
    return wl


def quay(c, name, x, y, w, top=2, face=2):
    """Stone quay: light top surface, darker front face with mortar joints."""
    q = c.layer(name)
    q.rect(x, y, w, top, P.stone.pale)
    q.rect(x, y + top, w, face, P.stone.mid)
    for xx in range(x + 1, x + w, 3):
        q.dot(xx + (0 if xx % 2 else 1), y + top + face - 1, P.stone.dark)
    q.rect(x, y, w, 1, P.stone.chalk)
    q.rect(x + w - 1, y, 1, top + face, P.stone.dark)
    q.outline()
    return q


def crate(L, x, y, col=None, w=3, h=3):
    col = col or P.earth.oak
    L.rect(x, y, w, h, col)
    L.rect(x, y, w, 1, lighter(col))
    L.rect(x + w - 1, y + 1, 1, h - 1, darker(col))
    return L


def banner(L, x, y, col, trim, pole=6):
    """Tiny banner on a pole: pole at x from y down `pole` px, cloth 2x3 to the right."""
    L.rect(x, y, 1, pole, P.earth.dark)
    L.rect(x + 1, y, 2, 3, col)
    L.dot(x + 2, y + 2, darker(col))
    L.dot(x + 1, y, trim)
    return L


# --- 1. harbour 26x16 ------------------------------------------------------------------------------
def harbour():
    c = Canvas(26, 16)
    water_patch(c, "water", 0, 12, 26, 4, seed=1)
    quay(c, "quay", 1, 9, 23, top=2, face=2)
    # piles under the quay end (pier reaching into the water)
    piles = c.layer("piles")
    for xx in (5, 11, 17):
        piles.rect(xx, 13, 1, 2, P.earth.dark)

    hut = c.layer("harbour-master-hut")
    hut.rect(2, 5, 7, 5, P.earth.wood)                 # timber walls
    hut.rect(2, 5, 7, 1, P.earth.oak)
    hut.rect(8, 6, 1, 4, P.earth.brown)                # shaded right edge
    hut.poly([(1, 5), (5, 1), (6, 1), (10, 5)], P.terrazone.lowmere)   # slate roof
    hut.line(2, 4, 5, 1, lighter(P.terrazone.lowmere))
    hut.line(6, 2, 9, 4, darker(P.terrazone.lowmere))
    hut.rect(4, 7, 2, 3, P.earth.darkest)              # door
    hut.dot(7, 7, P.warm.orb)                          # lit window (orb light)
    hut.outline()

    crates = c.layer("crates")
    crate(crates, 11, 6, P.earth.oak)
    crate(crates, 14, 6, P.earth.wood)
    crate(crates, 12, 3, P.earth.tan)
    crates.outline()

    crane = c.layer("crane")
    crane.rect(19, 2, 1, 7, P.earth.wood)              # mast
    crane.rect(18, 7, 3, 2, P.earth.brown)             # foot
    crane.rect(17, 1, 8, 1, P.earth.oak)               # jib reaching over the quay end
    crane.rect(17, 2, 2, 1, P.stone.dark)              # counterweight
    crane.line(20, 3, 21, 2, P.earth.brown)            # brace
    crane.outline()
    rope = c.layer("crane-rope")
    rope.rect(23, 2, 1, 3, P.earth.tan)
    load = c.layer("crane-load")
    crate(load, 22, 5, P.earth.oak, 3, 2)
    load.outline()
    return c


# --- 2. bridge 22x10 -----------------------------------------------------------------------------
def bridge():
    c = Canvas(22, 10)
    w = c.layer("water")
    w.rect(4, 8, 14, 2, P.water.sea)
    w.rect(4, 9, 14, 1, P.water.deep)
    w.dot(8, 8, P.water.foam).dot(13, 8, P.water.shallow)

    b = c.layer("stone-bridge")
    b.poly([(1, 10), (1, 7), (5, 4), (17, 4), (21, 7), (21, 10)], P.stone.light)
    b.rect(1, 5, 20, 1, P.stone.light)
    b.erase(0, 0, 22, 4)
    # arch opening
    arch = [(x, y) for (x, y) in list(b.px)
            if ((x + 0.5 - 11) / 6.0) ** 2 + ((y + 0.5 - 10.5) / 4.0) ** 2 <= 1]
    for p in arch:
        del b.px[p]
    b.shade()
    # deck top and stone courses
    b.rect(5, 4, 12, 1, P.stone.chalk)
    b.line(2, 6, 4, 4, P.stone.chalk)
    for (x, y) in list(b.px):
        if y == 6 and x % 3 == 0 and b.px[(x, y)] == P.stone.light:
            b.px[(x, y)] = P.stone.mid
    b.outline()
    shadow = c.layer("arch-shadow")
    for (x, y) in arch:
        if y <= 7 and (x, y - 1) in b.px:
            shadow.dot(x, y, P.water.deep)

    for name, x, col, trim in (("banner-hartmark", 6, P.terrazone.hartmark, P.terrazone.hartmark_trim),
                               ("banner-franiona", 10, P.terrazone.franiona, P.terrazone.franiona_trim),
                               ("banner-lowmere", 14, P.terrazone.lowmere, P.terrazone.lowmere_trim)):
        banner(c.layer(name), x, 0, col, trim, pole=4)    # poles stand on the deck (y=4)
    return c


# --- 3. road 32x8 ----------------------------------------------------------------------------------
def road_top(x):
    """Top row of the road band: a gentle one-pixel sway."""
    return 4 if 8 <= x <= 19 else 3


def road():
    c = Canvas(32, 8)
    verge = c.layer("verge")
    r = c.layer("road")
    for x in range(32):
        top = road_top(x)
        r.rect(x, top, 1, 3, P.earth.tan)                # packed earth
        r.dot(x, top + 3, P.earth.oak)                   # lower edge (shadow side)
        if x % 5 == 2:
            verge.dot(x, top - 1, P.green.leaf)          # grass tufts on the upper verge
        if x % 6 == 4 and top + 4 < 8:
            verge.dot(x, top + 4, P.green.forest)
    for x in range(1, 31, 2):                            # worn cobbles in the middle band
        yy = road_top(x) + 1 + (x // 2) % 2
        r.dot(x, yy, P.stone.chalk)
        if (x // 2) % 3 == 0:
            r.dot(x + 1, yy, P.stone.pale)
    for x in range(0, 32, 3):                            # sunlit upper rut
        r.dot(x, road_top(x), P.earth.parchment)
    ms = c.layer("milestone")                            # stands on the upper verge
    ms.grid([".a.",
             "abc",
             "adc",
             "ccc"], 27, 0, {"a": P.stone.bone, "b": P.stone.chalk, "c": P.stone.light, "d": P.stone.mid})
    ms.outline()
    ms.erase(0, 4, 32, 4)
    ms.rect(26, 4, 5, 1, P.earth.oak)                    # its shadow on the road
    return c


# --- 4. square 22x16 -------------------------------------------------------------------------------
def square():
    c = Canvas(22, 16)
    pav = c.layer("paving")
    pav.ellipse(11, 10, 10.5, 5.6, P.stone.chalk)
    for (x, y) in list(pav.px):                          # flagstone joints
        if (x + 2 * y) % 5 == 0 and y % 2 == 1:
            pav.px[(x, y)] = P.stone.pale
    pav.shade()
    pav.outline(P.stone.mid)

    well = c.layer("well")                               # at the back-centre of the square
    well.rect(8, 9, 6, 2, P.stone.light)                 # stone ring, front face
    well.rect(8, 10, 6, 1, P.stone.mid)
    well.rect(9, 8, 4, 1, P.water.deep)                  # dark water inside the ring
    well.rect(8, 8, 1, 1, P.stone.pale).rect(13, 8, 1, 1, P.stone.pale)
    well.rect(8, 5, 1, 3, P.earth.wood).rect(13, 5, 1, 3, P.earth.wood)   # posts
    well.rect(7, 4, 8, 1, P.warm.russet)                 # little tiled roof
    well.rect(8, 3, 6, 1, P.warm.terracotta)
    well.rect(9, 6, 4, 1, P.earth.dark)                  # winch
    well.dot(11, 7, P.earth.tan)                         # rope
    well.outline()

    for name, x, awn, goods in (("stall-west", 2, P.warm.terracotta,
                                 (P.green.field, P.warm.orb_deep, P.season.leaf_orange)),
                                ("stall-east", 15, P.green.leaf,
                                 (P.terrazone.franiona, P.warm.russet, P.earth.tan))):
        s = c.layer(name)
        for i in range(5):                                                         # striped awning
            s.rect(x + i, 9, 1, 2, awn if i % 2 == 0 else P.earth.parchment_light)
        s.rect(x, 10, 5, 1, darker(awn))
        s.dot(x, 11, P.earth.dark).dot(x + 4, 11, P.earth.dark)                    # posts
        for i, g in enumerate(goods):
            s.dot(x + 1 + i, 11, g)                                                # goods on show
        s.rect(x, 12, 5, 2, P.earth.wood)                                          # counter
        s.rect(x, 12, 5, 1, P.earth.oak)
        s.dot(x + 4, 13, P.earth.brown)
        s.outline()
    return c


# --- 5. watchtower 10x20 ---------------------------------------------------------------------------
def watchtower():
    c = Canvas(10, 20)
    t = c.layer("tower")
    t.poly([(2, 19), (3, 8), (7, 8), (8, 19)], P.stone.light)
    t.rect(3, 8, 4, 11, P.stone.light)
    t.shade()
    for y in range(10, 18, 3):                           # stone courses
        t.dot(4, y, P.stone.mid)
        t.dot(6, y + 1, P.stone.mid)
    t.rect(4, 11, 1, 2, P.earth.darkest)                 # arrow slit
    t.rect(4, 16, 2, 3, P.earth.dark)                    # door
    t.rect(4, 16, 2, 1, P.earth.darkest)
    t.outline()

    top = c.layer("hoarding")                            # timber gallery on top
    top.rect(1, 5, 8, 3, P.earth.wood)
    top.rect(1, 5, 8, 1, P.earth.oak)
    top.rect(8, 6, 1, 2, P.earth.brown)
    top.dot(3, 6, P.earth.darkest).dot(6, 6, P.earth.darkest)          # lookout slots
    top.outline()

    fire = c.layer("signal-basket")                      # unlit iron basket with cold logs
    fire.grid(["b.b.b",
               "blwlb",
               ".bbb.",
               "..p.."], 2, 1, {"b": P.stone.black, "l": P.earth.brown, "w": P.earth.oak,
                                "p": P.stone.dark})
    fire.outline()

    flag = c.layer("pennant-lowmere")                    # eastern marches = Lowmere
    flag.rect(8, 1, 1, 4, P.earth.dark)
    flag.dot(9, 1, P.terrazone.lowmere).dot(9, 2, P.terrazone.lowmere_trim)
    return c


# --- 6. beacons 26x16 ------------------------------------------------------------------------------
def beacons():
    c = Canvas(26, 16)
    ridge = c.layer("ridge")
    ridge.poly([(0, 16), (2, 13), (6, 12), (9, 11), (12, 9), (15, 10), (18, 11), (21, 12), (24, 13), (26, 16)],
               P.green.leaf)
    ridge.shade()
    for (x, y) in list(ridge.px):                        # rocks and scrub on the lower slope
        if y >= 14 and (x * 5 + y) % 4 == 0:
            ridge.px[(x, y)] = P.stone.mid
        elif y >= 12 and (x * 3 + y * 2) % 7 == 0:
            ridge.px[(x, y)] = P.green.forest
    ridge.line(3, 13, 11, 9, P.green.field)              # sunlit top-left slope
    ridge.outline()

    for name, x, base in (("beacon-west", 3, 13), ("beacon-middle", 11, 10), ("beacon-east", 19, 12)):
        tw = c.layer(name)
        tw.rect(x + 1, base - 5, 3, 5, P.stone.light)    # stone pillar
        tw.rect(x + 3, base - 5, 1, 5, P.stone.mid)
        tw.rect(x + 1, base - 5, 1, 5, P.stone.pale)
        tw.dot(x + 2, base - 2, P.stone.mid)
        tw.grid(["blwlb",
                 ".bbb."], x, base - 7, {"b": P.stone.black, "l": P.earth.brown, "w": P.earth.oak})
        tw.outline()
    return c


# --- 7. port of Ameron 30x26 ------------------------------------------------------------------------
def ameron_tower(L, x, top, w, base, spire):
    """Tall angular tower: lit front face, dark side face, sharp spire with a gold tip."""
    m, d, g = P.ameron.main, P.ameron.dark, P.ameron.gold
    L.rect(x, top, w, base - top, m)
    L.rect(x + w - 1, top, 1, base - top, d)           # side face (shadow, right)
    L.rect(x, top, 1, base - top, P.ameron.light)       # lit left edge
    L.rect(x, top, w, 1, g)                             # gold cornice
    mid = x + (w - 1) / 2
    L.poly([(x, top), (mid + 0.5, top - spire), (x + w, top)], d)
    L.poly([(x, top), (mid + 0.5, top - spire), (mid + 0.5, top)], P.ameron.light)
    L.dot(int(mid), top - spire, g)                     # gold tip
    L.dot(int(mid), top - spire + 1, g)
    for yy in range(top + 2, base - 2, 3):              # tall lit windows
        for xx in range(x + 1, x + w - 1, 2):
            L.dot(xx, yy, P.warm.orb).dot(xx, yy + 1, P.warm.orb_deep)
    return L


def port_ameron():
    c = Canvas(30, 26)
    water_patch(c, "water", 0, 22, 30, 4, seed=2)
    quay(c, "quay", 1, 19, 28, top=1, face=2)

    back = c.layer("tower-back")
    ameron_tower(back, 18, 9, 5, 19, 5)
    back.outline()
    t1 = c.layer("tower-west")
    ameron_tower(t1, 3, 12, 5, 19, 4)
    t1.outline()
    t3 = c.layer("tower-east")
    ameron_tower(t3, 23, 13, 4, 19, 4)
    t3.outline()
    t2 = c.layer("tower-great")
    ameron_tower(t2, 10, 7, 7, 19, 6)
    t2.rect(12, 16, 3, 3, P.ameron.dark)                # great gate
    t2.rect(13, 16, 1, 1, P.ameron.gold)
    t2.outline()

    wall = c.layer("harbour-wall")
    wall.rect(1, 16, 28, 3, P.ameron.dark)
    wall.rect(1, 16, 28, 1, P.ameron.light)
    for xx in range(2, 29, 3):
        wall.dot(xx, 15, P.ameron.dark)                 # sharp crenels
    wall.erase(8, 15, 3, 4).erase(17, 15, 1, 4)
    wall.erase(3, 15, 5, 4).erase(10, 15, 7, 4).erase(18, 15, 5, 4).erase(23, 15, 4, 4)
    wall.outline()

    star = c.layer("star-banner")                       # gold eight-point star on an indigo pennant
    star.rect(13, 0, 1, 2, P.earth.dark)
    star.grid([".g.",
               "ggg",
               ".g."], 14, 0, {"g": P.ameron.gold})
    return c


# --- 8. port of Qinara 30x26 -------------------------------------------------------------------------
def stepped_roof(L, cx, y, widths, col, dark):
    """Stacked roof tiers from the bottom tier up; eaves tips turned up."""
    for i, w in enumerate(widths):
        yy = y - i * 3
        x0 = cx - w // 2
        L.rect(x0, yy, w, 2, col)
        L.rect(x0, yy + 1, w, 1, dark)
        L.dot(x0 - 1, yy - 1 + 1, col).dot(x0 + w, yy, col)     # upturned eaves
        if i < len(widths) - 1:
            iw = widths[i + 1] - 2
            L.rect(cx - iw // 2, yy - 1, iw, 1, P.qinara.ivory)  # ivory wall band between tiers
    return L


def port_qinara():
    c = Canvas(30, 26)
    water_patch(c, "water", 0, 22, 30, 4, seed=0)
    quay(c, "quay", 1, 19, 28, top=1, face=2)

    hall = c.layer("great-hall")
    hall.rect(9, 14, 13, 5, P.qinara.ivory)             # ivory walls
    hall.rect(21, 14, 1, 5, darker(P.qinara.ivory))
    hall.rect(9, 18, 13, 1, P.qinara.lacquer)           # black lacquer plinth
    hall.rect(14, 15, 3, 3, P.qinara.lacquer)           # door
    hall.rect(10, 14, 1, 4, P.qinara.dark).rect(20, 14, 1, 4, P.qinara.dark)   # vermilion pillars
    stepped_roof(hall, 15, 12, [17, 13, 9], P.qinara.main, P.qinara.dark)
    hall.outline()
    sun = c.layer("gear-sun")                           # ivory gear-sun disc (8 teeth) crowning the roof
    sun.grid(["i.i.i",
              ".iii.",
              "iiiii",
              ".iii.",
              "i.i.i"], 13, 1, {"i": P.qinara.ivory})
    sun.dot(15, 3, P.qinara.main)

    for name, mast, jib0, rope, stack_x in (("west", 2, 2, 6, 4), ("east", 27, 22, 23, 22)):
        cr = c.layer(f"crane-{name}")
        cr.rect(mast, 4, 1, 15, P.qinara.dark)          # vermilion lacquered mast
        cr.rect(jib0, 3, 6, 1, P.qinara.main)           # jib over the cargo stack
        cw = mast - 1 if name == "west" else mast + 1   # counterweight behind the mast
        cr.rect(cw, 3, 1, 2, P.qinara.lacquer)
        cr.outline()
        rp = c.layer(f"crane-{name}-rope")
        rp.rect(rope, 4, 1, 5, P.earth.tan)
        ld = c.layer(f"crane-{name}-load")
        crate(ld, rope - 1, 9, P.qinara.ivory, 3, 2)
        ld.outline()
        st = c.layer(f"cargo-stack-{name}")             # crates stacked three high on the quay
        for row, col in enumerate((P.qinara.main, P.qinara.ivory, P.earth.oak)):
            crate(st, stack_x, 17 - row * 2, col, 4, 2)
        st.outline()
    return c


def main():
    makers = {
        "place-harbour": harbour, "place-bridge": bridge, "place-road": road, "place-square": square,
        "place-watchtower": watchtower, "place-beacons": beacons,
        "place-port-ameron": port_ameron, "place-port-qinara": port_qinara,
    }
    for name, fn in makers.items():
        print(fn().save(OUT / f"{name}.svg"))


if __name__ == "__main__":
    main()
