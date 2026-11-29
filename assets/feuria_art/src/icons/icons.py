#!/usr/bin/env python3
"""Feuria icons (brief list D): 7 parameter icons + 6 small icons, 16x16, transparent.

Every icon is drawn as 16x16 ASCII pixel art. Letters are fill colours (one layer per meaning),
'k' is an interior ink line (#222020). The 1px outline is computed around the union of all fill
pixels, so the stroke weight is identical across the set; fills stay inside cols/rows 1..14.

Run from the repo root:
    feuria_art/.venv/bin/python feuria_art/src/icons/icons.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, OUTLINE, lighter  # noqa: E402

OUT = ROOT / "feuria_art" / "out" / "icons"

# name -> (rows, legend). legend: char -> (layer, colour). 'k' = ink line, '.' = empty.
ICONS = {}

ICONS["icon-roots"] = ([
    "................",
    ".....LLLLLL.....",
    "...LLLLGGGGGG...",
    "..LLLGGGGGGGGG..",
    "..LLGGGGGGGGGg..",
    "..LGGGGGGGGGgg..",
    "...GGGGGGGGgg...",
    ".....gggWWgg....",
    ".......WW.......",
    ".......WW.......",
    "......WWWW......",
    ".....WWWWWW.....",
    "....WW.WW.WW....",
    "..WWW..WW..WWW..",
    ".WW....WW....WW.",
    "................",
], {
    "L": ("crown", P.green.field),
    "G": ("crown", P.green.leaf),
    "g": ("crown", P.green.forest),
    "W": ("trunk-roots", P.earth.wood),
})

ICONS["icon-orbs"] = ([
    # glass orb: bright glow core -> orb -> dim glass rim (thicker lower-right), crisp 2x2 specular.
    # Rounder than the summer disc and deliberately a different grid.
    "................",
    "................",
    ".....dddddd.....",
    "....dOOOOOOd....",
    "...dSSOOOOOOd...",
    "..dOSSOGGOOOOd..",
    "..dOOOGGGGOOOd..",
    "..dOOGGGGGGOOd..",
    "..dOOGGGGGGOdd..",
    "..dOOOGGGGOOdd..",
    "..dOOOOGGOOddd..",
    "...dOOOOOOddd...",
    "....dOOOOddd....",
    ".....dddddd.....",
    "................",
    "................",
], {
    "S": ("specular", lighter(P.warm.orb_glow, 1.35)),
    "G": ("glow-core", P.warm.orb_glow),
    "O": ("orb", P.warm.orb),
    "d": ("glass-rim", P.warm.orb_dim),
})

ICONS["icon-aether"] = ([
    "................",
    ".......LC.......",
    ".......LC.......",
    ".......LC.......",
    ".......LC.......",
    "......LWWC......",
    "....LLWWWWLC....",
    ".LLLLWWWWWWLLLL.",
    ".CCCCWWWWWWCCCC.",
    "....LCWWWWCC....",
    "......LWWC......",
    ".......LC.......",
    ".......LC.......",
    ".......LC.......",
    ".......LC.......",
    "................",
], {
    "W": ("spark-core", P.aether.glow),
    "L": ("spark", P.aether.light),
    "C": ("spark", P.aether.crystal),
})

ICONS["icon-unity"] = ([
    "................",
    ".......YY.......",
    ".WWWWWWWWWWWWWW.",
    ".RRRR.GGGG.BBBB.",
    ".RRRR.GGGG.BBBB.",
    ".RRRR.GGGG.BBBB.",
    ".RRRR.GGGG.BBBB.",
    ".RRRR.GGGG.BBBB.",
    ".RRRR.GGGG.BBBB.",
    ".R..R.GWWG.B..B.",
    ".......WW.......",
    ".......WW.......",
    ".......WW.......",
    ".......WW.......",
    "......WWWW......",
    "................",
], {
    "Y": ("mast", P.terrazone.hartmark_trim),
    "W": ("mast", P.earth.wood),
    "R": ("banner-hartmark", P.terrazone.hartmark),
    "G": ("banner-franiona", P.terrazone.franiona),
    "B": ("banner-lowmere", P.terrazone.lowmere),
})

ICONS["icon-people"] = ([
    "................",
    "................",
    "...hhh..........",
    "..hhhhh.........",
    "..sssss...hhh...",
    "...sss...hhhhh..",
    ".........sssss..",
    "..rrrrr...sss...",
    ".rrrrrrr........",
    ".rrrrrrrk.bbbb..",
    ".rrrrrrrkbbbbbb.",
    ".rrrrrrrkbbbbbb.",
    ".rrrrrrrkbbbbbb.",
    ".rrrrrrrkbbbbbb.",
    ".rrrrrrrkbbbbbb.",
    "................",
], {
    "h": ("heads", P.earth.brown),
    "s": ("heads", P.skin.mid),
    "r": ("figure-left", P.warm.terracotta),
    "b": ("figure-right", P.terrazone.lowmere),
})

ICONS["icon-independence"] = ([
    "................",
    ".......WW.......",
    "...RRRGGGGBBB...",
    "...RRRGGGGBBB...",
    "...RRRGGGGBBB...",
    "...RRRGGGGBBB...",
    "...RRRGGGGBBB...",
    "...RRRGGGGBBB...",
    "....RRGGGGBB....",
    ".......WW.......",
    ".WWWWWWWWWWWWWW.",
    ".WWWWWWWWWWWWWW.",
    "..WkkkkkkkkkkW..",
    "...WWWWWWWWWW...",
    "....WWWWWWWW....",
    "................",
], {
    "R": ("sail", P.terrazone.hartmark),
    "G": ("sail", P.terrazone.franiona),
    "B": ("sail", P.terrazone.lowmere),
    "W": ("hull-mast", P.earth.wood),
})

ICONS["icon-ambio"] = ([
    "................",
    ".......F........",
    ".......FF.......",
    "......FFFF......",
    ".....FFFFF..F...",
    ".....FFYFFFFF...",
    "....FFFYYFFFF...",
    "....FFYYYYFFF...",
    "...FFFYYYYYFF...",
    "...FFYYYYYYYFF..",
    "..SSSSSSSSSSSS..",
    "...SSSSSSSSSS...",
    "....DDDDDDDD....",
    "......DDDD......",
    ".....DDDDDD.....",
    "................",
], {
    "F": ("flame", P.ambio.flame),
    "Y": ("flame", P.ambio.flame_core),
    "S": ("beacon", P.stone.mid),
    "D": ("beacon", P.stone.dark),
})

ICONS["icon-winter"] = ([
    "................",
    ".......S........",
    ".......S........",
    "......SSs.......",
    "....S..S..s.....",
    ".....S.S.s......",
    "...S..SSs..s....",
    ".SSSSSSCssssss..",
    "...S..sss..s....",
    ".....s.s.s......",
    "....s..s..s.....",
    "......sss.......",
    ".......s........",
    ".......s........",
    "................",
    "................",
], {
    "S": ("snowflake", P.season.snow),
    "s": ("snowflake", P.season.snow_shade),
    "C": ("snowflake", P.aether.light),
})

ICONS["icon-spring"] = ([
    "................",
    "......PPPP......",
    ".....PPPPPP.....",
    "..PP.PPPPPP.PP..",
    ".PPPP.PPPP.PPPP.",
    ".PPPPPDPPDPPPPP.",
    ".PPPPPPYYPPPPPD.",
    "..DPPPYYYYPPPD..",
    "...DDPYYYYPDD...",
    "...PPPDYYDPPP...",
    "..PPPPPDDPPPPP..",
    "..PPPPPDDPPPPD..",
    "..PPPPD..DPPPD..",
    "...PPD....PPD...",
    "................",
    "................",
], {
    "P": ("petals", P.season.blossom),
    "D": ("petals", P.season.blossom_deep),
    "Y": ("centre", P.warm.orb),
})

ICONS["icon-summer"] = ([
    "................",
    ".......RR.......",
    "..R....RR....R..",
    "...R..YYYY..R...",
    "....YYYYYYYY....",
    "...YHHYYYYYYY...",
    "...YHYYYYYYYY...",
    ".RRYYYYYYYYYYRR.",
    ".RRYYYYYYYYYDRR.",
    "...YYYYYYYYYD...",
    "...YYYYYYYYDD...",
    "....YYYYYDDD....",
    "...R..DDDD..R...",
    "..R....RR....R..",
    ".......RR.......",
    "................",
], {
    "R": ("rays", P.ambio.flame),
    "Y": ("disc", P.ambio.flame_core),
    "H": ("disc", P.warm.orb_glow),
    "D": ("disc", P.warm.orb_deep),
})

ICONS["icon-autumn"] = ([
    "................",
    "............OO..",
    ".........OOOOB..",
    ".......OOOOOBO..",
    "......OOOOOBOO..",
    ".....OOOOOBOOR..",
    "....OOOOOBOOOR..",
    "....OOOOBOOOOR..",
    "...OOOOBOOOOR...",
    "...OOOBOOOORR...",
    "...OOBOOORRR....",
    "...OBORRRR......",
    "...BBR..........",
    "..B.............",
    ".B..............",
    "................",
], {
    "O": ("leaf", P.season.leaf_orange),
    "R": ("leaf", P.warm.russet),
    "B": ("vein-stem", P.season.leaf_brown),
})

ICONS["icon-conversation"] = ([
    "................",
    "................",
    ".......TTTTTTT..",
    "......TTTTTTTTT.",
    "......TTTTTTTTT.",
    "..kkkkkkkkTTTTT.",
    "..FFFFFFFFkTTTT.",
    ".FFFFFFFFFFkTTT.",
    ".FddFddFddFkTTT.",
    ".FddFddFddFkTT..",
    ".FFFFFFFFFF..TT.",
    "..FFFFFFFF....T.",
    "..FFF...........",
    "..FF............",
    "..F.............",
    "................",
], {
    "T": ("bubble-back", P.earth.tan),
    "F": ("bubble-front", P.earth.parchment_light),
    "d": ("dots", P.earth.dark),
})

ICONS["icon-crisis"] = ([
    "................",
    ".......BB.......",
    "......BBBB......",
    ".....HBBkBD.....",
    "....HBBkBBBD....",
    "....HBBBkBBD....",
    "....HBBkBBBD....",
    "...HBBBBkBBBD...",
    "...HBBBkBBBBD...",
    "..HBBBBBkBBBBD..",
    ".HBBBBBkBBBBBBD.",
    ".DDDDDDDDDDDDDD.",
    "................",
    "......RRRR......",
    ".......RR.......",
    "................",
], {
    "H": ("bell", P.warm.orb),
    "B": ("bell", P.crisis.warning),
    "D": ("bell", P.warm.orb_deep),
    "R": ("clapper", P.crisis.red),
})


def build(name, rows, legend):
    assert len(rows) == 16 and all(len(r) == 16 for r in rows), name
    c = Canvas(16, 16)
    outline = c.layer("outline")
    fills, ink = {}, set()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "k":
                ink.add((x, y))
            elif ch != ".":
                layer, col = legend[ch]
                fills.setdefault(layer, {})[(x, y)] = col
    union = {p for px in fills.values() for p in px}
    for (x, y) in union:
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n not in union:
                outline.dot(*n, OUTLINE)
    for layer, px in fills.items():
        l = c.layer(layer)
        for p, col in px.items():
            l.dot(*p, col)
    if ink:
        l = c.layer("ink-lines")
        for p in ink:
            l.dot(*p, OUTLINE)
    return c.save(OUT / f"{name}.svg")


if __name__ == "__main__":
    for name, (rows, legend) in ICONS.items():
        print(build(name, rows, legend))
