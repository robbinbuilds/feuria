#!/usr/bin/env python3
"""crisis-aether-low: "Feuria runs on outside tools" (List C, 320x180 scene card).

A workbench with a broken aether tool opened up, stamped with Ameron's emblem. A craftswoman looking
at parts she cannot mend. Behind her, a harbour window with a ship sailing away: the last teacher leaving.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/crises/crisis-aether-low.py
Actors come from espresso (feuria_art/work/crises/crisis-aether/esp/*.svg) via pixel_scene.py.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "crises" / "crisis-aether"
ESP = WORK / "esp"
OUT = ROOT / "feuria_art" / "out" / "crises" / "crisis-aether-low.svg"
O = P.ink.outline
BRASS = mix(P.warm.orb_deep, P.earth.brown, 0.45)     # worn brass
BRASS_D = darker(BRASS, 0.72)
BRASS_L = mix(P.warm.orb_deep, P.earth.brown, 0.15)


def px(src, dst, size, name, chibi=False):
    cmd = [PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst), "--size", size,
           "--fit", "contain", "--name", name] + (["--chibi"] if chibi else [])
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    return sprite(dst)


# 1. actors ---------------------------------------------------------------------------------------
woman = px(ESP / "craftswoman.svg", WORK / "low-craftswoman.svg", "74x122", "craftswoman", chibi=True)
ship = px(ESP / "ship.svg", WORK / "low-ship.svg", "30x26", "ship")

c = Canvas(320, 180)

# 2. setting, back to front -----------------------------------------------------------------------
wall = c.layer("wall")
wall.rect(0, 0, 320, 132, darker(P.earth.dark, 0.9))
for x in range(0, 320, 9):                          # vertical boards
    wall.rect(x, 0, 1, 132, P.earth.darkest)
beams = c.layer("wall-beams")
beams.rect(0, 0, 320, 7, P.earth.darkest)           # ceiling beam
beams.rect(160, 7, 6, 125, P.earth.darkest)         # post between window and tool board
beams.rect(0, 7, 320, 1, darker(P.earth.darkest))

# harbour window (upper left, so the light comes from the top-left)
WX, WY, WW, WH = 18, 16, 132, 86
view = c.layer("window-sky")
view.rect(WX, WY, WW, WH, P.sky.winter)
view.rect(WX, WY, WW, 18, P.sky.winter_light)
view.dither(WX, WY + 18, WW, 6, P.sky.winter_light, 0.5)
clouds = c.layer("window-clouds")
for cx, cy, rx in ((44, 30, 14), (60, 27, 10), (118, 24, 16), (134, 29, 9)):
    clouds.ellipse(cx, cy, rx, 4, P.season.snow)
clouds.erase(0, 31, 320, 10)
hills = c.layer("window-far-shore")
hills.poly([(WX, 66), (40, 60), (62, 63), (88, 58), (112, 63), (WX + WW, 61), (WX + WW, 68), (WX, 68)],
           P.sky.mountain_far)
hills.rect(WX, 66, WW, 2, P.sky.mountain_far_dark)
sea = c.layer("window-sea")
sea.rect(WX, 68, WW, WH - 52, P.water.sea)
sea.rect(WX, 68, WW, 3, P.water.shallow)
for fx, fy, fw in ((96, 76, 10), (120, 82, 14), (70, 79, 8), (108, 90, 12), (134, 74, 6)):
    sea.rect(fx, fy, fw, 1, P.water.foam)
quay = c.layer("window-quay")                        # stone quay reaching out from the left
quay.poly([(WX, 80), (74, 86), (80, 94), (WX + 62, WY + WH), (WX, WY + WH)], P.stone.mid)
quay.rect(WX, 80, 30, 2, P.stone.light)
for bx in (34, 50, 64):
    quay.rect(bx, 80 + (bx - 18) // 9, 3, 4, P.stone.dark)    # bollards
quay.shade()
roofs = c.layer("window-harbour-roofs")
roofs.poly([(WX, 64), (26, 56), (34, 64)], P.terrazone.lowmere)
roofs.rect(WX, 64, 16, 16, P.stone.chalk)
roofs.poly([(30, 70), (39, 61), (48, 70)], P.terrazone.hartmark)
roofs.rect(32, 70, 14, 10, P.stone.pale)
roofs.dot(38, 74, P.earth.darkest).dot(38, 75, P.earth.darkest)
roofs.shade()
c.place(ship, 132, 72, prefix="window-ship-leaving", anchor="feet")
wake = c.layer("window-ship-wake")
wake.rect(108, 72, 10, 1, P.water.foam).rect(100, 73, 6, 1, P.water.foam)
gulls = c.layer("window-gulls")
for gx, gy in ((92, 36), (100, 41)):
    gulls.dot(gx, gy, O).dot(gx + 1, gy + 1, O).dot(gx + 2, gy, O).dot(gx - 1, gy + 1, O).dot(gx + 3, gy + 1, O)

frame = c.layer("window-frame")
frame.rect(WX - 5, WY - 5, WW + 10, 5, P.earth.wood).rect(WX - 5, WY + WH, WW + 10, 3, P.earth.wood)
frame.rect(WX - 5, WY, 5, WH, P.earth.wood).rect(WX + WW, WY, 5, WH, P.earth.wood)
frame.rect(WX + 62, WY, 3, WH, P.earth.wood)        # mullion
frame.rect(WX, WY + 26, WW, 3, P.earth.wood)        # transom
frame.shade().outline()
sill = c.layer("window-sill")
sill.rect(WX - 8, WY + WH + 3, WW + 16, 4, P.earth.oak)
sill.rect(WX - 8, WY + WH + 7, WW + 16, 2, P.earth.brown)
sill.outline()
jars = c.layer("sill-jars")
jars.rect(24, 98, 6, 7, P.water.shallow).rect(25, 96, 4, 2, P.earth.wood)
jars.rect(34, 100, 5, 5, P.earth.tan).rect(35, 99, 3, 1, P.earth.wood)
jars.highlight().outline()

# tool board on the right wall: hooks, tools, and painted shapes of tools that are gone
board = c.layer("tool-board")
board.rect(178, 18, 128, 80, P.earth.wood)
for y in range(22, 98, 6):
    board.rect(178, y, 128, 1, darker(P.earth.wood, 0.88))
board.shade().outline()
gone = c.layer("tool-board-missing-tools")             # pale painted shapes where tools once hung
GONE = darker(P.earth.wood, 0.72)
gone.rect(256, 30, 3, 26, GONE).rect(250, 28, 15, 5, GONE)      # a hammer
gone.rect(284, 30, 3, 26, GONE).ellipse(285, 60, 4, 4, GONE).rect(284, 57, 3, 5, P.earth.wood)  # a spanner
tools = c.layer("tool-board-tools")
tools.rect(190, 26, 3, 30, P.earth.brown).rect(186, 24, 11, 4, P.stone.light)           # mallet
tools.poly([(204, 26), (218, 26), (218, 60), (204, 50)], P.stone.pale)                  # saw blade
tools.rect(202, 24, 18, 4, P.earth.brown)
tools.line(226, 28, 236, 52, P.stone.light).line(234, 28, 228, 52, P.stone.light)        # pliers
tools.line(227, 28, 237, 52, P.stone.mid).line(235, 28, 229, 52, P.stone.mid)
tools.rect(229, 24, 6, 4, P.warm.russet)
tools.ellipse(271, 76, 6, 6, P.stone.light, fill=False)                                  # coil of wire
tools.ellipse(271, 76, 4, 4, P.stone.mid, fill=False)
tools.shade().outline()
shelf = c.layer("shelf")
shelf.rect(176, 84, 132, 4, P.earth.oak).outline()
shelfitems = c.layer("shelf-items")
shelfitems.rect(188, 74, 8, 10, P.earth.parchment).rect(197, 76, 7, 8, P.earth.tan)      # books
shelfitems.rect(205, 72, 5, 12, P.terrazone.lowmere)
shelfitems.ellipse(296, 79, 4, 5, P.stone.pale)                                          # dead lamp glass
shelfitems.rect(292, 82, 9, 2, BRASS_D)
shelfitems.shade().outline()

# 3. craftswoman behind the bench ------------------------------------------------------------------
c.place(woman, 196, 172, prefix="craftswoman", anchor="feet")

# 4. workbench (in front of her) -----------------------------------------------------------------
top = c.layer("bench-top")
top.poly([(0, 132), (320, 132), (320, 150), (0, 150)], P.earth.oak)
for y in (137, 143):
    top.rect(0, y, 320, 1, darker(P.earth.oak, 0.9))
top.rect(0, 132, 320, 1, lighter(P.earth.oak))
front = c.layer("bench-front")
front.rect(0, 150, 320, 30, P.earth.brown)
front.rect(0, 150, 320, 2, P.earth.darkest)
for dx in (20, 128, 236):                            # drawers
    front.frame(dx, 158, 64, 16, darker(P.earth.brown, 0.7))
    front.rect(dx + 29, 164, 6, 2, BRASS_D)
front.rect(0, 176, 320, 4, P.earth.darkest)
light = c.layer("window-light-on-bench")             # light patch from the window
light.poly([(14, 133), (150, 133), (170, 150), (34, 150)], lighter(P.earth.oak, 1.08))

# loose parts on the bench, left of her: a gear, screws, a tray, a notebook of sketches
parts = c.layer("bench-loose-parts")
parts.rect(28, 140, 30, 7, P.earth.parchment)          # open notebook
parts.rect(43, 140, 1, 7, P.earth.tan)
parts.frame(31, 141, 9, 5, P.stone.mid).line(33, 143, 37, 143, P.stone.light)   # a sketched part, not writing
parts.ellipse(51, 143, 3, 2, P.stone.mid).dot(51, 143, P.earth.parchment)   # sketched gear
parts.ellipse(82, 141, 5, 3, BRASS)                     # loose gear
parts.ellipse(82, 141, 2, 1, P.earth.darkest)
for gx in (76, 88):
    parts.dot(gx, 141, BRASS)
parts.dot(82, 137, BRASS).dot(82, 145, BRASS)
for sx, sy in ((100, 144), (106, 141), (111, 146), (119, 142)):
    parts.rect(sx, sy, 2, 1, P.stone.light)
parts.outline()

# 5. the broken aether tool, opened up, stamped with Ameron's emblem -------------------------------
TX, TY = 232, 104                                       # casing top-left
lid = c.layer("tool-lid")                               # lid hinged open, leaning back
# one hinge snapped: the lid hangs crooked
lid.poly([(TX + 2, TY + 14), (TX + 6, TY - 4), (TX + 62, TY - 12), (TX + 62, TY + 10)], BRASS)
lid.poly([(TX + 6, TY + 12), (TX + 9, TY - 1), (TX + 58, TY - 8), (TX + 58, TY + 9)], BRASS_D)
lid.shade().outline()
emblem = c.layer("tool-lid-ameron-emblem")             # gold eight-point star with an eagle wing
emblem.rect(TX + 22, TY - 4, 22, 13, P.ameron.main)
emblem.rect(TX + 22, TY - 5, 11, 1, P.ameron.main).rect(TX + 33, TY - 6, 11, 2, P.ameron.main)
emblem.grid(["....g....",
             ".g..g..g.",
             "..g.g.g..",
             "...ggg...",
             "ggggggggg",
             "...ggg...",
             "..g.g.g..",
             ".g..g..g.",
             "....g...."], TX + 24, TY - 2, {"g": P.ameron.gold})
emblem.grid(["....gg",                 # eagle wing sweeping up from the star's right arm
             "..gggg",
             ".gggg.",
             "gggg..",
             "gg...."], TX + 33, TY - 2, {"g": P.ameron.gold})
emblem.outline(P.ameron.dark)
case = c.layer("tool-casing")
case.rect(TX, TY + 14, 66, 26, BRASS)
case.rect(TX, TY + 14, 66, 2, BRASS_L)
case.rect(TX + 4, TY + 20, 58, 16, P.earth.darkest)     # open cavity
for rx in (TX + 2, TX + 62):
    case.rect(rx, TY + 30, 2, 2, BRASS_D)               # rivets
case.shade().outline()
case.line(TX + 63, TY + 14, TX + 60, TY + 20, O).line(TX + 60, TY + 20, TX + 63, TY + 24, O)   # crack
hinge = c.layer("tool-broken-hinge")
hinge.rect(TX + 58, TY + 11, 4, 3, BRASS_D).dot(TX + 63, TY + 14, BRASS_D).dot(TX + 64, TY + 15, BRASS_D)
inner = c.layer("tool-insides")
inner.ellipse(TX + 15, TY + 28, 6, 6, BRASS_D)          # gears
inner.ellipse(TX + 15, TY + 28, 2, 2, P.earth.darkest)
for ox, oy in ((0, -7), (0, 7), (-7, 0), (7, 0), (5, 5), (-5, -5), (5, -5), (-5, 5)):
    inner.dot(TX + 15 + ox, TY + 28 + oy, BRASS_D)
inner.ellipse(TX + 27, TY + 25, 4, 4, BRASS)
inner.ellipse(TX + 27, TY + 25, 1, 1, P.earth.darkest)
inner.erase(0, TY + 36, 320, 10)
inner.erase(0, 0, 320, TY + 20)
core = c.layer("tool-cracked-crystal")                  # the aether core: dull, cracked, light gone
CX = TX + 42                                            # upright six-sided crystal
core.poly([(CX, TY + 35), (CX, TY + 24), (CX + 5, TY + 17), (CX + 5, TY + 35)], P.aether.crystal_deep)
core.poly([(CX + 5, TY + 35), (CX + 5, TY + 17), (CX + 10, TY + 24), (CX + 10, TY + 35)], darker(P.aether.crystal_deep, 0.7))
core.rect(CX + 1, TY + 25, 1, 7, P.aether.crystal)
core.line(CX + 3, TY + 20, CX + 7, TY + 26, O).line(CX + 7, TY + 26, CX + 4, TY + 30, O).line(CX + 4, TY + 30, CX + 8, TY + 34, O)
core.rect(CX + 12, TY + 33, 2, 2, P.aether.crystal_deep).dot(CX - 3, TY + 34, P.aether.crystal)   # chips
core.dot(CX + 2, TY + 28, P.aether.glow)                # one last flicker
spill = c.layer("tool-spilled-parts")                   # spring and wire spilling onto the bench
for i in range(4):
    spill.ellipse(TX - 4 - i * 3, TY + 37, 2, 2, P.stone.light, fill=False)
spill.line(TX + 66, TY + 30, TX + 74, TY + 40, P.stone.mid).line(TX + 74, TY + 40, TX + 80, TY + 39, P.stone.mid)
spill.ellipse(TX + 82, TY + 40, 3, 2, BRASS)
spill.dot(TX + 82, TY + 40, P.earth.darkest)
spill.outline()
plate = c.layer("tool-front-plate-removed")             # the faceplate, unscrewed and laid aside
plate.poly([(128, 147), (132, 139), (166, 139), (164, 147)], BRASS)
plate.rect(133, 141, 30, 1, BRASS_L)
for sx in (134, 160):
    plate.dot(sx, 144, P.earth.darkest)
plate.shade().outline()
shadow = c.layer("tool-shadow")
shadow.rect(TX + 2, TY + 40, 70, 2, darker(P.earth.oak, 0.65))

# 6. her hands rest on the bench edge: keep them in front (re-add the hand parts above the bench)
for part in ("hand", "finger", "broken brass part"):
    if part in woman.parts:
        bx0, by0, bx1, by1 = woman.bbox()
        dx, dy = 196 - (bx0 + bx1) // 2, 172 - by1
        l = c.layer("craftswoman_" + part.replace(" ", "-") + "-front")
        for (x, y), col in woman.parts[part].items():
            l.dot(x + dx, y + dy, col)
        l.outline()

print(c.save(OUT))
