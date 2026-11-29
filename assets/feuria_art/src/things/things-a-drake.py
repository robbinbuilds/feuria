#!/usr/bin/env python3
"""Feuria thing-drake (unit "things-a"), drawn in code with pixl: a heavy working riding drake.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/things/things-a-drake.py [OUT.svg]
(things-a.py also calls make_drake() from here.)

Why code and not espresso: espresso's drakes (work/things/things-a/drake_*.svg) came out as thin
horse/dog shapes with lizard tails. This file defines the drake look everywhere, so it is drawn
pixel by pixel to the brief: a draught-horse build, a blunt reptile head with a heavy brow and two
swept-back horns, one green-brown hide, a spinal ridge of small plates, saddle, blanket, breast
collar, girth, bridle with a leather blinker cup, brass buckles. Light from the top-left.
Every part is its own <g id> layer.
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, darker, lighter, mix, OUTLINE  # noqa: E402

W = H = 48
HY = 4                                         # head drop (head carried low and forward)
GROUND = 44                                    # bottom row of the feet (outline below it on row 45)

# ---- colours -----------------------------------------------------------------------------------
HIDE_HI = mix(P.green.leaf, P.green.field, 0.18)          # top of the back, lit from the top-left
HIDE = mix(P.green.leaf, P.green.moss, 0.45)              # olive green hide
HIDE_MID = mix(P.green.moss, P.earth.wood, 0.30)          # green-brown flank (transition to belly)
HIDE_SH = mix(P.green.moss, P.green.forest_dark, 0.55)    # lower-right shade
HIDE_FAR = mix(P.green.forest_dark, P.green.moss, 0.35)   # far-side legs (in shadow)
HIDE_FAR_SH = darker(HIDE_FAR, 0.82)
BELLY = P.earth.oak                                       # brown-tan underbelly
BELLY_HI = mix(P.earth.oak, P.earth.tan, 0.5)
BELLY_SH = P.earth.wood
PLATE = mix(P.earth.wood, P.green.moss, 0.25)             # spinal ridge plates
PLATE_HI = mix(P.earth.oak, P.green.leaf, 0.2)
HORN = P.earth.tan
HORN_HI = P.earth.parchment
HORN_SH = P.earth.oak
HORN_FAR = P.earth.wood
CLAW = P.stone.chalk
LEATHER = P.earth.brown
LEATHER_HI = P.earth.wood
LEATHER_SH = P.earth.leather
LEATHER_DK = P.earth.darkest
BLANKET = P.terrazone.hartmark                            # Hartmark red-brown saddle blanket
BLANKET_SH = darker(P.terrazone.hartmark, 0.8)
BRASS = P.terrazone.hartmark_trim
BRASS_HI = lighter(P.terrazone.hartmark_trim, 1.15)
BRASS_SH = darker(P.terrazone.hartmark_trim, 0.68)
IRON = P.stone.mid
IRON_SH = P.stone.dark


# ---- mask helpers ------------------------------------------------------------------------------
def ell(cx, cy, rx, ry):
    return {(x, y) for y in range(H) for x in range(W)
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0}


def rect(x, y, w, h):
    return {(xx, yy) for yy in range(y, y + h) for xx in range(x, x + w)}


def poly(pts):
    tmp = Canvas(W, H).layer("t")
    tmp.poly(pts, "#000000")
    return set(tmp.px)


def bezier_tube(p0, p1, p2, r0, r1, steps=60):
    out = set()
    for i in range(steps + 1):
        t = i / steps
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        r = r0 + (r1 - r0) * t
        out |= {(xx, yy) for yy in range(int(y - r) - 1, int(y + r) + 2) for xx in range(int(x - r) - 1, int(x + r) + 2)
                if math.hypot(xx + 0.5 - x, yy + 0.5 - y) <= r}
    return out


def n4(x, y):
    return ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))


def cel(mask, base, hi, sh, hi_rows=1, sh_rows=1, solid=None):
    """Flat cel shading of a mask: lit top edge, dark lower-right edge. `solid` = pixels that count
    as 'inside' for the edge test (so a part touching another part is not shaded on that side)."""
    solid = mask | (solid or set())
    out = {}
    for (x, y) in mask:
        col = base
        if any((x, y - k) not in solid for k in range(1, hi_rows + 1)):
            col = hi
        if any((x + k, y) not in solid or (x, y + k) not in solid for k in range(1, sh_rows + 1)):
            col = sh
        out[(x, y)] = col
    return out


# ---- the drake ---------------------------------------------------------------------------------
def make_drake():
    # --- silhouette masks
    haunch = ell(13.5, 25.0, 6.5, 7.0)
    barrel = ell(21.0, 26.0, 11.0, 7.5)
    chest = ell(29.5, 25.5, 6.5, 8.5)
    neck = poly([(26, 21), (30, 17), (34, 14), (38, 12), (40, 16), (39, 21), (37, 24), (36, 28), (29, 29)])
    torso = haunch | barrel | chest | neck

    # the head is drawn in its own local frame and dropped HY rows (carried low and forward)
    skull = ell(38.5, 12.0, 4.5, 3.6)
    snout = rect(40, 11, 7, 6) - {(46, 11), (46, 16)}
    jaw = rect(37, 14, 4, 3)
    head_l = (skull | snout | jaw | {(39, 8), (40, 8), (41, 9)}) - {(34, 9), (34, 14), (34, 15)}  # brow bump
    head = {(x, y + HY) for (x, y) in head_l}

    tail = bezier_tube((10.5, 22.5), (1.5, 27.0), (2.5, 39.0), 4.0, 1.6) | bezier_tube((2.5, 39.0), (3.0, 42.5), (7.5, 43.0), 1.6, 0.6)
    tail -= torso

    # legs: thick columns, 5 px near, 4 px far, all feet on GROUND
    near_hind = ell(14.0, 29.5, 5.0, 5.5) | rect(12, 33, 5, GROUND - 33 + 1) | rect(11, GROUND - 1, 7, 2)
    near_front = ell(32.0, 30.0, 3.5, 4.5) | rect(30, 32, 5, GROUND - 32 + 1) | rect(29, GROUND - 1, 7, 2)
    far_hind = rect(16, 31, 5, GROUND - 31 + 1) | rect(17, GROUND - 1, 4, 2)
    far_front = rect(25, 31, 5, GROUND - 31 + 1) | rect(25, GROUND - 1, 5, 2)
    near_legs = near_hind | near_front
    far_legs = (far_hind | far_front) - torso - near_legs
    near_hind -= set()
    body_all = torso | head | tail | near_legs | far_legs

    # spinal ridge: small plates along the top line, from the poll over the back and hips to the tail
    def top_y(x, mask):
        ys = [y for (xx, y) in mask if xx == x]
        return min(ys) if ys else None

    plates = {}
    for x in (31, 28, 13, 10, 7):          # the saddle and blanket cover the middle of the back
        y = top_y(x, torso | tail)
        if y is None:
            continue
        plates[(x, y - 1)] = PLATE_HI
        plates[(x + 1, y - 1)] = PLATE
        if x not in (7,):
            plates[(x, y - 2)] = PLATE_HI
    for (x, y) in [(5, 25), (4, 27)]:          # tail plates
        plates[(x, y)] = PLATE
    for p in list(plates):
        if p in body_all:
            plates.pop(p)

    # horns: two short swept-back horns from the back of the skull
    horn_near = {(36, 8): HORN, (35, 8): HORN_HI, (34, 8): HORN, (35, 9): HORN_SH, (34, 9): HORN_SH,
                 (33, 8): HORN_SH, (33, 7): HORN_HI, (32, 7): HORN, (31, 7): HORN_SH, (30, 6): HORN}
    horn_far = {(38, 8): HORN_FAR, (37, 8): HORN_FAR, (37, 7): HORN_FAR, (36, 7): HORN_FAR, (35, 6): HORN_FAR,
                (34, 6): HORN_FAR, (33, 5): HORN_FAR}
    horn_far = {p: c for p, c in horn_far.items() if p not in head_l and p not in horn_near}
    horn_near = {p: c for p, c in horn_near.items() if p not in head_l}
    horn_far = {(x, y + HY): c for (x, y), c in horn_far.items()}
    horn_near = {(x, y + HY): c for (x, y), c in horn_near.items()}

    union = body_all | set(plates) | set(horn_near) | set(horn_far)

    c = Canvas(W, H)
    # outline around the whole animal
    ol = c.layer("outline")
    for (x, y) in union:
        for q in n4(x, y):
            if q not in union and 0 <= q[0] < W and 0 <= q[1] < H:
                ol.px[q] = OUTLINE

    # far-side legs (shadowed), separated from the near legs by an outline
    fl = c.layer("legs-far")
    fl.px.update(cel(far_legs, HIDE_FAR, HIDE_FAR, HIDE_FAR_SH, solid=torso))
    for (x, y) in far_legs:
        if any(q in near_legs for q in n4(x, y)):
            fl.px[(x, y)] = OUTLINE
        if y == GROUND - 1 and (x, y + 1) in far_legs:
            pass
    fc = c.layer("claws-far")
    for x in (18, 20, 26, 28):
        if (x, GROUND) in far_legs:
            fc.dot(x, GROUND, mix(CLAW, HIDE_FAR, 0.45))
    for x in (19, 27):
        if (x, GROUND) in far_legs:
            fl.px[(x, GROUND)] = OUTLINE

    # tail
    tl = c.layer("tail")
    tl.px.update(cel(tail, HIDE, HIDE_HI, HIDE_SH, solid=torso))
    for (x, y) in tail:                                        # tan underside of the tail
        if x <= 9 and y > 30 and ((x + 1, y) not in tail | torso or (x, y + 1) not in tail):
            tl.px[(x, y)] = BELLY_SH if (x + y) % 3 else darker(BELLY_SH, 0.85)

    # body: hide on top, green-brown flank, tan belly underneath
    bd = c.layer("body")
    bot = {}
    for (x, y) in torso:
        bot[x] = max(bot.get(x, -1), y)
    for (x, y) in torso:
        col = HIDE
        if (x, y - 1) not in torso or (x, y - 2) not in torso:
            col = HIDE_HI
        depth = bot[x] - y                                     # rows above the bottom of the column
        if 4 <= depth <= 5 and 17 <= x <= 35:
            col = HIDE_MID
        if depth <= 3 and 17 <= x <= 35:
            col = BELLY if depth >= 1 else BELLY_SH
            if depth == 3:
                col = BELLY_HI
        if (x + 1, y) not in torso | head and depth > 3:
            col = HIDE_SH
        bd.px[(x, y)] = col
    for (x, y) in torso:                                       # throat: tan under the neck and jaw
        if (x + 1, y) not in torso and y >= 16 and (x + 1, y) not in head:
            bd.px[(x, y)] = BELLY
            if (x - 1, y) in torso:
                bd.px[(x - 1, y)] = BELLY_HI if y < 24 else bd.px[(x - 1, y)]
            if y % 2 == 0:                                      # throat scutes (banded underside)
                bd.px[(x, y)] = BELLY_SH
    for (x, y), col in list(bd.px.items()):                     # belly scutes: transverse bands
        if col in (BELLY, BELLY_HI) and x % 3 == 0 and x <= 33 and bot[x] - y <= 3:
            bd.px[(x, y)] = BELLY_SH
    for (x, y) in torso:                                        # a few scale marks on the flank
        if (x % 4 == 1 and y % 4 == 1) or (x % 4 == 3 and y % 4 == 3):
            if bd.px.get((x, y)) == HIDE and 4 < bot[x] - y:
                bd.px[(x, y)] = mix(HIDE, HIDE_SH, 0.6)
    # muscle lines: haunch curve and shoulder curve (cel shade lines, not black)
    for (x, y) in [(18, 21), (19, 22), (19, 23), (20, 24), (20, 25), (20, 26)]:
        bd.px[(x, y)] = HIDE_SH if (x, y) in torso else None
    for (x, y) in [(27, 21), (26, 22), (26, 23), (26, 24), (26, 25)]:
        if (x, y) in torso:
            bd.px[(x, y)] = HIDE_SH
    bd.px = {p: v for p, v in bd.px.items() if v}

    # near legs: thick columns, cel shaded, separated from the barrel by a shade line
    def leg_layer(name, mask, toes):
        l = c.layer(name)
        sh = cel(mask, HIDE, HIDE, HIDE_SH, solid=torso)
        for (x, y) in mask:
            col = sh[(x, y)]
            xs = [xx for (xx, yy) in mask if yy == y]
            if x == min(xs) and y > 33:
                col = HIDE_HI                                   # lit front-left edge of the column
            if (x, y) in torso and (x, y + 1) not in mask:
                col = HIDE_SH
            l.px[(x, y)] = col
        for (x, y) in mask:                                     # where the leg overlaps the body: a rim
            if (x, y) in torso and any(q in torso and q not in mask for q in n4(x, y)) and y >= 24:
                l.px[(x, y)] = mix(HIDE_SH, OUTLINE, 0.3)
        for x in toes:                                          # toe splits + pale claws
            l.px[(x, GROUND)] = OUTLINE
        return l

    leg_layer("leg-hind-near", near_hind - head, toes=(12, 15))
    leg_layer("leg-front-near", near_front - head, toes=(30, 33))
    cl = c.layer("claws")
    for x in (10, 13, 16, 28, 31, 34):
        cl.dot(x, GROUND, CLAW)
    cl.dot(17, GROUND, mix(CLAW, HIDE_SH, 0.5)).dot(35, GROUND, mix(CLAW, HIDE_SH, 0.5))

    # head: broad blunt snout, heavy brow, tan lower jaw
    hd = c.layer("head")
    for (x, y) in head_l:
        col = HIDE
        if (x, y - 1) not in head_l:
            col = HIDE_HI
        if (x + 1, y) not in head_l or (x, y + 1) not in head_l:
            col = HIDE_SH
        if y >= 15 and x >= 37:
            col = BELLY if (x, y + 1) in head_l else BELLY_SH     # lower jaw
        hd.px[(x, y)] = col
    for x in range(42, 47):                                     # top of the snout catches light
        if (x, 11) in head_l:
            hd.px[(x, 11)] = HIDE_HI
    brow = c.layer("brow-ridge")                                # heavy ridge over the eye
    for (x, y) in [(37, 10), (38, 10), (39, 10), (40, 10), (41, 10), (41, 11)]:
        brow.dot(x, y, HIDE_SH)
    for (x, y) in [(37, 9), (38, 9), (39, 8), (40, 8), (41, 9)]:
        if (x, y) in head_l:
            brow.dot(x, y, HIDE_HI)
    face = c.layer("mouth")
    for x in range(40, 47):                                     # closed, calm mouth line
        face.dot(x, 15, darker(HIDE_SH, 0.7))
    face.dot(39, 14, darker(HIDE_SH, 0.7))
    face.dot(45, 12, darker(HIDE_SH, 0.6))                      # nostril
    face.dot(46, 12, HIDE_SH)

    # horns (far one first, darker)

    # spinal plates
    pl = c.layer("spine-plates"); pl.px.update(plates)

    # tack: blanket, saddle, girth, breast collar, buckles, stirrup
    bl = c.layer("saddle-blanket")
    blanket = set()
    for x in range(15, 28):
        y0 = top_y(x, torso)
        for y in range(y0, y0 + 7 + (1 if 17 <= x <= 25 else 0)):
            blanket.add((x, y))
    for (x, y) in blanket:
        col = BLANKET
        if (x, y + 1) not in blanket or (x + 1, y) not in blanket:
            col = BRASS if (x, y + 1) not in blanket else BLANKET_SH    # gold trim along the hem
        bl.px[(x, y)] = col
    for (x, y) in blanket:                                      # fringe line just above the hem
        if (x, y + 2) not in blanket and (x, y + 1) in blanket and x % 2 == 0:
            bl.px[(x, y)] = BLANKET_SH

    sd = c.layer("saddle")
    seat = {}
    for x in range(17, 26):
        y0 = top_y(x, torso)
        for y in range(y0 - 1, y0 + 4):
            seat[(x, y)] = LEATHER
    for x in (17, 18):                                          # cantle (back) rises
        seat[(x, top_y(x, torso) - 2)] = LEATHER
    seat[(17, top_y(17, torso) - 3)] = LEATHER_HI
    for x in (24, 25):                                          # pommel (front) rises
        seat[(x, top_y(x, torso) - 2)] = LEATHER
    for (x, y) in seat:
        col = LEATHER
        if (x, y - 1) not in seat:
            col = LEATHER_HI
        if (x, y + 1) not in seat or (x + 1, y) not in seat:
            col = LEATHER_SH
        sd.px[(x, y)] = col
    # outline the saddle against the blanket so it reads as its own object
    for (x, y) in list(seat):
        for q in n4(x, y):
            if q not in seat and q in blanket | torso:
                sd.px.setdefault(q, LEATHER_DK)
    sd.px = {p: v for p, v in sd.px.items()}
    for (x, y) in list(seat):                                   # outer outline above the cantle/pommel
        for q in n4(x, y):
            if q not in seat and q not in union:
                ol.px[q] = OUTLINE
    for x in range(19, 24):                                     # seat dip highlight
        y0 = top_y(x, torso)
        sd.px[(x, y0)] = LEATHER_HI
        sd.px[(x, y0 - 1)] = LEATHER

    gr = c.layer("girth-strap")
    hem = max(y for (x, y) in blanket if x == 23)
    for y in range(hem + 1, bot[23] + 1):
        gr.dot(22, y, LEATHER_HI).dot(23, y, LEATHER_SH)
    st = c.layer("stirrup")                                     # leather strap + iron stirrup
    for y in range(top_y(19, torso) + 4, hem + 4):
        st.dot(19, y, LEATHER_DK)
    st.dot(19, hem + 4, IRON).dot(18, hem + 5, IRON).dot(20, hem + 5, IRON_SH)
    st.dot(18, hem + 6, IRON).dot(19, hem + 6, IRON).dot(20, hem + 6, IRON_SH)
    st.dot(19, hem + 5, OUTLINE)

    bc = c.layer("breast-collar")                               # leather band across the chest
    collar = [(28, 21), (29, 22), (30, 23), (31, 24), (32, 24), (33, 25), (34, 25), (35, 25), (36, 25)]
    for (x, y) in collar:
        if (x, y) in torso:
            bc.dot(x, y, LEATHER_HI).dot(x, y + 1, LEATHER_SH)
    bk = c.layer("brass-buckles")
    bk.dot(32, 24, BRASS_HI).dot(33, 24, BRASS).dot(32, 25, BRASS).dot(33, 25, BRASS_SH)     # collar buckle
    bk.dot(22, hem + 1, BRASS_HI).dot(23, hem + 1, BRASS).dot(22, hem + 2, BRASS).dot(23, hem + 2, BRASS_SH)

    # bridle: headstall behind the eye, noseband, rein back to the saddle
    br = c.layer("bridle")
    for (x, y) in [(36, 9), (36, 10), (36, 11), (37, 14), (37, 15), (38, 16)]:
        if (x, y) in head_l:
            br.dot(x, y, LEATHER_SH)
    for y in range(11, 16):                                     # noseband
        br.dot(42, y, LEATHER_SH)
    br.dot(42, 11, LEATHER_HI)
    for x, y in [(41, 16), (40, 16), (39, 16)]:
        br.dot(x, y, LEATHER_SH)
    rein = c.layer("rein")
    rein.line(38, 16 + HY, 33, 21, LEATHER_DK).line(33, 21, 26, 20, LEATHER_DK)
    rein.px = {p: v for p, v in rein.px.items() if p in torso or p in head}
    ring = c.layer("bit-ring")
    ring.dot(41, 15, BRASS).dot(40, 15, BRASS_SH)

    # blinker: a leather cup beside the eye, then the eye (2 px)
    bk2 = c.layer("blinker-cup")
    for (x, y), col in {(37, 11): LEATHER_HI, (38, 11): LEATHER_HI, (37, 12): LEATHER, (38, 12): LEATHER,
                        (37, 13): LEATHER_SH, (38, 13): LEATHER_SH, (36, 12): LEATHER_DK, (36, 13): LEATHER_DK,
                        (39, 13): LEATHER_DK}.items():
        bk2.dot(x, y, col)
    eye = c.layer("eye")
    eye.dot(39, 12, P.stone.bone).dot(40, 12, OUTLINE)
    for l in c.layers:                      # drop the head-frame layers into place
        if l.name in ("head", "brow-ridge", "mouth", "bridle", "bit-ring", "blinker-cup", "eye"):
            l.px = {(x, y + HY): v for (x, y), v in l.px.items()}
    hf = c.layer("horn-far"); hf.px.update(horn_far)
    hn = c.layer("horn-near"); hn.px.update(horn_near)
    return c


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "feuria_art/out/things/thing-drake.svg")
    print(make_drake().save(out))
