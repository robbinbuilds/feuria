#!/usr/bin/env python3
"""crisis-orbs-low / crisis-orbs-high: scene cards 320x180 (brief list C, orbs rows).

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/crises/crisis-orbs.py
Figures are espresso drawings in feuria_art/work/crises/crisis-orbs/*.raw.svg (made with
tools/espresso.py), turned into chibi pixel sprites with tools/pixel_scene.py --fit contain --chibi.
Settings are drawn in code with pixl, back to front, one layer per meaningful thing.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "crises" / "crisis-orbs"
OUT = ROOT / "feuria_art" / "out" / "crises"
WORK.mkdir(parents=True, exist_ok=True)
INK = P.ink.outline


def actor(name, size, flip=False):
    """espresso raw SVG -> chibi pixel sprite (cached in WORK)."""
    src, dst = WORK / f"{name}.raw.svg", WORK / f"{name}-{size}.svg"
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        subprocess.run([PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst),
                        "--size", size, "--fit", "contain", "--chibi", "--name", name], check=True)
    s = sprite(dst)
    return s.flipped() if flip else s


def place_bbox(spr, x, y):
    """Canvas box (x0, y0, x1, y1) a sprite gets when placed with anchor='feet' at (x, y)."""
    bx0, by0, bx1, by1 = spr.bbox()
    ox, oy = x - (bx0 + bx1) // 2, y - by1
    return bx0 + ox, by0 + oy, bx1 + ox, by1 + oy


def part_box(spr, x, y, words):
    """Canvas box of the sprite parts whose name contains any of `words` (sprite placed by feet)."""
    bx0, by0, bx1, by1 = spr.bbox()
    ox, oy = x - (bx0 + bx1) // 2, y - by1
    pts = [p for k, v in spr.parts.items() if any(w in k for w in words) for p in v]
    if not pts:
        return None
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs) + ox, min(ys) + oy, max(xs) + 1 + ox, max(ys) + 1 + oy


def recolor_parts(spr, words, light, dark):
    """Repaint the parts whose name contains any of `words`: lightest tone -> light, others -> dark."""
    from pixl import rgb
    for k, pix in spr.parts.items():
        if not any(w in k for w in words):
            continue
        tones = sorted(set(pix.values()), key=lambda h: sum(rgb(h)), reverse=True)
        m = {t: (light if i == 0 else dark) for i, t in enumerate(tones)}
        spr.parts[k] = {p: m[c] for p, c in pix.items()}
    return spr


def orb(layer, cx, cy, r, lit=True):
    """A glass orb: warm golden sphere, glow highlight top-left, deep tone lower-right, dark rim."""
    if lit:
        layer.ellipse(cx, cy, r, r, P.warm.orb)
        layer.ellipse(cx + r * 0.3, cy + r * 0.3, r * 0.75, r * 0.75, P.warm.orb)
        for y in range(int(cy - r), int(cy + r) + 1):          # lower-right crescent in deep amber
            for x in range(int(cx - r), int(cx + r) + 1):
                d0 = ((x + .5 - cx) / r) ** 2 + ((y + .5 - cy) / r) ** 2
                d1 = ((x + .5 - cx + r * .35) / r) ** 2 + ((y + .5 - cy + r * .35) / r) ** 2
                if d0 <= 1 and d1 > 1:
                    layer.dot(x, y, P.warm.orb_deep)
        hx, hy = int(cx - r * 0.4), int(cy - r * 0.45)
        layer.dot(hx, hy, P.warm.orb_glow).dot(hx + 1, hy, P.warm.orb_glow).dot(hx, hy + 1, P.warm.orb_glow)
    else:
        # the last, dimming orb: a glass sphere of tired light. orb_dim glass, a darker lower-right
        # crescent, a small hot core still burning inside, a bright glint top-left.
        layer.ellipse(cx, cy, r, r, P.warm.orb_dim)
        for y in range(int(cy - r), int(cy + r) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                d0 = ((x + .5 - cx) / r) ** 2 + ((y + .5 - cy) / r) ** 2
                d1 = ((x + .5 - cx + r * .3) / r) ** 2 + ((y + .5 - cy + r * .3) / r) ** 2
                if d0 <= 1 and d1 > 1:
                    layer.dot(x, y, darker(P.warm.orb_dim, .78))
        ix, iy = int(cx), int(cy)                                 # warm core still burning inside
        layer.ellipse(cx, cy, r * .62, r * .62, P.warm.orb_deep)
        layer.ellipse(cx, cy, r * .4, r * .4, P.warm.orb)
        layer.dot(ix, iy, P.warm.orb_glow).dot(ix - 1, iy, P.warm.orb_glow).dot(ix, iy - 1, P.warm.orb_glow)
        hx, hy = int(cx - r * .55), int(cy - r * .55)            # 1px glint, top-left
        layer.dot(hx, hy, P.warm.orb_glow)


# ----------------------------------------------------------------------------------------------
def orbs_low():
    """Inside the orb store: cold empty stone shelves, one last dim orb, the keeper with an open
    ledger and visible breath; through the door, a Qinara banker holding out a scroll."""
    kname = next(n for n in ("keeper", "keeperB", "keeperT") if (WORK / f"{n}.raw.svg").exists())
    keeper = actor(kname, "80x128")
    # a deep rust wool coat: separates the keeper from the grey stone, also in one ink
    recolor_parts(keeper, ("coat", "cuff"), P.earth.rust, darker(P.earth.rust, .72))
    for k in [k for k in keeper.parts if k.endswith("button")]:
        keeper.parts[k] = {p: P.terrazone.hartmark_trim for p in keeper.parts[k]}
    banker = actor("banker", "40x66")                 # faces left, into the room

    c = Canvas(320, 180)
    BX0, BX1, BY0, BY1 = 46, 274, 18, 122             # back wall of the vault (one-point view)
    cold = mix(P.stone.dark, P.sky.winter, 0.12)

    # ceiling vault + side walls + floor
    ceil = c.layer("ceiling")
    ceil.poly([(0, 0), (320, 0), (BX1, BY0), (BX0, BY0)], P.stone.black)
    for i, x in enumerate(range(BX0 + 18, BX1, 38)):                           # ribs of the vault
        ceil.line(x, BY0 - 1, int(160 + (x - 160) * 1.45), 0, darker(P.stone.dark, .9))
    side = c.layer("side-walls")
    side.poly([(0, 0), (BX0, BY0), (BX0, BY1), (0, 180)], darker(P.stone.dark, .85))
    side.poly([(320, 0), (BX1, BY0), (BX1, BY1), (320, 180)], darker(P.stone.dark, .8))
    for k in range(1, 6):                                                      # stone courses in perspective
        yb = int(BY0 + (BY1 - BY0) * k / 6)
        ye = int(180 * k / 6)
        side.line(0, ye, BX0, yb, darker(P.stone.dark, .7))
        side.line(320, ye, BX1, yb, darker(P.stone.dark, .65))
    floor = c.layer("floor")
    floor.poly([(BX0, BY1), (BX1, BY1), (320, 180), (0, 180)], darker(P.stone.mid, .82))
    for k, y in enumerate((126, 133, 143, 157, 176)):                         # flagstone joints
        floor.line(0, y, 320, y, darker(P.stone.mid, .66))
    for x in range(BX0, BX1 + 1, 38):
        floor.line(x, BY1, int(160 + (x - 160) * 3.2), 180 + 60, darker(P.stone.mid, .66))
    floor.erase(0, 0, 320, BY1)

    back = c.layer("back-wall")
    back.rect(BX0, BY0, BX1 - BX0, BY1 - BY0, P.stone.dark)
    for y in range(BY0, BY1, 9):                                               # stone courses
        off = 0 if ((y - BY0) // 9) % 2 else 9
        for x in range(BX0 - 9 + off, BX1, 18):
            back.rect(x + 1, y + 1, 16, 7, cold)
    back.keep_only(BX0, BY0, BX1 - BX0, BY1 - BY0)
    back.shade()

    # cold daylight door in the back wall (right of centre), the banker on its threshold
    DX0, DX1, DY0 = 196, 236, 52
    door = c.layer("door-daylight")
    door.rect(DX0, DY0, DX1 - DX0, BY1 - DY0, P.sky.winter_light)
    door.ellipse((DX0 + DX1) / 2, DY0, (DX1 - DX0) / 2, 12, P.sky.winter_light)
    door.rect(DX0, BY1 - 14, DX1 - DX0, 14, P.season.snow_shade)               # snowy street outside
    door.rect(DX0, BY1 - 15, DX1 - DX0, 1, P.season.snow)
    door.rect(DX0 + 4, BY1 - 40, 14, 26, P.stone.chalk)                         # far house across the street
    door.poly([(DX0 + 2, BY1 - 40), (DX0 + 11, BY1 - 48), (DX0 + 20, BY1 - 40)], P.stone.pale)
    arch = c.layer("door-arch")
    arch.rect(DX0 - 4, DY0, 4, BY1 - DY0, P.stone.mid).rect(DX1, DY0, 4, BY1 - DY0, darker(P.stone.mid))
    for x in range(DX0 - 4, DX1 + 4):
        for y in range(DY0 - 16, DY0 + 1):
            d = ((x + .5 - (DX0 + DX1) / 2) / ((DX1 - DX0) / 2 + 4)) ** 2 + ((y + .5 - DY0) / 16) ** 2
            if 0.62 < d <= 1:
                arch.dot(x, y, P.stone.mid)
    arch.outline()
    door_open = c.layer("door-leaf")                                            # heavy door swung in
    door_open.poly([(DX1 + 4, DY0 - 6), (DX1 + 16, DY0 - 2), (DX1 + 16, BY1 + 6), (DX1 + 4, BY1)], P.earth.wood)
    for y in range(DY0 + 4, BY1, 12):
        door_open.line(DX1 + 5, y, DX1 + 15, y + 3, P.earth.leather)
    door_open.shade().outline()

    BKX, BKY = (DX0 + DX1) // 2 + 2, BY1 + 1
    c.place(banker, BKX, BKY, prefix="banker", anchor="feet")
    fb = part_box(banker, BKX, BKY, ("face",))
    if fb:                                                                       # two-pixel eye, looking left
        ey = fb[1] + (fb[3] - fb[1]) * 2 // 5
        c.layer("banker_eye-left").dot(fb[0] + 3, ey, P.ink.outline).dot(fb[0] + 4, ey, P.stone.bone)
    hb = part_box(banker, BKX, BKY, ("hand",))
    if hb:                                                                       # the scroll held out
        sx, sy = hb[0] - 6, hb[1] - 1
        scr = c.layer("banker_scroll-held")
        scr.rect(sx, sy, 8, 3, P.qinara.ivory).rect(sx, sy, 1, 3, P.earth.tan).rect(sx + 7, sy, 1, 3, P.earth.tan)
        scr.rect(sx + 3, sy, 2, 3, P.qinara.main)
        scr.outline()

    light = c.layer("door-light")                                               # cold light on the floor
    lpoly = [(DX0, BY1 + 1), (DX1, BY1 + 1), (DX1 + 46, 180), (DX0 + 8, 180)]
    light.poly(lpoly, mix(darker(P.stone.mid, .82), P.sky.winter, 0.45))
    core = c.layer("door-light-core")
    core.poly([(DX0 + 8, BY1 + 1), (DX1 - 6, BY1 + 1), (DX1 + 22, 180), (DX0 + 22, 180)],
              mix(darker(P.stone.mid, .82), P.sky.winter, 0.62))

    # rows of empty stone shelves: back wall (left of the door) and both side walls
    sh = c.layer("shelves")
    for sy in (40, 64, 88, 112):
        sh.rect(BX0 + 8, sy, DX0 - BX0 - 22, 4, P.stone.light)
        sh.rect(DX1 + 22, sy, BX1 - DX1 - 28, 4, P.stone.light)
    for px_ in (BX0 + 8, BX0 + 60, BX0 + 112, DX0 - 17):
        sh.rect(px_, 36, 4, 80, P.stone.mid)
    for px_ in (DX1 + 22, BX1 - 10):
        sh.rect(px_, 36, 4, 80, P.stone.mid)
    sh.shade().outline()
    cradles = c.layer("empty-cradles")                                          # little iron rings, empty
    for sy in (40, 64, 88, 112):
        for cx in list(range(BX0 + 16, DX0 - 18, 13)) + list(range(DX1 + 30, BX1 - 10, 13)):
            cradles.rect(cx, sy - 2, 5, 1, P.stone.black).dot(cx, sy - 1, P.stone.black).dot(cx + 4, sy - 1, P.stone.black)
    # side-wall shelves in perspective
    ssh = c.layer("side-shelves")
    for sy in (40, 64, 88, 112):
        ssh.poly([(0, int(sy * 1.42) - 14), (BX0 - 2, sy), (BX0 - 2, sy + 4), (0, int(sy * 1.42) - 6)], P.stone.mid)
        ssh.poly([(320, int(sy * 1.42) - 14), (BX1 + 2, sy), (BX1 + 2, sy + 4), (320, int(sy * 1.42) - 6)], darker(P.stone.mid, .9))
    ssh.shade().outline()

    frost = c.layer("frost")                                                     # rime on the shelf edges
    for sy in (40, 64, 88):
        for x in range(BX0 + 10, DX0 - 18, 7):
            frost.dot(x, sy, P.stone.bone)
        for x in range(DX1 + 24, BX1 - 8, 7):
            frost.dot(x, sy, P.stone.bone)

    # the one last dim orb, on the middle shelf at the left, with a faint glow around it
    LX, LY = BX0 + 40, 81
    glow = c.layer("last-orb-glow")
    glow.ellipse(LX, LY, 14, 12, mix(P.stone.dark, P.warm.orb_deep, 0.26))
    glow.ellipse(LX, LY, 11, 9, mix(P.stone.dark, P.warm.orb_deep, 0.44))
    glow.ellipse(LX, LY, 8, 7, mix(P.stone.dark, P.warm.orb_glow, 0.52))
    glow.erase(0, 88, 320, 4)
    last = c.layer("last-orb")
    orb(last, LX + .5, LY + .5, 5.5, lit=False)
    last.outline(INK)
    spill = c.layer("last-orb-spill")                                           # warm light on the shelf lip
    for x in range(LX - 9, LX + 11):
        if abs(x - LX) < 10 and (x + LX) % 2 == 0 or abs(x - LX) < 5:
            spill.dot(x, 88, mix(P.stone.light, P.warm.orb, 0.55))
    cradle = c.layer("last-orb-cradle")                                          # small iron cradle
    cradle.rect(LX - 4, LY + 5, 9, 2, P.stone.black).dot(LX - 4, LY + 4, P.stone.black).dot(LX + 4, LY + 4, P.stone.black)

    dust = c.layer("dust-motes")                                                 # cold motes in the doorway light
    for x, y in ((206, 96), (222, 104), (214, 88), (229, 92), (203, 110)):
        dust.dot(x, y, P.sky.winter)

    # foreground: the keeper with the open ledger, facing the door
    KX, KY = 100, 186                         # framed by the bottom edge: a close-up
    shadow = c.layer("keeper-shadow")
    shadow.ellipse(KX + 8, KY - 1, 26, 4, darker(P.stone.mid, .6))
    c.place(keeper, KX, KY, prefix="keeper", anchor="feet")
    x0, y0, x1, y1 = place_bbox(keeper, KX, KY)
    fb = part_box(keeper, KX, KY, ("face", "nose", "mouth")) or (x0, y0, x1 - 10, y0 + 40)
    breath = c.layer("breath")                                                   # breath in the cold
    bx, by = fb[2] + 3, fb[1] + (fb[3] - fb[1]) * 2 // 3
    for dx, dy, r in ((0, 0, 2), (5, -3, 3), (11, -6, 3), (17, -7, 2)):
        breath.ellipse(bx + dx, by + dy, r, r - 1 if r > 2 else r, P.stone.bone)
    for (x, y) in list(breath.px):
        if (x + y) % 3 == 0:
            breath.px[(x, y)] = P.stone.chalk

    # foreground pillar on the far left frames the scene, deepest dark
    pil = c.layer("foreground-pillar")
    pil.rect(0, 0, 18, 180, P.stone.black)
    pil.rect(18, 0, 3, 180, darker(P.stone.dark))
    for y in range(8, 180, 14):
        pil.rect(0, y, 18, 1, darker(P.stone.black, .8))
    return c.save(OUT / "crisis-orbs-low.svg")


# ----------------------------------------------------------------------------------------------
def orbs_high():
    """A workshop heaped with orbs; apprentices asleep on sacks, dusty tools, an invention under a
    cloth; the master smith stands with folded arms, the only one awake."""
    smith = actor("smith2" if (WORK / "smith2.raw.svg").exists() else "smith", "84x128")
    app1 = actor("apprentice", "44x56")
    app2 = actor("apprentice2", "44x56", flip=True) if (WORK / "apprentice2.raw.svg").exists() else app1.flipped()

    c = Canvas(320, 180)
    FY = 128                                                                      # wall/floor line
    wall = c.layer("wall")
    wall.rect(0, 0, 320, FY, P.earth.darkest)
    for x in range(0, 320, 10):                                                   # vertical planks
        wall.rect(x, 0, 1, FY, darker(P.earth.darkest, .75))
    wall.shade()
    beams = c.layer("beams")
    beams.rect(0, 0, 320, 10, P.earth.rust)
    for x in (0, 104, 212, 310):
        beams.rect(x, 0, 10, FY, P.earth.leather)
    beams.rect(0, 10, 320, 3, darker(P.earth.rust, .8))
    beams.shade()

    # high window, warm late light: the brightest shape behind the smith
    win = c.layer("window")
    WX, WY, WW, WH = 216, 26, 46, 46
    win.rect(WX, WY, WW, WH, P.warm.orb_glow)
    win.rect(WX, WY + WH - 10, WW, 10, P.sky.autumn_amber)
    win.rect(WX + WW // 2 - 1, WY, 2, WH, P.earth.wood).rect(WX, WY + WH // 2 - 1, WW, 2, P.earth.wood)
    win.frame(WX - 2, WY - 2, WW + 4, WH + 4, P.earth.wood)
    win.outline()
    web = c.layer("cobweb")                                                       # corner web under the beam
    for ang in (0, 1, 2, 3):
        web.line(103, 13, 103 - (3 - ang) * 4, 13 + ang * 4 + 2, P.stone.pale)
    for r in (4, 8):
        web.line(103 - r, 13, 103, 13 + r, P.stone.pale)

    floor = c.layer("floor")
    floor.rect(0, FY, 320, 180 - FY, P.earth.wood)
    for y in (FY + 6, FY + 14, FY + 25, FY + 39):
        floor.rect(0, y, 320, 1, darker(P.earth.wood, .8))
    floor.rect(0, FY, 320, 2, darker(P.earth.wood, .7))
    sunlit = c.layer("window-light")                                              # light patch on the floor
    sunlit.poly([(212, FY + 4), (262, FY + 4), (272, 178), (204, 178)], mix(P.earth.wood, P.warm.orb, 0.35))

    # back wall: tools hung up and dusty on two short racks, either side of the forge hood
    rack = c.layer("tool-rack")
    for bx0, bx1, xs in ((116, 138, (118, 129)), (186, 210, (190, 200))):
        rack.rect(bx0, 24, bx1 - bx0, 4, P.earth.oak)
        for i, x in enumerate(xs):
            kind = (i + (bx0 > 150)) % 3
            if kind == 0:                                                         # hammer
                rack.rect(x + 2, 28, 2, 22, P.earth.oak).rect(x - 1, 46, 8, 5, P.stone.mid)
            elif kind == 1:                                                       # tongs
                rack.line(x, 28, x + 2, 54, P.stone.mid).line(x + 5, 28, x + 3, 54, P.stone.mid)
            else:                                                                 # file / chisel
                rack.rect(x + 2, 28, 2, 8, P.earth.leather).rect(x + 2, 36, 2, 18, P.stone.light)
    rack.outline()
    dust = c.layer("tool-dust")
    for (x, y), col in list(rack.px.items()):
        if col != INK and (x * 3 + y * 5) % 7 == 0:
            dust.dot(x, y, P.stone.pale)

    # cold forge (no fire): a brick hearth with a raised fire bed heaped with grey ash, a tapered
    # timber-and-plaster hood above it, leather bellows at its side. Dark, outlined in ink.
    HX0, HX1, HTOP = 124, 196, 84                                                # hearth block
    brick, mortar = darker(P.stone.dark, .92), darker(P.stone.dark, .7)
    chim = c.layer("forge-chimney")                                              # brick flue up to the beam
    chim.rect(150, 13, 20, 16, brick)
    for y in range(13, 29, 4):
        chim.rect(150, y, 20, 1, mortar)
        for x in range(150 + (4 if (y // 4) % 2 else 0), 170, 8):
            chim.rect(x, y, 1, 4, mortar)
    chim.shade().outline()
    back = c.layer("forge-fireback")                                              # sooty back under the hood
    back.rect(HX0 + 6, 60, HX1 - HX0 - 12, HTOP - 60, P.stone.black)
    for y in range(62, HTOP, 5):
        back.rect(HX0 + 6, y, HX1 - HX0 - 12, 1, darker(P.stone.black, .8))
    back.outline()
    hood = c.layer("forge-hood")                                                 # tapered timber + plaster
    hood.poly([(152, 27), (168, 27), (192, 60), (128, 60)], darker(P.stone.light, .9))
    hood.line(152, 27, 128, 59, P.earth.leather).line(153, 27, 129, 59, P.earth.leather)
    hood.line(167, 27, 191, 59, P.earth.leather).line(166, 27, 190, 59, P.earth.leather)
    hood.rect(150, 27, 20, 3, P.earth.leather)                                   # collar under the flue
    hood.rect(140, 43, 40, 2, P.earth.leather)                                   # crossbeam
    hood.line(159, 30, 159, 42, P.earth.leather).line(160, 30, 160, 42, P.earth.leather)
    hood.line(146, 45, 158, 58, P.earth.leather).line(174, 45, 162, 58, P.earth.leather)
    hood.rect(124, 58, 72, 5, P.earth.leather)                                   # heavy mantel beam
    hood.shade().outline()
    soot = c.layer("forge-hood-soot")                                             # old soot on the plaster
    for x, y in ((150, 56), (156, 55), (164, 56), (170, 55), (154, 52), (166, 52)):
        soot.dot(x, y, P.stone.mid)

    hearth = c.layer("forge-hearth")                                              # brick block + raised bed
    hearth.rect(HX0, HTOP, HX1 - HX0, 128 - HTOP, brick)
    for y in range(HTOP + 4, 128, 5):                                             # brick courses
        hearth.rect(HX0, y, HX1 - HX0, 1, mortar)
        for x in range(HX0 + (5 if (y // 5) % 2 else 0), HX1, 10):
            hearth.rect(x, y + 1, 1, 4, mortar)
    hearth.rect(HX0 - 2, HTOP - 2, HX1 - HX0 + 4, 5, P.stone.mid)                # stone lip of the fire bed
    hearth.rect(HX0 - 2, HTOP - 2, HX1 - HX0 + 4, 1, P.stone.light)
    hearth.rect(150, 112, 20, 16, P.stone.black)                                  # ash-pit arch
    hearth.ellipse(160, 112, 10, 4, P.stone.black)
    hearth.shade().outline()
    ash = c.layer("forge-ash")                                                    # cold grey ash heap, no glow
    ash.ellipse(160, HTOP - 2, 24, 8, P.stone.pale)
    ash.ellipse(166, HTOP - 1, 15, 5, P.stone.light)
    ash.erase(0, HTOP - 2, 320, 20)
    for x, y in ((147, 79), (156, 77), (171, 78), (162, 80), (178, 80)):        # charred coal lumps
        ash.rect(x, y, 2, 2, P.stone.black)
    for x, y in ((150, 77), (160, 76), (166, 76), (144, 80)):                    # pale ash flecks
        ash.dot(x, y, P.stone.chalk)
    ash.outline()

    bel = c.layer("forge-bellows")                                                # leather bellows, right side
    bel.rect(192, 89, 6, 2, P.stone.mid)                                          # iron nozzle into the bed
    bel.poly([(197, 88), (214, 81), (215, 84), (198, 90)], P.earth.oak)          # top board
    bel.poly([(198, 90), (215, 84), (215, 97), (198, 92)], P.earth.leather)      # leather pleats
    for y in (87, 90, 93):
        bel.line(201, 91, 214, y, darker(P.earth.leather, .7))
    bel.poly([(198, 92), (215, 97), (215, 100), (197, 94)], P.earth.oak)         # bottom board
    bel.rect(215, 81, 3, 2, P.earth.oak).rect(215, 98, 3, 2, P.earth.oak)        # handles
    bel.shade().outline()
    post = c.layer("forge-bellows-post")                                          # timber post holding them
    post.rect(207, 99, 3, 29, P.earth.wood)
    post.shade().outline()

    anvil = c.layer("anvil")
    anvil.poly([(150, 128), (156, 124), (164, 124), (170, 128)], P.stone.dark)
    anvil.rect(154, 118, 12, 6, P.stone.dark)
    anvil.poly([(142, 112), (178, 112), (174, 118), (148, 118)], P.stone.mid)
    anvil.poly([(136, 112), (142, 112), (142, 115)], P.stone.mid)
    anvil.shade().outline()

    # the unfinished invention under a cloth (left of the forge); a brass gear peeks out behind it
    gear = c.layer("invention-gear")                                              # drawn first: cloth covers half
    GX, GY = 59, 112                                                              # gear centre pixel
    brass, brass_d = P.terrazone.hartmark_trim, darker(P.terrazone.hartmark_trim, .7)
    gear.ellipse(GX + .5, GY + .5, 5.5, 5.5, brass)                               # disc, 11 px across
    for tx, ty, tw, th in ((6, -1, 2, 3), (-7, -1, 2, 3), (-1, 6, 3, 2), (-1, -7, 3, 2),   # square teeth
                           (4, 4, 2, 2), (-5, -5, 2, 2), (4, -5, 2, 2), (-5, 4, 2, 2)):
        gear.rect(GX + tx, GY + ty, tw, th, brass)
    gear.shade()
    gear.ellipse(GX + .5, GY + .5, 2.5, 2.5, brass_d)                             # hub ring
    gear.dot(GX, GY, INK)                                                         # axle hole
    gear.dot(GX - 3, GY - 3, P.warm.orb_glow).dot(GX - 2, GY - 4, P.warm.orb_glow)
    gear.outline()
    inv = c.layer("invention-under-cloth")
    arm = c.layer("invention-arm")                                               # brass crank arm poking out
    arm.line(100, 84, 112, 64, P.terrazone.hartmark_trim).line(101, 84, 113, 64, P.terrazone.hartmark_trim)
    arm.ellipse(113, 63, 2, 2, P.earth.rust)
    arm.outline()
    inv.poly([(64, 128), (66, 102), (72, 90), (84, 86), (96, 84), (110, 86), (118, 96), (120, 128)],
             P.earth.parchment)                                                   # draped cloth over a frame
    inv.poly([(64, 128), (66, 102), (72, 90), (74, 128)], P.earth.parchment_light)
    for x0, x1 in ((80, 78), (92, 94), (106, 110)):                              # folds
        inv.line(x0, 92, x1, 127, P.earth.tan)
    inv.rect(64, 124, 57, 4, P.earth.tan)                                         # hem on the floor
    inv.shade().outline()
    dcl = c.layer("cloth-dust")
    for x, y in ((76, 96), (88, 90), (100, 88), (112, 94), (84, 108), (104, 112)):
        dcl.dot(x, y, P.stone.chalk)

    # heaps of orbs in every corner and along the wall
    heaps = c.layer("orb-heaps")
    def heap(cx, base, rows, r=5):
        for j, n in enumerate(rows):
            y = base - r - j * (2 * r - 2)
            for i in range(n):
                x = cx - (n - 1) * r + i * 2 * r + (j % 2)
                orb(heaps, x, y, r)
    heap(28, FY + 6, [6, 5, 4, 3, 2, 1], 5)                                       # back-left corner
    heap(294, FY + 4, [5, 4, 3, 2, 1], 5)                                         # back-right corner
    heap(190, FY - 1, [3, 2, 1], 4)                                               # by the cold hearth
    heaps.outline(darker(P.warm.orb_deep, .55))
    fheaps = c.layer("orb-heaps-foreground")
    def fheap(cx, base, rows, r):
        for j, n in enumerate(rows):
            y = base - r - j * (2 * r - 2)
            for i in range(n):
                orb(fheaps, cx - (n - 1) * r + i * 2 * r + (j % 2), y, r)
    fheap(12, 186, [4, 3, 2], 8)                                                  # front-left, cut by frame
    fheap(318, 188, [4, 3, 2, 1], 8)                                              # front-right
    fheaps.outline(darker(P.warm.orb_deep, .55))
    loose = c.layer("loose-orbs")
    for x, y, r in ((120, 172, 4), (196, 150, 3), (100, 142, 3), (286, 166, 4)):
        orb(loose, x, y, r)
    loose.outline(darker(P.warm.orb_deep, .55))

    shelf = c.layer("wall-shelf")                                                  # wall shelf crammed with orbs
    shelf.rect(14, 58, 86, 4, P.earth.oak)
    shelf.rect(20, 62, 3, 6, P.earth.wood).rect(90, 62, 3, 6, P.earth.wood)
    shelf.shade().outline()
    sorbs = c.layer("shelf-orbs")
    for i, x in enumerate(range(19, 98, 8)):
        orb(sorbs, x, 53, 4)
    for i, x in enumerate(range(23, 94, 8)):
        orb(sorbs, x, 46, 4)
    sorbs.outline(darker(P.warm.orb_deep, .55))

    # sacks and sleeping apprentices
    sacks = c.layer("sacks")                                                       # fat burlap sacks
    for sx, sy, w, h in ((40, 164, 30, 20), (66, 168, 28, 18), (54, 152, 24, 16),
                         (140, 158, 28, 18), (164, 162, 26, 16)):
        sacks.ellipse(sx, sy, w / 2, h / 2, P.earth.tan)
        sacks.rect(sx - 2, int(sy - h / 2) - 2, 4, 3, P.earth.oak)
    sacks.shade().outline()
    seams = c.layer("sack-seams")
    for sx, sy in ((40, 164), (66, 168), (140, 158), (164, 162)):
        seams.line(sx - 6, sy + 2, sx + 6, sy + 4, P.earth.wood)
    c.place(app1, 54, 160, prefix="apprentice-left", anchor="feet")
    c.place(app2, 152, 158, prefix="apprentice-right", anchor="feet")

    # the master smith, foreground centre-right, arms folded: the only one awake
    SX, SY = 238, 176
    sh = c.layer("smith-shadow")
    sh.ellipse(SX + 6, SY - 1, 24, 4, darker(P.earth.wood, .7))
    c.place(smith, SX, SY, prefix="smith", anchor="feet")
    return c.save(OUT / "crisis-orbs-high.svg")


if __name__ == "__main__":
    which = sys.argv[1:] or ["low", "high"]
    if "low" in which:
        print(orbs_low())
    if "high" in which:
        print(orbs_high())
