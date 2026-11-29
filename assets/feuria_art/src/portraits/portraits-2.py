"""portraits-2: eight portraits (64x64) for Feuria: five letter writers and the three "Others".

espresso face prompt -> pixel_scene render (--portrait --fit contain --size 64x64) -> small code touch-ups.
The render runs pixel_scene.render() in-process so each portrait can get its own head-and-shoulders
frame (FRAME: zoom / vertical shift / which labels count as head) without touching the tools.
Touch-ups (EXTRAS) are extra <g> layers appended on top, e.g. Corvin's Hollow lapel figurine.

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/portraits/portraits-2.py [name ...]
Without names it regenerates all eight; existing espresso drafts in work/ are reused unless --fresh.
"""
import importlib.util
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PY = str(ROOT / "feuria_art/.venv/bin/python")
TOOLS = ROOT / "feuria_art/tools"
WORK = ROOT / "feuria_art/work/portraits/portraits-2"
OUT = ROOT / "feuria_art/out/portraits"
sys.path.insert(0, str(TOOLS))
from pixl import Canvas, P, darker, lighter, _path  # noqa: E402

HEAD = ("head and shoulders portrait of {look}, facing three-quarters toward the viewer, "
        "neutral attentive expression, simple flat shapes, earthy colors, plain white background")

LOOKS = {
    "portrait-rurik-halloway":
        "a stocky toll keeper man of forty, thick brown moustache, a wide-brimmed brown leather hat, "
        "a mustard waistcoat over a cream shirt, a leather strap across his chest with a small coin pouch",
    "portrait-hobb-underbough":
        "a wiry old forester of sixty, wild bushy grey beard, a moss-green hood over his head, "
        "a brown leather jerkin, the wooden handle and iron head of a small hand axe resting on his shoulder",
    "portrait-wenna-loom":
        "a calm woman weaver of thirty with auburn hair in a loose bun, clear open eyes, a striped woollen shawl in "
        "slate blue, cream and red around her shoulders, holding a small boat-shaped wooden weaving shuttle low in "
        "front of her chest",
    "portrait-aldric-thorn":
        "a scarred soldier captain of forty-five, short dark hair, a scar across one cheek, stubble, "
        "a worn steel breastplate, a thick grey wolf-fur collar around his shoulders",
    "portrait-oswin-farrow":
        "a smooth well-groomed envoy man of thirty-five, neat combed chestnut hair, clean shaven, a polite "
        "half-smile, a dark slate blue travelling cloak, a leather dispatch tube with a red wax seal on a strap",
    "portrait-corvin-vael":
        "a confident bearded man of forty with swept-back dark auburn hair, a calm knowing look, a tall "
        "high-collared navy blue coat with gold trim, a tiny silver doll pin on the lapel",
    "portrait-envoy-ameron":
        "a tall broad-shouldered smiling diplomat with short blond hair, a high-collared navy blue coat "
        "with gold trim, holding a rolled paper scroll",
    "portrait-banker-qinara":
        "a composed banker woman, black hair in a neat bun with a hairpin, calm unreadable face, fine "
        "layered vermilion red and ivory robes with a black collar, a small wooden abacus held at her chest",
}

# per-portrait framing: zoom = frame side / head size (pixel_scene default 1.75), dy = shift of the
# frame down (fraction of side), head = labels used to find the head (None = pixel_scene's own list)
FACE_ONLY = ["face", "hair", "beard", "mustache", "moustache", "eye", "eyebrow", "nose", "mouth", "ear"]
FRAME = {
    "portrait-rurik-halloway": {"zoom": 2.05},
    "portrait-hobb-underbough": {"head": FACE_ONLY, "zoom": 2.4, "dy": -0.12, "dx": -0.02},
    "portrait-oswin-farrow": {"zoom": 2.0},
    "portrait-banker-qinara": {"zoom": 2.5, "dy": 0.02},
    "portrait-wenna-loom": {"zoom": 2.0},
    "portrait-envoy-ameron": {"zoom": 2.4, "dy": 0.06},
}

# per-portrait palette recolours of finished layers {part: {old: new}} (identity colours)
AMERON_COAT = {"#2a2340": P.ameron.main, "#201b31": P.ameron.dark, "#a98c39": P.ameron.gold,
               "#1d1a1a": P.ameron.dark, "#161414": darker(P.ameron.dark)}
BLOND = P.terrazone.franiona
ENVOY_COAT = {"#252a63": P.ameron.main, "#1c204d": P.ameron.dark, "#2a2340": P.ameron.dark,
              "#201b31": darker(P.ameron.dark), "#806646": darker(P.ameron.gold), "#a5835a": P.ameron.gold,
              "#9e833a": P.ameron.gold}
RECOLOR = {
    "portrait-envoy-ameron": {          # blond (espresso's pale hair read as bald), Ameron indigo + gold
        "hair": {"#e9b28c": lighter(BLOND, 1.12), "#c7ab80": BLOND, "#c99470": BLOND,
                 "#b58a6d": darker(BLOND), "#9c7357": darker(BLOND, 0.7), "#9b8563": darker(BLOND, 0.7)},
        "eyebrow": {"#8c6a45": darker(BLOND, 0.7)},
        "coat": ENVOY_COAT, "coat-collar": ENVOY_COAT, "coat-lapel": ENVOY_COAT, "gold-trim": ENVOY_COAT,
    },
    "portrait-corvin-vael": {           # Ameron indigo + gold cut; calm closed mouth
        "coat": AMERON_COAT, "collar": AMERON_COAT, "gold-trim": AMERON_COAT,
        "mouth": {"#d98aa0": P.skin.warm},
        "doll-pin": {"#7e7e7f": P.ameron.main, "#a2a2a4": P.ameron.main, "#201b31": P.ameron.dark},  # -> coat
    },
    "portrait-banker-qinara": {         # Qinara vermilion + ivory, black brows
        "red-robe": {"#b8322a": P.qinara.main, "#8f2720": P.qinara.dark, "#7a1f1c": darker(P.qinara.dark),
                     "#5f1815": darker(P.qinara.dark, 0.65)},
        "robe-fold": {"#5f1815": darker(P.qinara.dark)},
        "ivory-sleeve": {"#b8322a": P.qinara.main, "#8f2720": P.qinara.dark, "#f2efe6": P.qinara.ivory,
                         "#bcbab3": darker(P.qinara.ivory, 0.82), "#c9706a": P.qinara.main,
                         "#9c5752": P.qinara.dark},
        "eyebrow": {"#6b6b70": P.stone.black},
    },
    "portrait-aldric-thorn": {          # worn steel plate, not cloth; leather under it
        "breastplate": {"#8a8478": P.stone.mid, "#6b665d": P.stone.dark},
        "armor-trim": {"#8a8478": P.stone.light, "#6b665d": P.stone.mid},
        "shirt": {"#8a8478": P.earth.leather, "#6b665d": P.earth.dark},
    },
}


def espresso(name, fresh=False):
    raw = WORK / f"{name}.espresso.svg"
    if fresh or not raw.exists():
        for attempt in range(6):   # espresso answers 502 under load: retry with backoff
            r = subprocess.run([PY, str(TOOLS / "espresso.py"), str(raw), HEAD.format(look=LOOKS[name])],
                               capture_output=True, text=True)
            if not r.returncode:
                return None
            time.sleep(15 * (attempt + 1))
        return f"{name}: espresso FAILED {r.stderr[:200]}"
    return None


def load_pixel_scene():
    spec = importlib.util.spec_from_file_location("pixel_scene", TOOLS / "pixel_scene.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def render(psc, name):
    ps = psc.ps
    default_box = ps.portrait_box
    f = FRAME.get(name, {})

    def box(comps):
        words = f.get("head")
        head = [c for c in comps if (ps.has_word(c["label"], words) if words else
                                     ps.has_word(c["label"], ps.HEAD_WORDS) and not ps.has_word(c["label"], ["plume"]))]
        if not head:
            return default_box(comps)
        hx0, hy0, hx1, hy1 = ps.bbox(head)
        side = max(hy1 - hy0, hx1 - hx0) * f.get("zoom", 1.75)
        cx = (hx0 + hx1) / 2 + f.get("dx", 0) * side
        top = hy0 - side * 0.06 + f.get("dy", 0) * side
        return cx - side / 2, top, cx + side / 2, top + side

    ps.portrait_box = box
    try:
        w, h, body = psc.render(WORK / f"{name}.espresso.svg", (64, 64), fit="contain", name=name, portrait=True)
    finally:
        ps.portrait_box = default_box
    (WORK / f"{name}.px.svg").write_text(psc.svg_doc(w, h, body))
    return w, h, body


# --- code touch-ups ------------------------------------------------------------------------------
def layer_svg(name, part, layer):
    by = {}
    for p, c in layer.px.items():
        by.setdefault(c, []).append(p)
    rows = [f'  <g id="{name}_{part}" data-part="{part.replace("-", " ")}">']
    for c, cells in sorted(by.items()):
        rows.append(f'    <path data-tone="base" fill="{c}" d="{_path(cells)}"/>')
    rows.append("  </g>")
    return "\n".join(rows)


def part_cells(body):
    """{data-part: {(x, y): colour}} of a rendered pixel_scene body (to anchor touch-ups)."""
    out = {}
    for g in re.finditer(r'data-part="([^"]*)">(.*?)</g>', body, re.S):
        for fill, d in re.findall(r'fill="(#[0-9a-f]{6})" d="([^"]*)"', g.group(2)):
            for x, y, w, h in re.findall(r"M(-?\d+) (-?\d+)h(\d+)v(\d+)", d):
                for yy in range(int(y), int(y) + int(h)):
                    for xx in range(int(x), int(x) + int(w)):
                        out.setdefault(g.group(1), {})[(xx, yy)] = fill
    return out


def box_of(cells):
    xs = [x for x, _ in cells]; ys = [y for _, y in cells]
    return min(xs), min(ys), max(xs), max(ys)


SKIN = ("face", "forehead", "cheek", "neck", "nose")


def skin_cells(cells):
    return {p for k, v in cells.items() if k in SKIN for p in v}


def aldric(c, cells):
    """An old pale scar down the near cheek (only over skin). Pixel spots picked for the cached draft."""
    skin = skin_cells(cells)
    scar = c.layer("scar")
    for x, y in [(31, 20), (32, 21), (32, 22), (33, 23), (33, 24), (34, 25)]:
        if (x, y) in skin:
            scar.dot(x, y, P.skin.tan)
        if (x - 1, y) in skin:
            scar.dot(x - 1, y, P.skin.light)
    return [("scar", scar)]


def oswin(c, cells):
    """Red wax seal on the end of the dispatch tube, so the tube reads at 64 px."""
    x0, y0, x1, y1 = box_of(cells["dispatch tube"])
    seal = c.layer("tube-seal")
    seal.rect(x0, y1 - 1, 2, 2, P.crisis.red).dot(x0 + 1, y1, darker(P.crisis.red))
    return [("tube-seal", seal)]


def banker(c, cells):
    """A clean counting frame (lacquer board, red frame, ivory beads) over espresso's busy abacus."""
    x0, y0 = 23, 44
    rods = [26, 30, 34, 38, 42]
    f = c.layer("counting-frame")
    f.rect(x0, y0, 23, 16, P.ink.outline)
    f.rect(x0 + 1, y0 + 1, 21, 14, P.qinara.dark)
    f.rect(x0 + 1, y0 + 1, 21, 1, P.qinara.main)               # lit top edge
    f.rect(x0 + 2, y0 + 2, 19, 12, P.qinara.lacquer)
    f.rect(x0 + 2, y0 + 5, 19, 1, P.qinara.dark)               # beam between the decks
    for x in rods:
        f.rect(x, y0 + 2, 1, 12, P.stone.dark)
    b = c.layer("counting-beads")
    up = {26: 1, 30: 0, 34: 1, 38: 0, 42: 0}                   # 1 = moved to the beam (counted)
    low = {26: 2, 30: 3, 34: 0, 38: 1, 42: 2}                  # beads pushed up to the beam
    for x in rods:
        b.rect(x - 1, y0 + 2 + up[x], 3, 2, P.qinara.ivory)
        for i in range(3):
            y = y0 + 6 + 2 * i + (0 if i < low[x] else 2)
            b.rect(x - 1, y, 3, 2, P.qinara.ivory)
    b.px = {(x, y): (darker(col, 0.82) if (x + 1, y) not in b.px or (x, y + 1) not in b.px else col)
            for (x, y), col in b.px.items()}
    return [("counting-frame", f), ("counting-beads", b)]


def hollow_pin(c, x, y):
    """A tiny faceless Hollow figurine (pale plates, aether chest window, wooden legs), 7x8 with outline."""
    h = c.layer("hollow-pin")
    h.grid([".HHH.",
            ".HHH.",
            "BBBBB",
            "BBaBB",
            ".BBB.",
            ".w.w."], x + 1, y + 1, {"H": P.stone.chalk, "B": P.stone.pale, "a": P.aether.glow,
                                     "w": P.earth.wood})
    h.dot(x + 4, y + 2, P.stone.light).dot(x + 5, y + 4, P.stone.light).dot(x + 4, y + 5, P.stone.light)
    h.outline()
    return h


def corvin(c, cells):
    """Hollow figurine pinned on his left lapel (espresso's doll pin is too small to read)."""
    return [("hollow-pin", hollow_pin(c, 13, 45))]


def envoy(c, cells):
    """A clean open smile over espresso's speckled one (its 'face' part is the mouth)."""
    x0, y0, x1, y1 = box_of(cells["face"])
    m = c.layer("smile")
    m.rect(x0, y0, x1 - x0 + 1, 1, P.stone.bone)
    m.dot(x0, y0, P.sky.autumn_rose).dot(x1, y0, P.sky.autumn_rose)
    m.dot(x0 - 1, y0 - 1, P.skin.warm).dot(x1 + 1, y0 - 1, P.skin.warm)          # lifted corners
    m.rect(x0, y0 + 1, x1 - x0 + 1, 1, P.skin.mid)
    m.rect(x0 + 1, y0 + 1, x1 - x0 - 1, 1, P.sky.autumn_rose)
    star = c.layer("ameron-star-badge")                 # gold eight-point star on the left breast
    star.grid(["g.g.g", ".ggg.", "ggwgg", ".ggg.", "g.g.g"], 13, 46,
              {"g": P.ameron.gold, "w": lighter(P.ameron.gold)})
    return [("smile", m), ("ameron-star-badge", star)]


# Wenna: espresso put the shuttle and her raised hand right under the chin (read as eating / a harmonica).
# Both are dropped, the forearm is cut at the chest, and this hand-drawn patch rebuilds the chin, neck,
# V-neck collar and right shoulder; the shuttle is then redrawn in a fist at chest height (wenna()).
WENNA_X0, WENNA_Y0 = 27, 30           # first column / row of the template below
WENNA_PATCH = [                        # '.' keep, '_' make transparent, else a colour key (WENNA_COLS)
    ".........M",
    ".........0__",
    ".MMM....0Q0___",
    "MMMMMMMMQQ340____",
    "SSSSSSSMQQA3440____",
    "..SSSSSMQQA344440___",
    "....SSMQQAA34444440__",
    ".......QQAA3444444444",
    "..........A34444444444",
    "...........4444444444444",
    "...........144444444444",
    "............44444444444",
    ".............44444444444",
    "..............444444444",
    "..............444444444",
]
WENNA_COLS = {"0": P.ink.outline, "S": P.skin.light, "M": "#bf977c", "Q": P.earth.parchment,
              "A": "#6b4a6e", "3": "#533955", "4": "#565f73", "1": "#434a59"}


def wenna_patch():
    out = {}
    for j, row in enumerate(WENNA_PATCH):
        for i, ch in enumerate(row):
            if ch != ".":
                out[(WENNA_X0 + i, WENNA_Y0 + j)] = None if ch == "_" else WENNA_COLS[ch]
    return out


def wenna(c, cells):
    """Neck/shoulder patch, then a boat-shaped shuttle (slate-blue yarn) gripped in a fist at chest height."""
    patch = c.layer("neck-and-shoulder")
    for p, col in wenna_patch().items():
        if col:
            patch.dot(*p, col)
    sh = c.layer("shuttle")
    x0, y0, x1, y1 = 27, 48.4, 50, 40.6                     # tilted up to the right, clear of the chin
    n = x1 - x0
    for x in range(x0, x1 + 1):
        cy = round(y0 + (y1 - y0) * (x - x0) / n)
        end = min(x - x0, x1 - x)                             # boat profile: 1 px tips, 4 px belly
        rows = [0] if end == 0 else [-1, 0] if end < 3 else [-1, 0, 1, 2]
        for k in rows:
            col = lighter(P.earth.oak) if k == rows[0] and len(rows) > 1 else \
                P.earth.wood if k == rows[-1] and len(rows) > 1 else P.earth.oak
            sh.dot(x, cy + k, col)
        if 33 <= x <= 36:                                     # open slot with a cream yarn bobbin
            sh.dot(x, cy, P.terrazone.lowmere_trim).dot(x, cy + 1, P.earth.tan)
    sh.dot(34, round(y0 + (y1 - y0) * 7 / n) + 1, P.terrazone.lowmere)   # slate-blue thread on the bobbin
    sh.dot(35, round(y0 + (y1 - y0) * 8 / n) + 1, P.terrazone.lowmere)
    sh.outline()
    hand = c.layer("hand")
    hand.grid(["..SSSS..",
               ".SSSSSSM",
               "SSSSSSSM",
               "SPSSPSPM",
               "SPSSPSPM",
               ".MSSMSMM",
               "..MMMMM."], 41, 39, {"S": P.skin.light, "P": P.skin.warm, "M": "#bf977c"})
    hand.outline()
    arm = cells.get("forearm", {})
    hand.px = {p: col for p, col in hand.px.items() if not (col == P.ink.outline and p in arm)}   # open wrist
    return [("neck-and-shoulder", patch), ("shuttle", sh), ("hand", hand)]


DROP = {"portrait-wenna-loom": ["shuttle", "hand"],
        "portrait-banker-qinara": ["abacus-bead", "abacus-frame"]}    # groups replaced by touch-ups
RAISE = {"portrait-banker-qinara": ["hand"]}                          # groups moved above touch-ups
CLIP = {"portrait-wenna-loom": lambda x, y, part: not (part == "forearm" and y < 45)}   # cells kept
PATCH = {"portrait-wenna-loom": wenna_patch}          # cells cleared from every group (a touch-up redraws them)
DESPECK = {"portrait-hobb-underbough"}     # lone interior outline dots (broken seams) -> backfilled cloth

EXTRAS = {   # name -> function(canvas, part_cells) returning [(part, layer), ...]
    "portrait-aldric-thorn": aldric,
    "portrait-oswin-farrow": oswin,
    "portrait-banker-qinara": banker,
    "portrait-corvin-vael": corvin,
    "portrait-envoy-ameron": envoy,
    "portrait-wenna-loom": wenna,
}


def backfill(holes, cells):
    """Pixels freed by a dropped part take the most common colour of their filled neighbours."""
    known = {p: c for v in cells.values() for p, c in v.items() if c != "#222020"}
    layer = Canvas(64, 64).layer("backfill")
    todo = set(holes)
    while todo:
        done = {}
        for x, y in todo:
            votes = {}
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in known:
                    votes[known[q]] = votes.get(known[q], 0) + 1
            if votes:
                done[(x, y)] = max(votes, key=votes.get)
        if not done:
            break
        known.update(done); todo -= set(done)
        for (x, y), c in done.items():
            layer.dot(x, y, c)
    return layer


def clip_groups(body, keep):
    """Remove the cells where keep(x, y, part) is False from every part group (paths re-emitted per tone)."""
    def group(g):
        part = g.group(2)

        def path(m):
            cells = [(xx, yy) for x, y, w, h in re.findall(r"M(-?\d+) (-?\d+)h(\d+)v(\d+)", m.group(3))
                     for yy in range(int(y), int(y) + int(h)) for xx in range(int(x), int(x) + int(w))]
            kept = [p for p in cells if keep(*p, part)]
            return f'<path{m.group(1)}fill="{m.group(2)}" d="{_path(kept)}"/>' if kept else ""
        inner = re.sub(r'<path([^>]*?)fill="(#[0-9a-f]{6})" d="([^"]*)"/>', path, g.group(3))
        inner = re.sub(r"\n\s*\n", "\n", inner)
        return g.group(1) + inner + "</g>"
    return re.sub(r'(<g id="[^"]*" data-part="([^"]*)">)(.*?)</g>', group, body, flags=re.S)


def finish(name, body):
    for part, mapping in RECOLOR.get(name, {}).items():
        def sub(m):
            return m.group(0) if m.group(1) not in mapping else m.group(0).replace(m.group(1), mapping[m.group(1)])
        pat = re.compile(rf'(<g id="{re.escape(name)}_{re.escape(part)}"[^>]*>.*?</g>)', re.S)
        body = pat.sub(lambda g: re.sub(r'fill="(#[0-9a-f]{6})"', sub, g.group(1)), body)
    grp = lambda part: re.compile(rf'\n  <g id="{re.escape(name)}_{re.escape(part)}"[^>]*>.*?</g>', re.S)
    before = part_cells(body)
    for part in DROP.get(name, []):
        body = grp(part).sub("", body)
    patched = set(PATCH[name]()) if name in PATCH else set()
    if name in DESPECK:
        cells = part_cells(body)
        filled = {p for v in cells.values() for p in v}
        ink = set(cells.get("outline", {}))
        specks = {(x, y) for x, y in ink
                  if all(q in filled for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
                  and sum((x + i, y + j) in ink for i in (-1, 0, 1) for j in (-1, 0, 1)) <= 2}
        body = clip_groups(body, lambda x, y, part: not (part == "outline" and (x, y) in specks))
    if name in CLIP or patched:
        keep = CLIP.get(name, lambda x, y, part: True)
        body = clip_groups(body, lambda x, y, part: (x, y) not in patched and keep(x, y, part))
    holes = {p for k, v in before.items() for p in v} - {p for v in part_cells(body).values() for p in v} - patched
    fill = backfill(holes, part_cells(body))
    raised = []
    for part in RAISE.get(name, []):
        m = grp(part).search(body)
        if m:
            raised.append(m.group(0)); body = body.replace(m.group(0), "")
    add = [layer_svg(name, part, l) for part, l in EXTRAS[name](Canvas(64, 64), part_cells(body))] \
        if name in EXTRAS else []
    if fill.px:
        add.insert(0, layer_svg(name, "backfill", fill))
    body = body[: body.rindex("</g>")].rstrip("\n") + "".join("\n" + a for a in add) + "".join(raised) + "\n</g>"
    return body


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    fresh = "--fresh" in sys.argv
    names = args or list(LOOKS)
    WORK.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        failed = {n: e for n, e in zip(names, ex.map(lambda n: espresso(n, fresh), names)) if e}
    psc = load_pixel_scene()
    for n in names:
        if n in failed:
            print(failed[n]); continue
        w, h, body = render(psc, n)
        dst = OUT / f"{n}.svg"
        dst.write_text(psc.svg_doc(w, h, finish(n, body)))
        print(f"{dst.relative_to(ROOT)}: {dst.stat().st_size / 1024:.0f} KB")
