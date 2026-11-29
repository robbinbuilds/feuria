#!/usr/bin/env python3
"""Review helper (not art): renders each season kit over map ground colours (sea | field | sea)
so pale pieces (snow, glints) can be judged. Writes feuria_art/work/map-seasons/seasons/on-map.png."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from PIL import Image  # noqa: E402
from preview import draw  # noqa: E402
from pixl import P, rgb  # noqa: E402

WORK = ROOT / "feuria_art" / "work" / "map-seasons" / "seasons"
WORK.mkdir(parents=True, exist_ok=True)
names = ["season-winter", "season-spring", "season-summer", "season-autumn"]
tiles = []
for n in names:
    im = draw(ROOT / "feuria_art" / "out" / "map-seasons" / f"{n}.svg")
    for bg in (P.water.deep, P.green.field_light, P.green.field):
        t = Image.new("RGBA", im.size, rgb(bg) + (255,))
        t.alpha_composite(im)
        tiles.append(t)
w, h = tiles[0].size
sheet = Image.new("RGB", (3 * (w + 2), 4 * (h + 2)), (40, 40, 40))
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % 3) * (w + 2), (i // 3) * (h + 2)))
sheet = sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST)
sheet.save(WORK / "on-map.png")
print(WORK / "on-map.png")
