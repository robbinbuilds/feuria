#!/usr/bin/env python3
"""Feuria crises, unit "crisis-independence": the two Independence crisis cards (320x180 full scenes).

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/crises/crisis-independence.py [low|high]
Writes feuria_art/out/crises/crisis-independence-low.svg and crisis-independence-high.svg

Method (see feuria_art/examples/example_scene.py): the setting is drawn in code with pixl, back to
front, one layer per meaning; figures come from espresso (work/.../esp/*.svg) through
pixel_scene.py --fit contain --chibi and are placed with anchor="feet".
Both cards are at street level by the harbour (eye line ~y 85). Light: top-left.
Values are built for a one-ink print: bright sky/sea openings framed by dark stone or timber masses,
dark figures standing against the bright openings.
"""
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix, OUTLINE  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "crises" / "crisis-independence"
ESP = WORK / "esp"
OUT = ROOT / "feuria_art" / "out" / "crises"
W, H = 320, 180


def actor(name, size, chibi=True, flip=False, src=None):
    """espresso SVG -> Feuria pixel sprite sized for the scene (cached in WORK/px)."""
    src = src or name
    dst = WORK / "px" / f"{name}.svg"
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not (ESP / f"{src}.svg").exists():
        print(f"  (missing espresso {src}, skipped)")
        return None
    args = [PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(ESP / f"{src}.svg"), str(dst),
            "--size", size, "--fit", "contain", "--name", name]
    if chibi:
        args.append("--chibi")
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL)
    s = sprite(dst)
    return s.flipped() if flip else s


SKIN = set(P.skin.values())


def put(c, spr, x, y, prefix, eye=None):
    """Place a figure feet-first. eye='left'|'right' adds the Feuria two-pixel eye (white + pupil)
    on the facing side of the visible skin of the head, for figures whose small face lost it."""
    if spr is None:
        return
    c.place(spr, x, y, prefix=prefix, anchor="feet")
    if not eye:
        return
    bx0, by0, bx1, by1 = spr.bbox()
    ox, oy = x - (bx0 + bx1) // 2, y - by1
    top = by0 + (by1 - by0) * 0.35
    vis = {}
    for part in spr.parts.values():
        vis.update(part)
    skin = [(px, py) for (px, py), col in vis.items() if col in SKIN and py < top]
    if not skin:
        return
    ys = sorted({py for _, py in skin})
    ey = ys[len(ys) * 2 // 5]
    row = sorted(px for px, py in skin if py == ey)
    ex = row[-3] if eye == "right" else row[1]
    l = c.layer(f"{prefix}_eye-dot")
    if eye == "right":
        l.dot(ox + ex, oy + ey, P.stone.bone).dot(ox + ex + 1, oy + ey, OUTLINE)
    else:
        l.dot(ox + ex + 1, oy + ey, P.stone.bone).dot(ox + ex, oy + ey, OUTLINE)


def ameron_cap(spr):
    """Swap espresso's domed helmet for Ameron's tall, angular cap: a straight-sided, slant-topped
    indigo cap with a gold band, a gold eight-point star and a short black visor. Helmet pixels that
    frame the face below the visor become cropped hair. Returns a new Sprite."""
    from pixl import Sprite
    helm = {k for k in spr.parts if "helmet" in k}
    face = spr.parts.get("face", {})
    if not helm or not face:
        return spr
    cut = min(y for _, y in face)                                  # top of the face = visor line
    above = {p for k in helm for p in spr.parts[k] if p[1] < cut}
    if not above:
        return spr
    hx0 = min(x for x, _ in above); hx1 = max(x for x, _ in above)
    hy0 = min(y for _, y in above)
    hh, wc = cut - hy0, hx1 - hx0
    hair = {P.ameron.dark: P.earth.dark, "#1c204d": P.earth.darkest, P.ameron.main: P.earth.leather,
            "#a98c39": P.earth.leather, "#9e833a": P.earth.leather, P.ameron.gold: P.earth.leather,
            "#d9b44a": P.earth.leather, P.ameron.light: P.earth.leather}
    parts = {}
    for k, pix in spr.parts.items():
        if k in helm:
            kept = {p: hair.get(col, col) for p, col in pix.items() if p[1] >= cut}
            if kept:
                parts.setdefault("hair", {}).update(kept)
        elif k == "outline":
            parts[k] = {p: col for p, col in pix.items()
                        if not (p[1] < cut and hx0 - 1 <= p[0] <= hx1 + 1)}
        else:
            parts[k] = dict(pix)
    scratch = Canvas(spr.w, spr.h)
    body, band, star, visor = (scratch.layer(n) for n in ("cap", "cap-band", "cap-star", "cap-visor"))
    v = max(1, hh // 9)                                            # visor rows
    yb = cut - v - 1                                               # bottom row of the cap body
    ytl, ytr = hy0 + 2 + hh // 8, hy0 + 1                          # slanted top: higher at the back
    body.poly([(hx0 + 2, ytl), (hx1 - 1, ytr), (hx1, yb + 1), (hx0 + 1, yb + 1)], P.ameron.main)
    for (x, y) in list(body.px):
        if x >= hx1 - max(2, wc // 5):
            body.px[(x, y)] = P.ameron.dark                        # shaded side, light from top-left
        elif (x - 1, y) not in body.px or (x, y - 1) not in body.px:
            body.px[(x, y)] = P.ameron.light                       # lit left edge and top
    bh = max(1, hh // 9)
    for (x, y) in list(body.px):
        if yb - bh < y <= yb:
            band.dot(x, y, P.ameron.gold if y < yb else darker(P.ameron.gold, 0.8))
    sx, sy = (hx0 + hx1) // 2 - wc // 10, (ytl + yb - bh) // 2
    star8(star, sx, sy, P.ameron.gold, big=hh >= 18)
    for r in range(v):                                             # black visor, jutting 1 px forward
        visor.rect(hx0, cut - v + r, hx1 - hx0 - wc // 4, 1,
                   P.stone.dark if (r == 0 and v > 1) else P.stone.black)
    cap_px = {}
    for l in (body, band, star, visor):
        cap_px.update(l.px)
    occupied = {p for pix in parts.values() for p in pix} | set(cap_px)
    ring = {}
    for (x, y) in cap_px:
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n not in occupied:
                ring[n] = OUTLINE
    parts["cap outline"] = ring
    for l in (body, band, star, visor):
        parts[l.name.replace("-", " ")] = dict(l.px)
    return Sprite(parts, spr.w, spr.h)


# ------------------------------------------------------------------------------------------------
# shared helpers
# ------------------------------------------------------------------------------------------------
def sky(c, top, low, y1, bands=4):
    l = c.layer("sky")
    for i in range(bands):
        y0 = i * y1 // bands
        l.rect(0, y0, W, y1 - y0 + 1, mix(top, low, i / (bands - 1)))
    return l


def stone_courses(l, x0, y0, x1, y1, base, face, h=8, w=20, seed=0):
    """Ashlar wall: base mortar colour with offset blocks of the face colour."""
    rnd = random.Random(seed)
    l.rect(x0, y0, x1 - x0, y1 - y0, base)
    for row, y in enumerate(range(y0, y1, h)):
        off = (row % 2) * (w // 2)
        for x in range(x0 - w + off, x1, w):
            bx, bw = max(x + 1, x0), min(x + w - 1, x1) - max(x + 1, x0)
            bh = min(h - 1, y1 - y - 1)
            if bw > 0 and bh > 0:
                col = face if rnd.random() > 0.18 else mix(face, base, 0.35)
                l.rect(bx, y + 1, bw, bh, col)
    return l


def cobbles(l, y0, y1, base, face, seed=0):
    """Quay cobbles: rows that grow taller and wider toward the viewer."""
    rnd = random.Random(seed)
    l.rect(0, y0, W, y1 - y0, base)
    y, row = y0, 0
    while y < y1:
        h = 3 + (y - y0) // 12
        w = 2 * h + 2
        off = (row % 2) * (w // 2) - rnd.randint(0, 2)
        for x in range(-w + off, W, w + 1):
            col = face if rnd.random() > 0.2 else lighter(face, 1.06)
            l.rect(x + 1, y + 1, w - 1, h - 1, col)
            l.rect(x + 1, y + h - 1, w - 1, 1, darker(face, 0.86))     # lower lip in shadow
        y += h
        row += 1
    return l


def flag(l, x, y, w, h, colour, wave=1):
    """A flag flying to the right from the pole at x, rippled by shifting columns."""
    for i in range(w):
        dy = (1 if (i // 4) % 2 else 0) * wave
        l.rect(x + i, y + dy, 1, h - (i * 2 // w), colour)
    return l


def gear_sun(l, cx, cy, r, col):
    """Qinara emblem: a disc with 8 teeth."""
    l.ellipse(cx, cy, r, r, col)
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0), (-1, -1), (1, -1), (-1, 1), (1, 1)):
        k = r + 1 if 0 in (dx, dy) else r
        l.dot(int(cx + dx * k * (0.72 if dx and dy else 1)), int(cy + dy * k * (0.72 if dx and dy else 1)), col)
    return l


def bale(l, x, y, w, h):
    """A sacking bale with rounded corners, a pale bulging top and two rope ties."""
    l.poly([(x + 3, y), (x + w - 3, y), (x + w, y + 3), (x + w, y + h - 2), (x + w - 2, y + h),
            (x + 2, y + h), (x, y + h - 2), (x, y + 3)], P.earth.tan)
    l.poly([(x + 3, y), (x + w - 3, y), (x + w - 1, y + 3), (x + 1, y + 3)], P.earth.parchment)
    for t in (w // 3, 2 * w // 3):
        l.rect(x + t, y, 2, h, P.earth.oak)
        l.rect(x + t - 1, y + h // 2 - 1, 4, 3, P.earth.brown)                  # knot
    for i in range(x + 4, x + w - 4, 4):
        l.dot(i, y + h - 3, P.earth.oak)                                         # stitched seam
    return l


def star8(l, cx, cy, col, big=False):
    """Ameron emblem: a small eight-point star."""
    rows = (["...g...",
             ".g.g.g.",
             "..ggg..",
             "ggg.ggg",
             "..ggg..",
             ".g.g.g.",
             "...g..."] if big else
            [".g.",
             "ggg",
             ".g."])
    n = len(rows) // 2
    return l.grid(rows, cx - n, cy - n, {"g": col})


def feuria_emblem_lowered(c, pole_x, bar_y):
    """The Feurian emblem (out/map-units/banner-feuria.svg: three banners on one mast), scaled up and
    lowered: a short crossbar on the mast at bar_y with three narrow pennants (hartmark, franiona,
    lowmere) hanging limp and crumpled from it, each outlined, with its trim band and a small mark."""
    bar = c.layer("banner-feuria-lowered_crossbar")
    bar.rect(pole_x - 8, bar_y, 18, 1, P.earth.wood).rect(pole_x - 8, bar_y + 1, 18, 1, P.earth.dark)
    bar.dot(pole_x - 9, bar_y, P.terrazone.hartmark_trim).dot(pole_x - 9, bar_y + 1, P.terrazone.hartmark_trim)
    bar.dot(pole_x + 10, bar_y, P.terrazone.hartmark_trim).dot(pole_x + 10, bar_y + 1, P.terrazone.hartmark_trim)
    bar.outline()
    # (x of the pennant's top-left, cloth, trim, length, per-row sideways sag, pinched rows {row: width})
    pennants = (
        ("hartmark", pole_x - 6, P.terrazone.hartmark, P.terrazone.hartmark_trim, 10,
         (0, 0, 0, 0, 0, -1, -1, -1, 0, 0), {}),
        ("franiona", pole_x - 1, P.terrazone.franiona, P.terrazone.franiona_trim, 11,
         (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0), {5: 3, 6: 3}),
        ("lowmere", pole_x + 4, P.terrazone.lowmere, P.terrazone.lowmere_trim, 9,
         (0, 0, 0, 0, 1, 1, 1, 0, 0), {}),
    )
    for name, x0, cloth, trim, length, sag, pinch in pennants:
        l = c.layer(f"banner-feuria-lowered_{name}")
        top = bar_y + 2
        for r in range(length):
            x = x0 + sag[r]
            w = 4 if r < length - 2 else (3 if r == length - 2 else 2)   # tapered, drooping tip
            w = pinch.get(r, w)                                          # a pinched fold
            dx = 0 if r < length - 2 else (1 if r == length - 1 else 0)
            col = trim if r == 0 else cloth
            l.rect(x + dx, top + r, w, 1, col)
            if r and r < length - 1:
                l.dot(x + dx + w - 1, top + r, darker(cloth, 0.78))     # shaded side (light from top-left)
            if r in (3, 6) or (r == 7 and name == "franiona"):          # crumple creases
                l.dot(x + 1 + (r % 2), top + r, darker(cloth, 0.7))
        # the small mark in trim colour (a 3px diamond seed, as on the map emblem)
        mx, my = x0 + 1 + sag[4], top + 4
        l.dot(mx, my, trim).dot(mx + 1, my + 1, trim).dot(mx, my + 2, trim)
        l.outline()


# ------------------------------------------------------------------------------------------------
# crisis-independence-low: outsiders set the terms (the harbour gate)
# ------------------------------------------------------------------------------------------------
def independence_low():
    rnd = random.Random(21)
    c = Canvas(W, H)
    # bright sea sky: the lightest value, seen above the walls and through the arch
    sky(c, P.sky.summer_light, P.sky.spring_light, y1=96, bands=4)
    clouds = c.layer("clouds")
    for cx, cy, rx in ((40, 22, 26), (256, 14, 30), (300, 30, 18), (150, 64, 22)):
        clouds.ellipse(cx, cy, rx, rx * 0.25, P.sky.winter_light)
        clouds.rect(cx - rx + 6, int(cy + rx * 0.18), 2 * rx - 12, 1, P.sky.winter)
    sea = c.layer("sea")
    sea.rect(0, 92, W, 36, P.water.sea)
    sea.rect(0, 92, W, 2, P.water.shallow)
    for x, y, n in ((128, 98, 8), (170, 102, 10), (140, 108, 12), (184, 112, 6)):
        sea.rect(x, y, n, 1, P.water.foam)
    # the Ameron warship moored beyond the gate: tall indigo hull, gold band, masts over the wall
    am = c.layer("ameron-ship")
    am.poly([(10, 80), (210, 78), (222, 70), (214, 104), (24, 110), (6, 92)], P.ameron.main)
    am.poly([(6, 92), (214, 92), (212, 104), (24, 110)], P.ameron.dark)
    am.rect(10, 84, 206, 2, P.ameron.gold)
    for x in range(26, 206, 12):
        am.rect(x, 88, 4, 3, P.ameron.dark).rect(x, 88, 4, 1, P.ameron.gold)
    for mx, top in ((34, 4), (82, 10)):
        am.rect(mx, top, 3, 80 - top, P.earth.brown)
        am.rect(mx - 14, top + 14, 31, 2, P.earth.brown)
        am.rect(mx - 10, top + 34, 23, 2, P.earth.brown)
        am.poly([(mx - 12, top + 16), (mx + 15, top + 16), (mx + 18, top + 30), (mx + 1, top + 33),
                 (mx - 13, top + 30)], P.stone.bone)                                  # bellied sail
        am.rect(mx - 11, top + 17, 27, 1, P.stone.chalk)
        star8(am, mx + 1, top + 24, P.ameron.gold, big=True)
        am.poly([(mx + 3, top), (mx + 15, top + 3), (mx + 3, top + 6)], P.ameron.main)   # pennant
    am.shade().outline(P.ameron.dark)
    # the Qinara cargo junk at the right quay: ribbed vermilion sails over the wall
    qn = c.layer("qinara-ship")
    for sx, top, w in ((244, 8, 34), (286, 20, 26)):
        qn.rect(sx + w // 2, top - 4, 2, 70 - top, P.qinara.lacquer)
        qn.poly([(sx, top), (sx + w, top + 2), (sx + w + 4, top + 44), (sx - 2, top + 44)], P.qinara.main)
        for y in range(top + 6, top + 44, 7):
            qn.rect(sx - 1, y, w + 4, 1, P.qinara.dark)
    qn.shade().outline(P.qinara.lacquer)
    # walls either side of the gatehouse (dark mass), with crenellations
    wall = c.layer("harbour-wall")
    stone_courses(wall, 0, 60, 320, 132, P.stone.black, P.stone.dark, seed=3)
    for x in range(0, 320, 12):
        wall.rect(x, 54, 7, 6, P.stone.dark)
    wall.rect(0, 59, 320, 2, P.stone.mid)
    wall.shade()
    # gatehouse: a lighter, taller block with the arch cut through it
    gh = c.layer("gatehouse")
    stone_courses(gh, 100, 30, 220, 132, P.stone.dark, P.stone.mid, h=8, w=20, seed=5)
    for x in range(100, 220, 12):
        gh.rect(x, 24, 7, 6, P.stone.mid)
    gh.rect(98, 29, 124, 3, P.stone.light)                     # parapet ledge, lit from above
    arch_cx, arch_cy, arch_r, arch_l, arch_rx = 160, 80, 34, 126, 194
    hole = set()
    for y in range(46, 132):
        for x in range(arch_l, arch_rx):
            if y >= arch_cy or ((x + 0.5 - arch_cx) ** 2 + (y + 0.5 - arch_cy) ** 2) <= arch_r ** 2:
                hole.add((x, y))
    gh.px = {p: col for p, col in gh.px.items() if p not in hole}
    wall.px = {p: col for p, col in wall.px.items() if p not in hole}
    gh.shade()
    vous = c.layer("arch-voussoirs")                           # pale ring of wedge stones
    for y in range(40, 132):
        for x in range(arch_l - 6, arch_rx + 6):
            if (x, y) in hole:
                continue
            d = ((x + 0.5 - arch_cx) ** 2 + (y + 0.5 - arch_cy) ** 2) ** 0.5
            ring = (y < arch_cy and arch_r <= d < arch_r + 6) or (y >= arch_cy and (arch_l - 6 <= x < arch_l or arch_rx <= x < arch_rx + 6))
            if ring:
                seam = (y >= arch_cy and y % 9 == 0)
                vous.dot(x, y, P.stone.dark if seam else P.stone.light)
    import math
    for a in range(10, 171, 20):                               # radial joints
        t = math.radians(a)
        for r in range(arch_r, arch_r + 6):
            vous.dot(int(arch_cx - r * math.cos(t)), int(arch_cy - r * math.sin(t)), P.stone.dark)
    vous.rect(156, 38, 8, 9, P.stone.chalk)                    # keystone
    vous.shade()
    port = c.layer("portcullis")                                # raised: only its teeth show
    for x in range(arch_l + 4, arch_rx - 2, 6):
        top = 46 if abs(x - arch_cx) < 20 else 56
        port.rect(x, top, 2, 60 - top + 4, P.stone.black)
        port.rect(x, 63, 2, 2, P.stone.black)
    port.rect(arch_l + 12, 52, arch_rx - arch_l - 24, 2, P.stone.black)
    port.keep_only(0, 0, W, 70)
    port.px = {p: col for p, col in port.px.items() if p in hole}
    # far quay seen through the arch: pale stone, a moored-boat-free edge
    quay_far = c.layer("far-quay")
    quay_far.poly([(arch_l, 112), (arch_rx, 108), (arch_rx, 132), (arch_l, 132)], P.stone.pale)
    quay_far.rect(arch_l, 112, arch_rx - arch_l, 1, P.stone.chalk)
    quay_far.px = {p: col for p, col in quay_far.px.items() if p in hole}
    # flagpoles on the gatehouse: two foreign banners at the top, Feuria's at half-mast below them
    poles = c.layer("flagpoles")
    for px in (118, 160, 202):
        poles.rect(px, 2, 2, 22, P.earth.oak).rect(px, 2, 1, 22, P.earth.tan)
        poles.rect(px - 1, 1, 4, 2, P.ameron.gold if px != 160 else P.earth.oak)
    poles.outline()
    fa = c.layer("banner-ameron")
    flag(fa, 120, 3, 24, 13, P.ameron.main)
    fa.rect(120, 3, 24, 2, P.ameron.dark)
    star8(fa, 131, 10, P.ameron.gold, big=True)
    fa.outline()
    fq = c.layer("banner-qinara")
    flag(fq, 204, 3, 24, 13, P.qinara.main)
    gear_sun(fq, 215, 10, 3, P.qinara.ivory)
    fq.outline()
    feuria_emblem_lowered(c, 160, 13)                          # three pennants on one mast, at half-mast
    # the plaza: cobbled quay on the city side of the gate
    ground = c.layer("cobbles")
    cobbles(ground, 132, 180, P.stone.dark, P.stone.mid, seed=4)
    ground.rect(0, 132, W, 1, P.stone.black)
    passage = c.layer("arch-light-spill")                       # sunlight from the arch on the cobbles
    passage.poly([(arch_l, 132), (arch_rx, 132), (arch_rx + 26, 180), (arch_l - 14, 180)],
                 mix(P.stone.mid, P.stone.chalk, 0.45))
    for (x, y), col in list(passage.px.items()):
        under = ground.px.get((x, y))
        if under == P.stone.dark or under == darker(P.stone.mid, 0.86):
            passage.px[(x, y)] = mix(P.stone.mid, P.stone.chalk, 0.1)
    # Qinara crates stacked against the right wall, stencilled with the gear-sun
    cr = c.layer("qinara-crates")
    for x, y, w, h in ((262, 112, 28, 20), (290, 112, 30, 20), (276, 92, 28, 20), (300, 92, 22, 20),
                       (290, 72, 30, 20)):
        cr.rect(x, y, w, h, P.earth.brown)                    # pale crate boards, Qinara-red stencil
        cr.rect(x + 1, y + 1, w - 2, h - 2, P.earth.oak)
        for yy in range(y + 4, y + h - 1, 5):
            cr.rect(x + 1, yy, w - 2, 1, P.earth.wood)
        gear_sun(cr, x + w // 2, y + h // 2, 4, P.qinara.main)
        cr.ellipse(x + w // 2, y + h // 2, 1.5, 1.5, P.earth.oak)
    cr.shade().outline()
    # mooring bollard and rope coil, near left corner (the darkest foreground mass)
    bol = c.layer("bollard-rope")
    bol.rect(8, 156, 16, 22, P.stone.black)
    bol.ellipse(16, 154, 12, 5, P.stone.dark)
    bol.ellipse(15, 153, 8, 2, P.stone.mid)
    bol.rect(6, 162, 20, 3, P.earth.rust)
    bol.ellipse(36, 172, 14, 5, P.earth.wood)
    bol.ellipse(36, 171, 9, 3, P.earth.oak)
    bol.ellipse(36, 171, 4, 1, P.earth.dark)
    bol.shade().outline()
    # shadows under figures (drawn on the cobbles, before the figures)
    sh = c.layer("cast-shadows")
    for x, y, rx in ((54, 168, 15),):
        sh.ellipse(x + 6, y, rx, 3, P.stone.black)
    # the clerk sits behind the desk; the desk hides his legs
    clerk = actor("clerk", "58x70", flip=True)
    put(c, clerk, 278, 146, "qinara-clerk")
    desk = c.layer("clerk-desk")
    desk.poly([(218, 134), (314, 134), (320, 140), (212, 140)], P.earth.wood)   # desk top
    desk.rect(212, 140, 108, 3, P.earth.brown)
    desk.rect(214, 143, 106, 28, P.earth.dark)                                    # front panel
    desk.rect(216, 171, 5, 5, P.earth.dark)
    desk.shade().outline()
    drape = c.layer("desk-drape-qinara")
    drape.rect(246, 143, 46, 22, P.qinara.main)
    for x in range(246, 292, 6):
        drape.rect(x, 165, 4, 2, P.qinara.main)                                  # tasselled hem
    drape.rect(246, 143, 46, 2, P.qinara.dark)
    gear_sun(drape, 269, 154, 5, P.qinara.ivory)
    drape.ellipse(269, 154, 2, 2, P.qinara.main)
    drape.shade().outline()
    abacus = c.layer("counting-frame")
    abacus.frame(226, 120, 24, 15, P.qinara.lacquer)
    abacus.rect(227, 121, 22, 13, P.earth.parchment)
    for r, y in enumerate(range(122, 133, 3)):
        abacus.rect(227, y + 1, 22, 1, P.earth.brown)
        for b in range(4 + r % 2):
            bx = 228 + b * 3 + (8 if b > 1 else 0)
            abacus.rect(bx, y, 2, 2, P.qinara.main if (b + r) % 2 else P.qinara.ivory)
    abacus.outline()
    coins = c.layer("coin-stack")
    for i, h in enumerate((12, 8, 5)):
        x = 296 + i * 7
        for j in range(h):
            y = 133 - j * 2
            coins.rect(x, y, 6, 2, P.warm.orb_deep)
            coins.rect(x, y, 6, 1, P.warm.orb)
    coins.outline(P.earth.dark)
    ledger = c.layer("toll-ledger")
    ledger.poly([(258, 130), (282, 130), (286, 136), (254, 136)], P.earth.parchment_light)
    ledger.rect(269, 130, 1, 6, P.earth.oak)
    for y in (132, 134):
        ledger.rect(259, y, 8, 1, P.stone.mid).rect(272, y, 9, 1, P.stone.mid)
    ledger.outline(P.earth.dark)
    # foreground figures: guard at the left, the captain holding out papers, the soldier checking them
    # (espresso loses the small helmeted face below ~70 px wide, so the soldiers are drawn at 70x116)
    guard = actor("guard", "70x116", src="soldier2")
    captain = actor("captain", "84x124")   # espresso drew him to the hips: the frame crops him
    # the checking soldier is close to the viewer, cropped by the frame like the captain (a two-shot)
    if (ESP / "soldier.svg").exists():
        soldier = actor("soldier", "86x144")
        soldier_feet, soldier_eye = (192, 214), "left"
    else:                                              # same uniform as the guard, turned to the captain
        soldier = actor("soldier", "70x116", src="soldier2", flip=True)
        soldier_feet, soldier_eye = (182, 171), "left"
    # Ameron's tall, angular uniform cap instead of espresso's domed helmet (both soldiers match)
    put(c, ameron_cap(guard) if guard else guard, 56, 170, "ameron-guard", eye="right")
    put(c, captain, 124, 196, "feurian-captain")
    put(c, ameron_cap(soldier) if soldier else soldier, *soldier_feet, "ameron-soldier", eye=soldier_eye)
    return c


# ------------------------------------------------------------------------------------------------
# crisis-independence-high: Feuria stands isolated (the cloth storehouse)
# ------------------------------------------------------------------------------------------------
def independence_high():
    rnd = random.Random(33)
    c = Canvas(W, H)
    # dark timber interior (the darkest value)
    back = c.layer("plank-wall")
    back.rect(0, 0, W, 136, P.earth.darkest)
    for x in range(0, W, 9):
        back.rect(x + 1, 0, 7, 136, P.earth.dark if (x // 9) % 3 else mix(P.earth.dark, P.earth.darkest, 0.4))
        back.rect(x + 1, 0, 1, 136, mix(P.earth.dark, P.earth.leather, 0.5))
    beams = c.layer("roof-beams")
    beams.rect(0, 0, W, 8, P.earth.darkest)
    beams.rect(0, 8, W, 4, P.earth.leather).rect(0, 8, W, 1, P.earth.brown)
    for x in (4, 104, 204):
        beams.rect(x, 12, 8, 124, P.earth.leather).rect(x, 12, 2, 124, P.earth.brown)
        beams.poly([(x + 8, 12), (x + 26, 12), (x + 8, 30)], P.earth.leather)       # knee brace
    beams.shade().outline(P.earth.darkest)
    # high window, top-left: the light source of the shaft
    win = c.layer("high-window")
    win.rect(36, 18, 22, 16, P.sky.winter_light)
    win.rect(46, 18, 2, 16, P.earth.dark).rect(36, 25, 22, 2, P.earth.dark)
    win.frame(34, 16, 26, 20, P.earth.wood)
    win.outline(P.earth.darkest)
    # the open door on the right: empty quay, empty sea, pale sky (the brightest value)
    dx0, dy0, dx1, dy1 = 208, 40, 296, 140
    outside = c.layer("door-sky")
    outside.rect(dx0, dy0, dx1 - dx0, 58, P.sky.winter_light)
    outside.rect(dx0, dy0, dx1 - dx0, 14, P.sky.winter)
    outside.ellipse(262, 60, 16, 2, P.stone.bone)
    seaL = c.layer("door-empty-sea")
    seaL.rect(dx0, 98, dx1 - dx0, 22, P.water.shallow)
    seaL.rect(dx0, 98, dx1 - dx0, 1, P.water.sea)
    for x, y, n in ((228, 104, 10), (260, 108, 14), (240, 114, 8), (276, 102, 8)):
        seaL.rect(x, y, n, 1, P.water.foam)
    quay = c.layer("door-empty-quay")
    quay.poly([(dx0, 118), (dx1, 122), (dx1, dy1), (dx0, dy1)], P.stone.chalk)
    quay.rect(dx0, 118, dx1 - dx0, 1, P.stone.pale)
    quay.rect(266, 112, 6, 10, P.stone.dark).ellipse(269, 112, 4, 1.5, P.stone.mid)     # empty bollard
    quay.line(271, 120, 280, 126, P.earth.oak).line(280, 126, 292, 127, P.earth.oak)   # slack rope
    gull = c.layer("gull")
    gull.grid(["k...k", ".k.k.", "..k.."], 240, 70, {"k": P.stone.dark})
    door = c.layer("door-frame")
    door.rect(dx0 - 6, dy0 - 6, 6, dy1 - dy0 + 6, P.earth.leather)
    door.rect(dx1, dy0 - 6, 6, dy1 - dy0 + 6, P.earth.leather)
    door.rect(dx0 - 6, dy0 - 6, dx1 - dx0 + 12, 6, P.earth.leather)
    door.rect(dx0 - 6, dy0 - 6, 2, dy1 - dy0 + 6, P.earth.wood)
    door.shade().outline(P.earth.darkest)
    leaf = c.layer("door-leaf-open")                          # the door swung in against the wall
    leaf.poly([(dx1 + 6, dy0 - 4), (318, dy0 - 12), (318, dy1 + 6), (dx1 + 6, dy1)], P.earth.wood)
    for y in range(dy0, dy1, 6):
        leaf.line(dx1 + 7, y, 317, y - 4 + (y - dy0) // 12, P.earth.brown)
    leaf.rect(304, 86, 6, 3, P.stone.dark)
    leaf.shade().outline(P.earth.darkest)
    # racks along the back wall, filled with bolts of fine cloth, grey with dust
    racks = c.layer("cloth-racks")
    bolt_cols = [P.terrazone.lowmere, P.terrazone.hartmark, P.terrazone.franiona, P.green.leaf,
                 P.earth.parchment_light, P.aether.crystal_deep, P.warm.terracotta, P.season.blossom_deep]
    for y0 in (40, 70, 100):
        racks.rect(14, y0 + 22, 182, 3, P.earth.wood)
        racks.rect(14, y0 + 22, 182, 1, P.earth.oak)
    for x in (14, 104, 192):
        racks.rect(x, 36, 4, 100, P.earth.wood).rect(x, 36, 1, 100, P.earth.oak)
    racks.shade()
    bolts = c.layer("folded-cloth")
    for y0 in (40, 70, 100):
        shelf = y0 + 22
        x = 20
        while x < 190:
            if 99 <= x < 110:
                x = 110
                continue
            w = rnd.choice((12, 14, 16, 18))
            if x < 104 and x + w > 102:
                w = 102 - x
                if w < 8:
                    x = 110
                    continue
            if x + w > 191:
                w = 191 - x
                if w < 8:
                    break
            n = rnd.randint(4, 7)
            main = rnd.choice(bolt_cols)
            for k in range(n):                                  # folded lengths, 3px each
                col = main if rnd.random() < 0.7 else rnd.choice(bolt_cols)
                yy = shelf - 3 * (k + 1)
                lean = 1 if (k % 2 and rnd.random() < 0.5) else 0
                bolts.rect(x + lean, yy, w, 2, col)
                bolts.rect(x + lean, yy + 2, w, 1, darker(col, 0.7))
                bolts.dot(x + lean + w - 1, yy, darker(col, 0.85))
            top = shelf - 3 * n
            bolts.rect(x + 1, top, w - 2, 1, mix(P.stone.chalk, P.earth.tan, 0.3))   # dust on top
            x += w + 2
    bolts.outline(P.earth.darkest)
    # moth holes on some lengths of cloth
    holes = c.layer("moth-holes")
    for (x, y), col in list(bolts.px.items()):
        if col != P.earth.darkest and rnd.random() < 0.006:
            holes.dot(x, y, P.earth.darkest)
    # floor: worn planks
    floor = c.layer("floor-planks")
    floor.rect(0, 136, W, 44, P.earth.dark)
    y = 136
    for i, h in enumerate((3, 4, 5, 6, 8, 9, 10)):
        floor.rect(0, y, W, 1, P.earth.darkest)
        for x in range((i * 23) % 40, W, 40 + i * 6):
            floor.rect(x, y, 1, h, P.earth.darkest)
        y += h
    door_spill = c.layer("door-light-spill")
    door_spill.poly([(dx0, 137), (dx1, 137), (dx1 + 10, 180), (dx0 - 40, 180)], P.earth.oak)
    for (x, yy) in list(door_spill.px):
        if floor.px.get((x, yy)) == P.earth.darkest:
            door_spill.px[(x, yy)] = P.earth.wood
    # bales of unsold cloth piled on the floor (wrapped in sacking, roped)
    bales = c.layer("cloth-bales")
    for x, y, w, h in ((8, 118, 46, 30), (40, 128, 44, 30), (2, 146, 50, 32), (150, 134, 52, 30),
                       (158, 108, 34, 26)):
        bale(bales, x, y, w, h)
    bales.shade().outline()
    drape = c.layer("fine-cloth-draped")                       # a length of fine cloth over a bale
    drape.poly([(154, 132), (186, 132), (187, 156), (153, 157)], P.terrazone.lowmere)
    drape.line(162, 136, 161, 156, darker(P.terrazone.lowmere, 0.8))
    drape.line(176, 136, 177, 156, darker(P.terrazone.lowmere, 0.8))
    drape.rect(154, 132, 32, 2, lighter(P.terrazone.lowmere))
    drape.line(156, 140, 184, 140, P.terrazone.lowmere_trim)
    drape.line(156, 144, 184, 144, P.terrazone.lowmere_trim)
    drape.shade().outline()
    # the shaft of light from the high window, falling across the racks onto the floor
    shaft = c.layer("light-shaft")
    poly = [(36, 34), (58, 34), (172, 180), (118, 180)]
    tmp = c.layer("_shaft_mask")
    tmp.poly(poly, "#000000")
    mask = set(tmp.px)
    c.layers.remove(tmp)
    for (x, yy) in mask:
        col = None
        for l in reversed(c.layers):
            if l is shaft:
                continue
            if (x, yy) in l.px:
                col = l.px[(x, yy)]
                break
        if col:
            shaft.dot(x, yy, mix(col, P.earth.parchment_light, 0.28))
    motes = c.layer("dust-motes")
    for _ in range(40):
        t = rnd.random()
        x = 40 + t * 104 + rnd.randint(-6, 18)
        yy = 36 + t * 140
        if (int(x), int(yy)) in mask:
            motes.dot(x, yy, P.earth.parchment_light)
    moths = c.layer("moths")
    for mx, my in ((74, 76), (98, 66), (92, 104), (60, 52), (118, 120)):
        moths.grid(["ww.ww", ".wkw.", "..k.."], mx, my, {"w": P.stone.bone, "k": P.earth.oak})
    cobweb = c.layer("cobwebs")
    for i in range(0, 16, 4):
        cobweb.line(12, 12 + i, 12 + 16 - i, 12, P.stone.pale)
    cobweb.line(12, 12, 26, 26, P.stone.pale)
    for i in range(0, 12, 4):
        cobweb.line(212, 12 + i, 212 - 12 + i, 12, P.stone.pale)
    # the weaver sits on a bale in the doorway light, looking out at the empty sea
    seat = c.layer("weaver-bale")
    bale(seat, 206, 152, 46, 24)
    seat.shade().outline()
    weaver = actor("weaver", "74x90")
    put(c, weaver, 230, 174, "weaver")
    return c


if __name__ == "__main__":
    which = sys.argv[1:] or ["low", "high"]
    OUT.mkdir(parents=True, exist_ok=True)
    if "low" in which:
        print(independence_low().save(OUT / "crisis-independence-low.svg"))
    if "high" in which:
        print(independence_high().save(OUT / "crisis-independence-high.svg"))
