#!/usr/bin/env python3
"""things-b: thing-leyline, thing-crystal, thing-stable, thing-letter, thing-banner-ameron, thing-banner-qinara.

48x48, transparent, one object centred, standing on/near the bottom row. Not placed on the map.
Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/things/things-b.py

leyline / stable: espresso drawing (feuria_art/work/things/things-b/esp-*.svg, made with
tools/espresso.py, prompts below) -> tools/pixel_scene.py --fit contain -> sprite, plus code details
(the stable's carved drake head is drawn in code).
crystal / letter / banners: drawn in code (pixl), using the identities in STYLE.md. (The crystal-a
espresso prompt is kept for reference: its result read as a capsule at 48 px, so the crystal is hand-built.)
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix, OUTLINE  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "things" / "things-b"
OUT = ROOT / "feuria_art" / "out" / "things"
WORK.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

PROMPTS = {
    "leyline-b": "an ancient standing stone with a glowing blue rune line, single object, centered, "
                 "simple flat shapes, earthy colors, plain white background",
    "crystal-a": "a long raw clear crystal with a blue core lying on a wooden cutter's block with a small "
                 "chisel beside it, single object, centered, simple flat shapes, earthy colors, plain white background",
    "stable-a": "a wooden stable door: wide timber double doors in a stone and timber frame, a carved dragon "
                "head above, an iron horseshoe above the doors, single object, front view, centered, simple "
                "flat shapes, earthy colors, plain white background",
}


def espresso_sprite(key, size, name):
    """espresso SVG (generated once with tools/espresso.py) -> pixel SVG of `size` -> Sprite."""
    src = WORK / f"esp-{key}.svg"
    if not src.exists():
        subprocess.run([PY, str(ROOT / "feuria_art/tools/espresso.py"), str(src), PROMPTS[key]], check=True)
    dst = WORK / f"px-{key}-{size}.svg"
    subprocess.run([PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst), "--size", size,
                    "--fit", "contain", "--name", name, "--no-outline"], check=True, capture_output=True)
    return sprite(dst)


def silhouette_outline(c, name="outline", skip=()):
    """Charcoal 1px outline around the union of all layers, as its own layer painted first."""
    union = set()
    for l in c.layers:
        if l.name not in skip:
            union |= set(l.px)
    ol = c.layer(name)
    for (x, y) in union:
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (nx, ny) not in union:
                ol.dot(nx, ny, OUTLINE)
    c.layers.remove(ol)
    c.layers.insert(0, ol)
    return ol


def only_parts(spr, keep):
    spr.parts = {k: v for k, v in spr.parts.items() if k in keep}
    return spr


def drop_parts(spr, drop):
    spr.parts = {k: v for k, v in spr.parts.items() if k not in drop}
    return spr


# ------------------------------------------------------------------------------------------------
def leyline():
    c = Canvas(48, 48)
    ground = c.layer("ground")
    ground.ellipse(24, 42, 22, 4.5, P.green.moss)
    ground.ellipse(24, 42, 18, 3, P.green.leaf)
    ground.ellipse(29, 43, 9, 1.5, P.green.forest)
    stone = espresso_sprite("leyline-b", "26x34", "stone")
    c.place(stone, 24, 43, prefix="stone", anchor="feet")
    # light line running into the ground on both sides of the stone
    halo = c.layer("leyline-halo")
    core = c.layer("leyline-core")
    y = 42
    for x in range(1, 47):
        d = abs(x - 23.5)
        if d > 19 and x % 2:            # breaks up at the ends: it sinks into the earth
            continue
        halo.dot(x, y - 1, P.aether.light if d < 16 else P.aether.crystal)
        halo.dot(x, y + 1, P.aether.crystal)
        core.dot(x, y, P.aether.glow if d < 17 else P.aether.light)
    # seam of light climbing the stone face from the line
    seam = c.layer("stone-seam")
    for yy in range(28, 42):
        seam.dot(24, yy, P.aether.glow if yy > 33 else P.aether.light)
    silhouette_outline(c, skip=("leyline-halo", "leyline-core", "ground"))
    return c


def crystal():
    """Raw crystal (~28 px, tilted ~24 deg) lying on the end-grain top of a round cutter's block,
    with a 12 px chisel (wooden handle + steel blade) on the block top. Drawn in code."""
    import math
    c = Canvas(48, 48)
    # --- cutter's block: a log section seen from slightly above (top plane + rounded side) ---------
    cx, top_y, rx, ry, depth = 24, 30, 19, 7, 10
    side = c.layer("block-side")
    for x in range(cx - rx, cx + rx + 1):
        dx = (x + 0.5 - cx) / rx
        if abs(dx) > 1:
            continue
        half = ry * math.sqrt(1 - dx * dx)
        y0, y1 = int(top_y), int(round(top_y + depth + half))
        for y in range(y0, y1):
            col = P.earth.wood
            if dx > 0.55:
                col = P.earth.brown                       # side turning away from the light
            if dx < -0.75:
                col = P.earth.oak
            if x % 5 == 2 and y > top_y + 2:              # bark furrows
                col = darker(col, 0.8)
            side.dot(x, y, col)
    for x in range(cx - rx, cx + rx + 1):                 # bottom rim in shadow
        dx = (x + 0.5 - cx) / rx
        if abs(dx) <= 1:
            yb = int(round(top_y + depth + ry * math.sqrt(1 - dx * dx))) - 1
            side.dot(x, yb, P.earth.leather)
    top = c.layer("block-top")
    tc, tl, ring = P.earth.tan, lighter(P.earth.tan), darker(P.earth.tan, 0.86)
    for y in range(top_y - ry, top_y + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            r = math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - top_y) / ry)
            if r > 1:
                continue
            col = tc
            if r > 0.88:
                col = P.earth.oak if (y + 0.5) > top_y else tl     # rim: front edge darker, back lit
            elif (r * 4.2) % 1 < 0.22 and r > 0.15:
                col = ring                                        # end-grain rings
            top.dot(x, y, col)
    for (x0, y0, x1, y1) in ((10, 33, 13, 31), (34, 26, 37, 25), (16, 35, 18, 34)):   # old cut marks
        top.line(x0, y0, x1, y1, darker(P.earth.tan, 0.75))
    top.dot(cx, top_y, darker(P.earth.tan, 0.75))                   # pith
    # --- the raw crystal ----------------------------------------------------------------------------
    bx, by = 10.5, 32.5            # broken base (left, nearer)
    tx, ty = 36.5, 20.5            # natural point (right, farther)
    L = math.hypot(tx - bx, ty - by)
    ux, uy = (tx - bx) / L, (ty - by) / L          # long axis
    vx, vy = -uy, ux                               # across: +v points down-right (away from light)
    h, tip = 4.8, 11.0
    jag = [2.4, 0.3, 3.0, 1.0, 2.6, 0.2, 1.8, 3.2, 0.8, 2.2]      # broken base edge
    gem, core, base = c.layer("crystal"), c.layer("crystal-core"), c.layer("crystal-break")
    cells = {}
    for y in range(48):
        for x in range(48):
            px, py = x + 0.5 - bx, y + 0.5 - by
            u, v = px * ux + py * uy, px * vx + py * vy
            if abs(v) > h:
                continue
            jb = jag[min(len(jag) - 1, int((v + h) / (2 * h) * len(jag)))]
            if u < jb or u > L:
                continue
            if u > L - tip and abs(v) > h * (L - u) / tip:
                continue
            cells[(x, y)] = (u, v, jb)
    for (x, y), (u, v, jb) in cells.items():
        if v < -h / 3:
            col = P.sky.winter_light if v > -h + 1.2 else P.season.snow    # top facet: lit, bright upper rim
        elif v < h / 3:
            col = P.aether.glow                                             # middle facet
        else:
            col = P.sky.winter if u < L - tip else P.season.snow_shade      # lower facet: shadow
        if abs(v + h / 3) < 0.55:
            col = P.season.snow                                             # facet ridge
        if abs(v - h / 3) < 0.55:
            col = P.sky.spring
        if u < jb + 1.3:
            base.dot(x, y, P.stone.chalk if v < 0 else P.sky.winter)        # rough broken face
            continue
        gem.dot(x, y, col)
        if v > h - 1.0:
            gem.dot(x, y, darker(P.sky.winter, 0.85))                       # underside edge
    for (x, y), (u, v, jb) in cells.items():                                 # blue core along the axis
        if jb + 2 < u < L - 4:
            w = 1.25 * min(1.0, (L - 3 - u) / 8)
            if abs(v - 0.3) < w:
                core.dot(x, y, P.aether.crystal_deep if abs(v - 0.3) < w * 0.45 else P.aether.crystal)
            elif abs(v - 0.3) < w + 0.6:
                core.dot(x, y, P.aether.light)
    # sparkle on the lit facet near the point
    gem.dot(round(bx + ux * (L - 10) - vx * 2.4), round(by + uy * (L - 10) - vy * 2.4), P.stone.bone)
    # shadow of the crystal on the block top
    shadow = c.layer("crystal-shadow")
    for (x, y) in cells:
        for (sx, sy) in ((x + 1, y + 1), (x + 1, y + 2)):
            if (sx, sy) not in cells and (sx, sy) in top.px:
                shadow.dot(sx, sy, darker(top.px[(sx, sy)], 0.75))
    c.layers.remove(shadow)
    c.layers.insert(c.layers.index(top) + 1, shadow)
    # --- chisel lying on the block top, front right, angled: brown handle + steel blade, bright edge ---
    ch = c.layer("chisel")
    x0, y0, x1, y1, n = 26, 37, 38, 32, 12
    for i in range(n + 1):
        x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
        if i < 6:
            ch.dot(x, y - 1, lighter(P.earth.brown)).dot(x, y, P.earth.brown)          # wooden handle
            if i < 5:
                ch.dot(x, y + 1, P.earth.leather)
        elif i == 6:
            ch.dot(x, y - 1, P.stone.mid).dot(x, y, P.stone.dark).dot(x, y + 1, P.stone.dark)  # ferrule
        else:
            ch.dot(x, y - 1, P.stone.pale).dot(x, y, P.stone.mid)                       # steel blade
    ch.dot(x1, y1 - 1, P.stone.bone).dot(x1, y1, P.stone.chalk)                         # honed edge
    # own outlines so the crystal and the chisel stand off the block top
    for name, parts in (("crystal-outline", (gem, core, base)), ("chisel-outline", (ch,))):
        union = set().union(*(set(l.px) for l in parts))
        ol = c.layer(name)
        for (x, y) in union:
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if (nx, ny) not in union:
                    ol.dot(nx, ny, OUTLINE)
        c.layers.remove(ol)
        c.layers.insert(c.layers.index(parts[0]) if name == "chisel-outline" else c.layers.index(gem), ol)
    for (x, y) in list(ch.px):                                                     # chisel shadow
        if (x + 1, y + 2) in top.px and (x + 1, y + 2) not in ch.px:
            shadow.dot(x + 1, y + 2, darker(top.px[(x + 1, y + 2)], 0.75))
    silhouette_outline(c)
    return c


def stable():
    c = Canvas(48, 48)
    doors = espresso_sprite("stable-a", "44x30", "doors")
    drop_parts(doors, ["decorative nail", "door ring pull", "dragon carving"])
    gable = c.layer("gable")
    wood, dark = P.terrazone.hartmark, darker(P.terrazone.hartmark)
    gable.poly([(4, 19), (24, 9), (44, 19)], wood)
    gable.line(4, 19, 24, 9, P.earth.dark).line(43, 19, 24, 9, P.earth.dark)
    gable.line(5, 19, 24, 10, P.earth.dark)
    gable.shade()
    wall = c.layer("gable-wall")
    wall.rect(7, 18, 34, 6, P.earth.brown)
    c.place(doors, 24, 47, prefix="doors", anchor="feet")
    # horseshoe-shaped iron on the gable face
    # iron work on the doors: centre seam, strap hinges, ring pulls
    iron = c.layer("door-iron")
    iron.rect(23, 27, 2, 20, P.earth.dark).rect(24, 27, 1, 20, P.earth.darkest)
    for y in (30, 41):
        iron.rect(14, y, 7, 1, P.stone.dark).rect(27, y, 7, 1, P.stone.dark)
        iron.dot(15, y, P.stone.mid).dot(32, y, P.stone.mid)
    iron.grid([".x..x.", "x.xx.x", ".x..x."], 21, 35, {"x": P.stone.dark})
    # horseshoe-shaped iron on the gable face, open end up for luck
    shoe = c.layer("horseshoe")
    shoe.grid(["x....x",
               "x....x",
               "xx..xx",
               ".xxxx."], 21, 14, {"x": P.stone.light})
    shoe.dot(21, 14, P.stone.pale).dot(26, 14, P.stone.pale).dot(24, 17, P.stone.mid).dot(25, 16, P.stone.mid)
    shoe.outline(P.earth.darkest)
    # carved drake head on the gable peak (Norse gable-end carving), in profile facing left:
    # flat wedge reptile snout with a flared nostril bump, heavy brow over a gold eye, horns swept back
    # and curving, two fangs in the open jaw, a frill of spikes down the back of the neck, and the
    # neck widening into the gable beam it is carved from
    head = c.layer("drake-head")
    head.grid([".....................HHHHH..",
               "..................HHHHH...H.",
               "......n......bbbbbHHH.......",
               ".....onooooobbbbbbbooHHHH...",
               "...ooNoooooooooEoooo...HH...",
               ".oooooooooooooooooooq.......",
               "oooooooooooooooooooq..S.....",
               ".ttdddddddddddoooooqSS......",
               "...dtddddddddddooooq........",
               "....wwwdddddddooooooq..S....",
               "......wwwwwwddoookooqSS.....",
               "...........wwwookoookoq..S..",
               "..............kooookooqqSS..",
               ".............oooooooooooqq..."], 5, 0,
              {"o": P.earth.oak, "q": P.earth.wood, "w": P.earth.wood, "H": P.earth.tan,
               "b": P.earth.wood, "n": P.earth.oak, "N": P.earth.darkest, "E": P.terrazone.hartmark_trim,
               "d": P.earth.darkest, "t": P.stone.bone, "S": P.earth.tan, "k": P.earth.wood})
    hl = c.layer("drake-highlight")                    # light from the top-left on snout and brow ridge
    hl.rect(11, 3, 5, 1, P.earth.tan).rect(18, 2, 5, 1, P.earth.oak).rect(8, 4, 3, 1, P.earth.tan)
    hl.rect(17, 3, 7, 1, P.earth.brown)                # heavy brow ridge casting its shadow on the eye
    silhouette_outline(c)
    return c


def letter():
    c = Canvas(48, 48)
    pc, pl, pd = P.earth.parchment, P.earth.parchment_light, P.earth.tan
    back = c.layer("letter-back")
    back.rect(7, 14, 34, 22, pc)
    back.rect(7, 36, 34, 2, darker(pc, 0.85))      # paper thickness (seen slightly from the side)
    back.rect(39, 15, 2, 23, darker(pc, 0.85))
    flap = c.layer("flap")
    flap.poly([(7, 14), (41, 14), (24, 27)], pl)
    folds = c.layer("fold-lines")
    folds.line(7, 14, 23, 26, pd).line(40, 14, 24, 26, pd)
    folds.line(8, 35, 20, 26, mix(pc, pd)).line(39, 35, 28, 26, mix(pc, pd))
    seal = c.layer("wax-seal")
    red, rdk = P.crisis.red, P.crisis.red_dark
    seal.ellipse(24, 27, 4.5, 4.5, red)
    seal.dot(20, 29, red).dot(28, 25, red).dot(27, 31, red).dot(27, 32, rdk)    # irregular wax
    seal.ellipse(24, 27, 2.5, 2.5, rdk, fill=False)
    seal.dot(22, 25, lighter(red)).dot(23, 25, lighter(red))
    silhouette_outline(c)
    return c


def banner(kind):
    c = Canvas(48, 48)
    if kind == "ameron":
        pole_c, bar_c, cloth, cloth_d, trim = P.earth.brown, P.ameron.dark, P.ameron.main, P.ameron.dark, P.ameron.gold
    else:
        pole_c, bar_c, cloth, cloth_d, trim = P.qinara.lacquer, P.qinara.lacquer, P.qinara.main, P.qinara.dark, P.qinara.ivory
    pole = c.layer("pole")
    pole.rect(23, 4, 2, 41, pole_c).rect(24, 4, 1, 41, darker(pole_c) if kind == "ameron" else P.stone.black)
    foot = c.layer("foot")
    foot.rect(19, 44, 10, 3, P.stone.mid).rect(19, 46, 10, 1, P.stone.dark).rect(19, 44, 10, 1, P.stone.light)
    bar = c.layer("crossbar")
    fin = c.layer("finial")
    cl = c.layer("cloth")
    em = c.layer("emblem")
    if kind == "ameron":
        bar.rect(12, 7, 24, 2, bar_c).dot(11, 7, trim).dot(36, 7, trim)
        fin.grid(["..gg..", "..gg..", ".gggg.", "gggggg", "..gg.."], 21, 0, {"g": trim})
        # tall, angular cloth with a pointed tail
        cl.poly([(13, 9), (35, 9), (35, 33), (24, 41), (13, 33)], cloth)
        cl.rect(13, 9, 2, 25, trim).rect(33, 9, 2, 25, trim)
        cl.line(13, 33, 24, 40, trim).line(34, 33, 24, 40, trim).line(14, 33, 24, 41, trim).line(35, 33, 25, 41, trim)
        cl.rect(15, 9, 18, 1, cloth_d)
        # gold eight-point star with an eagle wing
        g, gd = trim, darker(trim, 0.8)
        sx, sy = 27, 22
        for y in range(sy - 5, sy + 6):
            for x in range(sx - 5, sx + 6):
                dx, dy = abs(x - sx), abs(y - sy)
                if dx + dy <= 5 or (dx <= 3 and dy <= 3 and dx + dy != 5) or (dx == dy == 4):
                    em.dot(x, y, g)
        em.dot(sx, sy, gd)
        # eagle wing raised behind the star's left point: dark-gold base, gold feathers on top
        em.poly([(22, 18), (16, 13), (15, 14), (16, 17), (15, 18), (16, 21), (15, 22), (17, 25), (22, 26)], gd)
        for (x0, y0, x1, y1) in ((21, 18, 16, 14), (21, 20, 16, 18), (21, 22, 16, 22), (21, 24, 17, 25)):
            em.line(x0, y0, x1, y1, g).line(x0, y0 + 1, x1 + 1, y1, g)
    else:
        # lacquer crossbar with up-turned ends, like a stepped eave
        bar.rect(11, 8, 26, 2, bar_c).dot(10, 7, bar_c).dot(37, 7, bar_c).dot(9, 6, bar_c).dot(38, 6, bar_c)
        fin.ellipse(24, 3, 2, 2, trim).dot(23, 0, trim).dot(24, 0, trim)
        cl.rect(13, 10, 22, 27, cloth)
        cl.rect(13, 10, 22, 2, P.qinara.lacquer).rect(13, 35, 22, 2, P.qinara.lacquer)
        for x in range(14, 35, 3):                     # ivory tassels
            cl.rect(x, 37, 1, 3, trim)
        # ivory gear-sun: a disc with 8 teeth
        import math
        cx, cy = 24, 23
        em.ellipse(cx, cy, 5, 5, trim)
        for k in range(8):
            a = k * math.pi / 4
            tx, ty = cx + 6.3 * math.cos(a), cy + 6.3 * math.sin(a)
            em.rect(round(tx - 1), round(ty - 1), 2, 2, trim)
        em.ellipse(cx, cy, 2, 2, cloth_d)
    cl.shade()
    silhouette_outline(c)
    return c


ITEMS = {
    "thing-leyline": leyline,
    "thing-crystal": crystal,
    "thing-stable": stable,
    "thing-letter": letter,
    "thing-banner-ameron": lambda: banner("ameron"),
    "thing-banner-qinara": lambda: banner("qinara"),
}

if __name__ == "__main__":
    for name, fn in ITEMS.items():
        print(fn().save(OUT / f"{name}.svg"))
