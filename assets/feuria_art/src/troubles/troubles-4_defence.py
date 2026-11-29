#!/usr/bin/env python3
"""trouble-defence-good / trouble-defence-bad (brief List F, year 3).

Feuria depends on Ameron for its watchtowers, scouts and blades.
  good: a watchtower on the marches with a Feurian banner, Feurian guards, a signal fire ready.
  bad:  the same tower under Ameron's banner, Ameron's soldiers at the top, a Feurian guard carrying their bags.
Same viewpoint and composition; only what changed differs.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/troubles/troubles-4_defence.py [good|bad|both]
"""
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "troubles" / "troubles-4"
ESP = WORK / "esp"
OUT = ROOT / "feuria_art" / "out" / "troubles"
WORK.mkdir(parents=True, exist_ok=True)

GROUND = 150          # foot of the tower
TX0, TX1 = 82, 126    # stone shaft of the tower
TCX = (TX0 + TX1) // 2
EAVE, PEAK = 36, 14   # tower roof
DECK = 68             # platform floor (feet of the figures up top)

STAR = ["...g...",
        ".g.g.g.",
        "..ggg..",
        "ggggggg",
        "..ggg..",
        ".g.g.g.",
        "...g..."]


def figure(name, w, h, chibi=True, flip=False):
    src = ESP / f"{name}.svg"
    dst = WORK / f"df_{name}_{w}x{h}.svg"
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        cmd = [PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst),
               "--size", f"{w}x{h}", "--fit", "contain", "--name", name]
        if chibi:
            cmd.append("--chibi")
        subprocess.run(cmd, check=True, capture_output=True)
    s = sprite(dst)
    return s.flipped() if flip else s


SKIN = set(P.skin.values())


def lum(h):
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255


def add_eye(c, spr, x, y, prefix, facing_left=False, own=False):
    """Feuria full-body eye: one white + one dark pupil pixel, set on the face (espresso often leaves
    faces blank at this size). The face is the largest patch of skin in the top of the figure; if a
    dark pupil is already enclosed in its upper part, only the white is added."""
    mine = next((l for l in c.layers if l.name == f"{prefix}_eye"), None)   # espresso's own eye part
    if mine is not None:
        c.layers.remove(mine)
        if own:                                          # keep it, but lift it above the face
            c.layers.append(mine)
            return
    bx0, by0, bx1, by1 = spr.bbox()
    ox, oy = x - (bx0 + bx1) // 2, y - by1
    pix = {}
    for part in spr.parts.values():
        pix.update(part)
    skin = {p for p, col in pix.items() if col in SKIN and p[1] < by0 + (by1 - by0) * 0.42}
    face, seen = set(), set()
    for start in skin:                                   # largest 4-connected skin patch
        if start in seen:
            continue
        comp, todo = set(), [start]
        while todo:
            p = todo.pop()
            if p in seen or p not in skin:
                continue
            seen.add(p); comp.add(p)
            todo += [(p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)]
        if len(comp) > len(face):
            face = comp
    if not face:
        return
    fy0 = min(p[1] for p in face); fy1 = max(p[1] for p in face)
    dark = []
    for (px, py), col in pix.items():
        if (px, py) in face or not (fy0 < py <= fy0 + (fy1 - fy0) * 0.6) or lum(col) > 0.35:
            continue
        if any((px - d, py) in face for d in (1, 2, 3)) and any((px + d, py) in face for d in (1, 2, 3)):
            dark.append((px, py))
    l = c.layer(f"{prefix}_eye-dots")
    back = 1 if facing_left else -1
    if dark:
        px, py = sorted(dark, key=lambda p: p[0], reverse=not facing_left)[0]
        if (px + back, py) in face:
            l.dot(px + back + ox, py + oy, P.stone.bone)
        return
    ey = fy0 + round((fy1 - fy0) * 0.42)
    row = sorted(p[0] for p in face if p[1] == ey)
    px = row[0] + round((row[-1] - row[0]) * (0.3 if facing_left else 0.7))
    l.dot(px + ox, ey + oy, P.ink.outline)
    l.dot(px + back + ox, ey + oy, P.stone.bone)


# ------------------------------------------------------------------------------------------------
def guard_kit(spr):
    """Turn the porter's fur cap into the guards' grey iron helmet and add the gold hem trim of the
    guards' red tabard, so he reads as a Feurian guard reduced to carrying bags."""
    hel = spr.parts.get("helmet", {})
    for pt, col in list(hel.items()):
        hel[pt] = {"#5f432f": P.stone.light, "#4a3424": P.stone.mid}.get(col, col)
    if hel:
        xs = [x for x, _ in hel]; ys = [y for _, y in hel]
        midx, midy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        for (x, y) in list(hel):
            edge = (x - 1, y) not in hel or (x, y - 1) not in hel
            if edge and x <= midx + 3 and y <= midy and hel[(x, y)] != P.ink.outline:
                hel[(x, y)] = P.stone.pale                                   # top-left glint
    gold = darker(P.terrazone.hartmark_trim, 0.75)
    tab = spr.parts.get("tabard skirt", {})
    low = {}
    for (x, y) in tab:
        low[x] = max(low.get(x, -1), y)
    for x, y in low.items():                                                 # 2px gold hem
        tab[(x, y)] = gold
        if (x, y - 1) in tab:
            tab[(x, y - 1)] = gold


def sky(c):
    s = c.layer("sky")
    bands = [(0, mix(P.sky.dusk, P.sky.night, 0.35)), (16, P.sky.dusk), (34, mix(P.sky.dusk, P.sky.autumn_rose, 0.5)),
             (52, P.sky.autumn_rose), (70, mix(P.sky.autumn_rose, P.sky.autumn_amber, 0.5)), (86, P.sky.autumn_amber)]
    for (y0, col), nxt in zip(bands, bands[1:] + [(120, None)]):
        s.rect(0, y0, 320, nxt[0] - y0, col)
    sun = c.layer("dawn-sun")
    sun.ellipse(30, 98, 13, 13, P.warm.orb_glow)
    sun.ellipse(30, 98, 10, 10, lighter(P.warm.orb_glow, 1.25))
    cl = c.layer("clouds")
    for (x, y, w) in ((150, 26, 46), (222, 44, 60), (40, 58, 38), (270, 18, 30)):
        cl.rect(x, y, w, 3, mix(P.sky.autumn_rose, P.warm.orb_glow, 0.35))
        cl.rect(x + 6, y - 2, w - 18, 2, mix(P.sky.autumn_rose, P.warm.orb_glow, 0.55))
        cl.rect(x + 4, y + 3, w - 6, 1, darker(P.sky.autumn_rose, 0.85))


def land(c):
    m = c.layer("far-mountains")
    m.poly([(0, 104), (34, 90), (62, 98), (110, 80), (150, 96), (196, 84), (244, 100), (286, 86), (320, 96),
            (320, 120), (0, 120)], P.sky.mountain_far)
    m.poly([(110, 80), (118, 86), (112, 88), (124, 92), (150, 96), (110, 96)], P.sky.mountain_far_dark)
    m.poly([(196, 84), (206, 92), (198, 94), (226, 98), (244, 100), (196, 100)], P.sky.mountain_far_dark)
    h = c.layer("far-hills")
    h.poly([(0, 112), (60, 104), (130, 110), (190, 102), (260, 110), (320, 104), (320, 130), (0, 130)],
           P.green.greywood)
    f = c.layer("far-forest")
    rnd = random.Random(4)
    for x in range(0, 320, 4):
        hgt = rnd.randrange(4, 9)
        base = 117 + rnd.randrange(0, 2)
        f.poly([(x, base), (x + 2, base - hgt), (x + 4, base)], P.green.forest_dark)
    f.rect(0, 117, 320, 8, P.green.forest_dark)
    r = c.layer("far-river")
    r.poly([(150, 126), (320, 121), (320, 124), (160, 128)], mix(P.water.shallow, P.sky.autumn_amber, 0.4))
    g = c.layer("ridge-grass")
    g.poly([(0, 124), (80, 120), (170, 126), (250, 124), (320, 128), (320, 180), (0, 180)], P.green.leaf)
    g.poly([(0, 150), (60, 146), (140, 152), (220, 150), (320, 156), (320, 180), (0, 180)], P.green.forest)
    g.poly([(0, 166), (90, 162), (180, 168), (260, 166), (320, 170), (320, 180), (0, 180)], P.green.moss)
    rnd = random.Random(8)
    for _ in range(46):                                     # grass tufts, lit top-left
        x, y = rnd.randrange(0, 320), rnd.randrange(130, 178)
        col = P.green.field if y < 150 else P.green.leaf
        g.dot(x, y, col).dot(x + 1, y - 1, col).dot(x + 2, y, col)
    p = c.layer("path")
    p.poly([(96, GROUND), (112, GROUND), (150, 158), (206, 166), (246, 180), (196, 180), (166, 170), (122, 160)],
           P.earth.tan)
    p.poly([(112, GROUND), (150, 158), (206, 166), (246, 180), (236, 180), (200, 168), (146, 160)],
           P.earth.oak)
    rk = c.layer("rocks")
    for (x, y, w) in ((20, 140, 9), (58, 160, 12), (150, 140, 7), (300, 150, 10), (268, 174, 8)):
        rk.ellipse(x, y, w / 2, w / 3, P.stone.light)
    rk.shade().outline()


def tower(c, bad):
    sh = c.layer("tower-shadow")
    sh.poly([(TX1, GROUND - 2), (TX1 + 26, GROUND + 4), (TX0 + 30, GROUND + 6), (TX0, GROUND)], P.green.moss)
    t = c.layer("tower-stone")
    t.poly([(TX0, GROUND), (TX0 + 3, DECK + 4), (TX1 - 3, DECK + 4), (TX1, GROUND)], P.stone.mid)
    for y in range(DECK + 6, GROUND, 7):                    # stone courses
        off = 0 if (y // 7) % 2 else 6
        t.rect(TX0, y + 6, TX1 - TX0, 1, P.stone.dark)
        for k in range(TX0 + off, TX1, 12):
            t.rect(k, y, 1, 6, P.stone.dark)
    t.shade()
    lit = lighter(P.stone.mid)                              # light from the top-left: lit left face
    for (px, py), col in list(t.px.items()):
        if px <= TX0 + 8 and col == P.stone.mid:
            t.px[(px, py)] = lit
    t.outline()
    d = c.layer("tower-door")
    d.rect(TCX - 7, GROUND - 20, 14, 20, P.earth.brown)
    d.ellipse(TCX, GROUND - 20, 7, 5, P.earth.brown)
    for k in (TCX - 4, TCX, TCX + 4):
        d.rect(k, GROUND - 23, 1, 23, P.earth.leather)
    d.rect(TCX + 4, GROUND - 10, 2, 2, P.stone.black)
    d.outline(P.stone.dark)
    w = c.layer("tower-slit")
    w.rect(TCX - 1, DECK + 20, 3, 12, P.stone.black).rect(TCX - 1, DECK + 44, 3, 10, P.stone.black)
    # timber platform and its brackets
    pl = c.layer("platform")
    pl.rect(TX0 - 10, DECK, TX1 - TX0 + 20, 5, P.earth.wood)
    pl.rect(TX0 - 10, DECK, TX1 - TX0 + 20, 1, P.earth.oak)
    for bx in (TX0 - 6, TCX - 2, TX1 + 2):
        pl.poly([(bx, DECK + 5), (bx + 4, DECK + 5), (bx + 4, DECK + 14), (bx + 2, DECK + 14)], P.earth.leather)
    pl.shade().outline()
    # roof on four posts
    po = c.layer("roof-posts")
    for px in (TX0 - 8, TX1 + 5):
        po.rect(px, EAVE, 3, DECK - EAVE, P.earth.leather)
    po.shade().outline()


def tower_top(c, bad):
    """The deck rail and roof go in front of the figures standing up top."""
    pa = c.layer("parapet")
    pa.rect(TX0 - 10, DECK - 11, TX1 - TX0 + 20, 11, P.earth.wood)
    for k in range(TX0 - 10, TX1 + 10, 5):
        pa.rect(k, DECK - 11, 1, 11, P.earth.leather)
    pa.rect(TX0 - 11, DECK - 13, TX1 - TX0 + 22, 2, P.earth.oak)
    pa.shade().outline()
    if bad:                                                  # Ameron cloth hung over the rail
        dr = c.layer("parapet-ameron-drape")
        dr.rect(TCX - 9, DECK - 11, 18, 10, P.ameron.main)
        dr.rect(TCX - 9, DECK - 2, 18, 1, P.ameron.gold)
        dr.grid(STAR, TCX - 3, DECK - 9, {"g": P.ameron.gold})
        dr.outline()
    else:                                                    # Feurian colours on the rail
        dr = c.layer("parapet-feuria-drape")
        for i, col in enumerate((P.terrazone.hartmark, P.terrazone.franiona, P.terrazone.lowmere)):
            dr.rect(TCX - 12 + i * 8, DECK - 11, 7, 9, col)
            dr.rect(TCX - 12 + i * 8, DECK - 3, 7, 1, darker(col))
        dr.outline()
    rf = c.layer("roof")
    rf.poly([(TX0 - 16, EAVE + 1), (TCX, PEAK), (TX1 + 16, EAVE + 1)], P.earth.dark)
    for k in range(0, 6):                                    # shingle rows
        y = PEAK + 4 + k * 4
        rf.line(TCX - (y - PEAK) * 2 + 2, y, TCX + (y - PEAK) * 2 - 2, y, darker(P.earth.dark, 0.85))
    rf.poly([(TX0 - 16, EAVE + 1), (TCX, PEAK), (TCX, EAVE + 1)], mix(P.earth.dark, P.earth.wood, 0.35))   # lit left slope
    for k in range(0, 6):
        y = PEAK + 4 + k * 4
        rf.line(TCX - (y - PEAK) * 2 + 2, y, TCX - 1, y, P.earth.dark)
    rf.rect(TX0 - 16, EAVE, TX1 - TX0 + 32, 2, P.earth.rust)
    rf.outline()
    m = c.layer("mast")
    m.rect(TCX, 1, 2, PEAK - 1, P.earth.leather)
    m.dot(TCX, 0, P.warm.orb).dot(TCX + 1, 0, P.warm.orb)
    if bad:
        b = c.layer("banner-ameron")
        b.rect(TCX + 2, 2, 24, 16, P.ameron.main)
        b.rect(TCX + 2, 2, 24, 1, P.ameron.light)
        b.rect(TCX + 2, 17, 24, 1, P.ameron.dark)
        b.poly([(TCX + 26, 2), (TCX + 30, 2), (TCX + 27, 10), (TCX + 30, 18), (TCX + 26, 18)], P.ameron.main)
        b.grid(STAR, TCX + 8, 6, {"g": P.ameron.gold})
        b.rect(TCX + 16, 8, 6, 1, P.ameron.gold).rect(TCX + 16, 10, 5, 1, P.ameron.gold).rect(TCX + 16, 12, 3, 1, P.ameron.gold)
        b.outline()
    else:
        b = c.layer("banners-feuria")
        b.rect(TCX + 2, 2, 22, 1, P.earth.leather)                          # crossbar: three banners, one mast
        for i, (col, trim) in enumerate(((P.terrazone.hartmark, P.terrazone.hartmark_trim),
                                         (P.terrazone.franiona, P.terrazone.franiona_trim),
                                         (P.terrazone.lowmere, P.terrazone.lowmere_trim))):
            x = TCX + 3 + i * 7
            b.rect(x, 3, 6, 12, col)
            b.dot(x + 2, 15, col).dot(x + 3, 15, col).dot(x, 15, col).dot(x + 5, 15, col)
            b.rect(x, 3, 6, 1, trim)
            b.rect(x + 2, 7, 2, 3, trim)
        b.outline()


def beacon(c, bad, x, y):
    """The signal fire on its cairn. good: logs stacked, a lit torch planted beside it. bad: cold and empty."""
    ca = c.layer("beacon-cairn")
    ca.poly([(x - 14, y), (x - 10, y - 10), (x + 10, y - 10), (x + 14, y)], P.stone.light)
    for (a, b) in ((-10, -4), (-2, -8), (4, -3), (-6, -9)):
        ca.rect(x + a, y + b, 5, 1, P.stone.mid)
    ca.shade().outline()
    pole = c.layer("beacon-pole")
    pole.rect(x - 1, y - 34, 3, 24, P.stone.black)
    pole.outline()
    bk = c.layer("beacon-basket")
    bk.poly([(x - 10, y - 46), (x + 11, y - 46), (x + 7, y - 34), (x - 6, y - 34)], P.stone.dark)
    for k in range(x - 8, x + 10, 4):
        bk.rect(k, y - 45, 1, 10, P.stone.black)
    bk.rect(x - 11, y - 47, 23, 2, P.stone.mid)
    bk.outline()
    if bad:
        a = c.layer("beacon-cold-ash")
        a.rect(x - 7, y - 48, 15, 2, P.stone.pale)
        a.dot(x - 2, y - 49, P.stone.pale).dot(x + 3, y - 49, P.stone.light)
    else:
        logs = c.layer("beacon-logs")                          # a pyramid of log ends, ready to light
        for row, n in enumerate((4, 3, 2)):
            for k in range(n):
                lx = x - (n - 1) * 5 / 2 + k * 5 + 0.5
                ly = y - 50 - row * 4
                logs.ellipse(lx, ly, 2.5, 2.5, P.earth.wood)
                logs.dot(int(lx), int(ly), P.earth.tan).dot(int(lx) - 1, int(ly) - 1, P.earth.tan)
        logs.outline()
        kd = c.layer("beacon-kindling")
        for (dx, dy) in ((-3, -63), (0, -64), (2, -62), (-1, -66)):
            kd.line(x + dx, y + dy, x + dx + 1, y + dy + 3, P.earth.parchment)
        tr = c.layer("beacon-torch")
        tr.rect(x + 20, y - 26, 2, 26, P.earth.leather).outline()
        fl = c.layer("beacon-torch-flame")
        fl.ellipse(x + 21, y - 30, 3, 5, P.ambio.flame)
        fl.ellipse(x + 21, y - 29, 1.5, 3, P.ambio.flame_core)
        fl.dot(x + 21, y - 37, P.ambio.spark).dot(x + 23, y - 40, P.ambio.spark)


def crates_ameron(c, x, y):
    cr = c.layer("ameron-crates")
    for (dx, dy, w, h) in ((0, -12, 16, 12), (17, -10, 13, 10), (4, -22, 13, 10)):
        cr.rect(x + dx, y + dy, w, h, P.earth.oak)
        cr.rect(x + dx, y + dy, w, 1, P.earth.tan)
        cr.rect(x + dx + 1, y + dy + h // 2, w - 2, 1, P.earth.wood)
        cr.rect(x + dx + w // 2 - 2, y + dy + 2, 5, h - 4, P.ameron.main)
        cr.dot(x + dx + w // 2, y + dy + h // 2 - 1, P.ameron.gold)
    cr.shade().outline()


def build(bad):
    c = Canvas(320, 180)
    sky(c)
    land(c)
    tower(c, bad)
    # figures on the deck go between the tower body and its rail/roof
    if bad:
        top = [("ameron", 24, 34, TCX - 12, False), ("ameron", 24, 34, TCX + 12, True)]
    else:
        top = [("guard", 22, 34, TCX - 12, False), ("scout", 24, 34, TCX + 12, False)]
    for k, (nm, w, h, x, fl) in enumerate(top):
        who = "ameron-soldier" if nm == "ameron" else f"feurian-{nm}"
        c.place(figure(nm, w, h, flip=fl), x, DECK, prefix=f"tower-{who}{k + 1}", anchor="feet")
    tower_top(c, bad)
    beacon(c, bad, 292, 160)
    if bad:
        crates_ameron(c, TX1 + 6, GROUND + 1)
    sh = c.layer("figure-shadows")
    if bad:
        people = [("ameron", 48, 74, 172, 160, True, "ameron-soldier"),
                  ("porter", 76, 92, 240, 175, True, "feurian-porter")]
    else:
        people = [("scout", 48, 74, 172, 160, False, "feurian-scout"),
                  ("guard", 62, 98, 240, 175, False, "feurian-guard")]
    for (nm, w, h, x, y, fl, role) in people:
        sh.ellipse(x, y, w // 4 + 2, 2, darker(P.green.forest, 0.8) if y > 165 else darker(P.green.leaf))
    for (nm, w, h, x, y, fl, role) in people:
        spr = figure(nm, w, h, flip=fl)
        if nm == "porter":
            guard_kit(spr)
        c.place(spr, x, y, prefix=role, anchor="feet")
        if nm in ("guard", "ameron", "scout", "porter"):
            add_eye(c, spr, x, y, role, facing_left=fl, own=(nm in ("scout", "porter")))
    name = "trouble-defence-bad" if bad else "trouble-defence-good"
    return c.save(OUT / f"{name}.svg")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    for flag in (["good", "bad"] if which == "both" else [which]):
        print(build(flag == "bad"))
