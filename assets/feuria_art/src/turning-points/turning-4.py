#!/usr/bin/env python3
"""turning-4: year 4 turning point "Hartmark wants to leave" (List G).

Makes feuria_art/out/turning-points/{tp4-scene,tp4-bold,tp4-s1,tp4-s2}.svg (320x180 full scenes).
Setting drawn in code with pixl (back to front); figures/props from espresso (turning-4-esp.sh)
converted with pixel_scene.py --fit contain (--chibi for people) and placed with anchor="feet".

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/turning-points/turning-4.py [name ...]
The three choice cards share one light (grey autumn day, same palette weight) so none reads as the hero.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "turning-points" / "turning-4"
ESP, PX = WORK / "esp", WORK / "px"
OUT = ROOT / "feuria_art" / "out" / "turning-points"
PX.mkdir(parents=True, exist_ok=True)
OL = P.ink.outline


# ---------------------------------------------------------------- actors -------------------------
def actor(src, w, h, chibi=True, name=None):
    """espresso SVG -> pixel sprite of at most w x h (cached by size)."""
    name = name or src
    dst = PX / f"{name}-{w}x{h}.svg"
    if not dst.exists():
        cmd = [PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(ESP / f"{src}.svg"), str(dst),
               "--size", f"{w}x{h}", "--fit", "contain", "--name", name]
        if chibi:
            cmd.append("--chibi")
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    return sprite(dst)


def drop(spr, parts=(), box=None):
    """Remove whole parts (and every pixel inside box=(x0,y0,x1,y1)) from a sprite, in place."""
    for k in list(spr.parts):
        if any(k.endswith(p) or k == p for p in parts):
            del spr.parts[k]
        elif box:
            spr.parts[k] = {q: v for q, v in spr.parts[k].items()
                            if not (box[0] <= q[0] < box[2] and box[1] <= q[1] < box[3])}
    # prune outline pixels left hanging around what was removed
    body = {q for k, v in spr.parts.items() if not k.endswith("outline") for q in v}
    for k, v in spr.parts.items():
        if k.endswith("outline"):
            spr.parts[k] = {q: col for q, col in v.items()
                            if any((q[0] + dx, q[1] + dy) in body for dx in (-1, 0, 1) for dy in (-1, 0, 1))}
    return spr


def tint(spr, part_names, base):
    """Recolour parts to tones of `base`, keeping each pixel's light/dark (e.g. a cover in Lowmere blue)."""
    from pixl import rgb
    lum = lambda h: sum(rgb(h)) / 765
    for k, v in spr.parts.items():
        if any(k.endswith(n) for n in part_names):
            ls = [lum(c) for c in v.values()]
            mid = sorted(ls)[len(ls) // 2]
            for q, col in v.items():
                d = lum(col) - mid
                v[q] = darker(base, max(0.5, 1 + d * 1.6)) if d < 0 else lighter(base, 1 + d * 0.8)
    return spr


def big_eye(spr, brow=None):
    """Make the 2px eye (white + dark pupil) read at 1x: two rows tall plus a 1px brow above it."""
    k = next(k for k in spr.parts if k.endswith("eye"))
    eye = spr.parts.pop(k)
    face = next(v for kk, v in spr.parts.items() if kk.endswith("face"))
    skin = sorted(face.values(), key=list(face.values()).count)[-1]
    brow = brow or darker(skin, 0.55)
    y = max(q[1] for q in eye)
    new = dict(eye)
    new.update({(x, y + 1): col for (x, yy), col in eye.items() if yy == y})
    xs = [q[0] for q in eye]
    brows = {(x, y - 1): brow for x in range(min(xs), max(xs) + 1)}
    for v in spr.parts.values():
        for q in list(new) + list(brows):
            v.pop(q, None)
    spr.parts[k + "-brow"] = brows
    spr.parts[k] = new
    return spr


def part_px(spr, name):
    return next(v for k, v in spr.parts.items() if k.endswith(name))


def feet_origin(spr, x, y):
    """Top-left the sprite gets when placed with anchor='feet' at (x, y)."""
    bx0, by0, bx1, by1 = spr.bbox()
    return x - (bx0 + bx1) // 2, y - by1


# ---------------------------------------------------------------- emblems & props ----------------
DRAKE = ["..XX...", ".XXXX..", "XX.XXXX", "XXXXX..", ".XXX...", "..XX...", "..XXX.."]
WHEAT = [".X.X.X.", ".X.X.X.", "..XXX..", "...X...", "..XXX..", ".X.X.X.", "X..X..X"]
SHUTTLE = [".......", "...X...", "..XXX..", "XXX.XXX", "..XXX..", "...X...", "......."]
ZONES = {
    "hartmark": (P.terrazone.hartmark, P.terrazone.hartmark_trim, DRAKE),
    "franiona": (P.terrazone.franiona, P.terrazone.franiona_trim, WHEAT),
    "lowmere": (P.terrazone.lowmere, P.terrazone.lowmere_trim, SHUTTLE),
}


def banner(c, name, zone, x, y, w, h, wet=False):
    """Hanging swallow-tail banner, top-left at (x, y), with the zone emblem."""
    col, trim, emb = ZONES[zone]
    if wet:
        col = darker(col, 0.85)
    b = c.layer(f"{name}")
    notch = max(3, w // 3)
    b.poly([(x, y), (x + w, y), (x + w, y + h), (x + w // 2, y + h - notch), (x, y + h)], col)
    b.rect(x, y, w, 2, trim)
    b.rect(x + 1, y + 2, 1, h - notch - 1, darker(col, 0.86))        # fold shadow
    b.rect(x + w - 2, y + 2, 1, h - 3, darker(col, 0.72))            # lower-right shade
    b.outline(darker(col, 0.45))
    e = c.layer(f"{name}-emblem")
    ex, ey = x + (w - len(emb[0])) // 2, y + 4 + max(0, (h - notch - 4 - len(emb)) // 2)
    e.grid(emb, ex, ey, {"X": trim})
    return b


def pole(c, name, x, y0, y1, col=None, finial=True):
    p = c.layer(name)
    col = col or P.earth.oak
    p.rect(x, y0, 2, y1 - y0, col).rect(x + 1, y0, 1, y1 - y0, darker(col))
    if finial:
        p.rect(x - 1, y0 - 3, 4, 3, P.warm.orb_deep).dot(x, y0 - 3, P.warm.orb)
    p.outline()
    return p


def chest(c, name, x, y, w=40, h=26, slots=(14, 14, 14)):
    """The common chest seen from the front-top: oak body, iron bands, lid with one slot per terrazone.
    slots = slot lengths for (franiona, hartmark, lowmere) left to right."""
    body = c.layer(f"{name}")
    lid_h = 9
    body.rect(x, y, w, lid_h, P.earth.wood)                         # lid top (seen from above)
    body.rect(x, y + lid_h, w, h - lid_h, P.earth.brown)           # front
    body.rect(x, y + lid_h, w, 2, darker(P.earth.brown, 0.7))       # lid lip shadow
    for bx in (x + 3, x + w - 6):                                    # iron bands
        body.rect(bx, y, 3, h, P.stone.dark).rect(bx, y, 1, h, P.stone.mid)
    body.rect(x + w // 2 - 3, y + lid_h + 3, 6, 6, P.stone.dark)    # lock plate
    body.rect(x + w // 2 - 1, y + lid_h + 5, 2, 3, P.ink.outline)
    body.rect(x + 1, y + h - 2, w - 2, 2, darker(P.earth.brown, 0.72))
    body.outline()
    s = c.layer(f"{name}-slots")
    zones = ("franiona", "hartmark", "lowmere")
    cw = (w - 12) // 3
    for i, (z, ln) in enumerate(zip(zones, slots)):
        cx = x + 6 + i * cw + cw // 2
        col = ZONES[z][0]
        s.rect(cx - cw // 2 + 1, y + 2, cw - 2, 5, darker(P.earth.wood, 0.88))   # plate recess
        s.rect(cx - ln // 2 - 1, y + 3, ln + 2, 3, col)                           # zone-coloured plate
        s.rect(cx - ln // 2, y + 4, ln, 1, OL)                                     # the slot itself
    return body


def orb_lamp(c, name, x, y, chain_top=0):
    l = c.layer(name)
    l.rect(x, chain_top, 1, y - chain_top - 3, P.stone.dark)
    l.rect(x - 2, y - 3, 5, 2, P.stone.dark)
    l.ellipse(x + 0.5, y + 2, 3.5, 3.5, P.warm.orb)
    l.dot(x - 1, y + 1, P.warm.orb_glow).dot(x, y, P.warm.orb_glow)
    l.dot(x + 2, y + 4, P.warm.orb_deep).dot(x + 1, y + 5, P.warm.orb_deep)
    l.outline()
    g = c.layer(name + "-glow")
    g.ellipse(x + 0.5, y + 2, 9, 9, mix(P.earth.dark, P.warm.orb_deep, 0.35), fill=False)
    return l


def plank_wall(l, x, y, w, h, col, plank=7, seam=None, rng=0):
    l.rect(x, y, w, h, col)
    seam = seam or darker(col, 0.78)
    for i, px in enumerate(range(x, x + w, plank)):
        l.rect(px, y, 1, h, seam)
        if (i * 7 + rng) % 5 == 0:
            l.rect(px + 1, y, plank - 1, h, mix(col, darker(col, 0.9), 0.6))
        k = y + ((i * 37 + rng) % max(1, h - 4))                   # butt joint
        l.rect(px + 1, k, plank - 1, 1, seam)


def crowd(c, name, x0, x1, base, rows=2, seed=1, tones=None, dim=0.0, step=9):
    """Packed crowd as heads and shoulders (mid-ground, behind tables)."""
    tones = tones or [P.terrazone.hartmark, P.earth.brown, P.earth.leather, P.earth.rust, P.stone.dark,
                      P.green.moss, P.earth.wood]
    skins = [P.skin.mid, P.skin.warm, P.skin.tan, P.skin.light]
    hairs = [P.earth.darkest, P.earth.brown, P.stone.light, P.earth.rust, P.stone.chalk]
    for r in range(rows):
        l = c.layer(f"{name}-row{r + 1}")
        by = base - (rows - 1 - r) * 7
        k = seed * 31 + r * 17
        x = x0 + (r * 5) % step
        while x < x1:
            k = (k * 1103515245 + 12345) & 0x7FFFFFFF
            cl = tones[k % len(tones)]
            sk = skins[(k >> 4) % len(skins)]
            hr = hairs[(k >> 8) % len(hairs)]
            if dim:
                cl, sk, hr = (mix(v, P.earth.darkest, dim) for v in (cl, sk, hr))
            hy = by - 15 - (k >> 12) % 3
            l.rect(x - 5, hy + 7, 11, base + 6 - hy, cl)             # shoulders/body
            l.rect(x + 4, hy + 8, 2, base - hy, darker(cl))
            l.rect(x - 2, hy, 5, 6, sk)                               # head
            l.rect(x - 2, hy, 5, 2, hr).rect(x - 2, hy, 1, 4, hr)     # hair
            if (k >> 14) % 4 == 0:                                    # hood / cap
                l.rect(x - 3, hy - 1, 7, 3, cl)
            x += step - 1 + (k >> 16) % 3
        l.outline(darker(mix(P.earth.darkest, P.ink.outline, 0.5), 0.9))


def rain(l, x, y, w, h, col, gap=7, length=4, seed=0):
    for i, sx in enumerate(range(x - h // 2, x + w, gap)):
        for j, sy in enumerate(range(y + (i * 5 + seed) % 11, y + h, 13)):
            for t in range(length):
                px, py = sx + (sy - y) // 3 + t // 2, sy + t
                if x <= px < x + w and y <= py < y + h:
                    l.dot(px, py, col)


# ================================================================ tp4-scene =========================
def tp4_scene():
    c = Canvas(320, 180)
    # back wall: dark timber, heavy beams, warm orb light
    wall = c.layer("wall")
    plank_wall(wall, 0, 0, 320, 132, P.earth.dark, plank=8, seam=P.earth.darkest, rng=3)
    beams = c.layer("beams")
    beams.rect(0, 10, 320, 7, P.earth.rust).rect(0, 10, 320, 1, lighter(P.earth.rust)).rect(0, 16, 320, 1, P.earth.darkest)
    for px_ in (20, 120, 250, 300):
        beams.rect(px_, 17, 7, 115, P.earth.rust).rect(px_ + 5, 17, 2, 115, P.earth.darkest)
        beams.poly([(px_ - 10, 17), (px_ + 17, 17), (px_ + 7, 27), (px_, 27)], P.earth.rust)
    beams.rect(0, 0, 320, 4, P.earth.darkest)
    # open doors: rain and the other delegates outside
    DX, DY, DW, DH = 172, 38, 56, 92
    out = c.layer("outside-sky")
    out.rect(DX, DY, DW, DH, P.sky.winter)
    out.rect(DX, DY, DW, 10, mix(P.sky.winter, P.sky.mountain_far, 0.35))
    town = c.layer("outside-town")
    town.poly([(DX, DY + 50), (DX + 8, DY + 40), (DX + 16, DY + 50), (DX + 22, DY + 50), (DX + 22, DY + 36),
               (DX + 30, DY + 28), (DX + 38, DY + 36), (DX + 38, DY + 46), (DX + 46, DY + 38), (DX + DW, DY + 46),
               (DX + DW, DY + 64), (DX, DY + 64)], P.sky.mountain_far)
    town.rect(DX + 27, DY + 40, 3, 4, mix(P.sky.mountain_far, P.warm.orb, 0.55))
    town.rect(DX + 8, DY + 52, 2, 3, mix(P.sky.mountain_far, P.warm.orb, 0.45))
    street = c.layer("outside-street")
    street.rect(DX, DY + 64, DW, DH - 64, P.stone.mid)
    for yy in range(DY + 66, DY + DH, 4):
        for xx in range(DX + (yy // 4 % 2) * 3, DX + DW, 6):
            street.rect(xx, yy, 4, 1, P.stone.light)
    street.rect(DX + 6, DY + 80, 18, 2, P.sky.winter_light)           # puddle catching the sky
    fr = actor("delegate_fr", 22, 38)
    lw = actor("delegate_lw3", 22, 38)
    c.place(fr, DX + 18, DY + 82, prefix="delegate-franiona", anchor="feet")
    c.place(lw, DX + 38, DY + 84, prefix="delegate-lowmere", anchor="feet")
    rn = c.layer("outside-rain")
    rain(rn, DX, DY, DW, DH, P.sky.winter_light, gap=6, length=4)
    # door leaves swung open + frame
    door = c.layer("door")
    door.poly([(DX - 14, DY - 6), (DX, DY), (DX, DY + DH), (DX - 14, DY + DH + 6)], P.earth.brown)
    door.poly([(DX + DW, DY), (DX + DW + 14, DY - 6), (DX + DW + 14, DY + DH + 6), (DX + DW, DY + DH)], P.earth.brown)
    for k in (4, 9):
        door.line(DX - 14 + k, DY - 6 + k * 6 // 14, DX - 14 + k, DY + DH + 6 - k * 6 // 14, P.earth.rust)
        door.line(DX + DW + k, DY - k * 6 // 14 + 0, DX + DW + k, DY + DH + k * 6 // 14, darker(P.earth.brown))
    door.rect(DX - 12, DY + 30, 10, 2, P.stone.dark).rect(DX + DW + 2, DY + 30, 10, 2, P.stone.dark)
    door.rect(DX - 12, DY + 64, 10, 2, P.stone.dark).rect(DX + DW + 2, DY + 64, 10, 2, P.stone.dark)
    door.outline()
    frame = c.layer("door-frame")
    frame.frame(DX - 2, DY - 3, DW + 4, DH + 3, P.earth.rust).frame(DX - 1, DY - 2, DW + 2, DH + 2, P.earth.darkest)
    frame.rect(DX - 4, DY - 7, DW + 8, 4, P.earth.rust).rect(DX - 4, DY - 4, DW + 8, 1, P.earth.darkest)
    # lamps
    for i, lx in enumerate((118, 152, 270)):
        orb_lamp(c, f"lamp-{i + 1}", lx, 34 + (i % 2) * 6, chain_top=17)
    # floor
    floor = c.layer("floor")
    floor.rect(0, 132, 320, 48, P.earth.dark)
    for y in range(134, 180, 6):
        floor.rect(0, y, 320, 1, P.earth.darkest)
    floor.poly([(DX, 132), (DX + DW, 132), (DX + DW + 30, 180), (DX - 18, 180)], mix(P.earth.dark, P.sky.winter, 0.22))
    for y in range(134, 180, 6):
        floor.line(DX - (y - 132) * 18 // 48, y, DX + DW + (y - 132) * 30 // 48, y, mix(P.earth.darkest, P.sky.winter, 0.18))
    # the packed hall: rows of townsfolk
    crowd(c, "crowd-back-left", 2, 18, 130, rows=2, seed=2, dim=0.25)
    crowd(c, "crowd-back-mid", 84, 168, 128, rows=3, seed=5, dim=0.25)
    crowd(c, "crowd-back-right", 238, 320, 130, rows=3, seed=9, dim=0.2)
    # the reeve's dais and Hartmark banner
    dais = c.layer("dais")
    dais.rect(0, 140, 104, 8, P.earth.wood).rect(0, 148, 104, 6, P.earth.brown).rect(0, 140, 104, 1, P.earth.oak)
    dais.shade().outline()
    # table with the ballot urn
    tab = c.layer("table")
    tab.rect(80, 128, 96, 5, P.earth.oak).rect(80, 133, 96, 9, P.earth.wood)
    tab.rect(84, 142, 4, 18, P.earth.wood).rect(168, 142, 4, 18, P.earth.wood).rect(126, 142, 4, 14, darker(P.earth.wood))
    tab.shade().outline()
    urn = c.layer("ballot-urn")
    urn.poly([(118, 128), (142, 128), (144, 120), (146, 112), (142, 104), (118, 104), (114, 112), (116, 120)], P.warm.terracotta)
    urn.rect(120, 101, 20, 4, P.warm.russet).rect(126, 102, 8, 1, OL)               # lid with slot
    urn.rect(116, 112, 30, 2, P.terrazone.hartmark_trim)                            # painted band
    urn.rect(116, 108, 3, 12, lighter(P.warm.terracotta))
    urn.shade().outline()
    tok = c.layer("ballot-tokens")
    for i, (tx, tc) in enumerate(((100, P.stone.bone), (104, P.stone.black), (108, P.stone.bone), (152, P.stone.black),
                                  (156, P.stone.bone), (98, P.stone.black))):
        tok.rect(tx, 126 - (i % 2), 3, 2, tc)
    # reeve: speaking, one hand on the pole that carries Hartmark's banner
    reeve = actor("reeve", 74, 112)
    cap = part_px(reeve, "staff cap")                                   # stray cap floating off the staff
    drop(reeve, ["staff cap"], box=(min(q[0] for q in cap) - 1, 0, 99, max(q[1] for q in cap) + 2))
    big_eye(reeve)
    reeve = reeve.flipped()                                             # turned to the hall, staff in his left hand
    RX, RY = 72, 141
    ox, oy = feet_origin(reeve, RX, RY)
    shaft = part_px(reeve, "staff shaft")
    top = min(q[1] for q in shaft)
    sx = sorted(q[0] for q in shaft if q[1] == top)
    px_ = ox + sx[len(sx) // 2] - 1
    pole(c, "banner-pole", px_, 8, oy + top + 2, P.earth.wood)
    c.layer("banner-crossbar").rect(px_ - 15, 10, 32, 2, P.earth.wood).outline()
    banner(c, "banner-hartmark", "hartmark", px_ - 14, 12, 30, 46)
    c.place(reeve, RX, RY, prefix="reeve", anchor="feet")
    # foreground: townsfolk listening, turned toward the reeve
    c.place(actor("townswoman", 70, 104).flipped(), 266, 186, prefix="townswoman", anchor="feet")
    c.place(actor("townsman", 78, 112).flipped(), 306, 192, prefix="townsman", anchor="feet")
    c.place(actor("smith", 64, 96).flipped(), 222, 166, prefix="smith", anchor="feet")
    return c


# ================================================================ choice cards: shared grey day ====
def grey_sky(c, h=90, cloud_y=(14, 34)):
    sky = c.layer("sky")
    sky.rect(0, 0, 320, h, P.sky.winter)
    sky.rect(0, 0, 320, 8, mix(P.sky.winter, P.sky.mountain_far, 0.45))
    cl = c.layer("clouds")
    for i, (cx, cy, rx) in enumerate(((40, cloud_y[0], 46), (150, cloud_y[1], 60), (270, cloud_y[0] + 6, 52))):
        cl.ellipse(cx, cy, rx, 7, P.sky.winter_light)
        cl.rect(cx - rx + 8, cy + 3, 2 * rx - 16, 3, mix(P.sky.winter, P.sky.mountain_far, 0.2))
    return sky


# ================================================================ tp4-bold ==========================
def tp4_bold():
    c = Canvas(320, 180)
    grey_sky(c, 120)
    hills = c.layer("hills")
    hills.poly([(0, 96), (60, 84), (140, 92), (220, 80), (320, 90), (320, 130), (0, 130)], P.green.greywood)
    hills.poly([(0, 108), (90, 100), (200, 106), (320, 98), (320, 130), (0, 130)], P.green.greywood_light)
    # the new hall: fresh oak frame, back wall only half planked, open rafters
    back = c.layer("back-wall")
    plank_wall(back, 20, 50, 150, 72, P.earth.wood, plank=7, seam=darker(P.earth.wood, 0.8), rng=1)
    back.erase(132, 50, 40, 30)                                       # boards not yet up at the top
    back.erase(150, 80, 22, 20)
    shade = c.layer("roof-shadow")                                    # the boarded left pitch shades the wall
    shade.poly([(20, 50), (94, 50), (94, 66), (20, 92)], darker(P.earth.wood, 0.8))
    frame = c.layer("timber-frame")
    for fx in (18, 94, 170, 246, 300):
        frame.rect(fx, 34, 5, 90, P.earth.oak).rect(fx + 4, 34, 1, 90, darker(P.earth.oak))
    frame.rect(10, 46, 300, 5, P.earth.oak).rect(10, 50, 300, 1, darker(P.earth.oak))
    frame.rect(10, 86, 300, 3, P.earth.oak)
    for a, b in ((18, 94), (94, 170), (170, 246), (246, 300)):
        frame.line(a + 4, 86, b, 51, P.earth.oak)                        # braces
    for tx in (18, 170):                                                 # roof trusses
        frame.line(tx, 46, tx + 76, 14, P.earth.oak).line(tx + 1, 46, tx + 77, 14, P.earth.oak)
        frame.line(tx + 76, 14, tx + 152, 46, P.earth.oak).line(tx + 77, 14, tx + 153, 46, darker(P.earth.oak))
        frame.rect(tx + 76, 14, 2, 32, P.earth.oak)
    frame.outline(P.earth.brown)
    roof = c.layer("roof-boards")
    for i in range(7):                                                   # a few boards on the left pitch only
        y = 44 - i * 4
        roof.line(18 + i * 9, y, 18 + i * 9 + 10, y - 4, P.earth.wood)
        roof.line(18 + i * 9, y + 1, 18 + i * 9 + 10, y - 3, P.earth.wood)
    roof.outline(P.earth.brown)
    # scaffolding on the right (poles, planks, ladder)
    sc = c.layer("scaffolding")
    for sx in (232, 262, 292):
        sc.rect(sx, 18, 2, 112, P.earth.wood)
    for sy in (40, 72, 104):
        sc.rect(226, sy, 74, 3, P.earth.oak).rect(226, sy + 3, 74, 1, P.earth.brown)
        for sx in (232, 262, 292):
            sc.rect(sx - 1, sy - 2, 4, 2, P.earth.parchment)                  # rope lashings
    sc.line(234, 72, 262, 104, P.earth.wood).line(264, 40, 292, 72, P.earth.wood)
    sc.rect(208, 40, 2, 92, P.earth.wood).rect(218, 40, 2, 92, P.earth.wood)   # ladder
    for ly in range(44, 130, 7):
        sc.rect(208, ly, 12, 1, P.earth.wood)
    sc.outline(P.earth.brown)
    # floor of new boards and sawdust
    floor = c.layer("floor")
    floor.rect(0, 122, 320, 58, P.earth.oak)
    for y in range(126, 180, 7):
        floor.rect(0, y, 320, 1, darker(P.earth.oak, 0.86))
    floor.rect(0, 122, 320, 2, darker(P.earth.oak, 0.8))
    floor.poly([(0, 160), (120, 168), (320, 162), (320, 180), (0, 180)], darker(P.earth.oak, 0.86))
    props = c.layer("timber-pile")
    for i in range(4):
        props.rect(250, 146 - i * 4, 54 - i * 6, 4, P.earth.oak).rect(250, 149 - i * 4, 54 - i * 6, 1, P.earth.brown)
        props.rect(250 + 54 - i * 6 - 3, 146 - i * 4, 3, 4, P.earth.parchment)
    props.outline()
    dust = c.layer("sawdust")
    dust.rect(96, 164, 3, 1, P.earth.parchment).rect(120, 170, 4, 1, P.earth.parchment).rect(226, 158, 3, 1, P.earth.parchment)
    # the single mast with the three banners
    MX = 158
    pole(c, "mast", MX, 16, 122, P.earth.wood)
    c.layer("mast-crossbar").rect(MX - 30, 20, 62, 2, P.earth.wood).outline()
    banner(c, "banner-franiona", "franiona", MX - 29, 22, 18, 34)
    banner(c, "banner-hartmark", "hartmark", MX - 9, 22, 18, 34)
    banner(c, "banner-lowmere", "lowmere", MX + 11, 22, 18, 34)
    # chairs for every terrazone behind the long table
    ch = c.layer("chairs")
    order = ["hartmark", "franiona", "lowmere"] * 3
    for i, z in enumerate(order[:8]):
        cx = 52 + i * 28
        ch.rect(cx, 92, 14, 26, P.earth.wood)
        ch.rect(cx + 2, 95, 10, 12, ZONES[z][0]).rect(cx + 2, 95, 10, 1, ZONES[z][1])
        ch.rect(cx + 12, 92, 2, 26, P.earth.brown)
    ch.outline()
    t = c.layer("long-table")
    t.rect(36, 114, 248, 6, P.earth.oak).rect(36, 120, 248, 8, P.earth.wood).rect(36, 114, 248, 1, lighter(P.earth.oak))
    for lx in (42, 158, 274):
        t.rect(lx, 128, 5, 22, P.earth.wood).rect(lx + 4, 128, 1, 22, P.earth.brown)
    t.outline()
    chest(c, "common-chest", 140, 92, w=38, h=24, slots=(8, 8, 8))
    rn = c.layer("drizzle")
    rain(rn, 0, 0, 320, 122, mix(P.sky.winter, P.sky.winter_light, 0.6), gap=17, length=3, seed=4)
    # builders still at work
    c.place(actor("carpenter", 104, 112), 66, 176, prefix="carpenter", anchor="feet")
    c.place(actor("mason", 60, 100), 236, 174, prefix="mason", anchor="feet")
    # foreground: a sawhorse in the shade of the half-boarded roof
    fg = c.layer("sawhorse")
    fg.rect(270, 150, 50, 5, P.earth.brown).rect(270, 150, 50, 1, P.earth.wood)
    for lx, d in ((276, -1), (284, 1), (306, -1), (314, 1)):
        fg.line(lx, 155, lx + d * 6, 180, P.earth.rust)
    fg.outline()
    return c


# ================================================================ tp4-s1 ============================
DRAKE_TONE = mix(P.green.moss, P.earth.wood, 0.3)        # green-brown working drake


def hitched_wagon(c, zone, wagon, dsize, fx, fy):
    """Wagon mirrored to face left, its tiny espresso dragon replaced by a horse-sized drake in the shafts."""
    w = drop(wagon, ["dragon"]).flipped()
    ox, oy = feet_origin(w, fx, fy)
    bx0, by0, bx1, by1 = w.bbox()
    front = ox + min(q[0] for q in part_px(w, "wagon undercarriage"))   # tip of the wagon tongue
    d = actor("drake", *dsize, chibi=False)
    tint(d, ["torso", "neck", "face", "foreleg", "hind leg", "tail", "muzzle"], DRAKE_TONE)
    tint(d, ["back spike", "horn"], darker(DRAKE_TONE, 0.75))
    db = d.bbox()
    dx = front + 2 - (db[2] - db[0]) // 2                           # drake overlaps the tongue tip
    dox, doy = feet_origin(d, dx, fy)
    sh = c.layer(f"wagon-{zone}-shafts")
    sy = oy + by1 - (by1 - by0) * 2 // 5
    harness = part_px(d, "harness strap")
    hx = dox + max(q[0] for q in harness)
    hy = doy + sum(q[1] for q in harness) // len(harness)
    sh.line(hx, hy, front + 3, sy, P.earth.brown).line(hx, hy + 1, front + 3, sy + 1, P.earth.rust)
    c.place(w, fx, fy, prefix=f"wagon-{zone}", anchor="feet")
    c.place(d, dx, fy, prefix=f"drake-{zone}", anchor="feet")

def tp4_s1():
    c = Canvas(320, 180)
    grey_sky(c, 96)
    far = c.layer("mountains-far")
    far.poly([(0, 70), (40, 52), (78, 66), (130, 44), (176, 64), (220, 50), (270, 62), (320, 48), (320, 96), (0, 96)],
             P.sky.mountain_far)
    far.poly([(130, 44), (138, 50), (126, 52)], P.sky.winter_light)
    land = c.layer("fields-far")
    land.poly([(0, 84), (90, 78), (200, 86), (320, 76), (320, 112), (0, 112)], mix(P.green.field, P.stone.mid, 0.4))
    for i, y in enumerate(range(86, 112, 5)):
        land.rect(0, y, 320, 1, mix(P.terrazone.franiona, P.stone.mid, 0.45) if i % 2 else mix(P.green.leaf, P.stone.mid, 0.35))
    near = c.layer("hills-near")
    near.poly([(0, 104), (70, 96), (160, 104), (240, 94), (320, 102), (320, 180), (0, 180)], P.green.forest)
    near.poly([(0, 120), (110, 112), (230, 118), (320, 110), (320, 180), (0, 180)], P.green.moss)
    # the high road: from the post (right, foreground) away to the far left
    road = c.layer("high-road")
    road.poly([(0, 100), (12, 99), (110, 120), (240, 146), (320, 152), (320, 180), (150, 180), (0, 108)], P.earth.wood)
    road.poly([(0, 103), (100, 124), (200, 150), (320, 168), (320, 172), (186, 160), (0, 106)], darker(P.earth.wood, 0.86))
    for x, y in ((40, 110), (88, 120), (150, 138), (210, 156), (262, 166)):
        road.rect(x, y, 4, 1, P.earth.oak)                                # ruts catching light
    # wagons turned back: mirrored so the drakes lead left, away from the post, down the road out of frame
    wl = tint(actor("wagon_gold", 38, 26, chibi=False, name="wagon_lowmere"), ["canvas cover", "cover hem"],
              P.terrazone.lowmere)
    hitched_wagon(c, "lowmere", wl, (30, 20), 46, 108)
    hitched_wagon(c, "franiona", actor("wagon_gold", 50, 34, chibi=False), (40, 27), 92, 124)
    # border post: guardhouse with a Hartmark banner
    gh = c.layer("guardhouse")
    gh.rect(244, 78, 66, 66, P.earth.brown)
    plank_wall(gh, 244, 78, 66, 66, P.terrazone.hartmark, plank=6, seam=darker(P.terrazone.hartmark, 0.72), rng=2)
    gh.rect(244, 78, 4, 66, P.earth.rust).rect(306, 78, 4, 66, P.earth.rust)
    gh.rect(286, 104, 14, 40, P.earth.darkest).rect(288, 106, 10, 38, P.earth.dark)   # door
    gh.shade().outline()
    rf = c.layer("guardhouse-roof")
    rf.poly([(236, 80), (276, 54), (318, 80)], P.earth.darkest)
    rf.poly([(240, 78), (276, 57), (314, 78)], P.stone.dark)
    for k in range(60, 79, 5):
        rf.line(276 - (k - 57) * 36 // 21, k, 276 + (k - 57) * 38 // 21, k, P.stone.black)
    rf.outline()
    pole(c, "banner-pole", 276, 22, 56, P.earth.wood)
    banner(c, "banner-hartmark", "hartmark", 278, 26, 22, 30, wet=True)
    # the map on the post: Feuria with a piece cut out (plain shapes)
    bd = c.layer("map-board")
    bd.rect(249, 88, 34, 26, P.earth.parchment).rect(249, 88, 34, 1, P.earth.parchment_light)
    bd.rect(264, 114, 4, 30, P.earth.wood)
    bd.outline(P.earth.darkest)
    mp = c.layer("map-feuria")
    shape = [(253, 97), (259, 92), (270, 92), (279, 97), (279, 106), (270, 111), (257, 111), (252, 105)]
    mp.poly(shape, P.green.leaf)
    mp.erase(252, 92, 11, 9)                                           # Hartmark's piece (north-west), cut out
    mp.outline(P.earth.darkest)
    cut = c.layer("map-cut-line")                                      # where the piece used to be
    for (a_, b_) in ((253, 97), (255, 95), (257, 94), (259, 92), (261, 92)):
        cut.dot(a_, b_, P.terrazone.hartmark)
    # barrier: pivot post by the guardhouse, arm raised and being pulled down by rope across the road
    PVX, PVY, TX, TY = 236, 112, 92, 40
    arm_y = lambda x: PVY + (x - PVX) * (PVY - TY) // (PVX - TX)
    bar = c.layer("barrier-post")
    bar.rect(PVX - 3, PVY - 2, 7, 46, P.earth.wood).rect(PVX + 2, PVY - 2, 2, 46, P.earth.brown)
    bar.rect(PVX - 5, PVY - 4, 11, 5, P.stone.dark)
    bar.outline()
    arm = c.layer("barrier-arm")
    for x in range(TX, PVX + 1):
        y = arm_y(x)
        arm.rect(x, y - 1, 1, 3, P.terrazone.hartmark if ((PVX - x) // 12) % 2 else P.earth.parchment)
    arm.rect(PVX + 2, PVY - 3, 10, 9, P.stone.dark).rect(PVX + 2, PVY - 3, 10, 1, P.stone.mid)   # counterweight
    arm.outline()
    # the Hartmark guard pulling it down
    guard = big_eye(actor("guard", 66, 104))
    rope_px = part_px(guard, "rope")
    drop(guard, ["rope"])
    GX, GY = 146, 170
    ox, oy = feet_origin(guard, GX, GY)
    rx = ox + sorted(q[0] for q in rope_px)[len(rope_px) // 2]
    hand = part_px(guard, "hand")
    rope = c.layer("rope")
    rope.rect(rx, arm_y(rx) + 1, 1, oy + max(q[1] for q in hand) + 6 - arm_y(rx), P.earth.tan)
    c.place(guard, GX, GY, prefix="guard", anchor="feet")
    # fence stub and a milestone in front
    fg = c.layer("foreground-stones")
    fg.ellipse(28, 168, 14, 7, P.stone.mid).ellipse(26, 166, 10, 4, P.stone.light)
    fg.ellipse(300, 176, 18, 6, P.stone.dark)
    fg.shade().outline()
    grass = c.layer("foreground-grass")
    for gx in range(0, 320, 9):
        if 130 < gx < 300:
            continue
        grass.line(gx, 180, gx + 2, 172 - gx % 5, P.green.leaf)
    rn = c.layer("drizzle")
    rain(rn, 0, 0, 320, 110, mix(P.sky.winter, P.sky.winter_light, 0.6), gap=17, length=3, seed=4)
    return c


# ================================================================ tp4-s2 ============================
def tp4_s2():
    c = Canvas(320, 180)
    # warm sandstone hall in daylight (same weight as bold / s1: none of the three may read as the gloomy one)
    STONE = mix(P.stone.light, P.earth.tan, 0.4)
    STONE2 = mix(P.stone.pale, P.earth.tan, 0.5)
    MORTAR = mix(P.stone.light, P.earth.wood, 0.45)
    wall = c.layer("wall")
    wall.rect(0, 0, 320, 132, MORTAR)
    for y in range(0, 132, 10):                                        # stone courses
        off = 0 if (y // 10) % 2 else 11
        for x in range(-11 + off, 320, 22):
            wall.rect(x, y, 21, 9, STONE if (x * 7 + y) % 5 else STONE2)
            wall.rect(x, y + 8, 21, 1, darker(STONE, 0.9))
    wall.rect(0, 0, 320, 14, P.earth.rust)
    WX, WY, WW, WH = 30, 26, 56, 50
    win = c.layer("window")
    win.rect(WX, WY, WW, WH, P.sky.winter).rect(WX, WY, WW, 7, P.sky.winter_light)
    win.rect(WX + WW // 2 - 1, WY, 2, WH, P.earth.brown).rect(WX, WY + WH // 2, WW, 2, P.earth.brown)
    win.rect(WX - 3, WY + WH, WW + 6, 3, P.stone.chalk)                 # sill
    win.frame(WX - 2, WY - 2, WW + 4, WH + 2, P.earth.wood).outline()
    rn = c.layer("window-rain")
    rain(rn, WX, WY, WW, WH, P.sky.winter_light, gap=8, length=3, seed=2)
    light = c.layer("window-light")                                   # daylight falling on the wall below
    light.poly([(WX, WY + WH + 3), (WX + WW, WY + WH + 3), (WX + WW + 26, 132), (WX + 18, 132)],
               mix(STONE2, P.sky.winter_light, 0.5))
    beam = c.layer("beams")
    beam.rect(0, 14, 320, 5, P.earth.wood).rect(0, 14, 320, 1, P.earth.oak).rect(0, 18, 320, 1, P.earth.brown)
    for bx in (6, 306):
        beam.rect(bx, 19, 7, 113, P.earth.wood).rect(bx + 5, 19, 2, 113, P.earth.brown)
    floor = c.layer("floor")
    FL = mix(P.earth.oak, P.stone.light, 0.35)
    floor.rect(0, 132, 320, 48, FL)
    for y in range(132, 180, 8):
        off = 0 if (y // 8) % 2 else 14
        for x in range(-14 + off, 320, 28):
            floor.rect(x, y, 1, 8, darker(FL, 0.82))
        floor.rect(0, y, 320, 1, darker(FL, 0.82))
    floor.rect(0, 132, 320, 2, darker(FL, 0.7))
    floor.poly([(WX + 18, 134), (WX + WW + 26, 134), (WX + WW + 76, 180), (WX + 40, 180)], mix(FL, P.sky.winter_light, 0.4))
    # three banners: Hartmark's flies higher than the other two
    for x, z, top in ((116, "franiona", 40), (158, "hartmark", 22), (200, "lowmere", 40)):
        pole(c, f"pole-{z}", x, top - 4, 132, P.earth.wood)
        c.layer(f"crossbar-{z}").rect(x - 11, top - 2, 24, 2, P.earth.wood).outline()
        banner(c, f"banner-{z}", z, x - 10, top, 22, 38)
    stand = c.layer("pole-stands")
    for x in (116, 158, 200):
        stand.rect(x - 5, 128, 12, 5, P.earth.brown).rect(x - 5, 128, 12, 1, P.earth.wood)
    stand.outline()
    # the common chest, three slots, Hartmark's visibly smaller
    plinth = c.layer("chest-plinth")
    plinth.rect(116, 152, 88, 8, P.stone.mid).rect(116, 152, 88, 1, P.stone.light).rect(116, 159, 88, 1, P.stone.dark)
    plinth.outline()
    chest(c, "common-chest", 120, 110, w=80, h=42, slots=(18, 5, 18))
    # delegates looking at each other across the chest
    c.place(actor("delegate_fr2", 72, 108), 70, 172, prefix="delegate-franiona", anchor="feet")
    c.place(actor("delegate_lw3", 72, 108).flipped(), 254, 172, prefix="delegate-lowmere", anchor="feet")
    return c


SCENES = {"tp4-scene": tp4_scene, "tp4-bold": tp4_bold, "tp4-s1": tp4_s1, "tp4-s2": tp4_s2}

if __name__ == "__main__":
    for name in (sys.argv[1:] or SCENES):
        p = SCENES[name]().save(OUT / f"{name}.svg")
        print(p, f"{Path(p).stat().st_size / 1024:.0f} KB")
