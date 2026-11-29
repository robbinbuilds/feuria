#!/usr/bin/env python3
"""trouble-raw-materials-good / trouble-raw-materials-bad (brief List F, year 3).

Qinara controls the crystal every aether tool needs.
  good: a Feurian crystal mine in a hillside, carts of clear crystal, a cutting school beside it.
  bad:  the cutting workshop where everyone waits around an empty crate; on the wall a calendar of
        scratched tally marks; through the window a ship in Qinara's colour at anchor offshore, not unloading.
Same viewpoint (the hillside mine on the left, the open-fronted cutting school on the right, the sea
behind); only what changed differs.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/troubles/troubles-4_raw.py [good|bad|both]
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

HORIZON = 84
YARD = 128                 # top of the yard
SX0, SX1 = 154, 308        # back wall of the cutting school
EAVE = 66
FLOOR = 142                # the school's floor line
WIN = (210, 74, 46, 36)    # window in the back wall: x, y, w, h
PORTAL = (34, 80, 42, 42)  # mine mouth: x, y, w, h


def figure(name, w, h, chibi=True, flip=False, tag=""):
    src = ESP / f"{name}.svg"
    dst = WORK / f"rm_{name}{tag}_{w}x{h}.svg"
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        cmd = [PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst),
               "--size", f"{w}x{h}", "--fit", "contain", "--name", name]
        if chibi:
            cmd.append("--chibi")
        subprocess.run(cmd, check=True, capture_output=True)
    s = sprite(dst)
    return s.flipped() if flip else s


def crystal(l, x, y, h, col=P.aether.light):
    """A small upright crystal: pointed hexagon lit on the left."""
    w = max(2, h // 2)
    l.poly([(x, y), (x + w / 2, y - h), (x + w, y)], col)
    l.rect(x, y - h // 2, 1, h // 2, P.aether.glow)
    l.dot(int(x + w / 2), y - h + 1, P.aether.glow)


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


# --- hand retouches on espresso figures (sprite coords, before flipping) --------------------------
def _owner(spr, pt):
    return next((k for k, v in spr.parts.items() if pt in v), None)


def setpx(spr, pts, col, part=None):
    """Paint pixels; they stay in the part that owns them unless `part` is given."""
    for pt in pts:
        own = _owner(spr, pt)
        if part is not None and own is not None and own != part:
            del spr.parts[own][pt]
            own = None
        spr.parts.setdefault(part or own or "retouch", {})[pt] = col


def delpx(spr, pts):
    for pt in pts:
        for v in spr.parts.values():
            v.pop(pt, None)


def recolor_box(spr, x0, y0, x1, y1, mapping, parts=None):
    for k, v in spr.parts.items():
        if parts is not None and k not in parts:
            continue
        for pt, col in list(v.items()):
            if x0 <= pt[0] <= x1 and y0 <= pt[1] <= y1 and col in mapping:
                v[pt] = mapping[col]


def retouch_miner(spr):
    """Iron helmet with a lit lamp (espresso left the dome skin-coloured) and a lit face strip with an
    eye under the brim. Miner faces right."""
    lamp = {"#efe3c8": P.warm.orb_glow, "#bab19c": P.warm.orb, "#bcbab3": P.warm.orb}
    recolor_box(spr, 36, 8, 39, 12, lamp)
    recolor_box(spr, 24, 4, 39, 13, {
        "#e9b28c": P.stone.mid, "#b58a6d": P.stone.dark, "#bcbab3": P.stone.light, "#bab19c": P.stone.light,
        "#6e4630": P.stone.dark, "#8c6a45": P.stone.light, "#6d5235": P.stone.dark, "#553625": P.stone.black})
    recolor_box(spr, 24, 14, 39, 14, {"#b58a6d": P.stone.dark, "#e9b28c": P.stone.mid})
    for (x, y) in ((28, 6), (27, 7), (26, 8), (29, 5)):          # top-left glint on the dome
        if _owner(spr, (x, y)) and spr.parts[_owner(spr, (x, y))][(x, y)] != P.ink.outline:
            setpx(spr, [(x, y)], P.stone.pale)
    setpx(spr, [(x, 17) for x in range(30, 39)], P.skin.warm, "face")         # shade under the brim
    setpx(spr, [(x, 18) for x in range(29, 39)], P.skin.mid, "face")
    setpx(spr, [(x, 19) for x in range(28, 40)], P.skin.mid, "face")          # x39 = nose
    setpx(spr, [(39, 18), (40, 19), (39, 20)], P.ink.outline, "outline")
    setpx(spr, [(28, 20), (29, 20)], P.skin.warm, "face")                     # old eye at the ear
    spr.parts.pop("eye", None)
    setpx(spr, [(35, 18)], P.stone.bone, "eye")
    setpx(spr, [(36, 18)], P.ink.outline, "eye")


def retouch_cutter(spr):
    """Keep espresso's eye, add a brow and a mouth, and pull the long flat jaw back into a profile
    (nose, lips, chin receding to the neck). Cutter faces right before flipping."""
    hair, edge = "#6d5235", "#bf977c"
    setpx(spr, [(35, 12), (36, 12)], hair, "brow")
    setpx(spr, [(37, 18)], P.skin.deep, "mouth")
    setpx(spr, [(38, 18), (38, 19), (38, 20), (37, 21), (36, 22)], P.ink.outline, "outline")
    setpx(spr, [(37, 19), (37, 20), (36, 21), (35, 22)], edge, "face")
    setpx(spr, [(x, 23) for x in range(30, 36)], P.ink.outline, "outline")
    delpx(spr, [(39, 18), (39, 19), (39, 20), (38, 21), (39, 21), (37, 22), (38, 22), (39, 22),
                (36, 23), (37, 23), (38, 23)] + [(x, 24) for x in range(33, 38)])


# ------------------------------------------------------------------------------------------------
def sky_sea(c, bad):
    s = c.layer("sky")
    for (y0, y1, col) in ((0, 20, P.sky.summer_light), (20, 50, mix(P.sky.summer_light, P.sky.spring_light, 0.5)),
                          (50, HORIZON, P.sky.spring_light)):
        s.rect(0, y0, 320, y1 - y0, col)
    cl = c.layer("clouds")
    for (x, y, w) in ((120, 18, 50), (226, 30, 64), (178, 52, 34)):
        cl.rect(x, y, w, 4, P.sky.winter_light)
        cl.rect(x + 8, y - 3, w - 22, 3, P.season.snow)
        cl.rect(x + 4, y + 4, w - 6, 1, P.sky.winter)
    sea = c.layer("sea")
    sea.rect(0, HORIZON, 320, YARD - HORIZON, P.water.sea)
    sea.rect(0, HORIZON, 320, 2, P.water.shallow)
    rnd = random.Random(2)
    for _ in range(34):
        x, y = rnd.randrange(0, 320), rnd.randrange(HORIZON + 4, YARD)
        sea.rect(x, y, rnd.randrange(3, 8), 1, P.water.shallow)
    sea.rect(0, YARD - 6, 320, 6, P.water.shallow)
    sea.rect(0, YARD - 3, 320, 1, P.water.foam)
    gulls = c.layer("gulls")
    for (x, y) in ((270, 90), (282, 82), (140, 66)):
        gulls.dot(x, y, P.stone.bone).dot(x + 1, y - 1, P.stone.bone).dot(x + 2, y, P.stone.bone)
        gulls.dot(x + 3, y - 1, P.stone.bone).dot(x + 4, y, P.stone.bone)
    if bad:
        ship = figure("ship", 46, 34, chibi=False)
        cx, cy = 37, 16                                   # Qinara's ivory gear-sun on the main sail
        setpx(ship, [(cx + dx, cy + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
              + [(cx, cy - 2), (cx, cy + 2), (cx - 2, cy), (cx + 2, cy)], P.qinara.ivory, "gear-sun-disc")
        setpx(ship, [(cx, cy)], P.qinara.main, "gear-sun-disc")
        c.place(ship, WIN[0] + WIN[2] // 2 + 2, 104, prefix="qinara-ship", anchor="feet")
        an = c.layer("qinara-ship-anchor-chain")
        an.line(WIN[0] + 12, 101, WIN[0] + 8, 108, P.stone.black)
        an.rect(WIN[0] + 6, 108, 4, 1, P.water.foam)
        w = c.layer("qinara-ship-wake")
        w.rect(WIN[0] + 8, 105, 36, 1, P.water.foam)


def hillside(c):
    h = c.layer("hillside")
    h.poly([(0, 26), (30, 20), (62, 30), (96, 46), (124, 70), (146, 96), (156, YARD + 4), (0, YARD + 4)],
           P.earth.brown)
    h.poly([(0, 26), (30, 20), (62, 30), (96, 46), (124, 70), (118, 72), (90, 52), (60, 38), (30, 30), (0, 34)],
           P.green.leaf)                                               # grassy brow
    for (x, y, w) in ((10, 60, 18), (92, 74, 14), (16, 104, 12), (110, 100, 16), (84, 116, 10)):
        h.rect(x, y, w, 2, P.earth.rust)                                # rock strata
        h.rect(x + 2, y - 1, w - 6, 1, P.earth.wood)
    h.shade()
    g = c.layer("hill-grass")
    rnd = random.Random(6)
    for _ in range(30):
        x = rnd.randrange(0, 110)
        y = rnd.randrange(30, 60)
        g.dot(x, y, P.green.field).dot(x + 1, y - 1, P.green.field)
    t = c.layer("hill-pines")
    for (x, y, hh) in ((8, 30, 16), (22, 26, 20), (44, 30, 14), (66, 38, 16)):
        t.poly([(x - 5, y), (x, y - hh), (x + 5, y)], P.green.forest)
        t.poly([(x, y - hh), (x + 5, y), (x, y)], P.green.forest_dark)
        t.rect(x, y, 1, 3, P.earth.leather)
    t.outline()


def mine(c, bad):
    x, y, w, h = PORTAL
    m = c.layer("mine-mouth")
    m.rect(x + 4, y + 6, w - 8, h - 6, P.stone.black)
    m.ellipse(x + w / 2, y + 7, w / 2 - 4, 6, P.stone.black)
    if not bad:
        m.ellipse(x + w / 2, y + h - 6, 11, 5, mix(P.stone.black, P.warm.orb_deep, 0.35))   # lamp-light on the tunnel floor
        m.ellipse(x + w / 2, y + h - 5, 6, 3, mix(P.stone.black, P.warm.orb_deep, 0.6))
    fr = c.layer("mine-timbers")
    fr.rect(x, y + 4, 5, h - 4, P.earth.wood).rect(x + w - 5, y + 4, 5, h - 4, P.earth.wood)
    fr.rect(x - 3, y, w + 6, 6, P.earth.oak)
    fr.rect(x - 3, y, w + 6, 1, P.earth.tan)
    fr.shade().outline()
    if bad:
        pl = c.layer("mine-boards")
        for (yy, tilt) in ((y + 12, 3), (y + 22, -2), (y + 32, 2)):
            pl.poly([(x + 2, yy), (x + w - 2, yy + tilt), (x + w - 2, yy + tilt + 4), (x + 2, yy + 4)], P.earth.wood)
            pl.dot(x + 6, yy + 1, P.stone.light).dot(x + w - 7, yy + tilt + 1, P.stone.light)
        pl.shade().outline()
    else:
        la = c.layer("mine-lamp")
        la.rect(x + w - 12, y + 6, 1, 4, P.stone.black)
        la.ellipse(x + w - 12, y + 12, 3, 3, P.warm.orb)
        la.dot(x + w - 13, y + 11, P.warm.orb_glow)
        la.outline()


def rails(c):
    r = c.layer("mine-rails")
    x, y, w, h = PORTAL
    pts = [(x + w // 2, y + h), (60, 132), (70, 146), (88, 162), (108, 180)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(0, steps, 3):
            px = x0 + (x1 - x0) * i / steps
            py = y0 + (y1 - y0) * i / steps
            half = 5 + (py - (y + h)) / 8
            r.rect(px - half - 1, py, 2 * half + 3, 2, P.earth.leather)      # sleepers
    for side in (-1, 1):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            h0 = 5 + (y0 - (y + h)) / 8
            h1 = 5 + (y1 - (y + h)) / 8
            r.line(x0 + side * h0, y0, x1 + side * h1, y1, P.stone.light)


def yard(c):
    g = c.layer("yard")
    g.poly([(0, YARD), (150, YARD), (320, YARD - 2), (320, 180), (0, 180)], P.earth.tan)
    g.rect(0, 166, 320, 14, P.earth.oak)
    rnd = random.Random(12)
    for _ in range(40):
        x, y = rnd.randrange(0, 320), rnd.randrange(YARD + 2, 178)
        g.rect(x, y, 2, 1, P.earth.oak if y < 166 else P.earth.wood)
    sh = c.layer("shore-rocks")
    for (x, y, w) in ((134, YARD + 1, 10), (146, YARD - 1, 7), (314, YARD, 9)):
        sh.ellipse(x, y, w / 2, w / 3, P.stone.light)
    sh.shade().outline()


def school(c, bad):
    wx, wy, ww, wh = WIN
    wl = c.layer("school-back-wall")
    wl.rect(SX0, EAVE, SX1 - SX0, FLOOR - EAVE, P.earth.wood)
    for k in range(SX0, SX1, 7):
        wl.rect(k, EAVE, 1, FLOOR - EAVE, P.earth.brown)              # vertical boards
    wl.rect(SX0, EAVE, SX1 - SX0, 6, darker(P.earth.wood, 0.7))         # shadow under the roof
    wl.erase(wx, wy, ww, wh)                                            # the window opening
    wl.shade(0.9)
    fr = c.layer("school-window-frame")
    fr.frame(wx - 2, wy - 2, ww + 4, wh + 4, P.earth.leather)
    fr.frame(wx - 1, wy - 1, ww + 2, wh + 2, P.earth.oak)
    fr.rect(wx - 3, wy + wh + 1, ww + 6, 2, P.earth.tan)                # sill
    fl = c.layer("school-floor")
    fl.rect(SX0 - 4, FLOOR, SX1 - SX0 + 10, 6, P.stone.light)
    for k in range(SX0, SX1 + 4, 12):
        fl.rect(k, FLOOR, 1, 6, P.stone.mid)
    fl.rect(SX0 - 4, FLOOR + 5, SX1 - SX0 + 10, 1, P.stone.mid)
    # wall board: good shows a facet-cutting diagram, bad a calendar of scratched tally marks
    bx, by, bw, bh = 160, 72, 44, 28
    bd = c.layer("wall-board")
    bd.rect(bx, by, bw, bh, P.earth.parchment)
    bd.frame(bx, by, bw, bh, P.earth.leather)
    bd.dot(bx + bw // 2, by - 2, P.stone.black).line(bx + 4, by, bx + bw // 2, by - 2, P.stone.black)
    bd.line(bx + bw // 2, by - 2, bx + bw - 5, by, P.stone.black)
    bd.outline()
    mk = c.layer("wall-board-tally-marks" if bad else "wall-board-facet-diagram")
    ink = P.ink.newspaper
    if bad:
        for row in range(3):                                  # weeks of waiting, scratched in fives
            yy = by + 3 + row * 8
            groups = 4 if row < 2 else 3
            for gi in range(groups):
                gx = bx + 3 + gi * 10
                for k in range(4):
                    mk.rect(gx + k * 2, yy, 1, 6, ink)
                mk.line(gx - 1, yy + 5, gx + 7, yy + 1, P.crisis.red_dark)
    else:
        cx, cy = bx + 14, by + 13
        mk.poly([(cx - 8, cy), (cx - 4, cy - 8), (cx + 4, cy - 8), (cx + 8, cy), (cx, cy + 9)], P.aether.light)
        mk.line(cx - 4, cy - 8, cx, cy + 9, P.aether.crystal_deep).line(cx + 4, cy - 8, cx, cy + 9, P.aether.crystal_deep)
        mk.line(cx - 8, cy, cx + 8, cy, P.aether.crystal_deep)
        sk = c.layer("wall-board-facet-sketches")       # small cut shapes, not writing
        ox, oy = bx + 27, by + 4
        sk.grid(["..x..", ".x.x.", "x...x", ".x.x.", "..x.."], ox, oy, {"x": ink})          # rhombus
        sk.grid(["xxxxx", "x...x", ".x.x.", "..x.."], ox + 8, oy + 1, {"x": ink})          # brilliant
        sk.grid([".xxx.", "x...x", "x...x", ".xxx."], ox, oy + 10, {"x": ink})             # cabochon
        sk.grid(["..x..", ".x.x.", ".x.x.", "xxxxx"], ox + 8, oy + 10, {"x": ink})         # point
        sk.dot(ox + 2, oy + 2, P.aether.crystal).dot(ox + 10, oy + 2, P.aether.crystal)
    # shelf of cut crystals
    sh = c.layer("shelf")
    for yy in (88, 102):
        sh.rect(264, yy, 34, 3, P.earth.oak)
        sh.rect(264, yy, 34, 1, P.earth.tan)
        sh.rect(266, yy + 3, 2, 3, P.earth.leather).rect(294, yy + 3, 2, 3, P.earth.leather)
    sh.shade().outline()
    if not bad:
        cr = c.layer("shelf-crystals")
        for (xx, yy, hh, col) in ((267, 88, 8, P.aether.light), (274, 88, 6, P.aether.crystal),
                                  (281, 88, 9, P.aether.light), (289, 88, 5, P.aether.glow),
                                  (268, 102, 6, P.aether.crystal), (277, 102, 8, P.aether.light),
                                  (286, 102, 6, P.aether.light)):
            crystal(cr, xx, yy, hh, col)
        cr.outline(P.aether.crystal_deep)
    else:
        du = c.layer("shelf-dust")
        du.rect(268, 87, 6, 1, P.earth.tan).rect(284, 101, 5, 1, P.earth.tan)
    # workbench along the back wall
    bn = c.layer("workbench")
    bn.rect(SX0 + 4, 118, SX1 - SX0 - 8, 5, P.earth.oak)
    bn.rect(SX0 + 4, 118, SX1 - SX0 - 8, 1, P.earth.tan)
    for lx in (SX0 + 8, SX0 + 70, SX1 - 12):
        bn.rect(lx, 123, 3, FLOOR - 123, P.earth.leather)
    bn.rect(SX0 + 8, 134, SX1 - SX0 - 18, 2, P.earth.leather)
    bn.shade().outline()
    tl = c.layer("bench-tools")
    tl.rect(172, 115, 9, 3, P.stone.mid).rect(175, 113, 3, 2, P.stone.dark)          # grinding wheel block
    tl.ellipse(196, 113, 5, 5, P.stone.light).ellipse(196, 113, 2, 2, P.stone.dark)   # cutting wheel
    tl.rect(196, 117, 1, 1, P.stone.dark)
    tl.rect(280, 116, 10, 2, P.earth.leather).rect(288, 114, 2, 2, P.stone.light)     # chisel
    tl.outline()
    if not bad:
        bc = c.layer("bench-crystals")
        for (xx, hh, col) in ((206, 7, P.aether.light), (212, 5, P.aether.crystal), (244, 8, P.aether.light),
                              (252, 6, P.aether.glow), (262, 7, P.aether.crystal)):
            crystal(bc, xx, 118, hh, col)
        bc.outline(P.aether.crystal_deep)
    # roof and front posts
    rf = c.layer("school-roof")
    rf.poly([(SX0 - 14, EAVE + 2), (SX0 + 2, 46), (SX1 + 2, 46), (SX1 + 12, EAVE + 2)], P.terrazone.lowmere)
    for k in range(0, 5):
        yy = 49 + k * 4
        rf.line(SX0 + 2 - k * 3, yy, SX1 + 4 + k * 2, yy, darker(P.terrazone.lowmere, 0.8))
    rf.rect(SX0 + 2, 46, SX1 - SX0, 2, lighter(P.terrazone.lowmere, 1.15))
    rf.rect(SX0 - 14, EAVE, SX1 - SX0 + 26, 3, P.earth.leather)
    rf.outline()
    po = c.layer("school-posts")
    for px in (SX0 - 8, 230, SX1 + 4):
        po.rect(px, EAVE + 3, 4, FLOOR + 6 - EAVE - 3, P.earth.oak)
        po.rect(px, EAVE + 3, 1, FLOOR + 6 - EAVE - 3, P.earth.tan)
    po.shade().outline()
    sg = c.layer("school-sign")
    sg.line(SX0 + 4, EAVE + 3, SX0 + 4, EAVE + 7, P.stone.black).line(SX0 + 20, EAVE + 3, SX0 + 20, EAVE + 7, P.stone.black)
    sg.rect(SX0 + 1, EAVE + 7, 23, 13, P.terrazone.lowmere_trim)
    sg.frame(SX0 + 1, EAVE + 7, 23, 13, P.earth.leather)
    sg.poly([(SX0 + 7, EAVE + 13), (SX0 + 10, EAVE + 9), (SX0 + 15, EAVE + 9), (SX0 + 18, EAVE + 13),
             (SX0 + 12, EAVE + 18)], P.aether.crystal)
    sg.dot(SX0 + 10, EAVE + 11, P.aether.glow).dot(SX0 + 11, EAVE + 10, P.aether.glow)
    sg.outline()


def crate(c, bad, x, y):
    """The big crystal crate in the yard, front centre."""
    w, h = 40, 20
    sd = c.layer("crate-shadow")
    sd.rect(x + 4, y, w, 3, darker(P.earth.tan, 0.8))
    if bad:
        lid = c.layer("crate-lid")                                        # leaning against the side
        lid.poly([(x + w + 1, y), (x + w + 4, y - h - 4), (x + w + 9, y - h - 3), (x + w + 7, y)], P.earth.wood)
        lid.line(x + w + 2, y - 4, x + w + 7, y - h, P.earth.leather)
        lid.shade().outline()
    cb = c.layer("crate-back")
    cb.rect(x, y - h - 4, w, 5, P.earth.leather)
    cb.outline()
    if not bad:
        cc = c.layer("crate-crystals")
        rnd = random.Random(3)
        for k in range(14):
            xx = x + 2 + k * 2.6
            hh = rnd.randrange(5, 13)
            crystal(cc, int(xx), y - h + 2 - rnd.randrange(0, 3), hh,
                    (P.aether.light, P.aether.crystal, P.aether.glow, P.aether.light)[k % 4])
        cc.outline(P.aether.crystal_deep)
    else:
        e = c.layer("crate-empty-inside")
        e.rect(x + 2, y - h - 1, w - 4, 3, P.earth.darkest)
        e.dot(x + 12, y - h, P.aether.crystal_deep)                       # one chip left
    cf = c.layer("crate-front")
    cf.rect(x, y - h, w, h, P.earth.wood)
    for k in (y - h + 6, y - h + 13):
        cf.rect(x, k, w, 1, P.earth.brown)
    cf.rect(x, y - h, 3, h, P.earth.oak).rect(x + w - 3, y - h, 3, h, P.earth.oak)
    cf.line(x + 3, y - 1, x + w - 4, y - h, P.earth.oak)
    cf.rect(x, y - h, w, 1, P.earth.tan)
    cf.rect(x + w // 2 - 3, y - h + 7, 7, 5, P.terrazone.lowmere_trim)  # stencilled crystal mark
    cf.dot(x + w // 2, y - h + 8, P.aether.crystal_deep).rect(x + w // 2 - 1, y - h + 9, 3, 2, P.aether.crystal_deep)
    cf.shade().outline()
    if not bad:
        gl = c.layer("crate-glow")
        for (dx, dy) in ((4, -26), (14, -34), (26, -30), (34, -24), (20, -38)):
            gl.dot(x + dx, y + dy, P.aether.glow)


def mine_cart(c, bad, x, y):
    cart = figure("cart", 50, 34, chibi=False)
    if bad:      # the same cart, emptied: no heap above the rim, a dark empty tub inside it
        cart.parts["tub"] = cart.parts.pop("blue crystal")
        delpx(cart, [p for v in cart.parts.values() for p in v if p[1] <= 6])
        for (px, py) in [p for v in cart.parts.values() for p in v if 7 <= p[1] <= 9]:
            own = _owner(cart, (px, py))
            if own == "outline" and py > 7:
                continue
            col = P.ink.outline if py == 7 else (P.earth.leather if py == 8 else P.earth.darkest)
            setpx(cart, [(px, py)], col, "outline" if py == 7 else "tub-empty-inside")
    sh = c.layer("mine-cart-shadow")
    sh.ellipse(x + 2, y, 20, 2, darker(P.earth.tan, 0.8))
    c.place(cart, x, y, prefix="mine-cart", anchor="feet")


def people(c, bad):
    sh = c.layer("figure-shadows")
    if bad:
        cast = [("sitter", 62, 74, 172, 166, False, "waiting-cutter-sitting"),
                ("waiter", 58, 96, 286, 172, True, "waiting-cutter-standing")]
    else:
        cast = [("miner", 86, 82, 112, 170, False, "miner-with-barrow"),
                ("cutter2", 58, 96, 274, 172, True, "crystal-cutter")]
    for (nm, w, h, x, y, fl, role) in cast:
        sh.ellipse(x + 2, y, w // 4 + 2, 2, darker(P.earth.oak if y > 166 else P.earth.tan, 0.8))
    for (nm, w, h, x, y, fl, role) in cast:
        spr = figure(nm, w, h)
        if nm == "miner":
            retouch_miner(spr)
        elif nm == "cutter2":
            retouch_cutter(spr)
        if fl:
            spr = spr.flipped()
        c.place(spr, x, y, prefix=role, anchor="feet")


def build(bad):
    c = Canvas(320, 180)
    sky_sea(c, bad)
    hillside(c)
    mine(c, bad)
    yard(c)
    rails(c)
    school(c, bad)
    mine_cart(c, bad, 66, 140)
    crate(c, bad, 198, 164)
    people(c, bad)
    name = "trouble-raw-materials-bad" if bad else "trouble-raw-materials-good"
    return c.save(OUT / f"{name}.svg")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    for flag in (["good", "bad"] if which == "both" else [which]):
        print(build(flag == "bad"))
