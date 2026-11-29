#!/usr/bin/env python3
"""Feuria map-states, unit "states-c": People and Independence red-zone vignettes + the two powers at sea.

Map pieces (3/4 strategy-map icon view, transparent, standing on the bottom row):
  state-people-low          48x40  dusk square packed with a crowd, banners, torches, tents round the well,
                                   overturned stalls
  state-people-high         48x40  endless festival: garlands, a stage, a queue with outstretched hands, bare stalls
  state-independence-low    48x40  harbour run by outsiders: big Ameron + Qinara ships, tiny Feurian ship, clerks,
                                   soldiers, Hollows stacked in Qinara crates
  state-independence-high   48x40  empty harbour: chain across the mouth, rotting cloth bales, shuttered hut, one gull
  presence-ameron           70x25  three tall angular Ameron ships (indigo, gold star-wing banners)
  presence-qinara           70x25  a line of low wide Qinara cargo ships stacked with crates (vermilion, ivory gear-sun)

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/map-states/states-c.py
Every element is its own standalone SVG in feuria_art/out/map-states/. Nothing is placed on the map.
The four state-* vignettes stand on the same oval ground plate as states-a/b (46x20 top, 1px earth side,
dark rim, bottom row 39). Emblems match map-units: 5x5 eight-point star, 7x7 eight-tooth gear-sun.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, darker, lighter, mix  # noqa: E402

OUT = ROOT / "feuria_art" / "out" / "map-states"
INK = P.ink.outline
SKINS = [P.skin.mid, P.skin.warm, P.skin.light, P.skin.tan]


# ---------------------------------------------------------------------------------------------
# shared pieces
# ---------------------------------------------------------------------------------------------


def plate(c, top, side):
    """Oval ground plate shared with the sibling units (states-a/b): 46x20 top surface (rows 18..37),
    1px earthy side, dark-tone rim, bottom row 39. top(x, y, cs) colours each top pixel; cs = top cells."""
    s = c.layer("ground-side")
    s.ellipse(24, 28.5, 23, 10, side)
    s.outline(darker(side, 0.7))
    g = c.layer("ground")
    g.ellipse(24, 27.5, 23, 10, "#000000")
    cs = set(g.px)
    for (x, y) in cs:
        g.px[(x, y)] = top(x, y, cs)
    return g, cs


def person(L, x, y, body, head=P.skin.mid, legs=None, arm=None):
    """Map-scale figure 3x4: head at (x, y), shoulders y+1, robe y+2, legs y+3. arm 'r'/'l' = hand held out."""
    legs = legs or darker(body, 0.6)
    L.dot(x, y, head)
    L.dot(x - 1, y + 1, body).dot(x, y + 1, body).dot(x + 1, y + 1, darker(body))
    L.dot(x, y + 2, darker(body, 0.85)).dot(x, y + 3, legs)
    if arm == "r":
        L.dot(x + 2, y + 1, P.skin.light)
    if arm == "l":
        L.dot(x - 2, y + 1, P.skin.light)
    return L




STAR8 = [               # unit-ship-ameron star: four arms + four diagonals, bright core
    "g.g.g",
    ".ggg.",
    "ggygg",
    ".ggg.",
    "g.g.g",
]
GEAR_SUN = [            # unit-ship-qinara gear-sun: round disc, four rim teeth + four diagonal teeth, red hub
    "i..i..i",
    "..iii..",
    ".iiiii.",
    "iiiaiii",
    ".iiiii.",
    "..iii..",
    "i..i..i",
]


def star_wing(L, cx, cy, gold=P.ameron.gold, big=True):
    """Ameron emblem: the same 5x5 gold eight-point star as unit-ship-ameron (bright core), or a small cross."""
    if big:
        for j, row in enumerate(STAR8):
            for i, ch in enumerate(row):
                if ch != ".":
                    L.dot(cx - 2 + i, cy - 2 + j, gold if ch == "g" else lighter(gold, 1.25))
    else:
        for dx, dy in [(0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)]:
            L.dot(cx + dx, cy + dy, gold)


def gear_sun(L, cx, cy, ivory=P.qinara.ivory, hub=P.qinara.main, big=True):
    """Qinara emblem: the same 7x7 ivory gear-sun as unit-ship-qinara (disc + 8 teeth), or a small ring."""
    if big:
        for j, row in enumerate(GEAR_SUN):
            for i, ch in enumerate(row):
                if ch == "i":
                    L.dot(cx - 3 + i, cy - 3 + j, ivory)
                elif ch == "a":
                    L.dot(cx - 3 + i, cy - 3 + j, P.qinara.dark)
    else:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                L.dot(cx + dx, cy + dy, ivory)
        L.dot(cx, cy, hub)


def waves(L, x0, x1, y, step=5, phase=0):
    """Little foam strokes at a waterline (for ships seen at sea)."""
    for x in range(x0, x1):
        if (x + phase) % step in (0, 1):
            L.dot(x, y, P.water.foam)
        elif (x + phase) % step == 2:
            L.dot(x, y, P.water.shallow)


def ameron_ship(c, name, x, wl, L=17, H=14):
    """Tall angular Ameron ship, bow to the right. wl = keel row. H = main mast height above the deck."""
    m = c.layer(f"{name}-masts")
    s = c.layer(f"{name}-sails")
    h = c.layer(f"{name}-hull")
    b = c.layer(f"{name}-banner")
    deck = wl - 4
    mx1, mx2 = x + round(L * 0.42), x + round(L * 0.76)
    t1, t2 = deck - H, deck - round(H * 0.75)
    m.line(mx1, deck, mx1, t1, P.stone.black).line(mx2, deck, mx2, t2, P.stone.black)
    m.line(mx1 - 3, t1 + 2, mx1 + 3, t1 + 2, P.stone.black)              # main yard
    # main sail: indigo trapezoid, wider at the foot, gold star-wing in the middle
    s.poly([(mx1 - 3, t1 + 3), (mx1 + 4, t1 + 3), (mx1 + 5, deck - 1), (mx1 - 4, deck - 1)], P.ameron.main)
    # fore sails: sharp chalk triangles, the jib running down to the prow
    s.poly([(mx2 + 1, t2 + 1), (mx2 + 1, deck - 1), (x + L + 2, deck - 1)], P.stone.chalk)
    s.poly([(mx2, t2 + 3), (mx2, deck - 1), (mx2 - 2, deck - 1)], P.stone.chalk)
    for (px, py), col in list(s.px.items()):                          # right edges in shadow
        if (px + 1, py) not in s.px:
            s.px[(px, py)] = darker(col, 0.8)
    star_wing(s, mx1 + 1, (t1 + 3 + deck) // 2, big=True)
    s.outline()
    # hull: high stern castle, raked angular prow, gold stripe, dark keel
    h.poly([(x, wl - 8), (x + 4, wl - 8), (x + 4, deck), (x + L - 3, deck), (x + L + 2, wl - 7),
            (x + L - 2, wl + 1), (x + 2, wl + 1)], P.ameron.main)
    tops = {}
    for (px, py) in h.px:
        tops[px] = min(tops.get(px, 99), py)
    for (px, py) in list(h.px):
        if py == wl:
            h.px[(px, py)] = P.ameron.dark
        elif py == wl - 2 and (px - 1, py) in h.px and (px + 1, py) in h.px:
            h.px[(px, py)] = P.ameron.gold
        elif py == tops[px]:
            h.px[(px, py)] = P.ameron.light                           # lit top rail
    h.dot(x + 1, wl - 6, P.ameron.gold).dot(x + 3, wl - 6, P.ameron.gold)  # lit stern windows
    h.outline()
    # banner: swallow-tailed indigo pennant with a gold star, flying forward from the main mast top
    b.rect(mx1 + 1, t1 - 1, 5, 3, P.ameron.main).dot(mx1 + 2, t1, P.ameron.gold)
    b.rect(mx1 + 1, t1 + 1, 5, 1, P.ameron.dark)
    b.dot(mx1 + 6, t1 - 1, P.ameron.main).dot(mx1 + 6, t1 + 1, P.ameron.dark).erase(mx1 + 5, t1, 1, 1)
    b.outline()
    return wl


CRATES = [P.earth.oak, P.qinara.main, P.qinara.ivory, P.earth.tan, P.qinara.dark, P.earth.wood]


def qinara_ship(c, name, x, wl, L=19, rows=(4, 4, 3), sail=True, seed=0):
    """Low wide Qinara cargo ship, bow to the right, deck stacked with crates. rows = crates per tier."""
    m = c.layer(f"{name}-mast")
    s = c.layer(f"{name}-sail")
    h = c.layer(f"{name}-hull")
    k = c.layer(f"{name}-crates")
    b = c.layer(f"{name}-banner")
    deck = wl - 3
    # mast at the stern: under way a battened junk sail carrying the gear-sun, in port bare, flying the gear-sun flag
    mx = x
    top = deck - 14
    m.line(mx, deck, mx, top, P.qinara.lacquer)
    if sail:
        s.poly([(mx - 4, top + 2), (mx + 5, top + 2), (mx + 6, deck - 1), (mx - 5, deck - 1)], P.qinara.main)
        for yy in range(top + 3, deck - 1, 2):
            for xx in range(mx - 6, mx + 7):
                if (xx, yy) in s.px:
                    s.px[(xx, yy)] = P.qinara.dark
        gear_sun(s, mx, (top + 2 + deck - 1) // 2, big=True)
        s.outline()
    # hull: long, low, blunt upturned ends; black lacquer rail, ivory studs, dark keel
    h.poly([(x - 1, deck - 1), (x + 1, deck), (x + L - 1, deck), (x + L + 1, deck - 1),
            (x + L - 1, wl + 1), (x + 1, wl + 1)], P.qinara.main)
    for (px, py) in list(h.px):
        if py <= deck:
            h.px[(px, py)] = P.qinara.lacquer
        elif py == wl:
            h.px[(px, py)] = P.qinara.dark
        elif py == deck + 1 and px % 3 == 1 and (px - 1, py) in h.px and (px + 1, py) in h.px:
            h.px[(px, py)] = P.qinara.ivory
    h.outline()
    # crates: 3x2 faces with dark seams, stacked in tiers
    i = seed
    width = rows[0] * 4 - 1
    x0 = x + 3 + (L - 4 - width) // 2
    for tier, n in enumerate(rows):
        off = x0 + (rows[0] - n) * 2
        by = deck - 3 - tier * 3
        k.rect(off, by, n * 4 - 1, 3, P.earth.darkest)
        for j in range(n):
            col = CRATES[i % len(CRATES)]; i += 1
            bx = off + j * 4
            k.rect(bx, by, 3, 2, col).rect(bx, by, 3, 1, lighter(col, 1.08)).dot(bx + 2, by + 1, darker(col, 0.85))
    k.outline()
    # pennant at the mast top; in port a gear-sun flag on the stern staff
    if sail:
        b.rect(mx + 1, top, 3, 1, P.qinara.main).dot(mx + 1, top + 1, P.qinara.dark)
    else:
        # 7x6 flag: vermilion field, darker bottom row, small ivory gear-sun (ring + 4 teeth, dark hub)
        b.rect(mx + 1, top - 2, 7, 6, P.qinara.main).rect(mx + 1, top + 3, 7, 1, P.qinara.dark)
        cx, cy = mx + 4, top
        for dx, dy in [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1),
                       (0, -2), (-2, 0), (2, 0), (0, 2)]:
            b.dot(cx + dx, cy + dy, P.qinara.ivory)
        b.dot(cx, cy, P.qinara.dark)
    b.outline()
    return wl


def feurian_ship(c, name, x, wl, L=7):
    """Small Feurian ship (a mini unit-ship-feuria): L-px brown hull with a raised stern, square cream sail
    with a red band, and the three-colour pennant (Hartmark, Franiona, Lowmere) at the mast tip.
    wl = keel row (last hull row)."""
    m = c.layer(f"{name}-mast")
    s = c.layer(f"{name}-sail")
    h = c.layer(f"{name}-hull")
    b = c.layer(f"{name}-pennant")
    deck = wl - 2                       # hull rows deck..wl (3 rows)
    mx = x + L // 2
    top = deck - 7
    m.line(mx, deck - 1, mx, top, P.earth.dark)
    # sail: cream square, red band (as on unit-ship-feuria), right column in shadow
    s.rect(mx - 2, deck - 5, 5, 4, P.earth.parchment_light)
    s.rect(mx - 2, deck - 3, 5, 1, P.terrazone.hartmark)
    s.rect(mx + 2, deck - 5, 1, 4, P.earth.parchment).dot(mx + 2, deck - 3, darker(P.terrazone.hartmark, 0.85))
    s.outline()
    # hull: raised stern on the left, lit oak rail, darker keel
    h.rect(x, deck - 1, 2, 1, P.earth.wood)
    h.rect(x, deck, L, 1, P.earth.oak)
    h.rect(x, deck + 1, L, 1, P.earth.wood)
    h.rect(x + 1, wl, L - 2, 1, P.earth.brown)
    h.dot(x + L, deck, P.earth.oak)                                        # little bowsprit tip
    h.outline()
    # pennant: three colours side by side flying from the mast tip
    for i, col in enumerate((P.terrazone.hartmark, P.terrazone.franiona, P.terrazone.lowmere)):
        b.dot(mx + 1 + i, top, col)
        if i < 2:
            b.dot(mx + 1 + i, top + 1, darker(col, 0.85))
    return wl


# ---------------------------------------------------------------------------------------------
# square plates (people)
# ---------------------------------------------------------------------------------------------
def square_plate(c, base, alt, side_col):
    """Cobbled square on the shared oval plate: offset rows of setts, lit upper-left rim, shaded lower-right."""
    def top(x, y, cs):
        col = base if ((x + (y // 2) % 2) // 2 + y) % 3 else alt
        if (x + 1, y + 1) not in cs:
            col = darker(col, 0.85)
        elif (x - 1, y - 1) not in cs:
            col = lighter(col, 1.08)
        return col
    return plate(c, top, side_col)


def tent(c, name, x, y, cloth, w=7, hgt=5):
    """Small A-frame tent, apex at (x + w//2, y), base row y + hgt - 1."""
    t = c.layer(name)
    half = w // 2
    for r in range(hgt):
        span = round((r + 1) * half / hgt)
        for dx in range(-span, span + 1):
            t.dot(x + half + dx, y + r, cloth if dx <= 0 else darker(cloth, 0.8))
    t.dot(x + half, y + hgt - 1, P.earth.darkest).dot(x + half, y + hgt - 2, P.earth.darkest)
    t.dot(x + half, y - 1, P.earth.dark)
    t.outline()
    return t


def well(c, cx, y, tint=None):
    """Stone well: ring top at row y, posts and a little roof above."""
    t = (lambda col: mix(col, tint, 0.2)) if tint else (lambda col: col)
    w = c.layer("well")
    w.line(cx - 3, y - 5, cx - 3, y, t(P.earth.wood)).line(cx + 3, y - 5, cx + 3, y, t(P.earth.brown))
    w.rect(cx - 4, y - 6, 9, 1, t(P.earth.brown)).rect(cx - 3, y - 7, 7, 1, t(P.earth.wood))
    w.rect(cx - 1, y - 8, 3, 1, t(P.earth.wood))
    w.rect(cx - 3, y, 7, 3, t(P.stone.mid))
    w.rect(cx - 3, y, 7, 1, t(P.stone.light)).rect(cx - 2, y, 5, 1, P.water.deep)
    w.rect(cx - 3, y + 2, 7, 1, t(P.stone.dark)).dot(cx + 3, y + 1, t(P.stone.dark))
    w.dot(cx - 1, y + 1, t(P.stone.light))
    w.line(cx, y - 5, cx, y - 1, P.earth.rust)                       # rope
    w.outline()
    return w




def crowd_person(L, x, y, body, skin):
    """Crowd figure 3x4 seen from the front-above: skin head pixel over a 3px darker body
    (right column in shadow), two dark legs with cobble showing between them."""
    sh = darker(body, 0.78)
    L.dot(x, y, skin)
    L.rect(x - 1, y + 1, 3, 1, body).dot(x + 1, y + 1, sh)
    L.rect(x - 1, y + 2, 3, 1, darker(body, 0.88)).dot(x + 1, y + 2, darker(sh, 0.9))
    L.dot(x - 1, y + 3, P.earth.darkest).dot(x + 1, y + 3, P.earth.darkest)


def queue_person(L, x, y, body, skin, face=1):
    """Queue figure 3x4 with ONE hand reaching forward (face=1 right, -1 left): head, a solid 3x2 coat
    (back column in shadow), two legs, and a skin hand one pixel in front at chest height."""
    L.dot(x, y, skin)
    L.rect(x - 1, y + 1, 3, 2, body).dot(x + face, y + 2, darker(body, 0.85)).dot(x - face, y + 1, darker(body, 0.8))
    L.dot(x - face, y + 2, darker(body, 0.7))
    L.dot(x - 1, y + 3, darker(body, 0.5)).dot(x + 1, y + 3, darker(body, 0.5))
    L.dot(x + 2 * face, y + 1, P.skin.light)


def tipped_stall(c, ox, oy, cloth):
    """Market stall knocked over: counter upside down with its two legs in the air, the striped awning
    torn off and slanted at 45 degrees, its top end against the counter and its foot on the cobbles.
    Counter (ox..ox+5, oy+3..oy+4), legs (oy..oy+2), awning band x ox+6..ox+10, rows oy-1..oy+5."""
    st = c.layer("stall-tipped")
    st.rect(ox, oy + 3, 6, 1, P.earth.oak).rect(ox, oy + 4, 6, 1, P.earth.wood)
    st.dot(ox + 5, oy + 3, P.earth.wood).dot(ox + 5, oy + 4, P.earth.brown).dot(ox + 2, oy + 4, P.earth.brown)
    st.line(ox + 1, oy, ox + 1, oy + 2, P.earth.oak).line(ox + 4, oy, ox + 4, oy + 2, P.earth.wood)
    st.outline()
    aw = c.layer("awning-slanted")
    for k in range(5):                      # 45-degree band, 3 px thick, alternating cloth / cream stripes
        col = cloth if k % 2 == 0 else P.earth.parchment_light
        for j in range(3):
            aw.dot(ox + 6 + k, oy - 1 + k + j, col if j < 2 else darker(col, 0.8))
    aw.outline()
    return st


# ---------------------------------------------------------------------------------------------
# 1. People too low: protests at dusk
# ---------------------------------------------------------------------------------------------
def people_low():
    c = Canvas(48, 40)
    DUSK = P.sky.dusk
    d = lambda col, t=0.3: mix(col, DUSK, t)                           # noqa: E731
    g, cs = square_plate(c, d(P.stone.light, 0.25), d(P.stone.mid, 0.3), d(P.earth.brown, 0.2))

    # camp at the back of the square: tents pitched all round the well
    tent(c, "tent-back-left", 15, 15, d(P.green.greywood, 0.2), w=5, hgt=5)
    tent(c, "tent-back-right", 29, 14, d(P.earth.tan, 0.25), w=5, hgt=5)
    tent(c, "tent-left", 8, 15, d(P.earth.parchment, 0.25), w=7, hgt=7)
    tent(c, "tent-right", 33, 15, d(P.terrazone.lowmere, 0.1), w=7, hgt=7)
    well(c, 24, 19, tint=DUSK)

    # one clearly tipped stall at the front-left, bright produce spilled beside it
    tipped_stall(c, 7, 29, P.terrazone.franiona)
    sp = c.layer("produce-spilled")
    sp.dot(5, 30, P.warm.terracotta).dot(5, 32, P.warm.orb).dot(10, 35, P.green.field_light)

    # crowd: staggered rows of 3x4 people, cobble showing between them (back to front)
    clothes = [d(P.terrazone.hartmark, 0.2), d(P.terrazone.lowmere, 0.2), d(P.earth.leather, 0.15)]
    skins = [mix(s, P.ambio.flame, 0.08) for s in (P.skin.light, P.skin.mid, P.skin.warm, P.skin.tan)]
    rows = [(22, range(13, 34, 4)), (26, range(19, 44, 4)), (30, range(21, 42, 4)), (34, range(23, 32, 4))]
    i = 0
    for r, (y, xs) in enumerate(rows):
        L = c.layer(f"crowd-row-{r + 1}")
        for x in xs:
            crowd_person(L, x, y, clothes[(i * 2 + r) % 3], skins[(i * 3 + r) % 4])
            i += 1

    # banners and torches raised above the crowd, held by people in it
    poles = c.layer("banner-poles")
    cloth = c.layer("banners")
    for bx, by, col in ((21, 30, P.terrazone.hartmark), (33, 30, P.earth.parchment_light),
                        (39, 26, P.terrazone.franiona)):
        poles.line(bx, by - 7, bx, by - 1, P.earth.dark)
        cloth.rect(bx + 1, by - 7, 4, 3, col).rect(bx + 1, by - 5, 4, 1, darker(col, 0.8))
        cloth.dot(bx + 4, by - 4, darker(col, 0.8))
    cloth.outline()
    tc = c.layer("torches")
    holders = [(13, 22), (29, 22), (23, 26), (31, 26), (37, 30), (27, 34)]
    for hx, hy in holders:
        tx, ty = hx + 1, hy - 2                      # short pole resting on the shoulder, flame above
        tc.line(tx, ty, tx, hy, P.earth.brown)
        tc.dot(tx, ty - 1, P.ambio.flame_core).dot(tx, ty - 2, P.ambio.flame).dot(tx - 1, ty - 1, P.warm.ember_hot)
        tc.dot(tx + 1, ty - 1, P.ambio.flame).dot(tx, ty - 3, P.ambio.spark)

    # warm torchlight on the cobbles around the crowd
    for hx, hy in holders:
        for (px, py), col in list(g.px.items()):
            if (px - hx) ** 2 + ((py - hy - 4) * 1.5) ** 2 <= 10:
                g.px[(px, py)] = mix(col, P.ambio.flame, 0.22)
    return c.save(OUT / "state-people-low.svg")


# ---------------------------------------------------------------------------------------------
# 2. People too high: an endless festival
# ---------------------------------------------------------------------------------------------
def people_high():
    c = Canvas(48, 40)
    g, cs = square_plate(c, P.stone.pale, P.stone.light, P.earth.brown)

    # stage at the back: curtain, canopy on posts, platform, a lute player
    cu = c.layer("stage-curtain")
    cu.rect(17, 11, 14, 7, P.terrazone.lowmere)
    for px in range(18, 31, 3):
        cu.rect(px, 11, 1, 7, darker(P.terrazone.lowmere, 0.8))
    sg = c.layer("stage")
    sg.rect(15, 18, 18, 1, P.earth.oak).rect(15, 19, 18, 2, P.earth.wood)
    for px in range(17, 33, 3):
        sg.dot(px, 19, P.earth.brown)
    sg.rect(15, 20, 18, 1, P.earth.brown)
    sg.line(16, 10, 16, 17, P.earth.brown).line(31, 10, 31, 17, P.earth.brown)
    sg.rect(15, 9, 18, 2, P.terrazone.hartmark).rect(15, 8, 18, 1, darker(P.terrazone.hartmark, 0.85))
    for px in range(15, 33, 2):
        sg.dot(px, 11, P.terrazone.franiona)                           # scalloped valance
    sg.outline()
    pf = c.layer("performer")
    person(pf, 23, 14, P.terrazone.franiona, head=P.skin.light)
    pf.dot(22, 13, P.skin.light).dot(24, 13, P.skin.light)             # arms up, singing
    pf.line(26, 13, 26, 16, P.earth.oak).dot(27, 16, P.earth.wood)     # a lute held up
    pf.outline()

    # garland poles at both sides and garlands to the canopy, bunting along the top
    gp = c.layer("garland-poles")
    gp.line(4, 7, 4, 25, P.earth.brown).line(43, 7, 43, 25, P.earth.brown)
    gp.dot(4, 6, P.warm.orb).dot(43, 6, P.warm.orb)
    gp.outline()
    ga = c.layer("garlands")
    flags = [P.season.blossom, P.warm.orb, P.green.field_light, P.aether.light, P.warm.terracotta]
    for (x0, y0, x1, y1) in ((5, 8, 15, 9), (32, 9, 42, 8), (5, 13, 15, 12), (32, 12, 42, 13)):
        n = x1 - x0
        for k in range(n + 1):
            yy = round(y0 + (y1 - y0) * k / n + 2.2 * (1 - (2 * k / n - 1) ** 2))
            ga.dot(x0 + k, yy, flags[k % len(flags)] if k % 2 else P.earth.dark)
    for k in range(15, 33):
        ga.dot(k, 7, flags[k % len(flags)] if k % 2 else P.earth.dark)

    # stalls stripped bare: striped awnings over empty counters, an empty crate with its lid off
    st = c.layer("stalls-bare")
    for sx, cl in ((6, P.terrazone.franiona), (35, P.terrazone.lowmere)):
        st.line(sx, 18, sx, 25, P.earth.brown).line(sx + 6, 18, sx + 6, 25, P.earth.brown)
        st.rect(sx - 1, 17, 9, 2, cl)
        for k in range(sx - 1, sx + 8, 2):
            st.dot(k, 17, P.earth.parchment_light).dot(k, 18, P.earth.parchment_light)
        st.rect(sx, 23, 7, 1, P.earth.oak).rect(sx, 24, 7, 2, P.earth.wood).rect(sx + 1, 24, 5, 1, P.earth.brown)
    st.rect(14, 23, 3, 2, P.earth.oak).dot(15, 23, P.earth.darkest)
    st.outline()

    # a few dancers in front of the stage
    cr = c.layer("dancers")
    clothes = [P.terrazone.lowmere, P.season.blossom_deep, P.green.leaf, P.terrazone.hartmark, P.earth.tan,
               P.warm.terracotta, P.aether.crystal_deep, P.terrazone.franiona]
    for i, (xx, yy) in enumerate([(20, 22), (25, 22)]):
        person(cr, xx, yy, clothes[i * 3 % len(clothes)], head=SKINS[i % 4])
        cr.dot(xx - 1, yy, P.skin.light).dot(xx + 1, yy, P.skin.light)  # arms up
    cr.outline()

    # the long queue: snakes from the front of the square, turns at the left, and climbs to the bare
    # right-hand stall. Everyone reaches ONE hand forward, towards the person ahead / the stall.
    q = c.layer("queue")
    upper = [(33, 23), (28, 26), (23, 27), (18, 27), (13, 27)]           # facing right, toward the stall
    turn = [(8, 29)]
    lower = [(13, 32), (18, 33), (23, 33), (28, 33), (33, 32)]           # facing left, toward the turn
    for i, (xx, yy) in enumerate(upper + turn):
        queue_person(q, xx, yy, clothes[(i + 3) % len(clothes)], SKINS[(i + 1) % 4], face=1)
    for i, (xx, yy) in enumerate(lower):
        queue_person(q, xx, yy, clothes[(i + 1) % len(clothes)], SKINS[(i + 2) % 4], face=-1)
    q.outline()
    return c.save(OUT / "state-people-high.svg")


# ---------------------------------------------------------------------------------------------
# harbour plates (independence)
# ---------------------------------------------------------------------------------------------
QUAY = 27   # first quay row; sea above (rows 18..26 of the oval)


def harbour_plate(c, sea=P.water.sea, ripple=P.water.shallow, quay=P.stone.light, quay_alt=P.stone.mid):
    """Harbour on the shared oval plate: a sea basin ringed by a thin stone harbour wall at the back,
    a stone quay in front (lit edge, shaded lower-right rim)."""
    def top(x, y, cs):
        if y < QUAY:
            edge = any(n not in cs for n in ((x, y - 1), (x - 1, y), (x + 1, y)))
            if edge:
                return P.stone.pale if y < 22 else P.stone.light           # harbour wall
            if y == QUAY - 1:
                return P.water.deep                                    # shadow under the quay lip
            return ripple if (x * 3 + y * 7) % 11 == 0 else sea
        if y == QUAY:
            return P.stone.chalk                                       # lit quay edge
        col = quay if ((x + (y % 2) * 2) // 4 + y) % 2 else quay_alt
        if (x + 1, y + 1) not in cs:
            col = darker(col, 0.85)
        return col
    return plate(c, top, P.earth.brown)


def crate_hollow(L, x, y):
    """Qinara crate (4x3, vermilion frame) with a faceless Hollow inside, aether glow in its chest."""
    L.rect(x, y, 4, 3, P.qinara.main).rect(x, y, 4, 1, lighter(P.qinara.main, 1.08))
    L.rect(x + 1, y + 1, 2, 1, P.stone.pale).dot(x + 2, y + 1, P.aether.light)
    L.dot(x + 3, y + 2, P.qinara.dark).dot(x + 3, y + 1, P.qinara.dark)


# ---------------------------------------------------------------------------------------------
# 3. Independence too low: outsiders set the terms
# ---------------------------------------------------------------------------------------------
def independence_low():
    c = Canvas(48, 40)
    g, cs = harbour_plate(c)

    WL = QUAY - 2                                       # keel row of the moored ships
    feurian_ship(c, "ship-feuria", 3, WL, L=7)
    qinara_ship(c, "ship-qinara", 14, WL, L=13, rows=(3, 3, 2), sail=False, seed=0)
    ameron_ship(c, "ship-ameron", 29, WL, L=14, H=15)

    # Hollows stacked in Qinara crates, one already unpacked and standing
    hl = c.layer("hollows-stacked")
    for bx, by in ((7, 32), (11, 32), (15, 32), (9, 29), (13, 29)):
        crate_hollow(hl, bx, by)
    hl.outline()
    ho = c.layer("hollow-standing")
    ho.dot(19, 29, P.stone.pale).rect(18, 30, 3, 2, P.stone.light).dot(19, 30, P.aether.light)
    ho.dot(20, 30, P.stone.mid).dot(18, 32, P.earth.wood).dot(20, 32, P.earth.wood)
    ho.outline()

    # Qinara clerks counting tolls at a lacquer desk
    ck = c.layer("clerks-qinara")
    for xx, yy, sk in ((23, 29, P.skin.light), (27, 29, P.skin.mid)):
        person(ck, xx, yy, P.qinara.main, head=sk, legs=P.qinara.dark)
        ck.dot(xx, yy - 1, P.qinara.lacquer)                             # black cap
    ck.outline()
    dk = c.layer("toll-desk")
    dk.rect(21, 32, 9, 1, P.qinara.lacquer).rect(21, 33, 9, 2, P.qinara.dark).rect(22, 33, 7, 1, P.qinara.main)
    dk.rect(22, 31, 3, 1, P.earth.parchment_light).dot(24, 31, P.earth.parchment)
    dk.dot(27, 31, P.warm.orb).dot(28, 31, P.warm.orb_deep)               # counted orbs
    dk.outline()

    # Ameron soldiers on guard at the front of the quay, clear of the hull behind them; each one its own
    # outlined figure (gold crest, indigo coat with gold breast star) with a spear at his side
    for n, (sx, sy) in enumerate(((31, 30), (36, 30), (41, 30)), 1):
        so = c.layer(f"soldier-ameron-{n}")
        so.dot(sx, sy - 1, P.ameron.gold).dot(sx, sy, P.skin.mid)
        so.rect(sx - 1, sy + 1, 3, 2, P.ameron.main).dot(sx + 1, sy + 1, P.ameron.dark).dot(sx + 1, sy + 2, P.ameron.dark)
        so.dot(sx, sy + 1, P.ameron.gold)
        so.dot(sx - 1, sy + 3, P.ameron.dark).dot(sx + 1, sy + 3, P.ameron.dark)
        so.line(sx + 2, sy - 1, sx + 2, sy + 3, P.stone.light).dot(sx + 2, sy - 2, P.stone.bone)
        so.outline()
    return c.save(OUT / "state-independence-low.svg")


# ---------------------------------------------------------------------------------------------
# 4. Independence too high: Feuria stands isolated
# ---------------------------------------------------------------------------------------------
def independence_high():
    c = Canvas(48, 40)
    g, cs = harbour_plate(c, ripple=mix(P.water.sea, P.water.shallow, 0.5),
                          quay_alt=mix(P.stone.mid, P.green.greywood, 0.3))

    # harbour mouth: two squat stone pier towers and a heavy chain sagging between them
    tw = c.layer("pier-towers")
    for tx in (9, 34):
        tw.rect(tx, 15, 5, 8, P.stone.light).rect(tx + 3, 15, 2, 8, P.stone.mid)
        tw.rect(tx - 1, 14, 7, 2, P.stone.chalk).rect(tx + 4, 14, 2, 2, P.stone.light)
        tw.dot(tx, 13, P.stone.chalk).dot(tx + 2, 13, P.stone.chalk).dot(tx + 4, 13, P.stone.light)
        tw.rect(tx + 1, 17, 2, 2, P.stone.dark)
        tw.rect(tx, 22, 5, 1, P.water.foam)
    tw.outline()
    ch = c.layer("chain")
    x0, x1, y0 = 15, 32, 18
    for k in range(x1 - x0 + 1):
        t = k / (x1 - x0)
        yy = round(y0 + 3.5 * (1 - (2 * t - 1) ** 2))
        ch.dot(x0 + k, yy, P.stone.dark if k % 2 else P.stone.pale)
        ch.dot(x0 + k, yy + 1, P.stone.black if k % 2 == 0 else P.stone.dark)

    # weeds between the quay stones (nobody walks here)
    wd = c.layer("weeds")
    for wx, wy in ((7, 30), (14, 36), (25, 29), (31, 36), (21, 34), (11, 35), (24, 36)):
        wd.dot(wx, wy, P.green.moss).dot(wx + 1, wy - 1, P.green.leaf)

    # bales of cloth rotting on the quay: slate and cream rolls, mould creeping over them
    bl = c.layer("cloth-bales")
    for bx, by, col in ((8, 32, P.terrazone.lowmere), (14, 32, P.earth.parchment_light),
                        (11, 29, P.earth.parchment), (17, 29, P.terrazone.lowmere),
                        (14, 26, P.earth.parchment_light)):
        bl.rect(bx, by, 6, 3, col).rect(bx, by + 2, 6, 1, darker(col, 0.8))
        bl.rect(bx + 5, by, 1, 3, lighter(col, 1.1)).dot(bx + 5, by + 1, darker(col, 0.65))   # rolled end
        bl.rect(bx + 2, by, 1, 3, P.earth.brown)                                              # cord
    for mx, my in ((9, 33), (10, 34), (15, 33), (18, 34), (12, 30), (19, 31), (17, 30), (15, 27), (16, 28),
                   (8, 34), (13, 31)):
        bl.dot(mx, my, P.green.moss if (mx + my) % 2 else P.green.greywood)
    bl.outline()

    # shuttered hut: timber, closed shutters nailed shut, barred door
    ht = c.layer("hut-shuttered")
    ht.rect(26, 27, 13, 8, P.earth.wood).rect(34, 27, 5, 8, P.earth.brown)
    for yy in range(28, 35, 2):
        ht.rect(26, yy, 8, 1, darker(P.earth.wood, 0.9))
    ht.poly([(25, 28), (32.5, 20), (40, 28)], P.earth.rust)
    ht.poly([(32.5, 20), (40, 28), (32.5, 28)], darker(P.earth.rust, 0.8))
    ht.rect(27, 29, 4, 3, P.earth.dark)
    ht.dot(28, 29, P.earth.leather).dot(29, 31, P.earth.leather)
    ht.line(26, 30, 31, 30, P.earth.oak)                                   # plank across the shutters
    ht.rect(35, 30, 3, 5, P.earth.darkest).line(34, 32, 38, 32, P.earth.oak)  # barred door
    ht.dot(39, 33, P.green.moss).dot(39, 34, P.green.moss)
    ht.outline()

    # an idle bollard with a coil of unused rope
    bd = c.layer("bollard")
    bd.rect(22, 28, 2, 2, P.stone.dark).rect(21, 30, 4, 1, P.earth.oak).dot(24, 30, P.earth.wood)
    bd.outline()

    # a single gull over the empty sea
    gl = c.layer("gull")
    gl.dot(19, 7, P.stone.mid).dot(20, 6, P.stone.bone).dot(21, 6, P.stone.bone).dot(22, 7, P.stone.bone)
    gl.dot(23, 7, P.stone.chalk)
    gl.dot(24, 7, P.stone.bone).dot(25, 6, P.stone.bone).dot(26, 6, P.stone.bone).dot(27, 7, P.stone.mid)
    gl.dot(23, 8, P.stone.light)
    return c.save(OUT / "state-independence-high.svg")


# ---------------------------------------------------------------------------------------------
# 5. Ameron at sea, 6. Qinara at sea
# ---------------------------------------------------------------------------------------------
def presence_ameron():
    c = Canvas(70, 25)
    ameron_ship(c, "ship-ameron-1", 2, 22, L=16, H=13)
    ameron_ship(c, "ship-ameron-3", 48, 22, L=16, H=13)
    ameron_ship(c, "ship-ameron-2", 24, 23, L=19, H=16)
    w = c.layer("wake")
    waves(w, 0, 70, 24, step=6, phase=1)
    return c.save(OUT / "presence-ameron.svg")


def presence_qinara():
    c = Canvas(70, 25)
    qinara_ship(c, "ship-qinara-1", 6, 23, L=17, rows=(4, 3, 2), seed=0)
    qinara_ship(c, "ship-qinara-2", 29, 23, L=17, rows=(4, 4, 3), seed=2)
    qinara_ship(c, "ship-qinara-3", 52, 23, L=15, rows=(3, 3, 2), seed=4)
    w = c.layer("wake")
    waves(w, 0, 70, 24, step=7, phase=3)
    return c.save(OUT / "presence-qinara.svg")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for fn in (people_low, people_high, independence_low, independence_high, presence_ameron, presence_qinara):
        print(fn())
