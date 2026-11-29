#!/usr/bin/env python3
"""Feuria crises, unit "crisis-unity": the two Unity crisis cards (320x180 full scenes).

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/crises/crisis-unity.py [low|high]
Writes feuria_art/out/crises/crisis-unity-low.svg and crisis-unity-high.svg

Method (see feuria_art/examples/example_scene.py): the setting is drawn in code with pixl, back to
front, one layer per meaning; figures, drakes and wagons come from espresso (work/.../esp/*.svg)
through pixel_scene.py --fit contain (--chibi for people) and are placed with anchor="feet".
Light: top-left. Values are built for a one-ink print: pale sky, river and window light against
dark stone, timber and outlined figures.

low  : "The terrazones act alone"  - the bridge close up, a lowered toll barrier in the middle,
       a Hartmark and a Lowmere toll keeper arguing across it, wagons backed up on both sides,
       a driver asleep on his load.
high : "Rigid consensus" - a council hall with one very long table, dozens of delegates, a
       mountain of scrolls, candles burnt to stubs; through the window a half-built crane and a
       weaver waiting with her arms crossed.
"""
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix, OUTLINE  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "crises" / "crisis-unity"
ESP = WORK / "esp"
OUT = ROOT / "feuria_art" / "out" / "crises"
W, H = 320, 180


def actor(name, size, chibi=True, flip=False):
    """espresso SVG -> Feuria pixel sprite sized for the scene (cached in WORK/px)."""
    dst = WORK / "px" / f"{name}.svg"
    if not (ESP / f"{name}.svg").exists():
        print(f"  (missing espresso {name}, skipped)")
        return None
    args = [PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(ESP / f"{name}.svg"), str(dst),
            "--size", size, "--fit", "contain", "--name", name]
    if chibi:
        args.append("--chibi")
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL)
    s = sprite(dst)
    return s.flipped() if flip else s


def hood_over_cap(c, prefix):
    """Turn espresso's flat cap on the Hartmark keeper into a soft red-brown hood with gold trim.

    The cap layer is recoloured and renamed '<prefix>_hood', and a drape is added over the back of
    the head down to the shoulders (the keeper faces right, so the drape hangs on the left)."""
    L = {l.name: l for l in c.layers}
    cap = L.get(f"{prefix}_flat-cap")
    if cap is None:
        return
    cap.name = f"{prefix}_hood"
    cloth, shadow, light = P.terrazone.hartmark, darker(P.terrazone.hartmark), lighter(P.terrazone.hartmark)
    inner = darker(P.terrazone.hartmark, 0.55)
    tone = {"#4e3c30": cloth, "#3c2e25": shadow, "#9b8563": light, "#c7ab80": light}
    brim = {"#2e2c2e", "#232223", "#161414"}
    old = dict(cap.px)
    for (x, y), col in old.items():
        if col in brim:                                   # the visor becomes the hood's opening edge
            top = (x, y - 1) not in old or old[(x, y - 1)] not in brim
            cap.px[(x, y)] = P.terrazone.hartmark_trim if top else inner
        else:
            cap.px[(x, y)] = tone.get(col, cloth)
    # drape over the back of the head and neck, flaring onto the shoulders
    fig = set()
    for l in c.layers:
        if l.name.startswith(prefix + "_"):
            fig |= set(l.px)
    drape = {}
    for y in range(84, 104):
        left = 101 - max(0, y - 90) // 3
        right = 110 if y < 98 else 110 + (y - 97)
        for x in range(left, right + 1):
            if (x, y) in cap.px:
                continue
            if x == right and y >= 87:
                drape[(x, y)] = P.terrazone.hartmark_trim     # gold trim framing the face
            elif x == right - 1 and y >= 87:
                drape[(x, y)] = inner
            elif x <= left + 1:
                drape[(x, y)] = mix(cloth, light, 0.4) if y < 96 else cloth   # lit from the top-left
            else:
                drape[(x, y)] = shadow if (y >= 100 and x > left + 4) else cloth
    cap.px.update(drape)
    for (x, y) in list(drape):                            # outline only where the drape meets the scene
        for nx, ny in ((x - 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in cap.px and (nx, ny) not in fig:
                cap.px[(nx, ny)] = OUTLINE


def put(c, spr, x, y, prefix):
    if spr is not None:
        c.place(spr, x, y, prefix=prefix, anchor="feet")


# Emblems as ASCII grids (shared by both cards so the pair stays consistent)
LOOM_SHUTTLE = ["...cccccc...",          # horizontal pointed spindle (boat shape), no corner pixels,
                ".cccccccccc.",
                "ccc.oooo.ccc",          # darker slot for the bobbin
                ".cccccccccc.",
                "...cccccc..."]
DRAKE_HEAD_10 = [".......yy.",           # carved drake head in profile facing left:
                 "......yy..",           # swept-back horn,
                 "...yyyyyy.",
                 ".yyyyyyyyy",
                 "yyyyyy.yyy",           # eye,
                 "yyyyyyyyy.",
                 ".......yyy",           # open jaw,
                 "..yyyy.yyy",
                 "......yyy.",           # neck
                 ".....yyy.."]
WHEAT_SHEAF_10 = [".g..g..g..",          # wheat sheaf: three ears fanned out,
                  "ggg.g.ggg.",
                  ".g.ggg.g..",
                  "..g.g.g...",
                  "...ggg....",
                  "...ttt....",          # tied band,
                  "...ggg....",
                  "..g.g.g...",          # splayed stalks
                  ".g..g..g..",
                  "g...g...g."]


def banner(l, x, y, w, h, cloth, trim, pole=True):
    """A hanging banner with a swallow-tail bottom and a trim band, on a short crossbar."""
    if pole:
        l.rect(x - 1, y - 1, w + 2, 1, P.earth.wood)
    l.rect(x, y, w, h, cloth)
    l.rect(x, y + 1, w, 1, trim)
    for i in range(w // 2 + 1):                       # swallow-tail notch
        l.rect(x + i, y + h, 1, max(0, 3 - abs(i - w // 4) // 1), cloth)
        l.rect(x + w - 1 - i, y + h, 1, max(0, 3 - abs(i - w // 4) // 1), cloth)
    l.erase(x + w // 2 - 1, y + h, 2, 3)
    return l


# ------------------------------------------------------------------------------------------------
# crisis-unity-low: the terrazones act alone
# ------------------------------------------------------------------------------------------------
def unity_low():
    rnd = random.Random(21)
    c = Canvas(W, H)
    # late-afternoon sky, pale so the dark parapet and figures stand out
    sky = c.layer("sky")
    for i, col in enumerate((P.sky.spring, mix(P.sky.spring, P.sky.spring_light, 0.5), P.sky.spring_light,
                             mix(P.sky.spring_light, P.earth.parchment_light, 0.5))):
        sky.rect(0, i * 16, W, 16 if i < 3 else 20, col)
    clouds = c.layer("clouds")
    for cx, cy, rx in ((40, 14, 30), (72, 10, 18), (200, 20, 36), (250, 12, 22), (300, 28, 20)):
        clouds.ellipse(cx, cy, rx, rx * 0.25, P.stone.bone)
        clouds.ellipse(cx + rx * 0.3, cy + 2, rx * 0.6, rx * 0.15, P.sky.winter)
    # far banks: Hartmark town (left, red-brown roofs, dark wood hill) and Lowmere (right, slate roofs)
    hills = c.layer("far-hills")
    hills.poly([(0, 44), (40, 36), (90, 42), (130, 50), (130, 62), (0, 62)], P.green.forest)
    hills.poly([(190, 50), (230, 40), (280, 36), (320, 42), (320, 62), (190, 62)], P.sky.mountain_far)
    hills.poly([(0, 52), (50, 48), (100, 52), (130, 56), (130, 62), (0, 62)], P.green.forest_dark)
    hills.shade()
    town_l = c.layer("hartmark-town")
    for x, w, h in ((6, 12, 10), (20, 9, 8), (32, 14, 12), (50, 10, 7), (64, 12, 9), (82, 9, 6), (96, 11, 8)):
        town_l.rect(x, 62 - h, w, h, P.earth.oak)
        town_l.rect(x, 62 - h, 1, h, P.earth.tan)
        town_l.poly([(x - 1, 62 - h), (x + w // 2, 62 - h - 6), (x + w + 1, 62 - h)], P.terrazone.hartmark)
        town_l.rect(x + w // 2 - 1, 62 - h + 3, 2, 2, P.earth.darkest)
    town_l.rect(42, 34, 4, 18, P.earth.wood)                          # watchtower
    town_l.poly([(40, 34), (44, 27), (48, 34)], P.terrazone.hartmark)
    town_l.shade().outline(P.earth.darkest)
    town_r = c.layer("lowmere-town")
    for x, w, h in ((204, 11, 9), (218, 14, 11), (236, 9, 7), (250, 12, 10), (266, 10, 8), (282, 13, 10),
                    (300, 10, 7)):
        town_r.rect(x, 62 - h, w, h, P.stone.chalk)
        town_r.rect(x, 62 - h, 1, h, P.stone.bone)
        town_r.poly([(x - 1, 62 - h), (x + w // 2, 62 - h - 5), (x + w + 1, 62 - h)], P.terrazone.lowmere)
        town_r.rect(x + w // 2 - 1, 62 - h + 3, 2, 2, P.stone.dark)
    town_r.rect(272, 26, 6, 28, P.stone.chalk)                        # academy tower
    town_r.poly([(270, 26), (275, 18), (280, 26)], P.terrazone.lowmere)
    town_r.shade().outline(P.stone.dark)
    # the river under the bridge
    river = c.layer("river")
    river.rect(0, 62, W, 34, P.water.sea)
    river.rect(0, 62, W, 2, P.water.deep)
    for x, y, n in ((10, 70, 20), (60, 76, 14), (120, 68, 26), (170, 80, 18), (220, 72, 22), (280, 78, 16),
                    (30, 86, 18), (140, 88, 22), (250, 88, 18)):
        river.rect(x, y, n, 1, P.water.foam).rect(x + 4, y + 1, n - 8, 1, P.water.shallow)
    # back parapet of the bridge: heavy stone, pale coping, dark joints
    par = c.layer("back-parapet")
    par.rect(0, 92, W, 26, P.stone.mid)
    for y in range(96, 118, 7):
        off = 0 if (y // 7) % 2 else 9
        for x in range(-9 + off, W, 18):
            par.rect(x, y, 1, 7, P.stone.dark)
        par.rect(0, y, W, 1, P.stone.dark)
    par.rect(0, 89, W, 4, P.stone.chalk)                               # coping stones
    for x in range(0, W, 22):
        par.rect(x, 89, 1, 4, P.stone.light)
    par.rect(0, 93, W, 1, P.stone.dark)
    # the boundary in the middle of the bridge: two pillars, each topped by its own banner pole
    pil = c.layer("boundary-pillars")
    for px in (128, 184):
        pil.rect(px, 74, 10, 44, P.stone.light)
        pil.rect(px, 74, 2, 44, P.stone.chalk)
        pil.rect(px - 2, 72, 14, 3, P.stone.chalk)
    pil.shade().outline()
    poles = c.layer("banner-poles")
    poles.rect(132, 20, 2, 52, P.earth.wood).rect(188, 20, 2, 52, P.earth.wood)
    poles.rect(131, 18, 4, 2, P.terrazone.hartmark_trim).rect(187, 18, 4, 2, P.terrazone.lowmere_trim)
    poles.outline()
    flags = c.layer("terrazone-banners")
    banner(flags, 116, 24, 14, 26, P.terrazone.hartmark, P.terrazone.hartmark_trim)   # Hartmark faces west
    banner(flags, 192, 24, 14, 26, P.terrazone.lowmere, P.terrazone.lowmere_trim)     # Lowmere faces east
    flags.rect(115, 23, 18, 1, P.earth.wood).rect(190, 23, 18, 1, P.earth.wood)
    flags.shade().outline()
    emblems = c.layer("banner-emblems")
    emblems.grid(DRAKE_HEAD_10, 118, 29, {"y": P.terrazone.hartmark_trim})   # drake head (Hartmark)
    emblems.grid(LOOM_SHUTTLE, 193, 33,                               # loom shuttle (Lowmere)
                 {"c": P.terrazone.lowmere_trim, "o": darker(P.terrazone.lowmere, 0.6)})
    # the bridge deck: cobbles, receding slightly to the parapet
    deck = c.layer("deck")
    deck.rect(0, 118, W, 62, P.stone.pale)
    deck.rect(0, 118, W, 3, P.stone.mid)                                # shadow under the parapet
    for row, y in enumerate(range(124, 180, 6)):
        deck.rect(0, y, W, 1, P.stone.light)
        step = 10 + row * 2
        off = (row % 2) * step // 2
        for x in range(off, W, step):
            deck.rect(x, y - 5, 1, 5, P.stone.light)
    deck.rect(0, 123, W, 1, P.stone.light)
    # wheel ruts / the worn lanes
    ruts = c.layer("deck-ruts")
    for y in (138, 142):
        ruts.rect(0, y, W, 1, P.stone.mid)
    # the seam where the two halves meet: a line of darker stones across the deck
    seam = c.layer("boundary-seam")
    seam.poly([(160, 118), (168, 118), (170, 180), (158, 180)], P.stone.light)
    for y in range(120, 180, 4):
        seam.rect(160 + (y - 118) // 30, y, 8, 1, P.stone.mid)
    # queued wagons on the far lane (drakes facing the barrier), back to front
    wagon_l = actor("wagon_sleeper", "96x62", chibi=False)
    wagon_r = actor("wagon_barrels", "92x62", chibi=False, flip=True)
    drake_l = actor("drake", "62x46", chibi=False)
    drake_r = actor("drake", "62x46", chibi=False, flip=True)
    # a further queued wagon cut by each frame edge: shows the line keeps going
    tail = c.layer("queue-tails")
    for x0, d in ((-14, 1),):
        tail.rect(x0, 112, 24, 18, P.earth.wood)
        tail.rect(x0, 108, 24, 5, P.earth.tan)
        tail.ellipse(x0 + 12, 103, 12, 7, P.earth.parchment)            # canvas top
        tail.ellipse(x0 + 12 + 8 * d, 132, 5, 5, P.earth.dark)
        tail.ellipse(x0 + 12 + 8 * d, 132, 2, 2, P.earth.oak)
    tail.shade().outline()
    put(c, wagon_l, 34, 140, "wagon-west")
    put(c, drake_l, 80, 140, "drake-west")
    put(c, wagon_r, 318, 140, "wagon-east")
    put(c, drake_r, 278, 140, "drake-east")
    # the toll barrier: two timber posts, a lowered boom striped in both colours, a toll box
    bar = c.layer("toll-barrier")
    bar.rect(142, 114, 6, 40, P.earth.wood).rect(142, 114, 2, 40, P.earth.oak)
    bar.rect(184, 128, 5, 26, P.earth.wood).rect(184, 128, 1, 26, P.earth.oak)
    bar.rect(140, 112, 10, 3, P.earth.brown)
    bar.ellipse(145, 110, 3, 3, P.stone.dark)                            # counterweight
    bar.rect(132, 122, 32, 5, P.terrazone.hartmark)                      # boom: Hartmark half, plain cloth colour
    bar.rect(164, 122, 32, 5, P.terrazone.lowmere)                       # Lowmere half
    bar.rect(162, 122, 4, 5, P.earth.wood)                               # wood band where the halves are pegged
    bar.rect(162, 123, 1, 3, P.earth.oak)
    bar.rect(132, 122, 30, 1, lighter(P.terrazone.hartmark))             # lit top edge
    bar.rect(166, 122, 30, 1, lighter(P.terrazone.lowmere))
    bar.rect(182, 126, 9, 2, P.earth.brown)                              # the boom rests in the fork
    bar.shade().outline()
    chain = c.layer("barrier-padlock")                                   # padlocked shut
    chain.rect(185, 128, 3, 4, P.stone.dark).rect(185, 128, 3, 1, P.stone.pale)
    chain.frame(185, 126, 3, 3, P.stone.light)
    # toll boxes on stands, one at each keeper's side
    box = c.layer("toll-boxes")
    for bx, col in ():
        box.rect(bx + 3, 140, 2, 20, P.earth.wood)
        box.rect(bx, 132, 8, 8, col).rect(bx, 132, 8, 2, darker(col))
        box.rect(bx + 3, 132, 2, 1, P.stone.black)                       # coin slot
    box.shade().outline()
    # foreground: the two keepers arguing across the barrier
    hart = actor("keeper_hart", "84x104")
    low = actor("keeper_low", "60x76", flip=True)              # half-length: stands behind the half-door
    # the Lowmere toll booth: posts and a slate roof behind her, a half-door in front of her
    booth = c.layer("lowmere-booth")
    booth.rect(198, 70, 4, 76, P.earth.wood).rect(198, 70, 1, 76, P.earth.oak)
    booth.rect(250, 70, 4, 76, P.earth.wood).rect(250, 70, 1, 76, P.earth.oak)
    booth.rect(202, 72, 48, 72, darker(P.terrazone.lowmere, 0.6))      # dark booth interior
    booth.shade().outline()
    roof = c.layer("lowmere-booth-roof")
    roof.poly([(192, 70), (200, 60), (252, 60), (260, 70)], P.terrazone.lowmere)
    roof.rect(192, 70, 68, 2, P.terrazone.lowmere_trim)
    for x in range(202, 252, 6):
        roof.rect(x, 62, 1, 8, darker(P.terrazone.lowmere))
    roof.shade().outline()
    put(c, hart, 122, 174, "keeper-hartmark")
    hood_over_cap(c, "keeper-hartmark")                 # a soft hood, not a 1920s flat cap
    put(c, low, 224, 152, "keeper-lowmere")
    door = c.layer("lowmere-booth-half-door")
    door.rect(194, 142, 64, 4, P.terrazone.lowmere_trim)                 # counter
    door.rect(196, 146, 60, 28, P.terrazone.lowmere)
    door.frame(200, 150, 24, 20, darker(P.terrazone.lowmere)).frame(228, 150, 24, 20, darker(P.terrazone.lowmere))
    door.rect(238, 140, 10, 2, P.stone.black)                             # coin dish on the counter
    door.rect(239, 139, 3, 1, P.warm.orb_deep)
    door.shade().outline()
    # shouting marks between them (pure shapes, no letters)
    shout = c.layer("argument-marks")
    for x, y, d in ((160, 70, 1), (190, 66, -1)):
        shout.line(x, y, x + 3 * d, y - 4, OUTLINE).line(x + 2 * d, y + 2, x + 6 * d, y - 1, OUTLINE)
        shout.line(x + 3 * d, y + 5, x + 7 * d, y + 4, OUTLINE)
    # foreground cobble lip and a dropped coin, frames the bottom edge
    lip = c.layer("foreground-kerb")
    lip.rect(0, 174, W, 6, P.stone.light)
    lip.rect(0, 174, W, 1, P.stone.chalk)
    for x in range(0, W, 16):
        lip.rect(x, 175, 1, 5, P.stone.mid)
    return c


# ------------------------------------------------------------------------------------------------
# crisis-unity-high: rigid consensus
# ------------------------------------------------------------------------------------------------
def scroll_roll(l, x, y, w, col=None, ribbon=True):
    """A rolled scroll lying sideways: body, lit top line, dark end caps, tied ribbon."""
    col = col or P.earth.parchment
    l.rect(x, y, w, 4, col)
    l.rect(x, y, w, 1, P.earth.parchment_light)
    l.rect(x, y + 3, w, 1, P.earth.tan)
    l.rect(x, y, 1, 4, P.earth.oak).rect(x + w - 1, y, 1, 4, P.earth.oak)
    if ribbon:
        l.rect(x + w // 2, y, 1, 4, P.crisis.red_dark)
    return l


def unity_high():
    rnd = random.Random(33)
    c = Canvas(W, H)
    # dark stone hall wall
    wall = c.layer("hall-wall")
    wall.rect(0, 0, W, 112, P.stone.dark)
    for y in range(0, 112, 8):
        off = 0 if (y // 8) % 2 else 10
        for x in range(-10 + off, W, 20):
            wall.rect(x + 1, y + 1, 18, 6, mix(P.stone.dark, P.stone.mid, 0.35))
    # vaulted ceiling beams
    beams = c.layer("ceiling-beams")
    beams.rect(0, 0, W, 6, P.earth.darkest)
    for x in range(8, W, 52):
        beams.poly([(x, 6), (x + 10, 6), (x + 6, 14), (x + 4, 14)], P.earth.darkest)
    # the window: tall arch, bright day outside
    WX, WY, WW, WH = 202, 16, 86, 80
    win = c.layer("window-sky")
    for i, col in enumerate((P.sky.spring, mix(P.sky.spring, P.sky.spring_light, 0.5), P.sky.spring_light)):
        win.rect(WX, WY + i * 20, WW, 20, col)
    win.rect(WX, WY + 60, WW, 20, P.sky.spring_light)
    out_c = c.layer("window-clouds")
    out_c.ellipse(222, 26, 14, 3, P.stone.bone).ellipse(270, 34, 12, 3, P.stone.bone)
    town = c.layer("window-town")
    town.rect(WX, 76, WW, 20, P.green.field)
    town.rect(WX, 76, WW, 2, P.green.leaf)
    for x, w, h in ((204, 12, 8), (276, 10, 10)):
        town.rect(x, 76 - h, w, h, P.stone.chalk)
        town.poly([(x - 1, 76 - h), (x + w // 2, 76 - h - 5), (x + w + 1, 76 - h)], P.terrazone.lowmere)
    town.shade()
    # the half-built crane: a timber frame tower with scaffold, jib, rope and a hanging stone
    crane = c.layer("window-half-built-crane")
    crane.rect(228, 34, 3, 42, P.earth.wood).rect(242, 44, 3, 32, P.earth.wood)
    for y in range(40, 76, 9):
        crane.line(229, y, 244, y + 6, P.earth.oak)
        crane.rect(229, y, 15, 1, P.earth.wood)
    crane.line(224, 34, 262, 28, P.earth.wood).line(224, 35, 262, 29, P.earth.wood)   # jib
    crane.line(229, 34, 236, 24, P.earth.wood)
    crane.line(236, 24, 262, 28, P.earth.brown)
    crane.rect(259, 30, 1, 22, P.earth.darkest)                          # rope, load stuck halfway
    crane.rect(256, 52, 7, 5, P.stone.light).rect(256, 52, 7, 1, P.stone.chalk)
    crane.rect(244, 44, 6, 1, P.earth.wood)                              # unfinished side beam
    crane.rect(224, 70, 26, 6, P.stone.light)                            # stone base, half laid
    crane.rect(224, 66, 14, 4, P.stone.light)
    crane.shade().outline(P.earth.darkest)
    weaver = actor("weaver", "34x40", flip=True)                 # half-length, seen over the sill
    if weaver is not None:
        c.place(weaver, 272, 96, prefix="window-weaver", anchor="feet")
    # window frame: stone arch, mullion and lead bars
    frame = c.layer("window-frame")
    frame.rect(WX - 4, WY, 4, WH + 4, P.stone.light).rect(WX + WW, WY, 4, WH + 4, P.stone.light)
    frame.rect(WX - 6, WY + WH, WW + 12, 4, P.stone.chalk)               # sill
    for i in range(WW // 2 + 5):
        y = WY - int(((WW / 2 + 4) ** 2 - (i - WW / 2 - 4 + 0.5) ** 2) ** 0.5 * 0.28)
        frame.rect(WX - 4 + i, y - 4, 1, WY - y + 4, P.stone.light)
        frame.rect(WX + WW + 3 - i, y - 4, 1, WY - y + 4, P.stone.light)
    frame.rect(WX + WW // 2 - 1, WY, 3, WH, P.stone.light)
    frame.rect(WX, WY + 38, WW, 2, P.stone.light)
    frame.shade().outline(P.stone.black)
    # arch fill above the opening stays wall (cut the sky above the arch curve)
    # light falling in from the window
    shaft = c.layer("window-light")
    shaft.dither(150, 112, 120, 68, mix(P.earth.dark, P.earth.parchment, 0.45), 0.25)
    # the three terrazone banners on the left wall (one mast each: they no longer share one)
    flags = c.layer("wall-banners")
    for x, cloth, trim in ((24, P.terrazone.hartmark, P.terrazone.hartmark_trim),
                           (64, P.terrazone.franiona, P.terrazone.franiona_trim),
                           (104, P.terrazone.lowmere, P.terrazone.lowmere_trim)):
        flags.rect(x - 2, 14, 22, 2, P.earth.wood)
        banner(flags, x, 16, 18, 44, cloth, trim, pole=False)
        flags.rect(x, 20, 18, 1, trim)
    flags.shade().outline()
    marks = c.layer("wall-banner-emblems")
    marks.grid(DRAKE_HEAD_10, 28, 27, {"y": P.terrazone.hartmark_trim})
    marks.grid(WHEAT_SHEAF_10, 68, 27, {"g": P.green.leaf, "t": darker(P.terrazone.franiona, 0.5)})
    marks.grid(LOOM_SHUTTLE, 107, 29,                               # same shuttle as the low card
               {"c": P.terrazone.lowmere_trim, "o": darker(P.terrazone.lowmere, 0.6)})
    # far-side delegates: a long row of heads and shoulders behind the table (dozens)
    rows = c.layer("delegates-far")
    robes = (P.terrazone.hartmark, P.terrazone.lowmere, P.terrazone.franiona, P.earth.leather,
             P.terrazone.hartmark, P.stone.mid, P.terrazone.lowmere)
    skins = (P.skin.light, P.skin.mid, P.skin.warm, P.skin.tan)
    hairs = (P.stone.chalk, P.earth.dark, P.stone.pale, P.earth.brown, P.stone.bone, P.earth.darkest)
    heads = []
    for i, x in enumerate(range(2, W, 13)):
        hy = 90 + rnd.choice((0, 1, 2))
        robe = robes[(i * 3) % len(robes)]
        rows.poly([(x - 1, 110), (x + 1, hy + 9), (x + 9, hy + 9), (x + 11, 110)], robe)
        rows.rect(x + 4, hy + 9, 3, 2, P.stone.bone)                     # collar
        rows.rect(x + 2, hy, 7, 8, skins[i % len(skins)])
        hair = hairs[(i * 5) % len(hairs)]
        rows.rect(x + 2, hy - 1, 7, 2, hair)
        if i % 3 == 0:
            rows.rect(x + 1, hy, 1, 5, hair).rect(x + 9, hy, 1, 5, hair)    # long hair / hood
        if i % 4 == 1:
            rows.rect(x + 3, hy + 6, 5, 3, P.stone.chalk)                # white beard
        heads.append((x, hy))
    rows.shade().outline(P.stone.black)
    eyes = c.layer("delegates-far-eyes")
    for i, (x, hy) in enumerate(heads):
        if i % 5 == 2:                                                   # dozing: closed eyes
            eyes.rect(x + 3, hy + 4, 2, 1, P.skin.deep).rect(x + 6, hy + 4, 2, 1, P.skin.deep)
        else:
            eyes.dot(x + 4, hy + 3, P.stone.black).dot(x + 7, hy + 3, P.stone.black)
    # stone floor
    floor = c.layer("floor")
    floor.rect(0, 124, W, 56, P.earth.dark)
    for y in range(130, 180, 10):
        floor.rect(0, y, W, 1, P.earth.darkest)
        off = 0 if (y // 10) % 2 else 16
        for x in range(off, W, 32):
            floor.rect(x, y - 9, 1, 9, P.earth.darkest)
    # the very long table, running out of frame on both sides
    tab = c.layer("long-table")
    tab.rect(0, 106, W, 10, P.earth.wood)
    tab.rect(0, 106, W, 1, P.earth.oak)
    for x in range(0, W, 40):
        tab.rect(x + 13, 108, 18, 1, P.earth.oak)                        # wood grain
    tab.rect(0, 116, W, 8, P.earth.brown)
    tab.rect(0, 116, W, 1, P.earth.darkest)
    for x in range(10, W, 60):
        tab.rect(x, 124, 6, 22, P.earth.brown).rect(x + 4, 124, 2, 22, P.earth.rust)
    tab.rect(0, 123, W, 1, P.earth.rust)
    # papers and loose scrolls all along the table
    clutter = c.layer("table-papers")
    for x in range(4, W, 23):
        if 112 < x < 196:
            continue
        clutter.rect(x, 108, 9, 5, P.earth.parchment_light)
        clutter.rect(x + 1, 110, 6, 1, P.stone.light)
        if (x // 23) % 2:
            scroll_roll(clutter, x + 10, 106, 9)
    # candles burnt down to stubs: brass holders, short wax, long drips, a thread of smoke
    cand = c.layer("candle-stubs")
    smoke = c.layer("candle-smoke")
    for x in (20, 66, 98, 214, 256, 300):
        cand.rect(x - 3, 108, 8, 2, P.earth.brown).rect(x, 105, 2, 3, P.earth.brown)
        cand.rect(x - 1, 102, 4, 3, P.stone.bone)                         # stub, barely a finger tall
        cand.rect(x - 2, 104, 1, 4, P.stone.bone).rect(x + 3, 104, 1, 3, P.stone.bone)   # wax drips
        cand.rect(x - 4, 107, 3, 1, P.stone.bone)                         # puddle of wax
        cand.rect(x + 1, 101, 1, 1, P.stone.black)                        # burnt-out wick
        for j in range(6):
            smoke.dot(x + 1 + (j % 3 == 1) - (j % 3 == 2), 99 - j * 2, P.stone.light)
    cand.outline()
    # the mountain of scrolls in the middle of the table
    pile = c.layer("scroll-mountain")
    CX, BASE, TOP = 154, 106, 50
    y = BASE - 4
    while y > TOP:
        t = (BASE - y) / (BASE - TOP)
        half = int(46 * (1 - t ** 1.6)) + 4                        # rounded heap, not a pyramid
        x = CX - half + rnd.randint(-2, 2)
        while x < CX + half - 4:
            if rnd.random() < 0.6:                                 # scroll seen end-on: a round curl
                cy = y + 2 - rnd.choice((0, 1))                    # staggered, so no brick courses
                pile.ellipse(x + 2.5, cy, 2.5, 2.5, P.earth.parchment)
                pile.dot(x + 1, cy - 1, P.earth.parchment_light)   # lit upper-left rim
                pile.rect(x + 1, cy, 3, 2, P.earth.tan)            # spiral: a curl of paper ...
                pile.dot(x + 3, cy - 1, P.earth.tan)
                pile.dot(x + 2, cy, P.earth.dark)                  # ... around a dark hollow centre
                x += 5
            else:
                n = min(rnd.randint(8, 16), CX + half - x)
                scroll_roll(pile, x, y - rnd.choice((0, 0, 1)), max(n, 5), ribbon=rnd.random() < 0.25)
                x += n
        y -= 4
    pile.outline(P.earth.darkest)
    for x in (114, 190):                                           # a few rolled off the heap
        scroll_roll(pile, x, 104, 10)
    hang = c.layer("scroll-unrolled")                                    # one scroll spilling to the floor
    hang.rect(186, 104, 10, 3, P.earth.parchment_light)
    hang.poly([(190, 106), (198, 106), (202, 150), (212, 166), (196, 166), (192, 150)], P.earth.parchment_light)
    for y in range(112, 162, 5):
        hang.rect(194 + (y - 106) // 8, y, 4, 1, P.stone.light)
    scroll_roll(hang, 194, 164, 22)
    hang.outline(P.earth.darkest)
    # near-side chairs: tall backs, some empty
    chairs = c.layer("near-chairs")
    for x in (6, 118, 230):
        chairs.rect(x, 120, 3, 40, P.earth.leather).rect(x + 17, 120, 3, 40, P.earth.leather)
        chairs.rect(x, 118, 20, 4, P.earth.brown).rect(x + 3, 128, 14, 2, P.earth.leather)
        chairs.rect(x + 3, 136, 14, 2, P.earth.leather)
    chairs.shade().outline()
    # foreground actors: a delegate reading an endless scroll, a delegate asleep in his chair
    reader = actor("delegate_scroll", "84x112")
    sleeper = actor("delegate_sleep", "80x80", flip=True)
    put(c, reader, 72, 176, "delegate-reading")
    put(c, sleeper, 266, 176, "delegate-asleep")
    return c


if __name__ == "__main__":
    which = sys.argv[1:] or ["low", "high"]
    if "low" in which:
        print(unity_low().save(OUT / "crisis-unity-low.svg"))
    if "high" in which:
        print(unity_high().save(OUT / "crisis-unity-high.svg"))
