#!/usr/bin/env python3
"""Feuria map-states, unit "states-b": Aether and Unity red-zone vignettes (48x40, 3/4 map-icon view).

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/map-states/states-b.py [name ...]
Writes feuria_art/out/map-states/state-{aether,unity}-{low,high}.svg

Same oval ground plate as states-a (rows 18..37 top surface, 1px side, dark-tone rim, bottom row 39),
so the whole map-states family reads as one set on the 400x180 map. Light from the top-left.
Every building, crate, figure, wagon, banner and effect is its own layer (<g id>) so Teo can edit it.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, darker, lighter, mix  # noqa: E402

OUT = ROOT / "feuria_art" / "out" / "map-states"
W, H = 48, 40
TERRA = (P.terrazone.hartmark, P.terrazone.franiona, P.terrazone.lowmere)
HAIR = (P.earth.dark, P.stone.mid, P.earth.brown, P.stone.chalk, P.earth.rust, P.earth.darkest)


# ------------------------------------------------------------------------------------------------
# shared helpers
# ------------------------------------------------------------------------------------------------
def plate(c, top, side=None):
    """Oval ground plate (same as states-a): top rows 18..37, 1px side, rim; bottom row = 39."""
    side = side or darker(top, 0.62)
    l = c.layer("ground-side")
    l.ellipse(24, 28.5, 23, 10, side)
    l.outline(darker(side, 0.7))
    g = c.layer("ground")
    g.ellipse(24, 27.5, 23, 10, top)
    return g


def texture(l, col, density, seed=1):
    """Sparse speckle on a layer's existing pixels only (keeps the plate's oval edge clean)."""
    for (x, y) in sorted(l.px):
        h = ((x * 7349 + y * 2621 + seed * 911) * 2654435761 >> 7) & 1023
        if h < density * 1024:
            l.px[(x, y)] = col
    return l


def house(l, x, yb, w, hw, rh, wall, roof, side=None):
    """3/4 house (as states-a): front wall w x hw, 2px darker right side wall, hip roof above."""
    side = side or darker(wall, 0.72)
    l.rect(x, yb - hw, w, hw, wall)
    l.rect(x + w, yb - hw + 1, 2, hw - 1, side)
    top = yb - hw
    l.poly([(x - 1, top + 1), (x + w + 3, top + 1), (x + w + 1, top - rh + 1), (x + 1, top - rh + 1)], roof)
    l.rect(x - 1, top, w + 4, 1, darker(roof, 0.8))        # eave shadow line
    return top


def boarded_window(l, x, y):
    """3x3 dark window with a pale plank nailed across the middle."""
    l.rect(x, y, 3, 3, P.earth.darkest)
    l.rect(x - 1, y + 1, 5, 1, P.earth.tan)


def crate(c, name, x, yb, gold=True):
    """Ameron crate on its own layer, 4x4: lit top, shaded right, gold star mark, inked."""
    l = c.layer(name)
    y = yb - 3
    l.rect(x, y, 4, 4, P.ameron.main)
    l.rect(x, y, 4, 1, P.ameron.light)
    l.rect(x + 3, y + 1, 1, 3, P.ameron.dark)
    if gold:
        l.dot(x + 1, y + 2, P.ameron.gold)
    l.outline()
    return l


def wagon(l, x, yb, facing=1, cover=None):
    """Covered wagon, 7x6 core, spoked wheels on rows yb-1..yb. facing=1 -> right, -1 -> left."""
    cover = cover or P.earth.parchment_light
    rows = ["..CCC..",
            ".CCCCs.",
            ".CrCrs.",
            "BBBBBBb",
            "KoK.KoK",
            ".K...K."]
    cols = {"C": cover, "s": darker(cover, 0.82), "r": darker(cover, 0.9), "B": P.earth.brown,
            "b": P.earth.wood, "K": P.earth.darkest, "o": P.earth.oak}
    if facing < 0:
        rows = [r[::-1] for r in rows]
    l.grid(rows, x, yb - 5, cols)
    return l


def hollow(l, x, yb, load=None):
    """Hollow: faceless pale-metal worker, 4x6 core, aether glow in the chest window."""
    legs = ["W..W", "W..W"] if load == "stride" else [".W.W", ".W.W"]
    rows = [".HH.", ".Hh.", "BGBb", "BBBb"] + legs
    cols = {"H": P.stone.bone, "h": P.stone.chalk, "B": P.stone.chalk, "b": P.stone.light,
            "G": P.aether.light, "W": P.earth.wood}
    l.grid(rows, x, yb - 5, cols)
    if load == "crate":
        l.rect(x, yb - 8, 4, 2, P.earth.wood).rect(x, yb - 8, 4, 1, P.earth.oak)


def guard(l, x, yb, tunic, facing=1):
    """Tiny guard 3x5 core with a spear on the facing side."""
    l.grid([".H.", ".S.", "TTT", "TtT", "D.D"], x, yb - 4,
           {"H": P.stone.light, "S": P.skin.mid, "T": tunic, "t": darker(tunic, 0.8), "D": P.earth.dark})
    sx = x + 3 if facing > 0 else x - 1
    l.rect(sx, yb - 6, 1, 7, P.earth.oak)
    l.dot(sx, yb - 7, P.stone.bone)


def banner(l, x, yb, col, h=10, side=1, cloth_w=4):
    """Pole with a swallow-tail banner at the top flying to `side` (-1 left, 1 right)."""
    l.rect(x, yb - h + 1, 1, h, P.earth.wood)
    l.dot(x, yb - h, P.terrazone.hartmark_trim)
    for i in range(cloth_w):
        l.rect(x + side * (i + 1), yb - h + 1, 1, 5, col)
    tip = x + side * cloth_w
    l.px.pop((tip, yb - h + 4), None)                        # swallow-tail notch
    l.px.pop((tip, yb - h + 5), None)
    l.rect(x + side, yb - h + 1, cloth_w, 1, lighter(col, 1.12)) if side > 0 else \
        l.rect(x - cloth_w, yb - h + 1, cloth_w, 1, lighter(col, 1.12))
    l.rect(tip, yb - h + 2, 1, 2, darker(col, 0.82))         # shaded fly end


RIVER_X = 21          # left bank of the river at the top of the plate; it drifts right going forward
BR_X0, BR_X1 = 16, 33  # bridge span (inclusive)


def river_and_bridge(c, top_col, side_col):
    """Plate split by a river running back-to-front; stone arch bridge across it; road on both banks."""
    g = plate(c, top_col, side_col)
    texture(g, darker(top_col, 0.9), 0.08, seed=3)
    side = c.layer("ground-side")
    riv = c.layer("river")
    for y in range(16, 40):
        xl = RIVER_X + (y - 18) // 9
        for x in range(xl, xl + 8):
            if (x, y) in g.px:
                riv.dot(x, y, P.water.shallow if x in (xl, xl + 7) else P.water.sea)
            elif (x, y) in side.px:
                riv.dot(x, y, P.water.deep)
    for (x, y) in ((23, 19), (26, 33), (24, 35), (25, 20)):
        riv.dot(x, y, P.water.foam)
    road = c.layer("road")
    rc = mix(P.earth.tan, P.earth.wood, 0.45)
    for x in range(0, 48):
        if x < 12:
            yc = 24 + round((12 - x) * 0.75)                   # west road bends to the front-left
        elif x > 36:
            yc = 24 + round((x - 36) * 0.75)                   # east road bends to the front-right
        else:
            yc = 24
        for y in (yc - 1, yc, yc + 1):
            if (x, y) in g.px and (x, y) not in riv.px:
                road.dot(x, y, rc if y != yc or x % 3 else darker(rc, 0.88))
    br = c.layer("bridge")
    w = BR_X1 - BR_X0 + 1
    br.rect(BR_X0, 22, w, 1, P.stone.light)                    # far parapet
    br.rect(BR_X0, 23, w, 2, P.stone.chalk)                    # deck
    br.rect(BR_X0, 25, w, 5, P.stone.light)                    # front face
    br.rect(BR_X0, 25, w, 1, P.stone.pale)                     # near parapet catches the light
    for x in range(BR_X0 + 1, BR_X1, 3):
        br.dot(x, 27, P.stone.mid)                              # stone joints
    cx = (BR_X0 + BR_X1 + 1) / 2
    arch = {(x, y) for y in range(26, 31) for x in range(BR_X0, BR_X1 + 1)
            if ((x + 0.5 - cx) / 5.5) ** 2 + ((y + 0.5 - 30.5) / 4) ** 2 <= 1}
    br.px = {p: v for p, v in br.px.items() if p not in arch}  # the river shows through the arch
    br.rect(BR_X1 - 1, 26, 1, 4, P.stone.mid)                  # shaded right pier
    br.outline()
    br.erase(0, 22, BR_X0, 4)                                   # road runs straight onto the deck
    br.erase(BR_X1 + 1, 22, 48, 4)
    for (x, y) in arch:                                         # shadow under the arch on the water
        if y == min(yy for (xx, yy) in arch if xx == x) and (x, y) in riv.px:
            riv.px[(x, y)] = P.water.deep
    return g, riv, road


# ------------------------------------------------------------------------------------------------
# Aether too low: dark, boarded aether works stacked with Ameron crates, no Hollows
# ------------------------------------------------------------------------------------------------
def aether_low():
    c = Canvas(W, H)
    dull = mix(P.green.field, P.green.greywood, 0.6)
    g = plate(c, dull, side=P.earth.brown)
    texture(g, darker(dull, 0.9), 0.12, seed=7)
    yard = c.layer("yard-mud")
    mud = mix(P.earth.tan, P.earth.wood, 0.55)
    yard.ellipse(27, 31, 14, 4.5, mud)
    texture(yard, darker(mud, 0.88), 0.15, seed=9)
    yard.line(38, 34, 46, 30, mud).line(38, 35, 46, 31, mud)    # track down to the harbour

    wall = mix(P.earth.wood, P.stone.dark, 0.35)
    roof = mix(P.terrazone.hartmark, P.stone.dark, 0.55)

    back = c.layer("workshop-back")
    top = house(back, 26, 25, 13, 7, 4, wall, roof)
    for wx in (28, 32):
        boarded_window(back, wx, top + 2)
    back.rect(36, top + 3, 2, 4, P.earth.darkest)              # shut door
    back.rect(37, top - 5, 2, 4, P.stone.dark)                 # cold chimney, no smoke
    back.dot(37, top - 5, P.stone.mid)
    back.outline()
    dead = c.layer("aether-coil-dark")                         # the works' crystal coil, unlit
    dim = mix(P.aether.crystal_deep, P.stone.dark, 0.55)
    dead.rect(31, top - 6, 1, 3, P.stone.dark)
    dead.rect(30, top - 8, 3, 2, dim).dot(31, top - 9, dim).dot(30, top - 8, mix(dim, P.stone.light, 0.4))
    dead.outline()

    mid = c.layer("workshop-old-forge")
    top = house(mid, 12, 22, 9, 5, 3, mix(P.stone.mid, P.earth.wood, 0.3), P.stone.dark)
    boarded_window(mid, 14, top + 1)
    mid.rect(18, top + 2, 2, 3, P.earth.darkest)
    mid.rect(13, top - 4, 2, 3, P.stone.dark)                  # dead forge stack
    mid.outline()

    front = c.layer("workshop-front")
    top = house(front, 3, 31, 12, 7, 4, wall, roof)
    front.rect(4, top + 2, 5, 5, P.earth.darkest)              # big doors, boarded with an X
    front.line(4, top + 2, 8, top + 6, P.earth.tan).line(8, top + 2, 4, top + 6, P.earth.tan)
    boarded_window(front, 11, top + 2)
    front.outline()

    # Ameron crates stacked everywhere (one layer each, drawn back to front, bottom to top)
    stacks = {"crates-back": [(41, 28), (45, 28), (43, 24), (41, 24)],
              "crates-door": [(16, 31), (16, 27), (20, 31)],
              "crates-yard": [(21, 36), (25, 36), (29, 36), (23, 32), (27, 32), (25, 28)],
              "crates-front": [(33, 37), (37, 36), (35, 33)]}
    k = 0
    for name, cs in stacks.items():
        for i, (x, yb) in enumerate(cs):
            k += 1
            crate(c, f"{name}-{i + 1}", x, yb, gold=(k % 2 == 1))

    cart = c.layer("cart-of-crates")                            # more arriving from the harbour
    cart.rect(41, 32, 6, 2, P.earth.wood)
    cart.rect(42, 29, 4, 3, P.ameron.main).rect(42, 29, 4, 1, P.ameron.light).dot(43, 30, P.ameron.gold)
    cart.dot(42, 34, P.earth.darkest).dot(45, 34, P.earth.darkest)
    cart.line(40, 33, 39, 33, P.earth.wood)                     # shaft
    cart.outline()
    return c


# ------------------------------------------------------------------------------------------------
# Aether too high: tall glowing towers crowding, heavy smoke drifting left, Hollows everywhere
# ------------------------------------------------------------------------------------------------
def aether_high():
    c = Canvas(W, H)
    sooty = mix(P.green.field, P.stone.light, 0.45)
    g = plate(c, sooty, side=P.earth.brown)
    texture(g, darker(sooty, 0.88), 0.14, seed=5)
    soot = c.layer("soot-on-pasture")
    soot.dither(1, 18, 24, 12, mix(sooty, P.stone.mid, 0.6), 0.3)
    soot.px = {p: v for p, v in soot.px.items() if p in g.px}

    # (x, base row, body height, width): staggered in depth so they crowd and overlap
    towers = [(8, 23, 12, 4), (20, 21, 14, 5), (34, 22, 13, 4), (13, 28, 13, 5), (27, 28, 15, 5)]
    tops = []
    for i, (x, yb, h, w) in enumerate(towers):
        t = c.layer(f"aether-tower-{i + 1}")
        top = yb - h + 1
        tops.append(top)
        body = P.stone.mid if i % 2 else mix(P.stone.mid, P.ameron.light, 0.3)
        t.rect(x - 1, yb - 1, w + 2, 2, P.stone.dark)           # plinth
        t.rect(x, top, w, h - 1, body)
        t.rect(x + w - 1, top, 1, h - 1, darker(body, 0.75))   # shaded right side
        t.rect(x, top, 1, h - 1, lighter(body, 1.1))           # lit left edge
        for yy in range(top + 4, yb - 2, 4):
            t.rect(x, yy, w, 1, P.stone.dark)                   # iron bands
        cx = x + 1 + (w == 5)
        for yy in range(top + 1, yb - 2):
            if (yy - top) % 4:
                t.dot(cx, yy, P.aether.light)                  # glowing coil up the front
        t.rect(x - 1, top - 1, w + 2, 2, P.stone.dark)          # crown ring
        t.rect(x, top - 1, w, 1, P.aether.light)                # lit crown windows
        t.outline()

    # heavy smoke: each crown sends a plume that rises, then drifts left off the plate
    sm = c.layer("smoke")
    puffs = []
    for i, (x, yb, h, w) in enumerate(towers):
        top = tops[i]
        sx, sy = x + w // 2, top - 5
        for k in range(5):
            r = 2 + k * 0.6
            puffs.append((sx - 1 - k * 3, max(sy - k * 1.2, 1 + r * 0.8 + (i + k) % 3), r, r * 0.8))
    puffs += [(3, 7, 4.5, 3.5), (9, 5, 4, 3), (1, 12, 3, 2.5)]         # cloud bank leaving to the west
    for (x, y, rx, ry) in puffs:
        sm.ellipse(x, y, rx, ry, P.stone.pale)
    for (x, y, rx, ry) in puffs:
        sm.ellipse(x - 0.8, y - 0.8, max(rx - 1.2, 0.8), max(ry - 1, 0.6), P.stone.chalk)
    src = dict(sm.px)
    for (x, y), col in src.items():
        if (x, y + 1) not in src:
            sm.px[(x, y)] = P.stone.light                       # shadowed underside of the cloud
    sm.outline(P.stone.mid)

    # crystal spires glow through the smoke (own layer so a state can dim them)
    tips = c.layer("tower-tips")
    for i, (x, yb, h, w) in enumerate(towers):
        top = tops[i]
        sx = x + (w - 1) // 2
        tips.rect(sx, top - 4, 1 + (w % 2 == 0), 3, P.aether.crystal)
        tips.dot(sx, top - 4, P.aether.light)
    tips.outline(P.aether.crystal_deep)
    halo = c.layer("aether-glow")
    for i, (x, yb, h, w) in enumerate(towers):
        top = tops[i]
        sx = x + (w - 1) // 2
        rx = sx + 2 if w % 2 == 0 else sx + 1
        for (px, py) in ((sx - 2, top - 4), (rx + 1, top - 4), (sx - 2, top - 1), (rx + 1, top - 1)):
            if (px, py) not in tips.px:
                halo.dot(px, py, P.aether.glow)

    hol = [(4, 33, None), (9, 36, "crate"), (20, 33, "stride"), (15, 37, None), (24, 37, "crate"),
           (33, 33, "stride"), (37, 36, None), (42, 31, "crate"), (30, 37, "stride"), (38, 27, None)]
    for i, (x, yb, load) in enumerate(sorted(hol, key=lambda t: t[1])):
        l = c.layer(f"hollow-{i + 1}")
        hollow(l, x, yb, load)
        l.outline()
    return c


# ------------------------------------------------------------------------------------------------
# Unity too low: closed toll gates at both bridge ends, queues, banners apart and turned away, guards
# ------------------------------------------------------------------------------------------------
def gate_tower(c, name, x, roofc):
    """Bridge-end gate tower: 4px front + 1px side, closed wooden gate, toll window."""
    t = c.layer(name)
    body = P.stone.chalk
    t.rect(x, 15, 4, 11, body)
    t.rect(x + 4, 16, 1, 10, darker(body, 0.75))
    t.rect(x, 15, 1, 11, lighter(body, 1.08))
    t.poly([(x - 1, 15), (x + 6, 15), (x + 3, 11), (x + 1, 11)], roofc)    # pyramid roof
    t.rect(x - 1, 14, 7, 1, darker(roofc, 0.8))
    t.rect(x + 1, 20, 2, 5, P.earth.wood).dot(x + 1, 20, P.earth.oak)      # closed gate
    t.rect(x + 1, 17, 2, 1, P.earth.darkest)                              # toll window
    t.outline()


def boom(c, name, x, side):
    """Lowered red/cream striped barrier sticking out of a gate tower over the road, on a post."""
    b = c.layer(name)
    for i in range(4):
        bx = x - 1 - i if side < 0 else x + 5 + i
        b.dot(bx, 22, P.crisis.red if i % 2 == 0 else P.earth.parchment_light)
    post = x - 4 if side < 0 else x + 8
    b.rect(post, 23, 1, 2, P.earth.wood)
    b.outline()


def unity_low():
    c = Canvas(W, H)
    river_and_bridge(c, P.green.field, P.earth.brown)

    # three banners, each on its own pole, far apart and flying away from each other
    for name, x, yb, col, side in (("banner-hartmark", 4, 22, P.terrazone.hartmark, -1),
                                   ("banner-lowmere", 43, 22, P.terrazone.lowmere, 1),
                                   ("banner-franiona", 19, 37, P.terrazone.franiona, -1)):
        l = c.layer(name)
        banner(l, x, yb, col, 10, side)
        l.outline()

    gate_tower(c, "toll-gate-west", 14, P.terrazone.hartmark)
    gate_tower(c, "toll-gate-east", 31, P.terrazone.lowmere)

    queue = [("wagon-queue-west-1", 5, 26, 1, mix(P.earth.parchment_light, P.terrazone.hartmark, 0.2)),
             ("wagon-queue-west-2", 1, 31, 1, P.earth.parchment_light),
             ("wagon-queue-east-1", 36, 26, -1, mix(P.earth.parchment_light, P.terrazone.lowmere, 0.25)),
             ("wagon-queue-east-2", 40, 31, -1, P.earth.parchment_light)]
    for name, x, yb, f, cov in sorted(queue, key=lambda q: q[2]):
        w = c.layer(name)
        wagon(w, x, yb, f, cov)
        w.outline()
    boom(c, "toll-boom-west", 14, -1)
    boom(c, "toll-boom-east", 31, 1)

    for name, x, yb, col, f in (("guard-west", 13, 33, P.terrazone.hartmark, -1),
                                ("guard-east", 34, 33, P.terrazone.lowmere, 1)):
        l = c.layer(name)
        guard(l, x, yb, col, f)
        l.outline()
    return c


# ------------------------------------------------------------------------------------------------
# Unity too high: one enormous council table blocking the bridge, everyone waiting
# ------------------------------------------------------------------------------------------------
def unity_high():
    c = Canvas(W, H)
    river_and_bridge(c, P.green.field, P.earth.brown)

    # frozen crane over a half-built wall (far bank, right)
    wl = c.layer("unfinished-wall")
    wl.rect(37, 14, 7, 6, P.stone.light)
    wl.rect(37, 12, 3, 2, P.stone.light)
    wl.rect(37, 12, 3, 1, P.stone.pale).rect(40, 14, 4, 1, P.stone.pale)
    for (x, y) in ((38, 16), (41, 16), (39, 18), (42, 18)):
        wl.dot(x, y, P.stone.mid)
    wl.rect(43, 15, 1, 5, P.stone.mid)
    wl.outline()
    cr = c.layer("crane-frozen")
    cr.rect(45, 4, 1, 17, P.earth.wood)                          # mast
    cr.line(47, 20, 46, 12, P.earth.oak)                         # back brace
    cr.rect(35, 4, 12, 1, P.earth.oak)                           # jib
    cr.line(45, 7, 42, 4, P.earth.wood)                          # jib brace
    cr.rect(37, 5, 1, 4, P.earth.parchment)                      # rope, not moving
    cr.rect(36, 9, 3, 2, P.stone.chalk).dot(38, 10, P.stone.light)   # stone block hanging mid-air
    cr.outline()

    # three banners sewn into one, on a single mast left of the table
    fb = c.layer("banner-sewn-three")
    fb.rect(10, 4, 1, 17, P.earth.wood)
    fb.dot(10, 3, P.terrazone.hartmark_trim)
    for i, col in enumerate(TERRA):
        fb.rect(11 + i * 3, 5, 3, 7, col)
        fb.rect(11 + i * 3, 5, 3, 1, lighter(col, 1.1))
    fb.px.pop((19, 11), None)                                    # ragged fly end
    for y in range(6, 12, 2):
        fb.dot(14, y, P.earth.parchment_light).dot(17, y, P.earth.parchment_light)   # seams
    fb.outline()

    # councillors seated on the far side (drawn before the table so it hides their laps)
    far = (13, 16, 19, 22, 25, 28, 31, 34)
    for i, x in enumerate(far):
        l = c.layer(f"councillor-far-{i + 1}")
        yo = 1 if i in (0, len(far) - 1) else 0                  # the ends sit lower on the curve
        l.rect(x, 15 + yo, 2, 1, HAIR[i % len(HAIR)])
        l.rect(x, 16 + yo, 2, 1, P.skin.mid if i % 2 else P.skin.warm)
        l.rect(x, 17 + yo, 2, 3, TERRA[i % 3])
        l.outline()

    tb = c.layer("council-table")
    tcx, tcy = 24, 21
    tb.ellipse(tcx, tcy + 1.5, 12.5, 4, darker(P.earth.brown, 0.9))   # skirt (front edge)
    tb.ellipse(tcx, tcy, 12.5, 4, P.earth.oak)                        # round top
    src = dict(tb.px)
    for (x, y), col in src.items():                                    # lit far rim
        if col == P.earth.oak and (x, y - 1) not in src:
            tb.px[(x, y)] = lighter(P.earth.oak, 1.1)
    tb.outline()
    pp = c.layer("papers")
    for (x, y, hh) in ((14, 20, 2), (18, 19, 1), (21, 19, 3), (27, 19, 2), (31, 20, 3),
                       (17, 23, 2), (24, 23, 1), (29, 23, 2), (34, 22, 1)):
        pp.rect(x, y - hh + 1, 2, hh, P.earth.parchment_light)
        pp.dot(x + 1, y, P.earth.parchment)
        pp.dot(x + 2, y, darker(P.earth.oak, 0.8))               # little shadow to the right

    # councillors on the near side, seen from behind, on stools on the bridge deck
    for i, x in enumerate((14, 19, 24, 29, 34)):
        l = c.layer(f"councillor-near-{i + 1}")
        col = TERRA[(i + 1) % 3]
        l.rect(x, 24, 2, 2, HAIR[(i + 2) % len(HAIR)])
        l.rect(x - 1, 26, 4, 2, col)
        l.rect(x + 2, 26, 1, 2, darker(col, 0.8))
        l.outline()

    queue = [("wagon-waiting-west-1", 4, 26, 1), ("wagon-waiting-west-2", 1, 31, 1),
             ("wagon-waiting-east-1", 37, 26, -1), ("wagon-waiting-east-2", 40, 31, -1)]
    for name, x, yb, f in sorted(queue, key=lambda q: q[2]):
        w = c.layer(name)
        wagon(w, x, yb, f)
        w.outline()
    return c


PIECES = {"state-aether-low": aether_low, "state-aether-high": aether_high,
          "state-unity-low": unity_low, "state-unity-high": unity_high}

if __name__ == "__main__":
    only = sys.argv[1:]
    for name, fn in PIECES.items():
        if only and name not in only:
            continue
        print(fn().save(OUT / f"{name}.svg"))
