#!/usr/bin/env python3
"""Feuria UI, unit ui-a (List I): ui-frame, ui-scroll, ui-title, ui-crisis-banner.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/ui/ui-a.py [name ...]
Pure pixl (code-drawn). Dark timber + iron + brass frame, flat parchment where text goes.
Light from the top-left. Layout of ui-frame follows brief.md "List I" exactly.
"""
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, darker, lighter, mix  # noqa: E402

OUT = ROOT / "feuria_art" / "out" / "ui"
INK = P.ink.outline

# shared materials --------------------------------------------------------------------------
TIMBER = P.earth.dark            # dark timber body
TIMBER_DK = P.earth.darkest      # grain / recess
TIMBER_LT = P.earth.leather      # lit plank edge
IRON = P.stone.dark
IRON_LT = P.stone.mid
IRON_DK = P.stone.black
BRASS = P.ameron.gold
BRASS_LT = lighter(P.ameron.gold, 1.12)
BRASS_DK = darker(P.ameron.gold, 0.7)
PARCH = P.earth.parchment
PARCH_LT = P.earth.parchment_light
PARCH_DK = P.earth.tan


def grain(layer, x, y, w, h, color, rng, density=0.18, vertical=False):
    """Sparse wood-grain streaks along the plank direction."""
    if vertical:
        for xx in range(x, x + w):
            if rng.random() < density * 2:
                y0 = y + rng.randrange(0, max(1, h - 4))
                layer.rect(xx, y0, 1, rng.randrange(4, max(5, min(h, 30))), color)
        return
    for yy in range(y, y + h):
        if rng.random() < density * 2:
            n = max(1, w // 60)
            for _ in range(n):
                x0 = x + rng.randrange(0, max(1, w - 6))
                layer.rect(x0, yy, rng.randrange(6, max(7, min(w, 40))), 1, color)
    layer.keep_only(0, 0, layer.canvas.w, layer.canvas.h)


def bevel(layer, x, y, w, h, lit, dark):
    """Raised edge: lit top/left, dark bottom/right (1px)."""
    layer.rect(x, y, w, 1, lit).rect(x, y, 1, h, lit)
    layer.rect(x, y + h - 1, w, 1, dark).rect(x + w - 1, y, 1, h, dark)


def inset(layer, x, y, w, h, dark, lit):
    """Recessed edge: shadow top/left, light bottom/right (1px)."""
    bevel(layer, x, y, w, h, dark, lit)


def rivet(layer, x, y):
    layer.dot(x, y, IRON_LT).dot(x + 1, y, IRON).dot(x, y + 1, IRON).dot(x + 1, y + 1, IRON_DK)


def brass_rivet(layer, x, y):
    layer.dot(x, y, BRASS_LT).dot(x + 1, y, BRASS).dot(x, y + 1, BRASS).dot(x + 1, y + 1, BRASS_DK)


def brass_corner(layer, x, y, sx, sy, n=6):
    """L-shaped brass bracket with its corner at (x, y), arms going sx/sy (+1/-1), 2px thick."""
    for i in range(n):
        for t in range(2):
            layer.dot(x + sx * i, y + sy * t, BRASS)
            layer.dot(x + sx * t, y + sy * i, BRASS)
    # light on the arm edges facing up/left, dark on the far ends
    for i in range(n):
        layer.dot(x + sx * i, y + (0 if sy > 0 else -1), BRASS_LT if sy > 0 else BRASS_DK)
        layer.dot(x + (0 if sx > 0 else -1), y + sy * i, BRASS_LT if sx > 0 else BRASS_DK)
    layer.dot(x + sx * (n - 1), y + sy, BRASS_DK).dot(x + sx, y + sy * (n - 1), BRASS_DK)


# =============================================================================================
# ui-frame 480 x 270
# =============================================================================================
MAP = (4, 20, 320, 180)
HALL = (332, 20, 144, 180)
PORTRAIT = (4, 205, 64, 64)
LETTER = (72, 204, 284, 66)
COMMAND = (360, 204, 116, 66)


def ui_frame():
    rng = random.Random(13)
    W, H = 480, 270
    c = Canvas(W, H)

    # -- base timber, everything opaque ----------------------------------------------------
    base = c.layer("timber")
    base.rect(0, 0, W, H, TIMBER)
    grain(base, 0, 0, W, H, TIMBER_DK, rng, 0.16)

    # -- vertical posts between the windows (left edge, map|hall, right edge) ----------------
    posts = c.layer("posts")
    for px, pw in ((0, 4), (324, 8), (476, 4)):
        posts.rect(px, 16, pw, 186, TIMBER)
        grain(posts, px, 16, pw, 186, TIMBER_DK, rng, 0.25, vertical=True)
        posts.rect(px, 16, 1, 186, TIMBER_LT)
    posts.rect(327, 20, 2, 180, IRON)            # iron strap down the middle post
    posts.rect(327, 20, 1, 180, IRON_LT)
    for yy in range(26, 198, 22):
        rivet(posts, 327, yy)

    # -- resource bar 0,0,480,16 -----------------------------------------------------------
    bar = c.layer("resource-bar")
    bar.rect(0, 0, W, 16, P.earth.rust)
    grain(bar, 0, 0, W, 16, darker(P.earth.rust, 0.8), rng, 0.2)
    bar.rect(0, 0, W, 1, mix(P.earth.rust, P.earth.oak, 0.35))
    bar.rect(0, 15, W, 1, INK)
    band = c.layer("bar-iron")                    # iron strap under the bar
    band.rect(0, 16, W, 2, IRON).rect(0, 16, W, 1, IRON_LT).rect(0, 18, W, 1, IRON_DK)
    for xx in range(6, W, 24):
        rivet(band, xx, 16)

    sockets = c.layer("resource-sockets")
    plates = c.layer("resource-plates")
    pitch = 52
    for i in range(7):
        sx = 2 + i * pitch
        # 16x16 round-cornered icon socket, full bar height
        sockets.rect(sx + 1, 0, 14, 16, INK).rect(sx, 1, 16, 14, INK)
        sockets.rect(sx + 2, 1, 12, 14, IRON).rect(sx + 1, 2, 14, 12, IRON)
        sockets.rect(sx + 2, 1, 12, 1, IRON_LT).rect(sx + 1, 2, 1, 12, IRON_LT)
        sockets.rect(sx + 3, 3, 10, 10, IRON_DK).rect(sx + 2, 4, 12, 8, IRON_DK)
        sockets.rect(sx + 3, 3, 10, 1, INK).rect(sx + 2, 4, 1, 8, INK)
        # parchment plate for the number
        plx = sx + 18
        plates.rect(plx, 2, 30, 12, INK)
        plates.rect(plx + 1, 3, 28, 10, PARCH)
        plates.rect(plx + 1, 3, 28, 1, PARCH_DK)  # tiny inset shadow on the top edge only
    # wide year/season slot at the right end
    yx = 2 + 7 * pitch          # 366
    yw = W - 2 - yx             # to 477
    plates.rect(yx, 1, yw, 14, INK)
    plates.rect(yx + 1, 2, yw - 2, 12, BRASS_DK)
    plates.rect(yx + 2, 3, yw - 4, 10, PARCH_LT)
    plates.rect(yx + 2, 3, yw - 4, 1, PARCH)
    for bx in (yx + 1, yx + yw - 3):
        brass_rivet(plates, bx, 1)
        brass_rivet(plates, bx, 12)

    # -- map window rim --------------------------------------------------------------------
    rim = c.layer("map-rim")
    mx, my, mw, mh = MAP
    rim.frame(mx - 1, my - 1, mw + 2, mh + 2, INK)
    rim.rect(mx - 2, my - 2, mw + 4, 1, IRON).rect(mx - 2, my - 2, 1, mh + 4, IRON)
    rim.rect(mx - 2, my + mh + 1, mw + 4, 1, IRON_DK).rect(mx + mw + 1, my - 2, 1, mh + 4, IRON_DK)

    # -- waiting hall: dark recess + five slots --------------------------------------------
    hall = c.layer("waiting-hall")
    hx, hy, hw, hh = HALL
    hall.rect(hx, hy, hw, hh, TIMBER_DK)
    hall.frame(hx - 1, hy - 1, hw + 2, hh + 2, INK)
    hall.rect(hx, hy, hw, 1, IRON_DK).rect(hx, hy, 1, hh, IRON_DK)
    slots = c.layer("hall-slots")
    names = c.layer("hall-names")
    for i in range(5):
        sy = hy + 2 + i * 36
        slots.rect(hx, sy, hw, 32, P.earth.leather)
        grain(slots, hx + 1, sy + 1, hw - 2, 30, darker(P.earth.leather, 0.85), rng, 0.15)
        slots.frame(hx, sy, hw, 32, INK)
        bevel(slots, hx + 1, sy + 1, hw - 2, 30, mix(P.earth.leather, P.earth.oak, 0.45),
              darker(P.earth.leather, 0.75))
        # 28x28 face socket at the left
        fx, fy = hx + 2, sy + 2
        slots.rect(fx, fy, 28, 28, INK)
        slots.rect(fx + 1, fy + 1, 26, 26, TIMBER_DK)
        inset(slots, fx + 1, fy + 1, 26, 26, IRON_DK, TIMBER)
        # parchment line for the name
        nx, ny, nw, nh = hx + 33, sy + 10, hw - 37, 12
        names.rect(nx, ny, nw, nh, INK)
        names.rect(nx + 1, ny + 1, nw - 2, nh - 2, PARCH)
        names.rect(nx + 1, ny + 1, nw - 2, 1, PARCH_DK)
        brass_rivet(slots, hx + hw - 4, sy + 3)
        brass_rivet(slots, hx + hw - 4, sy + 27)

    # -- bottom panel: the heaviest part ---------------------------------------------------
    bottom = c.layer("bottom-panel")
    bottom.rect(0, 200, W, 70, darker(TIMBER, 0.85))
    grain(bottom, 0, 200, W, 70, TIMBER_DK, rng, 0.2)
    beam = c.layer("bottom-beam")                 # thick iron-strapped beam across the top
    beam.rect(0, 199, mx - 1, 1, IRON).rect(mx + mw + 1, 199, W - mx - mw - 1, 1, IRON)
    beam.rect(0, 200, W, 1, INK)
    beam.rect(0, 201, W, 2, IRON).rect(0, 201, W, 1, IRON_LT)
    beam.rect(0, 203, W, 1, INK)
    for xx in range(10, W - 4, 16):
        brass_rivet(beam, xx, 201)
    bosses = c.layer("bottom-bosses")
    for bx0 in (65, 353):                          # brass plates where the posts meet the beam
        bosses.rect(bx0, 199, 10, 7, INK)
        bosses.rect(bx0 + 1, 200, 8, 5, BRASS)
        bosses.rect(bx0 + 1, 200, 8, 1, BRASS_LT).rect(bx0 + 1, 200, 1, 5, BRASS_LT)
        bosses.rect(bx0 + 1, 204, 8, 1, BRASS_DK).rect(bx0 + 8, 200, 1, 5, BRASS_DK)
        rivet(bosses, bx0 + 4, 201)
    for xx in (0, W - 6):                          # brass end caps on the beam
        beam.rect(xx, 200, 6, 4, BRASS).rect(xx, 200, 6, 1, BRASS_LT).rect(xx, 203, 6, 1, BRASS_DK)
    posts2 = c.layer("bottom-posts")              # iron posts between the three bottom parts
    for px in (68, 356):
        posts2.rect(px, 204, 4, 66, IRON).rect(px, 204, 1, 66, IRON_LT).rect(px + 3, 204, 1, 66, IRON_DK)
        for yy in range(208, 268, 10):
            brass_rivet(posts2, px + 1, yy)
    for px in (0, 476):
        posts2.rect(px, 204, 4, 66, IRON).rect(px, 204, 1, 66, IRON_LT).rect(px + 3, 204, 1, 66, IRON_DK)
        for yy in range(208, 268, 10):
            brass_rivet(posts2, px + 1, yy)

    # portrait window rim
    pr = c.layer("portrait-rim")
    px_, py_, pw_, ph_ = PORTRAIT
    pr.frame(px_ - 1, py_ - 1, pw_ + 2, ph_ + 2, INK)

    # letter panel: iron ring with brass corners, flat parchment inside
    lp = c.layer("letter-panel")
    lx, ly, lw, lh = LETTER
    lp.rect(lx, ly, lw, lh, INK)
    lp.rect(lx + 1, ly + 1, lw - 2, lh - 2, IRON)
    lp.rect(lx + 1, ly + 1, lw - 2, 1, IRON_LT).rect(lx + 1, ly + 1, 1, lh - 2, IRON_LT)
    lp.rect(lx + 1, ly + lh - 2, lw - 2, 1, IRON_DK).rect(lx + lw - 2, ly + 1, 1, lh - 2, IRON_DK)
    lp.rect(lx + 2, ly + 2, lw - 4, lh - 4, IRON)
    lp.rect(lx + 3, ly + 3, lw - 6, lh - 6, IRON_DK)
    lp.rect(lx + 4, ly + 4, lw - 8, lh - 8, INK)
    parch = c.layer("letter-parchment")
    parch.rect(lx + 5, ly + 5, lw - 10, lh - 10, PARCH_LT)
    parch.rect(lx + 5, ly + 5, lw - 10, 1, PARCH).rect(lx + 5, ly + 5, 1, lh - 10, PARCH)
    lb = c.layer("letter-brass")
    brass_corner(lb, lx + 1, ly + 1, 1, 1, 7)
    brass_corner(lb, lx + lw - 2, ly + 1, -1, 1, 7)
    brass_corner(lb, lx + 1, ly + lh - 2, 1, -1, 7)
    brass_corner(lb, lx + lw - 2, ly + lh - 2, -1, -1, 7)

    # command panel: iron ring, timber inside, wells for 2 answers + end season + 4 seasons
    cp = c.layer("command-panel")
    cx, cy, cw, ch = COMMAND
    cp.rect(cx, cy, cw, ch, INK)
    cp.rect(cx + 1, cy + 1, cw - 2, ch - 2, IRON)
    cp.rect(cx + 1, cy + 1, cw - 2, 1, IRON_LT).rect(cx + 1, cy + 1, 1, ch - 2, IRON_LT)
    cp.rect(cx + 2, cy + 2, cw - 4, ch - 4, TIMBER_DK)
    grain(cp, cx + 2, cy + 2, cw - 4, ch - 4, darker(TIMBER_DK, 0.8), rng, 0.15)
    wells = c.layer("command-wells")
    bx = cx + 2                                   # 362: a 112 px button fills the inner width
    for by in (cy + 2, cy + 22):                  # answer buttons, 112 x 18
        wells.rect(bx, by, 112, 18, INK)
        wells.rect(bx + 1, by + 1, 110, 16, darker(TIMBER_DK, 0.8))
        wells.rect(bx + 1, by + 1, 110, 1, IRON_DK)
    ex, ey, ew, eh = bx + 66, cy + 44, 46, 18     # end-season button well
    wells.rect(ex, ey, ew, eh, INK)
    wells.rect(ex + 1, ey + 1, ew - 2, eh - 2, darker(TIMBER_DK, 0.8))
    wells.rect(ex + 1, ey + 1, ew - 2, 1, IRON_DK)
    seasons = c.layer("season-sockets")
    for k in range(4):                            # four round 16 x 16 season sockets
        sx, sy = bx + k * 16, cy + 45
        seasons.ellipse(sx + 8, sy + 8, 8, 8, INK)
        seasons.ellipse(sx + 8, sy + 8, 7, 7, IRON)
        seasons.ellipse(sx + 7.5, sy + 7.5, 6, 6, IRON_LT)
        seasons.ellipse(sx + 8, sy + 8, 6, 6, IRON)
        seasons.ellipse(sx + 8, sy + 8, 5, 5, INK)
        seasons.ellipse(sx + 8.5, sy + 8.5, 4, 4, IRON_DK)
    cb = c.layer("command-brass")
    brass_rivet(cb, cx + 1, cy + ch - 3)
    brass_rivet(cb, cx + cw - 3, cy + ch - 3)

    # -- holes: map window and portrait window are fully transparent -----------------------
    for l in c.layers:
        l.erase(*MAP)
        l.erase(*PORTRAIT)
    return c.save(OUT / "ui-frame.svg")


# =============================================================================================
# ui-scroll 400 x 240
# =============================================================================================
def ui_scroll():
    W, H = 400, 240
    c = Canvas(W, H)
    sheet = c.layer("sheet")
    x0, x1, y0, y1 = 22, 378, 22, 218             # paper between the rolls
    sheet.rect(x0, y0, x1 - x0, y1 - y0, PARCH_LT)
    # soft curl shading where the paper meets each roll
    sheet.rect(x0, y0, 6, y1 - y0, PARCH).rect(x0, y0, 2, y1 - y0, PARCH_DK)
    sheet.rect(x1 - 6, y0, 6, y1 - y0, PARCH).rect(x1 - 2, y0, 2, y1 - y0, PARCH_DK)
    sheet.rect(x0, y1 - 2, x1 - x0, 2, PARCH)       # lower edge in shadow
    sheet.rect(x0, y1 - 1, x1 - x0, 1, PARCH_DK)
    # a few gentle nicks in the long edges (keeps it hand-made, not ruled)
    for nx in (64, 141, 233, 309):
        sheet.erase(nx, y0, 3, 1)
        sheet.erase(nx + 40, y1 - 1, 4, 1)
    sheet.outline()

    def roll(cx, name):
        r = c.layer(f"{name}-roll")
        top, bot = 14, 226
        half = 11
        cols = [PARCH_DK, PARCH, PARCH_LT, PARCH_LT, lighter(PARCH_LT, 1.08), PARCH_LT, PARCH_LT, PARCH,
                PARCH, PARCH, PARCH_DK, PARCH_DK, P.earth.oak, P.earth.oak, darker(P.earth.oak, 0.85)]
        width = 2 * half
        for i in range(width):
            t = i / (width - 1)
            col = cols[min(len(cols) - 1, int(t * len(cols)))]
            r.rect(cx - half + i, top, 1, bot - top, col)
        # rolled paper end caps: spiral rings top and bottom
        for ey in (top, bot - 1):
            r.ellipse(cx, ey + 0.5, half, 3, PARCH)
            r.ellipse(cx, ey + 0.5, half - 3, 2, PARCH_DK)
            r.ellipse(cx, ey + 0.5, half - 6, 1, P.earth.oak)
        r.outline()
        # wooden handles with brass collars
        h = c.layer(f"{name}-handles")
        for hy0, hy1, ky in ((3, top - 2, 4), (bot + 2, H - 3, H - 5)):
            h.rect(cx - 3, hy0, 6, hy1 - hy0, P.earth.wood)
            h.rect(cx - 3, hy0, 2, hy1 - hy0, P.earth.oak)
            h.rect(cx + 2, hy0, 1, hy1 - hy0, P.earth.brown)
            h.ellipse(cx, ky, 7, 3.5, P.earth.wood)        # knob
            h.ellipse(cx - 2, ky - 1, 3, 1.5, P.earth.oak)
            h.rect(cx + 2, ky + 1, 4, 1, P.earth.brown)
        h.outline()
        b = c.layer(f"{name}-collars")
        for by in (top - 3, bot):
            b.rect(cx - half - 1, by, 2 * half + 2, 3, BRASS)
            b.rect(cx - half - 1, by, 2 * half + 2, 1, BRASS_LT)
            b.rect(cx - half - 1, by + 2, 2 * half + 2, 1, BRASS_DK)
            b.rect(cx + half - 3, by, 4, 3, BRASS_DK)
        b.outline()

    roll(14, "left")
    roll(W - 14, "right")
    return c.save(OUT / "ui-scroll.svg")


# =============================================================================================
# ui-title 240 x 64
# =============================================================================================
def letter_pixels(ch):
    """Pixel set of one carved capital, height 44, stroke 8. Returns (pixels, width)."""
    c = Canvas(48, 48)
    l = c.layer("x")
    k = "#000000"
    if ch == "F":
        w = 28
        l.rect(0, 0, 8, 44, k).rect(0, 0, 28, 8, k).rect(0, 19, 22, 7, k)
    elif ch == "E":
        w = 28
        l.rect(0, 0, 8, 44, k).rect(0, 0, 28, 8, k).rect(0, 18, 23, 7, k).rect(0, 36, 28, 8, k)
    elif ch == "U":
        w = 36
        l.rect(0, 0, 8, 38, k).rect(28, 0, 8, 38, k).rect(0, 30, 36, 14, k)
        for i in range(4):                       # round the outer bottom corners
            for j in range(4 - i):
                l.px.pop((i, 43 - j), None)
                l.px.pop((35 - i, 43 - j), None)
        for i in range(3):                       # fillet the inner bowl
            for j in range(3 - i):
                l.dot(8 + i, 29 - j, k).dot(27 - i, 29 - j, k)
    elif ch == "R":
        w = 33
        l.rect(0, 0, 8, 44, k).rect(0, 0, 27, 8, k).rect(25, 3, 8, 17, k).rect(0, 18, 28, 7, k)
        for p in ((32, 0), (32, 1), (32, 2), (31, 0), (31, 1), (30, 0), (32, 20), (32, 21), (31, 21),
                  (27, 0), (28, 0), (29, 0), (30, 1), (31, 2)):
            l.px.pop(p, None)
        l.rect(25, 1, 4, 2, k).rect(25, 20, 6, 1, k).rect(28, 2, 3, 1, k)
        l.poly([(13, 25), (22, 25), (33, 44), (24, 44)], k)
    elif ch == "I":
        w = 16
        l.rect(4, 0, 8, 44, k).rect(0, 0, 16, 6, k).rect(0, 38, 16, 6, k)
    elif ch == "A":
        w = 40
        l.poly([(14, 0), (22, 0), (10, 44), (0, 44)], k)
        l.poly([(18, 0), (26, 0), (40, 44), (30, 44)], k)
        l.rect(14, 0, 12, 8, k).rect(8, 28, 24, 7, k)
    return set(l.px), w


def ui_title():
    W, H = 240, 64
    c = Canvas(W, H)
    word = "FEURIA"
    gap = 5
    sets = [letter_pixels(ch) for ch in word]
    total = sum(w for _, w in sets) + gap * (len(word) - 1)
    x = (W - total) // 2
    y = 7
    FACE, FACE_LT, FACE_DK, FACE_DKK = P.earth.oak, P.earth.tan, P.earth.wood, P.earth.brown
    shadow = c.layer("drop-shadow")
    placed = []
    for ch, (pix, w) in zip(word, sets):
        placed.append((ch, {(px + x, py + y) for px, py in pix}, x, w))
        x += w + gap
    for ch, pix, lx, w in placed:
        for px, py in pix:
            for d in (1, 2, 3):
                shadow.dot(px + d, py + d, P.earth.darkest)
    orb_info = None
    for ch, pix, lx, w in placed:
        l = c.layer(f"letter-{ch.lower()}" + ("-2" if ch in [p[0] for p in placed[:placed.index((ch, pix, lx, w))]] else ""))
        for p in pix:
            l.dot(*p, FACE)
        # carved bevel: light on top/left faces, two dark steps on bottom/right faces
        src = set(pix)
        for (px, py) in pix:
            if (px, py - 1) not in src or (px - 1, py) not in src:
                l.dot(px, py, FACE_LT)
        for (px, py) in pix:
            if (px + 1, py) not in src or (px, py + 1) not in src:
                l.dot(px, py, FACE_DKK)
            elif (px + 2, py) not in src or (px, py + 2) not in src:
                l.dot(px, py, FACE_DK)
        # a carved groove down the middle of every stroke: the wood grain
        for (px, py) in pix:
            if all((px + dx, py + dy) in src for dx in (-3, -2, -1, 1, 2, 3) for dy in (0,)) and \
                    all((px, py + dy) in src for dy in (-3, -2, -1, 1, 2, 3)):
                if (py % 7 == 3 and (px + py * 5) % 13 < 4) or (px % 9 == 4 and (py + px * 3) % 15 < 3):
                    l.dot(px, py, mix(FACE, FACE_DK, 0.45))
        l.outline()
        if ch == "U":
            orb_info = (lx + w / 2, y + 22)
    # the orb resting in the cup of the U
    ox, oy = orb_info
    glow = c.layer("orb-glow")                    # warm light spilling on the inner faces of the U
    u_pix = placed[2][1]
    for (px, py) in u_pix:
        d = ((px + 0.5 - ox) ** 2 + (py + 0.5 - oy) ** 2) ** 0.5
        if d < 12.5:
            glow.dot(px, py, mix(FACE, P.warm.orb, 0.55))
        elif d < 15:
            glow.dot(px, py, mix(FACE, P.warm.orb, 0.25))
    orb = c.layer("orb")
    orb.ellipse(ox, oy, 8, 8, P.warm.orb_deep)
    orb.ellipse(ox - 0.5, oy - 0.5, 7, 7, P.warm.orb)
    orb.ellipse(ox - 2, oy - 2, 3.5, 3.5, P.warm.orb_glow)
    orb.dot(int(ox) - 3, int(oy) - 4, P.stone.bone)
    orb.outline()
    # small glints of light around the orb
    for gx, gy in ((-11, -9), (11, -10), (0, -13)):
        orb.dot(int(ox) + gx, int(oy) + gy, P.warm.orb_glow)
    return c.save(OUT / "ui-title.svg")


# =============================================================================================
# ui-crisis-banner 320 x 20
# =============================================================================================
def ui_crisis_banner():
    rng = random.Random(7)
    W, H = 320, 20
    c = Canvas(W, H)
    RED, RED_DK, GOLD = P.crisis.red, P.crisis.red_dark, P.crisis.warning
    cloth = c.layer("cloth")
    # torn lower edge: depth per column, random walk with occasional deep rips
    depth = []
    d = 16
    for x in range(W):
        d += rng.choice((-1, 0, 0, 1))
        if rng.random() < 0.06:
            d -= rng.randrange(2, 4)
        d = max(14, min(18, d))
        depth.append(d)
    # ragged ends: the outer few columns are shorter and torn
    for x in range(W):
        edge = min(x, W - 1 - x)
        bottom = depth[x] if edge > 6 else max(9, depth[x] - (7 - edge))
        top = 2 if edge > 2 else 3
        cloth.rect(x, top, 1, bottom - top + 1, RED)
    # a few V-shaped rips running up from the torn edge
    for rx, rd in ((27, 6), (118, 4), (205, 5), (291, 6)):
        for k in range(rd):
            yy = depth[rx] - k
            for xx in range(rx - (rd - k) // 2, rx + (rd - k) // 2 + 1):
                cloth.px.pop((xx, yy), None)
    # gold hem along the top
    cloth.rect(3, 4, W - 6, 1, GOLD)
    # shading: deeper red on the torn lower edge and on gentle folds near the ends
    src = dict(cloth.px)
    for (x, y), col in src.items():
        if col == RED and ((x, y + 1) not in src or (x + 1, y) not in src):
            cloth.dot(x, y, RED_DK)
    for fx in (12, 40, 280, 307):                  # soft folds near the ends, calm middle
        for y in range(6, H):
            if src.get((fx, y)) == RED:
                cloth.dot(fx, y, RED_DK)
            if src.get((fx - 1, y)) == RED:
                cloth.dot(fx - 1, y, lighter(RED, 1.08))
    cloth.outline()
    rod = c.layer("rod")                          # dark iron rod it hangs from
    rod.rect(0, 0, W, 3, IRON).rect(0, 0, W, 1, IRON_LT).rect(0, 2, W, 1, IRON_DK)
    for rx in range(8, W, 26):
        rod.rect(rx, 2, 3, 2, IRON_DK).dot(rx, 2, IRON_LT)
    return c.save(OUT / "ui-crisis-banner.svg")


JOBS = {"ui-frame": ui_frame, "ui-scroll": ui_scroll, "ui-title": ui_title, "ui-crisis-banner": ui_crisis_banner}

if __name__ == "__main__":
    for n in (sys.argv[1:] or JOBS):
        print(JOBS[n]())
