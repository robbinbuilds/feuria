#!/usr/bin/env python3
"""Season dressing kits for the Feuria map (unit "seasons", category map-seasons).

Four 64x32 transparent sheets. Each sheet is a kit of small, separate map pieces laid out side by
side with transparent gaps; every piece is its own layer (<g id>) so Teo can cut it out and scatter
it on the 400x180 map later. Nothing here is placed on the map.

Scale matches feuria_art/src/map/make_map.py: towns 7 px wide, peaks 7-9 px, trees 5-7 px canopy.
Light from the top-left (highlight upper-left, shadow lower-right).

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/map-seasons/seasons.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, OUTLINE, darker, lighter, mix  # noqa: E402

OUT = ROOT / "feuria_art" / "out" / "map-seasons"
W, H = 64, 32


# ------------------------------------------------------------------ helpers
def piece(c, name, x, y, rows, colors, outline=OUTLINE, open_bottom=False):
    """One kit piece = one layer, drawn from ASCII rows at (x, y). outline: colour or None.
    open_bottom: outline everywhere except below (for caps that sit on a roof or a crown)."""
    l = c.layer(name)
    l.grid(rows, x, y, colors)
    if outline and open_bottom:
        # outline above every top pixel and at the two ends of each row; drips stay un-outlined
        src = set(l.px)
        for (px, py) in src:
            if (px, py - 1) not in src:
                l.dot(px, py - 1, outline)
        for py in {p[1] for p in src}:
            xs = [p[0] for p in src if p[1] == py]
            l.dot(min(xs) - 1, py, outline).dot(max(xs) + 1, py, outline)
    elif outline:
        l.outline(outline)
    return l


SNOW = {"s": P.season.snow, "S": P.season.snow_shade, "i": P.water.foam, "k": P.sky.winter}
SMOKE = {"w": P.season.snow, "g": P.stone.chalk, "G": P.stone.pale}
BIRD = {"b": P.stone.black, "B": P.earth.dark}
TRUNK = {"t": P.earth.brown, "T": P.earth.dark}

# Standard map tree shapes (5- and 7-wide crowns, 1-px trunk); shared by spring/autumn and the
# winter crown caps, so a cap drawn at the same x,y fits the crown exactly.
TREE_S = [".hhc.",
          "hhccd",
          "hccdd",
          ".cdd.",
          "..t.."]
TREE_L = ["..hhc..",
          ".hhhccd",
          "hhhccdd",
          "hhcccdd",
          ".ccddd.",
          "...t...",
          "...T..."]
PINE = ["..h..",
        ".hcd.",
        ".hcd.",
        "hccdd",
        "..t.."]


def tree(c, name, x, y, shape, light, mid, dark, extra=None):
    cols = {"h": light, "c": mid, "d": dark, **TRUNK, **(extra or {})}
    return piece(c, name, x, y, shape, cols)


# ------------------------------------------------------------------ winter
def winter():
    c = Canvas(W, H)
    # roof caps (open bottom: they sit on a roof that already has its outline)
    piece(c, "snow-cap-town-roof", 1, 2,                 # fits the 7-px town icon of the base map
          [".sssss.",
           "ss.ssSs"], SNOW, open_bottom=True)
    piece(c, "snow-cap-roof-12", 11, 2,
          ["..ssssssss..",
           ".sssssssssS.",
           "ss.sss.ssSSs",
           "s...s....S.s"], SNOW, open_bottom=True)
    piece(c, "snow-cap-roof-16", 26, 2,
          ["...ssssssssss...",
           "..sssssssssssS..",
           ".sssssssssssSSS.",
           "ss.sss.sssSS.SSs",
           "s....s....S....s"], SNOW, open_bottom=True)
    # crown caps for the standard trees (same footprint as TREE_S / TREE_L / PINE)
    piece(c, "snow-cap-tree-small", 45, 2,
          [".sss.",
           "ss.sS"], SNOW, open_bottom=True)
    piece(c, "snow-cap-tree-large", 53, 2,
          ["..sss..",
           ".sssssS",
           "s.s..S."], SNOW, open_bottom=True)
    piece(c, "snow-cap-pine", 45, 8,
          ["..s..",
           ".ssS.",
           ".s.S.",
           "ss.sS"], SNOW, open_bottom=True)
    # chimney smoke puffs (soft, no outline; rise and drift to the right with the wind)
    piece(c, "smoke-puff-small", 1, 8,
          ["..ww.",
           ".wggG",
           "..GG.",
           "..g..",
           ".g..."], SMOKE, outline=None)
    piece(c, "smoke-puff-medium", 7, 6,
          ["...www.",
           "..wwggG",
           "...gGG.",
           "..ww...",
           "..gG...",
           "..g....",
           ".g....."], SMOKE, outline=None)
    piece(c, "smoke-puff-drift", 15, 7,
          ["......ww.",
           "..ww.wggG",
           ".wggGwGG.",
           "..GG.....",
           ".wG......",
           ".g.......",
           "g........"], SMOKE, outline=None)
    # frozen coast: ice shelf strips that lie over the shallow-water band of the coast
    ice = {"s": P.season.snow, "S": P.season.snow_shade, "i": P.water.foam, "k": P.sky.winter,
           "r": mix(P.water.shallow, P.season.snow_shade, 0.4)}
    piece(c, "frozen-coast-edge-h", 1, 18,
          ["ssssssssssssssssssssssss",
           "sskssSssssissskssssSsssi",
           "iSsssiiSsskSSsssiSssskSr",
           "rSiirrSiSirrrSSirriSirr.",
           ".rr..rrr.r...rrr.rr.r..."], ice, outline=None)
    piece(c, "frozen-coast-edge-v", 27, 16,
          ["sssr.",
           "sssir",
           "skSir",
           "ssSr.",
           "ssiSr",
           "sskir",
           "sssSr",
           "sSiir",
           "ssSr.",
           "ssiSr",
           "skSir",
           "ssSr.",
           "sssSr",
           "ssir."], ice, outline=None)
    piece(c, "frozen-coast-corner", 34, 18,
          ["sssssss",
           "sskssSi",
           "ssSsiSr",
           "sssSrr.",
           "skSir..",
           "ssSr...",
           "sir...."], ice, outline=None)
    piece(c, "ice-floes", 34, 27,
          ["ss...si",
           "Sr..sSr",
           "....rr."], ice, outline=None)
    # ground snow drifts (fields, plains)
    drift = {"s": P.season.snow, "S": P.season.snow_shade}
    piece(c, "snow-drift-small", 44, 18,
          [".ss.",
           "ssSS"], drift, outline=None)
    piece(c, "snow-drift-wide", 50, 18,
          ["..sss..ss.",
           ".ssssSsssS",
           "sssSSS.SS."], drift, outline=None)
    piece(c, "snow-drift-patch", 44, 24,
          ["...sss.ss...",
           ".sssssssssS.",
           "sssssSsssSSS",
           ".SSs.SSSSS.."], drift, outline=None)
    piece(c, "snow-drift-specks", 58, 25,
          ["s..s",
           ".s..",
           "s.s."], drift, outline=None)
    return c


# ------------------------------------------------------------------ spring
def spring():
    c = Canvas(W, H)
    bl = {"p": P.season.snow}
    # blossom trees
    tree(c, "blossom-tree-small", 1, 3, [".hhc.", "hhpcd", "hcpdd", ".cdd.", "..t.."],
         lighter(P.season.blossom), P.season.blossom, P.season.blossom_deep, bl)
    tree(c, "blossom-tree-large", 9, 1, ["..hhc..", ".hphccd", "hhhcpcd", "hpccdpd", ".ccddd.", "...t...", "...T..."],
         lighter(P.season.blossom), P.season.blossom, P.season.blossom_deep, bl)
    tree(c, "blossom-tree-white", 19, 3, [".hhc.", "hhccd", "hcpdd", ".cdd.", "..t.."],
         P.season.snow, mix(P.season.snow, P.season.blossom, 0.45), P.season.blossom, )
    tree(c, "blossom-tree-leafing", 27, 1, ["..hhc..", ".hphgcd", "hhgcpcd", "hgccdgd", ".ccdgd.", "...t...", "...T..."],
         lighter(P.season.blossom), P.season.blossom, P.season.blossom_deep,
         {**bl, "g": P.season.new_green})
    tree(c, "young-green-tree", 37, 3, TREE_S, lighter(P.season.new_green), P.season.new_green, P.green.field)
    # birds (dark, readable on both sea and fields)
    piece(c, "bird-single", 46, 2, ["b.b", ".b."], BIRD, outline=None)
    piece(c, "bird-pair", 51, 1, ["b.b....", ".b..b.b", ".....b."], BIRD, outline=None)
    piece(c, "bird-flock", 46, 6, ["....b.b.....", ".....b......", "b.b.....b.b.", ".b...b.b.b..", "......b....."],
          BIRD, outline=None)
    # new green field edges (ground: no outline, darker tone on the lower-right edge)
    g = {"n": P.season.new_green, "N": lighter(P.season.new_green), "f": P.green.field, "m": P.green.leaf}
    piece(c, "field-edge-h", 1, 13,
          ["N.n..N..n.N..n.N.n..",
           "nNnnfnNnnnfnNnnnfnNn",
           "fnffnffnfffnfffnffnf",
           "mfmffmfmmfmffmfmmfmm"], g, outline=None)
    piece(c, "field-edge-v", 1, 19,
          [".Nn",
           "Nnf",
           ".nf",
           "Nnm",
           "nnf",
           ".nf",
           "Nnm",
           ".nf",
           "Nnm",
           "nnf",
           ".nm",
           "Nnf"], g, outline=None)
    piece(c, "field-edge-corner", 6, 19,
          ["N.n.N.n.",
           "nNnnnNnn",
           "nnffnfnf",
           "Nfmfmfmm",
           ".nf.....",
           "Nnm.....",
           "nnf.....",
           ".nm....."], g, outline=None)
    soil = {"e": P.earth.wood, "E": P.earth.brown, "n": P.season.new_green, "N": lighter(P.season.new_green)}
    piece(c, "sprouting-field", 16, 19,
          ["..eeeeeeeeee..",
           ".nNnnNnnNnnNne.",
           "eEEEEEEEEEEEEEe",
           "enNnnNnnNnnNnnE",
           "eEEEEEEEEEEEEEE",
           ".nNnnNnnNnnNnE.",
           "..EEEEEEEEEEE.."], soil, outline=None)
    meadow = {"n": P.season.new_green, "N": lighter(P.season.new_green), "p": P.season.blossom,
              "w": P.season.snow, "y": P.warm.orb}
    piece(c, "meadow-flowers", 33, 22,
          [".N.n..p.",
           "nNpnNn.n",
           "Nnnw.nNy",
           ".n.nNn.."], meadow, outline=None)
    piece(c, "fresh-grass-tufts", 43, 22,
          ["N...N.....N.",
           "n.N.n..N..n.",
           ".......n...N",
           "..N.....N..n",
           "..n.N...n..."], meadow, outline=None)
    piece(c, "petals-drift", 56, 22,
          ["p..w",
           ".p..",
           "w.p.",
           "..p."], meadow, outline=None)
    return c


# ------------------------------------------------------------------ summer
def summer():
    c = Canvas(W, H)
    gl = {"w": P.season.snow, "f": P.water.foam, "y": P.warm.orb_glow}
    # light glints on water (no outline: they sit on the sea)
    piece(c, "water-glint-star", 2, 3, [".f.", "fwf", ".f."], gl, outline=None)
    piece(c, "water-glint-dash", 8, 4, ["fwf"], gl, outline=None)
    piece(c, "water-glint-sun", 14, 2, ["..y..", ".fwf.", "ywwwy", ".fwf.", "..y.."], gl, outline=None)
    piece(c, "water-glints-scatter", 22, 2,
          ["fw.....f",
           "....fwf.",
           ".f......",
           "....w..f",
           "fwf....."], gl, outline=None)
    piece(c, "water-glints-row", 33, 4, ["fw..wf...fwf..w", ".....f.........", ], gl, outline=None)
    # birds: dark swallows and pale gulls (gulls with a soft grey tone so they read on the sea)
    piece(c, "swallow-single", 2, 12, ["b...b", ".b.b.", "..b.."], BIRD, outline=None)
    piece(c, "swallows-pair", 10, 11, ["b.b.....", ".b...b.b", "......b."], BIRD, outline=None)
    gull = {"w": P.season.snow, "g": P.stone.pale, "b": P.stone.dark}
    piece(c, "gull-single", 21, 12, ["bw.wb", "..g.."], gull, outline=None)
    piece(c, "gulls-group", 28, 10, ["bw.wb.....", "..g...bw.wb", "........g..", "...bw.wb...", ".....g....."],
          gull, outline=None)
    # heat-haze shimmer pieces (broken wavy light lines; sit over fields and plains)
    hz = {"y": P.warm.orb_glow, "l": mix(P.green.field_light, P.warm.orb_glow, 0.5)}
    piece(c, "heat-haze-small", 2, 20,
          [".yy...yy.",
           "y..l.l..y",
           "........."
           , "..ll..yy.",
           ".l..y...l"], hz, outline=None)
    piece(c, "heat-haze-wide", 14, 19,
          ["..yy....yy....yy.",
           ".y..l..l..y..l...",
           "l....yy....ll...y",
           ".................",
           "...ll....yy....l.",
           "..l..y..l..y..l..",
           ".y....ll....yy..."], hz, outline=None)
    piece(c, "heat-haze-tall", 34, 17,
          [".y.",
           "y..",
           ".l.",
           "..y",
           ".y.",
           "l..",
           ".l.",
           "..y",
           ".y.",
           "y.."], hz, outline=None)
    return c


# ------------------------------------------------------------------ autumn
def autumn():
    c = Canvas(W, H)
    lf = {"o": P.season.leaf_orange, "r": P.season.leaf_brown, "a": P.sky.autumn_amber, "y": P.terrazone.franiona}
    tree(c, "autumn-tree-orange-small", 1, 3, TREE_S,
         lighter(P.season.leaf_orange), P.season.leaf_orange, P.season.leaf_brown)
    tree(c, "autumn-tree-orange-large", 9, 1, TREE_L,
         lighter(P.season.leaf_orange), P.season.leaf_orange, P.season.leaf_brown)
    tree(c, "autumn-tree-brown", 19, 3, TREE_S,
         P.season.leaf_orange, P.season.leaf_brown, darker(P.season.leaf_brown))
    tree(c, "autumn-tree-mixed", 27, 1, ["..hhc..", ".hhgccd", "hhgccdd", "hgcgcdd", ".cgddd.", "...t...", "...T..."],
         P.terrazone.franiona, P.season.leaf_orange, P.season.leaf_brown, {"g": P.green.leaf})
    tree(c, "autumn-tree-thinning", 37, 3, [".h.c.", "hT.cd", ".cTd.", "..T..", "..t.."],
         P.sky.autumn_amber, P.season.leaf_orange, P.season.leaf_brown)
    piece(c, "falling-leaves", 45, 2, ["o...", "..r.", ".a..", "...o", "r..."], lf, outline=None)
    piece(c, "leaf-pile", 51, 5, [".oa.", "orro"], lf)
    # leaves on a road piece: a 2-px dirt road with leaves fallen across it
    road = {"p": P.earth.parchment, "P": P.earth.tan, **lf}
    piece(c, "road-leaves-h", 1, 13,
          [".o......r.....a...o.",
           "ppoppppPpappoppppPrp",
           "PpprPpppopPppprPpopP",
           "..a...o.....r.....a."], road, outline=None)
    piece(c, "road-leaves-diag", 24, 12,
          ["...........opp",
           "..........pprP",
           "......o.apopP.",
           "......ppPpr...",
           "..r.ppoP...o..",
           "..pprPp.......",
           "opPpa.........",
           "pPp..........."], road, outline=None)
    piece(c, "leaves-scatter", 1, 19, ["o..r.a", ".a...o", "r.o...", "...a.r"], lf, outline=None)
    # amber-tinted field patches (ground: no outline, lower-right shade)
    am = {"a": mix(P.green.field, P.sky.autumn_amber, 0.6), "A": mix(P.green.field, P.sky.autumn_amber, 0.35),
          "s": mix(P.terrazone.franiona, P.sky.autumn_amber, 0.4), "d": mix(P.green.leaf, P.season.leaf_brown, 0.5)}
    l = piece(c, "amber-field-patch", 9, 18,
              ["....aAaaAaa.....",
               "..aassssssssaa..",
               ".aAaaAaaAaaAaaa.",
               "aassssssssssssaa",
               "aAaaAaaAaaAaaAaa",
               ".asssssssssssssa",
               "..aaAaaAaaAaaa..",
               "....aaaaaaa....."], am, outline=None)
    l.shade(0.88)
    l = piece(c, "amber-field-small", 28, 22,
              ["..aAaa..",
               ".assssa.",
               "aAaaAaaa",
               ".asssss.",
               "..aaaa.."], am, outline=None)
    l.shade(0.88)
    stub = {"y": P.terrazone.franiona, "Y": darker(P.terrazone.franiona), "o": P.season.leaf_orange}
    piece(c, "stubble-rows", 39, 19,
          ["y.y.y.y.y.y.",
           "YyYyYyYyYyYy",
           "............",
           ".y.y.o.y.y.y",
           "yYyYyYyYyYyY",
           "............",
           "y.y.y.y.y.o.",
           "YyYyYyYyYyYy"], stub, outline=None)
    piece(c, "haystack", 54, 21, [".yy.", "yyyY", "yyYY"], stub)
    return c


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in (("season-winter", winter), ("season-spring", spring),
                     ("season-summer", summer), ("season-autumn", autumn)):
        print(fn().save(OUT / f"{name}.svg"))
