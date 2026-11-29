#!/usr/bin/env python3
"""trouble-trade-good / trouble-trade-bad (brief List F, year 2).

Ameron closes its markets while Qinara's cheap goods flood Feuria's.
  good: the quay loaded with Feurian goods being hoisted onto ships, busy and orderly.
  bad:  the quay stacked with identical crates in Qinara's colour; Feurian goods pushed to the
        side, unsold, under a tarpaulin.
Same viewpoint and composition (warehouse left, crane centre-left, ship right, quay in front);
only what changed differs.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/troubles/troubles-3_trade.py [good|bad|both]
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

HORIZON = 76
QUAY = 120          # back edge of the quay (sea behind it)
SEA_X = 92          # land / warehouse ends here, open water to the right


def figure(name, fallback, w, h, flip=False, src_name=None):
    """espresso SVG -> Feuria chibi pixel sprite sized w x h (cached in WORK).
    src_name picks a different espresso source (e.g. the full-body redraws in work/.../esp2)."""
    src = (WORK / src_name) if src_name else ESP / f"{name}.svg"
    if not src.exists():
        src = ROOT / "sprites" / "batch10" / "body" / f"{fallback}.svg"
    dst = WORK / f"tr_{name}_{w}x{h}.svg"
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        subprocess.run([PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst),
                        "--size", f"{w}x{h}", "--fit", "contain", "--chibi", "--name", name],
                       check=True, capture_output=True)
    s = sprite(dst)
    return s.flipped() if flip else s


# --- small props ------------------------------------------------------------------------------
def barrel(l, x, y, band=P.terrazone.hartmark, w=8, h=10):
    """Standing barrel, top-left at x,y (default 8x10, scales up)."""
    l.rect(x + 1, y, w - 2, h, P.earth.wood).rect(x, y + 1, w, h - 2, P.earth.wood)
    l.rect(x + 1, y, w - 2, 1, P.earth.oak)
    hb = max(1, h // 8)
    l.rect(x, y + h // 5, w, hb, band).rect(x, y + h - h // 5 - hb, w, hb, band)
    l.rect(x + 2, y + h // 5 + hb + 1, 1, h - 2 * (h // 5) - 2 * hb - 2, P.earth.oak)
    if w >= 11:
        l.rect(x + w // 2, y + 1, 1, h - 2, P.earth.brown)


def sack(l, x, y, col=P.terrazone.franiona, w=7, h=9):
    """Grain sack with a green tie and a wheat mark."""
    n = max(2, h // 3)
    l.poly([(x + 1, y + n), (x + w - 1, y + n), (x + w, y + h), (x, y + h)], col)
    l.rect(x + w // 2 - 1, y + 1, 3, n - 1, col).rect(x + w // 2 - 1, y + n - 1, 3, 1, P.terrazone.franiona_trim)
    cx, my = x + w // 2, y + n + 2
    l.rect(cx, my, 1, h - n - 3, P.earth.brown).dot(cx - 1, my, P.earth.brown).dot(cx + 1, my, P.earth.brown)
    if h >= 12:
        l.dot(cx - 1, my + 2, P.earth.brown).dot(cx + 1, my + 2, P.earth.brown)


def bolt(l, x, y, col=P.terrazone.lowmere, w=10, h=5):
    """Bolt of cloth lying on its side."""
    l.rect(x, y, w, h, col).rect(x, y + h // 2, w, 1, lighter(col))
    l.ellipse(x + w - 1, y + h / 2, h / 3, h / 2, P.terrazone.lowmere_trim).dot(x + w - 1, y + h // 2, darker(col))


def fcrate(l, x, y, w=14, h=12, mark=P.terrazone.hartmark):
    """Feurian timber crate: oak planks, a brace, a painted terrazone mark."""
    l.rect(x, y, w, h, P.earth.oak).frame(x, y, w, h, P.earth.wood)
    l.line(x + 1, y + h - 2, x + w - 2, y + 1, P.earth.wood)
    l.rect(x + w // 2 - 1, y + h // 2 - 1, 3, 3, mark)


def qcrate(l, x, y, w=14, h=11):
    """Identical Qinara crate: vermilion planks, black lacquer bands, ivory gear-sun disc."""
    l.rect(x, y, w, h, P.qinara.main)
    l.rect(x, y, w, 1, lighter(P.qinara.main, 1.08))
    l.rect(x, y + h - 2, w, 2, P.qinara.dark).rect(x, y, 2, h, P.qinara.lacquer).rect(x + w - 2, y, 2, h, P.qinara.lacquer)
    cx, cy = x + w // 2, y + h // 2 - 1
    l.ellipse(cx, cy + 0.5, 2, 2, P.qinara.ivory)
    for dx, dy in ((0, -3), (0, 3), (-3, 0), (3, 0), (-2, -2), (2, -2), (-2, 2), (2, 2)):
        l.dot(cx + dx, cy + dy, P.qinara.ivory)
    l.dot(cx, cy, P.qinara.main)


def gear_sun(l, cx, cy, col, bg):
    l.ellipse(cx + 0.5, cy + 0.5, 3, 3, col)
    for dx, dy in ((0, -4), (0, 4), (-4, 0), (4, 0), (-3, -3), (3, -3), (-3, 3), (3, 3)):
        l.dot(cx + dx, cy + dy, col)
    l.rect(cx, cy, 1, 1, bg)


# --- setting ----------------------------------------------------------------------------------
def sky(c, bad):
    s = c.layer("sky")
    top, low = (P.sky.winter, P.sky.winter_light) if bad else (P.sky.spring, P.sky.spring_light)
    s.rect(0, 0, 320, HORIZON, top)
    s.rect(0, 44, 320, 18, mix(top, low, 0.5))
    s.rect(0, 58, 320, HORIZON - 58, low)
    cl = c.layer("clouds")
    if bad:
        cl.rect(0, 0, 320, 8, P.stone.pale)
        for cx, cy, rx, ry in ((60, 9, 70, 8), (190, 7, 90, 9), (300, 12, 50, 8), (130, 22, 40, 5)):
            cl.ellipse(cx, cy, rx, ry, P.stone.pale)
        cl.ellipse(250, 26, 36, 5, P.stone.chalk)
    else:
        for cx, cy, r in ((150, 18, 13), (168, 14, 10), (250, 30, 15), (272, 26, 10), (40, 12, 9), (56, 10, 7)):
            cl.ellipse(cx, cy, r, r * 0.45, P.season.snow)
    cl.shade(0.92)
    hd = c.layer("far-headland")
    hd.poly([(120, HORIZON), (150, 66), (176, 64), (200, 70), (214, HORIZON)], P.sky.mountain_far)
    hd.poly([(268, HORIZON), (290, 62), (304, 60), (320, 64), (320, HORIZON)], P.sky.mountain_far)
    hd.poly([(150, 66), (176, 64), (170, 68), (156, 70)], lighter(P.sky.mountain_far))
    hd.shade(0.9)


def sea(c, bad):
    s = c.layer("sea")
    s.rect(SEA_X, HORIZON, 320 - SEA_X, QUAY - HORIZON, P.water.sea)
    s.rect(SEA_X, HORIZON, 320 - SEA_X, 2, P.water.shallow)
    for y, xs in ((82, (110, 160, 230, 296)), (89, (128, 200, 262)), (97, (104, 150, 240, 300)),
                  (106, (120, 180)), (113, (100, 140))):
        for x in xs:
            s.rect(x, y, 8, 1, P.water.shallow)
    s.rect(SEA_X, QUAY - 3, 320 - SEA_X, 3, P.water.deep)
    if bad:
        # far on the horizon, a tall Ameron ship sailing away: its market is closed
        a = c.layer("ameron-ship-leaving")
        ax = 150
        a.poly([(ax - 7, 72), (ax + 9, 72), (ax + 7, 75), (ax - 5, 75)], P.ameron.main)
        a.rect(ax, 58, 1, 14, P.earth.dark)
        a.poly([(ax - 4, 59), (ax + 4, 59), (ax + 5, 70), (ax - 5, 70)], P.stone.chalk)
        a.dot(ax, 64, P.ameron.gold)
        a.outline(P.ameron.dark)


def warehouse(c, bad):
    w = c.layer("warehouse-wall")
    x0, x1, eave = 0, 88, 34
    w.rect(x0, eave, x1 - x0, QUAY - eave, P.earth.parchment)
    w.rect(x0, 78, x1 - x0, QUAY - 78, P.stone.light)                   # stone ground floor
    for y in range(80, QUAY, 7):
        off = 0 if (y // 7) % 2 else 6
        w.rect(x0, y + 6, x1 - x0, 1, P.stone.mid)
        for x in range(x0 + off, x1, 12):
            w.rect(x, y, 1, 6, P.stone.mid)
    tim = P.earth.brown                                                  # timber frame above
    w.rect(x0, eave, x1 - x0, 2, tim).rect(x0, 76, x1 - x0, 2, tim)
    for x in (0, 28, 58, 86):
        w.rect(x, eave, 2, 42, tim)
    for x in (2, 60):
        w.line(x, 75, x + 24, eave + 2, tim)
    w.shade()
    r = c.layer("warehouse-roof")
    r.poly([(x0 - 6, eave + 1), (x0 - 6, 14), (40, 4), (x1 + 6, eave + 1)], P.warm.terracotta)
    tile = darker(P.warm.terracotta, 0.88)
    for (px_, py_) in list(r.px):                                        # tile courses, clipped to the roof
        if py_ % 4 == 1 or (py_ % 8 < 4 and px_ % 9 == 0) or (py_ % 8 >= 4 and px_ % 9 == 4):
            r.px[(px_, py_)] = tile
    r.shade().outline()
    win = c.layer("warehouse-loft")
    win.rect(34, 44, 20, 24, P.earth.darkest)
    win.rect(35, 45, 18, 22, P.earth.leather if bad else P.warm.orb_deep)
    if not bad:
        win.rect(36, 56, 6, 10, P.earth.wood).rect(44, 52, 7, 14, P.terrazone.franiona)   # goods inside
    win.rect(30, 40, 28, 2, P.earth.dark)                                # hoist beam
    win.rect(56, 36, 10, 2, P.earth.dark)
    win.outline()
    d = c.layer("warehouse-door")
    d.rect(14, 88, 34, 32, P.earth.darkest)
    if bad:
        d.rect(15, 89, 16, 31, P.earth.wood).rect(31, 89, 16, 31, P.earth.wood)    # shut
        for y in range(91, 120, 5):
            d.rect(15, y, 32, 1, P.earth.brown)
        d.line(15, 89, 30, 119, P.earth.brown).line(46, 89, 32, 119, P.earth.brown)
        d.rect(29, 100, 4, 4, P.stone.black)                               # padlock
    else:
        d.rect(15, 89, 32, 31, P.warm.orb_deep)                            # open, lamplit inside
        d.rect(15, 89, 6, 31, P.earth.wood).rect(41, 89, 6, 31, P.earth.wood)
        d.rect(24, 104, 7, 8, P.earth.wood).rect(32, 108, 6, 4, P.terrazone.lowmere)
    d.shade().outline()
    lamp = c.layer("warehouse-lamp")
    lamp.rect(62, 86, 6, 1, P.stone.black).rect(66, 87, 1, 2, P.stone.black)
    lamp.rect(64, 89, 5, 6, P.stone.black).rect(65, 90, 3, 4, P.stone.dark if bad else P.warm.orb_glow)


def crane(c, bad):
    """Wooden quay crane: a post, a raking jib over the water, a treadwheel at the foot."""
    cr = c.layer("crane")
    px, top = 104, 22
    cr.rect(px, top, 5, QUAY - top + 2, P.earth.wood)
    cr.rect(px + 4, top, 1, QUAY - top + 2, P.earth.brown)
    cr.poly([(px - 10, QUAY + 2), (px, QUAY - 22), (px + 2, QUAY - 22), (px - 6, QUAY + 2)], P.earth.wood)   # strut
    cr.poly([(px + 14, QUAY + 2), (px + 4, QUAY - 22), (px + 7, QUAY - 22), (px + 18, QUAY + 2)], P.earth.wood)
    # jib: from the post top out over the ship
    for k in range(4):
        cr.line(px + 2, top + 6 + k, 196, 16 + k, P.earth.oak if k < 2 else P.earth.wood)
    cr.line(px + 2, top, 196, 16, P.earth.brown)                          # stay rope
    cr.rect(px - 2, top - 2, 9, 4, P.earth.brown)
    cr.shade().outline()
    wh = c.layer("crane-treadwheel")
    wx, wy = 86, 106
    wh.ellipse(wx, wy, 14, 14, P.earth.oak, fill=False)
    wh.ellipse(wx, wy, 13, 13, P.earth.wood, fill=False)
    for dx, dy in ((0, -12), (0, 12), (-12, 0), (12, 0), (-8, -8), (8, -8), (-8, 8), (8, 8)):
        wh.line(wx, wy, wx + dx, wy + dy, P.earth.brown)
    wh.rect(wx - 2, wy - 2, 4, 4, P.earth.dark)
    wh.outline()
    rope = c.layer("crane-rope")
    tip = (195, 20)
    if bad:
        # idle: the hook hangs empty, low and still
        rope.line(tip[0], tip[1], tip[0], 96, P.earth.tan)
        rope.grid([".##", "#..", "#..", ".#.", "..#"], tip[0] - 1, 96, {"#": P.stone.black})
    else:
        rope.line(tip[0], tip[1], tip[0], 52, P.earth.tan)
        rope.line(px + 2, top + 8, tip[0] - 1, tip[1] + 2, P.earth.tan)
        net = c.layer("cargo-net")                                          # a net of Feurian goods
        nx, ny = 182, 52
        barrel(net, nx + 2, ny + 6)
        barrel(net, nx + 10, ny + 7)
        sack(net, nx + 18, ny + 6)
        bolt(net, nx + 5, ny + 15)
        sack(net, nx + 15, ny + 13, P.season.new_green)
        net.shade().outline()
        mesh = c.layer("cargo-net-ropes")
        for k in range(0, 28, 4):
            mesh.line(tip[0], 52, nx + k, ny + 22, P.earth.tan)
        mesh.rect(nx, ny + 21, 28, 1, P.earth.tan)


def ship(c, bad):
    hull = c.layer("ship-hull")
    if bad:
        # Qinara: a low, wide cargo ship stacked with crates, stepped stern, battened sails
        top = 100
        hull.poly([(150, top), (318, top), (312, 118), (158, 118)], P.qinara.main)
        hull.poly([(282, top - 10), (318, top - 10), (318, top), (282, top)], P.qinara.main)  # stepped stern
        hull.rect(150, top, 168, 2, P.qinara.lacquer).rect(282, top - 10, 36, 2, P.qinara.lacquer)
        hull.rect(156, 112, 158, 6, P.qinara.dark)
        for x in range(164, 300, 14):
            hull.ellipse(x, 106, 2, 2, P.qinara.ivory)
        hull.shade().outline()
        deck = c.layer("ship-deck-crates")
        for i, x in enumerate(range(160, 280, 15)):
            qcrate(deck, x, top - 11)
            if i % 2 == 0:
                qcrate(deck, x + 7, top - 22)
        deck.outline()
        mast = c.layer("ship-masts")
        for mx, mt in ((214, 26), (258, 38)):
            mast.rect(mx, mt, 2, top - 22 - mt, P.qinara.lacquer)
        sail = c.layer("ship-sails")
        for mx, mt, w in ((214, 26, 34), (258, 38, 26)):
            sail.poly([(mx - w // 2, mt + 2), (mx + w // 2, mt + 4), (mx + w // 2 + 2, top - 26),
                       (mx - w // 2 - 2, top - 26)], P.qinara.ivory)
            for y in range(mt + 8, top - 26, 7):
                sail.rect(mx - w // 2 - 1, y, w + 2, 1, P.qinara.lacquer)
        gear_sun(sail, 215, 50, P.qinara.main, P.qinara.ivory)
        sail.shade().outline()
        fl = c.layer("ship-pennant")
        fl.rect(215, 18, 1, 8, P.qinara.lacquer).poly([(216, 18), (226, 21), (216, 24)], P.qinara.main)
    else:
        # Feurian merchant ship: timber hull, parchment sails, three banners on one mast
        top = 98
        hull.poly([(150, top), (312, top), (304, 118), (160, 118)], P.earth.wood)
        hull.poly([(146, top - 8), (164, top - 8), (164, top), (150, top)], P.earth.wood)          # bow
        hull.poly([(286, top - 10), (316, top - 10), (312, top), (286, top)], P.earth.wood)        # stern castle
        hull.rect(150, top + 3, 160, 1, P.earth.brown).rect(156, 112, 150, 6, P.earth.brown)
        hull.rect(146, top - 8, 18, 1, P.earth.oak).rect(286, top - 10, 30, 1, P.earth.oak)
        for x in range(292, 312, 6):
            hull.rect(x, top - 7, 3, 3, P.warm.orb_deep)
        hull.shade().outline()
        mast = c.layer("ship-masts")
        for mx, mt in ((222, 24), (268, 36)):
            mast.rect(mx, mt, 2, top - mt, P.earth.dark)
            mast.rect(mx - 15, mt + 6, 32, 1, P.earth.dark)
        mast.line(148, top - 8, 222, 26, P.earth.dark)
        sail = c.layer("ship-sails")
        for mx, mt, w in ((222, 24, 30), (268, 36, 26)):
            sail.poly([(mx - w // 2, mt + 7), (mx + w // 2 + 2, mt + 7), (mx + w // 2 + 4, mt + 48),
                       (mx - w // 2 - 2, mt + 48)], P.earth.parchment)
            sail.rect(mx - w // 2 - 1, mt + 26, w + 4, 1, P.earth.tan)
        sail.shade().outline()
        # Feuria: three separate terrazone pennants on one mast (never a single tricolour flag)
        fl = c.layer("ship-feuria-banners")
        fl.rect(222, 5, 2, 20, P.earth.dark)
        fl.rect(221, 3, 4, 2, P.terrazone.hartmark_trim)     # gold finial
        for name, col, y in (("hartmark", P.terrazone.hartmark, 7),
                             ("franiona", P.terrazone.franiona, 13),
                             ("lowmere", P.terrazone.lowmere, 19)):
            pn = c.layer(f"ship-pennant-{name}")
            pn.poly([(224, y), (236, y + 2), (224, y + 4)], col)
            pn.rect(224, y, 2, 5, col)
            pn.outline()
        gp = c.layer("gangplank")
        gp.line(150, QUAY + 4, 170, top, P.earth.oak).line(151, QUAY + 4, 171, top, P.earth.oak)
        gp.line(150, QUAY + 5, 170, top + 1, P.earth.wood)


def quay(c, bad):
    q = c.layer("quay")
    q.rect(0, QUAY, 320, 180 - QUAY, P.stone.mid)
    for row, y in enumerate(range(QUAY + 4, 180, 9)):                     # big flagstones
        off = (row % 2) * 13
        q.rect(0, y + 8, 320, 1, P.stone.dark)
        for x in range(off, 320, 26):
            q.rect(x, y, 1, 8, P.stone.dark)
    q.rect(0, QUAY, 320, 3, P.stone.chalk)                                # quay edge kerb
    q.rect(0, QUAY + 3, 320, 1, P.stone.light)
    bol = c.layer("bollards")
    for x in (136, 228, 306):
        bol.rect(x, QUAY - 2, 5, 6, P.stone.black).rect(x - 1, QUAY - 3, 7, 2, P.stone.dark)
    bol.rect(140, QUAY - 1, 12, 1, P.earth.tan)                           # mooring line
    bol.outline()


# --- goods on the quay ------------------------------------------------------------------------
def feurian_stacks(c, bad):
    """Good: tidy stacks waiting to be loaded. Bad: the same goods heaped at the side under a tarp."""
    if bad:
        g = c.layer("feurian-goods-under-tarp")
        barrel(g, 60, 144, w=12, h=16)                                     # ends poking out of the heap
        bolt(g, 0, 155, P.terrazone.lowmere, w=20, h=7)
        sack(g, 50, 150, w=10, h=14)
        fcrate(g, 70, 150, 16, 14, P.terrazone.franiona)
        g.shade().outline()
        t = c.layer("tarpaulin")
        tarp = mix(P.green.greywood, P.earth.oak, 0.35)
        x, y = 8, 124
        t.poly([(x, y + 38), (x + 3, y + 14), (x + 12, y + 6), (x + 22, y + 8), (x + 30, y + 2), (x + 44, y + 4),
                (x + 54, y + 14), (x + 58, y + 24), (x + 52, y + 26), (x + 50, y + 38)], tarp)
        for a, b, e in ((x + 12, y + 7, x + 8), (x + 30, y + 3, x + 26), (x + 44, y + 5, x + 42)):
            t.line(a, b, e, y + 37, darker(tarp, 0.85))                      # folds over the lumps
        t.dither(x + 28, y + 22, 20, 15, darker(tarp, 0.85), 0.25)
        for rx in (x + 18, x + 38):                                          # tie ropes
            t.line(rx, y + 5, rx + 3, y + 38, P.earth.tan)
        t.rect(x + 1, y + 37, 50, 1, P.earth.tan)
        t.shade().outline()
        dust = c.layer("dust-on-goods")
        dust.dither(60, 144, 12, 4, P.stone.chalk, 0.25).dither(70, 150, 16, 3, P.stone.chalk, 0.25)
        lit = c.layer("quay-litter")
        for x0, y0 in ((96, 174), (124, 162), (14, 170), (300, 176), (180, 168)):
            lit.rect(x0, y0, 3, 2, P.earth.parchment).dot(x0 + 1, y0, P.earth.tan)
    else:
        g = c.layer("feurian-goods-left")
        for i in range(3):                                                 # barrels, two tiers
            barrel(g, 4 + i * 13, 146, w=12, h=16)
        for i in range(2):
            barrel(g, 10 + i * 13, 131, P.terrazone.lowmere, w=12, h=16)
        for i in range(3):                                                 # grain sacks
            sack(g, 44 + i * 11, 147, w=10, h=14)
        for i in range(2):
            sack(g, 49 + i * 11, 134, P.season.new_green if i else P.terrazone.franiona, w=10, h=14)
        g.shade().outline()
        g2 = c.layer("feurian-goods-right")
        for i, col in enumerate((P.terrazone.lowmere, P.terrazone.hartmark, P.terrazone.lowmere,
                                 P.terrazone.franiona_trim)):
            bolt(g2, 262 + (i % 2) * 4, 160 - i * 7, col, w=20, h=7)
        fcrate(g2, 288, 150, 18, 15, P.terrazone.franiona)
        fcrate(g2, 300, 135, 18, 15, P.terrazone.lowmere)
        fcrate(g2, 306, 150, 18, 15, P.terrazone.hartmark)
        g2.shade().outline()


def qinara_flood(c, bad):
    """Bad only: a wall of identical Qinara crates filling the quay."""
    if not bad:
        return
    w = c.layer("qinara-crates-back")
    for row, x0 in enumerate((108, 122, 178, 192, 206)):                  # stepped wall, highest on the right
        y = QUAY + 2 - (row + 1) * 11
        for x in range(x0, 300, 14):
            qcrate(w, x, y)
    w.recolor({P.qinara.main: darker(P.qinara.main, 0.84),                # back wall a step darker so
               lighter(P.qinara.main, 1.08): P.qinara.main})              # the trader reads in front
    w.outline()
    f = c.layer("qinara-crates-front")
    for row in range(3):
        y = 166 - (row + 1) * 11
        for i in range(5 - row):
            qcrate(f, 238 + row * 7 + i * 14 - (0 if row else 6), y)
    for i in range(2):
        qcrate(f, 150 + i * 14, 166 - 11)
    f.outline()


def figures(c, bad):
    if bad:
        sad = figure("sadmerchant", "merchant", 54, 78)
        c.place(sad, 94, 172, prefix="feurian-merchant", anchor="feet")
        qt = figure("qtrader", "priestess", 58, 94, flip=True)
        c.place(qt, 156, 174, prefix="qinara-trader", anchor="feet")
    else:
        # full-body redraws (legs and boots), feet on the quay
        docker = figure("docker-full", "miner", 60, 92, src_name="esp2/docker_b.svg")
        c.place(docker, 150, 174, prefix="docker", anchor="feet")
        clerk = figure("clerk-full", "merchant", 56, 90, flip=True, src_name="esp2/clerk_a.svg")
        c.place(clerk, 222, 174, prefix="clerk", anchor="feet")
        far = figure("docker-full", "miner", 22, 34, src_name="esp2/docker_b.svg")
        c.place(far, 248, 99, prefix="docker-on-deck", anchor="feet")


def build(bad):
    c = Canvas(320, 180)
    sky(c, bad)
    sea(c, bad)
    ship(c, bad)
    warehouse(c, bad)
    quay(c, bad)
    crane(c, bad)
    qinara_flood(c, bad)
    feurian_stacks(c, bad)
    figures(c, bad)
    name = "trouble-trade-bad" if bad else "trouble-trade-good"
    return c.save(OUT / f"{name}.svg")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    for flag in (["good", "bad"] if which == "both" else [which]):
        print(build(flag == "bad"))
