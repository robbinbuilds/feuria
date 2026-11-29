#!/usr/bin/env python3
"""trouble-unrest-good / trouble-unrest-bad (brief List F, year 4).

The squares fill with protest, led by the young.
  good: a crowd and a council sitting together at long tables in the square, talking.
  bad:  barricades, smoke, guards with shields in a line, a curfew bell being rung.
Same viewpoint and composition (moot hall with its bell tower at the back, houses either side,
the long table / the barricade across the middle, a young speaker front-left facing the right side);
only what changed differs.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/troubles/troubles-6_unrest.py [good|bad|both]
"""
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "troubles" / "troubles-6"
ESP = WORK / "esp"
OUT = ROOT / "feuria_art" / "out" / "troubles"
WORK.mkdir(parents=True, exist_ok=True)

GROUND = 112          # where the buildings meet the square
TOWER = (146, 28)     # bell tower x, width


def figure(name, fallback, w, h, flip=False):
    """espresso SVG -> Feuria chibi pixel sprite sized w x h (cached in WORK)."""
    src = ESP / f"{name}.svg"
    if not src.exists():
        src = ROOT / "sprites" / "batch10" / "body" / f"{fallback}.svg"
    dst = WORK / f"un_{name}_{w}x{h}.svg"
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        subprocess.run([PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst),
                        "--size", f"{w}x{h}", "--fit", "contain", "--chibi", "--name", name],
                       check=True, capture_output=True)
    s = sprite(dst)
    return s.flipped() if flip else s


# --- the square -------------------------------------------------------------------------------
def sky(c, bad):
    s = c.layer("sky")
    if bad:
        s.rect(0, 0, 320, GROUND, P.sky.dusk)
        s.rect(0, 40, 320, GROUND - 40, P.sky.autumn_rose)
        s.dither(0, 30, 320, 10, P.sky.autumn_rose, 0.4)
    else:
        s.rect(0, 0, 320, GROUND, P.sky.summer_light)
        s.rect(0, 46, 320, GROUND - 46, P.sky.spring_light)
        s.dither(0, 38, 320, 8, P.sky.spring_light, 0.4)
        cl = c.layer("clouds")
        for cx, cy, rx in ((60, 14, 16), (78, 10, 10), (252, 20, 18), (272, 16, 10)):
            cl.ellipse(cx, cy, rx, rx * 0.4, P.stone.bone)
        cl.shade(0.95)


def house(l, x, w, peak, top, wall, timber, roof):
    """Gable-fronted town house: wall from `top` to GROUND, roof triangle up to `peak`."""
    l.rect(x, top, w, GROUND - top, wall)
    l.poly([(x - 3, top + 1), (x + w / 2, peak), (x + w + 3, top + 1)], roof)
    l.poly([(x + 2, top), (x + w / 2, peak + 5), (x + w - 2, top)], wall)       # gable plaster
    l.line(x + 2, top, x + w / 2, peak + 5, timber).line(x + w - 2, top, x + w / 2, peak + 5, timber)
    l.rect(x, top, w, 2, timber)
    for bx in (x, x + w // 2 - 1, x + w - 3):
        l.rect(bx, top, 3, GROUND - top, timber)
    l.rect(x, top + (GROUND - top) // 2, w, 2, timber)


def windows(l, x, w, top, bad, rows=2):
    """Two windows per floor; bad = shutters closed, a dim lamp in one."""
    step = (GROUND - top) // rows
    for r in range(rows):
        wy = top + 6 + r * step
        for k, wx in enumerate((x + 5, x + w // 2 + 4)):
            ww = w // 2 - 9
            if bad:
                lit = (x + r + k) % 4 == 0
                l.rect(wx, wy, ww, 10, P.warm.orb_deep if lit else P.earth.leather)
                if not lit:
                    l.rect(wx + ww // 2, wy, 1, 10, P.earth.dark)
            else:
                l.rect(wx, wy, ww, 10, P.sky.spring_light)
                l.rect(wx, wy + 4, ww, 1, P.earth.brown).rect(wx + ww // 2, wy, 1, 10, P.earth.brown)
                l.rect(wx - 2, wy, 2, 10, P.terrazone.franiona_trim).rect(wx + ww, wy, 2, 10, P.terrazone.franiona_trim)
            l.rect(wx - 1, wy + 10, ww + 2, 1, P.earth.oak)


def buildings(c, bad):
    h = c.layer("houses-left")
    house(h, -6, 48, 18, 44, P.earth.parchment, P.terrazone.hartmark, P.earth.leather)
    house(h, 46, 50, 30, 54, P.earth.tan, P.earth.brown, P.terrazone.hartmark)
    windows(h, -6, 48, 44, bad)
    windows(h, 46, 50, 54, bad)
    h.shade().outline()
    r = c.layer("houses-right")
    house(r, 222, 50, 26, 52, P.earth.tan, P.earth.brown, P.terrazone.hartmark)
    house(r, 274, 52, 14, 42, P.earth.parchment, P.terrazone.hartmark, P.earth.leather)
    windows(r, 222, 50, 52, bad)
    windows(r, 274, 52, 42, bad)
    r.shade().outline()

    # moot hall: stone arcade below, timber hall above
    m = c.layer("moot-hall")
    m.rect(98, 80, 124, GROUND - 80, P.stone.light)
    for ax in range(104, 218, 22):                                             # arcade
        m.rect(ax, 90, 14, GROUND - 90, P.stone.black if bad else P.stone.dark)
        m.ellipse(ax + 7, 90, 7, 5, P.stone.black if bad else P.stone.dark)
    m.rect(98, 80, 124, 3, P.stone.pale)
    m.rect(98, 50, 124, 30, P.terrazone.hartmark)
    for bx in range(98, 224, 14):
        m.rect(bx, 50, 3, 30, P.earth.leather)
    for k, wx in enumerate(range(104, 218, 28)):
        lit = bad and k in (1,)
        m.rect(wx, 58, 10, 14, P.warm.orb if lit else (P.earth.darkest if bad else P.sky.spring_light))
        m.rect(wx + 4, 58, 2, 14, P.earth.leather)
    m.poly([(92, 52), (118, 30), (202, 30), (228, 52)], P.earth.dark)            # roof
    for ry in range(34, 52, 4):
        dx = round((52 - ry) * 26 / 22)
        m.line(93 + dx, ry, 227 - dx, ry, darker(P.earth.dark, 0.85))
    m.shade().outline()

    # bell tower behind the ridge
    t = c.layer("bell-tower")
    tx, tw = TOWER
    t.rect(tx, 8, tw, 26, P.stone.light)
    t.rect(tx - 2, 8, tw + 4, 3, P.stone.pale)
    t.poly([(tx - 4, 9), (tx + tw / 2, -10), (tx + tw + 4, 9)], P.terrazone.hartmark)
    t.rect(tx + 6, 14, tw - 12, 14, P.earth.darkest)                            # belfry opening
    t.ellipse(tx + tw / 2, 14, (tw - 12) / 2, 4, P.earth.darkest)
    t.shade().outline()
    b = c.layer("curfew-bell" if bad else "bell")
    bx, by = tx + tw // 2, 16
    if bad:   # swung hard to one side, clapper out, sound rings around it
        b.poly([(bx - 2, by), (bx + 4, by - 1), (bx + 9, by + 8), (bx - 1, by + 11)], P.terrazone.hartmark_trim)
        b.dot(bx + 6, by + 11, P.earth.dark).dot(bx + 7, by + 12, P.earth.dark)
        b.dot(bx, by + 1, P.warm.orb_glow)
        rings = c.layer("bell-ringing")
        for k, rr in enumerate((20, 26)):
            for a in range(-60, 61, 12):
                for side in (-1, 1):
                    x = bx + side * rr * math.cos(math.radians(a))
                    y = by + 6 + rr * math.sin(math.radians(a)) * 0.7
                    if abs(x - bx) > tw / 2 + 2:
                        rings.dot(round(x), round(y), P.warm.orb_glow if k == 0 else P.sky.autumn_amber)
    else:
        b.poly([(bx - 4, by), (bx + 4, by), (bx + 6, by + 9), (bx - 6, by + 9)], P.terrazone.hartmark_trim)
        b.dot(bx, by + 10, P.earth.dark).dot(bx - 2, by + 2, P.warm.orb_glow)
    b.outline(P.earth.darkest)

    # banners of Hartmark on the hall
    bn = c.layer("hartmark-banners")
    for k, fx in enumerate((108, 196)):
        bn.rect(fx - 1, 52, 18, 2, P.earth.darkest)
        bn.rect(fx, 54, 16, 26, P.terrazone.hartmark).poly([(fx, 80), (fx + 8, 86), (fx + 16, 80)], P.terrazone.hartmark)
        bn.rect(fx, 54, 16, 2, P.terrazone.hartmark_trim)
        bn.grid(["..##..", ".####.", "##.###", "######", ".##...", "##...."], fx + 5, 62,
                {"#": P.terrazone.hartmark_trim})                                  # little drake head
        if bad and k == 1:
            bn.erase(fx, 70, 17, 20)
            bn.poly([(fx, 70), (fx + 16, 70), (fx + 12, 76), (fx + 6, 72), (fx + 2, 78)], P.terrazone.hartmark)
    bn.shade().outline()


def bunting(c, bad):
    b = c.layer("bunting")
    cols = (P.terrazone.hartmark, P.terrazone.franiona, P.terrazone.lowmere, P.season.new_green)
    for x0, y0, x1, y1 in ((20, 62, 98, 70), (222, 70, 300, 60)):
        n = 9
        for i in range(n + 1):
            t = i / n
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t + 6 * (1 - (2 * t - 1) ** 2)
            if bad and x0 == 222 and i > 4:
                break                                                            # string cut, hanging down
            b.dot(round(x), round(y), P.earth.darkest)
            if i < n and not (bad and i % 3 == 1):
                b.poly([(x - 2, y + 1), (x + 3, y + 1), (x + 0.5, y + 6)], cols[i % 4])
        if bad and x0 == 222:
            b.line(259, 72, 262, 92, P.earth.darkest)
            b.poly([(260, 86), (264, 85), (262, 90)], P.terrazone.hartmark)


def square(c, bad):
    g = c.layer("cobbles")
    g.rect(0, GROUND, 320, 180 - GROUND, P.stone.mid if bad else P.stone.pale)
    for i, y in enumerate(range(GROUND + 2, 180, 5 + (0))):
        g.rect(0, y, 320, 1, darker(P.stone.mid if bad else P.stone.pale, 0.88))
        off = (i * 7) % 14
        for x in range(off, 320, 14 + i):
            g.rect(x, y - 4, 1, 4, darker(P.stone.mid if bad else P.stone.pale, 0.88))
    if bad:
        g.dither(0, GROUND, 320, 20, darker(P.stone.mid, 0.85), 0.25)              # shadow of the smoke
    w = c.layer("well")                                                            # the square's well, left
    w.rect(18, 112, 22, 10, P.stone.light).rect(16, 110, 26, 3, P.stone.pale)
    w.rect(19, 92, 2, 18, P.earth.brown).rect(37, 92, 2, 18, P.earth.brown)
    w.poly([(14, 94), (29, 84), (44, 94)], P.terrazone.hartmark)
    w.shade().outline()


# --- good: the long table ---------------------------------------------------------------------
def table_people(c):
    crowd = (("townsman", "merchant", 98, True), ("student", "rogue", 128, False), ("townsman", "merchant", 196, True),
             ("townswoman", "priestess", 226, False), ("student", "rogue", 162, True))
    for k, (name, fb, x, fl) in enumerate(crowd):          # standing listeners behind, under the arcade
        c.place(figure(name, fb, 28, 44, fl), x, 128, prefix=f"crowd-{k}-{name}", anchor="feet")
    seat = 148
    row = (("townsman", "merchant", 82, False), ("townswoman", "priestess", 112, False),
           ("councillor", "scholar", 146, False), ("councillor", "scholar", 178, True),
           ("student", "rogue", 210, True), ("townswoman", "priestess", 240, True))
    for k, (name, fb, x, fl) in enumerate(row):
        c.place(figure(name, fb, 36, 56, fl), x, seat, prefix=f"seated-{k}-{name}", anchor="feet")


def long_table(c):
    t = c.layer("long-table")
    x0, x1, top = 62, 262, 128
    t.rect(x0, top, x1 - x0, 5, P.earth.parchment_light)                            # cloth
    t.rect(x0, top + 5, x1 - x0, 7, P.earth.parchment)
    for fx in range(x0, x1, 10):
        t.rect(fx, top + 5, 1, 7, P.earth.tan)
    t.rect(x0, top + 12, x1 - x0, 2, P.terrazone.hartmark)                         # hem stripe
    for lx in (x0 + 4, (x0 + x1) // 2, x1 - 8):
        t.rect(lx, top + 14, 4, 10, P.earth.brown)
    t.shade(0.92).outline()
    k = c.layer("table-things")
    for x, kind in ((76, "cup"), (96, "paper"), (122, "jug"), (140, "paper"), (162, "bread"),
                    (186, "paper"), (204, "cup"), (226, "jug"), (248, "cup")):
        if kind == "cup":
            k.rect(x, top - 4, 3, 4, P.earth.oak).dot(x + 3, top - 3, P.earth.oak)
        elif kind == "jug":
            k.rect(x, top - 7, 5, 7, P.warm.terracotta).rect(x + 1, top - 8, 3, 1, P.warm.terracotta)
        elif kind == "paper":
            k.rect(x, top - 1, 9, 2, P.stone.bone).rect(x + 1, top - 1, 6, 1, P.earth.tan)
        else:
            k.ellipse(x + 3, top - 2, 4, 2, P.earth.oak).dot(x + 2, top - 3, P.earth.tan)
    k.outline()
    b = c.layer("front-bench")
    b.rect(70, 150, 184, 3, P.earth.oak).rect(70, 153, 184, 1, P.earth.wood)
    for lx in (74, 160, 248):
        b.rect(lx, 154, 3, 8, P.earth.brown)
    b.shade().outline()


# --- bad: barricade, smoke, guards ------------------------------------------------------------
def protesters(c):
    for k, (x, y, fl) in enumerate(((70, 132, False), (104, 128, False), (138, 134, True))):
        c.place(figure("student" if k != 1 else "townsman", "rogue", 34, 54, fl), x, y, prefix=f"protester-{k}", anchor="feet")


def barricade(c):
    """A heap across the left half of the square: the long table tipped over, crates, barrels,
    a cart on its side, planks; each piece its own layer so it reads (and edits) separately."""
    base = 150
    pile = c.layer("barricade-heap")                       # dark mass that joins the pieces
    pile.poly([(14, base), (20, 132), (60, 124), (110, 128), (150, 122), (196, 130), (200, base)], P.earth.darkest)
    pile.dither(14, base - 6, 186, 6, P.earth.dark, 0.5)

    t = c.layer("barricade-table")                        # tipped table: top faces us, legs up-left
    t.poly([(56, 116), (150, 110), (154, 140), (58, 146)], P.earth.wood)
    for px in range(64, 150, 10):
        t.line(px, 116 - (px - 56) // 16, px + 1, 145 - (px - 56) // 16, P.earth.brown)
    t.rect(58, 104, 4, 13, P.earth.brown).rect(144, 98, 4, 13, P.earth.brown)
    t.rect(60, 130, 92, 2, P.terrazone.hartmark)                     # the cloth's red hem, still on it
    t.shade().outline()

    cr = c.layer("barricade-crates")
    for x, y, w, h, col in ((18, 132, 22, 18, P.earth.tan), (26, 116, 18, 16, P.earth.oak), (156, 128, 20, 18, P.earth.tan)):
        cr.rect(x, y, w, h, col).frame(x, y, w, h, P.earth.wood)
        cr.line(x, y, x + w - 1, y + h - 1, P.earth.wood)
    cr.shade().outline()

    br = c.layer("barricade-barrels")
    for x, y in ((40, 132), (172, 130)):
        br.rect(x, y, 14, 18, P.earth.oak)
        br.rect(x, y + 3, 14, 2, P.stone.dark).rect(x, y + 13, 14, 2, P.stone.dark)
    br.ellipse(96, 142, 9, 7, P.earth.oak).ellipse(96, 142, 6, 4, P.earth.wood).dot(96, 142, P.earth.darkest)  # barrel on its side
    br.shade().outline()

    cart = c.layer("barricade-cart")                      # cart on its side, one wheel in the air
    cart.poly([(150, 118), (190, 114), (194, 128), (154, 132)], P.earth.leather)
    cart.rect(152, 122, 40, 2, P.earth.brown)
    cart.outline()
    wh = c.layer("barricade-wheel")
    wh.ellipse(186, 106, 10, 10, P.earth.brown, fill=False)
    for a in range(0, 180, 45):
        wh.line(186 + round(9 * math.cos(math.radians(a))), 106 + round(9 * math.sin(math.radians(a))),
                186 - round(9 * math.cos(math.radians(a))), 106 - round(9 * math.sin(math.radians(a))), P.earth.wood)
    wh.ellipse(186, 106, 2, 2, P.stone.dark)
    wh.outline()

    pl = c.layer("barricade-planks")
    for x0, y0, x1, y1 in ((48, 124, 28, 98), (118, 116, 136, 92), (164, 126, 150, 100)):
        pl.line(x0, y0, x1, y1, P.earth.oak).line(x0 + 1, y0, x1 + 1, y1, P.earth.oak).line(x0 + 2, y0, x1 + 2, y1, P.earth.wood)
    pl.outline()


def smoke(c):
    s = c.layer("smoke")
    for sx, sy, n in ((112, 112, 7), (186, 108, 6), (30, 100, 5)):
        for k in range(n):
            x = sx - k * 5 + (k % 2) * 3
            y = sy - k * 13
            r = 5 + k * 2
            s.ellipse(x, y, r, r * 0.7, P.stone.mid if k < 3 else P.stone.light)
    s.highlight(1.08).shade(0.9)
    e = c.layer("embers")
    for x, y in ((112, 114), (114, 112), (110, 116), (186, 110), (188, 108), (30, 102), (104, 98),
                 (180, 92), (120, 84), (196, 80), (26, 84)):
        e.dot(x, y, P.ambio.flame if (x + y) % 3 else P.warm.ember_hot)


def fire(c):
    """Small fires burning on top of the barricade (drawn over it)."""
    fl = c.layer("barricade-fire")
    for fx, fy in ((88, 110), (34, 112), (166, 116)):
        fl.poly([(fx - 5, fy + 4), (fx - 1, fy - 8), (fx + 1, fy - 3), (fx + 3, fy - 10), (fx + 6, fy + 4)], P.warm.ember_hot)
        fl.poly([(fx - 2, fy + 4), (fx + 1, fy - 3), (fx + 3, fy + 4)], P.ambio.flame_core)


def guards(c):
    line = ((206, 158, 40, 66), (236, 164, 46, 74), (270, 170, 52, 84), (306, 178, 58, 94))
    for k, (x, y, w, h) in enumerate(line):
        c.place(figure("guard", "knight", w, h, flip=True), x, y, prefix=f"guard-{k}", anchor="feet")


def build(bad):
    c = Canvas(320, 180)
    sky(c, bad)
    buildings(c, bad)
    bunting(c, bad)
    square(c, bad)
    if bad:
        smoke(c)
        protesters(c)
        barricade(c)
        fire(c)
        guards(c)
        c.place(figure("speaker", "priestess", 60, 96), 46, 178, prefix="young-speaker", anchor="feet")   # the same young speaker, now at the barricade
    else:
        table_people(c)
        long_table(c)
        c.place(figure("speaker", "priestess", 60, 96), 46, 178, prefix="young-speaker", anchor="feet")
        c.place(figure("councillor", "scholar", 62, 98, flip=True), 286, 178, prefix="councillor", anchor="feet")
    name = "trouble-unrest-bad" if bad else "trouble-unrest-good"
    return c.save(OUT / f"{name}.svg")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    for flag in (["good", "bad"] if which == "both" else [which]):
        print(build(flag == "bad"))
