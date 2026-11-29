#!/usr/bin/env python3
"""trouble-energy-shock-good / trouble-energy-shock-bad (brief List F, year 2).

A distant strait closes and ember costs three times as much.
  good: a row of forges all lit against a snowy evening, a leyline glowing along the road, warm windows.
  bad:  the same row cold and dark, snow on the anvils, people queuing with buckets at one last ember cart.
Same viewpoint and composition; only what changed differs.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/troubles/troubles-2_energy.py [good|bad|both]
"""
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "troubles" / "troubles-2"
ESP = WORK / "esp"
OUT = ROOT / "feuria_art" / "out" / "troubles"
WORK.mkdir(parents=True, exist_ok=True)

BASE = 120            # foot of the forge row
LEY_Y = 146           # the leyline along the road


def figure(src, name, w, h, chibi=True, flip=False):
    dst = WORK / f"en_{name}_{Path(src).stem}_{w}x{h}.svg"
    if not dst.exists() or dst.stat().st_mtime < Path(src).stat().st_mtime:
        cmd = [PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst),
               "--size", f"{w}x{h}", "--fit", "contain", "--name", name]
        if chibi:
            cmd.append("--chibi")
        subprocess.run(cmd, check=True, capture_output=True)
    s = sprite(dst)
    return s.flipped() if flip else s


def tint(spr, keys, target, t=0.55):
    """Recolour the clothing parts of a sprite toward a palette colour (crowd variety)."""
    for part, pix in spr.parts.items():
        if any(k in part for k in keys):
            spr.parts[part] = {p: mix(col, target, t) for p, col in pix.items()}
    return spr


def _lum(h):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.299 * r + 0.587 * g + 0.114 * b


def match_ref(spr, ref_path):
    """Recolour each part of spr with the tones of the same part in a reference pixel sprite:
    colours are matched by brightness rank, so the light/dark cel shading is kept."""
    from collections import Counter
    ref = sprite(ref_path)
    for part, pix in spr.parts.items():
        if part == "outline" or part not in ref.parts:
            continue
        mine = [c for c, _ in Counter(pix.values()).most_common()]
        theirs = [c for c, n in Counter(ref.parts[part].values()).most_common() if n >= 3] or \
            [c for c, _ in Counter(ref.parts[part].values()).most_common()]
        mine_s = sorted(mine, key=_lum)
        theirs_s = sorted(theirs, key=_lum)
        cmap = {}
        for i, col in enumerate(mine_s):
            j = round(i * (len(theirs_s) - 1) / max(1, len(mine_s) - 1)) if len(mine_s) > 1 else len(theirs_s) // 2
            cmap[col] = theirs_s[j]
        spr.parts[part] = {p: cmap[c] for p, c in pix.items()}
    return spr


def src(name, fallback):
    p = ESP / f"{name}.svg"
    return p if p.exists() else ROOT / "sprites" / "batch10" / "body" / f"{fallback}.svg"


# ------------------------------------------------------------------------------------------------
def sky(c, bad):
    s = c.layer("sky")
    bands = [(0, P.sky.night), (26, mix(P.sky.night, P.sky.dusk, 0.5)), (48, P.sky.dusk),
             (68, mix(P.sky.dusk, P.sky.autumn_rose, 0.35 if not bad else 0.12))]
    if not bad:
        bands.append((84, mix(P.sky.dusk, P.sky.autumn_rose, 0.6)))   # town glow on the low clouds
    for (y0, col), nxt in zip(bands, bands[1:] + [(BASE, None)]):
        s.rect(0, y0, 320, nxt[0] - y0, col)
    st = c.layer("stars")
    rnd = random.Random(7)
    for _ in range(18):
        st.dot(rnd.randrange(0, 320), rnd.randrange(2, 30), P.sky.winter_light)


def hills(c, bad):
    h = c.layer("far-hills")
    h.poly([(0, 92), (40, 78), (86, 88), (140, 74), (200, 86), (252, 72), (320, 84), (320, 110), (0, 110)],
           P.season.snow_shade)
    h.poly([(0, 98), (60, 90), (120, 96), (180, 88), (250, 96), (320, 90), (320, 110), (0, 110)],
           mix(P.season.snow_shade, P.sky.dusk, 0.35))
    t = c.layer("far-pines")
    rnd = random.Random(3)
    for x in range(0, 320, 5):
        hgt = rnd.randrange(6, 11)
        base = 104 + rnd.randrange(0, 3)
        t.poly([(x, base), (x + 2.5, base - hgt), (x + 5, base)], P.green.forest_dark)
    t.rect(0, 104, 320, 16, P.green.forest_dark)


FORGES = [  # x, width, eave y, roof peak y, chimney x
    (-6, 82, 62, 40, 54),
    (84, 76, 56, 34, 96),
    (168, 74, 64, 44, 222),
    (250, 80, 58, 36, 304),
]


def forges(c, bad):
    rnd = random.Random(11)
    for i, (x, w, eave, peak, chx) in enumerate(FORGES):
        n = f"forge{i + 1}"
        ch = c.layer(f"{n}-chimney")
        ch.rect(chx, peak - 6, 9, eave - peak + 10, P.stone.mid)
        ch.rect(chx - 1, peak - 8, 11, 3, P.stone.light)
        ch.rect(chx - 1, peak - 10, 11, 2, P.season.snow)                  # snow cap
        ch.shade().outline()
        wl = c.layer(f"{n}-walls")
        wl.rect(x, eave, w, BASE - eave, P.terrazone.hartmark)                # timber upper floor
        for k in range(x + 2, x + w, 12):
            wl.rect(k, eave, 2, 30, darker(P.terrazone.hartmark))
        wl.rect(x, eave + 28, w, BASE - eave - 28, P.stone.mid)               # stone ground floor
        for y in range(eave + 30, BASE, 6):
            off = 0 if (y // 6) % 2 else 5
            wl.rect(x, y + 5, w, 1, P.stone.dark)
            for k in range(x + off, x + w, 10):
                wl.rect(k, y, 1, 5, P.stone.dark)
        wl.shade()
        rf = c.layer(f"{n}-roof")
        rf.poly([(x - 5, eave + 1), (x + w // 2, peak), (x + w + 5, eave + 1)], P.earth.dark)
        rf.poly([(x - 2, eave - 3), (x + w // 2, peak), (x + w + 2, eave - 3), (x + w // 2 + 10, eave - 6),
                 (x + w // 2 - 4, eave - 2), (x + 14, eave - 5)], P.season.snow)            # thick snow on the roof
        rf.rect(x - 5, eave, w + 10, 2, P.season.snow_shade)
        rf.shade(0.9).outline()
        # upper window
        wn = c.layer(f"{n}-window")
        wx = x + w // 2 - 7
        wn.rect(wx, eave + 8, 14, 13, P.earth.darkest)
        wn.rect(wx + 1, eave + 9, 12, 11, P.stone.black if bad else P.warm.orb)
        wn.rect(wx + 7, eave + 9, 1, 11, P.earth.darkest).rect(wx + 1, eave + 14, 12, 1, P.earth.darkest)
        wn.rect(wx - 1, eave + 21, 16, 2, P.season.snow)                     # snow on the sill
        if bad:
            for k in range(0, 14, 3):                                        # icicles under the eave
                wn.rect(x + 6 + k * 4, eave + 2, 1, 2 + rnd.randrange(0, 3), P.aether.glow)
        # forge mouth: an arch in the stone floor
        mo = c.layer(f"{n}-forge-mouth")
        mx, mw = x + w // 2 - 15, 30
        mtop = eave + 36
        mo.rect(mx, mtop, mw, BASE - mtop, P.stone.black)
        mo.ellipse(mx + mw / 2, mtop, mw / 2, 8, P.stone.black)
        if bad:
            mo.rect(mx + 2, mtop, mw - 4, BASE - mtop, P.earth.darkest)
            mo.ellipse(mx + mw / 2, mtop, mw / 2 - 2, 6, P.earth.darkest)
            mo.rect(mx + 5, BASE - 10, mw - 10, 6, P.stone.dark)                 # cold hearth
            mo.rect(mx + 5, BASE - 11, mw - 10, 1, P.stone.mid)
            mo.rect(mx + 2, BASE - 3, mw - 4, 3, P.season.snow_shade)            # snow blown in
        else:
            mo.rect(mx + 2, mtop, mw - 4, BASE - mtop, P.warm.russet)
            mo.ellipse(mx + mw / 2, mtop, mw / 2 - 2, 6, P.warm.russet)
            mo.rect(mx + 4, mtop + 4, mw - 8, BASE - mtop - 6, P.warm.ember)
            mo.rect(mx + 5, BASE - 10, mw - 10, 6, P.warm.ember_hot)              # fire bed
            mo.rect(mx + 9, BASE - 13, mw - 18, 4, P.ambio.flame)
            mo.rect(mx + 12, BASE - 15, mw - 24, 3, P.ambio.flame_core)
            mo.rect(mx + 5, BASE - 4, mw - 10, 2, P.stone.dark)
        mo.frame(mx - 1, mtop, mw + 2, BASE - mtop, P.stone.light)
    if not bad:
        sm = c.layer("chimney-smoke")
        for (x, w, eave, peak, chx) in FORGES:
            for k, r in enumerate((3, 4, 5, 6)):
                sm.ellipse(chx + 4 + k * 5, peak - 14 - k * 8, r + 1, r, P.stone.light)
        sm.shade(0.85)
        sp = c.layer("chimney-sparks")
        rnd = random.Random(5)
        for (x, w, eave, peak, chx) in FORGES:
            for _ in range(4):
                sp.dot(chx + rnd.randrange(-2, 12), peak - rnd.randrange(12, 34), P.ambio.spark)


def road(c, bad):
    r = c.layer("road-snow")
    r.rect(0, BASE, 320, 180 - BASE, P.season.snow)
    r.rect(0, BASE, 320, 3, P.season.snow_shade)
    for y, (a, b) in ((132, (0, 320)), (139, (10, 300)), (156, (0, 320)), (163, (20, 320)), (174, (0, 280))):
        r.rect(a, y, b - a, 1, P.season.snow_shade)                         # cart ruts
    glow = c.layer("forge-light-on-snow")
    for (x, w, eave, peak, chx) in FORGES:
        cx = x + w // 2
        if bad:
            glow.dither(cx - 16, BASE, 32, 8, P.season.snow_shade, 0.35)
        else:
            glow.poly([(cx - 14, BASE), (cx + 14, BASE), (cx + 24, BASE + 12), (cx - 24, BASE + 12)],
                      mix(P.season.snow, P.ambio.flame, 0.35))
            glow.poly([(cx - 10, BASE), (cx + 10, BASE), (cx + 14, BASE + 5), (cx - 14, BASE + 5)],
                      mix(P.season.snow, P.ambio.flame, 0.6))
    ley = c.layer("leyline")
    if bad:
        ley.rect(0, LEY_Y - 1, 320, 3, P.stone.mid)                          # dead line, half buried
        ley.rect(0, LEY_Y + 2, 320, 1, P.stone.dark)
        drift = c.layer("leyline-drifts")
        for x0, w in ((40, 14), (170, 18), (286, 12)):
            drift.ellipse(x0 + w / 2, LEY_Y + 1, w / 2, 3, P.season.snow)
    else:
        ley.rect(0, LEY_Y - 4, 320, 10, mix(P.season.snow, P.aether.light, 0.35))   # halo on the snow
        ley.rect(0, LEY_Y - 2, 320, 6, P.aether.crystal)
        ley.rect(0, LEY_Y - 1, 320, 4, P.aether.light)
        ley.rect(0, LEY_Y, 320, 2, P.aether.glow)
        for x in range(6, 320, 23):                                           # pulses of light along it
            ley.rect(x, LEY_Y - 1, 5, 4, P.aether.glow)
    posts = c.layer("leyline-posts")
    for x in (24, 124, 214, 304):
        posts.rect(x, LEY_Y - 12, 3, 12, P.stone.mid)
        posts.rect(x - 1, LEY_Y - 15, 5, 4, P.stone.dark if bad else P.aether.crystal)
        if not bad:
            posts.dot(x + 1, LEY_Y - 14, P.aether.glow)
        else:
            posts.rect(x - 1, LEY_Y - 16, 5, 1, P.season.snow)
    posts.outline()


def lamp(c, bad, x, y):
    if not bad:
        g = c.layer("lamp-light-on-snow")
        g.ellipse(x + 1, y + 2, 16, 3, mix(P.season.snow, P.warm.orb, 0.4))
    l = c.layer("lamp-post")
    l.rect(x, y - 56, 2, 56, P.stone.black)
    l.rect(x - 4, y - 66, 10, 10, P.stone.black)
    l.rect(x - 3, y - 65, 8, 8, P.stone.dark if bad else P.warm.orb_glow)
    l.rect(x - 5, y - 68, 12, 2, P.season.snow)
    l.rect(x - 3, y, 8, 2, P.stone.black)


def anvil(c, bad, x, y, name):
    a = c.layer(f"{name}-stump")
    a.rect(x + 3, y - 10, 16, 10, P.earth.wood)
    a.rect(x + 3, y - 10, 16, 1, P.earth.oak)
    a.shade().outline()
    b = c.layer(f"{name}-iron")
    b.poly([(x - 2, y - 20), (x + 22, y - 20), (x + 26, y - 17), (x + 20, y - 15), (x + 2, y - 15)], P.stone.dark)
    b.rect(x + 6, y - 15, 10, 5, P.stone.dark)
    b.rect(x - 2, y - 20, 24, 1, P.stone.light)
    b.shade().outline()
    if bad:
        s = c.layer(f"{name}-snow")
        s.poly([(x - 2, y - 21), (x + 2, y - 24), (x + 20, y - 24), (x + 24, y - 21)], P.season.snow)
        s.rect(x + 4, y - 11, 14, 1, P.season.snow)
        s.outline(P.season.snow_shade)
    else:
        h = c.layer(f"{name}-hot-bar")
        h.rect(x + 4, y - 22, 14, 2, P.ambio.flame).rect(x + 8, y - 22, 6, 2, P.ambio.flame_core)
        sp = c.layer(f"{name}-sparks")
        for dx, dy in ((10, -28), (14, -31), (6, -30), (18, -27), (3, -34), (21, -33), (12, -36)):
            sp.dot(x + dx, y + dy, P.ambio.spark)


def ember_cart(c, bad, x, y):
    """The ember cart (espresso prop), same place in both pictures. Bad: the last one, rimmed with snow."""
    cart = figure(ESP / "cart.svg", "cart", 64, 42, chibi=False)
    sh = c.layer("ember-cart-shadow")
    sh.ellipse(x, y, 26, 2, P.season.snow_shade)
    c.place(cart, x, y, prefix="ember-cart", anchor="feet")
    if bad:
        bx0, by0, bx1, by1 = cart.bbox()
        ox, oy = x - (bx0 + bx1) // 2, y - by1
        top = {}
        for part in cart.parts.values():
            for (px, py) in part:
                if px + ox not in top or py + oy < top[px + ox]:
                    top[px + ox] = py + oy
        s = c.layer("ember-cart-snow")
        for px, py in top.items():
            if px < x + 14 and (px % 7) < 4:
                s.rect(px, py - 1, 1, 2, P.season.snow)


def figures(c, bad):
    if bad:
        q = [("bucket1", "rogue", 50, 80, 222, False), ("bucket2", "scholar", 46, 74, 188, False),
             ("bucket1", "rogue", 46, 74, 154, False), ("bucket2", "miner", 44, 70, 122, False)]
        sh = c.layer("queue-shadows")
        for k, (nm, fb, w, h, x, fl) in enumerate(q):
            sh.ellipse(x, 171 - k, 12, 2, P.season.snow_shade)
        tints = {2: (("cloak",), P.green.forest), 3: (("shawl", "skirt", "dress"), P.terrazone.lowmere)}
        for k, (nm, fb, w, h, x, fl) in enumerate(q):
            s = figure(src(nm, fb), f"{nm}_{k}", w, h, flip=fl)
            if k in tints:
                tint(s, *tints[k])
            c.place(s, x, 171 - k, prefix=f"queue{k + 1}", anchor="feet")
    else:
        smith_src = ROOT / "sprites" / "batch10" / "body" / "smith.svg"
        s = figure(smith_src, "smith", 60, 96)
        # pixel_scene's palette snap turned his navy shirt / brown apron green: bring back the
        # established batch10 smith colours, part by part (sprites/batch10/characters/smith/body.svg)
        match_ref(s, ROOT / "sprites" / "batch10" / "characters" / "smith" / "body.svg")
        sh = c.layer("smith-shadow")
        sh.ellipse(52, 172, 16, 3, mix(P.season.snow, P.ambio.flame, 0.35))
        c.place(s, 52, 172, prefix="smith", anchor="feet")


def build(bad):
    c = Canvas(320, 180)
    sky(c, bad)
    hills(c, bad)
    forges(c, bad)
    road(c, bad)
    lamp(c, bad, 186, 160)
    ember_cart(c, bad, 270, 168)
    figures(c, bad)
    anvil(c, bad, 74, 172, "anvil")
    snow = c.layer("falling-snow")
    rnd = random.Random(21)
    for _ in range(70 if bad else 40):
        x, y = rnd.randrange(0, 320), rnd.randrange(0, 180)
        snow.dot(x, y, P.season.snow)
    name = "trouble-energy-shock-bad" if bad else "trouble-energy-shock-good"
    return c.save(OUT / f"{name}.svg")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    for flag in (["good", "bad"] if which == "both" else [which]):
        print(build(flag == "bad"))
