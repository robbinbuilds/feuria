"""portraits-3: the twelve ambitious Feurians (64x64) for Feuria.

espresso face prompt -> pixel_scene.py --portrait --fit contain --size 64x64 (work/<name>.px.svg),
then a small Ambio spark pin is added in code as its own layer "ambio-spark" (out/<name>.svg).
Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/portraits/portraits-3.py [name ...]
Without names it does all twelve; espresso drafts in work/ are reused unless --fresh.
--spark-only skips espresso and pixel_scene and only re-applies the spark pins.
"""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PY = str(ROOT / "feuria_art/.venv/bin/python")
TOOLS = ROOT / "feuria_art/tools"
WORK = ROOT / "feuria_art/work/portraits/portraits-3"
OUT = ROOT / "feuria_art/out/portraits"
PAL = json.loads((ROOT / "feuria_art/style/palette.json").read_text())
FLAME, CORE = PAL["ambio"]["flame"], PAL["ambio"]["flame_core"]
OUTLINE = "#222020"
sys.path.insert(0, str(TOOLS))
from pixl import _path, darker, lighter, mix  # noqa: E402

HEAD = ("head and shoulders portrait of {look}, facing three-quarters toward the viewer, "
        "eager lively bright-eyed expression with a small hopeful smile, calm, "
        "simple flat shapes, earthy colors, plain white background")

LOOKS = {
    "portrait-ysolde":
        "a soot-smudged woman of thirty, an inventor, auburn hair tied back, brass goggles pushed up "
        "on her forehead, a brown leather work jacket, the head of a small young green drake peeking in "
        "beside her shoulder",
    "portrait-maud":
        "a strong ferrywoman of fifty, wet dark grey hair, a dark olive oilskin coat, a coil of thick "
        "hemp rope over one shoulder",
    "portrait-sela-brightwater":
        "a young woman of twenty-five, a crystal cutter, light brown hair in a bun, both eyes visible, "
        "a single small brass jeweller's loupe tube fixed over her right eye only, a slate blue work smock "
        "with a chest pocket holding fine thin metal tools",
    "portrait-ansel-brook":
        "a man of forty, a miller, wind-blown sandy hair dusted white with flour, a cream shirt and wheat "
        "gold vest, holding up beside his face a small wooden toy windmill with four white cloth sails",
    "portrait-tamsin-reed":
        "a sharp-featured woman of thirty-five, an ember trader, black hair, a dark red coat with a "
        "thick fur-trimmed collar, holding a notched wooden tally stick, warm orange glow lighting "
        "her face from below",
    "portrait-keth-arden":
        "a thin man of thirty, a tinkerer, wild messy dark brown hair, a miner's lamp on a leather "
        "headband, a grey work shirt, rolled paper drawings tucked under his arm",
    "portrait-petra-lind":
        "a woman of forty-five, a shipwright, short grey hair, a carpenter's pencil behind her ear, "
        "a brown canvas work coat with pale wood shavings on her shoulders",
    "portrait-joss-marrow":
        "a young man of twenty, a signaller, short tousled brown hair, squinting as if looking at a "
        "far hill, a green tunic with small red and yellow signal flags tucked in his belt",
    "portrait-idony-vale":
        "a woman of sixty, an alchemist, grey hair pinned up, a stained brown apron, holding up a "
        "round glass flask with a small pale blue crystal growing inside",
    "portrait-berrin-holt":
        "a stooped man of fifty, a clerk, thinning grey hair, a dark brown coat with ink-stained white "
        "cuffs, clutching a thick leather-bound book tightly to his chest",
    "portrait-lysa-thorne":   # draft v1 kept (calmer face); the wagon wheel is drawn in code (WHEEL)
        "a woman of thirty, a teacher, dark brown hair with white chalk dust in it, a teal dress, "
        "a leather satchel strap with small slate boards, a large wooden wagon wheel behind her",
    "portrait-corin-ash":   # v3 draft: no telescope (it read as a club); the sighting tube + chain loop are code
        "a sunburnt man of forty, a land surveyor, short dark brown hair, thick dark eyebrows, dark eyes, "
        "red-tanned cheeks, a dark green wool coat over a cream linen shirt, an iron measuring chain looped "
        "over his shoulder",
}

# Spark pin: (x, y) of the top-left of a 2x3 pin (core over flame, with 1px dark rim where it
# sits on light cloth). Placed on the collar / chest of each figure after looking at the renders.
SPARK = {
    "portrait-ysolde": (22, 54),
    "portrait-maud": (30, 52),
    "portrait-sela-brightwater": (22, 54),
    "portrait-ansel-brook": (22, 54),
    "portrait-tamsin-reed": (22, 54),
    "portrait-keth-arden": (22, 54),
    "portrait-petra-lind": (22, 54),
    "portrait-joss-marrow": (22, 54),
    "portrait-idony-vale": (49, 50),
    "portrait-berrin-holt": (22, 54),
    "portrait-lysa-thorne": (22, 54),
    "portrait-corin-ash": (45, 48),
}


def spark_layer(x, y):
    """A tiny flame pin: a flame_core tip over a 2x2 flame body, charcoal rim (tip corner left open)."""
    pix = {(x + 1, y): CORE, (x, y + 1): FLAME, (x + 1, y + 1): FLAME, (x, y + 2): FLAME, (x + 1, y + 2): FLAME}
    rim = {(px + dx, py + dy) for (px, py) in pix for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))}
    rim = {q for q in rim if q not in pix and 0 <= q[0] < 64 and 0 <= q[1] < 64} - {(x, y)}
    parts = []
    for color, cells in ((OUTLINE, sorted(rim)), (FLAME, [p for p, c in pix.items() if c == FLAME]),
                         (CORE, [p for p, c in pix.items() if c == CORE])):
        d = "".join(f"M{a} {b}h1v1h-1z" for a, b in cells)
        parts.append(f'<path data-tone="{color}" fill="{color}" d="{d}"/>')
    return '<g id="ambio-spark">' + "".join(parts) + "</g>"


def wagon_wheel(cx=52, cy=26, r=14):
    """Lysa's wagon wheel, drawn behind her: 2px oak rim, 8 spokes, hub, charcoal outline, shade lower-right."""
    import math
    wood, shade, hub = PAL["earth"]["wood"], PAL["earth"]["brown"], PAL["earth"]["leather"]
    pix = {}
    for y in range(64):
        for x in range(64):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if r - 2 <= d < r:
                lower_right = (x - cx) + (y - cy) > r * 0.6
                pix[(x, y)] = shade if lower_right else wood
            elif d < 2.2:
                pix[(x, y)] = hub
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        for t in range(3, (r - 2) * 4):
            x, y = int(cx + math.cos(a) * t / 4), int(cy + math.sin(a) * t / 4)
            if 0 <= x < 64 and 0 <= y < 64 and (x, y) not in pix:
                pix[(x, y)] = wood
    rim = {(x + dx, y + dy) for (x, y) in pix for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))}
    for q in rim - set(pix):
        if 0 <= q[0] < 64 and 0 <= q[1] < 64:
            pix[q] = OUTLINE
    out = ['<g id="wagon-wheel">']
    for color in sorted(set(pix.values())):
        out.append(f'<path data-tone="{color}" fill="{color}" d="{_path([p for p, c in pix.items() if c == color])}"/>')
    return "".join(out) + "</g>"


# Code-drawn layers that go BEHIND the espresso figure (first child of the root group).
BEHIND = {"portrait-lysa-thorne": wagon_wheel}


RECT = re.compile(r"M(-?\d+) (-?\d+)h(\d+)v(\d+)h-\d+z")
PATH = re.compile(r'(<path[^>]*?\sd=")([^"]*)("[^>]*/>)')


def drop_specks(src, min_size=6):
    """Remove tiny islands (< min_size pixels, 8-connected over all layers) left by the pixelizer."""
    cells = {}
    for m in PATH.finditer(src):
        for a, b, w, h in RECT.findall(m.group(2)):
            for yy in range(int(b), int(b) + int(h)):
                for xx in range(int(a), int(a) + int(w)):
                    cells[(xx, yy)] = 1
    drop, seen = set(), set()
    for start in cells:
        if start in seen:
            continue
        comp, stack = [], [start]
        seen.add(start)
        while stack:
            px, py = stack.pop(); comp.append((px, py))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    q = (px + dx, py + dy)
                    if q in cells and q not in seen:
                        seen.add(q); stack.append(q)
        if len(comp) < min_size:
            drop.update(comp)
    if not drop:
        return src

    def fix(m):
        keep = [(xx, yy) for a, b, w, h in RECT.findall(m.group(2))
                for yy in range(int(b), int(b) + int(h)) for xx in range(int(a), int(a) + int(w))
                if (xx, yy) not in drop]
        return m.group(1) + _path(keep) + m.group(3) if keep else ""
    return PATH.sub(fix, src)


def _cells(d):
    return [(xx, yy) for a, b, w, h in RECT.findall(d)
            for yy in range(int(b), int(b) + int(h)) for xx in range(int(a), int(a) + int(w))]


def patch(src, name, layer, color, cells):
    """Repaint pixels by hand: take them out of every path, add them to layer <name>_<layer>.
    color may be a hex or 'layer:<part>' to borrow the first fill of another part (e.g. the skin)."""
    if color.startswith("layer:"):
        g = src.index(f'<g id="{name}_{color[6:]}"')
        color = re.search(r'fill="(#[0-9a-fA-F]{6})"', src[g:]).group(1)
    cells = set(cells)

    def fix(m):
        keep = [c for c in _cells(m.group(2)) if c not in cells]
        return m.group(1) + _path(keep) + m.group(3) if keep else ""
    src = PATH.sub(fix, src)
    j = src.index(">", src.index(f'<g id="{name}_{layer}"')) + 1
    return src[:j] + f'<path data-tone="fix" fill="{color}" d="{_path(sorted(cells))}"/>' + src[j:]


BONE, PUPIL = PAL["stone"]["bone"], PAL["earth"]["darkest"]
sys.path.insert(0, str(TOOLS))
FILL_D = re.compile(r'fill="(#[0-9a-fA-F]{6})"[^>]*?\sd="([^"]*)"|\sd="([^"]*)"[^>]*?fill="(#[0-9a-fA-F]{6})"')


def grid(src):
    """{(x, y): (layer, colour)} of the topmost pixel, layer = the innermost <g id>."""
    out, stack = {}, []
    for m in re.finditer(r'<g id="([^"]*)"|</g>|<path[^>]*/>', src):
        tok = m.group(0)
        if m.group(1) is not None:
            stack.append(m.group(1))
        elif tok == "</g>":
            stack and stack.pop()
        else:
            f = FILL_D.search(tok)
            col, d = (f.group(1), f.group(2)) if f.group(1) else (f.group(4), f.group(3))
            for c in _cells(d):
                out[c] = (stack[-1].split("_")[-1] if stack else "", col.lower())
    return out


def pick(layer=None, colours=(), box=(0, 0, 64, 64), extra=(), skip=()):
    """Cell selector for PATCHES: every pixel of <layer> (any layer if None) whose colour is in <colours>
    inside box (x0, y0, x1, y1 exclusive), plus <extra>, minus <skip>. Evaluated on the current file."""
    cols = {c.lower() for c in colours}

    def sel(src):
        x0, y0, x1, y1 = box
        got = {c for c, (l, col) in grid(src).items()
               if (layer is None or l == layer) and (not cols or col in cols) and x0 <= c[0] < x1 and y0 <= c[1] < y1}
        return (got | set(extra)) - set(skip)
    return sel


def row(y, *xs):
    return [(x, y) for x in xs]


# Hand fixes after looking at the renders (art-director round 2). Each entry: (layer, colour, cells),
# where cells is a list or a pick(...) selector. Applied in order, after drop_specks.
SKIN_A, SKIN_B, SKIN_C = "#e8a16a", "#e9b28c", "#f5c29f"
ROSE, RUSSET, TAN = PAL["sky"]["autumn_rose"], PAL["warm"]["russet"], PAL["skin"]["tan"]
PATCHES = {
    # Ansel: face was nearly blank (dot eyes, no brows/mouth) and the right half of the hair was skin-tan.
    "portrait-ansel-brook": [
        ("hair", darker("#c7ab80"), pick("hair", ["#c99470"])),           # tan half -> shaded blond
        ("hair", "#c7ab80", pick("hair", ["#e9b28c"])),                   # skin-pink streak -> blond
        ("nose", SKIN_A, row(31, 26, 27, 28, 29, 30) + row(32, 26, 27, 28, 29)   # old smeared mouth
         + row(20, 31, 32, 33) + row(22, 24, 31, 32)),                    # old dot eyes / cheek blot
        ("eyebrow", darker(darker("#c7ab80")), row(19, 23, 24, 25, 26) + row(19, 30, 31, 32, 33)),
        ("eye", BONE, [(24, 22), (31, 22)]),
        ("eye", PUPIL, [(25, 22), (25, 23), (32, 22), (32, 23)]),
        ("mouth", TAN, [(26, 30), (30, 30)]),                             # corners up: a small smile
        ("mouth", RUSSET, row(31, 27, 28, 29)),
    ],
    # Joss: a diagonal jaw line + black speckles read as a scar / dirt on his cheek.
    "portrait-joss-marrow": [
        ("neck", SKIN_C, pick("neck", ["#bf977c"], (28, 31, 38, 42))),
        ("neck", SKIN_C, [(26, 34), (27, 36), (36, 41)]),
        ("neck", SKIN_C, pick("neck", ["#bf977c"], (24, 33, 29, 39))),
        ("neck", "#bf977c", row(39, 37, 38, 39, 40, 41, 42) + row(40, 38, 39, 40, 41)),  # soft under-chin shade
    ],
    # Berrin: the inverted-V frown line and heavy lid made him glum; open the eye, give him a small smile,
    # and take out the old book sliver (a proper book is drawn on top in code).
    "portrait-berrin-holt": [
        ("face", SKIN_B, pick("mouth")),
        ("face", SKIN_B, [(39, 26), (40, 26), (38, 27), (41, 27), (42, 27), (37, 28), (37, 29), (36, 30),
                          (36, 31)] + row(20, 39, 40, 41, 42)),
        ("eye", BONE, [(38, 21)]),
        ("mouth", "#b58a6d", [(39, 27), (44, 27)]),
        ("mouth", ROSE, row(28, 40, 41, 42, 43)),
        ("coat-sleeve", "#5f432f", pick("book-page")),
        ("coat-sleeve", "#5f432f", pick("book-cover", box=(0, 0, 64, 60))),
        ("coat-sleeve", "#4a3424", pick("book-cover", box=(0, 60, 64, 64))),
    ],
    # Corin (v3 draft): thin the brows, open the eyes, calm the orange nose block and the red mouth,
    # turn the brown half of the coat into green shade and close the shirt so he never reads shirtless.
    "portrait-corin-ash": [
        ("forehead", SKIN_A, pick("eyebrow", box=(0, 21, 64, 22))),
        ("eye", BONE, [(26, 23), (28, 23), (35, 23), (37, 23)]),
        ("eye", PUPIL, [(27, 23), (36, 23)]),
        ("nose", SKIN_A, pick("nose")),
        ("nose", "#b47d52", [(33, 25), (33, 26), (34, 27), (30, 28), (33, 28)]),
        ("forehead", SKIN_A, pick("mouth")),                              # the red pout -> a small smile
        ("mouth", RUSSET, row(32, 30, 31, 32, 33)),
        ("mouth", ROSE, row(33, 31, 32)),
        ("mouth", TAN, [(29, 31), (34, 31)]),
        ("coat", "#3d4629", pick("coat", ["#4e3c30"])),
        ("coat", PAL["green"]["forest_dark"], pick("coat", ["#3c2e25"])),
        ("shirt", "#efe3c8", pick("neck", ["#e8a16a"], (0, 47, 64, 64))),
        ("shirt", "#bab19c", pick("neck", ["#b47d52"], (0, 47, 64, 64))),
    ],
    # Tamsin: the left eye was a solid 4x2 dark bar and the right a dark diamond (a wink / black eyes),
    # and the open pink mouth made her look sly. Both eyes bone + 2px pupil on the same rows, the raised
    # brow peak flattened, and the mouth closed to a short, slightly lifted line.
    "portrait-tamsin-reed": [
        ("face", SKIN_C, pick("eye", extra=[(36, 23)])),                         # clear both old eyes
        ("face", SKIN_C, pick("mouth", extra=[(34, 32), (38, 30)])),             # open mouth + dark dots
        ("face", "#bf977c", row(19, 37, 38, 39) + row(22, 37, 38, 39)),         # brow peak off; right lid
        ("eye", BONE, [(27, 23), (29, 23), (37, 23), (39, 23)]),
        ("eye", PUPIL, [(28, 23), (28, 24), (38, 23), (38, 24)]),
        ("mouth", RUSSET, row(32, 32, 33, 34)),
        ("mouth", TAN, [(31, 31), (35, 31)]),                                   # corners up a touch
    ],
}


def pixels_layer(lid, pix, rim=True):
    """One code-drawn layer from {(x, y): colour}; rim=True adds a 1px charcoal outline around it."""
    pix = dict(pix)
    if rim:
        ring = {(x + dx, y + dy) for (x, y) in pix for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))}
        for q in ring - set(pix):
            if 0 <= q[0] < 64 and 0 <= q[1] < 64:
                pix[q] = OUTLINE
    out = [f'<g id="{lid}">']
    for color in sorted(set(pix.values())):
        out.append(f'<path data-tone="{color}" fill="{color}" d="{_path([p for p, c in pix.items() if c == color])}"/>')
    return "".join(out) + "</g>"


def signal_flags():
    """Joss: three small plain signal flags on dark-wood staffs, tucked at his lower-left belt."""
    staff = PAL["earth"]["dark"]
    flags = [(6, 50, PAL["warm"]["ember"]), (11, 46, PAL["terrazone"]["franiona"]),
             (16, 49, PAL["terrazone"]["lowmere_trim"])]
    out = ['<g id="signal-flags">']
    for i, (sx, top, col) in enumerate(flags):
        pix = {(sx, y): staff for y in range(top - 1, 59)}
        for x in range(sx + 1, sx + 4):
            for y in range(top, top + 4):
                pix[(x, y)] = darker(col) if (x == sx + 3 or y == top + 3) else col   # shade lower-right
        out.append(pixels_layer(f"signal-flag-{i + 1}", pix))
    return "".join(out) + "</g>"


def clerk_book():
    """Berrin: a thick leather-bound book (14x8) held against his chest, cream page edge, charcoal rim."""
    cover, x0, y0 = PAL["terrazone"]["hartmark"], 27, 49
    pix = {}
    for x in range(x0, x0 + 14):
        for y in range(y0, y0 + 8):
            if y >= y0 + 6:                                   # page block along the bottom
                pix[(x, y)] = PAL["earth"]["parchment_light"] if y == y0 + 6 else PAL["earth"]["parchment"]
            elif x >= x0 + 12:                                # page edge on the right (three-quarter view)
                pix[(x, y)] = PAL["earth"]["parchment_light"] if (y - y0) % 2 == 0 else PAL["earth"]["parchment"]
            elif x <= x0 + 1:                                 # spine
                pix[(x, y)] = darker(cover)
            else:
                pix[(x, y)] = lighter(cover) if y == y0 else cover
    gold = PAL["terrazone"]["hartmark_trim"]
    for y in (y0 + 1, y0 + 4):                                # raised bands on the spine
        pix[(x0, y)] = pix[(x0 + 1, y)] = gold
    for x, y in ((x0 + 10, y0), (x0 + 11, y0), (x0 + 11, y0 + 1),          # brass corner pieces
                 (x0 + 10, y0 + 5), (x0 + 11, y0 + 5), (x0 + 11, y0 + 4)):
        pix[(x, y)] = gold
    pix[(x0 + 12, y0 + 6)] = pix[(x0 + 13, y0 + 6)] = PAL["earth"]["parchment"]
    return pixels_layer("clerk-book", pix)


def sighting_tube():
    """Corin: a small brass sighting tube (3x8) clipped upright on his coat, glass at the top."""
    brass = PAL["terrazone"]["hartmark_trim"]
    pix = {}
    for y in range(45, 53):
        for x in range(51, 54):
            pix[(x, y)] = lighter(brass) if x == 51 else (darker(brass) if x == 53 else brass)
    for x in range(51, 54):                                   # end rings
        pix[(x, 45)] = pix[(x, 52)] = darker(darker(brass))
        pix[(x, 48)] = darker(brass)
    pix[(52, 44)] = PAL["aether"]["glow"]                     # lens glint
    return pixels_layer("sighting-tube", pix)


def chain_loop():
    """Corin: a 1px iron measuring-chain loop hanging from his right shoulder (alternating link tones)."""
    import math
    pts, out = [], {}
    for k in range(0, 360, 4):
        a = math.radians(k)
        pts.append((round(12 + 4.6 * math.cos(a)), round(51 + 3.6 * math.sin(a))))
    pts += [(16, 47 - t) for t in range(0, 3)] + [(17, 44), (18, 43)]          # strand up to the shoulder
    for i, p in enumerate(dict.fromkeys(pts)):
        out[p] = PAL["stone"]["pale"] if i % 2 == 0 else PAL["stone"]["mid"]
    return pixels_layer("measuring-chain-loop", out, rim=False)


def ember_charm():
    """Tamsin (ember trader): a tiny live ember on a cord at her throat, charcoal rim."""
    pix = {(30, 40): CORE, (31, 40): FLAME, (30, 41): FLAME, (31, 41): PAL["warm"]["ember_hot"]}
    return pixels_layer("ember-charm", pix)


def ember_glow():
    """Tamsin: warm light from the ember on the underside of her chin and the inner edges of the collar.
    Painted over the figure's own pixels, so hiding this layer shows the unlit portrait."""
    skin = mix(SKIN_C, PAL["ambio"]["spark"], 0.45)
    fur = mix(PAL["warm"]["terracotta"], PAL["ambio"]["spark"], 0.4)
    wool = mix("#8c6a45", PAL["ambio"]["flame"], 0.45)
    pix = {c: skin for c in row(37, 32, 33, 34, 35) + row(38, 29, 30, 31)}
    pix.update({c: fur for c in [(33, 40), (34, 40), (33, 41), (34, 39)]})
    pix.update({c: wool for c in [(27, 36), (26, 37)]})
    pix[(32, 37)] = pix[(30, 38)] = PAL["warm"]["orb_glow"]               # brightest catch-lights
    return pixels_layer("ember-glow", pix, rim=False)


# Code-drawn layers that go ON TOP of the espresso figure (under the spark pin).
ON_TOP = {"portrait-joss-marrow": signal_flags, "portrait-berrin-holt": clerk_book,
          "portrait-corin-ash": lambda: chain_loop() + sighting_tube(),
          "portrait-tamsin-reed": lambda: ember_glow() + ember_charm()}


def add_spark(name):
    src = drop_specks((WORK / f"{name}.px.svg").read_text())
    for layer, color, cells in PATCHES.get(name, []):
        src = patch(src, name, layer, color, cells(src) if callable(cells) else cells)
    if name in BEHIND:
        j = src.index(">", src.index(f'<g id="{name}"')) + 1
        src = src[:j] + BEHIND[name]() + src[j:]
    i = src.rstrip().rfind("</g>")   # close of the root <g id=name>: spark goes on top of everything
    if name in ON_TOP:
        src = src[:i] + ON_TOP[name]() + src[i:]
        i = src.rstrip().rfind("</g>")
    out = src[:i] + spark_layer(*SPARK[name]) + src[i:]
    (OUT / f"{name}.svg").write_text(out)
    return f"{name}: spark at {SPARK[name]}"


def make(name, fresh=False, spark_only=False):
    raw = WORK / f"{name}.espresso.svg"
    px = WORK / f"{name}.px.svg"
    if not spark_only:
        if fresh or not raw.exists():
            r = subprocess.run([PY, str(TOOLS / "espresso.py"), str(raw), HEAD.format(look=LOOKS[name])],
                               capture_output=True, text=True)
            if r.returncode:
                return f"{name}: espresso FAILED {r.stderr[:200]}"
        r = subprocess.run([PY, str(TOOLS / "pixel_scene.py"), str(raw), str(px),
                            "--size", "64x64", "--fit", "contain", "--portrait", "--name", name],
                           capture_output=True, text=True)
        if r.returncode:
            return f"{name}: pixel_scene FAILED {(r.stderr or r.stdout)[:300]}"
    return add_spark(name)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    fresh, spark_only = "--fresh" in sys.argv, "--spark-only" in sys.argv
    names = args or list(LOOKS)
    WORK.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(3) as ex:
        for line in ex.map(lambda n: make(n, fresh, spark_only), names):
            print(line)
