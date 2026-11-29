#!/usr/bin/env python3
"""Feuria map-states, unit "states-a": Roots and Orbs red-zone vignettes (48x40, 3/4 map-icon view).

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/map-states/states-a.py
Writes feuria_art/out/map-states/state-{roots,orbs}-{low,high}.svg

Every piece stands on the same oval ground plate (46x20 top, 1px earth side, dark-tone rim) so the
whole set reads as one family when it later sits on the 400x180 map. Light from the top-left.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, darker, lighter, mix, OUTLINE  # noqa: E402

OUT = ROOT / "feuria_art" / "out" / "map-states"
W, H = 48, 40


# ------------------------------------------------------------------------------------------------
# shared helpers
# ------------------------------------------------------------------------------------------------
def plate(c, top, side=None):
    """Oval ground plate: rows 18..37 top surface, 1px side, rim in a dark tone (bottom row = 39)."""
    side = side or darker(top, 0.62)
    l = c.layer("ground-side")
    l.ellipse(24, 28.5, 23, 10, side)
    l.outline(darker(side, 0.7))
    g = c.layer("ground")
    g.ellipse(24, 27.5, 23, 10, top)
    return g


def dither_in(l, color, density):
    """Dither colour over a layer's own pixels only (keeps the plate edge clean)."""
    keep = set(l.px)
    xs = [x for x, _ in keep]; ys = [y for _, y in keep]
    l.dither(min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1, color, density)
    l.px = {p: c for p, c in l.px.items() if p in keep}
    return l


def tree_conifer(l, x, yb, h, col, trunk=None):
    """Pointed tree, apex at (x, yb-h), base row yb-1 (trunk pixel)."""
    for i in range(h - 1):
        half = (i + 1) // 2
        l.rect(x - half, yb - h + i, 2 * half + 1, 1, col)
    l.dot(x, yb - 1, trunk or P.earth.dark)
    return l


def tree_round(l, x, yb, r, col, trunk=None):
    l.rect(x, yb - 2, 1, 2, trunk or P.earth.dark)
    l.ellipse(x + 0.5, yb - 2 - r + 0.5, r, r, col)
    return l


def house(l, x, yb, w, hw, rh, wall, roof, side=None):
    """3/4 house: front wall (w x hw) with a darker right side wall (2px), hip roof above."""
    side = side or darker(wall, 0.72)
    l.rect(x, yb - hw, w, hw, wall)
    l.rect(x + w, yb - hw + 1, 2, hw - 1, side)
    top = yb - hw
    l.poly([(x - 1, top + 1), (x + w + 3, top + 1), (x + w + 2, top - rh + 1), (x, top - rh + 1)], roof)
    l.rect(x, top - rh + 1, w + 2, 1, lighter(roof, 1.1))   # ridge catches the top-left light
    l.rect(x - 1, top, w + 4, 1, darker(roof, 0.8))        # eave shadow line
    return top


def outline_layer(l, col=OUTLINE):
    return l.outline(col)


def check_parts(c):
    return c


# ------------------------------------------------------------------------------------------------
# Roots too low: exhausted Greywood and fields
# ------------------------------------------------------------------------------------------------
def roots_low():
    c = Canvas(W, H)
    tired = mix(P.earth.tan, P.green.greywood, 0.25)
    g = plate(c, tired, side=P.earth.brown)
    dither_in(g, mix(tired, P.earth.wood, 0.4), 0.18)

    # cracked yellow fields (front-left)
    f = c.layer("fields-cracked")
    fy = mix(P.terrazone.franiona, P.earth.tan, 0.45)
    f.poly([(3, 30), (18, 27), (21, 35), (7, 37)], fy)
    for i, y in enumerate(range(28, 37, 2)):
        f.line(4 + i, y + 1, 18 + i, y - 2, darker(fy, 0.88))
    crack = darker(fy, 0.6)
    for pts in (((8, 31), (9, 31), (10, 32), (11, 32), (11, 33)), ((14, 29), (15, 30), (15, 31), (16, 31)),
                ((12, 34), (13, 35), (14, 34), (15, 34))):
        for q in pts:
            f.dot(*q, crack)
    f.keep_only(0, 0, 48, 38)

    # grey-brown stream from the pit down through the middle
    s = c.layer("stream-grey")
    grey = mix(P.water.grey_stream, P.earth.dark, 0.25)
    pts = [(31, 22), (27, 24), (24, 26), (23, 29), (25, 32), (24, 35), (22, 38)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        s.line(x0, y0, x1, y1, grey)
        s.line(x0 + 1, y0, x1 + 1, y1, grey)
    s.shade(0.8)
    for q in ((28, 24), (24, 28), (25, 33)):
        s.dot(*q, mix(grey, P.stone.chalk, 0.45))               # dull sheen, no blue
    s.keep_only(0, 18, 48, 20)

    # bare trees + stumps of the Greywood (back-left)
    bare = mix(P.earth.dark, P.stone.mid, 0.35)
    for i, (x, yb, hgt) in enumerate(((6, 25, 12), (15, 22, 10))):
        t = c.layer(f"tree-bare-{i + 1}")
        t.rect(x, yb - hgt, 1, hgt, bare)
        t.dot(x + 1, yb - 1, bare)
        t.line(x, yb - hgt + 4, x - 3, yb - hgt + 1, bare)
        t.line(x, yb - hgt + 3, x + 2, yb - hgt, bare)
        t.line(x, yb - hgt + 6, x + 3, yb - hgt + 4, bare)
        outline_layer(t, darker(bare, 0.55))
    for i, (x, yb) in enumerate(((2, 28), (10, 26), (19, 23), (12, 22), (20, 27), (8, 21))):
        st = c.layer(f"stump-{i + 1}")
        st.rect(x, yb - 2, 3, 2, P.earth.wood)
        st.rect(x, yb - 2, 3, 1, P.earth.oak)
        st.dot(x + 1, yb - 2, P.earth.tan)
        st.dot(x + 2, yb - 1, P.earth.brown)
        outline_layer(st)

    # open pit with spoil heaps (back-right, kept compact so the track in front stays open)
    pit = c.layer("pit")
    pit.ellipse(36, 22, 5, 3, P.earth.brown)
    pit.ellipse(36, 22.5, 4, 2, P.earth.dark)
    pit.ellipse(36.5, 23, 2.5, 1.2, P.earth.darkest)
    pit.outline(darker(P.earth.dark, 0.6))
    lad = c.layer("pit-ladder")
    lad.line(33, 21, 34, 23, P.earth.oak)
    for i, (x, yb, w, col) in enumerate(((44, 23, 5, P.stone.mid), (40, 19, 5, P.earth.wood),
                                         (30, 20, 4, P.stone.light))):
        hp = c.layer(f"spoil-heap-{i + 1}")
        hh = (w + 1) // 2
        hp.poly([(x - w // 2 - 1, yb), (x, yb - hh - 1), (x + w // 2 + 1, yb)], col)
        hp.shade().highlight()
        outline_layer(hp, darker(col, 0.5))

    # dirt track running out to the right rim of the plate; the cart drives off along it
    r = c.layer("track")
    tc = mix(P.earth.wood, P.earth.tan, 0.3)
    r.line(26, 37, 47, 30, tc).line(27, 37, 47, 31, tc).line(28, 37, 47, 32, tc)
    r.keep_only(0, 18, 48, 20)
    dust = c.layer("dust-behind-cart")
    for q in ((32, 35), (31, 34), (30, 36)):
        dust.dot(*q, mix(P.earth.tan, P.stone.bone, 0.5))

    # cart leaving, heading right: open bed piled with belongings, two wheels, shafts to the walker
    cart = c.layer("cart-leaving")
    cart.rect(35, 33, 7, 2, P.earth.brown)                     # cart bed
    cart.rect(35, 33, 7, 1, P.earth.oak)
    cart.rect(36, 30, 5, 3, P.earth.parchment_light)           # bundled belongings
    cart.rect(36, 30, 2, 2, P.terrazone.lowmere)               # a blue blanket roll
    cart.dot(39, 31, P.earth.tan).dot(40, 32, P.earth.tan)
    cart.rect(42, 33, 2, 1, P.earth.dark)                      # shafts reaching forward
    cart.outline()
    wheels = c.layer("cart-wheels")
    wheels.rect(36, 35, 2, 2, P.stone.black).rect(40, 35, 2, 2, P.stone.black)
    wheels.dot(36, 35, P.stone.mid).dot(40, 35, P.stone.mid)

    # walker pulling the cart, mid-stride off the right rim of the plate
    walker = c.layer("walker")
    walker.dot(45, 29, P.earth.dark)                           # hair
    walker.dot(45, 30, P.skin.mid)
    walker.rect(45, 31, 1, 2, P.earth.leather)
    walker.dot(44, 32, P.skin.mid)                             # hand back on the shaft
    walker.dot(46, 31, P.earth.leather)                        # leaning forward
    walker.dot(44, 33, P.earth.dark).dot(46, 33, P.earth.dark) # legs apart: walking
    walker.outline()
    return c


# ------------------------------------------------------------------------------------------------
# Roots too high: untouched reserve
# ------------------------------------------------------------------------------------------------
def roots_high():
    c = Canvas(W, H)
    g = plate(c, P.green.forest, side=P.earth.dark)
    dither_in(g, P.green.forest_dark, 0.3)

    # old road and field, now swallowed (only fragments show)
    road = c.layer("road-overgrown")
    rc = mix(P.earth.tan, P.green.moss, 0.35)
    road.line(2, 31, 22, 37, rc).line(2, 30, 22, 36, rc)
    dither_in(road, P.green.leaf, 0.35)
    road.keep_only(0, 18, 48, 20)
    fld = c.layer("field-overgrown")
    fld.poly([(33, 33), (45, 30), (46, 35), (36, 38)], mix(P.green.field, P.green.leaf, 0.5))
    for y in range(31, 38, 2):
        fld.line(34, y + 1, 46, y - 2, P.green.field)
    dither_in(fld, P.green.forest, 0.3)
    fld.keep_only(0, 18, 48, 20)

    # ivy-swallowed building site (left-middle)
    site = c.layer("building-site")
    site.rect(5, 23, 9, 5, P.stone.chalk)                      # half-built wall
    site.rect(5, 23, 9, 1, P.stone.bone)
    site.rect(14, 24, 2, 4, P.stone.mid)
    site.rect(10, 21, 4, 2, P.stone.chalk)
    site.erase(7, 25, 2, 3)                                    # empty doorway
    site.rect(7, 25, 2, 3, P.earth.darkest)
    site.rect(4, 16, 1, 12, P.earth.oak)                       # scaffold poles
    site.rect(15, 18, 1, 10, P.earth.oak)
    site.rect(4, 20, 12, 1, P.earth.wood)
    site.outline()
    ivy = c.layer("ivy")
    for (x, y) in ((4, 17), (4, 18), (5, 19), (4, 21), (5, 22), (5, 24), (6, 23), (6, 26), (5, 27), (8, 23),
                   (9, 24), (11, 22), (12, 21), (13, 23), (14, 25), (15, 21), (15, 22), (15, 24), (14, 27),
                   (10, 26), (11, 27), (3, 19), (16, 20), (12, 24), (6, 20)):
        ivy.dot(x, y, P.green.leaf if (x + y) % 3 else P.green.field)

    # dense dark forest: back rows first
    forest = [
        # (kind, x, yb, size)
        ("c", 21, 21, 10), ("c", 26, 20, 12), ("c", 31, 20, 11), ("c", 36, 21, 12), ("c", 41, 22, 10),
        ("r", 18, 22, 3), ("c", 45, 25, 8),
        ("c", 23, 25, 11), ("r", 28, 25, 3), ("c", 33, 25, 12), ("c", 39, 26, 11),
        ("c", 3, 30, 9), ("r", 44, 31, 3), ("c", 17, 30, 10), ("c", 22, 31, 11), ("r", 27, 31, 3),
        ("c", 13, 35, 9), ("c", 28, 37, 10), ("r", 46, 33, 2),
    ]
    tones = [P.green.forest_dark, mix(P.green.forest_dark, P.green.forest, 0.5), P.green.moss]
    for i, (k, x, yb, s) in enumerate(forest):
        t = c.layer(f"tree-{i + 1:02d}")
        col = tones[i % 3]
        if k == "c":
            tree_conifer(t, x, yb, s, col)
        else:
            tree_round(t, x, yb, s, col)
        t.shade(0.75)
        t.highlight(1.08)
        outline_layer(t)

    # keeper hut with a no-entry hand sign (front, between trees)
    hut = c.layer("keeper-hut")
    top = house(hut, 30, 32, 6, 4, 3, P.earth.wood, P.green.moss)
    hut.shade()
    hut.rect(34, 30, 1, 2, P.earth.darkest)                    # door
    hut.dot(31, 30, P.warm.orb_deep)                           # small lamp in the window
    hut.outline()
    sap = c.layer("saplings")
    for (x, y) in ((6, 33), (10, 34), (15, 36), (19, 37), (37, 33), (40, 32), (42, 35), (44, 31), (39, 36)):
        sap.dot(x, y, P.green.forest_dark).dot(x, y - 1, P.green.leaf)
    sign = c.layer("sign-no-entry")
    sign.rect(22, 30, 1, 6, P.earth.dark)                      # post
    sign.grid(["rrrrrrrrr",
               "rrbrbrbrr",
               "rrbrbrbrr",
               "rbrbbbbrr",
               "rrbbbbbrr",
               "rrbbbbbrr",
               "rrrbbbrrr",
               "rrrrrrrrr"], 18, 23, {"r": P.crisis.red, "b": P.stone.bone})
    sign.outline()
    return c


# ------------------------------------------------------------------------------------------------
# Orbs too low: cold town
# ------------------------------------------------------------------------------------------------
def orbs_low():
    c = Canvas(W, H)
    cold = mix(P.green.greywood, P.stone.mid, 0.35)
    g = plate(c, cold, side=P.stone.dark)
    dither_in(g, mix(cold, P.season.snow_shade, 0.55), 0.1)          # frost
    st = c.layer("street")
    st.poly([(4, 33), (40, 27), (46, 30), (12, 37)], mix(P.stone.mid, P.earth.tan, 0.25))
    dither_in(st, mix(P.stone.mid, P.season.snow_shade, 0.6), 0.08)
    st.keep_only(0, 18, 48, 20)

    wall = mix(P.earth.tan, P.stone.light, 0.5)
    roofc = mix(P.terrazone.hartmark, P.stone.dark, 0.45)
    dark = P.stone.black

    def cold_house(name, x, yb, w, hw, rh, roof):
        l = c.layer(name)
        top = house(l, x, yb, w, hw, rh, wall, roof)
        l.shade()
        l.rect(x + 1, top + 2, 2, 1, dark)                     # one dark window (no pair: no 'eyes')
        l.rect(x + w - 2, yb - 2, 1, 2, P.earth.dark)
        return l, top

    # back row
    h1, t1 = cold_house("house-1", 6, 25, 7, 5, 4, roofc)
    h1.rect(10, t1 - 5, 1, 2, P.stone.dark)                    # chimney, cold
    h1.outline()
    h2, t2 = cold_house("house-2", 17, 24, 8, 5, 4, P.stone.dark)
    h2.rect(23, t2 - 5, 1, 3, P.stone.dark)                    # chimney with the only smoke
    h2.outline()
    smoke = c.layer("smoke-thin")
    for (x, y) in ((23, 13), (24, 12), (24, 11), (23, 10), (23, 9), (24, 8), (25, 7)):
        smoke.dot(x, y, P.stone.pale)

    # orb store (back-right): pale stone, domed roof, open-shelf front; empty slots, one dim orb
    store = c.layer("orb-store")
    sx, sb = 29, 27                                             # left x, base row (exclusive)
    store.rect(sx, sb - 10, 11, 10, P.stone.chalk)              # front wall
    store.rect(sx + 11, sb - 9, 2, 9, darker(P.stone.chalk, 0.75))   # right side wall
    store.rect(sx - 1, sb - 11, 14, 1, P.stone.bone)            # cornice
    store.rect(sx - 1, sb - 1, 14, 1, P.stone.light)            # plinth
    store.outline()
    dome = c.layer("orb-store-dome")
    dome.ellipse(35, 17, 5.5, 5, P.stone.pale)
    dome.keep_only(0, 0, 48, 16)
    dome.shade(0.8).highlight()
    dome.rect(35, 10, 1, 1, P.stone.light)                      # finial
    dome.outline()
    # open-shelf front: one dark opening, two lit shelf boards, empty slots, one dim orb left
    shelves = c.layer("orb-store-shelves")
    shelves.rect(sx + 1, sb - 9, 9, 8, P.stone.black)           # dark interior
    for by in (sb - 6, sb - 2):
        shelves.rect(sx + 1, by, 9, 1, P.stone.mid)             # shelf board, faintly lit
        shelves.dot(sx + 1, by, P.stone.light)
    slot = mix(P.stone.dark, P.stone.mid, 0.35)                 # empty slots, a touch lighter
    for x in (sx + 2, sx + 5, sx + 8):
        shelves.rect(x, sb - 8, 2, 2, slot)
    for x in (sx + 1, sx + 8):
        shelves.rect(x, sb - 4, 2, 2, slot)
    orb = c.layer("orb-dim")
    ox, oy = sx + 4, sb - 5                                     # 3x3 on the lower shelf
    orb.rect(ox, oy, 3, 3, P.warm.orb_dim)
    orb.dot(ox + 1, oy, mix(P.warm.orb_dim, P.warm.orb, 0.45))
    orb.dot(ox, oy + 1, mix(P.warm.orb_dim, P.warm.orb, 0.45))
    orb.dot(ox, oy, P.warm.orb)                                 # last spark of light, top-left
    orb.dot(ox + 2, oy + 2, darker(P.warm.orb_dim, 0.8))

    # front row
    h3, t3 = cold_house("house-3", 11, 33, 7, 5, 3, roofc)
    h3.outline()
    h4, t4 = cold_house("house-4", 37, 34, 6, 4, 3, P.stone.dark)
    h4.outline()

    # fence pulled down for firewood (front-left): uneven, leaning posts, rails all gone
    fence = c.layer("fence-stripped")
    for q in ((3, 33), (3, 32), (3, 31), (2, 30), (2, 29)):     # post tilted back-left
        fence.dot(*q, P.earth.wood)
    fence.dot(2, 29, P.earth.oak)
    fence.line(6, 33, 9, 30, P.earth.wood)                      # post leaning hard, half pulled out
    fence.dot(9, 30, P.earth.oak)
    fence.rect(11, 33, 1, 2, P.earth.wood)                      # snapped stump
    fence.dot(11, 33, P.earth.oak)
    fence.outline()
    planks = c.layer("planks-pulled")
    planks.line(22, 35, 27, 33, P.earth.oak)
    planks.line(24, 36, 29, 35, P.earth.wood)
    planks.line(26, 33, 30, 32, P.earth.oak)
    planks.outline()
    fire = c.layer("embers-small")
    fire.dot(31, 33, P.warm.ember_hot).dot(31, 34, P.warm.ember).dot(30, 34, P.warm.ember)
    return c


# ------------------------------------------------------------------------------------------------
# Orbs too high: overflowing comfortable town
# ------------------------------------------------------------------------------------------------
def orbs_high():
    c = Canvas(W, H)
    g = plate(c, P.green.field, side=P.earth.brown)
    dither_in(g, P.green.field_light, 0.15)
    st = c.layer("street")
    st.poly([(4, 31), (40, 25), (46, 29), (10, 37)], P.earth.tan)
    dither_in(st, P.earth.parchment, 0.2)
    st.keep_only(0, 18, 48, 20)

    gold = P.terrazone.hartmark_trim
    wall = P.earth.parchment
    glow = P.warm.orb_glow

    def rich_house(name, x, yb, w, hw, rh, roof=gold):
        l = c.layer(name)
        top = house(l, x, yb, w, hw, rh, wall, roof)
        l.shade()
        l.rect(x + 1, top - rh + 2, w + 1, 1, lighter(roof, 1.2))   # gilded ridge glint
        l.dot(x + 2, top - rh + 2, P.warm.orb_glow).dot(x + 5, top - rh + 3, P.warm.orb_glow)
        l.rect(x + 1, top + 2, 2, 2, glow)
        l.rect(x + 1, top + 3, 2, 1, P.warm.orb)
        if w >= 8:
            l.rect(x + 4, top + 2, 1, 2, glow)
        l.rect(x + w - 2, yb - 3, 1, 3, P.earth.brown)
        l.dot(x + w - 2, yb - 3, P.warm.orb_deep)
        return l, top

    h1, t1 = rich_house("house-1", 4, 24, 8, 6, 4)
    h1.outline()
    h2, t2 = rich_house("house-2", 16, 22, 8, 6, 4, P.warm.orb_deep)
    h2.outline()

    # shut workshop (back-right): shutters closed, cold chimney, hammer sign
    ws = c.layer("workshop-shut")
    top = house(ws, 33, 24, 9, 6, 4, P.earth.wood, P.earth.brown)
    ws.shade()
    ws.rect(35, top + 2, 5, 4, P.earth.dark)                    # big closed doors
    ws.line(35, top + 2, 39, top + 5, P.earth.oak)              # bar across
    ws.rect(39, top - 6, 2, 3, P.stone.mid)                     # chimney, no smoke
    ws.outline()
    sgn = c.layer("workshop-sign")
    sgn.rect(31, top - 1, 1, 3, P.stone.light)                  # hammer
    sgn.rect(30, top - 1, 3, 1, P.stone.mid)
    sgn.outline()

    # bunting on two poles across the street (three terrazone colours)
    bt = c.layer("bunting")
    cols = [P.terrazone.hartmark, P.terrazone.franiona, P.terrazone.lowmere]
    bt.rect(13, 19, 1, 8, P.earth.dark).rect(33, 18, 1, 8, P.earth.dark)
    rope = [(x, 19 + round(2.5 * (1 - ((x - 23) / 10) ** 2))) for x in range(14, 33)]
    for x, y in rope:
        bt.dot(x, y, P.earth.dark)
    for i, (x, y) in enumerate(rope[1::3]):
        col = cols[i % 3]
        bt.dot(x, y + 1, col).dot(x + 1, y + 1, col).dot(x, y + 2, col)
    # orbs piled in the street
    pile = c.layer("orb-pile")
    for (x, y) in ((22, 30), (24, 30), (26, 30), (28, 30), (23, 28), (25, 28), (27, 28), (24, 26), (26, 26),
                   (25, 24)):
        pile.rect(x, y, 2, 2, P.warm.orb)
        pile.dot(x, y, glow)
        pile.dot(x + 1, y + 1, P.warm.orb_deep)
    pile.outline(darker(P.warm.orb_deep, 0.6))
    halo = c.layer("orb-glow")
    for (x, y) in ((21, 25), (29, 25), (20, 29), (31, 29), (24, 22), (27, 23)):
        halo.dot(x, y, glow)
    spill = c.layer("orbs-spilled")
    for (x, y) in ((31, 31), (19, 32), (34, 28)):
        spill.dot(x, y, P.warm.orb).dot(x, y - 1, glow)

    # long feast table (front)
    tb = c.layer("feast-table")
    tb.rect(6, 34, 18, 2, P.earth.oak)
    tb.rect(6, 34, 18, 1, P.earth.tan)
    tb.rect(7, 36, 1, 1, P.earth.dark).rect(22, 36, 1, 1, P.earth.dark)
    tb.outline()
    food = c.layer("feast-food")
    for i, x in enumerate(range(8, 23, 2)):
        food.dot(x, 34, (P.warm.terracotta, P.stone.bone, P.warm.orb, P.season.blossom_deep)[i % 4])
    food.dot(15, 33, P.warm.orb).dot(15, 32, glow)
    diners = c.layer("diners")
    for i, x in enumerate((9, 13, 17, 21)):
        diners.dot(x, 31, P.skin.mid)
        diners.rect(x, 32, 1, 2, cols[i % 3])
    diners.outline()

    # overflowing chest (front-right)
    ch = c.layer("chest-overflowing")
    ch.rect(38, 33, 6, 3, P.earth.brown)
    ch.rect(38, 33, 6, 1, gold)
    ch.shade()
    ch.rect(39, 31, 4, 2, P.warm.orb)
    ch.dot(39, 31, glow).dot(41, 31, glow).dot(40, 30, P.warm.orb)
    ch.outline()
    return c


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in (("state-roots-low", roots_low), ("state-roots-high", roots_high),
                     ("state-orbs-low", orbs_low), ("state-orbs-high", orbs_high)):
        print(fn().save(OUT / f"{name}.svg"))


if __name__ == "__main__":
    main()
