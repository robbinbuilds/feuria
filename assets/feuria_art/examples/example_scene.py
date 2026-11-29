#!/usr/bin/env python3
"""Reference example for scene cards (320x180 full scene): code-drawn setting + espresso actors.

Run from the repo root:  $PY feuria_art/examples/example_scene.py
Steps every scene follows:
  1. actors/props: espresso.py -> pixel_scene.py --fit contain (sized for the scene) -> sprite()
  2. setting: draw back to front with pixl layers (wall, floor, furniture, light), shade()/outline()
  3. place actors with anchor="feet" on the floor line; save; preview; check
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, mix  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "example"
WORK.mkdir(parents=True, exist_ok=True)

# 1. actor: reuse an existing espresso figure (a new one would come from tools/espresso.py)
actor_src = ROOT / "sprites" / "batch10" / "body" / "scholar.svg"
subprocess.run([PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(actor_src), str(WORK / "keeper.svg"),
                "--size", "64x104", "--fit", "contain", "--name", "keeper"], check=True)
keeper = sprite(WORK / "keeper.svg")

# 2. setting: inside a cold stone orb store
c = Canvas(320, 180)
wall = c.layer("wall")
wall.rect(0, 0, 320, 130, P.stone.dark)
for y in range(0, 130, 10):                       # stone courses
    off = 0 if (y // 10) % 2 else 12
    for x in range(-12 + off, 320, 24):
        wall.rect(x + 1, y + 1, 22, 8, P.stone.mid)
wall.shade()
floor = c.layer("floor")
floor.rect(0, 130, 320, 50, P.earth.dark)
floor.dither(0, 130, 320, 50, darker(P.earth.dark), 0.25)
shelves = c.layer("shelves")
for sx in (20, 230):
    for sy in (30, 60, 90):
        shelves.rect(sx, sy, 70, 4, P.stone.light)     # empty stone shelves
    shelves.rect(sx, 26, 3, 80, P.stone.light).rect(sx + 67, 26, 3, 80, P.stone.light)
shelves.shade().outline()
orb = c.layer("last-orb")
orb.ellipse(255, 84, 4, 4, P.warm.orb_dim).dot(254, 83, P.warm.orb).outline()
door = c.layer("door")
door.rect(140, 40, 44, 90, P.sky.winter)             # cold daylight through the door
door.frame(138, 38, 48, 92, P.earth.wood).outline()
light = c.layer("door-light")
light.dither(120, 130, 84, 40, mix(P.earth.dark, P.sky.winter, 0.35), 0.5)

# 3. actor on the floor line
c.place(keeper, 110, 160, prefix="keeper", anchor="feet")
out = c.save(ROOT / "feuria_art" / "examples" / "example-scene.svg")
print(out)
