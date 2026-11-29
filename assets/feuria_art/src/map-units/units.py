#!/usr/bin/env python3
"""Feuria map units (category map-units, unit "units"): ships, drake, Hollow, wagon, Ambio beacons.

Tiny map pieces (3/4 strategy-map icon view, light from the top-left), drawn in code because at
7-26 px espresso cannot hold the shapes. Each part is its own layer (<g id>) so Teo can edit it.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/map-units/units.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, darker, lighter, mix, OUTLINE  # noqa: E402

OUT = ROOT / "feuria_art" / "out" / "map-units"
N4 = ((-1, 0), (0, -1), (1, 0), (0, 1))
N8 = N4 + ((-1, -1), (1, -1), (-1, 1), (1, 1))


class Pix:
    """Pixel map {(x,y): (layer, colour)} that knows which part every pixel belongs to."""

    def __init__(self, w, h):
        self.w, self.h, self.px, self.order = w, h, {}, []

    def set(self, x, y, layer, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            if layer not in self.order:
                self.order.append(layer)
            self.px[(x, y)] = (layer, c)

    def rect(self, x, y, w, h, layer, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, layer, c)

    def grid(self, rows, legend, x0=0, y0=0):
        """ASCII art. legend: char -> (layer, colour). 'O' = outline, given to the part it touches."""
        assert all(len(r) == len(rows[0]) for r in rows), [len(r) for r in rows]
        outl = []
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch == "O":
                    outl.append((x0 + i, y0 + j))
                elif ch in legend:
                    self.set(x0 + i, y0 + j, *legend[ch])
        for x, y in outl:
            self.set(x, y, self._near(x, y), OUTLINE)

    def _near(self, x, y):
        for dx, dy in N4 + N8[4:]:
            p = self.px.get((x + dx, y + dy))
            if p and p[1] != OUTLINE:
                return p[0]
        for dx, dy in N8:
            p = self.px.get((x + dx, y + dy))
            if p:
                return p[0]
        return self.order[0] if self.order else "outline"

    def outline(self, layers, diag=False):
        """1px charcoal outline around the given parts, only on empty pixels."""
        src = dict(self.px)
        for (x, y), (layer, c) in src.items():
            if layer not in layers:
                continue
            for dx, dy in (N8 if diag else N4):
                q = (x + dx, y + dy)
                if q not in self.px and 0 <= q[0] < self.w and 0 <= q[1] < self.h:
                    self.px[q] = (layer, OUTLINE)

    def shade(self, layer, k=0.82):
        """Darken the lower-right edge pixels of a part (light from the top-left)."""
        src = dict(self.px)
        for (x, y), (l, c) in src.items():
            if l != layer or c == OUTLINE:
                continue
            for dx, dy in ((1, 0), (0, 1)):
                q = src.get((x + dx, y + dy))
                if q is None or q[0] != l or q[1] == OUTLINE:
                    self.px[(x, y)] = (l, darker(c, k))
                    break

    def save(self, name):
        c = Canvas(self.w, self.h)
        for l in self.order:
            c.layer(l)
        for (x, y), (l, col) in self.px.items():
            c.layer(l).dot(x, y, col)
        path = OUT / f"{name}.svg"
        c.save(path)
        print("wrote", path.relative_to(ROOT))


# --- shared colours -----------------------------------------------------------------------------
FOAM, SHALLOW = P.water.foam, P.water.shallow
WAKE = {"f": ("wake", FOAM), "w": ("wake", SHALLOW)}


# --- ships --------------------------------------------------------------------------------------
def ship_feuria():
    """Feurian cog: tan square sail with a red-brown stripe, three-colour pennant, oak hull."""
    p = Pix(18, 14)
    tan = P.earth.tan
    legend = {
        "m": ("mast", P.earth.dark),
        "R": ("pennant", P.terrazone.hartmark), "Y": ("pennant", P.terrazone.franiona),
        "B": ("pennant", P.terrazone.lowmere),
        "s": ("sail", P.earth.parchment), "t": ("sail", tan), "d": ("sail", darker(tan)),
        "r": ("sail-stripe", P.terrazone.hartmark), "q": ("sail-stripe", darker(P.terrazone.hartmark)),
        "H": ("hull", P.earth.wood), "h": ("hull", P.earth.brown), "k": ("hull", P.earth.rust),
        "c": ("stern-castle", P.earth.oak),
        **WAKE,
    }
    p.grid([
        "........mRYB......",
        "....OOOOOOOOOO....",
        "....OsssttttdO....",
        "....OsssttttdO....",
        "....OrrrrrrrqO....",
        "....OsssttttdO....",
        "....OsssttttdO....",
        ".....OsstttdO.....",
        ".OOOO.OOOOOO....O.",
        ".OccOOOOOOOOOOOOO.",
        ".OhhHHHHHHHHHHHhO.",
        "..OhhhhhhhhhhhkO..",
        "...OOOOOOOOOOOO...",
        ".ff.wwwwwwwwww.ff.",
    ], legend)
    p.save("unit-ship-feuria")


def ship_ameron():
    """Ameron ship: tall angular indigo hull with gold trim, indigo sails, gold eight-point star."""
    p = Pix(20, 16)
    main, dark, gold = P.ameron.main, P.ameron.dark, P.ameron.gold
    legend = {
        "m": ("mast", P.earth.dark), "g": ("star", gold), "y": ("star", lighter(gold, 1.25)),
        "p": ("pennant", gold),
        "i": ("mainsail", main), "I": ("mainsail", darker(main)),
        "j": ("jib", P.ameron.light),
        "n": ("hull", dark), "N": ("hull", darker(dark)), "G": ("hull-trim", gold),
        "c": ("stern-castle", dark), "u": ("stern-castle", P.warm.orb),
        **WAKE,
    }
    p.grid([
        "..........mpp.......",
        "......OOOOOOOOO.....",
        "......OiiiiiiIOO....",
        "......OigigigIOjO...",
        "......OiigggiIOjjO..",
        "......OiggyggIOjjjO.",
        "OOOO..OiigggiIOjjjjO",
        "OccO..OigigigIOOOOOO",
        "OcuO..OiiiiiiIO..OO.",
        "OGGGOOOOOOOOOOOOOOGO",
        "OnnnnnnnnnnnnnnnnnO.",
        "OGGGGGGGGGGGGGGGGO..",
        ".OnnnnnnnnnnnnnnNO..",
        "..OnnnnnnnnnnnnNO...",
        "...OOOOOOOOOOOOO....",
        ".ff.wwwwwwwwwwww.ff.",
    ], legend)
    p.save("unit-ship-ameron")


GEAR_SUN = [            # round ivory disc, eight teeth (four on the rim, four at the diagonals), red hub
    "i..i..i",
    "..iii..",
    ".iiiii.",
    "iiiaiii",
    ".iiiii.",
    "..iii..",
    "i..i..i",
]


def ship_qinara():
    """Qinara cargo junk: low wide vermilion hull, crates stacked fore and aft, battened sail
    with the ivory gear-sun."""
    p = Pix(24, 14)
    v, vd, ivory = P.qinara.main, P.qinara.dark, P.qinara.ivory
    # sail: battened junk sail behind everything
    p.rect(7, 1, 9, 8, "sail", v)
    for y in (2, 4, 6, 8):
        p.set(7, y, "sail", vd); p.set(15, y, "sail", vd)
    for x in range(8, 15):
        p.set(x, 8, "sail", vd)
    p.outline(["sail"])
    p.set(11, 0, "mast", P.qinara.lacquer)
    for j, row in enumerate(GEAR_SUN):
        for i, ch in enumerate(row):
            if ch == "i":
                p.set(8 + i, 1 + j, "gear-sun", ivory)
            elif ch == "a":
                p.set(8 + i, 1 + j, "gear-sun", vd)
    # hull: low and wide, raised stern on the left, lacquer rail
    for x in range(1, 23):
        p.set(x, 10, "hull", v)
    for x in range(2, 22):
        p.set(x, 11, "hull", vd)
    p.rect(1, 9, 3, 1, "hull", v)
    p.outline(["hull"])
    for x in range(4, 23):
        p.set(x, 9, "hull", P.qinara.lacquer)
    # crates: two stacks on deck
    oak, lid, seam = P.earth.oak, P.earth.tan, P.earth.brown

    def crates(x0, w_low, x1, w_up, layer):
        for x in range(x0, x0 + w_low):
            p.set(x, 7, layer, lid); p.set(x, 8, layer, oak)
        for x in range(x1, x1 + w_up):
            p.set(x, 5, layer, lid); p.set(x, 6, layer, oak)
        p.set(x0 + 2, 7, layer, seam); p.set(x0 + 2, 8, layer, seam)
        if w_low > 5:
            p.set(x0 + 5, 7, layer, seam); p.set(x0 + 5, 8, layer, seam)
        p.shade(layer, 0.85)
    crates(1, 5, 2, 3, "crates-aft")
    crates(17, 6, 18, 4, "crates-fore")
    # outline crates where they meet empty space (keep sail outline / deck)
    src = dict(p.px)
    for (x, y), (l, c) in src.items():
        if l.startswith("crates"):
            for dx, dy in N4:
                q = (x + dx, y + dy)
                if q not in p.px or (p.px[q][0] == "sail" and p.px[q][1] != OUTLINE):
                    if 0 <= q[0] < 24 and 0 <= q[1] < 14 and q[1] < 9:
                        p.px[q] = (l, OUTLINE)
    for i, ch in enumerate(".ff.ffwwwwwwwwwwwwff.ff."):
        if ch in WAKE:
            p.set(i, 13, *WAKE[ch])
    p.save("unit-ship-qinara")


# --- land units ---------------------------------------------------------------------------------
DRAKE = P.green.moss
DRAKE_L = P.green.leaf
DRAKE_BELLY = P.earth.oak


def drake():
    """Riding drake, side view facing right: long neck, tail, saddle on a red-brown blanket."""
    p = Pix(10, 8)
    legend = {
        "b": ("body", DRAKE), "l": ("body", DRAKE_L), "e": ("body", DRAKE_BELLY),
        "t": ("tail", darker(DRAKE)), "g": ("legs", darker(DRAKE)),
        "h": ("head", DRAKE_L), "n": ("head", DRAKE), "y": ("eye", P.ambio.flame_core),
        "s": ("saddle", P.earth.leather), "r": ("saddle", P.terrazone.hartmark),
    }
    p.grid([
        "..........",
        "......hy..",
        "......nhh.",
        ".t.ss.n...",
        ".tlrrllb..",
        "..bbebbb..",
        "..g.g.gg..",
        "..........",
    ], legend)
    p.outline(["body", "tail", "legs", "head", "saddle", "eye"])
    p.save("unit-drake")


def hollow():
    """A Hollow porter: pale metal plates on a wooden frame, faceless, aether glow in the chest,
    a crate held over its head."""
    p = Pix(7, 10)
    legend = {
        "c": ("load", P.earth.oak), "C": ("load", P.earth.tan), "k": ("load", P.earth.brown),
        "a": ("arms", P.earth.wood),
        "m": ("head", P.stone.bone), "M": ("head", P.stone.chalk),
        "p": ("body", P.stone.pale), "P": ("body", P.stone.light),
        "g": ("aether-window", P.aether.glow),
        "w": ("legs", P.earth.wood),
    }
    p.grid([
        ".......",
        ".CCkCC.",
        ".cckcc.",
        ".a...a.",
        ".amMMa.",
        "..pgP..",
        "..pPP..",
        "..w.w..",
        "..w.w..",
        ".......",
    ], legend)
    p.outline(["load", "arms", "head", "body", "aether-window", "legs"])
    p.save("unit-hollow")


def wagon():
    """Covered wagon pulled by a drake, facing right."""
    p = Pix(14, 8)
    legend = {
        "p": ("cover", P.earth.parchment), "P": ("cover", P.earth.tan),
        "w": ("wagon", P.earth.wood), "W": ("wagon", P.earth.brown),
        "k": ("wheels", P.earth.oak), "K": ("wheels", P.earth.leather), "s": ("shaft", P.earth.brown),
        "b": ("drake", DRAKE), "l": ("drake", DRAKE_L), "h": ("drake", DRAKE_L),
        "n": ("drake", DRAKE), "g": ("drake", darker(DRAKE)), "y": ("drake-eye", P.ambio.flame_core),
    }
    p.grid([
        "..............",
        "..pppPP.......",
        ".ppppPPP...hy.",
        ".ppppPPP...nhh",
        ".wwwwwwW.llb..",
        ".WWWWWWWsbbb..",
        "..kK.kK..g.g..",
        "..............",
    ], legend)
    p.outline(["cover", "wagon", "wheels", "shaft", "drake", "drake-eye"])
    p.save("unit-wagon")


# --- Ambio beacons ------------------------------------------------------------------------------
TOWERS = [(4, 10), (13, 8), (21, 10)]     # (centre x, bowl ash row y)
# Flames: the bottom row sits INSIDE the bowl, between the two lips (row r-1, x cx-2..cx+2),
# then the flame billows out above the lips.
FLAME_TALL = ["..s..", "..f..", ".ff..", ".fcf.", "fccff", "fcccf"]
FLAME_SMALL = ["..f..", ".fcf."]


def ambio(name, lit):
    """Three beacon towers on one rise. lit: list per tower of None / 'small' / 'tall'.

    Tower and brazier layers are the same drawing in every file; only fire-N / glow-N change.
    Brazier = open U-bowl:  lips one row above the ash, walls, a 3px floor, outline outside only.
    """
    p = Pix(26, 20)
    # the rise they stand on (ground: no outline on its top edge, so it never reads as a wall)
    for x in range(3, 23):
        p.set(x, 17, "rise", P.green.forest)
    for x in range(1, 25):
        p.set(x, 18, "rise", P.green.moss)
        p.set(x, 19, "rise", P.earth.dark)
    for x in (5, 11, 17, 22):
        p.set(x, 19, "rise", P.stone.mid)
    p.set(8, 18, "rise", P.green.leaf); p.set(15, 18, "rise", P.green.leaf)
    p.outline(["rise"])
    for q, (l, c) in list(p.px.items()):
        if l == "rise" and c == OUTLINE and q[1] <= 16:
            del p.px[q]
    # towers
    interior = set()
    for n, (cx, r) in enumerate(TOWERS, 1):
        t = f"tower-{n}"
        for y in range(r + 2, 18):
            p.set(cx - 1, y, t, P.stone.pale); p.set(cx, y, t, P.stone.light); p.set(cx + 1, y, t, P.stone.mid)
        for y in (16, 17):
            p.set(cx - 2, y, t, P.stone.light); p.set(cx + 2, y, t, P.stone.mid)
        for y in range(r + 4, 16, 3):                      # stone courses
            p.set(cx + 1, y, t, P.stone.dark)
        p.set(cx, r + 4, t, P.stone.black)                 # window slit
        b = f"brazier-{n}"
        p.set(cx - 3, r - 1, b, P.stone.pale)              # lips (one row above the ash)
        p.set(cx + 3, r - 1, b, P.stone.mid)
        p.set(cx - 3, r, b, P.stone.light)                 # bowl walls
        p.set(cx + 3, r, b, P.stone.dark)
        p.set(cx - 2, r + 1, b, P.stone.light)             # bowl floor, wider than the tower
        for x in range(cx - 1, cx + 2):
            p.set(x, r + 1, b, P.stone.mid)
        p.set(cx + 2, r + 1, b, P.stone.dark)
        p.set(cx + 1, r + 1, b, P.stone.dark)
        interior |= {(x, y) for x in range(cx - 2, cx + 3) for y in (r - 1, r)}
    p.outline([l for l in p.order if l != "rise"])
    for q in interior:                                     # open top: no outline inside the bowl
        p.px.pop(q, None)
    # fire: ash / embers, flames, glow (the only thing that changes between the three files)
    for n, ((cx, r), state) in enumerate(zip(TOWERS, lit), 1):
        f = f"fire-{n}"
        if not state:                                      # cold: one low row of ash, one dim ember
            for x in range(cx - 2, cx + 3):
                p.set(x, r, f, P.stone.dark)
            p.set(cx + 1, r, f, darker(P.ambio.flame, 0.5))
            continue
        for x in range(cx - 2, cx + 3):                    # live coals on the bowl floor
            p.set(x, r, f, P.warm.ember)
        p.set(cx, r, f, P.ambio.flame_core if state == "tall" else P.warm.ember_hot)
        rows = FLAME_TALL if state == "tall" else FLAME_SMALL
        x0 = cx - len(rows[0]) // 2
        col = {"f": P.ambio.flame, "c": P.ambio.flame_core, "s": P.ambio.spark, "e": P.warm.ember_hot}
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in col:
                    q = (x0 + i, r - len(rows) + j)
                    if p.px.get(q, ("", ""))[0].startswith("brazier"):
                        continue                           # never paint over the lips
                    p.set(*q, f, col[ch])
        if state == "tall":                                # faint glow: sparse halo around the flame
            g = f"glow-{n}"
            flame = [q for q, (l, c) in p.px.items() if l == f and q[1] < r]
            for (x, y) in flame:
                for dx, dy in N8:
                    q = (x + dx, y + dy)
                    if q not in p.px and (q[0] + q[1]) % 2 == 0 and 0 <= q[1] < r - 1:
                        p.set(q[0], q[1], g, P.warm.orb_glow)
            p.set(cx - 2, r - 7, g, P.ambio.spark) if r - 7 >= 0 else None
    p.save(name)


if __name__ == "__main__":
    ship_feuria(); ship_ameron(); ship_qinara()
    drake(); hollow(); wagon()
    ambio("ambio-none", [None, None, None])
    ambio("ambio-some", ["small", None, None])
    ambio("ambio-ready", ["tall", "tall", "tall"])
