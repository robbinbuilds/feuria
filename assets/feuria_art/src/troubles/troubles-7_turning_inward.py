#!/usr/bin/env python3
"""trouble-turning-inward-good / trouble-turning-inward-bad (brief List F, troubles tables).

One terrazone says it would be better off alone.
  good: the three terrazone banners being raised together on one mast in the village square,
        a crowd watching, uncertain but present.
  bad:  on the same spot a new wall goes up across the road, masons at work, one banner on each
        side, a family divided by it (mother and child on this side, father beyond the wall).
Same viewpoint and composition (houses left and right, road running to the hills in the centre,
family in the left foreground, one figure in the right foreground); only what changed differs.

Run from the repo root:
  feuria_art/.venv/bin/python feuria_art/src/troubles/troubles-7_turning_inward.py [good|bad|both]
"""
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "troubles" / "troubles-7"
ESP = WORK / "esp"
OUT = ROOT / "feuria_art" / "out" / "troubles"
WORK.mkdir(parents=True, exist_ok=True)

W, H = 320, 180
HORIZON = 72
LINE = 126          # the mast / wall base line across the square
VX = 162            # vanishing point of the road


# espresso figures drawn by sibling units, used (read only) when our own request failed
BORROW = {
    "mother": "troubles-2/esp/bucket1.svg",
    "kid2": "troubles-1/esp/child.svg",
    "elder": "troubles-4/esp/waiter.svg",
}


def figure(name, fallback, w, h, flip=False):
    """espresso SVG -> Feuria chibi pixel sprite sized w x h (cached in WORK).
    Source order: our espresso drawing, a sibling unit's drawing, the batch10 character body."""
    src = ESP / f"{name}.svg"
    tag = name
    if not src.exists() and name in BORROW:
        src = ROOT / "feuria_art" / "work" / "troubles" / BORROW[name]
        tag = f"borrow-{name}"
    if not src.exists():
        src = ROOT / "sprites" / "batch10" / "body" / f"{fallback}.svg"
        tag = f"fb-{fallback}"
    dst = WORK / f"t7_{tag}_{w}x{h}.svg"
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        subprocess.run([PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst),
                        "--size", f"{w}x{h}", "--fit", "contain", "--chibi", "--name", name],
                       check=True, capture_output=True)
    s = sprite(dst)
    return s.flipped() if flip else s


# --- emblems and banners ----------------------------------------------------------------------
EMBLEM = {
    "drake": [".##..", "#.###", "#####", "..###", "..#.#"],
    "wheat": ["#.#.#", ".###.", "#.#.#", ".###.", "..#.."],
    "shuttle": [".....", ".###.", "#####", ".###.", "....."],
}
TERRA = {
    "hartmark": (P.terrazone.hartmark, P.terrazone.hartmark_trim, "drake"),
    "franiona": (P.terrazone.franiona, P.terrazone.franiona_trim, "wheat"),
    "lowmere": (P.terrazone.lowmere, P.terrazone.lowmere_trim, "shuttle"),
}


def banner(l, x, y, who, w=22, h=13, phase=0.0, amp=1.5):
    """A cloth banner tied at its left edge (x), flying right in the wind, swallowtail end."""
    col, trim, emb = TERRA[who]
    dark = darker(col, 0.8)
    for i in range(w):
        dy = int(round(amp * math.sin(phase + i / 4.0)))
        top, bot = y + dy, y + dy + h
        if i >= w - 4:                                    # swallowtail notch
            k = i - (w - 4)
            notch_t, notch_b = y + dy + h // 2 - k, y + dy + h // 2 + k
            l.rect(x + i, top, 1, max(0, notch_t - top), col)
            l.rect(x + i, notch_b + 1, 1, max(0, bot - notch_b - 1), col)
        else:
            l.rect(x + i, top, 1, h, col)
            l.dot(x + i, top, trim).dot(x + i, bot - 1, trim)
        if 0 < i < w - 4 and math.sin(phase + i / 4.0) < -0.6:
            l.rect(x + i, top + 1, 1, h - 2, dark)       # fold in the shade
    ex, ey = x + w // 2 - 4, y + h // 2 - 2 + int(round(amp * math.sin(phase + (w // 2 - 2) / 4.0)))
    l.grid(EMBLEM[emb], ex, ey, {"#": trim})


# --- setting ----------------------------------------------------------------------------------
def sky(c, bad):
    s = c.layer("sky")
    top, low = (P.sky.winter, P.sky.winter_light) if bad else (P.sky.spring, P.sky.spring_light)
    s.rect(0, 0, W, HORIZON, top)
    s.rect(0, 40, W, 16, mix(top, low, 0.5))
    s.rect(0, 56, W, HORIZON - 56, low)
    cl = c.layer("clouds")
    if bad:
        cl.rect(0, 0, W, 6, P.stone.pale)
        for cx, cy, rx, ry in ((50, 8, 70, 8), (190, 6, 90, 9), (300, 10, 50, 8), (120, 20, 40, 5), (250, 24, 34, 5)):
            cl.ellipse(cx, cy, rx, ry, P.stone.pale)
        cl.ellipse(220, 22, 30, 4, P.stone.chalk)
    else:
        for cx, cy, r in ((120, 16, 12), (136, 12, 9), (242, 28, 14), (262, 24, 9), (30, 30, 8), (44, 28, 6)):
            cl.ellipse(cx, cy, r, r * 0.45, P.season.snow)
    cl.shade(0.92)


def far_land(c, bad):
    m = c.layer("far-hills")
    m.poly([(0, HORIZON), (0, 58), (30, 52), (70, 60), (110, 54), (150, 62), (200, 50), (250, 58),
            (290, 52), (320, 56), (320, HORIZON)], P.sky.mountain_far)
    m.poly([(200, 50), (214, 55), (196, 58), (186, 55)], lighter(P.sky.mountain_far))
    m.shade(0.9)
    f = c.layer("fields")
    f.rect(0, HORIZON - 6, W, 34, P.green.field)
    bands = (P.green.field_light, P.green.field, P.season.new_green, P.green.field, P.green.field_light,
             P.green.field, P.terrazone.franiona)
    for i, y in enumerate(range(HORIZON - 6, HORIZON + 26, 6)):
        for j, x in enumerate(range(-20 + (i * 17) % 40, W, 46)):
            f.rect(x, y, 40, 5, bands[(i + j) % len(bands)])
    for y in range(HORIZON - 1, HORIZON + 26, 6):                       # hedgerows
        f.rect(0, y, W, 1, P.green.forest)
    f.shade(0.92)
    t = c.layer("far-trees")
    for x, y, r in ((20, 66, 4), (34, 67, 3), (96, 66, 4), (230, 65, 4), (244, 66, 3), (300, 66, 4), (130, 70, 3)):
        t.ellipse(x, y, r, r, P.green.forest)
        t.rect(x, y + r - 1, 1, 3, P.earth.dark)
    t.shade()
    wm = c.layer("far-windmill")                                         # a Franiona mill on the far hill
    wx, wy = 206, 58
    wm.rect(wx - 2, wy, 5, 8, P.earth.parchment).rect(wx - 2, wy - 2, 5, 2, P.earth.brown)
    wm.line(wx - 5, wy - 5, wx + 5, wy + 5, P.earth.wood).line(wx + 5, wy - 5, wx - 5, wy + 5, P.earth.wood)
    wm.outline(P.sky.mountain_far_dark)


def ground(c, bad):
    g = c.layer("green")
    g.rect(0, HORIZON + 26, W, H - HORIZON - 26, P.green.leaf)
    g.rect(0, HORIZON + 26, W, 3, P.green.field)
    for x, y in ((14, 140), (40, 160), (250, 150), (296, 168), (200, 172), (110, 150), (226, 136), (66, 132)):
        g.rect(x, y, 3, 1, P.green.forest).dot(x + 1, y - 1, P.green.forest)    # grass tufts
    r = c.layer("road")
    # far lane: narrow, winding up through the fields to the hills
    for y in range(HORIZON + 1, LINE - 8):
        t = (y - HORIZON) / (LINE - 8 - HORIZON)
        cx = VX + int(round(4 * math.sin(t * 4.0) * (1 - t)))
        hw = 1 + int(t ** 3 * 13)
        r.rect(cx - hw, y, 2 * hw + 1, 1, P.earth.tan)
        if hw > 3:
            r.dot(cx - hw, y, P.earth.oak).dot(cx + hw, y, P.earth.oak)
    # near road: widens across the square to the bottom edge
    r.poly([(VX - 14, LINE - 8), (VX + 15, LINE - 8), (250, H), (78, H)], P.earth.tan)
    for side in (-1, 1):                                                 # wheel ruts
        r.line(VX + side * 8, LINE - 6, VX + side * 44, H - 1, P.earth.oak)
        r.line(VX + side * 9, LINE - 6, VX + side * 46, H - 1, P.earth.oak)
    sq = c.layer("square-cobbles")                                       # a cobbled square round the line
    sq.poly([(56, LINE - 10), (270, LINE - 10), (300, LINE + 8), (24, LINE + 8)], P.stone.light)
    for row, y in enumerate(range(LINE - 9, LINE + 8, 4)):
        sq.rect(20, y + 3, 290, 1, P.stone.mid)
        for x in range(30 + (row % 2) * 4, 300, 8):
            sq.rect(x, y, 1, 3, P.stone.mid)
    sq.keep_only(0, LINE - 10, W, 18)
    pts = {p for p in list(sq.px)}
    # clip cobbles back to the trapezoid
    inside = Canvas(W, H).layer("m")
    inside.poly([(56, LINE - 10), (270, LINE - 10), (300, LINE + 8), (24, LINE + 8)], "#000000")
    sq.px = {p: col for p, col in sq.px.items() if p in inside.px}
    del pts
    sq.shade(0.92)


def house(c, name, x, base, w, eave, peak_dx, roof_col, wall_col, lit, door_side="right", depth=0):
    """Timber-framed house front with a gable roof. lit = window glow on (good) or dim (bad)."""
    hw = c.layer(f"{name}-wall")
    hw.rect(x, eave, w, base - eave, wall_col)
    tim = P.earth.brown
    hw.rect(x, eave, w, 2, tim).rect(x, base - 2, w, 2, tim)
    mid = eave + (base - eave) // 2
    hw.rect(x, mid, w, 2, tim)
    for k in range(0, w, max(10, w // 4)):
        hw.rect(x + k, eave, 2, base - eave, tim)
    hw.rect(x + w - 2, eave, 2, base - eave, tim)
    for k in range(0, w - 10, max(10, w // 4)):                         # braces
        hw.line(x + k + 2, mid - 1, x + k + 9, eave + 2, tim)
    hw.shade()
    hr = c.layer(f"{name}-roof")
    px = x + peak_dx
    top = eave - int(w * 0.55)
    hr.poly([(x - 4, eave + 1), (px, top), (x + w + 4, eave + 1)], roof_col)
    tile = darker(roof_col, 0.86)
    for (a, b) in list(hr.px):
        if b % 4 == 1:
            hr.px[(a, b)] = tile
    hr.shade().outline()
    win = c.layer(f"{name}-windows")
    glow = P.warm.orb if lit else P.earth.darkest
    ww = 7
    for wx in (x + 5, x + w - 5 - ww):
        win.rect(wx, eave + 5, ww, 7, P.earth.darkest).rect(wx + 1, eave + 6, ww - 2, 5, glow)
        win.rect(wx + ww // 2, eave + 6, 1, 5, P.earth.dark)
    dx = x + w - 16 if door_side == "right" else x + 5
    win.rect(dx, base - 15, 10, 15, P.earth.darkest).rect(dx + 1, base - 14, 8, 14, P.earth.wood)
    win.rect(dx + 4, base - 14, 1, 14, P.earth.brown)
    win.outline()
    ch = c.layer(f"{name}-chimney")
    cx = x + w // 4 if peak_dx > w // 2 else x + 3 * w // 4
    cy = eave - int((w * 0.55) * (1 - abs(cx - px) / max(1, (px - x if cx < px else x + w - px))))
    ch.rect(cx, cy - 8, 5, 10, P.stone.mid).rect(cx - 1, cy - 9, 7, 2, P.stone.dark)
    ch.shade().outline()


def houses(c, bad):
    lit = not bad
    house(c, "house-far-left", 70, 112, 34, 82, 17, P.earth.brown, P.earth.parchment, lit, "left")
    house(c, "house-far-right", 222, 112, 34, 82, 17, P.warm.russet, P.earth.parchment, lit, "right")
    house(c, "house-left", -6, 120, 74, 66, 40, P.warm.terracotta, P.earth.parchment_light, lit, "right")
    house(c, "house-right", 252, 120, 74, 66, 34, P.terrazone.lowmere, P.earth.parchment_light, lit, "left")
    sm = c.layer("chimney-smoke")
    if not bad:
        for k, (sx, sy) in enumerate(((22, 28), (24, 22), (21, 16), (25, 10))):
            sm.ellipse(sx, sy, 3 + k % 2, 2, P.stone.chalk)
    else:
        sm.ellipse(22, 26, 2, 2, P.stone.pale)


# --- good: the mast -----------------------------------------------------------------------------
MX = 166            # mast x


def mast(c):
    pl = c.layer("mast-plinth")
    pl.rect(MX - 12, LINE - 8, 27, 9, P.stone.chalk).rect(MX - 9, LINE - 12, 21, 5, P.stone.pale)
    pl.rect(MX - 12, LINE - 8, 27, 1, P.season.snow)
    pl.shade().outline()
    m = c.layer("mast")
    m.rect(MX, 8, 3, LINE - 20, P.earth.oak).rect(MX + 2, 8, 1, LINE - 20, P.earth.wood)
    m.rect(MX - 2, 6, 7, 3, P.earth.brown)                               # cap with the pulley
    m.ellipse(MX + 1.5, 5, 2, 2, P.ambio.flame_core)                     # small gilt finial
    m.shade().outline()
    b = c.layer("banners-rising")
    for i, (who, y) in enumerate((("hartmark", 26), ("franiona", 42), ("lowmere", 58))):
        banner(b, MX + 4, y, who, phase=i * 1.3)
    b.shade(0.9).outline()
    rope = c.layer("halyard")
    rope.line(MX + 3, 9, MX + 3, 72, P.earth.parchment)                  # line the banners ride on
    rope.line(MX - 1, 9, 154, 89, P.earth.parchment)                     # hauling end, down to the hands
    rope.line(154, 89, 151, 104, P.earth.parchment).line(151, 104, 156, 130, P.earth.parchment)   # slack tail
    sw = c.layer("bunting")                                              # little pennants house to mast
    for (x0, y0, x1, y1) in ((66, 70, MX, 16), (MX + 3, 16, 254, 70)):
        n = 12
        for k in range(1, n):
            t = k / n
            x = int(x0 + (x1 - x0) * t)
            y = int(y0 + (y1 - y0) * t + 10 * math.sin(math.pi * t))
            col = (P.terrazone.hartmark, P.terrazone.franiona, P.terrazone.lowmere)[k % 3]
            sw.grid(["###", ".#."], x - 1, y + 1, {"#": col})
        for k in range(0, 41):
            t = k / 40
            sw.dot(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t + 10 * math.sin(math.pi * t)), P.earth.dark)


# --- bad: the wall ------------------------------------------------------------------------------
WALL_X0 = 52
# (x0, x1, top) sections: built up on the right, unfinished on the left, a low gap in between
SECTIONS = ((WALL_X0, 104, 90), (104, 150, 108), (150, 178, 96), (178, W, 80))


def wall(c):
    wl = c.layer("new-wall")
    face, mortar, fresh = P.stone.chalk, P.stone.light, P.season.snow
    for x0, x1, top in SECTIONS:
        wl.rect(x0, top, x1 - x0, LINE - top, face)
        for row, y in enumerate(range(LINE - 6, top - 1, -6)):           # courses, laid bottom up
            wl.rect(x0, y, x1 - x0, 1, mortar)
            off = (row % 2) * 6
            for x in range(x0 - 12 + off, x1, 12):
                if x0 <= x < x1:
                    wl.rect(x, y, 1, 6, mortar)
        wl.rect(x0, top, x1 - x0, 1, fresh)
    # coping on the finished run
    wl.rect(178, 77, W - 178, 4, P.stone.pale).rect(178, 77, W - 178, 1, fresh)
    # ragged, unfinished tops: some blocks still missing
    wl.erase(140, 108, 10, 6).erase(92, 90, 12, 6).erase(170, 96, 8, 6)
    wl.shade(0.88).outline()
    bk = c.layer("wall-cut-across-road")                                 # the road vanishes into it
    bk.rect(VX - 25, LINE - 1, 51, 2, darker(P.stone.chalk, 0.8))
    ld = c.layer("ladder")                       # leaning on this side of the finished run, clear of figures
    lx0, ly0, lx1, ly1 = 206, LINE + 4, 216, 73   # foot (left rail) -> top (left rail)
    for dx in (0, 7):
        ld.line(lx0 + dx, ly0, lx1 + dx, ly1, P.earth.wood)
    for k in range(1, 9):
        y = ly0 - k * 6
        x = lx0 + (ly0 - y) * (lx1 - lx0) // (ly0 - ly1)
        ld.rect(x + 1, y, 6, 1, P.earth.oak)
    ld.shade().outline()
    poles = c.layer("banner-poles")
    poles.rect(240, 30, 2, 50, P.earth.dark)                             # far side, behind the wall
    poles.rect(194, 52, 2, LINE + 22 - 52, P.earth.dark)                 # this side, in front
    poles.rect(192, LINE + 20, 6, 3, P.stone.dark)
    poles.outline()
    fl = c.layer("banner-one-each-side")
    banner(fl, 196, 54, "hartmark", phase=0.4)
    banner(fl, 242, 32, "lowmere", phase=1.7)
    fl.shade(0.9).outline()


def masons_yard(c):
    y = c.layer("cut-stones")
    for (x, yy, w, h) in ((196, 160, 18, 10), (214, 160, 18, 10), (205, 150, 18, 10), (232, 164, 14, 8),
                          (176, 168, 16, 9)):
        y.rect(x, yy, w, h, P.stone.chalk).rect(x, yy, w, 1, P.season.snow).rect(x + w - 1, yy, 1, h, P.stone.light)
    y.shade(0.85).outline()
    tub = c.layer("mortar-tub")
    tub.poly([(128, 156), (150, 156), (147, 166), (131, 166)], P.earth.wood)
    tub.rect(129, 155, 20, 2, P.stone.bone).rect(130, 158, 18, 1, P.earth.brown)
    tub.line(146, 148, 140, 156, P.earth.brown).rect(145, 146, 3, 3, P.stone.mid)   # trowel left in it
    tub.shade().outline()
    rub = c.layer("rubble")
    for x, yy in ((100, 140), (106, 142), (186, 132), (192, 134), (262, 140), (60, 136), (158, 176), (236, 176)):
        rub.rect(x, yy, 3, 2, P.stone.pale).dot(x + 2, yy + 1, P.stone.mid)
    dust = c.layer("stone-dust")                                         # chips at the foot of the wall
    for x in range(184, 300, 9):
        dust.rect(x, LINE + 1 + (x // 9) % 3, 2, 1, P.stone.chalk)


# --- figures ------------------------------------------------------------------------------------
CROWD = (("scholar", 94, LINE + 6, 36, False), ("merchant", 110, LINE + 8, 38, False),
         ("priestess", 200, LINE + 8, 38, True), ("miner", 218, LINE + 6, 36, True),
         ("hunter", 240, LINE + 4, 34, True), ("child", 126, LINE + 7, 24, False),
         ("smith", 186, LINE - 2, 32, True), ("rogue", 82, LINE - 2, 32, False))


def far_side(c):
    """Bad only: drawn before the wall, which hides everything below its top."""
    sc = c.layer("far-scaffold")                 # behind the stepped section: posts rise over the wall top
    for x in (148, 164, 180):
        sc.rect(x, 70, 2, LINE - 70, P.earth.wood)
    sc.rect(146, 70, 37, 2, P.earth.oak)                                # hand rail
    sc.rect(146, 92, 37, 2, P.earth.oak)                                # walking boards, just under the top
    sc.line(150, 90, 164, 72, P.earth.oak).line(166, 72, 180, 90, P.earth.oak)   # cross braces
    sc.shade().outline()
    gran = figure("crowd-priestess", "priestess", 26, 40, flip=True)
    c.place(gran, 114, LINE - 4, prefix="far-side-grandmother", anchor="feet")
    dad = figure("waver", "merchant", 30, 46)
    # same man as the father in the good card: give him the same russet tunic
    tunic = {"#2f6fae": P.warm.russet, "#245687": "#7c3922", "#3f7fc0": P.warm.russet, "#316395": P.terrazone.hartmark}
    dad.parts = {k: {xy: tunic.get(col, col) for xy, col in v.items()} for k, v in dad.parts.items()}
    c.place(dad, 132, LINE - 8, prefix="father-beyond-wall", anchor="feet")
    mason = figure("mason_trowel", "smith", 30, 44)
    c.place(mason, 167, 92, prefix="mason-laying-stone", anchor="feet")


def give_mason_a_face(s):
    """espresso left mason_carry's face blank (one eye stranded on the ear). Paint a face in 3/4 view
    looking left, into the scene: brows, two-pixel eyes (dark pupil + white), nose shadow, mouth."""
    skin, skin_shade = "#e9b28c", "#b58a6d"
    eye = next((k for k in s.parts if k.endswith("eye")), None)
    if eye:                                            # the stray eye on the ear becomes skin again
        s.parts[eye] = {xy: skin for xy in s.parts[eye]}
    brow, pupil, white, mouth = "#553625", "#222020", "#f2efe6", "#6d5235"
    f = {}
    for x in (23, 24, 25, 28, 29, 30):                 # brows, a little furrowed (heavy work, no joy)
        f[(x, 17 if x in (25, 28) else 16)] = brow
    for x0 in (23, 28):                                # far eye, near eye: pupil left, white right
        for y in (19, 20):
            f[(x0, y)], f[(x0 + 1, y)] = pupil, white
    f.update({(25, 21): skin_shade, (25, 22): skin_shade, (26, 22): skin_shade})      # nose
    f.update({(25, 25): mouth, (26, 25): mouth, (27, 25): mouth})                      # set mouth
    s.parts["face-features"] = f
    return s


def figures(c, bad):
    if bad:
        carrier = give_mason_a_face(figure("mason_carry", "miner", 62, 96))
        c.place(carrier, 272, 183, prefix="mason-carrying-stone", anchor="feet")
    else:
        for i, (fb, x, feet, h, flip) in enumerate(CROWD):
            s = figure(f"crowd-{fb}", fb, int(h * 0.7), h, flip=flip)
            c.place(s, x, feet, prefix=f"crowd-{i + 1}-{fb}", anchor="feet")
        hauler = figure("hauler2", "smith", 34, 50)
        c.place(hauler, 144, LINE + 6, prefix="banner-hauler", anchor="feet")
        dad = figure("father", "hunter", 60, 96)
        c.place(dad, 26, 186, prefix="father", anchor="feet")
        elder = figure("elder", "scholar", 72, 92)
        c.place(elder, 276, 184, prefix="elder-arms-crossed", anchor="feet")
    mom = figure("mother", "priestess", 56, 92)
    c.place(mom, 64, 177, prefix="mother", anchor="feet")
    kid = figure("kid2", "child", 36, 54)
    c.place(kid, 98, 178, prefix="child", anchor="feet")


def build(bad):
    c = Canvas(W, H)
    sky(c, bad)
    far_land(c, bad)
    ground(c, bad)
    houses(c, bad)
    if bad:
        far_side(c)
        wall(c)
        masons_yard(c)
    else:
        mast(c)
    figures(c, bad)
    name = "trouble-turning-inward-bad" if bad else "trouble-turning-inward-good"
    return c.save(OUT / f"{name}.svg")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    for flag in (["good", "bad"] if which == "both" else [which]):
        print(build(flag == "bad"))
