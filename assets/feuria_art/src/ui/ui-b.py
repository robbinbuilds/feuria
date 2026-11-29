#!/usr/bin/env python3
"""Feuria interface pieces, unit ui-b (brief List I): waiting-hall slots, buttons, season sockets,
the parameter meter and its marker. Standalone SVGs, nothing placed on the map.

Materials match the frame: dark timber plates, brass rims and rivets, flat parchment where the game
writes text. Every variant of an element is drawn by ONE base function (identical pixels), and the
state is added on top as its own layer (state-selected, state-crisis, ...), so Teo can edit the base
once and toggle states.

Run from the repo root:
    feuria_art/.venv/bin/python feuria_art/src/ui/ui-b.py
"""
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, OUTLINE, darker, lighter, mix  # noqa: E402

OUT = ROOT / "feuria_art" / "out" / "ui"

# --- shared materials --------------------------------------------------------------------------
BRASS_HI = P.warm.orb                      # lit brass edge (top-left)
BRASS = P.ameron.gold                      # brass body
BRASS_DK = darker(P.ameron.gold, 0.66)     # brass in shadow (lower-right)
WOOD_HI = P.earth.leather                  # timber, lit bevel
WOOD = P.earth.dark                        # timber plate
WOOD_GRAIN = P.earth.rust                  # grain streaks
WOOD_DK = P.earth.darkest                  # timber, shadow bevel
RECESS = P.earth.darkest                   # sunk socket floor
PARCH = P.earth.parchment
PARCH_HI = P.earth.parchment_light
PARCH_DK = P.earth.tan


def grid(layer, rows, x, y, legend):
    layer.grid(rows, x, y, legend)
    return layer


def cut_corners(layer, x, y, w, h, c=OUTLINE):
    """Round a 1px-outlined rectangle: drop the 4 corner pixels, ink the inner corner pixels."""
    for (cx, cy), (ix, iy) in (((x, y), (x + 1, y + 1)), ((x + w - 1, y), (x + w - 2, y + 1)),
                               ((x, y + h - 1), (x + 1, y + h - 2)),
                               ((x + w - 1, y + h - 1), (x + w - 2, y + h - 2))):
        layer.px.pop((cx, cy), None)
        layer.dot(ix, iy, c)


def bevel(layer, x, y, w, h, hi, lo):
    """1px bevel ring: top/left lit, bottom/right shaded."""
    layer.rect(x, y, w, 1, hi).rect(x, y, 1, h, hi)
    layer.rect(x, y + h - 1, w, 1, lo).rect(x + w - 1, y, 1, h, lo)


def rivet(layer, x, y):
    """2x2 brass rivet, lit top-left."""
    layer.dot(x, y, BRASS_HI).dot(x + 1, y, BRASS).dot(x, y + 1, BRASS).dot(x + 1, y + 1, BRASS_DK)


# =============================================================================================
# Waiting-hall slot 144x32
# =============================================================================================
SW, SH = 144, 32
SOCK = (2, 2, 28, 28)            # face socket (x, y, w, h), outline included
PARCH_BOX = (34, 6, 104, 20)     # name parchment (x, y, w, h), its ink edge included


def slot_base(c):
    plate = c.layer("timber-plate")
    plate.rect(0, 0, SW, SH, WOOD)
    rnd = random.Random(7)                        # fixed seed: grain is identical in every variant
    for _ in range(22):
        gy = rnd.randrange(2, SH - 2)
        gx = rnd.randrange(1, SW - 20)
        plate.rect(gx, gy, rnd.randrange(8, 34), 1, WOOD_GRAIN)
    bevel(plate, 1, 1, SW - 2, SH - 2, WOOD_HI, WOOD_DK)
    plate.frame(0, 0, SW, SH, OUTLINE)
    cut_corners(plate, 0, 0, SW, SH)

    rivets = c.layer("rivets")
    for rx in (31, 139):
        rivet(rivets, rx, 4)
        rivet(rivets, rx, 26)

    # face socket: ink ring, brass rim, sunk dark floor with an inner shadow along the top-left
    sx, sy, sw, sh = SOCK
    sock = c.layer("face-socket")
    sock.frame(sx, sy, sw, sh, OUTLINE)
    bevel(sock, sx + 1, sy + 1, sw - 2, sh - 2, BRASS_HI, BRASS_DK)
    sock.rect(sx + 2, sy + 2, sw - 4, sh - 4, RECESS)
    sock.rect(sx + 2, sy + 2, sw - 4, 1, OUTLINE).rect(sx + 2, sy + 2, 1, sh - 4, OUTLINE)
    sock.rect(sx + 3, sy + sh - 3, sw - 5, 1, WOOD).rect(sx + sw - 3, sy + 3, 1, sh - 5, WOOD)
    cut_corners(sock, sx, sy, sw, sh)

    # name parchment: calm flat field, thin ink edge, lit top row, shaded bottom row
    px, py, pw, ph = PARCH_BOX
    name = c.layer("name-parchment")
    name.rect(px, py, pw, ph, PARCH)
    name.rect(px + 1, py + 1, pw - 2, 1, PARCH_HI)
    name.rect(px + 1, py + ph - 2, pw - 2, 1, PARCH_DK).rect(px + pw - 2, py + 1, 1, ph - 2, PARCH_DK)
    name.frame(px, py, pw, ph, P.earth.darkest)
    cut_corners(name, px, py, pw, ph, P.earth.darkest)


def slot_selected():
    c = Canvas(SW, SH)
    slot_base(c)
    ring = c.layer("state-selected")
    bevel(ring, 1, 1, SW - 2, SH - 2, P.warm.orb_glow, P.warm.orb)
    for (x, y) in ((1, 1), (SW - 2, 1), (1, SH - 2), (SW - 2, SH - 2)):
        ring.dot(x, y, OUTLINE)
    # socket rim glows
    sx, sy, sw, sh = SOCK
    bevel(ring, sx + 1, sy + 1, sw - 2, sh - 2, P.warm.orb_glow, P.warm.orb)
    # brighter parchment (still flat, dark text reads even better)
    px, py, pw, ph = PARCH_BOX
    ring.rect(px + 1, py + 2, pw - 3, ph - 4, PARCH_HI)
    ring.rect(px + 1, py + 1, pw - 2, 1, P.season.snow)
    # brass pointer in the gap between socket and parchment
    grid(ring, ["kk..", "kOk.", "kOOk", "kOk.", "kk.."], 30, 13, {"k": OUTLINE, "O": P.warm.orb})
    ring.dot(31, 14, P.warm.orb_glow)
    return c


def slot_crisis():
    c = Canvas(SW, SH)
    slot_base(c)
    st = c.layer("state-crisis")
    bevel(st, 1, 1, SW - 2, SH - 2, P.crisis.red, P.crisis.red_dark)
    for (x, y) in ((1, 1), (SW - 2, 1), (1, SH - 2), (SW - 2, SH - 2)):
        st.dot(x, y, OUTLINE)
    sx, sy, sw, sh = SOCK
    bevel(st, sx + 1, sy + 1, sw - 2, sh - 2, P.crisis.red, P.crisis.red_dark)
    # red wax seal pressed on the right end of the parchment, a ribbon tail below it
    seal = c.layer("state-crisis-seal")
    R, RD, RH = P.crisis.red, P.crisis.red_dark, lighter(P.crisis.red, 1.18)
    grid(seal, [
        "....kkkkk....",
        "..kkRRRRRkk..",
        ".kRHHRRRRRRk.",
        ".kRHRRRRRRDk.",
        "kRHRRDDDRRRDk",
        "kRRRDRRRDRRDk",
        "kRRRDRHRDRRDk",
        "kRRRDRRRDRRDk",
        "kRRRRDDDRRDDk",
        ".kRRRRRRRRDk.",
        ".kDRRRRRRDDk.",
        "..kkDDDDDkk..",
        "....kkkkk....",
    ], 122, 3, {"k": OUTLINE, "R": R, "D": RD, "H": RH})
    grid(seal, [
        "kRk.kRk",
        "kRk.kRk",
        "kRk.kDk",
        "kDkkkDk",
        "kk...kk",
    ], 125, 16, {"k": OUTLINE, "R": R, "D": RD})
    return c


def flame(layer, x, y):
    """Small Ambio beacon: amber flame in a brass brazier (9x13)."""
    grid(layer, [
        "....k....",
        "...kFk...",
        "...kFFk..",
        "..kFSFk..",
        "..kFSSFk.",
        ".kFSSCSFk",
        ".kFSCCSFk",
        ".kFSCCSFk",
        "..kFSSFk.",
        "kkkkkkkkk",
        "kHBBBBBDk",
        ".kBBBBDk.",
        "..kkkkk..",
    ], x, y, {"k": OUTLINE, "F": P.ambio.flame, "S": P.ambio.spark, "C": P.ambio.flame_core,
              "H": BRASS_HI, "B": BRASS, "D": BRASS_DK})


def slot_ambitious():
    c = Canvas(SW, SH)
    slot_base(c)
    st = c.layer("state-ambitious")
    bevel(st, 1, 1, SW - 2, SH - 2, P.ambio.flame_core, P.ambio.flame)
    for (x, y) in ((1, 1), (SW - 2, 1), (1, SH - 2), (SW - 2, SH - 2)):
        st.dot(x, y, OUTLINE)
    sx, sy, sw, sh = SOCK
    bevel(st, sx + 1, sy + 1, sw - 2, sh - 2, P.ambio.flame_core, P.ambio.flame)
    # the 2px amber spark pin, on the socket's top-right corner (like ambitious Feurians wear)
    pin = c.layer("state-ambitious-spark-pin")
    grid(pin, [".kk.", "kCSk", "kSFk", ".kk."], sx + sw - 4, sy, {"k": OUTLINE, "C": P.ambio.flame_core,
                                                                  "S": P.ambio.spark, "F": P.ambio.flame})
    beacon = c.layer("state-ambitious-beacon")
    flame(beacon, 126, 9)
    return c


def slot_plain():
    c = Canvas(SW, SH)
    slot_base(c)
    return c


# =============================================================================================
# Button 112x18
# =============================================================================================
BW, BH = 112, 18


def button_base(c, dy=0, tone=None):
    """Raised brass-rimmed parchment button. dy=1 pushes it in by one pixel. tone() recolours."""
    t = tone or (lambda col: col)
    body = c.layer("button-body")
    # timber lip under the button (its thickness); gone when pushed in
    body.rect(1, 1, BW - 2, BH - 2, t(WOOD_DK))
    if dy:
        body.rect(1, 1, BW - 2, 1, t(OUTLINE))          # inner shadow above the sunk face
    top = 1 + dy
    rim_h = 15
    bevel(body, 1, top, BW - 2, rim_h, t(BRASS_HI), t(BRASS_DK))
    body.rect(2, top, BW - 4, 1, t(BRASS_HI))
    face = c.layer("button-face")
    face.rect(2, top + 1, BW - 4, rim_h - 2, t(PARCH))
    face.rect(2, top + 1, BW - 4, 1, t(PARCH_HI))
    face.rect(2, top + rim_h - 2, BW - 4, 1, t(PARCH_DK))
    face.rect(BW - 3, top + 1, 1, rim_h - 2, t(PARCH_DK))
    ink = c.layer("button-outline")
    ink.frame(0, 0, BW, BH, OUTLINE)
    cut_corners(ink, 0, 0, BW, BH)
    return c


def button_plain():
    return button_base(Canvas(BW, BH))


def button_hover():
    c = button_base(Canvas(BW, BH))
    lit = c.layer("state-hover-light")
    lit.rect(2, 1, BW - 4, 1, P.warm.orb_glow)            # brass rim catches the light
    lit.rect(2, 2, BW - 4, 1, P.warm.orb_glow)
    lit.rect(2, 3, BW - 4, 1, mix(PARCH_HI, P.warm.orb_glow, 0.5))
    lit.dot(1, 2, P.warm.orb).dot(BW - 2, 2, P.warm.orb)
    return c


def button_pressed():
    return button_base(Canvas(BW, BH), dy=1, tone=lambda col: darker(col, 0.84))


GREY = {BRASS_HI: P.stone.pale, BRASS: P.stone.light, BRASS_DK: P.stone.mid,
        PARCH: P.stone.chalk, PARCH_HI: mix(P.stone.chalk, P.stone.bone, 0.5), PARCH_DK: P.stone.pale,
        WOOD_DK: P.stone.dark, OUTLINE: OUTLINE}


def button_locked():
    c = button_base(Canvas(BW, BH), tone=lambda col: GREY.get(col, col))
    lock = c.layer("state-locked-padlock")
    grid(lock, [
        "..kkk..",
        ".kSSSk.",
        "kSkkkSk",
        "kSk.kSk",
        "kkkkkkk",
        "kLLLLLk",
        "kMMkMMk",
        "kMMkMMk",
        "kDDDDDk",
        "kkkkkkk",
    ], 5, 4, {"k": OUTLINE, "S": P.stone.mid, "L": P.stone.light, "M": P.stone.mid, "D": P.stone.dark})
    return c


# =============================================================================================
# Season socket 16x16
# =============================================================================================
def _disc():
    """Yields (x, y, r, light) for the 16x16 socket; light>0 faces the top-left."""
    for y in range(16):
        for x in range(16):
            dx, dy = x + 0.5 - 8, y + 0.5 - 8
            r = math.hypot(dx, dy)
            light = (-dx - dy) / (r * math.sqrt(2)) if r else 0
            yield x, y, r, light


def season_base(c):
    ring = c.layer("brass-ring")
    for x, y, r, lt in _disc():
        if 4.7 <= r < 6.9:
            ring.dot(x, y, BRASS_HI if lt > 0.45 else BRASS_DK if lt < -0.45 else BRASS)
    ring.outline()
    well = c.layer("socket-well")
    for x, y, r, lt in _disc():
        if r < 4.7:
            col = RECESS
            if r >= 3.6 and lt > 0.2:
                col = OUTLINE                      # shadow cast by the rim into the well
            elif r >= 3.6 and lt < -0.3:
                col = WOOD                         # far wall catches a little light
            well.dot(x, y, col)
    return c


def season_socket():
    return season_base(Canvas(16, 16))


def season_now():
    c = season_base(Canvas(16, 16))
    orb = c.layer("state-now-orb")
    for x, y, r, lt in _disc():
        if r < 4.7:
            col = P.warm.orb
            if r >= 3.4 and lt < -0.3:
                col = P.warm.orb_deep
            orb.dot(x, y, col)
    orb.rect(5, 5, 2, 2, P.warm.orb_glow).dot(7, 5, P.warm.orb_glow).dot(5, 7, P.warm.orb_glow)
    glow = c.layer("state-now-rim-glow")
    for x, y, r, lt in _disc():
        if 4.7 <= r < 6.9 and lt > 0.45:
            glow.dot(x, y, P.warm.orb_glow)
        elif 4.7 <= r < 5.6 and lt <= 0.45:
            glow.dot(x, y, P.warm.orb_deep)       # warm light spilling on the inner rim
    return c


# =============================================================================================
# Meter 56x6 and marker 3x8
# =============================================================================================
MW, MH = 56, 6
ZONE = 10


def meter():
    c = Canvas(MW, MH)
    mid = c.layer("track-middle")
    mid.rect(1, 1, MW - 2, 4, PARCH)
    mid.rect(1, 1, MW - 2, 1, PARCH_DK)           # sunk track: shadow along the top
    mid.rect(1, 4, MW - 2, 1, PARCH_HI)
    mid.dot(27, 4, P.earth.wood).dot(28, 4, P.earth.wood)     # centre tick
    red = c.layer("red-zones")
    for x0 in (1, MW - 1 - ZONE):
        red.rect(x0, 1, ZONE, 4, P.crisis.red)
        red.rect(x0, 1, ZONE, 1, P.crisis.red_dark)
        red.rect(x0, 4, ZONE, 1, lighter(P.crisis.red, 1.12))
    ticks = c.layer("brass-dividers")
    for x in (1 + ZONE, MW - 2 - ZONE):
        ticks.rect(x, 1, 1, 4, BRASS).dot(x, 1, BRASS_DK)
    ink = c.layer("track-outline")
    ink.frame(0, 0, MW, MH, OUTLINE)
    cut_corners(ink, 0, 0, MW, MH)
    return c


def meter_marker():
    c = Canvas(3, 8)
    m = c.layer("brass-marker")
    grid(m, ["kkk", "kHk", "kHk", "kBk", "kBk", "kBk", "kDk", "kkk"], 0, 0,
         {"k": OUTLINE, "H": BRASS_HI, "B": BRASS, "D": BRASS_DK})
    return c


FILES = {
    "ui-slot": slot_plain, "ui-slot-selected": slot_selected, "ui-slot-crisis": slot_crisis,
    "ui-slot-ambitious": slot_ambitious,
    "ui-button": button_plain, "ui-button-hover": button_hover, "ui-button-pressed": button_pressed,
    "ui-button-locked": button_locked,
    "ui-season-socket": season_socket, "ui-season-now": season_now,
    "ui-meter": meter, "ui-meter-marker": meter_marker,
}

if __name__ == "__main__":
    for name, fn in FILES.items():
        print(fn().save(OUT / f"{name}.svg"))
