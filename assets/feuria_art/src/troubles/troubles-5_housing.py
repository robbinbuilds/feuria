#!/usr/bin/env python3
"""trouble-housing-good / trouble-housing-bad (brief List F, year 4).

Nobody can afford a home: an old tenant is put out, students camp in the square.
  good: a street of new timber houses going up, families carrying furniture in, an old woman at her
        own door.
  bad:  tents in the square under rain; an old woman on a chair in the street beside her belongings;
        guards moving the tents on.
Same viewpoint and composition (the old woman's house on the left, the square in the middle, the
building plot on the right, the moot hall far behind); only what changed differs.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/troubles/troubles-5_housing.py [good|bad|both]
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

BACK = 92           # foot of the far row of houses across the square
PLOT = 128          # ground line of the building plot (right, middle ground)
HOUSE_X1 = 98       # the old woman's house spans x 0..HOUSE_X1
DOORSTEP = 158


def figure(name, fallback, w, h, flip=False):
    """espresso SVG -> Feuria chibi pixel sprite sized w x h (cached in WORK)."""
    src = ESP / f"{name}.svg"
    tag = name
    if not src.exists():
        src = ROOT / "sprites" / "batch10" / "body" / f"{fallback}.svg"
        tag = f"{name}-fb"
    dst = WORK / f"hs_{tag}_{w}x{h}.svg"
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        subprocess.run([PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst),
                        "--size", f"{w}x{h}", "--fit", "contain", "--chibi", "--name", name],
                       check=True, capture_output=True)
    s = sprite(dst)
    return s.flipped() if flip else s


# --- setting ----------------------------------------------------------------------------------
def sky(c, bad):
    s = c.layer("sky")
    if bad:
        s.rect(0, 0, 320, BACK, mix(P.stone.pale, P.sky.mountain_far, 0.4))
        s.rect(0, 0, 320, 14, P.stone.light)
        cl = c.layer("rain-clouds")
        for cx, cy, rx, ry in ((60, 12, 70, 10), (180, 8, 90, 12), (300, 16, 50, 10), (130, 28, 46, 6),
                               (250, 30, 40, 6)):
            cl.ellipse(cx, cy, rx, ry, P.stone.mid)
        cl.ellipse(180, 6, 70, 7, P.stone.dark)
    else:
        s.rect(0, 0, 320, BACK, P.sky.spring_light)
        s.rect(0, 0, 320, 34, P.sky.spring)
        s.rect(0, 34, 320, 6, mix(P.sky.spring, P.sky.spring_light, 0.5))
        cl = c.layer("clouds")
        for cx, cy, r in ((150, 16, 12), (166, 13, 9), (260, 24, 14), (280, 21, 9), (118, 30, 7)):
            cl.ellipse(cx, cy, r, r * 0.45, P.season.snow)
        cl.shade(0.92)


def far_town(c, bad):
    """Row of tall houses across the square and the moot hall with its bell tower."""
    f = c.layer("far-houses")
    cols = (P.earth.parchment, P.stone.chalk, P.earth.tan, P.earth.parchment_light, P.stone.chalk, P.earth.tan)
    xs = [96, 128, 152, 214, 244, 276, 320]
    roof_h = (14, 10, 16, 12, 16, 10)
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        if a == 152:
            continue                                                     # moot hall goes here
        top = 50 + (i * 7) % 12
        f.rect(a, top, b - a, BACK - top, cols[i])
        f.poly([(a - 1, top), ((a + b) // 2, top - roof_h[i]), (b + 1, top)],
               P.warm.terracotta if i % 2 else P.warm.russet)
        for wx in range(a + 5, b - 6, 10):
            for wy in (top + 6, top + 20):
                if wy + 7 < BACK:
                    f.rect(wx, wy, 5, 7, P.earth.dark)
                    if not bad and (wx + wy) % 3 == 0:
                        f.rect(wx + 1, wy + 1, 3, 5, P.warm.orb)
        f.rect(a, top, 1, BACK - top, P.earth.brown)
    f.shade().outline(P.earth.dark)
    m = c.layer("moot-hall")
    m.rect(152, 54, 62, BACK - 54, P.stone.light)
    m.poly([(148, 55), (183, 38), (218, 55)], P.terrazone.hartmark)
    m.rect(176, 14, 14, 26, P.stone.light)                               # bell tower
    m.poly([(174, 15), (183, 4), (192, 15)], P.terrazone.hartmark)
    m.rect(180, 20, 6, 8, P.earth.darkest).rect(182, 22, 2, 4, P.warm.orb_deep)
    for x in range(158, 210, 10):                                        # arcade
        m.rect(x, 72, 6, BACK - 72, P.earth.darkest)
        m.ellipse(x + 3, 72, 3, 2, P.earth.darkest)
    m.rect(152, 64, 62, 2, P.stone.mid)
    m.shade().outline(P.earth.dark)
    fl = c.layer("moot-hall-banners")
    for i, (x, col) in enumerate(((160, P.terrazone.hartmark), (180, P.terrazone.franiona),
                                  (200, P.terrazone.lowmere))):
        fl.rect(x, 56, 6, 10, col).rect(x, 66, 6, 1, darker(col))


def square(c, bad):
    g = c.layer("square-cobbles")
    base = mix(P.stone.mid, P.stone.dark, 0.4) if bad else P.stone.light
    joint = P.stone.dark if bad else P.stone.mid
    g.rect(0, BACK, 320, 180 - BACK, base)
    step = 3
    y, row = BACK + 2, 0
    while y < 180:
        h = 1 + (y - BACK) // 22                                         # courses widen toward us
        w = 3 + (y - BACK) // 12
        off = (row % 2) * (w // 2)
        g.rect(0, y + h, 320, 1, joint)
        for x in range(off, 320, w + 1):
            g.rect(x, y, 1, h, joint)
        y += h + 1
        row += 1
    if bad:
        pd = c.layer("puddles")
        for cx, cy, rx in ((150, 172, 20), (236, 150, 14), (110, 140, 10), (300, 166, 16)):
            pd.ellipse(cx, cy, rx, 2, mix(P.sky.mountain_far, P.stone.pale, 0.5))
            pd.rect(cx - rx // 2, cy, rx // 2, 1, P.stone.chalk)


def old_house(c, bad):
    """The old woman's timber house on the left, front facade."""
    h = c.layer("old-house-wall")
    h.rect(0, 30, HOUSE_X1, DOORSTEP - 30, P.earth.parchment)
    h.rect(0, 120, HOUSE_X1, DOORSTEP - 120, P.stone.light)                  # stone plinth
    for y in range(124, DOORSTEP, 8):
        h.rect(0, y + 7, HOUSE_X1, 1, P.stone.mid)
        for x in range((y // 8 % 2) * 7, HOUSE_X1, 14):
            h.rect(x, y, 1, 7, P.stone.mid)
    tim = P.earth.brown
    for x in (0, 34, 70, HOUSE_X1 - 4):
        h.rect(x, 30, 4, 90, tim)
    h.rect(0, 30, HOUSE_X1, 4, tim).rect(0, 74, HOUSE_X1, 4, tim).rect(0, 116, HOUSE_X1, 4, tim)
    h.line(4, 72, 34, 36, tim).line(5, 72, 35, 36, tim)
    h.line(74, 36, 94, 72, tim).line(75, 36, 95, 72, tim)
    h.shade()
    r = c.layer("old-house-roof")
    r.poly([(-2, 32), (-2, 4), (HOUSE_X1 + 8, 20), (HOUSE_X1 + 8, 32)], P.warm.russet)
    tile = darker(P.warm.russet, 0.86)
    for (x, y) in list(r.px):
        if y % 4 == 1 or (y % 8 < 4 and x % 8 == 0) or (y % 8 >= 4 and x % 8 == 4):
            r.px[(x, y)] = tile
    r.rect(-2, 30, HOUSE_X1 + 10, 3, P.earth.dark)
    r.shade().outline()
    w = c.layer("old-house-windows")
    lit = P.warm.orb if not bad else P.earth.darkest
    for wx, wy in ((10, 44), (44, 44)):
        w.rect(wx, wy, 18, 20, P.earth.dark).rect(wx + 1, wy + 1, 16, 18, lit)
        w.rect(wx + 8, wy + 1, 1, 18, P.earth.dark).rect(wx + 1, wy + 9, 16, 1, P.earth.dark)
        w.rect(wx - 2, wy + 20, 22, 2, P.earth.oak)
    if not bad:
        w.rect(11, 82, 18, 3, P.earth.wood)                              # flower box below
        for x in range(12, 28, 3):
            w.dot(x, 81, P.season.blossom).dot(x + 1, 80, P.green.leaf)
    w.rect(10, 86, 18, 20, P.earth.dark).rect(11, 87, 16, 18, lit if not bad else P.earth.darkest)
    w.rect(19, 87, 1, 18, P.earth.dark)
    w.outline()
    d = c.layer("old-house-door")
    dx, dw, dt = 46, 22, 104
    d.rect(dx - 2, dt - 2, dw + 4, DOORSTEP - dt + 2, P.earth.dark)
    if bad:
        d.rect(dx, dt, dw, DOORSTEP - dt, P.earth.wood)                  # shut, boarded across
        for y in range(dt + 4, DOORSTEP, 6):
            d.rect(dx, y, dw, 1, P.earth.brown)
        d.line(dx - 3, dt + 12, dx + dw + 2, dt + 30, P.earth.oak).line(dx - 3, dt + 13, dx + dw + 2, dt + 31, P.earth.oak)
        d.line(dx - 3, dt + 30, dx + dw + 2, dt + 12, P.earth.oak).line(dx - 3, dt + 31, dx + dw + 2, dt + 13, P.earth.oak)
        d.rect(dx + 8, dt + 36, 6, 6, P.stone.black)                     # padlock
        d.rect(dx + 9, dt + 34, 4, 2, P.stone.dark)
    else:
        d.rect(dx, dt, dw, DOORSTEP - dt, P.warm.orb_deep)               # open, warm inside
        d.rect(dx, dt, 6, DOORSTEP - dt, P.earth.wood)                   # door leaf swung in
        d.rect(dx + 8, dt + 26, 10, 14, P.earth.leather)                 # a chair inside
    d.rect(dx - 4, DOORSTEP - 2, dw + 8, 4, P.stone.chalk)               # doorstep
    d.shade().outline()


def building_plot(c, bad):
    """Right middle ground: new timber houses going up (good) or a stalled bare frame (bad)."""
    f = c.layer("new-house-a")
    ax0, ax1, atop = 222, 276, 72
    tim, fresh = P.earth.brown, P.earth.oak
    # house A: finished in good, bare posts in bad
    if not bad:
        f.rect(ax0, atop, ax1 - ax0, PLOT - atop, P.earth.parchment_light)
        for x in (ax0, ax0 + 26, ax1 - 3):
            f.rect(x, atop, 3, PLOT - atop, fresh)
        f.rect(ax0, atop, ax1 - ax0, 3, fresh).rect(ax0, 100, ax1 - ax0, 3, fresh)
        f.poly([(ax0 - 4, atop + 1), ((ax0 + ax1) // 2, atop - 22), (ax1 + 4, atop + 1)], P.warm.terracotta)
        f.rect(ax0 + 6, 80, 12, 12, P.warm.orb)
        f.rect(ax0 + 6, 80, 12, 12, P.warm.orb).rect(ax0 + 11, 80, 1, 12, fresh)
        f.rect(ax0 + 34, 106, 14, PLOT - 106, P.warm.orb_deep)           # open new door
        f.rect(ax0 + 34, 106, 4, PLOT - 106, fresh)
        f.rect(ax0 + 34, 80, 12, 12, P.warm.orb).rect(ax0 + 39, 80, 1, 12, fresh)
    else:
        for x in (ax0, ax0 + 26, ax1 - 3):
            f.rect(x, atop + 4, 3, PLOT - atop - 4, tim)
        f.rect(ax0, 100, ax1 - ax0, 3, tim)
        f.line(ax0 + 3, 100, ax0 + 26, atop + 6, tim)
    f.shade().outline()
    g = c.layer("new-house-b")
    bx0, bx1, btop = 278, 322, 78
    if not bad:
        # half-built: lower wall infilled, upper storey still an open frame with bare rafters
        g.rect(bx0, 104, bx1 - bx0, PLOT - 104, P.earth.parchment)
        for x in (bx0, bx0 + 14, bx0 + 28):
            g.rect(x, btop, 3, PLOT - btop, fresh)
        g.rect(bx0, btop, bx1 - bx0, 3, fresh).rect(bx0, 102, bx1 - bx0, 3, fresh)
        g.line(bx0 + 3, 101, bx0 + 14, btop + 3, fresh).line(bx0 + 17, btop + 3, bx0 + 28, 101, fresh)
        apex = (bx0 + 22, btop - 20)
        for k in range(2):
            g.line(bx0 - 4 + k, btop + 1, apex[0] + k, apex[1], fresh)
            g.line(apex[0] + k, apex[1], bx1 + 6 + k, btop + 1, fresh)
        g.line(apex[0], apex[1], apex[0], btop, fresh)
        g.rect(bx0 + 4, 110, 8, 10, P.earth.darkest)
    else:
        g.rect(bx0, PLOT - 6, bx1 - bx0, 6, P.stone.mid)                 # footings only
        g.rect(bx0 + 4, PLOT - 20, 3, 14, tim)
    g.shade().outline()
    s = c.layer("scaffold")
    if not bad:
        for x in (bx0 - 8, bx0 + 38):
            s.rect(x, btop - 6, 2, PLOT - btop + 6, P.earth.wood)
        s.rect(bx0 - 10, 98, 52, 2, P.earth.wood).rect(bx0 - 10, btop + 2, 52, 2, P.earth.wood)
        for y in range(btop + 6, PLOT, 6):                               # ladder
            s.rect(bx0 - 16, y, 6, 1, P.earth.oak)
        s.rect(bx0 - 17, btop + 2, 1, PLOT - btop - 2, P.earth.oak).rect(bx0 - 10, btop + 2, 1, PLOT - btop - 2, P.earth.oak)
    else:
        for i in range(4):                                               # stacked timber, rained on
            s.rect(bx0 - 18 + i * 2, PLOT - 4 - i * 3, 40 - i * 4, 3, tim)
            s.rect(bx0 - 18 + i * 2, PLOT - 4 - i * 3, 40 - i * 4, 1, P.earth.wood)
    s.outline()


def belongings(c, bad):
    """Bad only: the old woman's things set out in the street beside her chair."""
    if not bad:
        return
    b = c.layer("belongings")
    # chest
    b.rect(94, 156, 26, 16, P.earth.wood).rect(94, 152, 26, 5, P.earth.brown)
    b.rect(94, 160, 26, 2, P.stone.dark).rect(105, 158, 4, 5, P.warm.orb_deep)
    # bundle tied in cloth
    b.ellipse(132, 166, 9, 7, P.terrazone.lowmere).rect(130, 158, 4, 3, P.terrazone.lowmere_trim)
    b.line(126, 162, 138, 170, darker(P.terrazone.lowmere))
    # stack of pots and a dead lamp on the chest
    b.rect(98, 146, 8, 6, P.warm.terracotta).rect(99, 143, 6, 3, P.warm.russet)
    b.rect(110, 144, 5, 8, P.stone.dark).rect(111, 146, 3, 4, P.warm.orb_dim)
    # rolled rug
    b.rect(84, 170, 30, 6, P.terrazone.hartmark).ellipse(84, 173, 3, 3, P.terrazone.hartmark_trim)
    b.shade().outline()


def tents(c, bad):
    """Bad only: student tents pitched across the square."""
    if not bad:
        return
    t = c.layer("tents-back")
    for x, w, h, col in ((150, 34, 22, P.green.greywood), (192, 30, 20, P.earth.tan), (244, 36, 24, P.stone.pale)):
        base = 136
        t.poly([(x, base), (x + w // 2, base - h), (x + w, base)], col)
        t.poly([(x + w // 2 - 4, base), (x + w // 2, base - h + 6), (x + w // 2 + 4, base)], P.earth.darkest)
        t.line(x + w // 2, base - h, x + w // 2, base - h - 3, P.earth.wood)
        t.line(x + w // 2, base - h, x + w + 6, base, P.earth.tan)       # guy rope
    t.shade().outline()
    f = c.layer("tents-front")
    for x, w, h, col in ((140, 48, 30, P.terrazone.franiona), (276, 46, 28, P.green.greywood_light)):
        base = 164
        f.poly([(x, base), (x + w // 2, base - h), (x + w, base)], col)
        f.poly([(x + w // 2, base - h), (x + w, base), (x + w - 6, base)], darker(col, 0.85))
        f.poly([(x + w // 2 - 6, base), (x + w // 2, base - h + 8), (x + w // 2 + 6, base)], P.earth.darkest)
        f.line(x + w // 2, base - h, x + w // 2, base - h - 4, P.earth.wood)
    f.rect(158, 156, 8, 4, P.earth.parchment)                            # bedroll inside
    f.shade().outline()
    # a half-struck tent the guard is moving on: canvas sagging off its pole
    s = c.layer("tent-struck")
    s.poly([(222, 174), (230, 164), (244, 158), (256, 166), (262, 174)], P.earth.oak)
    s.line(232, 164, 238, 170, P.earth.wood).line(244, 159, 248, 172, P.earth.wood)
    s.line(244, 158, 236, 140, P.earth.brown).line(245, 158, 237, 140, P.earth.brown)   # leaning pole
    s.shade().outline()


def rain(c, bad):
    if not bad:
        return
    r = c.layer("rain")
    col = mix(P.sky.winter, P.stone.pale, 0.4)
    for i in range(110):
        x = (i * 97) % 336 - 8
        y = (i * 53) % 176
        r.line(x, y, x + 2, y + 5, col)


# The old woman wears the same dark-brown shawl and tan skirt in both cards.
SKIRT_STANDING = {"#5f7a45": "#a5835a", "#4a5f35": "#806646"}
SKIRT_SEATED = {"#8c6a45": "#a5835a", "#9c7357": "#a5835a", "#c99470": "#c7ab80",
                "#6d5235": "#806646", "#8a8478": "#806646", "#6b665d": "#806646"}
SHAWL = {"#8c6a45": "#7c4d2b", "#6d5235": "#603c21", "#83583c": "#7c4d2b"}


def same_dress(s, seated=False):
    for k, v in s.parts.items():
        if "skirt" in k or "cuff" in k:
            m = SKIRT_SEATED if seated else SKIRT_STANDING
        elif "shawl" in k and not seated:
            m = SHAWL
        else:
            continue
        s.parts[k] = {p: m.get(c, c) for p, c in v.items()}
    return s


def bedroll_student():
    """The hooded student, with espresso's lamb-like 'bedroll' replaced by a plain rolled canvas
    bedroll tied with two leather straps and slung on a shoulder strap (no face, ears or legs)."""
    s = figure("student2", "rogue", 46, 74)
    X0, Y0, X1, Y1 = 15, 40, 39, 69                      # where espresso's bundle was
    gone = set()
    for k in ("bedroll", "bedroll strap", "scarf"):
        gone |= set(s.parts.pop(k, {}))
    s.parts["outline"] = {p: c for p, c in s.parts["outline"].items()
                          if not (X0 <= p[0] <= X1 and Y0 <= p[1] < 68) or p[0] <= 1}
    hole = {p for p in gone} | {(x, y) for x in range(X0, X1 + 1) for y in range(Y0, 68)}
    cloak = s.parts.setdefault("cloak", {})
    taken = {p for v in s.parts.values() for p in v}
    for p in hole:                                       # close the gap with cloak cloth
        if p not in taken and any((p[0] + dx, p[1]) in taken for dx in range(-40, 0)) \
                and any((p[0] + dx, p[1]) in taken for dx in range(1, 40)):
            cloak[p] = "#7e7e7f" if p[1] > 60 else "#8f8f92"
    roll = {}
    rx0, rx1, ry0, ry1 = 13, 38, 45, 55                  # roll body (held across the chest)
    for y in range(ry0, ry1 + 1):
        for x in range(rx0, rx1 + 1):
            roll[(x, y)] = (P.earth.tan if y >= ry1 - 2 else P.earth.parchment)
    for y in range(ry0, ry1 + 1):                        # rounded end cap with the spiral
        for x in range(rx1 - 4, rx1 + 1):
            roll[(x, y)] = P.earth.oak
    for p in ((rx1 - 2, ry0 + 3), (rx1 - 2, ry0 + 4), (rx1 - 3, ry0 + 5), (rx1 - 2, ry0 + 6),
              (rx1 - 1, ry0 + 5), (rx1 - 1, ry0 + 4)):
        roll[p] = P.earth.wood
    for sx in (rx0 + 5, rx0 + 15):                       # two leather straps round the roll
        for y in range(ry0, ry1 + 1):
            roll[(sx, y)] = roll[(sx + 1, y)] = P.earth.leather
    for i in range(14):                                  # shoulder strap up to the neck
        roll[(rx0 + 16 + i // 2, ry0 - 1 - i)] = P.earth.leather
    outl = {}
    for (x, y) in list(roll):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in roll:
                outl[q] = P.ink.outline
    for k in ("rolled-bedroll", "rolled-bedroll-outline"):
        s.parts.pop(k, None)
    hand = s.parts.pop("hand", {})
    s.parts["rolled-bedroll-outline"] = outl
    s.parts["rolled-bedroll"] = roll
    s.parts["hand"] = hand                               # the hand holds it from below
    return s


def walking_child():
    """The child turned toward the family (facing left), walking, with skin and hair that read apart."""
    if (ESP / "child2.svg").exists():
        s = figure("child2", "child", 34, 54, flip=True)
    else:
        s = figure("child", "child", 34, 54, flip=True)
    skin = {"#6e4630": P.skin.tan, "#553625": "#8a5a3c", "#b58a6d": P.skin.warm,
            "#e9b28c": P.skin.mid}
    for k, v in s.parts.items():
        if k in ("face", "cheek", "neck", "arm", "hand", "leg", "nose"):
            m = dict(skin, **({"#1d1a1a": P.skin.warm, "#161414": P.skin.warm} if k == "face" else {}))
            s.parts[k] = {p: m.get(c, c) for p, c in v.items()}
        if k == "hair":
            s.parts[k] = {p: P.earth.darkest for p in v}
    return s


def figures(c, bad):
    if bad:
        old = same_dress(figure("oldseated2", "priestess", 54, 82), seated=True)
        c.place(old, 66, 174, prefix="old-woman", anchor="feet")
        stu = bedroll_student()
        c.place(stu, 204, 170, prefix="student", anchor="feet")
        gd = figure("guard", "knight", 64, 100, flip=True)
        c.place(gd, 284, 178, prefix="guard", anchor="feet")
        gd2 = figure("guard", "knight", 30, 48, flip=True)
        c.place(gd2, 134, 138, prefix="guard-far", anchor="feet")
    else:
        old = same_dress(figure("oldwoman", "priestess", 50, 80))
        c.place(old, 62, DOORSTEP + 1, prefix="old-woman", anchor="feet")
        ch = figure("chairwoman", "merchant", 58, 90)
        c.place(ch, 136, 172, prefix="woman-with-chair", anchor="feet")
        man = figure("chestman3", "smith", 58, 90)                     # full body, legs and boots
        c.place(man, 204, 174, prefix="man-with-chest", anchor="feet")
        kid = walking_child()
        c.place(kid, 290, 170, prefix="child", anchor="feet")
        far = figure("chestman3", "smith", 22, 34)
        c.place(far, 244, PLOT + 1, prefix="mover-at-door", anchor="feet")


def build(bad):
    c = Canvas(320, 180)
    sky(c, bad)
    far_town(c, bad)
    square(c, bad)
    building_plot(c, bad)
    tents(c, bad)
    old_house(c, bad)
    belongings(c, bad)
    figures(c, bad)
    rain(c, bad)
    name = "trouble-housing-bad" if bad else "trouble-housing-good"
    return c.save(OUT / f"{name}.svg")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    for flag in (["good", "bad"] if which == "both" else [which]):
        print(build(flag == "bad"))
