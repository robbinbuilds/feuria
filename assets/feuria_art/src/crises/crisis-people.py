#!/usr/bin/env python3
"""Feuria crises, unit "crisis-people": the two People crisis cards (320x180 full scenes).

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/crises/crisis-people.py [low] [high]
Writes feuria_art/out/crises/crisis-people-low.svg and crisis-people-high.svg

Method (see feuria_art/examples/example_scene.py): the setting is drawn in code with pixl, back to
front, one layer per meaning; figures come from espresso (work/crises/crisis-people/esp/*.svg)
through pixel_scene.py --fit contain --chibi and are placed with anchor="feet".
Both cards are street level, eye height ~y 100. Light: top-left.
Values are built for the one-ink newspaper print: a pale sky / lit doorway / parchment banners
against dark buildings and a near-black crowd (low); pale parchment queue street against a dark
stone treasury and dark figures (high).
"""
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix, OUTLINE  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "crises" / "crisis-people"
ESP = WORK / "esp"
OUT = ROOT / "feuria_art" / "out" / "crises"
W, H = 320, 180


def actor(name, size, chibi=True, flip=False, tag=None, src=None):
    """espresso SVG -> Feuria pixel sprite sized for the scene (cached in WORK/px)."""
    tag = tag or name
    src = Path(src) if src else ESP / f"{name}.svg"
    dst = WORK / "px" / f"{tag}-{src.stem}-{size}.svg"
    if not src.exists():
        print(f"  (missing espresso {name}, skipped)")
        return None
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        args = [PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst),
                "--size", size, "--fit", "contain", "--name", tag]
        r = subprocess.run(args + (["--chibi"] if chibi else []), stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL)
        if r.returncode != 0:                 # tiny sizes can lose the face part: plain conversion
            r = subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if r.returncode != 0:
            print(f"  (could not convert {name} at {size}, skipped)")
            return None
    s = sprite(dst)
    return s.flipped() if flip else s


def put(c, spr, x, y, prefix):
    if spr is not None:
        c.place(spr, x, y, prefix=prefix, anchor="feet")


def rim(l, col, depth=1):
    """Warm torch rim: recolour pixels on the top edge of the layer's silhouette."""
    src = set(l.px)
    for (x, y) in list(src):
        if any((x, y - d) not in src for d in range(1, depth + 1)):
            l.px[(x, y)] = col
    return l


def bands(l, x, y, w, h, cols):
    """Stepped horizontal colour bands (pixel-art sky)."""
    n = len(cols)
    for i, col in enumerate(cols):
        y0 = y + i * h // n
        y1 = y + (i + 1) * h // n
        l.rect(x, y0, w, y1 - y0, col)
    return l


def despeck(spr, parts, max_size=3):
    """Clean espresso conversion noise: small clumps (<= max_size px) of outline pixels that sit
    wholly inside one of `parts` are recoloured to that part's surrounding colour and moved into it."""
    if spr is None:
        return spr
    own = {}
    for k, v in spr.parts.items():
        for pnt in v:
            own[pnt] = k
    ol = spr.parts.get("outline", {})
    seen = set()
    for start in list(ol):
        if start in seen:
            continue
        comp, stack = [], [start]
        seen.add(start)
        while stack:                                   # 4-connected clump of outline pixels
            x, y = stack.pop()
            comp.append((x, y))
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in ol and q not in seen:
                    seen.add(q)
                    stack.append(q)
        if len(comp) > max_size:
            continue
        ring = {}
        for x, y in comp:
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q not in comp:
                    ring[q] = own.get(q)
        hosts = set(ring.values())
        if len(hosts) != 1 or next(iter(hosts)) not in parts:
            continue
        host = next(iter(hosts))
        cols = [spr.parts[host][q] for q in ring]
        fill = max(set(cols), key=cols.count)
        for pnt in comp:
            del ol[pnt]
            spr.parts[host][pnt] = fill
            own[pnt] = host
    for host in parts:                                 # salt noise: lone pixels of another tone
        pix = spr.parts.get(host, {})
        for (x, y), col in list(pix.items()):
            nb = [pix.get(q) for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))]
            if None not in nb and len(set(nb)) == 1 and nb[0] != col:
                pix[(x, y)] = nb[0]
    return spr


def clench(spr, hand="raised hand", top=10):
    """Turn the man's raised open palm into a closed fist: drop the palm (rows <= top) and its
    outline, then add a 'raised-fist' part (skin, darker knuckle row, top-left light, #222020 edge)."""
    palm = {pnt for pnt in spr.parts[hand] if pnt[1] <= top}
    xs = [x for x, _ in palm]
    x0, x1 = min(xs), max(xs)
    for pnt in palm:
        del spr.parts[hand][pnt]
    ol = spr.parts["outline"]
    for (x, y) in list(ol):
        if y <= top and x0 + 1 <= x <= x1 + 1:
            del ol[(x, y)]
    wrist = [x for (x, y) in spr.parts[hand] if y == top + 2]
    cx = (min(wrist) + max(wrist) + 1) // 2
    rows = [                 # curled fingers (knuckle lines), thumb across, light from the top-left
        ".ooooooo.",
        "oHHkkkkko",
        "oHsKsKsdo",
        "oHsKsKsdo",
        "oHkkkkkdo",
        "oHHHHssdo",
        "osssssddo",
        ".osssddo.",
    ]
    cols = {"o": OUTLINE, "s": P.skin.mid, "H": P.skin.light, "k": P.skin.warm, "K": P.skin.tan,
            "d": P.skin.warm}
    fist = {}
    gx, gy = cx - 4, top - len(rows) + 1
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in cols:
                fist[(gx + i, gy + j)] = cols[ch]
    for pnt in fist:                                   # the fist covers whatever was there
        for v in spr.parts.values():
            v.pop(pnt, None)
    spr.parts["raised-fist"] = fist
    for (x, y) in palm - set(fist):                    # re-close the edge where the palm touched hair
        if any(q in v for k, v in spr.parts.items() if k not in ("outline", "raised-fist", hand)
               for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))):
            ol[(x, y)] = OUTLINE
    return spr


# the "listen" ear painted on the protest banners: a filled skin-tone ear seen from the side (face
# to the left), #222020 outline, thick helix rim curving round the top and back (lit top-left),
# a darker concha bowl opening toward the face, a small tragus, a rounded lobe at the bottom.
EAR_BIG = [               # 11x14
    "...ooooo...",
    "..oLLLLHoo.",
    ".oLHHHHHHHo",
    "oLHggggggHo",
    "oLgaaaaagHo",
    "oHgaccccgHo",
    "oHtcdddcaHo",
    ".otcddccaHo",
    ".oHacccaaHo",
    "..oaaaaagHo",
    "..oHHgggHo.",
    "..oHHHHHHo.",
    "...oHHHHo..",
    "....oooo...",
]
EAR_SMALL = [             # 7x7
    ".oooo..",
    "oLHHHo.",
    "oHccgHo",
    "oHdcaHo",
    ".oaagHo",
    ".oHHHo.",
    "..ooo..",
]
EAR_COLS = {"o": OUTLINE, "L": P.skin.light, "H": P.skin.mid, "g": P.skin.warm, "a": P.skin.mid,
            "c": P.skin.tan, "d": P.skin.deep, "t": P.skin.light}


def torch(l_glow, l_pole, l_flame, x, y, pole=16, lean=0):
    """A torch held up: pole from (x, y) down and aside by `lean`, flame above it, a small halo."""
    l_glow.ellipse(x + 1, y - 4, 6, 6, mix(P.sky.dusk, P.ambio.flame, 0.4))
    l_pole.line(x, y, x + lean, y + pole, P.earth.wood).line(x + 1, y, x + 1 + lean, y + pole, P.earth.dark)
    l_pole.rect(x - 1, y, 4, 2, P.earth.leather)
    l_flame.grid([
        "..f..",
        ".ff..",
        ".fff.",
        "ffcff",
        "fcccf",
        "fcccf",
        ".fcf.",
    ], x - 1, y - 7, {"f": P.ambio.flame, "c": P.ambio.flame_core})
    l_flame.dot(x + 3, y - 10, P.ambio.spark).dot(x - 1, y - 12, P.ambio.spark)


# ------------------------------------------------------------------------------------------------
# crisis-people-low: protests in every terrazone (the square at dusk, from the back of the crowd)
# ------------------------------------------------------------------------------------------------
def people_low():
    rnd = random.Random(23)
    c = Canvas(W, H)
    # dusk sky: dark violet above, a band of amber light low behind the town hall
    sky = c.layer("sky")
    bands(sky, 0, 0, W, 104, [P.sky.night, mix(P.sky.night, P.sky.dusk, 0.5), P.sky.dusk,
                              mix(P.sky.dusk, P.sky.autumn_rose, 0.5), P.sky.autumn_rose,
                              mix(P.sky.autumn_rose, P.sky.autumn_amber, 0.5), P.sky.autumn_amber])
    clouds = c.layer("clouds")
    for x, y, n in ((18, 38, 46), (40, 41, 30), (226, 34, 60), (250, 37, 40), (96, 56, 34), (270, 60, 30)):
        clouds.rect(x, y, n, 1, mix(P.sky.dusk, P.sky.autumn_rose, 0.75))
        clouds.rect(x + 6, y + 1, n - 12, 1, darker(P.sky.dusk, 0.9))
    stars = c.layer("first-stars")
    for x, y in ((34, 6), (88, 11), (140, 4), (204, 9), (262, 5), (300, 14), (12, 18)):
        stars.dot(x, y, P.sky.winter_light)

    # far: the town hall across the square, back-lit; tower with Feuria's three banners hanging limp
    hall_col = mix(P.stone.dark, P.sky.dusk, 0.35)
    hall = c.layer("town-hall")
    hall.rect(104, 50, 112, 56, hall_col)
    hall.poly([(100, 51), (114, 36), (206, 36), (220, 51)], darker(P.terrazone.hartmark, 0.7))
    hall.rect(150, 18, 20, 34, hall_col)
    hall.poly([(147, 19), (160, 2), (173, 19)], darker(P.terrazone.hartmark, 0.7))
    hall.rect(104, 100, 112, 6, darker(hall_col, 0.85))                 # plinth
    hall.rect(104, 50, 112, 1, lighter(hall_col, 1.2))                  # cornice catching the last light
    hall.shade()
    hall.outline(darker(hall_col, 0.6))
    hwin = c.layer("hall-windows")
    for x in (112, 126, 186, 200):
        for y, lit in ((56, x in (126, 200)), (82, x in (112, 186))):
            col = P.warm.orb if lit else darker(hall_col, 0.6)
            hwin.rect(x, y + 1, 6, 10, col).rect(x + 1, y, 4, 1, col)
    hwin.rect(156, 26, 8, 10, darker(hall_col, 0.6)).rect(157, 25, 6, 1, darker(hall_col, 0.6))
    mast = c.layer("feuria-mast")
    mast.rect(160, -1, 1, 4, P.earth.dark)
    mast.rect(160, -1, 1, 1, P.earth.dark)
    mast.rect(161, 0, 1, 1, P.earth.dark)
    flags = c.layer("feuria-banners")
    for i, col in enumerate((P.terrazone.hartmark, P.terrazone.franiona, P.terrazone.lowmere)):
        flags.rect(149 + i * 7, 40, 5, 9, darker(col, 0.8))
        flags.rect(149 + i * 7, 40, 5, 1, P.earth.dark)
    flags.outline(darker(hall_col, 0.6))
    # the balcony with its lit doorway and a small empty chair
    door = c.layer("balcony-door-light")
    door.rect(150, 56, 20, 22, P.warm.orb_glow).rect(151, 55, 18, 1, P.warm.orb_glow)
    door.rect(153, 54, 14, 1, P.warm.orb_glow)
    door.rect(150, 74, 20, 4, P.warm.orb)
    door.frame(149, 53, 22, 25, darker(hall_col, 0.55))
    chair = c.layer("empty-chair")                     # a tall-backed chair, nobody in it
    chair.grid([
        ".kkkkkk.",
        "kkbbbbkk",
        "kk....kk",
        "kk....kk",
        "kk....kk",
        "kk....kk",
        "kkkkkkkk",
        "kkkkkkkk",
        "kk....kk",
        "k......k",
        "k......k",
        "k......k",
    ], 156, 62, {"k": P.stone.black, "b": P.earth.leather})
    balc = c.layer("balcony")
    balc.rect(144, 78, 32, 3, darker(hall_col, 0.8)).rect(144, 78, 32, 1, lighter(hall_col, 1.15))
    balc.rect(144, 74, 32, 1, darker(hall_col, 0.8))
    for x in range(145, 176, 5):
        balc.rect(x, 75, 1, 3, darker(hall_col, 0.8))
    balc.poly([(146, 81), (174, 81), (168, 86), (152, 86)], darker(hall_col, 0.7))
    balc.outline(darker(hall_col, 0.55))

    # the square's houses, darker and taller toward the frame edges (closer to us)
    def house(l, x, w, top, base, col, roof, rng, lit_p=0.3):
        l.rect(x, top, w, base - top, col)
        l.poly([(x - 2, top + 1), (x + w // 2, top - w // 2 - 2), (x + w + 2, top + 1)], roof)
        for wy in range(top + 6, base - 10, 12):
            for wx in range(x + 4, x + w - 5, 9):
                lit = rng.random() < lit_p
                l.rect(wx, wy, 4, 6, P.warm.orb if lit else darker(col, 0.6))
        l.rect(x, top, 1, base - top, lighter(col, 1.1))
        l.rect(x + w - 2, top, 2, base - top, darker(col, 0.8))
        return l

    far_col = mix(P.earth.dark, P.sky.dusk, 0.35)
    near_col = mix(P.earth.darkest, P.sky.night, 0.3)
    hl = c.layer("houses-left-far")
    house(hl, 74, 26, 56, 108, far_col, darker(P.terrazone.lowmere, 0.6), rnd)
    house(hl, 46, 26, 48, 108, mix(far_col, P.earth.leather, 0.3), darker(P.terrazone.franiona, 0.5), rnd)
    hl.outline(darker(far_col, 0.6))
    hr = c.layer("houses-right-far")
    house(hr, 220, 26, 54, 108, far_col, darker(P.terrazone.franiona, 0.5), rnd)
    house(hr, 248, 28, 46, 108, mix(far_col, P.earth.leather, 0.3), darker(P.terrazone.lowmere, 0.6), rnd)
    hr.outline(darker(far_col, 0.6))
    hn = c.layer("houses-near")
    house(hn, 0, 44, 30, 112, near_col, darker(P.terrazone.hartmark, 0.55), rnd, 0.25)
    house(hn, 282, 40, 24, 112, near_col, darker(P.terrazone.hartmark, 0.55), rnd, 0.25)
    for x in (0, 282):                                             # timber framing
        hn.line(x + 2, 60, x + 38, 60, darker(near_col, 0.7)).line(x + 2, 86, x + 38, 86, darker(near_col, 0.7))
    hn.outline(OUTLINE)
    lamps = c.layer("wall-lanterns")
    for x, y in ((42, 74), (276, 70)):
        lamps.rect(x, y, 3, 4, P.warm.orb).rect(x, y - 1, 3, 1, P.stone.black).rect(x + 1, y + 4, 1, 1, P.stone.black)

    # square floor (only a strip shows between the hall and the crowd)
    sq = c.layer("square")
    sq.rect(0, 106, W, 74, mix(P.stone.dark, P.sky.dusk, 0.4))
    sq.rect(96, 106, 128, 3, mix(P.stone.mid, P.sky.autumn_amber, 0.3))       # lamplight on the steps
    for x in range(4, W, 10):
        sq.rect(x, 110, 6, 1, darker(mix(P.stone.dark, P.sky.dusk, 0.4), 0.85))

    # banners and torches behind and inside the crowd
    glow = c.layer("torch-glow")
    poles = c.layer("torch-poles")
    flames = c.layer("torch-flames")
    for x, y, p, ln in ((30, 92, 14, 3), (138, 90, 14, -3), (206, 90, 14, 2), (300, 92, 14, -3)):
        torch(glow, poles, flames, x, y, p, ln)

    ban = c.layer("banner-far")
    for x0, y0, w, h, trim in ((54, 80, 20, 14, P.terrazone.franiona), (252, 78, 22, 15, P.terrazone.lowmere)):
        ban.rect(x0 - 1, y0 - 2, 1, h + 18, P.earth.dark).rect(x0 + w, y0 - 2, 1, h + 18, P.earth.dark)
        ban.rect(x0, y0, w, h, P.earth.parchment).rect(x0, y0 + h - 2, w, 2, trim)
        ban.grid(EAR_SMALL, x0 + w // 2 - 3, y0 + 3, EAR_COLS)
    ban.outline(OUTLINE)

    # far crowd: a dense band of heads and shoulders, near-black, rim lit by the torches
    crowd_far_col = mix(P.stone.dark, P.sky.dusk, 0.4)
    far = c.layer("crowd-far")
    far.rect(0, 112, W, 20, crowd_far_col)
    for x in range(0, W, 5):
        y = 106 + rnd.randint(0, 3)
        far.ellipse(x + rnd.randint(-1, 1), y + 2, 2.5, 2.5, crowd_far_col)
        far.rect(x - 3, y + 5, 7, 4, crowd_far_col)
    fists_far = c.layer("crowd-far-arms")
    knobs_far = c.layer("crowd-far-fists")
    for x in (12, 44, 86, 104, 140, 178, 236, 270, 312):
        y = 104 + rnd.randint(0, 2)
        fists_far.rect(x, y - 7, 1, 7, crowd_far_col)
        # a 3x3 skin-toned fist, its top row caught by the torches
        knobs_far.rect(x - 1, y - 10, 3, 3, P.skin.tan).rect(x - 1, y - 10, 3, 1, mix(P.skin.mid, P.ambio.flame, 0.35))
        knobs_far.rect(x - 1, y - 8, 3, 1, P.skin.deep)
    rim(far, mix(crowd_far_col, P.ambio.flame, 0.35))
    rim(fists_far, mix(crowd_far_col, P.ambio.flame, 0.35))

    # the big central banner, carried between two poles above the middle crowd
    big = c.layer("banner-big")
    bx, by, bw, bh = 186, 70, 46, 30
    big.rect(bx - 2, by - 3, 2, bh + 40, P.earth.wood).rect(bx + bw, by - 3, 2, bh + 40, P.earth.wood)
    big.rect(bx - 2, by - 4, 2, 1, P.earth.oak).rect(bx + bw, by - 4, 2, 1, P.earth.oak)
    big.rect(bx, by, bw, bh, P.earth.parchment_light)
    big.rect(bx, by, bw, 2, P.terrazone.hartmark).rect(bx, by + bh - 3, bw, 3, P.terrazone.hartmark)
    for i in range(0, bw, 6):                                     # sagging lower hem
        big.rect(bx + i + 2, by + bh, 3, 1, P.terrazone.hartmark)
    big.rect(bx + bw - 6, by + 2, 6, bh - 5, P.earth.parchment)    # fold in shadow on the right
    big.grid(EAR_BIG, bx + (bw - 6) // 2 - 5, by + 8, EAR_COLS)
    big.outline(OUTLINE)

    # middle crowd: bigger heads, raised fists, near-black with a warm rim along the top edge
    mid_col = mix(P.stone.black, P.sky.dusk, 0.22)
    mid = c.layer("crowd-mid")
    mid.rect(0, 136, W, 44, mid_col)
    xs = list(range(-4, W + 8, 11))
    for x in xs:
        x += rnd.randint(-2, 2)
        y = 122 + rnd.randint(0, 6)
        r = rnd.choice((4, 5, 5, 6))
        mid.ellipse(x, y, r, r + 0.5, mid_col)
        mid.poly([(x - r - 5, y + r + 10), (x - r, y + r - 1), (x + r, y + r - 1), (x + r + 5, y + r + 10)],
                 mid_col)
    arms = c.layer("crowd-mid-arms")
    fists = c.layer("crowd-mid-fists")
    fist_rows = [            # 5x4 closed fist: lit top rim, knuckle lines, thumb, shadow right
        "rrrrr",
        "ssssd",
        "KKKKd",
        "sssdd",
    ]
    fist_cols = {"r": mix(P.skin.mid, P.ambio.flame, 0.4), "k": P.skin.tan, "K": P.skin.deep,
                 "s": P.skin.warm, "d": P.skin.tan}
    for x, y, lean in ((8, 104, 1), (22, 112, -1), (66, 100, 1), (128, 106, -1), (150, 98, 0),
                       (210, 106, 1), (258, 102, 1), (290, 108, 0), (310, 114, -1), (236, 110, 0)):
        for t in range(3):                                        # forearm, 3px thick
            arms.line(x + t, y + 22, x + t + lean * 3, y + 2, mid_col)
        fists.grid(fist_rows, x + lean * 3 - 1, y - 3, fist_cols)
    rim(mid, mix(mid_col, P.ambio.flame, 0.45))
    rim(arms, mix(mid_col, P.ambio.flame, 0.45))
    fists.outline(OUTLINE)
    tnear = c.layer("torch-near-glow")
    tpole = c.layer("torch-near-pole")
    tflame = c.layer("torch-near-flame")
    torch(tnear, tpole, tflame, 172, 102, 26, 5)
    torch(tnear, tpole, tflame, 46, 98, 28, -5)

    # foreground: two protesters seen from behind carry the card
    fist = clench(actor("armup", "92x132"))          # espresso drew an open palm: close it
    torch_w = actor("torch", "92x132")
    put(c, torch_w, 252, 196, "protester-torch")
    put(c, fist, 98, 198, "protester-fist")

    # nearest heads, cut by the frame: the darkest value of the card
    near = c.layer("crowd-near")
    for x, y, r in ((-2, 172, 16), (180, 176, 14), (318, 170, 15)):
        near.ellipse(x, y, r, r + 1, OUTLINE)
        near.rect(x - r - 10, y + r - 2, 2 * r + 20, 12, OUTLINE)
    rim(near, mix(OUTLINE, P.ambio.flame, 0.3), 1)
    for (x, y) in list(near.px):              # light the shoulders too so they read as heads, not holes
        if (x - 1, y) not in near.px or (x + 1, y) not in near.px:
            if near.px[(x, y)] == OUTLINE and y < 172:
                near.px[(x, y)] = mix(OUTLINE, P.ambio.flame, 0.3)
    hair = mix(OUTLINE, P.earth.leather, 0.5)
    for x, y, r in ((-2, 172, 16), (180, 176, 14), (318, 170, 15)):
        near.ellipse(x - 2, y - 2, r - 5, r - 4, hair)            # hair catches a little warm light
    return c


# ------------------------------------------------------------------------------------------------
# crisis-people-high: high expectations (the treasury door and a queue out of frame)
# ------------------------------------------------------------------------------------------------
def people_high():
    rnd = random.Random(31)
    c = Canvas(W, H)
    # a bright late-morning sky down the street (the lightest value)
    sky = c.layer("sky")
    bands(sky, 0, 0, W, 110, [P.sky.spring, mix(P.sky.spring, P.sky.spring_light, 0.5), P.sky.spring_light])
    clouds = c.layer("clouds")
    clouds.ellipse(250, 16, 26, 5, P.sky.winter_light).ellipse(290, 26, 18, 4, P.sky.winter_light)
    clouds.ellipse(206, 30, 14, 3, P.sky.winter_light)

    # the street recedes to the right: far-side houses in perspective (base and eaves converge)
    def street_y(x, near, far):
        t = (x - 120) / 200
        return round(near + (far - near) * t)

    houses = c.layer("street-houses")
    hcols = [P.earth.parchment, P.stone.chalk, P.earth.tan, P.earth.parchment_light, P.stone.chalk,
             P.earth.tan, P.earth.parchment]
    roofs = [P.terrazone.hartmark, P.terrazone.lowmere, P.warm.terracotta, P.terrazone.hartmark,
             P.terrazone.lowmere, P.warm.terracotta, P.terrazone.hartmark]
    xs = [120, 164, 200, 230, 256, 278, 298, 322]
    tops = {}
    for i in range(len(xs) - 1):
        x0, x1 = xs[i], xs[i + 1]
        b0, b1 = street_y(x0, 132, 106), street_y(x1, 132, 106)
        t0, t1 = street_y(x0, 34, 70) - (6 if i % 2 else 0), street_y(x1, 34, 70) - (6 if i % 2 else 0)
        tops[i] = (t0, t1)
        houses.poly([(x0, t0), (x1, t1), (x1, b1), (x0, b0)], hcols[i])
        rh = max(4, (b0 - t0) // 5)
        houses.poly([(x0 - 1, t0 + 1), (x0 + 2, t0 - rh), (x1 + 1, t1 - rh), (x1 + 1, t1 + 1)], roofs[i])
        houses.line(x0, t0 + 1, x0, b0, darker(hcols[i], 0.8))
    houses.shade()
    hw = c.layer("street-windows")
    for i in range(len(xs) - 1):
        x0, x1 = xs[i], xs[i + 1]
        w = x1 - x0
        for fx in (0.25, 0.65):
            wx = x0 + int(w * fx)
            b = street_y(wx, 132, 106)
            t = street_y(wx, 34, 70) - (6 if i % 2 else 0)
            hgt = b - t
            ww, wh = max(2, w // 6), max(3, hgt // 7)
            for fy in (0.22, 0.52):
                hw.rect(wx, t + int(hgt * fy), ww, wh, P.earth.dark)
        dx = x0 + int(w * 0.45)                                      # a door at street level
        b = street_y(dx, 132, 106)
        hgt = b - (street_y(dx, 34, 70) - (6 if i % 2 else 0))
        hw.rect(dx, b - max(4, hgt // 4), max(2, w // 6), max(4, hgt // 4), P.earth.brown)
    houses.outline(darker(P.earth.oak, 0.7))

    # the street itself: pale flagstones, ruts converging to the right
    street = c.layer("street")
    street.poly([(120, 132), (320, 106), (320, 180), (0, 180), (0, 150), (120, 140)], P.earth.tan)
    street.poly([(130, 140), (320, 110), (320, 116), (150, 146)], P.earth.parchment)
    for k in range(6):
        y0 = 146 + k * 7
        street.line(120 + k * 4, y0, 320, 112 + k * (6 + k), mix(P.earth.tan, P.earth.oak, 0.6))
    confetti = c.layer("old-festival-litter")
    for _ in range(28):
        x, y = rnd.randint(120, 318), rnd.randint(140, 178)
        confetti.dot(x, y, rnd.choice((P.terrazone.hartmark, P.terrazone.franiona, P.terrazone.lowmere)))
    confetti.grid(["hhh.", ".hh.", "..h."], 214, 172, {"h": darker(P.terrazone.hartmark, 0.85)})   # fallen pennant
    confetti.grid([".fff", ".ff.", ".f.."], 286, 160, {"f": darker(P.terrazone.franiona, 0.85)})

    # the treasury on the left: heavy dark stone, carved orb above a great iron-bound door
    st = P.stone.dark
    tre = c.layer("treasury-wall")
    tre.rect(0, 0, 134, 152, st)
    for y in range(0, 150, 9):                                     # stone courses
        off = 0 if (y // 9) % 2 else 9
        for x in range(-9 + off, 134, 18):
            tre.rect(x + 1, y + 1, 16, 7, mix(st, P.stone.mid, 0.35))
    tre.rect(128, 0, 6, 152, darker(st, 0.8))                       # corner in shade
    tre.rect(126, 0, 2, 152, mix(st, P.stone.mid, 0.6))             # corner quoin edge
    tre.rect(0, 146, 134, 6, darker(st, 0.75))                      # plinth
    tre.keep_only(0, 0, 134, 152)
    tre.outline(OUTLINE)
    col = c.layer("treasury-pillars")
    for x in (14, 98):
        col.rect(x, 18, 12, 128, P.stone.mid).rect(x, 18, 3, 128, P.stone.light)
        col.rect(x + 9, 18, 3, 128, darker(P.stone.mid, 0.85))
        col.rect(x - 2, 14, 16, 5, P.stone.light).rect(x - 2, 142, 16, 5, P.stone.mid)
    col.rect(10, 8, 106, 7, P.stone.light).rect(10, 8, 106, 1, P.stone.chalk)        # lintel
    col.shade().outline()
    emb = c.layer("treasury-orb-emblem")
    emb.ellipse(63, 24, 8, 8, P.stone.mid).ellipse(63, 24, 5, 5, P.warm.orb_dim)
    emb.ellipse(62, 23, 2, 2, P.warm.orb)
    emb.rect(55, 30, 17, 3, P.stone.light)
    emb.outline()
    # the great door stands open: a pale, near-empty vault behind the keeper (his dark coat reads
    # against it, the strongest light/dark contrast of the card)
    vault = c.layer("vault-inside")
    vault.rect(32, 44, 62, 100, P.stone.chalk)
    vault.ellipse(63, 46, 31, 12, P.stone.chalk)
    vault.rect(32, 34, 62, 18, P.stone.pale)
    vault.ellipse(63, 46, 31, 12, P.stone.pale).rect(32, 46, 62, 6, P.stone.pale)
    vault.rect(32, 132, 62, 12, P.earth.parchment)
    for y in (62, 80, 98, 116):
        vault.rect(40, y, 46, 2, P.stone.light).rect(40, y + 2, 46, 1, P.stone.mid)     # empty shelves
    for x in (40, 84):
        vault.rect(x, 58, 2, 74, P.stone.light)
    shelf_orb = c.layer("vault-last-orb")         # the last orb left: dim, with a faint warm halo
    shelf_orb.ellipse(76, 77, 3, 3, P.warm.orb_dim)
    shelf_orb.dot(75, 76, P.warm.orb).dot(76, 76, P.warm.orb_deep).dot(75, 77, P.warm.orb_deep)
    shelf_orb.outline(P.warm.orb_glow)
    shelf_orb.rect(72, 80, 9, 1, P.stone.light)                    # sitting on the shelf
    door = c.layer("treasury-door")
    door.poly([(32, 36), (41, 44), (41, 138), (32, 145)], P.earth.leather)           # leaves swung in
    door.poly([(94, 36), (85, 44), (85, 138), (94, 145)], darker(P.earth.leather, 0.85))
    for y in (62, 92, 122):
        door.rect(32, y, 9, 2, P.stone.black).rect(85, y, 9, 2, P.stone.black)      # iron bands
    door.rect(37, 96, 2, 6, P.warm.orb_deep).rect(87, 96, 2, 6, P.warm.orb_deep)     # ring pulls
    door.shade().outline()
    steps = c.layer("treasury-steps")
    steps.rect(24, 144, 80, 4, P.stone.light).rect(18, 148, 92, 4, P.stone.mid)
    steps.rect(24, 144, 80, 1, P.stone.chalk)
    steps.shade().outline()

    # festival garlands from last month, still strung across the street, faded and drooping
    gar = c.layer("garland-strings")
    pen = c.layer("garland-pennants")
    fade = lambda col: mix(col, P.stone.chalk, 0.35)
    pcols = [fade(P.terrazone.hartmark), fade(P.terrazone.franiona), fade(P.terrazone.lowmere)]
    for (x0, y0), (x1, y1), sag in (((126, 12), (318, 58), 22), ((126, 40), (300, 74), 14),
                                    ((0, 6), (126, 12), 12)):
        n = int(abs(x1 - x0))
        prev = None
        for i in range(0, n + 1, 1):
            t = i / n
            x = round(x0 + (x1 - x0) * t)
            y = round(y0 + (y1 - y0) * t + sag * 4 * t * (1 - t))
            gar.dot(x, y, P.earth.dark)
            if i % 9 == 4 and 0 < t < 1:
                k = (i // 9) % 3
                if rnd.random() < 0.12:                            # one or two have torn loose
                    pen.line(x, y + 1, x + 1, y + 7, pcols[k])
                    continue
                pen.grid(["ppppp", ".ppp.", ".pp..", "..p.."], x - 2, y + 1, {"p": pcols[k]})
    pen.outline(darker(P.earth.oak, 0.6))
    wreath = c.layer("door-wreath-wilted")
    wreath.ellipse(63, 36, 9, 4, P.green.greywood, fill=False)
    for x, y in ((55, 36), (60, 39), (66, 39), (71, 36), (63, 32)):
        wreath.dot(x, y, fade(P.season.leaf_orange))
    wreath.line(63, 40, 62, 46, fade(P.terrazone.hartmark)).line(64, 40, 66, 45, fade(P.terrazone.hartmark))

    # the queue: behind last month's festival rope, from the keeper's desk to the right and out of
    # the frame down the street. Sizes shrink with distance; the rope's hanging cloths hide the
    # queue below the waist (the espresso figures are half-length "holding out" poses).
    def ground(x):                         # where the queue stands
        return 170 - (x - 150) * 0.29

    def tall(x):                           # a full person's height at that depth
        return 110 - (x - 150) * 0.4

    def rope(x):
        return ground(x) - tall(x) * 0.42

    names = [n for n in ("scroll", "weaver", "child", "q1", "hand", "q2", "q3", "bowl")
             if (ESP / f"{n}.svg").exists()]
    slots = [330, 322, 313, 303, 292, 280, 266, 250, 232, 212, 190]
    for i, x in enumerate(slots):            # far to near
        for k in range(len(names)):          # next figure that converts cleanly at this size
            name = names[(len(slots) - 1 - i + k) % len(names)]
            h = tall(x) * 0.55 * (0.78 if name == "child" else 1.0)
            size = f"{int(h * 1.05)}x{int(h)}"
            spr = actor(name, size, flip=(i % 4 != 1))    # one in four turns to talk to the one behind
            if spr is not None:
                break
        put(c, spr, x, int(rope(x) + tall(x) * 0.12), f"queue-{i:02d}-{name}")
    posts = c.layer("festival-rope-posts")
    cloth = c.layer("festival-rope-cloths")
    rp = c.layer("festival-rope")
    pts = [150, 196, 238, 272, 298, 318, 336]
    ccols = [fade(P.terrazone.lowmere), fade(P.terrazone.franiona), fade(P.terrazone.hartmark)]
    for k, (x0, x1) in enumerate(zip(pts, pts[1:])):
        for x in range(x0, x1):
            top, bot = round(rope(x)), round(ground(x)) - 3
            sag = round(3 * 4 * ((x - x0) / (x1 - x0)) * (1 - (x - x0) / (x1 - x0)) * tall(x) / 110)
            scallop = 2 if ((x - x0) // 4) % 2 else 0
            col = ccols[k % 3]
            cloth.rect(x, top + sag, 1, bot - top - sag - scallop, col)
            cloth.dot(x, top + sag, darker(col, 0.8))
            if (x - x0) % 7 == 3:
                cloth.rect(x, top + sag + 2, 1, bot - top - sag - scallop - 3, darker(col, 0.88))   # folds
            rp.dot(x, top + sag - 1, P.earth.leather)
    cloth.outline(darker(P.earth.oak, 0.6))
    for x in pts:
        top, bot = round(rope(x)), round(ground(x))
        w = 3 if x < 220 else 2
        posts.rect(x - 1, top - 3, w, bot - top + 3, P.earth.wood).rect(x - 1, top - 3, 1, bot - top + 3, P.earth.oak)
        posts.rect(x - 2, top - 4, w + 2, 2, P.earth.brown)
    posts.outline()

    # the first in line, cut by the frame: an empty bowl held out to the keeper
    first = despeck(actor("bowl", "76x100", flip=True), {"shirt", "headscarf", "skirt"})
    put(c, first, 152, 192, "first-in-line-bowl")

    # keeper at a tiny desk, half-buried in petitions (desk drawn in front of him);
    # falls back to the existing scholar figure when the espresso keeper is missing
    if (ESP / "keeper.svg").exists():
        keeper = despeck(actor("keeper", "70x76"), {"robe", "sleeve", "robe fold"})
    else:
        keeper = actor("keeper", "64x96", src=ROOT / "sprites" / "batch10" / "body" / "scholar.svg")
    put(c, keeper, 54, 158, "treasury-keeper")
    desk = c.layer("tiny-desk")
    desk.rect(40, 150, 46, 5, P.earth.wood).rect(40, 150, 46, 1, P.earth.oak)
    desk.rect(42, 155, 3, 20, P.earth.brown).rect(81, 155, 3, 20, P.earth.brown)
    desk.rect(44, 155, 38, 3, darker(P.earth.wood, 0.85))
    desk.shade().outline()
    papers = c.layer("petition-pile")
    for x, y, w, h in ((40, 142, 14, 8), (42, 136, 12, 6), (41, 131, 13, 5), (43, 127, 11, 4),
                       (72, 144, 14, 6), (74, 139, 10, 5)):
        papers.rect(x, y, w, h, P.earth.parchment_light).rect(x, y + h - 1, w, 1, P.earth.tan)
    for x, y in ((44, 133), (46, 138), (76, 141), (44, 145)):
        papers.rect(x, y, 7, 1, P.stone.light)
    papers.rect(56, 145, 14, 5, P.earth.leather).rect(57, 145, 12, 1, P.earth.parchment)  # the open ledger
    papers.rect(62, 145, 1, 5, P.earth.dark)
    papers.rect(87, 146, 3, 4, P.stone.black).rect(88, 142, 1, 4, P.stone.bone)           # ink pot + quill
    papers.outline()
    heap = c.layer("petition-heap")                       # bundles of unread petitions on the floor
    for x, y, w in ((8, 166, 36), (12, 160, 30), (16, 154, 24), (96, 168, 16), (98, 162, 12)):
        heap.rect(x, y, w, 6, P.earth.parchment)
        for k in range(x + 2, x + w - 2, 6):
            heap.rect(k, y, 4, 6, P.earth.parchment_light).rect(k + 1, y + 1, 2, 1, P.stone.chalk)
        heap.rect(x, y + 5, w, 1, P.earth.tan)
    for x in (14, 26, 38, 102):
        heap.rect(x, 154 if x < 90 else 162, 1, 18, P.terrazone.hartmark)    # red tape around the bundles
    heap.outline()
    fallen = c.layer("petitions-fallen")
    for x, y, r in ((40, 172, 0), (100, 176, 1), (24, 164, 1), (110, 166, 0)):
        fallen.rect(x, y, 9, 4 + r, P.earth.parchment_light).rect(x, y, 9, 1, P.stone.chalk)
    fallen.grid(["ss..", "sss.", ".sss", "..ss"], 104, 156, {"s": P.earth.parchment_light})   # sliding sheet
    fallen.outline()
    return c


if __name__ == "__main__":
    which = sys.argv[1:] or ["low", "high"]
    if "low" in which:
        print(people_low().save(OUT / "crisis-people-low.svg"))
    if "high" in which:
        print(people_high().save(OUT / "crisis-people-high.svg"))
