#!/usr/bin/env python3
"""trouble-ageing-good / trouble-ageing-bad (brief List F, year 4).

The villages grow old as the young leave.
  good: a village school with children in the yard, an elder teaching a craft at a bench outside.
  bad:  the same school boarded up, one old man on the bench, a road sign pointing to the city,
        a young figure walking away.
Same viewpoint and composition (school left, bench front-right, road to the far town on the right);
only what changed differs.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/troubles/troubles-6_ageing.py [good|bad|both]
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, Sprite, sprite, darker, lighter, mix  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "troubles" / "troubles-6"
ESP = WORK / "esp"
OUT = ROOT / "feuria_art" / "out" / "troubles"
WORK.mkdir(parents=True, exist_ok=True)

HORIZON = 92
SCHOOL = (40, 70, 144, 62)      # x, y, w, h of the school wall (below the roof)
BENCH = (184, 150, 66)          # x, seat y, width


def figure(name, fallback, w, h, flip=False):
    """espresso SVG -> Feuria chibi pixel sprite sized w x h (cached in WORK)."""
    src = ESP / f"{name}.svg"
    if not src.exists():
        src = ROOT / "sprites" / "batch10" / "body" / f"{fallback}.svg"
    dst = WORK / f"ag_{name}_{w}x{h}.svg"
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        subprocess.run([PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst),
                        "--size", f"{w}x{h}", "--fit", "contain", "--chibi", "--name", name],
                       check=True, capture_output=True)
    s = sprite(dst)
    return s.flipped() if flip else s


# --- landscape --------------------------------------------------------------------------------
def sky(c, bad):
    s = c.layer("sky")
    top, low = (P.sky.winter, P.sky.winter_light) if bad else (P.sky.spring, P.sky.spring_light)
    s.rect(0, 0, 320, HORIZON, top)
    s.rect(0, 52, 320, HORIZON - 52, low)
    s.dither(0, 40, 320, 12, low, 0.35)
    cl = c.layer("clouds")
    col = P.stone.chalk if bad else P.stone.bone
    for cx, cy, rx in ((200, 22, 18), (222, 18, 12), (120, 14, 14), (286, 34, 10)):
        cl.ellipse(cx, cy, rx, rx * 0.4, col)
    if bad:  # a low heavy band of cloud
        cl.rect(0, 30, 320, 5, P.stone.chalk)
    cl.shade(0.95)


def far_land(c, bad):
    h = c.layer("far-hills")
    h.poly([(0, 78), (40, 70), (90, 76), (150, 66), (210, 74), (260, 70), (320, 76), (320, 96), (0, 96)],
           P.sky.mountain_far if bad else P.green.greywood_light)
    h.poly([(0, 86), (60, 80), (130, 86), (200, 80), (320, 84), (320, 96), (0, 96)],
           P.green.greywood if bad else P.green.leaf)
    t = c.layer("far-town")                      # the city the road leads to, small on the horizon
    base = 86
    for x, w, hh in ((270, 8, 10), (279, 6, 16), (286, 10, 8), (297, 5, 19), (303, 9, 11)):
        t.rect(x, base - hh, w, hh, P.sky.mountain_far_dark)
        t.poly([(x - 1, base - hh), (x + w / 2, base - hh - 5), (x + w + 1, base - hh)], P.sky.mountain_far_dark)
    if bad:
        for x, y in ((281, 76), (299, 72), (306, 80), (273, 80)):
            t.dot(x, y, P.warm.orb)              # the city's lit windows, calling
    ff = c.layer("far-fields")
    ff.rect(0, HORIZON, 320, 180 - HORIZON, P.green.moss if bad else P.green.field)
    for y, col in ((96, P.green.greywood if bad else P.green.field_light), (104, P.green.moss if bad else P.green.leaf)):
        ff.rect(0, y, 320, 2, col)
    if not bad:
        ff.dither(0, HORIZON, 320, 6, P.green.field_light, 0.3)


def road(c, bad):
    r = c.layer("road")
    pts = [(254, HORIZON - 4), (259, HORIZON - 4), (276, 112), (300, 140), (320, 160), (320, 180),
           (262, 180), (274, 150), (262, 118)]
    r.poly(pts, P.earth.oak if bad else P.earth.tan)
    r.line(258, 92, 270, 112, darker(P.earth.tan if not bad else P.earth.oak, 0.88))
    r.line(270, 120, 290, 148, darker(P.earth.tan if not bad else P.earth.oak, 0.88))
    r.shade(0.92)


def tree(c, bad):
    tr = c.layer("tree-trunk")
    tr.poly([(4, 180), (24, 180), (20, 110), (22, 60), (12, 60), (10, 110)], P.earth.leather)
    tr.line(18, 70, 40, 34, P.earth.leather).line(19, 70, 41, 34, P.earth.leather)
    tr.line(14, 66, 0, 40, P.earth.leather).line(15, 66, 1, 40, P.earth.leather)
    tr.line(20, 50, 30, 8, P.earth.leather)
    tr.shade().outline(P.earth.darkest)
    lv = c.layer("tree-leaves")
    if bad:
        for x0, y0, x1, y1 in ((40, 34, 52, 22), (40, 34, 46, 14), (1, 40, 4, 22), (30, 8, 38, 0),
                               (30, 8, 22, 0), (46, 14, 56, 10)):
            lv.line(x0, y0, x1, y1, P.earth.leather)
        for x, y in ((50, 23), (45, 15), (37, 1), (3, 25), (55, 11)):
            lv.dot(x, y, P.season.leaf_brown)
        lv.outline(P.earth.darkest)
    else:
        for cx, cy, rx, ry in ((24, 20, 30, 20), (46, 32, 20, 14), (4, 40, 16, 14), (34, 4, 24, 12)):
            lv.ellipse(cx, cy, rx, ry, P.green.forest)
        for cx, cy, rx, ry in ((22, 14, 20, 12), (44, 26, 12, 8), (6, 34, 10, 8)):
            lv.ellipse(cx, cy, rx, ry, P.green.leaf)
        for x, y in ((14, 8), (30, 18), (44, 22), (6, 30), (24, 26)):
            lv.dot(x, y, P.season.blossom).dot(x + 1, y + 1, P.season.blossom_deep)
        lv.shade().outline(P.green.forest_dark)


# --- the school -------------------------------------------------------------------------------
def school(c, bad):
    x, y, w, h = SCHOOL
    wall = c.layer("school-wall")
    wall.rect(x, y, w, h, mix(P.earth.parchment, P.stone.chalk, 0.4) if bad else P.earth.parchment)
    wall.rect(x, y + h - 10, w, 10, P.stone.mid)                                   # stone plinth
    for sx in range(x, x + w, 12):
        wall.rect(sx, y + h - 6, 1, 6, P.stone.dark)
    wall.rect(x, y + h - 6, w, 1, P.stone.dark)
    # timber frame
    for bx in (x, x + 32, x + 64, x + 80, x + 112, x + w - 4):
        wall.rect(bx, y, 4, h - 10, P.earth.brown)
    wall.rect(x, y, w, 4, P.earth.brown).rect(x, y + 34, w, 3, P.earth.brown)
    for bx in (x + 4, x + 84):
        wall.line(bx, y + 4, bx + 27, y + 33, P.earth.brown).line(bx + 1, y + 4, bx + 28, y + 33, P.earth.brown)
    if bad:
        wall.dither(x + 90, y + 40, 40, 12, P.green.moss, 0.25)                    # damp creeping up
        wall.rect(x + 40, y + 12, 6, 4, P.stone.light).rect(x + 120, y + 42, 5, 4, P.stone.light)  # plaster fallen
    wall.shade(0.9).outline()

    roof = c.layer("school-roof")
    thatch = P.earth.wood if bad else P.earth.oak
    roof.poly([(x - 10, y + 4), (x + 18, y - 26), (x + w - 18, y - 26), (x + w + 10, y + 4)], thatch)
    for ry in range(y - 22, y + 4, 5):
        dx = round((ry - (y - 26)) * 28 / 30)                                      # follow the roof slope
        roof.rect(x + 19 - dx, ry, w - 38 + 2 * dx, 1, darker(thatch, 0.85))
    roof.rect(x + 18, y - 27, w - 36, 3, darker(thatch, 0.8))                       # ridge
    if bad:
        roof.poly([(x + 104, y - 18), (x + 120, y - 18), (x + 124, y - 6), (x + 100, y - 8)], P.earth.darkest)  # hole
        roof.line(x + 102, y - 14, x + 122, y - 10, P.earth.leather)               # bare rafters
        roof.line(x + 110, y - 18, x + 108, y - 8, P.earth.leather)
        roof.dither(x + 10, y - 12, 40, 14, P.green.moss, 0.3)
    roof.shade().outline()

    ch = c.layer("school-chimney")
    ch.rect(x + w - 30, y - 40, 10, 18, P.stone.mid).rect(x + w - 32, y - 42, 14, 3, P.stone.light)
    ch.shade().outline()
    if not bad:
        sm = c.layer("chimney-smoke")
        for k, (sx, sy, r) in enumerate(((x + w - 25, y - 48, 4), (x + w - 20, y - 56, 5), (x + w - 12, y - 64, 6))):
            sm.ellipse(sx, sy, r, r * 0.7, P.stone.bone)
        sm.shade(0.95)

    # bell turret on the ridge
    bt = c.layer("bell-turret")
    tx = x + 64
    bt.rect(tx, y - 44, 16, 18, P.earth.brown)
    bt.rect(tx + 3, y - 41, 10, 12, P.earth.darkest)
    bt.poly([(tx - 3, y - 44), (tx + 8, y - 56), (tx + 19, y - 44)], darker(thatch, 0.9))
    bt.shade().outline()
    if not bad:
        bell = c.layer("school-bell")
        bell.poly([(tx + 5, y - 38), (tx + 11, y - 38), (tx + 12, y - 31), (tx + 4, y - 31)], P.terrazone.hartmark_trim)
        bell.dot(tx + 8, y - 30, P.earth.dark).dot(tx + 6, y - 37, P.warm.orb_glow)
    # door
    d = c.layer("school-door")
    dx = x + 66
    d.rect(dx - 2, y + 22, 16, h - 22, P.earth.brown)
    d.rect(dx, y + 24, 12, h - 24, P.earth.leather)
    d.rect(dx + 6, y + 24, 1, h - 24, P.earth.dark)
    if not bad:
        d.rect(dx + 7, y + 24, 5, h - 24, P.earth.darkest)                        # door ajar
        d.dot(dx + 4, y + 42, P.terrazone.hartmark_trim)
    d.shade().outline()
    # windows
    wn = c.layer("school-windows")
    for wx in (x + 10, x + 44, x + 90, x + 122):
        wn.rect(wx - 2, y + 14, 16, 18, P.earth.brown)
        wn.rect(wx, y + 16, 12, 14, P.earth.darkest if bad else P.sky.spring_light)
        if not bad:
            wn.rect(wx, y + 16, 12, 3, P.earth.parchment_light)                    # curtain
            wn.rect(wx + 5, y + 16, 2, 14, P.earth.brown).rect(wx, y + 22, 12, 2, P.earth.brown)
            wn.dot(wx + 2, y + 25, P.warm.orb).dot(wx + 9, y + 26, P.season.blossom)  # lamp, flowers on sill
        wn.rect(wx - 3, y + 31, 18, 2, P.earth.oak)                                 # sill
    wn.shade().outline()
    if bad:
        bd = c.layer("boards")
        plank = P.earth.wood
        for wx in (x + 10, x + 44, x + 90, x + 122):
            bd.line(wx - 2, y + 16, wx + 13, y + 29, plank).line(wx - 2, y + 17, wx + 13, y + 30, plank)
            bd.line(wx - 2, y + 30, wx + 13, y + 17, plank).line(wx - 2, y + 29, wx + 13, y + 16, plank)
        for py in (y + 28, y + 40, y + 52):                                         # planks nailed over the door
            bd.rect(x + 61, py, 24, 4, plank).rect(x + 61, py + 3, 24, 1, P.earth.brown)
            bd.dot(x + 62, py + 1, P.stone.black).dot(x + 83, py + 1, P.stone.black)
        bd.outline(P.earth.darkest)


def yard(c, bad):
    y = c.layer("yard")
    y.poly([(28, 132), (196, 132), (230, 162), (0, 162), (0, 150)], P.earth.oak if bad else P.earth.tan)
    y.dither(10, 140, 190, 18, darker(P.earth.tan, 0.9), 0.12)
    if not bad:  # hopscotch squares scratched in the dirt
        for k, (qx, qy) in enumerate(((150, 140), (156, 140), (153, 146), (150, 152), (156, 152))):
            y.frame(qx, qy, 6, 5, darker(P.earth.tan, 0.8))
    if bad:
        w = c.layer("weeds")
        for wx, wy in ((40, 146), (62, 152), (96, 140), (120, 156), (150, 146), (176, 152), (200, 160),
                       (84, 134), (22, 158), (140, 134), (230, 170)):
            w.line(wx, wy, wx - 2, wy - 5, P.green.moss).line(wx + 1, wy, wx + 2, wy - 6, P.green.forest)
            w.line(wx + 2, wy, wx + 5, wy - 4, P.green.moss)
        w.dot(97, 134, P.season.leaf_orange).dot(178, 145, P.season.leaf_orange)


def fence(c, bad):
    f = c.layer("yard-fence")
    pickets = [px for px in range(2, 168, 6) if not (106 <= px <= 124)]           # gate gap mid
    for k, px in enumerate(pickets):
        if bad and k in (3, 4, 9, 14, 15, 16, 21):
            continue                                                                 # missing pickets
        lean = 2 if bad and k in (5, 13) else 0
        f.poly([(px, 166), (px + 3, 166), (px + 3 + lean, 156), (px + 1 + lean, 154), (px + lean, 156)], P.stone.bone if not bad else P.stone.chalk)
    f.rect(0, 158, 106, 2, P.earth.wood).rect(126, 158, 44, 2, P.earth.wood)
    if bad:
        f.erase(40, 158, 22, 2)
        f.line(40, 159, 52, 165, P.earth.wood)                                      # broken rail hanging
    f.shade().outline()
    if not bad:
        fl = c.layer("flowers")
        for fx in range(6, 168, 11):
            if 104 <= fx <= 126:
                continue
            fl.dot(fx, 167, P.green.leaf).dot(fx, 166, P.season.blossom if fx % 2 else P.warm.orb)
            fl.dot(fx + 4, 168, P.green.leaf).dot(fx + 4, 167, P.season.new_green)


def signpost(c, bad):
    s = c.layer("signpost")
    px, base = 298, 152
    s.rect(px, base - 34, 3, 34, P.earth.brown)
    # one board, an arrow pointing up the road to the town
    s.poly([(px - 10, base - 32), (px + 10, base - 36), (px + 16, base - 31), (px + 10, base - 26), (px - 10, base - 23)],
           P.earth.oak)
    s.line(px - 7, base - 28, px + 9, base - 31, P.earth.brown)
    if bad:  # a newer second board for the city, brighter, pointing the same way
        s.poly([(px - 8, base - 21), (px + 10, base - 23), (px + 15, base - 19), (px + 10, base - 15), (px - 8, base - 14)],
               P.earth.parchment)
        for k in range(3):
            s.rect(px - 5 + k * 4, base - 20, 2, 4 - k % 2, P.sky.mountain_far_dark)   # tiny towers: "the city"
    s.shade().outline()


def bench(c, bad):
    """The plank bench by the road (same in both): backrest, seat, two legs."""
    x, sy, w = BENCH
    b = c.layer("bench")
    b.rect(x + 2, sy - 14, w - 4, 3, P.earth.wood).rect(x + 2, sy - 8, w - 4, 3, P.earth.wood)   # backrest rails
    for px in (x + 4, x + w - 8):
        b.rect(px, sy - 16, 3, 16, P.earth.brown)
    b.rect(x, sy, w, 4, P.earth.oak)
    b.rect(x, sy + 4, w, 1, P.earth.wood)
    for lx in (x + 4, x + w - 8):
        b.rect(lx, sy + 5, 4, 12, P.earth.brown)
    b.shade().outline()
    if not bad:
        t = c.layer("bench-craft")
        t.rect(x + 8, sy - 3, 10, 3, P.earth.wood)                                   # wood blanks
        t.rect(x + 20, sy - 2, 6, 2, P.earth.oak)
        t.rect(x + 30, sy - 1, 8, 1, P.stone.pale).rect(x + 38, sy - 1, 3, 1, P.earth.leather)   # knife
        t.poly([(x + 46, sy), (x + 50, sy - 5), (x + 55, sy - 4), (x + 58, sy)], P.green.leaf)  # a little carved drake
        t.dot(x + 50, sy - 6, P.green.leaf).dot(x + 52, sy - 4, P.skin.deep)
        t.outline()
        sh = c.layer("shavings")
        for k, (dx, dy) in enumerate(((2, 20), (14, 22), (24, 19), (40, 23), (52, 20), (30, 24))):
            sh.dot(x + dx, sy + dy, P.earth.parchment).dot(x + dx + 1, sy + dy, P.earth.tan)


def yard_figures(c, bad):
    if bad:
        c.place(figure("leaver", "rogue", 22, 36), 272, 122, prefix="young-leaver", anchor="feet")
        return
    for name, fb, fx, fy, fw, fh, fl in (("kid_watch", "child", 112, 140, 24, 38, False),
                                         ("kid_run", "child", 66, 154, 30, 46, False),
                                         ("kid_hoop", "child", 140, 150, 28, 44, True)):
        c.place(figure(name, fb, fw, fh, fl), fx, fy, prefix=name.replace("_", "-"), anchor="feet")


def front_figures(c, bad):
    x, sy, w = BENCH
    if bad:
        man = figure("oldman", "scholar", 60, 70)
        if any(k.startswith("bench") for k in man.parts):
            # espresso drew its own little bench: drop it (he sits on ours) and its outline
            body = {k: v for k, v in man.parts.items() if not k.startswith("bench") and k != "outline"}
            filled = set().union(*body.values())
            body["outline"] = {p: col for p, col in man.parts.get("outline", {}).items()
                               if any((p[0] + dx, p[1] + dy) in filled for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
            man = Sprite(body, man.w, man.h)
            c.place(man, x + 10, sy - 46, prefix="old-man")      # his seat (row 46) on our seat
        else:
            c.place(man, x + w // 2, sy + 18, prefix="old-man", anchor="feet")
    else:
        c.place(figure("kid_carve", "child", 40, 62), x + 4, 176, prefix="pupil", anchor="feet")
        c.place(figure("elder", "smith", 62, 100, flip=True), x + w + 2, 178, prefix="elder", anchor="feet")


def build(bad):
    c = Canvas(320, 180)
    sky(c, bad)
    far_land(c, bad)
    road(c, bad)
    school(c, bad)
    yard(c, bad)
    signpost(c, bad)
    yard_figures(c, bad)
    fence(c, bad)
    tree(c, bad)
    bench(c, bad)
    front_figures(c, bad)
    name = "trouble-ageing-bad" if bad else "trouble-ageing-good"
    return c.save(OUT / f"{name}.svg")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    for flag in (["good", "bad"] if which == "both" else [which]):
        print(build(flag == "bad"))
