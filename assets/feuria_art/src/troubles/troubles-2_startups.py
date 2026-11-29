#!/usr/bin/env python3
"""trouble-startups-good / trouble-startups-bad (brief List F, year 1).

Young makers find no backing in Feuria and take their ideas abroad.
  good: the street by the Academy of Lutes lined with small new workshops, signs going up,
        a lender shaking a young maker's hand.
  bad:  the same street shuttered; at its end the harbour and a queue of young people with
        tool rolls boarding a ship to Ameron.
Same viewpoint and composition; only what changed differs.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/troubles/troubles-2_startups.py [good|bad|both]
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix, OUTLINE  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "troubles" / "troubles-2"
ESP = WORK / "esp"
OUT = ROOT / "feuria_art" / "out" / "troubles"
WORK.mkdir(parents=True, exist_ok=True)

GROUND = 128          # street / quay line (back edge of the cobbles)
HARBOUR_X = 236       # where the street opens onto the quay


def figure(src, name, w, h, chibi=True, flip=False):
    """espresso SVG -> Feuria pixel sprite sized w x h (cached in WORK)."""
    dst = WORK / f"st_{name}_{Path(src).stem}_{w}x{h}.svg"
    if not dst.exists() or dst.stat().st_mtime < Path(src).stat().st_mtime:
        cmd = [PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst),
               "--size", f"{w}x{h}", "--fit", "contain", "--name", name]
        if chibi:
            cmd.append("--chibi")
        subprocess.run(cmd, check=True, capture_output=True)
    s = sprite(dst)
    if Path(src).stem == "maker3":      # her espresso coat came out indigo (Ameron's colour): make it Feurian
        tint(s, ("coat", "sleeve"), P.terrazone.hartmark)
    return s.flipped() if flip else s


def tint(spr, keys, target, t=0.6):
    """Recolour clothing parts toward a palette colour."""
    for part, pix in spr.parts.items():
        if any(k in part for k in keys):
            spr.parts[part] = {p: mix(col, target, t) for p, col in pix.items()}
    return spr


def src(name, fallback):
    p = ESP / f"{name}.svg"
    return p if p.exists() else ROOT / "sprites" / "batch10" / "body" / f"{fallback}.svg"


# ------------------------------------------------------------------------------------------------
def sky(c, bad):
    s = c.layer("sky")
    top, low = ((P.sky.winter, P.sky.winter_light) if bad else (P.sky.spring, P.sky.spring_light))
    s.rect(0, 0, 320, GROUND, top)
    s.rect(0, 58, 320, 40, mix(top, low, 0.5))
    s.rect(0, 74, 320, 30, low)
    cl = c.layer("clouds")
    col = P.stone.chalk if bad else P.sky.winter_light
    for cx, cy, r in ((96, 16, 14), (116, 12, 10), (210, 24, 16), (232, 20, 11), (290, 40, 12), (304, 37, 9)):
        cl.ellipse(cx, cy, r, r * 0.45, col)
    if bad:  # low grey overcast band
        cl.rect(0, 0, 320, 6, P.stone.pale)
        cl.ellipse(160, 4, 90, 6, P.stone.pale)
    cl.shade(0.92)


def harbour(c, bad):
    """Sea at the end of the street, far headland, quay edge."""
    far = c.layer("far-headland")
    far.poly([(HARBOUR_X, 96), (262, 88), (288, 90), (320, 84), (320, 98), (HARBOUR_X, 98)], P.sky.mountain_far)
    sea = c.layer("sea")
    sea.rect(HARBOUR_X, 96, 84, GROUND - 96, P.water.sea)
    sea.rect(HARBOUR_X, 96, 84, 2, P.water.shallow)
    for y, xs in ((102, (244, 270, 300)), (108, (252, 286, 312)), (115, (240, 268, 298)), (121, (258, 290))):
        for x in xs:
            sea.rect(x, y, 7, 1, P.water.shallow)
    sea.rect(HARBOUR_X, GROUND - 3, 84, 3, P.water.deep)


def ship(c, bad):
    """Docked ship at the quay. Good: a modest Feurian coaster. Bad: a tall Ameron ship."""
    hull = c.layer("ship-hull")
    if bad:
        main, dark, trim = P.ameron.main, P.ameron.dark, P.ameron.gold
        top = 104
        hull.poly([(248, top), (320, top), (320, 124), (258, 124)], main)
        hull.poly([(244, top - 6), (262, top - 6), (262, top), (248, top)], main)       # raised bow
        hull.rect(250, top + 2, 70, 2, trim)
        hull.rect(256, 116, 64, 8, dark)
        for x in range(266, 320, 9):
            hull.rect(x, top + 6, 3, 3, darker(dark))                                  # gun-less ports
        hull.shade().outline()
        mast = c.layer("ship-masts")
        for mx, mtop in ((272, 8), (300, 18)):
            mast.rect(mx, mtop, 2, top - mtop, P.earth.dark)
            mast.rect(mx - 12, mtop + 6, 26, 1, P.earth.dark)
            mast.rect(mx - 14, mtop + 30, 30, 1, P.earth.dark)
        mast.line(246, top - 6, 272, 10, P.earth.dark)
        sail = c.layer("ship-sails")
        for mx, mtop in ((272, 8), (300, 18)):
            sail.poly([(mx - 11, mtop + 7), (mx + 13, mtop + 7), (mx + 15, mtop + 29), (mx - 13, mtop + 29)],
                      P.stone.bone)
            sail.poly([(mx - 13, mtop + 31), (mx + 15, mtop + 31), (mx + 16, mtop + 56), (mx - 14, mtop + 56)],
                      P.stone.bone)
        sail.poly([(250, top - 8), (270, 14), (270, top - 10)], P.stone.chalk)
        sail.shade().outline()
        star = c.layer("ship-ameron-star")       # gold eight-point star with a wing, on the main sail
        cx, cy = 273, 50
        star.rect(cx - 5, cy, 11, 1, trim).rect(cx, cy - 5, 1, 11, trim)
        for d in range(1, 4):
            for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                star.dot(cx + sx * d, cy + sy * d, trim)
        star.rect(cx - 1, cy - 1, 3, 3, trim)
        star.grid(["..##", ".###", "####"], cx + 3, cy - 6, {"#": trim})
        flag = c.layer("ship-pennant")
        flag.rect(273, 2, 1, 6, P.earth.dark)
        flag.poly([(274, 2), (286, 4), (274, 6)], main).dot(276, 4, trim)
        # (the gangplank is drawn in figures(), after the far queue, so nothing covers it)
    else:
        top = 112
        hull.poly([(252, top), (316, top), (310, 125), (258, 125)], P.earth.wood)
        hull.rect(254, top + 3, 60, 1, P.earth.brown)
        hull.rect(258, 121, 52, 4, P.earth.brown)
        hull.shade().outline()
        mast = c.layer("ship-masts")
        mast.rect(283, 58, 2, top - 58, P.earth.dark)
        mast.rect(270, 62, 28, 1, P.earth.dark)
        sail = c.layer("ship-sails")
        sail.poly([(271, 63), (297, 63), (300, 104), (268, 104)], P.earth.parchment)
        sail.rect(268, 80, 32, 1, P.earth.tan)
        sail.shade().outline()
        flag = c.layer("ship-feuria-banners")          # three banners on one mast
        flag.rect(284, 48, 1, 10, P.earth.dark)
        for i, col in enumerate((P.terrazone.hartmark, P.terrazone.franiona, P.terrazone.lowmere)):
            flag.rect(285, 48 + i * 3, 7, 3, col)
        # small crates being unloaded
        cr = c.layer("quay-crates")
        for x, y in ((240, GROUND - 6), (246, GROUND - 6), (243, GROUND - 11)):
            cr.rect(x, y, 6, 6, P.earth.oak).frame(x, y, 6, 6, P.earth.brown)
        cr.shade().outline()
    bol = c.layer("bollards")
    for x in (238, 316):
        bol.rect(x, GROUND - 4, 3, 4, P.stone.dark)
    bol.outline()


def academy(c, bad):
    """The Academy of Lutes: a tall stone tower with a slate cone roof at the head of the street."""
    t = c.layer("academy-tower")
    x0, x1 = 6, 52
    t.rect(x0, 26, x1 - x0, GROUND - 26, P.stone.light)
    for y in range(28, GROUND, 8):                 # stone courses
        off = 0 if (y // 8) % 2 else 6
        for x in range(x0 + off, x1, 12):
            t.rect(x, y, 1, 7, P.stone.mid)
        t.rect(x0, y + 7, x1 - x0, 1, P.stone.mid)
    t.rect(x0 - 2, 24, x1 - x0 + 4, 4, P.stone.pale)          # cornice
    t.rect(x0 - 2, 70, x1 - x0 + 4, 2, P.stone.pale)
    t.shade().outline()
    r = c.layer("academy-roof")
    r.poly([(x0 - 4, 25), ((x0 + x1) // 2, -2), (x1 + 4, 25)], P.terrazone.lowmere)
    for i in range(4):
        r.line(x0 + 2 + i * 10, 24, (x0 + x1) // 2, 2, darker(P.terrazone.lowmere))
    r.shade().outline()
    w = c.layer("academy-windows")
    lit = P.stone.dark if bad else P.warm.orb
    for wx in (14, 38):
        w.rect(wx, 36, 6, 24, P.stone.black).ellipse(wx + 3, 36, 3, 3, P.stone.black)
        w.rect(wx + 1, 38, 4, 21, lit)
        w.rect(wx + 1, 48, 4, 1, P.stone.black)
    w.rect(24, 78, 10, 14, P.stone.black)
    w.rect(25, 79, 8, 12, lit)
    w.rect(28, 78, 1, 14, P.stone.black)
    lute = c.layer("academy-lute-relief")          # carved lute over the door: the Academy's sign
    lute.ellipse(29, 101, 5, 4, P.stone.chalk).rect(28, 92, 2, 7, P.stone.chalk).rect(27, 90, 4, 2, P.stone.chalk)
    lute.dot(29, 101, P.stone.mid)
    lute.outline(P.stone.mid)
    d = c.layer("academy-door")
    d.rect(21, 108, 16, 20, P.earth.leather).ellipse(29, 108, 8, 5, P.earth.leather)
    d.rect(29, 104, 1, 24, P.earth.dark)
    d.shade().outline()
    b = c.layer("academy-banner")                  # Lowmere banner with the loom shuttle
    b.rect(48, 40, 9, 22, P.terrazone.lowmere).poly([(48, 62), (52, 66), (57, 62)], P.terrazone.lowmere)
    b.rect(50, 50, 5, 2, P.terrazone.lowmere_trim).dot(52, 49, P.terrazone.lowmere_trim)
    b.rect(47, 39, 11, 1, P.earth.dark)
    if bad:                                        # faded grey-blue, torn short with a ragged notch
        b.erase(48, 57, 9, 12)
        for ex, ey, eh in ((48, 55, 2), (50, 56, 1), (53, 53, 4), (54, 52, 5), (55, 54, 3)):
            b.erase(ex, ey, 1, eh)
        b.recolor({P.terrazone.lowmere: mix(P.terrazone.lowmere, P.stone.pale, 0.62),
                   P.terrazone.lowmere_trim: mix(P.terrazone.lowmere_trim, P.stone.pale, 0.55)})
    b.shade().outline()


SHOPS = [  # x, width, roof top, wall colour, roof colour, awning colour, sign emblem
    (58, 58, 44, P.earth.parchment, P.warm.terracotta, P.terrazone.franiona, "gear"),
    (116, 60, 32, P.earth.parchment_light, P.terrazone.hartmark, P.terrazone.lowmere, "shuttle"),
    (176, 58, 48, P.earth.tan, P.stone.dark, P.terrazone.hartmark, "coil"),
]


def emblem(l, kind, x, y, col):
    if kind == "gear":
        l.ellipse(x, y, 3, 3, col).dot(x, y, P.earth.oak)
        for dx, dy in ((0, -4), (0, 4), (-4, 0), (4, 0)):
            l.dot(x + dx, y + dy, col)
    elif kind == "shuttle":
        l.poly([(x - 5, y), (x - 2, y - 2), (x + 2, y - 2), (x + 5, y), (x + 2, y + 2), (x - 2, y + 2)], col)
        l.rect(x - 1, y - 1, 3, 2, P.earth.oak)
    else:  # aether coil
        for i in range(4):
            l.line(x - 4 + i * 2, y + 3, x - 3 + i * 2, y - 3, col)
        l.rect(x - 4, y - 3, 9, 1, col)


def workshops(c, bad):
    for i, (x, w, rt, wall, roof, awn, sign) in enumerate(SHOPS):
        n = f"shop{i + 1}"
        eave = rt + 14
        f = c.layer(f"{n}-facade")
        f.rect(x, eave, w, GROUND - eave, wall)
        tim = P.earth.brown
        f.rect(x, eave, w, 2, tim).rect(x, eave + 36, w, 2, tim)
        f.rect(x, eave, 2, GROUND - eave, tim).rect(x + w - 2, eave, 2, GROUND - eave, tim)
        f.line(x + 2, eave + 2, x + 14, eave + 36, tim).line(x + w - 3, eave + 2, x + w - 15, eave + 36, tim)
        f.rect(x, GROUND - 6, w, 6, P.stone.mid)                     # stone plinth
        if bad:   # a few damp stains on the plaster
            f.rect(x + 4, eave + 39, 10, 3, darker(wall, 0.9)).rect(x + w - 12, eave + 4, 7, 2, darker(wall, 0.9))
        f.shade()
        ro = c.layer(f"{n}-roof")
        ro.poly([(x - 4, eave + 1), (x + w // 2, rt), (x + w + 4, eave + 1)], roof)
        ro.rect(x + w - 16, rt + 2, 7, 10, P.stone.mid)              # chimney
        ro.shade().outline()
        win = c.layer(f"{n}-upper-window")
        wx = x + w // 2 - 6
        win.rect(wx, eave + 12, 12, 14, P.earth.dark)
        win.rect(wx + 1, eave + 13, 10, 12, P.stone.dark if bad else P.warm.orb)
        win.rect(wx + 6, eave + 13, 1, 12, P.earth.dark).rect(wx + 1, eave + 19, 10, 1, P.earth.dark)
        # ground floor: door + shop window
        gf = c.layer(f"{n}-shopfront")
        dx = x + 6 if i != 1 else x + w - 20
        sx = x + 24 if i != 1 else x + 6
        gf.rect(dx, GROUND - 30, 14, 24, P.earth.darkest)
        gf.rect(sx, GROUND - 28, 26, 16, P.earth.dark)
        if bad:
            gf.rect(dx + 1, GROUND - 29, 12, 23, P.earth.wood)
            gf.rect(sx + 1, GROUND - 27, 24, 14, P.earth.wood)
            for yy in range(GROUND - 27, GROUND - 13, 4):           # shutter slats
                gf.rect(sx + 1, yy, 24, 1, P.earth.brown)
            gf.rect(dx + 6, GROUND - 29, 1, 23, P.earth.brown)
        else:
            gf.rect(dx + 1, GROUND - 29, 12, 23, P.warm.orb_deep)     # open door, warm inside
            gf.rect(dx + 1, GROUND - 29, 4, 23, P.earth.oak)          # door leaf swung open
            gf.rect(sx + 1, GROUND - 27, 24, 14, P.warm.orb)
            gf.rect(sx + 12, GROUND - 27, 1, 14, P.earth.dark)
            for k in range(3):                                        # goods in the window
                gf.rect(sx + 3 + k * 7, GROUND - 18, 4, 5, (P.aether.crystal, P.earth.brown, P.stone.mid)[k])
        gf.shade()
        if bad:
            bd = c.layer(f"{n}-boards")
            bd.line(dx - 1, GROUND - 29, dx + 14, GROUND - 9, P.earth.oak)
            bd.line(dx - 1, GROUND - 28, dx + 14, GROUND - 8, P.earth.oak)
            bd.line(sx - 1, GROUND - 22, sx + 27, GROUND - 20, P.earth.oak)
            bd.line(sx - 1, GROUND - 21, sx + 27, GROUND - 19, P.earth.oak)
            bd.outline(P.earth.dark)
        else:
            aw = c.layer(f"{n}-awning")
            ay = GROUND - 36
            for k in range(0, 32, 4):
                aw.poly([(sx - 3 + k, ay), (sx + 1 + k, ay), (sx + 2 + k, ay + 6), (sx - 2 + k, ay + 6)],
                        awn if (k // 4) % 2 == 0 else P.stone.bone)
            aw.shade().outline()
        # hanging sign on an iron bracket
        sg = c.layer(f"{n}-sign")
        bx = x + w - 2 if i != 1 else x + 2
        dirx = 1 if i != 1 else -1
        sg.rect(min(bx, bx + dirx * 12), eave + 40, 13, 1, P.stone.black)
        cx = bx + dirx * 9
        if bad and i != 2:
            # sign hanging by one chain, crooked; or gone
            if i == 0:
                sg.line(cx - 4, eave + 41, cx - 4, eave + 45, P.stone.black)
                sg.poly([(cx - 6, eave + 45), (cx, eave + 45), (cx + 6, eave + 55), (cx, eave + 56)], P.earth.wood)
            else:
                sg.line(cx - 4, eave + 41, cx - 4, eave + 43, P.stone.black)
                sg.line(cx + 4, eave + 41, cx + 4, eave + 43, P.stone.black)
        elif bad:
            pass
        else:
            sg.line(cx - 4, eave + 41, cx - 4, eave + 44, P.stone.black).line(cx + 4, eave + 41, cx + 4, eave + 44, P.stone.black)
            sg.rect(cx - 7, eave + 44, 15, 11, P.earth.oak)
            sg.shade()
            emblem(sg, sign, cx, eave + 49, P.warm.orb_deep if i == 0 else (P.stone.bone if i == 1 else P.aether.light))
        sg.outline()
    if not bad:
        # a brand-new sign going up on shop 3: ladder + fresh board
        ld = c.layer("ladder")
        lx = 200
        ld.line(lx, GROUND, lx + 10, GROUND - 52, P.earth.wood).line(lx + 7, GROUND, lx + 17, GROUND - 52, P.earth.wood)
        for k in range(6, 52, 7):
            ld.line(lx + k // 5, GROUND - k, lx + 7 + k // 5, GROUND - k, P.earth.oak)
        ns = c.layer("new-sign")
        ns.rect(208, GROUND - 68, 22, 11, P.earth.parchment).frame(208, GROUND - 68, 22, 11, P.earth.oak)
        emblem(ns, "coil", 219, GROUND - 63, P.aether.crystal)
        ns.outline()
        # smoke from the chimneys
        sm = c.layer("chimney-smoke")
        for (x, w, rt, *_r) in SHOPS:
            cx = x + w - 13
            for k, r in enumerate((3, 4, 5)):
                sm.ellipse(cx + k * 4, rt - 2 - k * 7, r, r - 1, P.stone.chalk)
        sm.shade(0.9)


def street(c, bad):
    st = c.layer("street")
    st.rect(0, GROUND, 320, 180 - GROUND, P.stone.mid)
    for row, y in enumerate(range(GROUND + 2, 180, 6)):          # cobble courses
        off = (row % 2) * 5
        st.rect(0, y + 5, 320, 1, P.stone.dark)
        for x in range(off, 320, 10):
            st.rect(x, y, 1, 5, P.stone.dark)
    st.rect(0, GROUND, 320, 2, P.stone.pale)                       # kerb
    st.rect(HARBOUR_X, GROUND, 84, 2, P.stone.chalk)               # quay edge
    if bad:
        lit = c.layer("street-litter")                             # blown leaves, a fallen board
        for x, y in ((40, 150), (92, 166), (130, 140), (160, 172), (226, 160), (70, 136), (290, 170)):
            lit.rect(x, y, 2, 1, P.season.leaf_brown).dot(x + 1, y + 1, P.season.leaf_orange)
        lit.rect(96, 140, 18, 3, P.earth.wood).outline(P.earth.dark)
    else:
        lit = c.layer("street-crates")
        for x, y in ((124, GROUND + 2), (131, GROUND + 2), (127, GROUND - 4)):
            lit.rect(x, y, 7, 6, P.earth.oak).frame(x, y, 7, 6, P.earth.wood)
        lit.ellipse(66, GROUND + 4, 4, 3, P.warm.terracotta).rect(64, GROUND - 2, 5, 4, P.green.leaf)   # flower pot
        lit.shade().outline()
    lamp = c.layer("street-lamp")
    lx = 52
    lamp.rect(lx, 76, 2, GROUND - 74, P.stone.black)
    lamp.rect(lx - 3, 70, 8, 7, P.stone.black)
    lamp.rect(lx - 2, 71, 6, 5, P.stone.dark if bad else P.warm.orb_glow)
    lamp.rect(lx - 4, GROUND + 2, 10, 2, P.stone.black)


def gangplank(c):
    """Bad picture: the plank from the quay up to the Ameron ship's deck, with a rope rail."""
    gp = c.layer("gangplank")
    x0, y0, x1, y1 = 229, GROUND, 252, 104
    for d in range(3):                                     # 3 px thick plank
        gp.line(x0, y0 - d, x1, y1 - d, P.earth.oak if d else P.earth.brown)
    for k in range(4, 22, 5):                              # cleats
        gp.dot(x0 + k, y0 - 3 - round(k * (y0 - y1) / (x1 - x0)), P.earth.brown)
    gp.outline(P.earth.dark)
    rail = c.layer("gangplank-rail")
    rail.rect(x0 + 1, y0 - 13, 1, 10, P.earth.dark).rect(x1 - 1, y1 - 12, 1, 10, P.earth.dark)
    rail.line(x0 + 1, y0 - 13, x1 - 1, y1 - 12, P.earth.tan)


def figures(c, bad):
    if bad:
        # the queue: young makers with small backpacks walking to the harbour, smaller ones on the quay
        far = [("maker3", "pilot", 22, 36, 221), ("walker2", "child", 22, 36, 211), ("leaver2", "pilot", 22, 36, 201)]
        for k, (nm, fb, w, h, x) in enumerate(far):
            s = figure(src(nm, fb), f"q{k}", w, h)
            if nm == "walker2":
                tint(s, ("hair",), P.terrazone.franiona, 0.7)
            c.place(s, x, GROUND + 3, prefix=f"queue-far{k + 1}", anchor="feet")
        gangplank(c)
        # one already on the gangplank, climbing to the deck
        s = figure(src("walker1", "child"), "q-plank", 20, 33)
        c.place(s, 241, 114, prefix="queue-boarding", anchor="feet")
        # the near three: upright young walkers with small packs; in the middle the same young maker
        # as in the good picture (leaver2), now leaving
        near = [("walker1", "child", 56, 88, 190), ("leaver2", "pilot", 58, 92, 150), ("walker2", "child", 54, 86, 110)]
        sh = c.layer("queue-shadows")
        for k, (nm, fb, w, h, x) in enumerate(near):
            sh.ellipse(x, 168 - k * 2, 14, 2, P.stone.dark)
        for k, (nm, fb, w, h, x) in enumerate(near):
            s = figure(src(nm, fb), f"qn{k}", w, h)
            if k == 2:   # a different young maker: fair hair
                tint(s, ("hair",), P.terrazone.franiona, 0.7)
            c.place(s, x, 168 - k * 2, prefix=f"queue-near{k + 1}", anchor="feet")
    else:
        maker = figure(src("leaver2", "pilot"), "maker", 58, 92)
        lender = figure(src("lender", "merchant"), "lender", 58, 92, flip=True)
        sh = c.layer("figure-shadows")
        sh.ellipse(140, 170, 30, 3, P.stone.dark)
        c.place(maker, 122, 170, prefix="maker", anchor="feet")
        c.place(lender, 158, 170, prefix="lender", anchor="feet")
        hs = c.layer("handshake")                                  # the two hands meeting
        hx, hy = 138, 130
        hs.rect(hx, hy, 6, 4, P.skin.mid).rect(hx + 1, hy - 1, 4, 1, P.skin.light)
        hs.rect(hx - 4, hy + 1, 4, 3, P.sky.summer_light).rect(hx + 6, hy + 1, 4, 3, P.green.forest_dark)
        hs.outline()
        far = figure(src("maker3", "merchant"), "passer", 22, 36)
        c.place(far, 252, GROUND + 3, prefix="docker", anchor="feet")


def build(bad):
    c = Canvas(320, 180)
    sky(c, bad)
    harbour(c, bad)
    ship(c, bad)
    academy(c, bad)
    workshops(c, bad)
    street(c, bad)
    if not bad:
        pass
    figures(c, bad)
    name = "trouble-startups-bad" if bad else "trouble-startups-good"
    return c.save(OUT / f"{name}.svg")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    for flag in (["good", "bad"] if which == "both" else [which]):
        print(build(flag == "bad"))
