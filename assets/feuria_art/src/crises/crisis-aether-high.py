#!/usr/bin/env python3
"""crisis-aether-high: "Change is coming too fast" (List C, 320x180 scene card).

A pasture with grey, dying grass. Drakes standing uneasy. Behind the fence, a row of new aether towers
pouring smoke. A breeder holding a closed stable key.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/crises/crisis-aether-high.py
Actors: the cast breeder (sprites/cast/1_breeder_b.svg) and the espresso drake (things-a) copied into
feuria_art/work/crises/crisis-aether/esp/, converted with pixel_scene.py.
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
OUT = ROOT / "feuria_art" / "out" / "crises" / "crisis-aether-high.svg"
O = P.ink.outline


def px(src, dst, size, name, chibi=False):
    cmd = [PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst), "--size", size,
           "--fit", "contain", "--name", name] + (["--chibi"] if chibi else [])
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    return sprite(dst)


# 1. actors ---------------------------------------------------------------------------------------
breeder = px(ESP / "breeder_cast_b.svg", WORK / "high-breeder.svg", "76x124", "breeder", chibi=True)
SKIN = P.skin.mid
for p in breeder.parts.pop("eye", {}):              # the converted eye sits against the nose: repaint it as skin
    breeder.parts["face"][p] = SKIN
drake_near = px(ESP / "drake_a.svg", WORK / "high-drake-near.svg", "104x72", "drake")
drake_far = px(ESP / "drake_b.svg", WORK / "high-drake-far.svg", "86x60", "drake").flipped()

c = Canvas(320, 180)

# grey, dying grass: the old greens pushed ~60% toward neutral grey
ASH = mix(P.green.greywood, P.stone.mid, 0.6)
ASH_L = mix(P.green.greywood_light, P.stone.light, 0.6)
ASH_D = darker(ASH, 0.82)
HAY = mix(P.earth.tan, P.stone.light, 0.35)          # dead, bleached grass
HAY_D = mix(P.earth.tan, ASH, 0.5)

# 2. sky and smoke ---------------------------------------------------------------------------------
sky = c.layer("sky")
sky.rect(0, 0, 320, 104, P.sky.winter)
sky.rect(0, 0, 320, 22, mix(P.sky.winter, P.stone.light, 0.5))
sky.dither(0, 22, 320, 6, mix(P.sky.winter, P.stone.light, 0.5), 0.5)
far = c.layer("far-hills")
far.poly([(0, 92), (30, 84), (70, 88), (110, 80), (150, 86), (200, 82), (250, 88), (290, 83), (320, 86),
          (320, 104), (0, 104)], P.sky.mountain_far)
far.poly([(0, 98), (60, 94), (140, 97), (230, 93), (320, 96), (320, 104), (0, 104)], P.sky.mountain_far_dark)

# towers: (centre x, height, half width at base). Base line y=104 (behind the fence)
TOWERS = [(118, 62, 6), (160, 76, 7), (204, 70, 7), (250, 86, 8), (298, 74, 7)]
BASE = 104

SM, SM_D, SM_L = P.stone.mid, P.stone.dark, P.stone.light


def plume(tx, top, k):
    """Centre points and radii of a smoke column bending right as it rises."""
    pts = []
    for t in range(0, 26):
        x = tx + t * 2 + (t * t) // 14
        y = top - t * 2 + (t * t) // 22
        pts.append((x, y, k + t // 3))
    return pts


smoke = c.layer("smoke")                         # heavy plumes drifting right, merging into a grey ceiling
smoke_mid = c.layer("smoke-body")
smoke_dark = c.layer("smoke-dark-core")
for tx, th, hw in TOWERS:
    for x, y, r in plume(tx, BASE - th - 10, 3):
        smoke.ellipse(x, y, r + 1, max(2, r - 1), SM_L)
        smoke_mid.ellipse(x + 1, y + 1, r, max(2, r - 2), SM)
        if r > 4:
            smoke_dark.ellipse(x + 2, y + 1, r - 2, max(1, r - 4), SM_D)
for cx in range(40, 330, 14):                   # the grey ceiling the plumes feed
    smoke.ellipse(cx, 10 + (cx * 7) % 5, 11, 6, SM_L)
    smoke_mid.ellipse(cx + 2, 6 + (cx * 3) % 4, 10, 5, SM)
    smoke_dark.ellipse(cx + 4, 1, 9, 3, SM_D)

BRASS, BRASS_D = mix(P.terrazone.hartmark_trim, P.earth.brown, 0.25), mix(P.terrazone.hartmark_trim, P.earth.brown, 0.6)
FOOT = 12                                          # stone plinth + timber buttresses at the base
for n, (tx, th, hw) in enumerate(TOWERS):
    t = c.layer(f"aether-tower-{n + 1}")
    top = BASE - th
    t.poly([(tx - hw, BASE), (tx - hw + 3, top), (tx + hw - 3, top), (tx + hw, BASE)], P.stone.dark)
    t.poly([(tx - hw, BASE), (tx - hw + 3, top), (tx, top), (tx, BASE)], P.stone.mid)      # lit left half
    t.outline(darker(P.stone.dark, 0.7))
    bands = c.layer(f"aether-tower-{n + 1}-brass-bands")
    for by in range(top + 10, BASE - FOOT, 12):
        w = hw - 3 + (3 * (by - top)) // th
        bands.rect(tx - w, by, w * 2 + 1, 2, BRASS)
        bands.rect(tx - w, by + 1, w * 2 + 1, 1, BRASS_D)
        bands.dot(tx - w + 1, by, lighter(BRASS, 1.15))
    foot = c.layer(f"aether-tower-{n + 1}-stone-footing")
    fy = BASE - FOOT
    foot.poly([(tx - hw - 4, BASE), (tx - hw - 1, fy), (tx + hw + 1, fy), (tx + hw + 4, BASE)], P.stone.light)
    for row, yy in enumerate(range(fy + 3, BASE, 3)):
        foot.rect(tx - hw - 4, yy, hw * 2 + 9, 1, P.stone.mid)                              # stone courses
        for xx in range(tx - hw - 3 + (row % 2) * 3, tx + hw + 4, 6):
            foot.dot(xx, yy - 1, P.stone.mid)
    foot.rect(tx - hw - 2, fy, hw * 2 + 5, 1, P.stone.pale)
    foot.shade().outline(darker(P.stone.dark, 0.7))
    strut = c.layer(f"aether-tower-{n + 1}-timber-struts")
    strut.line(tx - hw - 7, BASE - 1, tx - hw + 1, fy - 10, P.earth.wood)
    strut.line(tx + hw + 6, BASE - 1, tx + hw - 2, fy - 10, P.earth.brown)
    strut.outline(P.earth.darkest)
    crown = c.layer(f"aether-tower-{n + 1}-crown")
    crown.rect(tx - hw + 1, top - 3, hw * 2 - 1, 3, BRASS_D)                               # brass collar
    crown.rect(tx - hw + 1, top - 3, hw * 2 - 1, 1, BRASS)
    crown.poly([(tx - 3, top - 3), (tx, top - 12), (tx + 3, top - 3)], P.aether.crystal)   # aether crystal spire
    crown.poly([(tx - 3, top - 3), (tx, top - 12), (tx, top - 3)], P.aether.light)
    crown.outline(P.aether.crystal_deep)
    coil = c.layer(f"aether-tower-{n + 1}-aether-coil")
    cy0 = top + 3
    for k in range(3):                                                                    # coil of light round the neck
        yy = cy0 + k * 4
        w = hw - 2 + (3 * (yy - top)) // th
        coil.line(tx - w - 1, yy + 2, tx + w + 1, yy, P.aether.light)
        coil.dot(tx - w - 1, yy + 2, P.aether.glow).dot(tx - w, yy + 2, P.aether.glow)
    halo = c.layer(f"aether-tower-{n + 1}-aether-halo")
    halo.ellipse(tx, top - 6, hw + 5, 3, P.aether.glow, fill=False)                        # pale ring of light
    halo.erase(tx - 3, top - 9, 7, 3)                                                      # back of the ring behind the spire
    glow = c.layer(f"aether-tower-{n + 1}-glow")
    glow.rect(tx - 1, top + 18, 2, 4, P.aether.glow)                                       # lit slit window
    glow.rect(tx - 1, top + 30, 2, 3, P.aether.light)
scaff = c.layer("aether-tower-5-scaffolding")      # the newest one is still going up
tx, th, hw = TOWERS[4]
for sx in (tx - hw - 4, tx + hw + 3):
    scaff.rect(sx, BASE - th + 6, 1, th - 6, P.earth.wood)
for sy in range(BASE - th + 8, BASE, 12):
    scaff.rect(tx - hw - 4, sy, hw * 2 + 8, 1, P.earth.wood)
    scaff.line(tx - hw - 4, sy, tx + hw + 3, sy + 11, P.earth.brown)

# 3. ground ---------------------------------------------------------------------------------------
beyond = c.layer("field-beyond-fence")
beyond.rect(0, 100, 320, 12, ASH_L)
beyond.rect(0, 100, 320, 2, mix(ASH_L, P.stone.light, 0.5))
beyond.rect(0, 100, 70, 12, P.green.greywood_light)          # last green, by the stable

# closed stable on the left, behind the breeder
st = c.layer("stable")
st.rect(0, 50, 58, 62, P.terrazone.hartmark)
for x in range(0, 58, 6):
    st.rect(x, 56, 1, 56, darker(P.terrazone.hartmark, 0.8))
st.poly([(-4, 52), (29, 30), (64, 52)], P.earth.rust)                              # roof
st.poly([(-4, 52), (29, 30), (29, 36), (2, 54)], lighter(P.earth.rust, 1.2))
st.shade().outline()
door = c.layer("stable-doors-closed")
door.rect(10, 70, 38, 42, P.earth.wood)
door.rect(28, 70, 2, 42, P.earth.brown)
door.line(10, 70, 28, 111, P.earth.brown).line(48, 70, 30, 111, P.earth.brown)
door.rect(8, 86, 42, 4, P.earth.darkest)                                           # locking bar
door.rect(26, 85, 6, 6, P.stone.dark).rect(28, 87, 2, 2, P.earth.darkest)          # padlock plate
door.shade().outline()
head = c.layer("stable-drake-head-carving")
TRIM, TRIM_D = P.terrazone.hartmark_trim, darker(P.terrazone.hartmark_trim, 0.72)
head.grid(["h..h.....",                # horns
           "hh.hh....",
           ".hhhhhh..",                # brow ridge and snout
           "hhhhhhhhh",
           "hhhhhhhhd",
           ".hhh.dddd",                # open jaw
           ".hhd.....",
           ".hdd....."], 24, 58, {"h": TRIM, "d": TRIM_D})   # 9x8 Hartmark drake head, facing the drakes
head.dot(28, 61, O)                     # eye
head.dot(32, 61, TRIM_D)                # nostril
head.outline()

fence = c.layer("fence")
for fx in range(64, 320, 26):
    fence.rect(fx, 96, 3, 22, P.earth.wood)
fence.rect(58, 101, 262, 3, P.earth.oak)
fence.rect(58, 110, 262, 3, P.earth.oak)
fence.shade().outline()

grass = c.layer("pasture-grey-grass")
grass.rect(0, 112, 320, 68, ASH)
grass.poly([(0, 112), (320, 112), (320, 120), (0, 118)], lighter(ASH, 1.1))
last = c.layer("pasture-last-green")                 # a little green still clings by the stable wall
last.poly([(0, 112), (58, 112), (46, 118), (20, 124), (0, 126)], P.green.greywood)
last.poly([(0, 112), (58, 112), (52, 114), (0, 116)], lighter(P.green.greywood, 1.1))
dead = c.layer("pasture-dead-patches")
dead.poly([(78, 122), (156, 118), (196, 126), (164, 134), (100, 136)], HAY)
dead.poly([(196, 152), (288, 148), (320, 154), (320, 170), (240, 174), (204, 166)], HAY)
dead.poly([(96, 160), (164, 156), (192, 168), (150, 176), (104, 172)], HAY_D)
dead.poly([(232, 120), (304, 118), (320, 124), (320, 134), (262, 136)], HAY_D)
dead.poly([(14, 146), (40, 142), (52, 150), (24, 154)], HAY_D)
front = c.layer("pasture-foreground")
front.poly([(0, 168), (90, 162), (200, 170), (320, 166), (320, 180), (0, 180)], ASH_D)
tufts = c.layer("pasture-tufts")
for i, (gx, gy) in enumerate([(12, 140), (40, 128), (100, 140), (140, 132), (184, 136), (300, 140),
                              (212, 124), (276, 146), (20, 160), (96, 156), (180, 156), (306, 176),
                              (150, 176), (232, 176), (70, 124), (160, 146)]):
    col = ASH_L if i % 2 else HAY
    tufts.rect(gx, gy - 2, 1, 3, col).rect(gx + 2, gy - 3, 1, 4, col).rect(gx - 2, gy - 1, 1, 2, col)
weeds = c.layer("pasture-dead-thistles")
for wx, wy in ((128, 150), (296, 160), (16, 176)):
    weeds.rect(wx, wy - 9, 1, 9, P.earth.brown).ellipse(wx, wy - 10, 2, 2, P.earth.leather)
    weeds.dot(wx - 1, wy - 5, P.earth.brown).dot(wx + 1, wy - 6, P.earth.brown)

# 4. drakes, uneasy --------------------------------------------------------------------------------
shad = c.layer("drake-shadows")
shad.ellipse(150, 146, 32, 3, darker(ASH, 0.75))
shad.ellipse(240, 160, 40, 4, darker(ASH, 0.75))
c.place(drake_far, 150, 146, prefix="drake-far", anchor="feet")
c.place(drake_near, 240, 160, prefix="drake-near", anchor="feet")
dust = c.layer("drake-stamping-dust")              # stamping feet, kicking up dust
for dx, dy in ((262, 158), (268, 155), (122, 145), (116, 142)):
    dust.ellipse(dx, dy, 3, 2, P.earth.tan).outline(HAY_D)
uneasy = c.layer("drake-unease-marks")             # small strokes near the raised heads
for x0, y0, x1, y1 in ((286, 92, 290, 88), (290, 96, 295, 95), (112, 96, 108, 92), (108, 100, 103, 99)):
    uneasy.line(x0, y0, x1, y1, O)

# 5. breeder in the foreground, holding the closed stable key --------------------------------------
shad.ellipse(64, 176, 22, 3, darker(ASH, 0.65))
BX, BY = 64, 177
c.place(breeder, BX, BY, prefix="breeder", anchor="feet")
bx0, by0, bx1, by1 = breeder.bbox()
ox, oy = BX - (bx0 + bx1) // 2, BY - by1
hands = [(x + ox, y + oy) for (x, y) in breeder.parts.get("hand", {})]
right = [p for p in hands if p[0] > BX]               # the hand nearer the drakes
kx = max(p[0] for p in right) - 3
ky = max(p[1] for p in right)
key = c.layer("breeder-stable-key")
IRON, IRON_D = P.stone.pale, P.stone.mid
key.ellipse(kx + 1, ky + 1, 3, 3, IRON, fill=False)   # bow (ring) through the fingers
key.rect(kx + 1, ky + 4, 2, 15, IRON)                 # shank
key.rect(kx + 2, ky + 4, 1, 15, IRON_D)
key.rect(kx + 3, ky + 14, 4, 2, IRON).rect(kx + 3, ky + 17, 3, 2, IRON)   # bit
key.outline()
grip = c.layer("breeder-hand-grip")                   # fingers over the ring
for (x, y), col in breeder.parts.get("hand", {}).items():
    if x + ox > BX and y + oy >= ky - 2:
        grip.dot(x + ox, y + oy, col)

# face features, in sprite coords (+ox, +oy): face spans x33-49, nose at x50, beard from y23
def f(x, y):
    return x + ox, y + oy


eye = c.layer("breeder_eye-front")                   # two-pixel eye, moved in from the nose
eye.dot(*f(42, 14), P.stone.bone).dot(*f(43, 14), O)
far = c.layer("breeder_eye-far")                     # hint of the far eye by the nose
far.dot(*f(47, 14), O)
brow = c.layer("breeder_brows-worried")              # inner ends raised: worry
for x, y in ((40, 13), (41, 12), (42, 12), (43, 11), (46, 11), (47, 12)):
    brow.dot(*f(x, y), O)
mouth = c.layer("breeder_mouth-downturned")          # small frown just above the beard
for x, y in ((43, 21), (44, 20), (45, 20), (46, 21)):
    mouth.dot(*f(x, y), P.skin.deep)
cheek = c.layer("breeder_face-creases")              # tired lines under the eye
cheek.dot(*f(42, 16), P.skin.warm).dot(*f(43, 16), P.skin.warm)

print(c.save(OUT))
