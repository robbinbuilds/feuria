#!/usr/bin/env python3
"""trouble-france-debt-good / trouble-france-debt-bad (brief List F, year 2).

Franiona is out of orbs and its council cannot agree how to spend.
  good: Franiona's council chamber, members standing and shaking hands over one document,
        an orb store being refilled outside the window.
  bad:  the same chamber empty, chairs overturned, papers on the floor; at the door, lenders
        waiting with ledgers.
Same viewpoint and composition (door left, tall window centre, table below it); only what
changed differs.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/troubles/troubles-3_debt.py [good|bad|both]
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "troubles" / "troubles-3"
ESP = WORK / "esp"
OUT = ROOT / "feuria_art" / "out" / "troubles"
WORK.mkdir(parents=True, exist_ok=True)

FLOOR = 132          # where the back wall meets the floor
WIN = (124, 14, 72, 84)   # x, y, w, h of the tall window
DOOR = (22, 52, 40, 80)   # x, y, w, h of the chamber door


def figure(name, fallback, w, h, flip=False):
    """espresso SVG -> Feuria chibi pixel sprite sized w x h (cached in WORK)."""
    src = ESP / f"{name}.svg"
    if not src.exists():
        src = ROOT / "sprites" / "batch10" / "body" / f"{fallback}.svg"
    dst = WORK / f"fd_{name}_{w}x{h}.svg"
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        subprocess.run([PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst),
                        "--size", f"{w}x{h}", "--fit", "contain", "--chibi", "--name", name],
                       check=True, capture_output=True)
    s = sprite(dst)
    return s.flipped() if flip else s


def wheat(l, cx, y, col, stalk):
    """Franiona's wheat sheaf: three ears on stalks, tied."""
    for dx in (-3, 0, 3):
        l.ellipse(cx + dx, y + 4 - (dx == 0), 1.5, 3.5, col)
    for dx in (-2, 0, 2):
        l.line(cx + dx // 2 * 2, y + 8, cx + dx, y + 15, stalk)
    l.rect(cx - 2, y + 10, 5, 1, stalk)


# --- room -------------------------------------------------------------------------------------
def outside(c, bad):
    """What the window shows: the town's orb store across the square (refilled, or shut)."""
    x, y, w, h = WIN
    o = c.layer("window-view-sky")
    o.rect(x, y, w, h, P.sky.winter if bad else P.sky.spring)
    o.rect(x, y + 40, w, 16, P.sky.winter_light if bad else P.sky.spring_light)
    o.ellipse(x + 18, y + 14, 9, 3, P.season.snow if not bad else P.stone.chalk)
    hl = c.layer("window-view-hills")
    hl.poly([(x, y + 58), (x + 20, y + 50), (x + 44, y + 54), (x + 70, y + 46), (x + w, y + 50), (x + w, y + h),
             (x, y + h)], P.green.leaf if not bad else P.green.greywood)
    b = c.layer("window-view-roofs")
    b.poly([(x - 2, y + 62), (x + 9, y + 52), (x + 20, y + 62)], P.warm.terracotta)
    b.rect(x, y + 62, 18, 30, P.earth.parchment)
    b.poly([(x + w - 18, y + 60), (x + w - 7, y + 50), (x + w + 4, y + 60)], P.warm.terracotta)
    b.rect(x + w - 16, y + 60, 20, 30, P.earth.tan)
    b.shade().outline(darker(P.earth.tan, 0.6))
    # Franiona's orb store across the square: a round stone tower under a golden dome
    s = c.layer("window-view-orb-store")
    sx, top = x + w // 2, y + 36
    s.rect(sx - 20, top + 8, 40, h - 44, P.stone.light)
    for yy in range(top + 14, y + h, 7):
        s.rect(sx - 20, yy, 40, 1, P.stone.mid)
    dome = P.terrazone.franiona if not bad else mix(P.terrazone.franiona, P.stone.mid, 0.55)
    s.ellipse(sx, top + 8, 22, 14, dome)
    s.rect(sx - 22, top + 8, 44, 3, P.stone.pale)
    s.rect(sx - 1, top - 9, 2, 4, P.stone.dark)                          # finial
    for ox in (-12, 12):                                                 # round orb windows
        s.ellipse(sx + ox, top + 22, 3.5, 3.5, P.earth.darkest)
        s.ellipse(sx + ox, top + 22, 2.5, 2.5, P.warm.orb if not bad else P.stone.dark)
    s.shade().outline()
    hoist = c.layer("window-view-hoist")
    hoist.rect(sx + 14, top - 14, 2, 20, P.earth.brown).rect(sx + 14, top - 14, 20, 2, P.earth.brown)
    hoist.line(sx + 15, top - 6, sx + 24, top - 13, P.earth.brown)
    if bad:
        hoist.line(sx + 31, top - 12, sx + 31, top - 2, P.earth.tan)           # empty rope
    else:
        hoist.line(sx + 31, top - 12, sx + 31, top - 4, P.earth.tan)
        hoist.rect(sx + 25, top - 3, 13, 6, P.earth.wood)                       # basket of orbs going in
        for ox in (27, 30, 33, 36):
            hoist.ellipse(sx + ox + 0.5, top - 3.5, 1.5, 1.5, P.warm.orb)
        hoist.dot(sx + 29, top - 5, P.warm.orb_glow).dot(sx + 35, top - 5, P.warm.orb_glow)
    hoist.outline()
    if not bad:
        glow = c.layer("window-view-orb-glow")                                  # warm light spilling out
        glow.dither(sx - 9, top + 30, 18, 6, P.warm.orb_glow, 0.25)


def walls(c, bad):
    x, y, w, h = WIN
    wall = c.layer("wall")
    wall.rect(0, 0, 320, FLOOR, P.earth.parchment)
    wall.rect(0, 0, 320, 8, P.earth.tan)
    wall.rect(0, 92, 320, FLOOR - 92, P.earth.oak)                       # oak wainscot
    for px in range(0, 320, 20):
        wall.rect(px, 94, 1, FLOOR - 96, P.earth.wood)
    wall.rect(0, 92, 320, 2, P.earth.wood).rect(0, FLOOR - 2, 320, 2, P.earth.brown)
    for bx in (0, 100, 220, 300):                                         # timber posts
        wall.rect(bx, 8, 8, FLOOR - 8, P.earth.brown).rect(bx + 6, 8, 2, FLOOR - 8, P.earth.leather)
    wall.rect(0, 8, 320, 4, P.earth.brown)                               # ceiling beam
    for bx in range(10, 320, 36):
        wall.rect(bx, 0, 10, 8, P.earth.leather)                         # beam ends
    if bad:   # cracks in the plaster
        wall.line(262, 22, 268, 34, P.earth.tan).line(268, 34, 266, 44, P.earth.tan).line(268, 34, 276, 38, P.earth.tan)
    wall.shade(0.9)
    # tall arched window with an orb-glass frame
    fr = c.layer("window-frame")
    fr.rect(x - 4, y + 8, w + 8, h - 4, P.earth.brown)
    fr.ellipse(x + w / 2, y + 10, w / 2 + 4, 14, P.earth.brown)
    fr.rect(x - 6, y + h + 2, w + 12, 4, P.earth.oak)                     # sill
    fr.shade().outline()
    # carve the opening: the view layers are drawn after the frame, clipped to the opening
    return fr


def window_glass(c, bad):
    x, y, w, h = WIN
    m = c.layer("window-mullions")
    m.rect(x + w // 2 - 1, y, 3, h, P.earth.brown)
    m.rect(x, y + 40, w, 3, P.earth.brown)
    for gx in (x + 17, x + w - 18):
        m.rect(gx, y + 4, 1, h - 4, P.earth.leather)
    m.rect(x, y + 20, w, 1, P.earth.leather).rect(x, y + 62, w, 1, P.earth.leather)
    m.outline(P.earth.darkest)


def clip_window(c, names):
    """Keep window-view layers inside the arched opening."""
    x, y, w, h = WIN
    for l in c.layers:
        if l.name in names:
            keep = {}
            for (px, py), col in l.px.items():
                inside = x <= px < x + w and y <= py < y + h
                if inside and py < y + 10:
                    inside = ((px + 0.5 - (x + w / 2)) / (w / 2)) ** 2 + ((py + 0.5 - (y + 10)) / 10) ** 2 <= 1
                if inside:
                    keep[(px, py)] = col
            l.px = keep


def banners(c, bad):
    b = c.layer("franiona-banners")
    for bx in (78, 226):
        b.rect(bx - 1, 18, 20, 2, P.earth.dark)
        b.rect(bx, 20, 18, 52, P.terrazone.franiona).poly([(bx, 72), (bx + 9, 80), (bx + 18, 72)], P.terrazone.franiona)
        b.rect(bx, 20, 18, 3, P.terrazone.franiona_trim)
        wheat(b, bx + 9, 38, P.earth.parchment_light, P.terrazone.franiona_trim)
    if bad:  # one banner has come down at one side and hangs crooked
        b.erase(226, 18, 22, 64)
        b.rect(225, 18, 20, 2, P.earth.dark)
        b.poly([(226, 20), (232, 20), (246, 78), (238, 84), (232, 76)], P.terrazone.franiona)
        b.line(227, 21, 239, 80, P.terrazone.franiona_trim)
    b.shade().outline()


def lamps(c, bad):
    l = c.layer("orb-lamps")
    for lx in (66, 254):
        l.rect(lx, 12, 1, 18, P.stone.black)
        l.rect(lx - 6, 30, 13, 2, P.stone.black)
        for ox in (-5, 0, 5):
            l.ellipse(lx + ox + 0.5, 34.5, 2, 2, P.warm.orb_dim if bad else P.warm.orb)
            if not bad:
                l.dot(lx + ox - 1, 33, P.warm.orb_glow)
    l.outline()


def door(c, bad):
    x, y, w, h = DOOR
    d = c.layer("door-frame")
    d.rect(x - 4, y - 4, w + 8, h + 4, P.stone.light)
    d.ellipse(x + w / 2, y, w / 2 + 4, 12, P.stone.light)
    d.shade().outline()
    o = c.layer("door")
    if bad:
        # door thrown open: the dark corridor behind, leaf swung against the wall
        o.rect(x, y, w, h, P.earth.darkest)
        o.ellipse(x + w / 2, y, w / 2, 10, P.earth.darkest)
        o.rect(x + 2, y + 50, w - 4, h - 50, mix(P.earth.darkest, P.stone.dark, 0.4))   # corridor floor
        leaf = c.layer("door-leaf-open")
        leaf.rect(x + w + 4, y - 2, 8, h + 2, P.earth.leather).rect(x + w + 5, y + 4, 6, 1, P.earth.brown)
        leaf.outline()
    else:
        o.rect(x, y, w, h, P.earth.leather)
        o.ellipse(x + w / 2, y, w / 2, 10, P.earth.leather)
        o.rect(x + w // 2, y - 9, 1, h + 9, P.earth.dark)
        for yy in (y + 14, y + 56):
            o.rect(x, yy, w, 2, P.stone.dark)                            # iron straps
        o.dot(x + w // 2 - 3, y + 40, P.terrazone.franiona).dot(x + w // 2 + 3, y + 40, P.terrazone.franiona)
        o.shade()


def floor(c, bad):
    f = c.layer("floor")
    f.rect(0, FLOOR, 320, 180 - FLOOR, P.earth.wood)
    for i, y in enumerate(range(FLOOR + 3, 180, 6)):                     # floor boards
        f.rect(0, y, 320, 1, P.earth.brown)
        for x in range((i * 37) % 60, 320, 60):
            f.rect(x, y - 5, 1, 5, P.earth.brown)
    r = c.layer("rug")
    r.poly([(70, 148), (250, 148), (268, 176), (52, 176)], P.terrazone.franiona_trim)
    r.poly([(76, 151), (246, 151), (261, 173), (59, 173)], P.terrazone.hartmark if False else darker(P.terrazone.franiona_trim, 0.85))
    r.rect(60, 162, 200, 1, P.terrazone.franiona)
    r.shade(0.9)


def table(c, bad):
    t = c.layer("council-table")
    x0, x1, top = 92, 228, 122
    t.poly([(x0 + 6, top), (x1 - 6, top), (x1, top + 6), (x0, top + 6)], P.earth.oak)       # tabletop
    t.rect(x0, top + 6, x1 - x0, 4, P.earth.wood)                                         # edge
    t.rect(x0 + 6, top + 10, x1 - x0 - 12, 3, P.earth.brown)                              # apron
    for lx in (x0 + 4, x1 - 8):
        t.rect(lx, top + 10, 4, 24, P.earth.brown)
    t.rect(x0 + 12, top + 1, x1 - x0 - 24, 1, lighter(P.earth.oak, 1.06))
    t.shade().outline()
    k = c.layer("table-things")
    if bad:
        k.rect(118, top + 2, 6, 3, P.earth.parchment).rect(196, top + 1, 10, 3, P.earth.parchment)
        k.rect(150, top - 3, 3, 5, P.stone.dark).dot(151, top - 4, P.stone.black)      # spilt ink pot
        k.rect(153, top + 2, 12, 2, P.ink.newspaper)
    else:
        k.rect(150, top + 1, 20, 5, P.earth.parchment_light)                          # the one document
        k.rect(152, top + 2, 14, 1, P.earth.tan).rect(152, top + 4, 10, 1, P.earth.tan)
        k.rect(166, top + 3, 3, 3, P.terrazone.hartmark)                              # wax seal
        k.rect(118, top - 2, 4, 4, P.stone.dark).line(121, top - 3, 125, top - 8, P.earth.parchment)  # ink + quill
    k.outline()


CHAIR = [  # high-backed council chair, 16 x 30, side-on; B back post, S seat, L leg, C cushion
    "BBBB............",
    "BBB.............",
    "BBC.............",
    "BBC.............",
    "BBC.............",
    "BBC.............",
    "BBC.............",
    "BBC.............",
    "BBC.............",
    "BBC.............",
    "BBC.............",
    "BBC.............",
    "BBC.............",
    "BBC.............",
    "BBCCCCCCCCCCCCC.",
    "BBSSSSSSSSSSSSSS",
    "BBSSSSSSSSSSSSSS",
    "BB.L.........LL.",
    "BB.L.........LL.",
    "BB..L.......LL..",
    "BB..L.......LL..",
    "BB...........L..",
    "BB...........L..",
    "BB...........L..",
    "BB...........L..",
    "BB...........L..",
    "BB...........L..",
    "BB...........L..",
    "BB...........L..",
    "BB...........L..",
]


def chair(l, x, y, col, angle=0, flip=False, scale=1.0):
    """Council chair with feet at (x, y). angle (degrees, clockwise) tips it over around its foot."""
    import math
    cols = {"B": col, "S": lighter(col, 1.06), "L": darker(col, 0.9), "C": P.terrazone.franiona}
    rows = [r[::-1] for r in CHAIR] if flip else CHAIR
    src = {}
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in cols:
                src[(i, j - len(rows))] = cols[ch]
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    if not angle and scale == 1:
        for (i, j), cc in src.items():
            l.dot(x + i, y + j, cc)
        return
    for yy in range(-50, 51):
        for xx in range(-50, 51):
            i = int((xx * ca + yy * sa) / scale + 0.5 + 1e9) - int(1e9)   # inverse rotation, nearest neighbour
            j = int((-xx * sa + yy * ca) / scale + 0.5 + 1e9) - int(1e9)
            if (i, j) in src:
                l.dot(x + xx, y + yy, src[(i, j)])


def chairs(c, bad):
    back = c.layer("chairs-back")
    for k, cx in enumerate((100, 134, 170, 204)):
        if bad and k in (1, 3):
            continue
        chair(back, cx, 122, P.earth.dark, flip=k >= 2)
    back.shade().outline()
    if bad:
        fr = c.layer("chairs-overturned")
        chair(fr, 58, 170, P.earth.dark, angle=-90, scale=1.3)               # fallen on its back, legs up
        chair(fr, 238, 160, P.earth.dark, angle=78, flip=True, scale=1.3)    # knocked over sideways
        fr.shade().outline()


def papers(c, bad):
    if not bad:
        return
    p = c.layer("papers-on-floor")
    for x, y, w, h in ((110, 160, 9, 5), (124, 168, 8, 4), (150, 156, 10, 5), (176, 170, 9, 5),
                       (196, 158, 8, 4), (214, 172, 10, 5), (96, 172, 7, 4), (270, 150, 8, 4), (60, 146, 8, 4),
                       (164, 142, 7, 3)):
        p.rect(x, y, w, h, P.earth.parchment_light).rect(x + 1, y + 1, w - 3, 1, P.earth.tan)
    p.shade(0.9).outline(P.earth.dark)


def figures(c, bad):
    if bad:
        # lenders waiting in the open doorway, ledgers in hand
        l2 = figure("lender2", "merchant", 44, 72)
        c.place(l2, 50, 134, prefix="lender-behind", anchor="feet")
        l1 = figure("lender1", "scholar", 52, 84)
        c.place(l1, 34, 146, prefix="lender", anchor="feet")
    else:
        a = figure("council1", "scholar", 62, 100)
        b = figure("council2", "priestess", 62, 100, flip=True)
        c.place(a, 134, 170, prefix="councillor-gold", anchor="feet")
        c.place(b, 188, 170, prefix="councillor-green", anchor="feet")
        hs = c.layer("handshake")                         # the gold councillor's hand clasps the green one's
        hs.rect(159, 118, 8, 5, P.terrazone.franiona).rect(159, 122, 8, 1, darker(P.terrazone.franiona))
        hs.rect(166, 117, 2, 6, P.terrazone.franiona_trim)                 # green cuff
        hs.rect(168, 117, 5, 5, P.skin.mid).rect(168, 117, 5, 1, P.skin.light).dot(172, 121, P.skin.warm)
        hs.outline()


def build(bad):
    c = Canvas(320, 180)
    walls(c, bad)
    outside(c, bad)
    clip_window(c, {"window-view-sky", "window-view-hills", "window-view-roofs", "window-view-orb-store",
                    "window-view-hoist", "window-view-orb-glow"})
    window_glass(c, bad)
    clip_window(c, {"window-mullions"})
    banners(c, bad)
    lamps(c, bad)
    door(c, bad)
    floor(c, bad)
    chairs(c, bad)
    table(c, bad)
    papers(c, bad)
    figures(c, bad)
    name = "trouble-france-debt-bad" if bad else "trouble-france-debt-good"
    return c.save(OUT / f"{name}.svg")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    for flag in (["good", "bad"] if which == "both" else [which]):
        print(build(flag == "bad"))
