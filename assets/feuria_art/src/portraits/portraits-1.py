"""portraits-1: ten letter-writer portraits (64x64) for Feuria.

espresso face prompt -> pixel_scene.py --portrait --fit contain --size 64x64.
Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/portraits/portraits-1.py [name ...]
Without names it regenerates all ten; existing espresso drafts in work/ are reused unless --fresh.
"""
import re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import pixel_semantic as ps  # read-only use: path parsing for the pre-pass below
PY = str(ROOT / "feuria_art/.venv/bin/python")
TOOLS = ROOT / "feuria_art/tools"
WORK = ROOT / "feuria_art/work/portraits/portraits-1"
OUT = ROOT / "feuria_art/out/portraits"

HEAD = ("head and shoulders portrait of {look}, facing three-quarters toward the viewer, "
        "neutral attentive expression, simple flat shapes, earthy colors, plain white background")

LOOKS = {
    "portrait-brenna-aldermoor":
        "a weathered woman in her fifties, a stable keeper, a long grey braid over one shoulder, "
        "a dark red-brown leather apron over a cream shirt, a small green scale-shaped pendant on a cord",
    "portrait-dunmar-reed":
        "a broad-shouldered young stablehand of twenty, short tousled sandy-brown hair, clearly visible eyes and eyebrows, "
        "sleeves rolled up on a faded ochre shirt, brown suspenders, a small grey metal pick tucked behind his ear",
    "portrait-halvard-stone":
        "a heavy-set reeve of sixty, bald on top, neatly trimmed white beard, dark maroon "
        "coat, a heavy gold chain of office across his chest",
    "portrait-odalys-fenn":
        "a tall thin woman of sixty, academy rector, grey hair in a tight bun, round spectacles, "
        "a high stiff collar on a slate blue robe, ink-stained fingers raised near her chin",
    "portrait-garrick-stonehand":
        "a bald burly master blacksmith of fifty, very short dark beard, thick muscular arms, "
        "a brown leather cap pushed back on his head, a charcoal grey shirt, a small silver hammer badge on his collar",
    "portrait-tobren-vale":
        "a lean tanned old sea captain of fifty, grey stubble, a navy blue peaked cap, a heavy dark navy wool "
        "greatcoat with brass buttons and a plain high collar, a brass telescope resting on his shoulder held in one hand",
    "portrait-mirel-tansy":
        "a brisk woman of forty, market keeper, a mustard yellow headscarf, red cheeks, "
        "an olive vest, a ring of iron keys and a small brass balance scale",
    "portrait-ilse-marrow":
        "an elegant tired-eyed woman of forty-five, auburn hair, a faded green cloak fastened with "
        "a gold wheat-sheaf clasp at the throat",
    "portrait-nan-oakes":
        "a very old wrinkled grandmother with white hair, a plum purple shawl draped over her head and shoulders, "
        "both hands resting on top of a wooden walking stick in front of her, a sharp shrewd look",
    "portrait-edda-quill":
        "a small neat woman of fifty, black hair pinned tight in a bun, a white quill pen tucked "
        "behind her ear, a dark teal dress, a thick brown ledger book held to her chest",
}


# Pre-pass fixes on the espresso draft (written to work/<name>.prep.svg). portrait_box() frames the crop
# on parts whose label has a head word, so stray labels must be renamed; a few colours are nudged so
# the palette snap keeps hair apart from skin.  fix(label, fill, (x0, y0, x1, y1)) -> (label, fill)
def _brenna(label, fill, box):
    if label == "braid end" or (label == "hair" and box[1] > 230):
        return "plait", fill          # the braid hangs down the chest: keep it out of the head frame
    return label, fill

# Tobren (revision 2): espresso's charcoal greatcoat snapped to near-black green; recolour it as a weathered
# wool harbour coat, make the telescope read as brass, and keep the tiny shirt/cuff off bright white.
TOBREN_COAT = ("#1f4f63", "#173b4a")          # water.deep wool + a darker tone for the collar
_TOBREN = {
    "greatcoat": TOBREN_COAT[0], "greatcoat collar": TOBREN_COAT[1], "sleeve cuff": "#4e3c30",
    "telescope barrel": "#cba94b", "telescope fitting": "#8c6a45", "telescope eyepiece": "#8c6a45",
    "coat button": "#cba94b", "shirt": "#c7ab80", "neck": "#a8714d",
}

def _tobren(label, fill, box):
    if label == "hand" and box[2] - box[0] > 200:   # espresso labelled the long front tube "hand"
        label = "telescope barrel"
    return label, _TOBREN.get(label, fill)

FIXES = {
    "portrait-brenna-aldermoor": _brenna,
    "portrait-tobren-vale": _tobren,
    "portrait-dunmar-reed": lambda l, f, b: (None if l.startswith("pick") else l,
                                             "#8a5a30" if l == "hair" else f),
    "portrait-garrick-stonehand": lambda l, f, b: (l, {"temple": "#e9b28c"}.get(l, f)),
}

# Facial features espresso left out, drawn as labelled parts on top of the draft. Rects are fractions of
# the draft's "face" box (x0, y0, x1, y1); the figure looks toward the viewer's right.
ADD = {
    "portrait-dunmar-reed": [
        ("eye white", "#f4eee4", (0.44, 0.34, 0.56, 0.42)), ("eye", "#2c2622", (0.50, 0.34, 0.56, 0.42)),
        ("eye white", "#f4eee4", (0.81, 0.33, 0.89, 0.41)), ("eye", "#2c2622", (0.85, 0.33, 0.89, 0.41)),
        ("eyebrow", "#5e3a1e", (0.42, 0.27, 0.57, 0.31)), ("eyebrow", "#5e3a1e", (0.78, 0.26, 0.91, 0.30)),
        ("nose", "#c27f5c", (0.93, 0.48, 0.955, 0.60)), ("mouth", "#9c5a4c", (0.69, 0.79, 0.80, 0.805)),
    ],
}


# Parts redrawn as polygons in the espresso draft's own coordinates (label, fill, [(x, y), ...]).
# Dunmar's looped pick read as a hair bow: a straight wooden hoof pick with a dark iron hook instead.
SWAP = {
    "portrait-dunmar-reed": [
        ("pick handle", "#8c6a45", [(350, 214), (408, 158), (420, 170), (362, 226)]),
        ("pick hook", "#8f8f92", [(350, 214), (364, 228), (354, 240), (354, 264), (338, 264), (338, 232)]),
    ],
}


def _box(body):
    pts = [pt for d in re.findall(r'\sd="([^"]*)"', body) for poly in ps.subpaths(d) for pt in poly]
    if not pts:
        return None
    xs, ys = [x for x, _ in pts], [y for _, y in pts]
    return min(xs), min(ys), max(xs), max(ys)


def prep(name, raw):
    fix, add, swap = FIXES.get(name), ADD.get(name), SWAP.get(name)
    if not fix and not add and not swap:
        return raw
    fix = fix or (lambda l, f, b: (l, f))
    def one(m):
        body = m.group(0)
        lab = re.search(r"<!--(.*?)-->", body)
        label = lab.group(1).strip().lower() if lab else ""
        box = _box(body)
        if not box or not label:
            return body
        new_label, new_fill = fix(label, None, box)
        if new_label is None:          # part replaced by a hand-drawn one in SWAP
            return ""
        if new_label != label:
            body = body.replace(f"<!--{lab.group(1)}-->", f"<!--{new_label}-->")
        if new_fill:
            body = re.sub(r'(<path[^>]*fill=")#[0-9a-fA-F]{6}', lambda q: q.group(1) + new_fill, body)
        return body
    text = re.sub(r'<g id="component-\d+"[^>]*>.*?</g>\s*</g>', one, raw.read_text(), flags=re.S)
    if add:
        face = re.search(r'<g id="component-\d+"[^>]*>(?:(?!</g>\s*</g>).)*?<!--face-->.*?</g>\s*</g>', text, re.S)
        fx0, fy0, fx1, fy1 = _box(face.group(0))
        extra = []
        for i, (label, fill, (a, b, c, d)) in enumerate(add, start=900):
            x0, y0 = fx0 + a * (fx1 - fx0), fy0 + b * (fy1 - fy0)
            x1, y1 = fx0 + c * (fx1 - fx0), fy0 + d * (fy1 - fy0)
            dd = f"M{x0:.1f} {y0:.1f}L{x1:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}L{x0:.1f} {y1:.1f}Z"
            extra.append(f'<g id="component-{i}"><g fill="{fill}"><!--{label}--><path d="{dd}" fill="{fill}"/></g></g>')
        text = text.replace("</svg>", "\n".join(extra) + "\n</svg>")
    if swap:
        extra = []
        for i, (label, fill, pts) in enumerate(swap, start=950):
            dd = "M" + "L".join(f"{x} {y}" for x, y in pts) + "Z"
            extra.append(f'<g id="component-{i}"><g fill="{fill}"><!--{label}--><path d="{dd}" fill="{fill}"/></g></g>')
        text = text.replace("</svg>", "\n".join(extra) + "\n</svg>")
    out = WORK / f"{name}.prep.svg"
    out.write_text(text)
    return out


def make(name, fresh=False):
    raw = WORK / f"{name}.espresso.svg"
    if fresh or not raw.exists():
        for attempt in range(4):  # espresso returns 502 under load; retry with backoff
            r = subprocess.run([PY, str(TOOLS / "espresso.py"), str(raw), HEAD.format(look=LOOKS[name])],
                               capture_output=True, text=True)
            if not r.returncode:
                break
            time.sleep(20 * (attempt + 1))
        else:
            return f"{name}: espresso FAILED {r.stderr[:200]}"
    r = subprocess.run([PY, str(TOOLS / "pixel_scene.py"), str(prep(name, raw)), str(OUT / f"{name}.svg"),
                        "--size", "64x64", "--fit", "contain", "--portrait", "--name", name],
                       capture_output=True, text=True)
    return (r.stdout or r.stderr).strip()


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    fresh = "--fresh" in sys.argv
    names = args or list(LOOKS)
    WORK.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(5) as ex:
        for line in ex.map(lambda n: make(n, fresh), names):
            print(line)
