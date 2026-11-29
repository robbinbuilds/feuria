#!/usr/bin/env python3
"""trouble-digital-good / trouble-digital-bad (brief List F, year 3).

Every workshop runs on tools and record halls rented from Ameron.
  good: a workbench of Feurian-made tools, plainer than Ameron's but their own; across the street a
        record hall with a Feurian seal over the door.
  bad:  every tool on the bench stamped with Ameron's emblem; a collector at the workshop door holding
        out a hand for the rent, the price board behind him freshly repainted higher.
Same viewpoint and composition (workshop interior, bench in front, tool rack on the back wall, wide
open shop front on the right looking across the street at the record hall); only what changed differs.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/troubles/troubles-5_digital.py [good|bad|both]
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "troubles" / "troubles-5"
ESP = WORK / "esp"
OUT = ROOT / "feuria_art" / "out" / "troubles"
WORK.mkdir(parents=True, exist_ok=True)

FLOOR = 142         # back edge of the workshop floor
OX0, OX1 = 194, 312  # open shop front (looking out at the street)
OY0 = 22            # lintel underside
STREET = 124        # far kerb line across the street (record hall stands on it)


def figure(name, fallback, w, h, flip=False):
    """espresso SVG -> Feuria chibi pixel sprite sized w x h (cached in WORK)."""
    src = ESP / f"{name}.svg"
    if not src.exists():
        src = ROOT / "sprites" / "batch10" / "body" / f"{fallback}.svg"
    tag = name if (ESP / f"{name}.svg").exists() else f"{name}-fb"
    dst = WORK / f"dg_{tag}_{w}x{h}.svg"
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        subprocess.run([PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst),
                        "--size", f"{w}x{h}", "--fit", "contain", "--chibi", "--name", name],
                       check=True, capture_output=True)
    s = sprite(dst)
    return s.flipped() if flip else s


# --- emblems ----------------------------------------------------------------------------------
def ameron_star(l, cx, cy, r, col=P.ameron.gold):
    """Gold eight-point star (r = arm length)."""
    for k in range(-r, r + 1):
        l.dot(cx + k, cy, col).dot(cx, cy + k, col)
    d = max(1, r * 2 // 3)
    for k in range(-d, d + 1):
        l.dot(cx + k, cy + k, col).dot(cx + k, cy - k, col)
    if r >= 3:
        l.rect(cx - 1, cy - 1, 3, 3, col)


def star_stamp(l, x, y):
    """Tiny 3x3 Ameron stamp on a tool: indigo dot ringed by gold arms."""
    l.dot(x + 1, y, P.ameron.gold).dot(x, y + 1, P.ameron.gold).dot(x + 2, y + 1, P.ameron.gold)
    l.dot(x + 1, y + 2, P.ameron.gold).dot(x + 1, y + 1, P.ameron.dark)


def feuria_seal(l, cx, cy, r):
    """Round Feurian seal: a ring of oak with the three terrazone colours side by side."""
    l.ellipse(cx, cy, r, r, P.earth.oak)
    l.ellipse(cx, cy, r - 2, r - 2, P.earth.parchment_light)
    w = (2 * r - 6) // 3
    for i, col in enumerate((P.terrazone.hartmark, P.terrazone.franiona, P.terrazone.lowmere)):
        l.rect(int(cx) - r + 3 + i * w + (1 if i else 0), int(cy) - r + 4, w, 2 * r - 7, col)
    l.ellipse(cx, cy, r, r, P.earth.brown, fill=False)


def ameron_plaque(l, cx, cy, r):
    l.ellipse(cx, cy, r, r, P.ameron.main)
    l.ellipse(cx, cy, r, r, P.ameron.dark, fill=False)
    ameron_star(l, int(cx), int(cy), r - 3)
    # eagle wing to one side
    l.poly([(cx + 2, cy - 1), (cx + r + 6, cy - 6), (cx + r + 4, cy - 2), (cx + r + 7, cy - 1),
            (cx + r + 3, cy + 2)], P.ameron.gold)


# --- setting ----------------------------------------------------------------------------------
def street_view(c, bad):
    """What we see through the open shop front: sky, the record hall across the street, cobbles."""
    s = c.layer("street-sky")
    s.rect(OX0, OY0, OX1 - OX0, 30, P.sky.spring_light if not bad else P.sky.winter)
    s.rect(OX0, OY0, OX1 - OX0, 6, P.sky.spring if not bad else mix(P.sky.winter, P.stone.pale, 0.5))
    h = c.layer("record-hall-wall")
    h.rect(OX0, 34, OX1 - OX0, STREET - 34, P.stone.light)
    for row, y in enumerate(range(40, STREET, 8)):                       # ashlar courses
        h.rect(OX0, y, OX1 - OX0, 1, P.stone.mid)
        off = (row % 2) * 9
        for x in range(OX0 + off, OX1, 18):
            h.rect(x, y + 1, 1, 7, P.stone.mid)
    h.rect(OX0, 30, OX1 - OX0, 6, P.stone.chalk)                         # cornice
    h.rect(OX0, 36, OX1 - OX0, 2, P.stone.mid)
    for x in (OX0 + 6, 292):                                             # pilasters
        h.rect(x, 38, 8, STREET - 38, P.stone.pale)
        h.rect(x + 7, 38, 1, STREET - 38, P.stone.mid)
    h.shade(0.93)
    # the hall's door: tall, arched, open onto shelves of record books lit by orbs
    d = c.layer("record-hall-door")
    dx, dw, dt = 248, 30, 72
    d.rect(dx - 3, dt - 3, dw + 6, STREET - dt + 3, P.stone.chalk)
    d.ellipse(dx + dw / 2, dt + 2, dw / 2 + 3, 12, P.stone.chalk)
    d.rect(dx, dt, dw, STREET - dt, P.earth.darkest)
    d.ellipse(dx + dw / 2, dt + 2, dw / 2, 10, P.earth.darkest)
    for y in range(dt + 2, STREET - 4, 9):                               # shelves of ledgers inside
        d.rect(dx + 2, y + 6, dw - 4, 1, P.earth.wood)
        for i, x in enumerate(range(dx + 3, dx + dw - 3, 3)):
            col = (P.earth.leather, P.terrazone.lowmere, P.earth.brown, P.terrazone.hartmark)[(i + y) % 4]
            d.rect(x, y + 1, 2, 5, col)
    d.ellipse(dx + dw / 2, dt + 4, 2, 2, P.warm.orb)                     # hanging orb lamp
    d.dot(dx + dw // 2, dt - 4, P.stone.black).rect(dx + dw // 2, dt - 3, 1, 5, P.stone.black)
    d.outline(P.stone.dark)
    # emblem over the hall's door
    e = c.layer("record-hall-emblem")
    if bad:
        ameron_plaque(e, dx + dw / 2 - 2, 50, 10)
        e.outline(P.ameron.dark)
        b = c.layer("ameron-banner")
        b.rect(OX0 + 4, 40, 1, 2, P.stone.black)
        b.rect(OX0 + 4, 42, 10, 26, P.ameron.main).rect(OX0 + 4, 66, 10, 2, P.ameron.dark)
        ameron_star(b, OX0 + 9, 52, 3)
        b.outline(P.ameron.dark)
    else:
        feuria_seal(e, dx + dw / 2, 50, 10)
        e.outline(P.earth.dark)
        b = c.layer("feuria-banner")
        b.rect(OX0 + 4, 40, 1, 2, P.stone.black)
        for i, col in enumerate((P.terrazone.hartmark, P.terrazone.franiona, P.terrazone.lowmere)):
            b.rect(OX0 + 4 + i * 4, 42, 4, 26, col)
        b.rect(OX0 + 4, 66, 12, 2, P.earth.dark)
        b.outline(P.earth.dark)
    # price board on the hall wall, left of the door: prices shown as stacks of orb coins
    pb = c.layer("price-board")
    bx, by, bw, bh = 214, 70, 28, 34
    pb.rect(bx - 1, by - 1, bw + 2, bh + 2, P.earth.brown)
    pb.rect(bx, by, bw, bh, P.earth.leather if not bad else P.earth.parchment_light)
    pb.rect(bx + 4, by + bh + 1, 2, STREET - by - bh - 1, P.earth.brown)
    pb.rect(bx + bw - 6, by + bh + 1, 2, STREET - by - bh - 1, P.earth.brown)
    coin, edge = P.warm.orb, P.warm.orb_deep
    if bad:
        # freshly repainted: bright new board, three tall coin stacks, wet drips below
        for i, n in enumerate((6, 8, 9)):
            x = bx + 3 + i * 8
            for k in range(n):
                pb.rect(x, by + bh - 3 - k * 3, 6, 2, coin).rect(x, by + bh - 2 - k * 3, 6, 1, edge)
        pb.rect(bx + 2, by + 2, 10, 1, P.ameron.main).rect(bx + 2, by + 4, 6, 1, P.ameron.main)
        for x, ln in ((bx + 5, 3), (bx + 13, 5), (bx + 22, 2)):
            pb.rect(x, by + bh, 1, ln, P.earth.parchment_light)
    else:
        for i, n in enumerate((2, 3, 2)):
            x = bx + 3 + i * 8
            for k in range(n):
                pb.rect(x, by + bh - 4 - k * 3, 6, 2, coin).rect(x, by + bh - 3 - k * 3, 6, 1, edge)
        pb.rect(bx + 2, by + 2, 10, 1, P.earth.parchment).rect(bx + 2, by + 4, 6, 1, P.earth.parchment)
    pb.outline(P.earth.dark)
    if bad:
        pp = c.layer("paint-pot")
        pp.rect(236, STREET - 7, 7, 7, P.stone.dark).rect(236, STREET - 7, 7, 1, P.earth.parchment_light)
        pp.line(240, STREET - 7, 245, STREET - 15, P.earth.wood).rect(244, STREET - 17, 2, 3, P.earth.parchment_light)
        pp.outline()
    st = c.layer("street-cobbles")
    st.rect(OX0, STREET, OX1 - OX0, FLOOR - STREET, P.stone.mid)
    st.rect(OX0, STREET, OX1 - OX0, 2, P.stone.chalk)
    for row, y in enumerate(range(STREET + 4, FLOOR, 4)):
        off = (row % 2) * 3
        for x in range(OX0 + off, OX1, 6):
            st.rect(x, y, 4, 2, P.stone.light)


def workshop(c, bad):
    w = c.layer("workshop-wall")
    w.rect(0, 0, 320, FLOOR, P.earth.parchment)
    w.dither(0, 90, OX0, FLOOR - 90, P.earth.tan, 0.25)                  # grime low on the wall
    tim = P.earth.brown
    w.rect(0, 0, 320, 10, P.earth.dark)                                  # ceiling beam
    w.rect(0, 10, 320, 2, darker(P.earth.dark))
    for x in (0, 64, 180):
        w.rect(x, 12, 5, FLOOR - 12, tim)
    w.rect(0, 84, OX0, 4, tim)                                           # rail
    w.line(5, 82, 62, 14, tim).line(6, 82, 63, 14, tim)                  # brace
    w.shade()
    # shop front opening (the street view shows through this hole)
    w.erase(OX0, OY0, OX1 - OX0, FLOOR - OY0)
    fr = c.layer("shop-front-frame")
    fr.rect(OX0 - 5, OY0 - 4, OX1 - OX0 + 10, 5, P.earth.wood)            # lintel
    fr.rect(OX0 - 5, OY0, 5, FLOOR - OY0, P.earth.wood)                  # posts
    fr.rect(OX1, OY0, 8, FLOOR - OY0, P.earth.wood)
    fr.rect(OX0 - 5, OY0 - 4, OX1 - OX0 + 10, 1, P.earth.oak)
    fr.shade().outline()
    sh = c.layer("shutter-open")                                         # hinged-up shutter
    sh.rect(OX0, OY0 + 1, OX1 - OX0, 3, P.earth.oak).rect(OX0, OY0 + 4, OX1 - OX0, 1, P.earth.wood)
    # small window on the left wall
    wi = c.layer("window")
    wi.rect(14, 22, 38, 34, P.sky.spring_light if not bad else P.sky.winter)
    wi.rect(14, 44, 38, 12, P.green.greywood_light)
    wi.rect(18, 36, 8, 8, P.warm.terracotta).rect(32, 32, 12, 12, P.warm.terracotta)   # roofs outside
    wi.rect(32, 32, 12, 2, darker(P.warm.terracotta))
    wi.rect(32, 22, 1, 34, P.earth.wood).rect(14, 38, 38, 1, P.earth.wood)
    wi.frame(13, 21, 40, 36, P.earth.wood).rect(12, 57, 42, 3, P.earth.oak)
    wi.outline()
    fl = c.layer("floor")
    fl.rect(0, FLOOR, 320, 180 - FLOOR, P.earth.wood)
    for y in range(FLOOR + 4, 180, 6):
        fl.rect(0, y, 320, 1, P.earth.brown)
    for row, y in enumerate(range(FLOOR, 180, 6)):
        for x in range((row * 37) % 50, 320, 50):
            fl.rect(x, y + 1, 1, 4, P.earth.brown)
    fl.rect(0, FLOOR, 320, 2, P.earth.leather)
    li = c.layer("daylight-on-floor")                                    # light spilling in the door
    li.poly([(OX0, FLOOR + 2), (OX1, FLOOR + 2), (OX1 + 10, 180), (OX0 + 10, 180)], P.earth.oak)
    for y in range(FLOOR + 4, 180, 6):
        li.rect(OX0, y, 140, 1, P.earth.wood)
    li.keep_only(OX0, FLOOR + 2, 140, 40)
    li.px = {(x, y): c_ for (x, y), c_ in li.px.items()
             if OX0 + (y - FLOOR) * 10 // 38 <= x < OX1 + (y - FLOOR) * 10 // 38}


def tool_rack(c, bad):
    """Pegboard of hanging tools on the back wall."""
    r = c.layer("tool-rack-board")
    rx, ry, rw, rh = 78, 26, 92, 52
    r.rect(rx, ry, rw, rh, P.earth.oak)
    for y in range(ry + 4, ry + rh, 8):
        for x in range(rx + 4, rx + rw, 8):
            r.dot(x, y, P.earth.wood)
    r.shade().outline()
    t = c.layer("tool-rack-tools")
    handle = P.ameron.main if bad else P.earth.wood
    iron = P.stone.light if bad else P.stone.mid
    # saw
    t.poly([(84, 36), (106, 36), (106, 44), (88, 46)], iron).rect(106, 34, 6, 10, handle)
    for x in range(86, 106, 2):
        t.dot(x, 46 if x < 92 else 45, iron)
    # hammer
    t.rect(118, 32, 2, 22, handle).rect(114, 30, 10, 5, P.stone.dark)
    # chisels
    for i, x in enumerate((128, 133, 138)):
        t.rect(x, 32, 2, 10, handle).rect(x, 42, 2, 6 + i * 2, iron)
    # tongs
    t.line(146, 32, 150, 56, P.stone.dark).line(152, 32, 149, 56, P.stone.dark)
    # square
    t.rect(156, 32, 2, 24, iron).rect(156, 54, 10, 2, iron)
    # brace drill under the saw
    t.line(86, 56, 98, 56, iron).line(92, 56, 92, 70, iron).rect(90, 54, 5, 3, handle).rect(84, 55, 3, 3, handle)
    # mallet
    t.rect(110, 60, 2, 14, handle).rect(105, 56, 12, 6, P.earth.oak if not bad else P.ameron.light)
    # aether lens tool: a crystal on a stick
    t.rect(130, 60, 2, 14, handle).ellipse(131, 58, 3, 3, P.aether.crystal).dot(130, 57, P.aether.glow)
    t.shade().outline()
    if bad:
        s = c.layer("tool-rack-stamps")
        for x, y in ((107, 37), (117, 45), (127, 33), (132, 33), (137, 33), (90, 54), (109, 64), (129, 66),
                     (99, 39)):
            star_stamp(s, x, y)
    else:
        m = c.layer("tool-rack-maker-marks")                             # burnt-in Feurian maker marks
        for x, y in ((108, 38), (118, 46), (110, 66)):
            m.dot(x, y, P.earth.dark).dot(x + 1, y, P.terrazone.hartmark)


def shelf(c, bad):
    """Shelf on the left wall with jars, a ledger and an orb lamp."""
    s = c.layer("wall-shelf")
    s.rect(8, 70, 50, 3, P.earth.oak).rect(10, 73, 2, 5, P.earth.wood).rect(54, 73, 2, 5, P.earth.wood)
    s.rect(12, 62, 6, 8, P.stone.pale).rect(13, 60, 4, 2, P.earth.brown)
    s.rect(20, 64, 5, 6, P.green.greywood).rect(28, 58, 12, 12, P.terrazone.hartmark if not bad else P.ameron.main)
    s.rect(29, 58, 1, 12, P.earth.parchment)
    if bad:
        star_stamp(s, 34, 62)
    s.ellipse(48, 64, 4, 4, P.warm.orb).dot(47, 62, P.warm.orb_glow).rect(46, 68, 5, 2, P.stone.dark)
    s.shade().outline()


def workbench(c, bad):
    """Heavy oak bench across the front, with tools laid out on it."""
    b = c.layer("workbench")
    x0, x1, top = 6, 176, 120
    b.poly([(x0 + 6, top - 10), (x1 - 2, top - 10), (x1, top), (x0, top)], P.earth.oak)     # top surface
    b.rect(x0 + 6, top - 10, x1 - x0 - 8, 1, P.earth.tan)
    for x in range(x0 + 30, x1, 34):
        b.line(x, top - 9, x - 4, top - 1, P.earth.wood)
    b.rect(x0, top, x1 - x0, 7, P.earth.wood)                            # front apron
    b.rect(x0, top, x1 - x0, 1, P.earth.brown)
    b.rect(x0 + 2, top + 7, x1 - x0 - 4, 180 - top - 7, P.earth.brown)   # closed cabinet front
    for i, dx in enumerate((x0 + 6, x0 + 62, x0 + 118)):                 # three drawers + cupboard
        b.rect(dx, top + 11, 50, 16, P.earth.wood).rect(dx, top + 11, 50, 1, P.earth.oak)
        b.rect(dx + 22, top + 18, 6, 2, P.stone.dark)
        b.rect(dx, top + 31, 50, 24, P.earth.wood).rect(dx, top + 31, 50, 1, P.earth.oak)
        b.rect(dx + 24, top + 31, 1, 24, P.earth.brown)
        b.rect(dx + 21, top + 42, 2, 3, P.stone.dark).rect(dx + 27, top + 42, 2, 3, P.stone.dark)
    b.rect(x0 - 2, top - 4, 10, 16, P.stone.dark).rect(x0 - 6, top + 2, 6, 2, P.stone.mid)   # vise
    b.shade().outline()
    sh = c.layer("shavings")                                             # curls of wood on the floor
    for x, y in ((182, 172), (190, 176), (186, 166), (200, 174), (178, 178)):
        sh.rect(x, y, 3, 1, P.earth.tan).dot(x + 1, y - 1, P.earth.tan)


def bench_tools(c, bad):
    t = c.layer("bench-tools")
    top = 120
    handle = P.ameron.main if bad else P.earth.wood
    iron = P.stone.light if bad else P.stone.mid
    # plane
    t.poly([(20, top - 6), (40, top - 6), (42, top - 1), (18, top - 1)], handle)
    t.rect(26, top - 10, 6, 4, handle if bad else P.earth.brown).rect(36, top - 8, 2, 2, iron)
    # chisel set in a roll
    t.rect(48, top - 4, 30, 3, P.earth.leather)
    for x in range(50, 76, 5):
        t.rect(x, top - 7, 2, 3, handle).dot(x, top - 4, iron)
    # hammer lying down
    t.rect(86, top - 4, 18, 2, handle).rect(103, top - 7, 4, 8, P.stone.dark)
    # the piece being made: a small loom shuttle / aether frame of oak with a crystal
    t.rect(118, top - 8, 30, 6, P.earth.tan).rect(118, top - 8, 30, 1, P.earth.parchment_light)
    t.ellipse(133, top - 5, 3, 3, P.aether.crystal).dot(132, top - 6, P.aether.glow)
    # dividers / compass
    t.line(156, top - 2, 160, top - 9, iron).line(164, top - 2, 160, top - 9, iron)
    t.shade().outline()
    if bad:
        s = c.layer("bench-stamps")
        for x, y in ((28, top - 5), (60, top - 4), (92, top - 4), (152, top - 6)):
            star_stamp(s, x, y)
        s.rect(150, top - 7, 5, 5, P.ameron.main)
        star_stamp(s, 151, top - 6)
    gl = c.layer("crystal-glow")
    gl.dot(133, top - 9, P.aether.glow).dot(129, top - 5, P.aether.glow).dot(137, top - 5, P.aether.glow)


def _paint(spr, part, pts, col):
    """Set pixels of a sprite part (removing them from every other part so they stay on top)."""
    for p in pts:
        for v in spr.parts.values():
            v.pop(p, None)
        spr.parts.setdefault(part, {})[p] = col


def _box(spr, part, x0, y0, x1, y1, light, dark, open_left=False, open_right=False):
    """A cel-shaded rounded block (sleeve or hand) with a 1px outline, inclusive coords."""
    O = P.ink.outline
    pts = {}
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            edge = (y in (y0, y1)) or (x == x0 and not open_left) or (x == x1 and not open_right)
            corner = (x in (x0, x1)) and (y in (y0, y1))
            if corner and not ((x == x0 and open_left) or (x == x1 and open_right)):
                continue                                           # rounded corners
            pts[(x, y)] = O if edge else (dark if y >= y1 - 2 else light)
    for p, col in pts.items():
        _paint(spr, part, [p], col)


def crossed_maker():
    """The good card's maker (same face, hair, stubble, shirt, apron, size and spot) with only the
    pose changed: the hammer is gone and both forearms are folded across his chest."""
    s = figure("maker", "smith", 70, 104)
    for k in list(s.parts):                                          # hammer, hammer hand, cuff
        if any(t in k for t in ("hammer", "cuff")) or k == "hand":
            s.parts.pop(k)
    SL, SD = "#efe3c8", "#bab19c"                                    # the shirt's own two tones
    HL, HD = P.skin.light, "#bf977c"
    # near forearm (behind): comes out of the big near sleeve, its hand grips the far upper arm
    _box(s, "arm-lower", 16, 51, 58, 58, SL, SD, open_left=True)
    _box(s, "hand-lower", 53, 40, 60, 46, HL, HD)
    _paint(s, "hand-lower", [(55, 43), (57, 43)], HD)                  # knuckles
    # far forearm (in front): comes out of the far sleeve and crosses over, hand tucked under
    _box(s, "arm-upper", 14, 45, 57, 52, SL, SD, open_right=True)
    _box(s, "hand-upper", 10, 41, 17, 47, HL, HD)                      # fingers over the near bicep
    _paint(s, "hand-upper", [(12, 44), (14, 44)], HD)
    _paint(s, "arm-upper-fold", [(x, 48) for x in range(26, 34)] + [(x, 49) for x in range(40, 46)], SD)
    _paint(s, "arm-lower-fold", [(x, 55) for x in range(34, 44)], SD)
    return s


def fix_collector_face(s):
    """Give the collector a readable chibi face turned toward the maker: two 2px eyes (white +
    pupil), brows, a nose and a mouth line, placed inside the face instead of at its edge."""
    hair, skin, shade = "#2e2c2e", P.skin.light, "#bf977c"
    _paint(s, "face", [(39, 12), (40, 12), (43, 13)], skin)            # old edge eye + stray nose
    _paint(s, "face", [(43, 13)], hair)
    _paint(s, "eye", [(34, 12), (38, 12)], P.stone.bone)               # whites
    _paint(s, "eye", [(33, 12), (37, 12)], P.ink.outline)              # pupils look left (at the maker)
    _paint(s, "brow", [(32, 10), (33, 10), (34, 10), (37, 10), (38, 10), (39, 10)], hair)
    _paint(s, "nose", [(31, 14), (32, 14)], shade)
    _paint(s, "mouth", [(33, 17), (34, 17), (35, 17)], P.earth.dark)
    return s


def figures(c, bad):
    """The maker stands behind the bench; in the bad card the collector fills the shop front."""
    if bad:
        mk = crossed_maker()
        col = fix_collector_face(figure("collector", "pilot", 66, 104))
    else:
        mk = figure("maker", "smith", 70, 104)
        col = None
    bx0, _, bx1, by1 = figure("maker", "smith", 70, 104).bbox()     # same spot in both cards
    c.place(mk, 100 - (bx0 + bx1) // 2, 146 - by1, prefix="maker")
    if not bad:                                   # a Feurian clerk walking into the record hall
        clerk = figure("chestman", "scholar", 26, 40)
        c.place(clerk, 268, STREET + 2, prefix="clerk-at-hall", anchor="feet")
    return col


def build(bad):
    c = Canvas(320, 180)
    street_view(c, bad)
    workshop(c, bad)
    shelf(c, bad)
    tool_rack(c, bad)
    col = figures(c, bad)
    workbench(c, bad)
    bench_tools(c, bad)
    if col is not None:
        c.place(col, 270, 172, prefix="collector", anchor="feet")
    name = "trouble-digital-bad" if bad else "trouble-digital-good"
    return c.save(OUT / f"{name}.svg")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    for flag in (["good", "bad"] if which == "both" else [which]):
        print(build(flag == "bad"))
