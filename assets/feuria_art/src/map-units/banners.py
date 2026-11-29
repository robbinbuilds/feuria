#!/usr/bin/env python3
"""Feuria map-unit banners: small banners on poles in 3/4 strategy-map icon view.

    feuria_art/.venv/bin/python feuria_art/src/map-units/banners.py

Writes feuria_art/out/map-units/banner-*.svg. Each banner: finial, crossbar, cloth (outlined),
trim row, tiny emblem, pole, base. Light from the top-left, shade on the right column of the cloth.
Feurian terrazone banners have a swallowtail; Ameron's is tall and pointed; Qinara's is stepped.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, darker, lighter, OUTLINE  # noqa: E402

OUT = ROOT / "feuria_art" / "out" / "map-units"

# --- emblems: 5 columns wide (cloth columns x2..6), drawn from row y=4 (one cloth row between trim and emblem) --------------------------
EMBLEMS = {
    # carved drake head seen from the front: two horns, brow, dark eyes, snout
    "drake": ["E...E",
              ".EEE.",
              ".dEd.",
              ".EEE.",
              "..E.."],
    # wheat sheaf: spread ears, tied waist, spread stalks
    "sheaf": [".E.E.",
              "..E..",
              ".EEE.",
              "..E..",
              ".E.E."],
    # loom shuttle, upright: pointed ends, dark bobbin slot in the middle
    "shuttle": ["....E",
                "..EE.",
                ".EdE.",
                ".EE..",
                "E...."],
    # eight-point star over an eagle wing (wing sweeps down-left)
    "starwing": ["..E..",
                 ".EEE.",
                 "EEEEE",
                 ".EEE.",
                 "E.E.."],
    # gear-sun disc: ivory ring with hub, teeth on 4 sides + 4 corners
    "gearsun": ["E.E.E",
                ".EEE.",
                "EEdEE",
                ".EEE.",
                "E.E.E"],
}

BANNERS = {
    "banner-hartmark": dict(cloth=P.terrazone.hartmark, trim=P.terrazone.hartmark_trim,
                            emblem="drake", ink=P.terrazone.hartmark_trim, dark=darker(P.terrazone.hartmark, 0.6),
                            pole=P.earth.dark, finial=P.terrazone.hartmark_trim, tail="swallow"),
    "banner-franiona": dict(cloth=P.terrazone.franiona, trim=P.terrazone.franiona_trim,
                            emblem="sheaf", ink=P.terrazone.franiona_trim, dark=P.green.forest,
                            pole=P.earth.dark, finial=P.terrazone.franiona, tail="swallow"),
    "banner-lowmere": dict(cloth=P.terrazone.lowmere, trim=P.terrazone.lowmere_trim,
                           emblem="shuttle", ink=P.terrazone.lowmere_trim, dark=P.earth.brown,
                           pole=P.earth.dark, finial=P.terrazone.lowmere_trim, tail="swallow"),
    "banner-ameron": dict(cloth=P.ameron.main, trim=P.ameron.gold, emblem="starwing", ink=P.ameron.gold,
                          dark=P.ameron.dark, pole=P.stone.dark, finial=P.ameron.gold, tail="point"),
    "banner-qinara": dict(cloth=P.qinara.main, trim=P.qinara.dark, emblem="gearsun", ink=P.qinara.ivory,
                          dark=P.qinara.main, hem=P.qinara.lacquer, pole=P.qinara.lacquer, finial=P.qinara.ivory, tail="step"),
}


def cloth_pixels(x0, y0, w, h, tail):
    """Cloth area (x0..x0+w-1, y0..y0+h-1) plus its bottom shape."""
    px = {(x, y) for x in range(x0, x0 + w) for y in range(y0, y0 + h)}
    mid = x0 + w // 2
    yb = y0 + h
    if tail == "swallow":                     # notch cut into the last row
        px.discard((mid, yb - 1))
    elif tail == "point":                     # long angular point
        px |= {(x, yb) for x in range(x0 + 1, x0 + w - 1)} | {(mid, yb + 1)}
    elif tail == "step":                      # stepped hem, like a layered roof upside down
        px |= {(x, yb) for x in range(x0 + 1, x0 + w - 1)}
    return px


def banner(name, s):
    W, H = 8, 14
    c = Canvas(W, H)
    px, cx0, cy0, cw, ch = 1, 2, 2, 5, 8           # pole x, cloth origin and size

    # cloth (outlined silhouette)
    cl = c.layer("cloth")
    area = cloth_pixels(cx0, cy0, cw, ch, s["tail"])
    for (x, y) in area:
        cl.dot(x, y, s["cloth"])
    for (x, y) in area:                           # cel shade: right column and bottom edge
        if (x + 1, y) not in area or (x, y + 1) not in area:
            cl.dot(x, y, darker(s["cloth"]))
    cl.outline()

    trim = c.layer("trim")
    trim.rect(cx0, cy0, cw, 1, s["trim"])
    trim.dot(cx0 + cw - 1, cy0, darker(s["trim"]))
    if s["tail"] == "step":                       # Qinara: lacquer hem on the step
        for (x, y) in area:
            if (x, y + 1) not in area:
                trim.dot(x, y, s["hem"])

    em = c.layer("emblem")
    em.grid(EMBLEMS[s["emblem"]], cx0, cy0 + 2, {"E": s["ink"], "d": s["dark"]})

    # mast: pole, crossbar, finial, base
    pole = c.layer("pole")
    pole.rect(px, 1, 1, H - 2, s["pole"])
    bar = c.layer("crossbar")
    bar.rect(px, 1, W - px, 1, s["pole"])
    fin = c.layer("finial")
    fin.dot(px, 0, s["finial"])
    fin.dot(W - 1, 1, s["finial"])               # end cap of the crossbar
    base = c.layer("base")
    base.rect(px - 1, H - 1, 3, 1, P.stone.mid)
    base.dot(px + 1, H - 1, P.stone.dark)        # lower-right shade
    base.dot(px, H - 1, P.stone.dark if s["pole"] != P.stone.dark else P.stone.black)
    return c


def feuria():
    """Three terrazone banners side by side on one mast (12x16)."""
    W, H = 12, 16
    c = Canvas(W, H)
    cols = [("hartmark", 1), ("franiona", 4), ("lowmere", 7)]   # outline x, cloth fill = x+1..x+2
    zones = {"hartmark": (P.terrazone.hartmark, P.terrazone.hartmark_trim),
             "franiona": (P.terrazone.franiona, P.terrazone.franiona_trim),
             "lowmere": (P.terrazone.lowmere, P.terrazone.lowmere_trim)}
    y0, h = 3, 8
    outl = c.layer("outline")
    for zone, ox in cols:
        main, tr = zones[zone]
        l = c.layer(f"cloth-{zone}")
        area = {(x, y) for x in (ox + 1, ox + 2) for y in range(y0, y0 + h)}
        area.discard((ox + 2, y0 + h - 1))        # swallowtail: right tail shorter
        area.add((ox + 1, y0 + h))                # left tail hangs lower
        for (x, y) in area:
            l.dot(x, y, main if x == ox + 1 else darker(main))
        l.rect(ox + 1, y0, 2, 1, tr)              # trim row
        l.dot(ox + 1, y0 + 3, tr)                 # emblem fleck
        l.dot(ox + 2, y0 + 4, tr)
        l.dot(ox + 1, y0 + 5, tr)
        for (x, y) in area:
            for n in ((x + 1, y), (x - 1, y), (x, y + 1)):
                if n not in area and n not in l.px:
                    outl.dot(*n, OUTLINE)
    # outline must not cover cloth of neighbours
    for name in ("hartmark", "franiona", "lowmere"):
        for p in c.layer(f"cloth-{name}").px:
            outl.px.pop(p, None)
    # cloth layers above the outline layer: move outline first in paint order
    c.layers.remove(outl); c.layers.insert(0, outl)

    mast = c.layer("mast")
    mast.rect(5, 1, 1, H - 2, P.earth.wood)       # 2px mast: lit left, shaded right
    mast.rect(6, 1, 1, H - 2, P.earth.dark)
    bar = c.layer("crossbar")
    bar.rect(1, 2, 10, 1, P.earth.dark)
    bar.dot(1, 2, P.earth.wood)
    fin = c.layer("finial")
    fin.rect(5, 0, 2, 1, P.warm.orb)
    fin.dot(6, 0, P.warm.orb_deep)
    fin.dot(0, 2, P.terrazone.hartmark_trim)
    fin.dot(11, 2, P.terrazone.hartmark_trim)
    base = c.layer("base")
    base.rect(4, H - 1, 4, 1, P.stone.mid)
    base.rect(6, H - 1, 2, 1, P.stone.dark)
    # the middle cloth hides the mast behind it
    c.layers.remove(mast); c.layers.insert(0, mast)
    return c


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    written = []
    for name, spec in BANNERS.items():
        written.append(banner(name, spec).save(OUT / f"{name}.svg"))
    written.append(feuria().save(OUT / "banner-feuria.svg"))
    for p in written:
        print(p)


if __name__ == "__main__":
    main()
