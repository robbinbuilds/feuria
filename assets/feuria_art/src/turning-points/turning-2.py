#!/usr/bin/env python3
"""tp2-scene / tp2-bold / tp2-s1 / tp2-s2: scene cards 320x180 (brief list G, year 2, stand-in).

Year 2, "ember for twenty years". The stores are thin and Qinara offers to supply all of Feuria.
  tp2-scene  a cold council room: thin ember pile, a very long scroll with Qinara's seal,
             Qinara's banker holding out a pen, a Feurian elder with folded arms
  tp2-bold   build Feuria's own power: windmill ridge, water wheel, drill tower, one leyline
             through three terrazone markers
  tp2-s1     sign with Qinara: warm lit houses, Qinara ember ships in the harbour, a big valve
             on the quay with Qinara's seal on its handle
  tp2-s2     ration ember and wait: one lit window per house, people in coats indoors, a notice
             board with a drawn half-measure of ember
The three choice cards share one winter-dusk sky, one snow ground and one foreground figure each,
so none reads as the hero option.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/turning-points/turning-2.py
Figures and props are espresso drawings in feuria_art/work/turning-points/turning-2/esp/*.svg
(see esp_jobs.sh there), turned into pixel sprites with tools/pixel_scene.py --fit contain
(--chibi for figures). Settings are drawn in code with pixl, back to front, one layer per thing.
"""
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix, rgb  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "turning-points" / "turning-2"
ESP, PX = WORK / "esp", WORK / "px"
OUT = ROOT / "feuria_art" / "out" / "turning-points"
PX.mkdir(parents=True, exist_ok=True)
INK = P.ink.outline


# ---------------------------------------------------------------------------------------- helpers
def actor(name, size, flip=False, chibi=True):
    """espresso raw SVG -> pixel sprite (cached in work/px)."""
    src, dst = ESP / f"{name}.svg", PX / f"{name}-{size}.svg"
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        cmd = [PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst),
               "--size", size, "--fit", "contain", "--name", name]
        if chibi:
            cmd.append("--chibi")
        subprocess.run(cmd, check=True)
    s = sprite(dst)
    return s.flipped() if flip else s


def place_bbox(spr, x, y):
    """Canvas box (x0, y0, x1, y1) a sprite gets when placed with anchor='feet' at (x, y)."""
    bx0, by0, bx1, by1 = spr.bbox()
    ox, oy = x - (bx0 + bx1) // 2, y - by1
    return bx0 + ox, by0 + oy, bx1 + ox, by1 + oy


def part_box(spr, x, y, words):
    """Canvas box of the parts whose name contains any of `words` (sprite placed by feet)."""
    bx0, by0, bx1, by1 = spr.bbox()
    ox, oy = x - (bx0 + bx1) // 2, y - by1
    pts = [p for k, v in spr.parts.items() if any(w in k for w in words) for p in v]
    if not pts:
        return None
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs) + ox, min(ys) + oy, max(xs) + 1 + ox, max(ys) + 1 + oy


def recolor_parts(spr, words, tones):
    """Repaint parts whose name contains any of `words`: their tones, light to dark -> `tones`."""
    for k, pix in spr.parts.items():
        if not any(w in k for w in words):
            continue
        old = sorted(set(pix.values()), key=lambda h: sum(rgb(h)), reverse=True)
        m = {t: tones[min(i, len(tones) - 1)] for i, t in enumerate(old)}
        spr.parts[k] = {p: m[c] for p, c in pix.items()}
    return spr


def tint(spr, toward, t):
    """Mix every pixel of a sprite toward a colour (distance / dusk haze)."""
    for k, pix in spr.parts.items():
        spr.parts[k] = {p: (c if c == INK else mix(c, toward, t)) for p, c in pix.items()}
    return spr


def qinara_seal(layer, cx, cy, r=3, disc=None):
    """Qinara's emblem: an ivory gear-sun (circle with 8 teeth) on a vermilion disc."""
    disc = disc or P.qinara.main
    layer.ellipse(cx, cy, r + 2, r + 2, disc)
    layer.ellipse(cx, cy, r - 0.6, r - 0.6, P.qinara.ivory)
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0), (-1, -1), (1, -1), (-1, 1), (1, 1)):
        k = r if dx == 0 or dy == 0 else r * 0.75
        layer.dot(int(cx + dx * k), int(cy + dy * k), P.qinara.ivory)
    layer.dot(int(cx), int(cy), P.qinara.main)
    return layer


N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
N8 = N4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))


def _dark(h):
    return sum(rgb(h)) < 150


def owner_map(spr):
    return {p: k for k, pix in spr.parts.items() for p in pix}


def fill_holes(spr, holes):
    """Repaint pixels from their non-dark neighbours (most common colour wins), outside-in."""
    holes = set(holes)
    own = owner_map(spr)
    for _ in range(40):
        if not holes:
            break
        done = []
        for p in holes:
            cand = {}
            for dx, dy in N8:
                q = (p[0] + dx, p[1] + dy)
                if q in own and q not in holes and own[q] != "outline":
                    col = spr.parts[own[q]][q]
                    if not _dark(col):
                        cand[(own[q], col)] = cand.get((own[q], col), 0) + 1
            if cand:
                (k, col), _n = max(cand.items(), key=lambda kv: kv[1])
                spr.parts[k][p] = col
                own[p] = k
                done.append(p)
        if not done:
            break
        holes -= set(done)
    return spr


def drop_parts(spr, words, fill=True):
    """Remove parts (name contains any of `words`); refill the holes left inside the silhouette."""
    gone = set()
    for k in [k for k in spr.parts if any(w in k for w in words)]:
        gone |= set(spr.parts.pop(k))
    rest = set(owner_map(spr))
    if fill:   # a removed pixel is inside the figure when the figure surrounds it on both sides
        inside = {p for p in gone if (any((p[0] - d, p[1]) in rest for d in range(1, 8)) and
                                      any((p[0] + d, p[1]) in rest for d in range(1, 8)) and
                                      any((p[0], p[1] - d) in rest for d in range(1, 8)) and
                                      any((p[0], p[1] + d) in rest for d in range(1, 8)))}
        for p in inside:
            spr.parts.setdefault("outline", {}).pop(p, None)
        fill_holes(spr, inside)
    return spr


def prune_outline(spr):
    """Drop outline pixels that no longer touch any coloured part (left over from removed parts)."""
    own = owner_map(spr)
    ol = spr.parts.get("outline", {})
    for p in list(ol):
        if not any(own.get((p[0] + dx, p[1] + dy), "outline") != "outline" for dx, dy in N8):
            del ol[p]
    return spr


def clean_specks(spr, y_from=0, max_size=3, skip=("eye", "face", "hair", "cheek", "nose")):
    """pixel_scene outline noise: small clusters of near-black pixels inside the silhouette
    (not on its edge) get the colour of the cloth around them."""
    own = owner_map(spr)
    cand = {p for p, k in own.items() if p[1] >= y_from and not any(s in k for s in skip)
            and _dark(spr.parts[k][p]) and all((p[0] + dx, p[1] + dy) in own for dx, dy in N8)}
    seen, holes = set(), set()
    for p in cand:
        if p in seen:
            continue
        comp, stack = [], [p]
        seen.add(p)
        while stack:
            q = stack.pop()
            comp.append(q)
            for dx, dy in N8:
                r = (q[0] + dx, q[1] + dy)
                if r in cand and r not in seen:
                    seen.add(r); stack.append(r)
        if len(comp) <= max_size:
            holes |= set(comp)
    for p in holes:
        del spr.parts[own[p]][p]
    fill_holes(spr, holes)
    return spr, len(holes)


def crate_stack(layer, x0, x1, base, cs, rows, seed, stamp=False, haze=None, t=0.0):
    """Clear stacked cargo boxes: dark outline, wood fill, a lid line, a lit top-left edge.
    `base` is the deck row the bottom boxes stand on; boxes are cs wide, cs-1 high (outline incl.)."""
    rnd = random.Random(seed)
    woods = (P.earth.oak, P.earth.wood, mix(P.earth.oak, P.earth.tan, .5))
    edge = P.earth.darkest
    hz = (lambda col: mix(col, haze, t)) if haze else (lambda col: col)
    ch = cs - 1 if cs > 4 else cs
    for r in range(rows):
        off = (cs // 2) * r
        n = (x1 - x0 - off) // (cs - 1) - r
        y = base - (r + 1) * (ch - 1) - 1
        for i in range(max(0, n)):
            if r and rnd.random() < .25:
                continue
            x = x0 + off + i * (cs - 1)
            fill = rnd.choice(woods)
            layer.rect(x, y, cs, ch, hz(edge))
            layer.rect(x + 1, y + 1, cs - 2, ch - 2, hz(fill))
            if cs >= 6:
                layer.rect(x + 1, y + 1, cs - 2, 1, hz(lighter(fill)))        # lit top
                layer.rect(x + 1, y + 3, cs - 2, 1, hz(darker(fill, .72)))    # lid line
                layer.rect(x + cs - 2, y + 4, 1, ch - 5, hz(darker(fill, .85)))  # shaded right side
                if stamp and rnd.random() < .45:
                    layer.rect(x + cs // 2 - 1, y + ch - 2, 2, 1, hz(P.qinara.main))
            elif cs >= 4:
                layer.dot(x + 1, y + 1, hz(lighter(fill)))
    return layer


def snowfall(c, name, seed, n, box=(0, 0, 320, 180), col=None):
    rnd = random.Random(seed)
    s = c.layer(name)
    x0, y0, x1, y1 = box
    for _ in range(n):
        s.dot(rnd.randrange(x0, x1), rnd.randrange(y0, y1), col or P.season.snow)
    return s


# shared winter-dusk sky and snow for the three choice cards
SKY_BANDS = [(0, mix(P.sky.night, P.sky.dusk, .35)), (16, mix(P.sky.night, P.sky.dusk, .6)),
             (30, P.sky.dusk), (44, mix(P.sky.dusk, P.sky.autumn_rose, .35)),
             (56, mix(P.sky.dusk, P.sky.autumn_rose, .65)), (66, mix(P.sky.autumn_rose, P.sky.autumn_amber, .3))]
SNOW, SNOW_SH = mix(P.season.snow_shade, P.sky.dusk, .12), mix(P.season.snow_shade, P.sky.dusk, .38)
HAZE = mix(P.sky.dusk, P.sky.autumn_rose, .5)
FIG = "48x76"                                              # one size for the three choice figures


def dusk_sky(c, horizon):
    sky = c.layer("sky")
    for i, (y, col) in enumerate(SKY_BANDS):
        y1 = SKY_BANDS[i + 1][0] if i + 1 < len(SKY_BANDS) else horizon
        sky.rect(0, y, 320, max(0, y1 - y), col)
        if i + 1 < len(SKY_BANDS):                         # one row of dither between bands
            sky.dither(0, y1 - 2, 320, 2, SKY_BANDS[i + 1][1], .5)
    clouds = c.layer("clouds")
    for cx, cy, w in ((40, 22, 60), (150, 12, 80), (250, 30, 70), (300, 14, 40)):
        clouds.ellipse(cx, cy, w / 2, 3, mix(P.sky.dusk, P.stone.dark, .35))
        clouds.ellipse(cx + 6, cy - 2, w / 3, 3, mix(P.sky.dusk, P.stone.dark, .35))
        clouds.rect(int(cx - w / 2) + 3, int(cy + 2), int(w) - 6, 1, mix(P.sky.dusk, P.sky.autumn_rose, .5))
    stars = c.layer("stars")
    rnd = random.Random(7)
    for _ in range(14):
        stars.dot(rnd.randrange(0, 320), rnd.randrange(0, 12), P.sky.winter_light)
    return sky


def far_hills(c, horizon, seed=3):
    hills = c.layer("far-hills")
    rnd = random.Random(seed)
    pts, x, y = [(0, horizon)], 0, horizon - 10
    while x < 320:
        pts.append((x, y))
        x += rnd.randint(18, 34); y = max(horizon - 26, min(horizon - 4, y + rnd.randint(-8, 8)))
    pts += [(320, y), (320, horizon)]
    hills.poly(pts, mix(P.sky.mountain_far_dark, P.sky.dusk, .45))
    hills.rect(0, horizon - 1, 320, 1, mix(P.sky.mountain_far_dark, P.sky.dusk, .45))
    return hills


def snow_roof_house(layer_wall, layer_roof, x, y, w, h, wall, roof_h=10):
    """Front-facing house: timber wall + snowy pitched roof (snow on top, dark eave below)."""
    layer_wall.rect(x, y, w, h, wall)
    for xx in range(x + 3, x + w - 1, 6):                   # vertical boards
        layer_wall.rect(xx, y, 1, h, darker(wall, .86))
    layer_roof.poly([(x - 3, y + 1), (x + w // 2, y - roof_h), (x + w + 3, y + 1)], SNOW)
    layer_roof.rect(x - 3, y, w + 6, 2, darker(P.earth.dark, .9))
    for xx in range(x - 2, x + w + 3, 5):                   # icicles
        layer_roof.dot(xx, y + 2, P.sky.winter_light)


def warm_window(layer, x, y, w=6, h=7, lit=True, who=None):
    """Window with frame; lit = warm orb light (optionally a figure in a coat inside)."""
    layer.rect(x - 1, y - 1, w + 2, h + 2, P.earth.dark)
    if lit:
        layer.rect(x, y, w, h, P.warm.orb)
        layer.rect(x, y + h - 2, w, 2, P.warm.orb_deep)
        layer.dot(x, y, P.warm.orb_glow)
        if who:                                              # head + coat shoulders, backlit
            sx = x + w // 2 - 1 + (1 if who == "r" else -1 if who == "l" else 0)
            sil = P.earth.darkest
            layer.rect(sx, y + 2, 3, 3, sil)
            layer.rect(sx - 1, y + 1, 5, 1, sil)                                   # cap brim
            layer.rect(sx - 2, y + 5, 7, h - 5, sil)                               # coat shoulders
            layer.dot(sx + (2 if who == "r" else 0), y + 3, P.skin.tan)            # lit cheek
    else:
        layer.rect(x, y, w, h, mix(P.stone.black, P.sky.dusk, .3))
        layer.dot(x + w - 2, y + 1, mix(P.sky.dusk, P.sky.autumn_rose, .4))      # reflected sky
    layer.rect(x + w // 2, y, 1, h, P.earth.dark)
    layer.rect(x, y + h // 2, w, 1, P.earth.dark)


def smoke(layer, x, y, n, col):
    for i in range(n):
        layer.ellipse(x + i * 2 + (i % 2), y - i * 4, 1.6 + i * .35, 1.4 + i * .2, col)


# ============================================================================== tp2-scene
def tp2_scene():
    """A cold council room at the start of a hard winter."""
    elder = actor("councillor", "60x96")                    # Feurian elder, faces right
    clean_specks(elder, y_from=27, max_size=4)              # outline noise in the fur collar and coat
    banker = actor("banker", "60x96", flip=True)            # Qinara's banker, faces left
    # his own upright brush and hand go; the arm reaching over the table is drawn below
    gone = [p for k, v in banker.parts.items() if "brush" in k or "hand" in k for p in v]
    gx0, gy0 = min(x for x, _ in gone) - 3, min(y for _, y in gone) - 2
    gx1, gy1 = max(x for x, _ in gone) + 4, max(y for _, y in gone) + 12
    drop_parts(banker, ("brush", "hand"))
    prune_outline(banker)
    # where the old hand and brush were, the robe front becomes plain cloth again (the new sleeve
    # drapes over it); the belt and the silhouette edge stay
    own = owner_map(banker)
    robe = banker.parts.setdefault("robe", {})
    for (x, y), k in list(own.items()):
        if gx0 <= x < gx1 and gy0 <= y < gy1 and "belt" not in k and \
                all((x + dx, y + dy) in own for dx, dy in N8):
            del banker.parts[k][(x, y)]
            robe[(x, y)] = P.qinara.dark if x < gx0 + 5 else P.crisis.red
    clean_specks(banker, y_from=36, max_size=4)
    c = Canvas(320, 180)
    FL = 128                                                # wall/floor line
    cold = mix(P.stone.dark, P.sky.winter, .16)

    wall = c.layer("back-wall")
    wall.rect(0, 0, 320, FL, darker(P.stone.dark, .9))
    for y in range(0, FL, 10):                               # stone courses
        off = 0 if (y // 10) % 2 else 12
        for x in range(-12 + off, 320, 24):
            wall.rect(x + 1, y + 1, 22, 8, cold)
    wall.shade()
    beams = c.layer("ceiling-beams")
    beams.rect(0, 0, 320, 6, P.earth.dark)
    for x in range(10, 320, 52):
        beams.rect(x, 0, 8, 9, P.earth.leather)
    beams.shade()
    wains = c.layer("wainscot")                              # timber panelling along the floor
    wains.rect(0, FL - 22, 320, 22, darker(P.earth.leather, .9))
    for x in range(0, 320, 20):
        wains.frame(x + 2, FL - 19, 16, 16, P.earth.dark)
    wains.rect(0, FL - 23, 320, 2, P.earth.wood)
    wains.shade()

    # two tall windows: cold dusk light, snow outside, frost in the corners
    win = c.layer("windows")
    frost = c.layer("window-frost")
    for wx in (34, 236):
        W, H, Y = 42, 66, 24
        win.rect(wx - 3, Y - 3, W + 6, H + 6, P.stone.mid)
        win.rect(wx, Y, W, H, P.sky.winter)
        win.rect(wx, Y + H - 18, W, 18, mix(P.sky.winter, P.stone.pale, .5))
        win.poly([(wx, Y + H - 14), (wx + 14, Y + H - 22), (wx + 26, Y + H - 16), (wx + W, Y + H - 24),
                  (wx + W, Y + H), (wx, Y + H)], P.season.snow_shade)          # snowy roofs outside
        win.rect(wx + 30, Y + H - 34, 4, 10, P.stone.pale)                     # a far chimney, no smoke
        win.rect(wx + W // 2 - 1, Y, 2, H, P.earth.dark)                       # mullions
        for yy in range(Y + 16, Y + H, 16):
            win.rect(wx, yy, W, 1, P.earth.dark)
        win.rect(wx - 4, Y + H + 3, W + 8, 3, P.stone.light)                   # sill
        for k in range(10):                                                    # frost ferns
            frost.dot(wx + k % 5, Y + H - 1 - k // 2 - (k % 3), P.season.snow)
            frost.dot(wx + W - 1 - k % 5, Y + k // 2 + (k % 3), P.season.snow)
        frost.dot(wx + 1, Y + 1, P.season.snow).dot(wx + 2, Y + 1, P.season.snow)
    snowfall(c, "snow-outside", 11, 26, (34, 24, 76, 90), P.season.snow).keep_only(34, 24, 42, 66)
    s2 = c.layer("snow-outside")
    rnd = random.Random(12)
    for _ in range(26):
        s2.dot(rnd.randrange(236, 278), rnd.randrange(24, 76), P.season.snow)

    # Feuria's three banners on one mast, hanging limp between the windows
    ban = c.layer("feuria-banners")
    ban.rect(160, 16, 2, 72, P.earth.wood)
    ban.rect(146, 18, 30, 2, P.earth.oak)
    for i, col in enumerate((P.terrazone.hartmark, P.terrazone.franiona, P.terrazone.lowmere)):
        bx = 135 + i * 18
        ban.rect(bx, 22, 14, 30, col)
        ban.poly([(bx, 52), (bx + 7, 47), (bx + 14, 52)], darker(wall.px.get((bx, 50), cold), 1))
        ban.rect(bx, 22, 14, 2, darker(col, .8))
    ban.erase(0, 0, 320, 0)
    ban.shade().outline()
    # cut the swallowtails back out (fill them with the wall again)
    for i in range(3):
        bx = 135 + i * 18
        for x in range(bx, bx + 14):
            for y in range(47, 54):
                if y > 52 - (7 - abs(x - bx - 7)) * 5 / 7 and (x, y) in ban.px:
                    del ban.px[(x, y)]

    # a cold hearth in the wall on the right: grey ash, two last embers
    hearth = c.layer("cold-hearth")
    hearth.rect(286, 70, 34, FL - 70, P.stone.mid)
    hearth.rect(292, 84, 28, FL - 84, P.stone.black)
    hearth.rect(284, 66, 36, 5, P.stone.light)
    hearth.shade().outline()
    ash = c.layer("hearth-ash")
    ash.ellipse(305, FL - 3, 11, 3, P.stone.pale)
    ash.dither(296, FL - 5, 20, 3, P.stone.light, .5)
    ash.dot(302, FL - 4, P.warm.ember).dot(307, FL - 3, P.warm.ember_hot)

    # floor: dark planks in slight perspective
    floor = c.layer("floor")
    floor.rect(0, FL, 320, 180 - FL, P.earth.dark)
    for y in (FL + 4, FL + 10, FL + 18, FL + 29, FL + 43):
        floor.rect(0, y, 320, 1, darker(P.earth.dark, .78))
    rnd = random.Random(5)
    for y0, y1 in zip((FL, FL + 4, FL + 10, FL + 18, FL + 29, FL + 43), (FL + 4, FL + 10, FL + 18, FL + 29, FL + 43, 180)):
        for _ in range(4):
            x = rnd.randrange(0, 320)
            floor.rect(x, y0 + 1, 1, y1 - y0 - 1, darker(P.earth.dark, .82))
    lightpool = c.layer("window-light")                     # a cold strip of light on the planks
    for wx in (34, 236):
        lightpool.rect(wx + 6, FL + 1, 30, 1, mix(P.earth.dark, P.sky.winter, .25))
        lightpool.rect(wx + 10, FL + 5, 34, 1, mix(P.earth.dark, P.sky.winter, .18))
    lightpool.keep_only(0, FL, 320, 52)

    # empty high-backed council chairs behind the table
    chairs = c.layer("council-chairs")
    for x in (128, 150, 172):
        chairs.rect(x, 84, 16, 34, P.earth.leather)
        chairs.rect(x + 2, 87, 12, 22, P.terrazone.hartmark if x == 150 else darker(P.earth.leather, .85))
        chairs.rect(x, 82, 16, 3, P.earth.wood)
    chairs.shade().outline()

    # the figures stand behind the table: the elder on the left, Qinara's banker on the right
    EX, BX, FY = 96, 226, 142
    c.place(elder, EX, FY, prefix="elder", anchor="feet")
    c.place(banker, BX, FY, prefix="banker", anchor="feet")
    breath = c.layer("elder-breath")
    hb = part_box(elder, EX, FY, ("face", "head")) or place_bbox(elder, EX, FY)
    for i, (dx, dy) in enumerate(((2, 0), (5, -1), (8, -1), (7, -3))):
        breath.dot(hb[2] + dx, hb[1] + (hb[3] - hb[1]) * 2 // 3 + dy, P.season.snow)

    # the long table
    TX0, TX1, TT = 58, 262, 116
    table = c.layer("table")
    table.rect(TX0 + 2, TT + 17, TX1 - TX0 - 4, 160 - TT - 17, darker(P.earth.dark, .7))     # dark under the table
    table.poly([(TX0 + 6, TT), (TX1 - 6, TT), (TX1, TT + 10), (TX0, TT + 10)], P.earth.oak)
    table.rect(TX0, TT + 10, TX1 - TX0, 7, P.earth.wood)
    for x in (TX0 + 4, TX1 - 10):
        table.rect(x, TT + 17, 6, 160 - TT - 17, P.earth.wood)
    table.rect(TX0 + 6, TT + 17, TX1 - TX0 - 12, 3, darker(P.earth.wood, .8))
    for x in range(TX0 + 14, TX1 - 8, 22):                    # grain on the top
        table.rect(x, TT + 3, 10, 1, darker(P.earth.oak, .88))
    table.shade().outline()
    tshadow = c.layer("table-shadow")
    tshadow.rect(TX0 + 2, 160, TX1 - TX0, 3, darker(P.earth.dark, .75))

    # a thin pile of ember in an iron dish, nearly bare
    dish = c.layer("ember-dish")
    dish.ellipse(128, TT + 5, 11, 3, P.stone.dark)
    dish.rect(118, TT + 5, 21, 2, P.stone.black)
    dish.outline()
    ember = c.layer("ember-pile")
    for x, y, col in ((122, TT + 3, P.warm.russet), (125, TT + 2, P.warm.ember), (128, TT + 3, P.warm.ember_hot),
                      (131, TT + 2, P.warm.ember), (134, TT + 3, P.warm.russet)):
        ember.rect(x, y, 2, 2, col)
    ember.dot(128, TT + 3, P.ambio.flame_core).dot(126, TT + 2, P.warm.ember_hot)

    # the very long scroll: rolled end on the table, unrolled across it, down the front edge and
    # along the floor, with lines of writing (no letters) and Qinara's seal at the bottom
    scroll = c.layer("scroll")
    PARCH, PSH = P.earth.parchment_light, P.earth.parchment
    scroll.poly([(160, TT + 2), (204, TT + 2), (208, TT + 10), (156, TT + 10)], PARCH)          # on the top
    scroll.rect(156, TT + 10, 52, 7, PSH)                                                      # over the edge
    scroll.poly([(158, TT + 17), (206, TT + 17), (212, 160), (152, 160)], PARCH)               # hanging down
    scroll.poly([(152, 160), (212, 160), (226, 168), (204, 176), (150, 176), (138, 168)], PARCH)  # pooled on the floor
    scroll.poly([(138, 168), (150, 176), (204, 176), (226, 168), (228, 171), (206, 179), (148, 179), (136, 171)], PSH)
    for y in range(TT + 4, TT + 9, 2):                                                         # writing rows
        for x in range(162, 202, 4):
            scroll.rect(x, y, 2 + (x // 4) % 2, 1, P.earth.brown)
    for y in range(TT + 20, 158, 3):
        for x in range(160, 204, 4):
            if (x * 7 + y) % 11:
                scroll.rect(x, y, 2 + (x // 4 + y) % 2, 1, mix(P.earth.brown, PARCH, .25))
    for y in range(163, 175, 3):
        for x in range(150 + (175 - y), 212 - (175 - y) // 2, 4):
            if (x * 5 + y) % 7:
                scroll.rect(x, y, 2, 1, mix(P.earth.brown, PARCH, .35))
    roll = c.layer("scroll-roll")
    roll.rect(198, TT - 1, 16, 6, P.earth.parchment)
    roll.ellipse(213, TT + 2, 2, 3, P.earth.tan)
    roll.rect(198, TT - 1, 16, 1, PARCH)
    roll.outline()
    scroll.outline()
    seal = c.layer("qinara-seal")
    qinara_seal(seal, 180, 168, 4)
    seal.outline(P.qinara.dark)
    ribbon = c.layer("seal-ribbon")
    ribbon.line(176, 174, 173, 179, P.qinara.main).line(184, 174, 187, 179, P.qinara.main)

    # one candle stub, unlit
    cand = c.layer("candle")
    cand.rect(110, TT - 2, 3, 6, P.stone.bone).rect(108, TT + 4, 7, 2, P.earth.oak)
    cand.dot(111, TT - 3, INK)
    cand.outline()

    # the banker's arm: a wide vermilion sleeve reaching out over the table, the hand holding
    # an ivory brush-pen out toward the elder, its tip waiting just above the scroll
    bb = place_bbox(banker, BX, FY)
    sx, sy = bb[0] + 9, 84                                   # front shoulder
    HX, HY = 178, 100                                        # hand
    arm = c.layer("banker-arm_sleeve")
    arm.poly([(sx + 6, sy - 1), (sx - 4, sy), (HX + 14, HY - 5), (HX + 6, HY - 4), (HX + 6, HY + 5),
              (HX + 12, HY + 6), (HX + 18, HY + 11), (sx - 2, sy + 18), (sx + 8, sy + 14)], P.crisis.red)
    arm.poly([(HX + 7, HY + 3), (HX + 12, HY + 6), (HX + 18, HY + 11), (sx - 2, sy + 18), (sx + 8, sy + 14),
              (sx + 8, sy + 10), (sx - 4, sy + 13), (HX + 14, HY + 3)], P.qinara.dark)       # underside fold
    arm.line(HX + 16, HY - 3, sx, sy + 3, P.qinara.main)                          # lit top edge
    arm.outline()
    cuff = c.layer("banker-arm_cuff")
    cuff.rect(HX + 5, HY - 4, 3, 10, P.qinara.lacquer)
    cuff.rect(HX + 8, HY - 4, 1, 9, P.qinara.ivory)
    hand = c.layer("banker-arm_hand")
    hand.rect(HX, HY - 2, 5, 5, P.skin.light)
    hand.rect(HX, HY + 2, 5, 1, P.skin.warm)
    hand.rect(HX + 1, HY - 3, 3, 1, P.skin.light)                                          # knuckles
    hand.dot(HX - 1, HY, P.skin.light)                                                    # thumb on the pen
    hand.outline()
    pen = c.layer("brush-pen")
    PX0, PY0, TX_, TY_ = HX + 3, HY - 4, 160, TT - 1          # pen butt above the hand, tip at the scroll
    pen.line(PX0, PY0, TX_ + 3, TY_ - 2, P.qinara.ivory)
    pen.line(PX0, PY0 + 1, TX_ + 3, TY_ - 1, darker(P.qinara.ivory, .8))
    pen.rect(PX0 - 8, PY0 + 4, 2, 2, P.qinara.main)                                       # vermilion band
    pen.line(TX_ + 3, TY_ - 2, TX_, TY_, P.qinara.lacquer)                                # inked bristles
    pen.dot(TX_ + 2, TY_ - 2, P.qinara.lacquer).dot(TX_ + 3, TY_ - 1, P.qinara.lacquer)
    pen.outline()
    # keep the hand over the pen
    for p in list(pen.px):
        if p in hand.px:
            del pen.px[p]
    c.layers.remove(hand); c.layers.append(hand)
    return c


# ============================================================================== tp2-bold
def tp2_bold():
    """Feuria's own power at winter dusk: windmill ridge, water wheel, drill tower, one leyline."""
    import math
    drill = actor("drill", "56x96", chibi=False)
    worker = actor("engineer", FIG)
    c = Canvas(320, 180)
    HZ = 92
    dusk_sky(c, HZ)
    far_hills(c, HZ, seed=4)

    # the ridge, left to centre, windmills standing along its crest
    crest = [(0, 96), (24, 76), (56, 66), (104, 64), (150, 72), (196, 90), (236, 102), (250, 108)]

    def crest_y(x):
        for (x0, y0), (x1, y1) in zip(crest, crest[1:]):
            if x0 <= x <= x1:
                return int(y0 + (y1 - y0) * (x - x0) / (x1 - x0))
        return crest[-1][1]
    ground = c.layer("snow-ground")
    ground.poly([(0, 102), (120, 100), (240, 98), (320, 96), (320, 180), (0, 180)], SNOW)
    for y, d in ((112, .18), (126, .10)):
        ground.dither(0, y, 320, 3, SNOW_SH, d)
    ridge = c.layer("ridge")
    lit = mix(P.season.snow_shade, P.sky.dusk, .3)
    ridge.poly(crest + [(250, 108), (200, 113), (100, 116), (0, 114)], lit)
    ridge.poly([(104, 64), (150, 72), (196, 90), (236, 102), (250, 108), (214, 109), (172, 96), (138, 76)],
               mix(lit, P.sky.dusk, .3))                                                       # shaded slope
    rnd = random.Random(2)
    for _ in range(26):                                     # rocks and dry grass through the snow
        x = rnd.randrange(4, 230)
        y = rnd.randrange(crest_y(x) + 3, 110)
        ridge.rect(x, y, rnd.randint(2, 4), 1, mix(P.green.greywood, P.sky.dusk, .3))
    for i, x in enumerate((30, 66, 104, 144)):
        sc = (1.0, 1.0, .9, .8)[i]
        spr = actor("windmill", f"{int(40 * sc)}x{int(56 * sc)}", chibi=False)
        # lighter sail frames so the lattice holds against the purple sky
        recolor_parts(spr, ("sail spar",), [P.earth.tan, P.earth.oak, P.earth.wood])
        recolor_parts(spr, ("sail lattice",), [P.earth.parchment, P.earth.tan, P.earth.oak])
        tint(spr, HAZE, .22 + (1 - sc) * .5)
        c.place(spr, x, crest_y(x) + 2, prefix=f"windmill-{i + 1}", anchor="feet")

    # the river from under the ridge out to the left edge
    river = c.layer("river")
    river.poly([(0, 128), (50, 120), (100, 116), (132, 114), (140, 118), (104, 124), (60, 132), (20, 144), (0, 150)],
               mix(P.water.deep, P.sky.dusk, .3))
    river.poly([(0, 136), (50, 125), (110, 119), (114, 121), (56, 130), (0, 142)], mix(P.water.sea, P.sky.dusk, .3))
    for x, y in ((14, 140), (44, 128), (80, 122)):
        river.rect(x, y, 6, 1, mix(P.sky.autumn_rose, P.water.shallow, .5))
    ice = c.layer("river-ice")
    for x, y in ((4, 146), (28, 136), (66, 126)):
        ice.rect(x, y, 5, 2, P.season.snow_shade)

    # mill house with the water wheel on the river
    MX, MY = 132, 96
    mh = c.layer("mill-house")
    mh.rect(MX, MY, 30, 22, P.earth.wood)
    for xx in range(MX + 2, MX + 30, 5):
        mh.rect(xx, MY, 1, 22, darker(P.earth.wood, .85))
    mh.rect(MX - 2, MY + 20, 34, 3, P.stone.mid)
    mh.rect(MX + 18, MY + 8, 7, 9, P.earth.dark)
    mh.shade().outline()
    mroof = c.layer("mill-roof")
    mroof.poly([(MX - 4, MY + 1), (MX + 15, MY - 12), (MX + 34, MY + 1)], SNOW)
    mroof.rect(MX - 4, MY, 38, 2, P.earth.dark)
    mroof.outline()
    wheel = c.layer("water-wheel")
    WCX, WCY, WR = MX - 4, MY + 16, 12
    wheel.ellipse(WCX, WCY, WR, WR, P.earth.wood, fill=False)
    for k in range(8):
        a = k * math.pi / 4
        wheel.line(WCX, WCY, WCX + int(round((WR - 1) * math.cos(a))), WCY + int(round((WR - 1) * math.sin(a))),
                   P.earth.oak)
        px, py = WCX + int(round(WR * math.cos(a + .2))), WCY + int(round(WR * math.sin(a + .2)))
        wheel.rect(px - 1, py - 1, 3, 3, P.earth.wood)
    wheel.rect(WCX - 2, WCY - 2, 4, 4, P.stone.dark)
    wheel.shade().outline()
    splash = c.layer("wheel-splash")
    for x, y in ((WCX - 9, WCY + 11), (WCX - 5, WCY + 13), (WCX + 6, WCY + 12)):
        splash.dot(x, y, P.water.foam)

    # drill tower on the right, on a stone pad
    DX, DY = 284, 132
    pad = c.layer("drill-pad")
    pad.rect(DX - 30, DY - 6, 60, 6, P.stone.mid)
    pad.rect(DX - 30, DY - 6, 60, 1, P.stone.light)
    pad.shade().outline()
    c.place(drill, DX, DY - 3, prefix="drill-tower", anchor="feet")

    # the leyline: from the windmills, down past the mill, through the three markers, into the drill
    markers = [(178, 124, P.terrazone.hartmark, 15), (214, 152, P.terrazone.franiona, 20),
               (250, 134, P.terrazone.lowmere, 16)]
    path = [(104, crest_y(104) + 2), (114, 84), (130, 104), (150, 114), (178, 122), (196, 140), (214, 150),
            (234, 142), (250, 132), (266, 128), (DX - 6, DY - 6)]
    ley = c.layer("leyline-glow")
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        for dy in (-1, 1):
            ley.line(x0, y0 + dy, x1, y1 + dy, mix(P.aether.light, SNOW, .5))
    core = c.layer("leyline")
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        core.line(x0, y0, x1, y1, P.aether.glow)
    rnd = random.Random(9)
    for _ in range(16):                                     # small motes along the line
        i = rnd.randrange(len(path) - 1)
        (x0, y0), (x1, y1) = path[i], path[i + 1]
        t = rnd.random()
        core.dot(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t) - rnd.randint(2, 4), P.aether.light)
    mshadow = c.layer("marker-shadows")
    for x, y, _, h in markers:
        mshadow.rect(x + 1, y, h // 2, 1, SNOW_SH)
    mk = c.layer("terrazone-markers")
    for x, y, col, h in markers:
        w = 6 if h < 18 else 8
        mk.rect(x - w // 2, y - h, w, h, P.stone.light)
        mk.rect(x - w // 2, y - h + 3, w, 4, col)
        mk.poly([(x - w // 2, y - h), (x, y - h - w // 2), (x + w // 2, y - h)], P.stone.chalk)
        mk.rect(x - 1, y - h + 10, 2, 2, P.aether.glow)
    mk.shade().outline()

    # foreground: a fence on the right, the millwright with her lantern on the left
    fence = c.layer("fence")
    for x in range(250, 320, 11):
        fence.rect(x + 2, 156, 2, 14, P.earth.wood)
    fence.rect(250, 160, 70, 2, P.earth.oak).rect(250, 166, 70, 2, P.earth.oak)
    fence.rect(250, 159, 70, 1, SNOW)
    fence.shade().outline()
    snowfall(c, "snowfall", 21, 70)
    WX, WY = 50, 174
    sh = c.layer("millwright-shadow")
    sh.ellipse(WX + 4, WY, 14, 2, SNOW_SH)
    c.place(worker, WX, WY, prefix="millwright", anchor="feet")
    return c


# ============================================================================== tp2-s1
def tp2_s1():
    """Sign with Qinara: warm lit houses, Qinara's ember ships in the harbour, the seal valve."""
    import math
    docker = actor("docker", FIG)
    # the dock worker: his face was all beard (brown) next to a skin-coloured crate, so the head read
    # as a cap and a box. Now: a skin face with a short beard, and a dark wooden crate carried on
    # the far shoulder behind his head, with a lid line, clearly apart from the face.
    face = docker.parts["face"]
    fy0 = min(y for _, y in face)
    for (x, y) in list(face):
        if y < fy0 + 9:
            face[(x, y)] = P.skin.mid if x > min(xx for xx, _ in face) + 2 else P.skin.warm
        else:
            face[(x, y)] = P.earth.wood if (x + y) % 3 else P.earth.brown       # short beard
    recolor_parts(docker, ("crate",), [P.earth.oak, P.earth.wood, P.earth.brown])
    cbox = [p for k, v in docker.parts.items() if "crate" in k for p in v]
    cx0, cy0 = min(x for x, _ in cbox), min(y for _, y in cbox)
    cx1, cy1 = max(x for x, _ in cbox), max(y for _, y in cbox)
    moved = {}
    for k in [k for k in docker.parts if "crate" in k]:           # shift the crate 2px back and 1px down
        moved[k] = {(x - 2, y + 1): col for (x, y), col in docker.parts.pop(k).items()}
    ol = docker.parts["outline"]
    for (x, y) in [p for p in ol if cx0 - 1 <= p[0] <= cx1 + 1 and cy0 - 1 <= p[1] <= cy1 + 1 and p[0] < cx1 - 3]:
        del ol[(x, y)]
    for k, v in moved.items():
        docker.parts[k] = v
    lid = {}
    for (x, y), col in moved.get("crate panel", {}).items():
        if y == cy0 + 3:
            lid[(x, y)] = P.earth.brown
    docker.parts["crate lid"] = lid
    allc = {p for k, v in docker.parts.items() if "crate" in k for p in v}
    for (x, y) in allc:                                           # dark outline round the crate
        for dx, dy in N8:
            q = (x + dx, y + dy)
            if q not in allc and not any(q in v for k, v in docker.parts.items() if k != "outline"):
                ol[q] = INK
    # where the crate used to touch the head, open a 1px gap of outline between them
    for (x, y) in allc:
        if x >= cx1 - 2:
            ol[(x + 1, y)] = INK
    c = Canvas(320, 180)
    HZ = 86
    dusk_sky(c, HZ)
    far_hills(c, HZ, seed=8)

    sea = c.layer("harbour-water")
    sea.rect(0, HZ, 320, 60, mix(P.water.deep, P.sky.dusk, .35))
    for y, d in ((HZ + 2, .3), (HZ + 12, .2)):
        sea.dither(0, y, 320, 2, mix(P.water.sea, P.sky.autumn_rose, .4), d)
    for x, y in ((150, 100), (230, 96), (290, 108), (200, 120), (120, 116)):
        sea.rect(x, y, 8, 1, mix(P.sky.autumn_rose, P.water.shallow, .4))
    mole = c.layer("harbour-wall")                               # far harbour wall + beacon
    mole.rect(124, HZ + 2, 196, 3, mix(P.stone.mid, P.sky.dusk, .45))
    mole.rect(312, HZ - 7, 5, 10, mix(P.stone.light, P.sky.dusk, .4))
    mole.dot(313, HZ - 9, P.ambio.flame).dot(314, HZ - 9, P.ambio.flame_core)

    # four Qinara cargo ships, staggered in depth so no two hulls touch: three small and hazy on
    # the far water, the nearest one whole and clear. Their espresso cargo is replaced by clear
    # stacked crates (dark outline, lid line), the Qinara way.
    fleet = ((300, 94, "30x22", .45, 3), (198, 96, "38x27", .4, 4), (148, 103, "48x34", .3, 4),
             (252, 125, "84x59", .05, 7))
    wake = c.layer("ship-waterline")
    for i, (x, y, size, t, cs) in enumerate(fleet):
        s = actor("ship", size, chibi=False)
        drop_parts(s, ("crate", "barrel", "deck", "detail"), fill=False)
        prune_outline(s)
        recolor_parts(s, ("wooden hull", "rudder"), [mix(P.qinara.lacquer, P.qinara.dark, .45), P.qinara.lacquer])
        recolor_parts(s, ("hull rail",), [P.qinara.ivory, darker(P.qinara.ivory, .8), darker(P.qinara.ivory, .65)])
        recolor_parts(s, ("red hull",), [P.qinara.main, P.qinara.main, P.qinara.dark])
        recolor_parts(s, ("sail",), [P.qinara.ivory, darker(P.qinara.ivory, .88)])
        sb = part_box(s, x, y, ("sail",))
        hb = part_box(s, x, y, ("wooden hull",))
        mb = part_box(s, x, y, ("mast",))
        tint(s, HAZE, t)
        c.place(s, x, y, prefix=f"qinara-ship-{i + 1}", anchor="feet")
        if sb:                                                # Qinara's seal painted on the sail
            sl = c.layer(f"qinara-ship-{i + 1}_sail-seal")
            qinara_seal(sl, (sb[0] + sb[2]) // 2, (sb[1] + sb[3]) // 2 + 1, 3 if i == 3 else 1.6)
            if t > .2:
                sl.recolor({k: mix(k, HAZE, t) for k in set(sl.px.values())})
        cargo = c.layer(f"qinara-ship-{i + 1}_cargo-crates")
        crate_stack(cargo, mb[2] + (3 if cs > 4 else 1), hb[2] - (4 if cs > 4 else 2), hb[1] + 1, cs,
                    2 if cs < 6 else 3, seed=40 + i, stamp=(cs > 4), haze=HAZE, t=t)
        bb = place_bbox(s, x, y)
        wake.rect(bb[0] + 2, y - 1, bb[2] - bb[0] - 2, 1, mix(P.water.foam, P.sky.dusk, .4 + t))
        wake.rect(bb[0] - 2, y, bb[2] - bb[0] + 6, 1, mix(P.water.deep, P.sky.dusk, .15))   # dark reflection
        if i == len(fleet) - 1:
            BOW = (bb[0] + 2, hb[1] + 3)

    # left: a row of warm lit houses climbing the shore, every chimney smoking
    wallL, roofL = c.layer("houses-walls"), c.layer("houses-roofs")
    houses = [(0, 70, 30, 48, P.terrazone.hartmark), (34, 78, 28, 40, P.earth.wood), (66, 84, 30, 34, P.terrazone.lowmere),
              (100, 92, 24, 26, P.earth.brown)]
    for x, y, w, h, col in houses:
        snow_roof_house(wallL, roofL, x, y, w, h, mix(col, P.sky.dusk, .15), roof_h=12)
    wallL.shade()
    wallL.outline(); roofL.outline()
    chim = c.layer("chimneys")
    sm = c.layer("chimney-smoke")
    for x, y, w, h, col in houses:
        cx = x + w - 9
        chim.rect(cx, y - 14, 4, 8, P.stone.mid)
        chim.rect(cx - 1, y - 15, 6, 2, P.stone.light)
        smoke(sm, cx + 1, y - 18, 5, mix(P.stone.pale, P.sky.dusk, .3))
    chim.outline()
    wins = c.layer("windows-lit")
    for x, y, w, h, col in houses:
        for wx in range(x + 4, x + w - 6, 10):
            for wy in range(y + 6, y + h - 8, 14):
                warm_window(wins, wx, wy, lit=True)
    glow = c.layer("window-glow")
    for x, y, w, h, col in houses:
        glow.dither(x, y + h, w, 4, mix(SNOW, P.warm.orb, .45), .4)

    # the quay: stone, snow-dusted, the length of the foreground
    QY = 128
    quay = c.layer("quay")
    quay.rect(0, 118, 128, 10, P.stone.mid)
    quay.rect(0, QY, 320, 52, P.stone.mid)
    for y in range(QY + 6, 180, 9):
        off = 0 if ((y - QY) // 9) % 2 else 10
        quay.rect(0, y, 320, 1, darker(P.stone.mid, .8))
        for x in range(off, 320, 20):
            quay.rect(x, y - 8, 1, 8, darker(P.stone.mid, .8))
    quay.rect(0, QY, 320, 3, SNOW)
    quay.rect(0, 118, 128, 2, SNOW)
    quay.dither(0, QY + 3, 320, 5, SNOW, .3)
    quay.rect(0, QY + 3, 320, 1, darker(P.stone.mid, .7))
    bol = c.layer("bollards")
    for x in (150, 236, 306):
        bol.rect(x, QY - 5, 6, 8, P.stone.dark).rect(x - 1, QY - 6, 8, 2, P.stone.mid)
    bol.outline()
    rope = c.layer("mooring-rope")
    rope.line(153, QY - 5, BOW[0], BOW[1], P.earth.tan)

    # the big valve stands on the quay, its wheel seen against the grey stone (not the red hulls):
    # a pipe from the ships comes up out of the quay, a wheel with Qinara's seal at its hub
    VX, WY = 190, 136                                              # wheel centre
    pipe = c.layer("ember-pipe")
    pipe.rect(VX - 4, WY + 14, 8, 172 - WY - 14, P.stone.dark)      # riser
    pipe.rect(VX - 6, 170, 12, 3, P.stone.mid)                     # flange at the ground
    pipe.rect(0, 153, VX - 4, 7, P.stone.dark)                     # main toward the houses
    for x in range(14, VX - 8, 26):
        pipe.rect(x, 152, 3, 9, P.stone.mid)                       # joints
    pipe.rect(VX - 8, WY + 14, 16, 9, P.stone.mid)                 # valve body
    pipe.rect(VX - 10, WY + 17, 20, 3, P.stone.light)
    pipe.shade().outline()
    pglow = c.layer("pipe-warm-seam")
    for x in range(14, VX - 8, 26):
        pglow.rect(x + 1, 160, 1, 1, P.warm.ember_hot)
    vsh = c.layer("valve-wheel-shadow")                            # cast on the quay, lower right
    vsh.ellipse(VX + 6, WY + 16, 12, 3, darker(P.stone.mid, .72))
    vw = c.layer("valve-wheel")
    vw.rect(VX - 2, WY, 4, 15, P.qinara.lacquer)                   # stem
    RX, RY = 14, 13                                                # the wheel stands up, turned a little
    vw.ellipse(VX, WY, RX, RY, P.qinara.main, fill=False)
    vw.ellipse(VX, WY, RX - 1, RY - 1, P.qinara.main, fill=False)  # 2px rim
    vw.ellipse(VX, WY, RX - 1, RY - 1, P.qinara.main, fill=False)
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        vw.line(VX, WY, VX + int(round((RX - 2) * math.cos(a))), WY + int(round((RY - 2) * math.sin(a))),
                P.qinara.dark)
    for (x, y) in list(vw.px):                                     # rim: lit top-left, dark lower-right
        if vw.px[(x, y)] == P.qinara.main:
            if (x - VX) + (y - WY) < -10:
                vw.px[(x, y)] = lighter(P.qinara.main)
            elif (x - VX) + (y - WY) > 10:
                vw.px[(x, y)] = P.qinara.dark
    for dx in (-RX - 1, RX):                                       # grip knobs at the rim
        vw.rect(VX + dx, WY - 1, 2, 3, P.qinara.lacquer)
    vw.outline(P.qinara.lacquer)
    vs = c.layer("valve-seal")
    qinara_seal(vs, VX, WY, 4)
    vs.outline(P.qinara.lacquer)
    # a few crates of ember on the quay, Qinara-stamped
    cr = c.layer("ember-crates")
    for x, y, w, h in ((222, 166, 22, 14), (246, 168, 18, 12), (230, 154, 16, 12)):
        cr.rect(x, y - h, w, h, P.earth.oak)
        cr.frame(x, y - h, w, h, P.earth.wood)
        cr.line(x, y - h, x + w - 1, y - 1, P.earth.wood)
    cr.shade().outline()
    crs = c.layer("crate-seals")
    for x, y in ((233, 159), (255, 162)):
        crs.rect(x - 2, y - 2, 4, 4, P.qinara.main).dot(x - 1, y - 1, P.qinara.ivory).dot(x, y - 1, P.qinara.ivory)
    coal = c.layer("crate-ember")
    for x in range(232, 245, 2):
        coal.dot(x, 141, P.warm.ember if x % 4 else P.warm.ember_hot)

    snowfall(c, "snowfall", 31, 70)
    DX, DY = 98, 176
    sh = c.layer("docker-shadow")
    sh.ellipse(DX + 4, DY, 14, 2, darker(P.stone.mid, .78))
    c.place(docker, DX, DY, prefix="dock-worker", anchor="feet")
    return c


# ============================================================================== tp2-s2
def tp2_s2():
    """Ration ember and wait: one lit window per house, people in coats indoors, the notice."""
    reader = actor("reader2", FIG)
    # beard and scarf read as one flat bar across the mouth: give the beard a lighter tone and a
    # skin-coloured lip row so the face and the scarf separate
    bd = reader.parts.get("beard", {})
    if bd:
        by0 = min(y for _, y in bd)
        for (x, y) in list(bd):
            bd[(x, y)] = P.skin.warm if y == by0 + 2 and x > min(xx for xx, _ in bd) + 4 else \
                (P.earth.oak if (x + y) % 2 else P.earth.wood)
    c = Canvas(320, 180)
    HZ = 92
    dusk_sky(c, HZ)
    far_hills(c, HZ, seed=12)

    # far row of roofs (town beyond), then the street of five houses
    far = c.layer("far-roofs")
    for x in range(0, 320, 26):
        far.poly([(x, 96), (x + 13, 84 + (x % 3) * 2), (x + 26, 96)], mix(P.stone.dark, P.sky.dusk, .45))
    far.rect(0, 95, 320, 10, mix(P.stone.dark, P.sky.dusk, .45))
    far.rect(0, 105, 320, 26, SNOW_SH)
    wallL, roofL = c.layer("houses-walls"), c.layer("houses-roofs")
    houses = [(4, 80, 52, 50, P.terrazone.hartmark), (62, 86, 46, 44, P.earth.wood), (114, 82, 50, 48, P.terrazone.lowmere),
              (170, 88, 44, 42, P.earth.brown), (220, 80, 54, 50, P.terrazone.hartmark), (280, 86, 44, 44, P.earth.wood)]
    for x, y, w, h, col in houses:
        snow_roof_house(wallL, roofL, x, y, w, h, mix(col, P.sky.dusk, .25), roof_h=14)
    wallL.shade()
    wallL.outline(); roofL.outline()
    chim = c.layer("chimneys")
    sm = c.layer("chimney-smoke")
    for i, (x, y, w, h, col) in enumerate(houses):
        cx = x + 8 if i % 2 else x + w - 12
        chim.rect(cx, y - 16, 5, 9, P.stone.mid)
        chim.rect(cx - 1, y - 17, 7, 2, P.stone.light)
        if i in (2, 4):                                   # only a thin wisp here and there
            smoke(sm, cx + 1, y - 20, 2, mix(P.stone.pale, P.sky.dusk, .4))
    chim.outline()
    doors = c.layer("doors")
    for i, (x, y, w, h, col) in enumerate(houses):
        dx = x + w - 16 if i % 2 else x + 6
        doors.rect(dx, y + h - 20, 10, 20, P.earth.leather)
        doors.rect(dx, y + h - 20, 10, 1, P.earth.dark)
        doors.dot(dx + 8, y + h - 10, P.warm.orb_dim)
    doors.outline()
    wins = c.layer("windows")
    who = ["r", "l", "r", "l", "r", "l"]
    for i, (x, y, w, h, col) in enumerate(houses):
        slots = [(wx, y + 7) for wx in range(x + 5, x + w - 9, 15)] + [(wx, y + 25) for wx in range(x + 5, x + w - 9, 15)]
        door_x = x + w - 16 if i % 2 else x + 6
        slots = [(sx, sy) for sx, sy in slots if not (sy > y + 20 and abs(sx - door_x) < 12)]
        lit = (i * 3 + 1) % len(slots)
        for k, (wx, wy) in enumerate(slots):
            warm_window(wins, wx, wy, w=9, h=11, lit=(k == lit), who=(who[i] if k == lit else None))
    wglow = c.layer("window-glow")                           # faint warm spill under each lit window

    # the street: snow, a trodden path, a lamp post that is not lit
    street = c.layer("street")
    street.rect(0, 130, 320, 50, SNOW)
    street.poly([(0, 146), (320, 138), (320, 152), (0, 164)], SNOW_SH)
    street.dither(0, 130, 320, 3, SNOW_SH, .4)
    rnd = random.Random(4)
    tracks = c.layer("footprints")
    for k in range(22):
        x = 10 + k * 14 + rnd.randint(-2, 2)
        y = 154 - int(k * 14 * 18 / 320) + (k % 2) * 3
        tracks.rect(x, y, 2, 1, mix(SNOW_SH, P.stone.mid, .4))
    lamp = c.layer("street-lamp-unlit")
    lamp.rect(250, 104, 2, 34, P.stone.black)
    lamp.rect(246, 98, 10, 7, P.stone.dark)
    lamp.rect(248, 100, 6, 4, mix(P.stone.mid, P.sky.dusk, .3))
    lamp.rect(245, 96, 12, 2, P.stone.black)
    lamp.outline()

    # the notice board: two posts, a small roof, one notice with a drawn half-measure of ember
    NX, NY = 132, 168                                           # board foot (centre)
    nb = c.layer("notice-board")
    nb.rect(NX - 26, NY - 52, 4, 52, P.earth.wood).rect(NX + 22, NY - 52, 4, 52, P.earth.wood)
    nb.rect(NX - 26, NY - 50, 52, 30, P.earth.leather)
    nb.frame(NX - 26, NY - 50, 52, 30, P.earth.wood)
    nb.shade().outline()
    nr = c.layer("notice-roof")
    nr.poly([(NX - 31, NY - 50), (NX, NY - 60), (NX + 31, NY - 50)], P.earth.dark)
    nr.poly([(NX - 31, NY - 52), (NX, NY - 62), (NX + 31, NY - 52), (NX + 31, NY - 54), (NX, NY - 63), (NX - 31, NY - 54)], SNOW)
    nr.outline()
    note = c.layer("notice")
    note.rect(NX - 18, NY - 47, 28, 24, P.earth.parchment_light)
    note.rect(NX - 18, NY - 24, 28, 1, P.earth.parchment)
    note.outline(P.earth.dark)
    old = c.layer("old-notices")
    old.rect(NX + 12, NY - 44, 10, 12, P.earth.parchment)
    old.rect(NX + 13, NY - 41, 7, 1, P.earth.tan).rect(NX + 13, NY - 38, 6, 1, P.earth.tan)
    old.outline(P.earth.dark)
    meas = c.layer("notice-ember-measure")                     # a bucket-measure, half filled
    mx0, my0 = NX - 12, NY - 43
    meas.poly([(mx0, my0), (mx0 + 14, my0), (mx0 + 12, my0 + 16), (mx0 + 2, my0 + 16)], P.earth.parchment_light)
    meas.poly([(mx0 + 1, my0 + 8), (mx0 + 13, my0 + 8), (mx0 + 12, my0 + 16), (mx0 + 2, my0 + 16)], P.warm.ember)
    for x in range(mx0 + 3, mx0 + 12, 2):
        meas.dot(x, my0 + 9, P.warm.ember_hot)
    meas.line(mx0, my0, mx0 + 2, my0 + 16, P.earth.darkest).line(mx0 + 14, my0, mx0 + 12, my0 + 16, P.earth.darkest)
    meas.line(mx0 + 2, my0 + 16, mx0 + 12, my0 + 16, P.earth.darkest)
    meas.rect(mx0 - 2, my0 + 8, 2, 1, P.earth.darkest).rect(mx0 + 15, my0 + 8, 2, 1, P.earth.darkest)  # half mark
    meas.ellipse(mx0 + 7, my0 - 1, 6, 3, P.earth.darkest, fill=False)                                # handle
    meas.keep_only(0, my0 - 4, 320, 30)
    pins = c.layer("notice-pins")
    pins.dot(NX - 17, NY - 46, P.stone.dark).dot(NX + 8, NY - 46, P.stone.dark)
    nsh = c.layer("board-shadow")
    nsh.rect(NX - 24, NY, 54, 2, SNOW_SH)

    rack = c.layer("woodpile-rack")                          # a firewood rack, nearly empty
    rack.rect(14, 140, 3, 34, P.earth.wood).rect(70, 140, 3, 34, P.earth.wood)
    rack.rect(12, 138, 63, 3, P.earth.oak)
    rack.rect(14, 170, 59, 3, P.earth.wood)
    rack.rect(10, 136, 67, 2, SNOW)
    rack.shade().outline()
    logs = c.layer("woodpile-logs")
    for x in (18, 26):
        logs.ellipse(x + 3, 166, 4, 4, P.earth.brown)
        logs.ellipse(x + 3, 166, 2, 2, P.earth.tan)
    logs.ellipse(25, 159, 4, 4, P.earth.brown).ellipse(25, 159, 2, 2, P.earth.tan)
    logs.outline()
    snowfall(c, "snowfall", 41, 70)
    RX, RY = 196, 174
    sh = c.layer("reader-shadow")
    sh.ellipse(RX + 4, RY, 14, 2, SNOW_SH)
    c.place(reader.flipped(), RX, RY, prefix="reader", anchor="feet")       # faces left, toward the notice
    return c


if __name__ == "__main__":
    which = sys.argv[1:] or ["scene", "bold", "s1", "s2"]
    fns = {"scene": tp2_scene, "bold": tp2_bold, "s1": tp2_s1, "s2": tp2_s2}
    for k in which:
        out = fns[k]().save(OUT / f"tp2-{k}.svg")
        print(out, Path(out).stat().st_size // 1024, "KB")
