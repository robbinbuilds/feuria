#!/usr/bin/env python3
"""Feuria year scenes, unit "years-12": year-1 and year-2 (320x180 full scene cards, brief List F).

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/years/years-12.py
Writes feuria_art/out/years/year-1.svg and year-2.svg

Method (feuria_art/examples/example_scene.py): the setting is drawn in code with pixl, back to front,
one layer per meaning; figures/creatures come from espresso (work/years/years-12/esp-*.svg) through
pixel_scene.py --fit contain (--chibi for people) and are placed with anchor="feet". Light: top-left.

year-1  First frost in Hartmark: a row of stables on a hillside, doors shut but one, a drake looking out;
        the outsider (hooded, from behind, no face) arriving on the road; a lone Hollow hauling a cart far off.
year-2  An early, hard winter: forges in the foreground, only one chimney smoking; a nearly empty ember
        store; far off in Franiona, windmills turning with no line to carry their power.
"""
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, Sprite, sprite, darker, lighter, mix, OUTLINE  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "years" / "years-12"
OUT = ROOT / "feuria_art" / "out" / "years"
W, H = 320, 180
SMITH_TAKE = "smith-c"   # which espresso smith (WORK/esp-<take>.svg) year-2 uses


def actor(name, size, chibi=True, flip=False):
    """espresso SVG (WORK/esp-<name>.svg) -> Feuria pixel sprite sized for the scene (WORK/<name>.svg)."""
    src, dst = WORK / f"esp-{name}.svg", WORK / f"{name}.svg"
    args = [PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst),
            "--size", size, "--fit", "contain", "--name", name]
    if chibi:
        args.append("--chibi")
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL)
    s = sprite(dst)
    return s.flipped() if flip else s


def chibi_actor(name, src_name, size, head_share=0.36):
    """Like actor(..., chibi=True) but with a firmer chibi: pixel_scene's --chibi measures the head from
    espresso's face/hair parts and can stop short of the 1:2 sheet look (the face part often runs down
    into the neck). Here the head is scaled around the chin until it is `head_share` of the figure's
    height (~1:2 head:body like sprites/batch10/sheet.svg). Same pipeline otherwise (pixel_scene.render,
    palette snap, outline, two-pixel eye); the tools themselves are untouched."""
    import pixel_scene
    ps = pixel_scene.ps
    orig = ps.chibi_transform

    def firm_chibi(comps):
        head = [c for c in comps if ps.has_word(c["label"], ps.HEAD_WORDS)]
        if not head:
            return
        hx = [x for c in head for p in c["polys"] for x, _ in p]
        hy = [y for c in head for p in c["polys"] for _, y in p]
        ally = [y for c in comps for p in c["polys"] for _, y in p]
        chin, top, feet = max(hy), min(hy), max(ally)
        body = feet - chin
        k = min(3.0, max(1.0, head_share / (1 - head_share) * body / (chin - top)))
        ax, ay = (min(hx) + max(hx)) / 2, chin
        for c in head:
            c["polys"] = [[(ax + (x - ax) * k, ay + (y - ay) * k) for x, y in p] for p in c["polys"]]
        comps.sort(key=lambda c: ps.has_word(c["label"], ps.HEAD_WORDS))

    ps.chibi_transform = firm_chibi
    try:
        w, h, body = pixel_scene.render(WORK / f"esp-{src_name}.svg", tuple(map(int, size.split("x"))),
                                        fit="contain", name=name, chibi=True)
    finally:
        ps.chibi_transform = orig
    dst = WORK / f"{name}.svg"
    dst.write_text(pixel_scene.svg_doc(w, h, body))
    return sprite(dst)


def clipped(spr, x0, y0, x1, y1):
    """Keep only the sprite pixels inside a box (sprite coordinates)."""
    return Sprite({k: {p: c for p, c in v.items() if x0 <= p[0] < x1 and y0 <= p[1] < y1}
                   for k, v in spr.parts.items()}, spr.w, spr.h)


def bands(l, y0, y1, cols, seam=0.5):
    """Flat horizontal colour bands with a 2-row dithered seam between neighbours."""
    n = len(cols)
    for i, col in enumerate(cols):
        a = y0 + (y1 - y0) * i // n
        b = y0 + (y1 - y0) * (i + 1) // n
        l.rect(0, a, W, b - a, col)
        if i and seam:
            l.dither(0, a, W, 2, cols[i - 1], seam)
    return l


def pine(l, x, base, h, col, snow=None):
    """A conifer silhouette: stacked triangles; optional snow/rime on the left (lit) side."""
    w = max(2, h // 3)
    for k in range(h):
        y = base - k
        half = int(w * (1 - k / h) * (0.6 + 0.4 * ((k % 4) / 3)))
        l.rect(x - half, y, 2 * half + 1, 1, col)
        if snow and k % 4 == 3 and half > 0:
            l.dot(x - half, y, snow)
    l.rect(x, base, 1, 2, darker(col))
    return l


def bare_tree(l, x, base, h, col, rime, rnd):
    """A leafless tree: trunk + forking branches, rime on the upper side of branches."""
    def branch(x0, y0, ang, length, width):
        import math
        x1 = x0 + math.cos(ang) * length
        y1 = y0 - math.sin(ang) * length
        for t in range(width):
            l.line(x0 + t, y0, x1 + t * 0.5, y1, col)
        l.line(x0, y0 - 1, x1, y1 - 1, rime) if width == 1 and rnd.random() < 0.5 else None
        if length > 5:
            for d in (-0.45, 0.4):
                branch(x1, y1, ang + d + rnd.uniform(-0.15, 0.15), length * rnd.uniform(0.55, 0.72),
                       max(1, width - 1))
    l.rect(x, base - h // 2, 3, h // 2, col)
    branch(x + 1, base - h // 2, 1.57 + 0.15, h * 0.32, 3)
    branch(x + 1, base - h // 2 + 6, 1.57 + 0.9, h * 0.28, 3)
    branch(x + 2, base - h // 2 + 10, 1.57 - 0.8, h * 0.26, 3)
    return l


# ------------------------------------------------------------------------------------------------
# year-1: first frost in Hartmark
# ------------------------------------------------------------------------------------------------
def year1():
    rnd = random.Random(11)
    c = Canvas(W, H)
    frost = P.season.snow_shade
    rime = P.season.snow

    # sky: cold blue-grey above, warming to a pale rose-amber dawn at the horizon
    s = c.layer("sky")
    bands(s, 0, 84, [mix(P.sky.winter, P.sky.mountain_far, 0.35), P.sky.winter,
                     mix(P.sky.winter, P.sky.winter_light, 0.6), P.sky.winter_light,
                     mix(P.sky.winter_light, P.sky.autumn_rose, 0.22),
                     mix(P.sky.winter_light, P.sky.autumn_amber, 0.4)])
    s.rect(0, 84, W, 96, mix(P.sky.winter_light, P.sky.autumn_amber, 0.4))
    sun = c.layer("low-sun")
    sun.ellipse(95, 62, 12, 8, mix(P.sky.winter_light, P.warm.orb_glow, 0.55))
    sun.ellipse(95, 62, 6, 5, P.warm.orb_glow)
    cl = c.layer("clouds")
    for cx, cy, w in ((70, 22, 60), (210, 14, 80), (280, 40, 46), (140, 46, 40)):
        cl.rect(cx - w // 2, cy, w, 3, mix(P.sky.winter_light, P.sky.autumn_rose, 0.12))
        cl.rect(cx - w // 3, cy - 2, w * 2 // 3, 2, mix(P.sky.winter_light, P.sky.autumn_rose, 0.12))
        cl.rect(cx - w // 2 + 4, cy + 3, w - 8, 1, mix(P.sky.winter, P.sky.autumn_rose, 0.2))

    # far mountains with snow caps
    m = c.layer("far-mountains")
    far = mix(P.sky.mountain_far, P.sky.winter, 0.35)
    peaks = [(-10, 84), (20, 66), (44, 74), (78, 58), (110, 70), (150, 54), (186, 68), (224, 50),
             (262, 64), (296, 56), (330, 70), (330, 84)]
    m.poly(peaks, far)
    for (x0, y0), (x1, y1) in zip(peaks, peaks[1:]):
        if y1 < y0:
            pass
    for px, py in peaks[1:-2]:
        m.poly([(px - 5, py + 6), (px, py), (px + 5, py + 6), (px + 2, py + 5), (px - 1, py + 7)],
               P.season.snow_shade)
    m.shade(0.9)

    # dark Hartmark woods on the middle ridge
    woods = c.layer("dark-woods")
    woods.poly([(0, 92), (60, 86), (130, 90), (200, 82), (260, 84), (320, 80), (320, 104), (0, 104)],
               P.green.forest_dark)
    for x in range(-2, 322, 5):
        base = 90 - (x // 40) % 3 + rnd.randint(-1, 1)
        if 190 < x < 320:
            base = 86 + rnd.randint(-1, 1)
        pine(woods, x, base, rnd.randint(9, 15), P.green.forest_dark, snow=mix(P.green.forest_dark, frost, 0.5))

    # frosted meadow (left, low, white with first frost) and the stable hill (right, rising)
    mead = c.layer("frost-meadow")
    mead.poly([(0, 98), (120, 100), (200, 104), (320, 104), (320, 180), (0, 180)],
              mix(P.green.greywood, frost, 0.5))
    mead.dither(0, 100, 320, 2, mix(P.green.greywood, frost, 0.75), 0.5)
    mead.rect(0, 108, 150, 1, mix(P.green.greywood, frost, 0.35))
    mead.rect(0, 116, 140, 1, mix(P.green.greywood, frost, 0.35))
    hill = c.layer("stable-hill")
    hp = [(112, 180), (126, 156), (142, 132), (162, 112), (186, 96), (214, 88), (260, 86), (320, 85),
          (320, 180)]
    hill.poly(hp, mix(P.green.moss, frost, 0.25))
    hill.poly([(112, 180), (126, 156), (142, 132), (162, 112), (186, 96), (214, 88), (224, 88), (198, 100),
               (174, 118), (156, 140), (142, 164), (136, 180)], mix(P.green.moss, frost, 0.6))  # lit flank
    hill.dither(200, 88, 120, 2, mix(P.green.moss, frost, 0.6), 0.5)                    # rime on the crest
    for y0, y1 in ((126, 120), (146, 139), (166, 160)):                                  # frosted terraces
        hill.line(150 + (y0 - 120), y0, 320, y1, mix(P.green.moss, frost, 0.45))
    hill.ellipse(300, 182, 70, 18, darker(mix(P.green.moss, frost, 0.25), 0.92))        # hill's shaded foot

    # the far road on the left, where the Hollow hauls its cart
    fr = c.layer("far-road")
    fr.poly([(0, 104), (60, 104), (110, 110), (140, 126), (132, 128), (104, 114), (56, 107), (0, 107)],
            mix(P.earth.tan, frost, 0.5))

    # the main road climbing the hill to the stable yard
    road_c = mix(P.earth.tan, frost, 0.3)
    rd = c.layer("road")
    rd.poly([(86, 180), (112, 154), (138, 128), (164, 106), (190, 92), (204, 90), (186, 104),
             (170, 126), (164, 154), (182, 180)], road_c)
    rd.poly([(182, 180), (164, 154), (170, 126), (186, 104), (204, 90), (208, 91), (192, 106),
             (176, 128), (172, 154), (192, 180)], mix(P.earth.oak, frost, 0.25))   # shaded verge
    ruts = c.layer("road-ruts")
    rc = mix(P.earth.oak, frost, 0.2)
    ruts.line(116, 179, 140, 150, rc).line(141, 149, 170, 112, rc).line(171, 111, 192, 94, rc)
    ruts.line(150, 179, 156, 150, rc).line(157, 149, 178, 114, rc).line(179, 113, 198, 94, rc)
    for i in range(60):                                 # rime crystals on the road
        x, y = rnd.randint(100, 200), rnd.randint(96, 179)
        if (x, y) in rd.px:
            ruts.dot(x, y, rime)

    # the row of stables on the hilltop
    x0, x1, gy = 168, 318, 88
    st = c.layer("stable-walls")
    st.rect(x0, gy - 28, x1 - x0, 28, P.earth.wood)
    for x in range(x0 + 3, x1, 4):
        st.rect(x, gy - 28, 1, 28, darker(P.earth.wood, 0.88))
    st.rect(x0, gy - 28, x1 - x0, 3, P.earth.brown)            # top beam
    st.rect(x0, gy - 3, x1 - x0, 3, P.stone.mid)                # stone plinth
    st.rect(x0, gy - 28, 3, 28, P.earth.brown)
    st.shade().outline()
    rf = c.layer("stable-roof")
    rf.poly([(x0 - 7, gy - 27), (x0 + 8, gy - 46), (x1 + 6, gy - 46), (x1 + 8, gy - 27)], P.terrazone.hartmark)
    for y in range(gy - 42, gy - 27, 4):
        for x in range(x0 - 7, W):
            if (x, y) in rf.px:
                rf.dot(x, y, darker(P.terrazone.hartmark, 0.85))
    rf.shade()
    rf.outline()
    rr = c.layer("roof-rime")
    rr.rect(x0 + 8, gy - 46, x1 - x0, 1, rime)
    rr.dither(x0 + 6, gy - 45, x1 - x0, 3, frost, 0.5)
    rr.rect(x0 - 6, gy - 27, x1 - x0 + 14, 1, frost)
    ridge_cap = c.layer("gable-drake-head")            # carved drake head on the gable end
    ridge_cap.grid(["..dd", ".ddd", "ddd.", "d.d."], x0 + 6, gy - 50, {"d": P.terrazone.hartmark_trim})
    ridge_cap.outline()
    chim = c.layer("chimney")
    cx = x0 + 104
    chim.rect(cx, gy - 54, 6, 10, P.stone.mid).rect(cx - 1, gy - 55, 8, 2, P.stone.light)
    chim.shade().outline()
    chim.rect(cx - 1, gy - 56, 8, 1, rime)
    smoke = c.layer("thin-smoke")
    for k, (dx, dy) in enumerate(((0, 0), (1, -3), (3, -6), (6, -9), (10, -11), (15, -13), (21, -14))):
        smoke.rect(cx + 1 + dx, gy - 59 + dy, 3 - k // 3, 3 - k // 3, mix(P.stone.chalk, P.sky.winter_light, k / 8))

    DW, DH = 19, 21
    xs = [x0 + 10 + i * 28 for i in range(5)]
    open_x = xs[1]
    doors = c.layer("doors-shut")
    for dx in xs:
        if dx == open_x:
            continue
        doors.rect(dx, gy - 3 - DH, DW, DH, P.earth.oak)
        doors.rect(dx, gy - 3 - DH // 2, DW, 1, P.earth.brown)          # split stable door
        doors.line(dx + 1, gy - 4 - DH // 2 - 1, dx + DW - 2, gy - 3 - DH + 1, P.earth.brown)
        doors.line(dx + 1, gy - 5, dx + DW - 2, gy - 3 - DH // 2 + 2, P.earth.brown)
        doors.dot(dx + DW - 3, gy - 3 - DH // 2 + 3, P.stone.dark)
    doors.shade().outline()
    frames = c.layer("door-frames")
    for dx in xs:
        frames.frame(dx - 1, gy - 4 - DH, DW + 2, DH + 1, P.earth.brown)
    # the one open stall: dark inside, top half-door swung out, a drake looking out over the lower half
    oy = gy - 3 - DH
    dark = c.layer("open-stall-dark")
    dark.rect(open_x, oy, DW, DH, P.earth.darkest)
    dark.dither(open_x, oy, DW, 4, P.earth.dark, 0.25)
    drake = actor("drake", "84x63", chibi=False, flip=True)
    keep = ("head", "face", "eye", "horn", "bridle", "neck", "spine spike", "tooth")
    hparts = {k: v for k, v in drake.parts.items() if k in keep}
    pts = {p for v in hparts.values() for p in v}
    hparts["outline"] = {p: col for p, col in drake.parts.get("outline", {}).items()
                               if any((p[0] + a, p[1] + b) in pts for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    hx0 = min(x for x, _ in pts); hy0 = min(y for _, y in pts)
    px, py = open_x - 3 - hx0, oy - 1 - hy0           # snout pokes out over the half-door, toward the road
    head = Sprite(hparts, drake.w, drake.h)
    head = clipped(head, open_x - 4 - px, oy - py, open_x + DW - px, oy + DH - py)
    c.place(head, px, py, prefix="drake-looking-out")
    lower = c.layer("open-stall-lower-door")
    ly = gy - 10                                          # low half-door: the drake leans over it
    lower.rect(open_x, ly, DW, 7, P.earth.oak).rect(open_x, ly, DW, 1, P.earth.brown)
    lower.line(open_x + 1, gy - 5, open_x + DW - 2, ly + 2, P.earth.brown)
    lower.shade().outline()
    swung = c.layer("open-stall-upper-door")
    swung.rect(open_x + DW + 1, oy - 1, 5, DH // 2, P.earth.oak).rect(open_x + DW + 5, oy - 1, 1, DH // 2, P.earth.brown)
    swung.shade().outline()

    # paddock fence below the stables
    fence = c.layer("paddock-fence")
    for x in range(210, 320, 10):
        y = 106 - (x - 210) // 30
        fence.rect(x, y - 8, 2, 9, P.earth.wood).dot(x, y - 9, rime).dot(x + 1, y - 9, rime)
    fence.line(210, 100, 319, 97, P.earth.oak).line(210, 103, 319, 100, P.earth.oak)
    fence.shade()
    fence.line(210, 99, 319, 96, rime)

    # Hartmark banner on its mast beside the yard
    bn = c.layer("hartmark-banner")
    bx, by = 302, 22
    bn.rect(bx, by, 1, gy - 46 - by, P.earth.leather)
    bn.rect(bx + 1, by + 1, 8, 12, P.terrazone.hartmark).dot(bx + 2, by + 13, P.terrazone.hartmark).dot(bx + 7, by + 13, P.terrazone.hartmark)
    bn.rect(bx + 1, by + 1, 8, 1, P.terrazone.hartmark_trim)              # gold trim along the top
    # carved drake-head mark (horns, two dark eyes, snout), as on map-units/banner-hartmark.svg
    bn.grid(["g....g", ".gggg.", "gdggdg", ".gggg.", "..gg.."], bx + 2, by + 4,
            {"g": P.terrazone.hartmark_trim, "d": darker(P.terrazone.hartmark, 0.45)})
    bn.dot(bx, by - 1, P.terrazone.hartmark_trim)
    bn.shade().outline()

    # the lone Hollow hauling a cart on the far road (left, small)
    hol = c.layer("hollow-with-cart")
    hx, hy = 50, 106
    hol.grid([
        "....cc........",
        "...cccc.......",
        "...pppp.......",
        "...pgpp.......",
        "...pppp...www.",
        "..p.pp.p-wwwww",
        "...p..p.wwwwww",
        "...h..h...rr..",
    ], hx, hy - 8, {"p": P.stone.pale, "c": P.stone.chalk, "g": P.aether.glow, "h": P.stone.mid,
                    "w": P.earth.wood, "-": P.earth.leather, "r": P.earth.brown})
    hol.outline(darker(P.green.greywood, 0.55))
    hol_sh = c.layer("hollow-shadow")
    hol_sh.rect(hx + 3, hy, 12, 1, mix(P.green.greywood, frost, 0.2))

    # foreground: a drystone wall on the left of the road, frosted tufts, a bare tree framing the left
    tree = c.layer("bare-tree")
    bare_tree(tree, 22, 162, 160, P.earth.darkest, rime, rnd)
    tree.rect(20, 82, 5, 80, P.earth.darkest).rect(21, 60, 4, 24, P.earth.darkest)
    tree.rect(19, 150, 7, 12, P.earth.darkest)
    tree.keep_only(0, 0, W, 162)
    tr = c.layer("tree-rime")
    for (x, y), col in list(tree.px.items()):
        if (x, y - 1) not in tree.px and rnd.random() < 0.55:
            tr.dot(x, y - 1, rime)
    tlit = c.layer("tree-lit-side")
    for (x, y), col in list(tree.px.items()):
        if y > 100 and (x - 1, y) not in tree.px:
            tlit.dot(x, y, P.earth.leather)
    wall = c.layer("drystone-wall")
    for i, x in enumerate(range(0, 112, 7)):
        y = 152 + (x * 12) // 112
        wall.rect(x, y, 7, 5, P.stone.mid if i % 2 else P.stone.light)
        wall.rect(x + 3, y - 4, 7, 5, P.stone.light if i % 2 else P.stone.mid)
    wall.shade().outline()
    wr = c.layer("wall-rime")
    for x in range(0, 112, 7):
        y = 152 + (x * 12) // 112
        wr.rect(x + 3, y - 4, 6, 1, rime)
    bush = c.layer("frosted-bush")
    for bx, by, r in ((292, 168, 14), (310, 160, 12), (274, 176, 10), (318, 176, 12)):
        bush.ellipse(bx, by, r, r * 2 // 3, P.green.forest_dark)
        bush.ellipse(bx - r // 3, by - r // 4, r // 2, r // 3, P.green.forest)
    bush.outline()
    brime = c.layer("bush-rime")
    for (x, y), col in list(bush.px.items()):
        up = bush.px.get((x, y - 1))
        if col != OUTLINE and (up == OUTLINE or (col == P.green.forest and up != col)):
            brime.dot(x, y, rime)
    tufts = c.layer("frost-tufts")
    for _ in range(60):
        x, y = rnd.randint(0, 319), rnd.randint(112, 178)
        if (x, y) in rd.px or (x, y) in hill.px and y < 120:
            continue
        col = mix(P.green.greywood, P.green.forest, 0.4) if x < 130 else mix(P.green.moss, P.green.forest_dark, 0.3)
        tufts.dot(x, y, col).dot(x - 1, y - 1, col).dot(x + 1, y - 2, col).dot(x + 1, y - 3, rime)
    # the outsider, hooded and seen from behind, arriving on the road
    sh = c.layer("outsider-shadow")
    sh.ellipse(150, 174, 15, 2, mix(P.earth.tan, P.earth.dark, 0.4))
    outsider = actor("outsider", "44x88")
    c.place(outsider, 140, 175, prefix="outsider", anchor="feet")

    return c.save(OUT / "year-1.svg")


# ------------------------------------------------------------------------------------------------
# year-2: an early, hard winter
# ------------------------------------------------------------------------------------------------
def forge(c, name, x, gy, w, lit, rnd):
    snow, shade = P.season.snow, P.season.snow_shade
    b = c.layer(f"{name}-walls")
    b.rect(x, gy - 34, w, 34, P.stone.mid)
    for yy in range(gy - 34, gy, 5):                              # stone courses
        off = 0 if (yy // 5) % 2 else 4
        for xx in range(x + off, x + w, 8):
            b.rect(xx, yy, 1, 5, darker(P.stone.mid, 0.88))
        b.rect(x, yy, w, 1, darker(P.stone.mid, 0.9))
    b.rect(x, gy - 46, w, 12, P.earth.wood)                        # timber upper storey
    for xx in range(x, x + w, 6):
        b.rect(xx, gy - 46, 2, 12, P.earth.brown)
    b.rect(x, gy - 35, w, 2, P.earth.brown)
    b.shade().outline()
    r = c.layer(f"{name}-roof")
    r.poly([(x - 5, gy - 45), (x + w // 2, gy - 62), (x + w + 5, gy - 45)], P.earth.leather)
    r.shade().outline()
    rs = c.layer(f"{name}-roof-snow")
    rs.poly([(x - 4, gy - 46), (x + w // 2, gy - 62), (x + w + 4, gy - 46), (x + w // 2 + 4, gy - 50),
             (x + w // 2, gy - 48), (x + 10, gy - 49)], snow)
    rs.poly([(x + w // 2, gy - 61), (x + w + 4, gy - 46), (x + w - 2, gy - 47)], shade)
    for k in range(4):
        rs.rect(x + 6 + k * (w // 4), gy - 47, 1, 2 + k % 2, snow)      # icicles / drips
    ch = c.layer(f"{name}-chimney")
    cx = x + w - 16
    ch.rect(cx, gy - 70, 9, 16, P.stone.dark).rect(cx - 1, gy - 72, 11, 3, P.stone.mid)
    ch.shade().outline()
    ch.rect(cx - 1, gy - 73, 11, 1, snow)
    mouth = c.layer(f"{name}-forge-mouth")
    mx, mw = x + 8, 20
    mouth.rect(mx, gy - 22, mw, 22, P.earth.darkest).rect(mx + 2, gy - 24, mw - 4, 2, P.earth.darkest)
    if lit:
        mouth.rect(mx + 3, gy - 12, mw - 6, 8, P.warm.ember)
        mouth.rect(mx + 5, gy - 11, mw - 10, 5, P.warm.ember_hot)
        mouth.rect(mx + 8, gy - 10, 4, 3, P.ambio.flame_core)
        mouth.dither(mx + 2, gy - 20, mw - 4, 8, P.warm.russet, 0.3)
    else:
        mouth.rect(mx + 3, gy - 9, mw - 6, 5, P.stone.black)
        mouth.dither(mx + 3, gy - 9, mw - 6, 5, P.stone.dark, 0.25)
    mouth.outline(P.stone.black)
    arch = c.layer(f"{name}-arch")
    arch.rect(mx - 2, gy - 26, mw + 4, 2, P.stone.light).rect(mx - 2, gy - 24, 2, 24, P.stone.light)
    arch.rect(mx + mw, gy - 24, 2, 24, P.stone.light)
    arch.shade()
    win = c.layer(f"{name}-window")
    wx = x + w - 14
    win.rect(wx, gy - 20, 8, 7, P.warm.orb if lit else P.stone.black)
    win.rect(wx + 3, gy - 20, 1, 7, P.earth.brown).rect(wx, gy - 17, 8, 1, P.earth.brown)
    win.outline(P.earth.dark)
    if lit:
        glow = c.layer(f"{name}-glow-on-snow")
        glow.dither(mx - 4, gy, mw + 8, 4, mix(P.season.snow, P.ambio.spark, 0.45), 0.5)
    return cx


def year2():
    rnd = random.Random(22)
    c = Canvas(W, H)
    snow, shade = P.season.snow, P.season.snow_shade

    s = c.layer("sky")
    bands(s, 0, 104, [mix(P.stone.light, P.sky.winter, 0.35), mix(P.stone.pale, P.sky.winter, 0.5),
                      mix(P.stone.chalk, P.sky.winter, 0.5), P.sky.winter, mix(P.sky.winter, P.sky.winter_light, 0.6)])
    s.rect(0, 104, W, 76, P.sky.winter_light)
    cl = c.layer("snow-clouds")
    cloud_lo, cloud_hi = mix(P.stone.mid, P.sky.winter, 0.35), mix(P.stone.light, P.sky.winter, 0.25)
    for cx, cy, w in ((40, 10, 90), (170, 20, 110), (296, 8, 80), (250, 40, 70), (100, 46, 60)):
        cl.ellipse(cx, cy + 3, w // 2, 4, cloud_lo)                     # heavy underside
        for k in range(-2, 3):                                           # lumpy, lit top
            cl.ellipse(cx + k * w // 6, cy - abs(k), w // 7 + 2, 4 - abs(k) // 2, cloud_hi)
        cl.rect(cx - w // 2 + 2, cy + 6, w - 4, 1, cloud_lo)

    # far hills and the snowy Franiona plain
    fh = c.layer("far-hills")
    fh.poly([(0, 100), (60, 94), (130, 98), (200, 90), (270, 94), (320, 90), (320, 104), (0, 104)],
            mix(P.sky.mountain_far, P.sky.winter, 0.5))
    fh.poly([(200, 90), (230, 92), (210, 96)], mix(P.season.snow_shade, P.sky.winter, 0.4))
    plain = c.layer("franiona-plain")
    plain.rect(0, 102, W, 30, mix(shade, P.sky.winter_light, 0.3))
    stub = c.layer("wheat-stubble-rows")
    for y in range(104, 130, 4):
        for x in range(150 + (y % 8) * 2, 320, 12):
            stub.rect(x, y, 6 + (y - 104) // 5, 1, mix(shade, P.terrazone.franiona, 0.35))
    hedge = c.layer("far-hedge")
    for x in range(140, 320, 3):
        hedge.rect(x, 109 + (x // 7) % 2, 3, 2, mix(P.green.greywood, shade, 0.3))

    # windmills turning, alone in the white fields
    import math
    for i, (mx, my, ang) in enumerate(((224, 108, 0.35), (258, 103, 1.05), (296, 109, 0.7))):
        t = c.layer(f"windmill-{i + 1}-tower")
        t.poly([(mx - 4, my), (mx - 3, my - 15), (mx + 3, my - 15), (mx + 4, my)], P.earth.parchment)
        t.rect(mx - 4, my - 18, 9, 3, P.terrazone.franiona_trim).rect(mx - 2, my - 19, 5, 1, P.terrazone.franiona_trim)
        t.rect(mx - 1, my - 5, 2, 5, P.earth.leather)
        t.shade().outline(mix(P.earth.dark, P.sky.winter, 0.25))
        t.rect(mx - 3, my - 19, 6, 1, snow)
        sl = c.layer(f"windmill-{i + 1}-sails")
        hubx, huby, R = mx, my - 16, 13
        for k in range(4):
            a = ang + k * math.pi / 2
            ca, sa = math.cos(a), -math.sin(a)                 # along the arm (screen y down)
            na, nb = math.cos(a + 1.57), -math.sin(a + 1.57)  # across the arm (trailing side)
            sl.poly([(hubx + ca * 4, huby + sa * 4), (hubx + ca * R, huby + sa * R),
                     (hubx + ca * R + na * 4, huby + sa * R + nb * 4), (hubx + ca * 4 + na * 3, huby + sa * 4 + nb * 3)],
                    P.earth.parchment_light)
            sl.line(hubx, huby, hubx + ca * R, huby + sa * R, P.earth.wood)
        sl.outline(mix(P.earth.dark, P.sky.winter, 0.35))
        sl.dot(hubx, huby, P.earth.dark)
        mot = c.layer(f"windmill-{i + 1}-motion")
        for k in range(3):                          # little turning arcs
            a = ang + 0.55 + k * 0.16
            mot.dot(hubx + math.cos(a) * 16, huby - math.sin(a) * 16, mix(P.stone.light, P.sky.winter, 0.4))

    # the leyline that should carry their power: a few posts, then the line ends, cut and dark
    ley = c.layer("broken-leyline")
    posts = [(212, 113, 9), (201, 117, 10)]
    for x, y, h in posts:
        ley.rect(x, y - h, 1, h, P.earth.leather).rect(x - 1, y - h, 3, 1, P.earth.leather)
    ley.line(190, 122, 191, 114, P.earth.leather).rect(189, 111, 3, 1, P.earth.leather)   # last post leaning
    ley.line(184, 123, 188, 122, P.earth.leather)                                          # a snapped stump beyond
    ley.line(222, 99, 213, 104, P.stone.dark).line(211, 104, 202, 107, P.stone.dark)
    ley.line(200, 107, 191, 111, P.stone.dark)
    ley.line(189, 111, 186, 115, P.stone.dark).line(186, 115, 185, 119, P.stone.dark)   # cut end hangs down
    ley.dot(222, 98, P.aether.light).dot(221, 99, P.aether.glow)              # a faint spark at the mill

    # the near snow field, sloping up toward the viewer
    gr = c.layer("snow-ground")
    gr.poly([(0, 128), (140, 124), (230, 128), (320, 126), (320, 180), (0, 180)], snow)
    gs = c.layer("snow-drifts")
    for x0, y0, w in ((150, 134, 60), (240, 130, 80), (0, 172, 120), (200, 176, 120)):
        gs.poly([(x0, y0 + 3), (x0 + w // 3, y0), (x0 + w, y0 + 3), (x0 + w, y0 + 5), (x0, y0 + 5)], shade)
    path = c.layer("trodden-path")
    pc = mix(shade, P.earth.tan, 0.2)
    path.poly([(60, 138), (90, 138), (110, 150), (150, 166), (200, 172), (240, 172), (240, 177), (190, 178),
               (140, 172), (96, 156), (70, 142)], pc)                 # from the lit forge toward the store
    steps = c.layer("footprints")
    for k in range(16):
        x = 84 + k * 10
        y = int(142 + 30 * (k / 15) ** 0.8) + (k % 2) * 2
        steps.rect(x, y, 2, 1, mix(shade, P.earth.oak, 0.35))

    # the forges: three in a row, only the middle one burning
    cx_a = forge(c, "forge-1", 4, 140, 46, False, rnd)
    cx_b = forge(c, "forge-2", 58, 138, 50, True, rnd)
    cx_c = forge(c, "forge-3", 116, 140, 42, False, rnd)
    smoke = c.layer("forge-2-smoke")
    srnd = random.Random(5)
    for i in range(40):                                 # a plume that leans right and spreads
        t = i / 39
        x = cx_b + 4 + int(60 * t ** 1.6) + srnd.randint(-1, 1)
        y = 138 - 76 - int(46 * t ** 0.7) + srnd.randint(-1, 1)
        r = 3 + int(7 * t)
        smoke.ellipse(x, y, r, max(2, r * 2 // 3), mix(P.stone.light, P.stone.bone, 0.15 + 0.6 * t))
    smoke.highlight()
    for cx, gy in ((cx_a, 140), (cx_c, 140)):          # cold chimneys: a cap of snow, nothing rising
        cap = c.layer(f"cold-chimney-snow-{cx}")
        cap.rect(cx, gy - 74, 9, 2, snow)

    # snowed-in anvils outside the cold forges
    anv = c.layer("cold-anvils")
    for ax, ay in ((38, 157), (128, 160)):
        anv.grid(["aaaaaaaa.", ".aaaaaaa.", "...aaa...", "..aaaaa..", ".aaaaaaa."], ax, ay - 5,
                 {"a": P.stone.dark})
    anv.shade().outline()
    asn = c.layer("anvil-snow")
    for ax, ay in ((38, 157), (128, 160)):
        asn.rect(ax, ay - 6, 8, 1, snow).rect(ax + 1, ay - 7, 5, 1, snow)
        asn.rect(ax - 1, ay, 11, 1, shade)

    # the nearly empty ember store (right foreground): open lean-to, bins bare, one small heap left
    sx, sy = 238, 170
    es = c.layer("ember-store-back")
    es.rect(sx, sy - 40, 80, 40, P.stone.dark)
    for yy in range(sy - 40, sy, 6):
        es.rect(sx, yy, 80, 1, darker(P.stone.dark, 0.85))
    es.shade()
    bins = c.layer("ember-store-bins")
    for i in range(3):
        bx = sx + 3 + i * 26
        bins.rect(bx, sy - 16, 24, 16, P.earth.darkest)
        bins.rect(bx, sy - 18, 24, 2, P.earth.wood).rect(bx, sy - 16, 2, 16, P.earth.wood)
        bins.rect(bx + 22, sy - 16, 2, 16, P.earth.wood)
    bins.shade().outline()
    emb = c.layer("last-embers")
    heap = ["....e...", "...eEe..", "..eEFEe.", ".eEEEEer", "reeEEeer"]
    emb.grid(heap, sx + 60, sy - 7, {"e": P.warm.ember, "E": P.warm.ember_hot, "F": P.ambio.flame_core,
                                     "r": P.warm.russet})
    eg = c.layer("ember-glow")
    eg.dither(sx + 56, sy - 15, 16, 8, P.warm.russet, 0.3)
    eg.rect(sx + 58, sy - 1, 12, 1, P.warm.russet)
    dust = c.layer("empty-bin-dust")
    for i in range(2):
        dust.rect(sx + 6 + i * 26, sy - 2, 18, 2, P.earth.dark)
        dust.dot(sx + 10 + i * 26, sy - 3, P.earth.rust).dot(sx + 15 + i * 26, sy - 3, P.earth.rust)
    posts = c.layer("ember-store-posts")
    posts.rect(sx, sy - 44, 3, 44, P.earth.wood).rect(sx + 77, sy - 40, 3, 40, P.earth.wood)
    posts.shade().outline()
    roof = c.layer("ember-store-roof")
    roof.poly([(sx - 8, sy - 42), (sx + 84, sy - 52), (sx + 86, sy - 46), (sx - 6, sy - 36)], P.earth.leather)
    roof.shade().outline()
    rsn = c.layer("ember-store-roof-snow")
    rsn.poly([(sx - 8, sy - 43), (sx + 84, sy - 53), (sx + 85, sy - 50), (sx - 7, sy - 40)], snow)
    rsn.line(sx - 6, sy - 40, sx + 84, sy - 50, shade)
    for k in range(6):
        rsn.rect(sx - 2 + k * 15, sy - 39 - (k * 15) // 9, 1, 2 + k % 2, P.season.snow)
    sym = c.layer("ember-store-flame-mark")              # a carved flame over the store: ember, no text
    sym.grid(["..f..", ".ff..", ".fff.", "fffff", ".fff."], sx + 37, sy - 35, {"f": P.ambio.flame})
    sym.outline(P.warm.russet)
    store_snow = c.layer("ember-store-ground-snow")
    store_snow.rect(sx - 4, sy, 88, 2, shade)

    # the smith, walking with an empty bucket toward the ember store
    sh = c.layer("smith-shadow")
    sh.ellipse(174, 175, 14, 2, shade)
    # espresso try "c" (short cropped hair, no ponytail), three-quarter view facing right, toward the
    # ember store; firm chibi so head:body is ~1:2 like the sheet characters and the year-1 outsider
    smith = chibi_actor("smith", SMITH_TAKE, "56x100", head_share=0.42)
    c.place(smith, 168, 176, prefix="smith", anchor="feet")

    # foreground framing: a snowed-in stack of empty ember crates (lower left)
    cr = c.layer("empty-crates")
    for bx, by in ((-4, 164), (14, 164), (4, 152)):
        cr.rect(bx, by, 18, 12, P.earth.wood).frame(bx, by, 18, 12, P.earth.brown)
        cr.line(bx + 1, by + 10, bx + 16, by + 1, P.earth.brown)
    cr.shade().outline()
    crs = c.layer("crate-snow")
    for bx, by in ((-4, 164), (14, 164), (4, 152)):
        crs.rect(bx - 1, by - 2, 20, 2, snow).rect(bx + 2, by - 3, 12, 1, snow)
    crs.rect(0, 172, 50, 8, shade).rect(0, 174, 60, 6, snow)
    smith_px = {p for l in c.layers if l.name.startswith("smith_") for p in l.px}

    # falling snow, sparse
    fall = c.layer("falling-snow")
    for _ in range(170):
        x, y = rnd.randint(0, 319), rnd.randint(0, 179)
        if (x, y) in smith_px or (x + 1, y) in smith_px:
            continue
        fall.dot(x, y, snow)
        if rnd.random() < 0.15:
            fall.dot(x + 1, y, snow)
    return c.save(OUT / "year-2.svg")


if __name__ == "__main__":
    for f in (year1, year2):
        print(f())
