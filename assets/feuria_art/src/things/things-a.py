#!/usr/bin/env python3
"""Feuria things, unit "things-a": orb, orb-dim, drake, hollow, aether-loom, ember (48x48 each).

Run from the repo root:  feuria_art/.venv/bin/python feuria_art/src/things/things-a.py
Method: espresso drawings (kept in feuria_art/work/things/things-a/<name>.svg, made with
tools/espresso.py, prompts below) -> tools/pixel_scene.py --fit contain -> code touch-ups with pixl.
Every part stays its own <g id> layer. Nothing here is placed on the map.
"""
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix, OUTLINE  # noqa: E402

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "things" / "things-a"
OUT = ROOT / "feuria_art" / "out" / "things"
WORK.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

# espresso prompts used for the source drawings (re-run tools/espresso.py with these to regenerate)
PROMPTS = {
    "orb_b": "a glowing golden glass orb on a small wrought iron tripod cradle, single object, centered, "
             "simple flat shapes, earthy colors, plain white background",
    # drake_a was the first-round source; thing-drake is now drawn in code (things-a-drake.py)
    "drake_a": "a sturdy green-brown four-legged dragon working animal like a draught horse, wearing a leather "
               "saddle, harness and blinkers, calm and patient, full body, side view facing right, centered, "
               "simple flat shapes, earthy colors, plain white background",
    "hollow_a": "a faceless automaton figure made of pale metal plates and wooden joints, with an empty round "
                "window in its chest glowing pale blue, carrying a wooden crate on its shoulder, full body, facing "
                "right in three-quarter view, centered, simple flat shapes, earthy colors, plain white background",
    "loom_a": "an upright weaving loom frame of brass and dark wood with glowing pale blue-white threads of light "
              "strung across it, single object, three-quarter view, centered, simple flat shapes, earthy colors, "
              "plain white background",
    "ember_b": "an iron coal scuttle with a handle filled with black glowing embers with orange cracks, single "
               "object, centered, simple flat shapes, earthy colors, plain white background",
}


def espresso(key):
    src = WORK / f"{key}.svg"
    if not src.exists():
        subprocess.run([PY, str(ROOT / "feuria_art/tools/espresso.py"), str(src), PROMPTS[key]], check=True)
    return src


def pixelize(key, size=48):
    dst = WORK / f"px_{key}_{size}.svg"
    subprocess.run([PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(espresso(key)), str(dst),
                    "--size", f"{size}x{size}", "--fit", "contain", "--name", key], check=True,
                   stdout=subprocess.DEVNULL)
    return sprite(dst)


def parts_of(spr, key):
    """{short part name: {(x,y): colour}} without the espresso outline (we redraw it)."""
    out = {}
    for name, pix in spr.parts.items():
        short = name[len(key) + 1:] if name.startswith(key + "_") else name
        if short in (key, "outline"):
            continue
        out[short.replace(" ", "-")] = dict(pix)
    return out


def tone_map(pix, tones):
    """Recolour a part by brightness rank: darkest source colour -> tones[0] ... lightest -> tones[-1]."""
    def lum(h):
        r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
        return 0.299 * r + 0.587 * g + 0.114 * b
    cols = sorted(set(pix.values()), key=lum)
    m = {c: tones[min(len(tones) - 1, int(i * len(tones) / max(1, len(cols))))] for i, c in enumerate(cols)}
    return {p: m[c] for p, c in pix.items()}


def build(name, parts_in_order, outline_for=None, before=(), after=()):
    """Compose a Canvas: optional 'before' layers (glow), the parts, an outline around the union,
    optional 'after' layers. outline_for(x, y, neighbours) may return a custom outline colour."""
    c = Canvas(48, 48)
    for lname, pix in before:
        l = c.layer(lname); l.px.update(pix)
    union = {}
    for _, pix in parts_in_order:
        union.update(pix)
    ol = c.layer("outline")
    for (x, y) in union:
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (nx, ny) not in union and 0 <= nx < 48 and 0 <= ny < 48:
                col = outline_for(nx, ny, union) if outline_for else OUTLINE
                ol.px[(nx, ny)] = col
    for lname, pix in parts_in_order:
        l = c.layer(lname); l.px.update(pix)
    for lname, pix in after:
        l = c.layer(lname); l.px.update(pix)
    return c


def shift(pix, dx, dy):
    return {(x + dx, y + dy): c for (x, y), c in pix.items()}


# ------------------------------------------------------------------------------------------------
# ORB: espresso iron cradle + a code-painted glass sphere of warm light
# ------------------------------------------------------------------------------------------------
IRON = [P.stone.black, P.stone.dark, mix(P.stone.dark, P.stone.mid, 0.5)]


def orb_parts(lit=True):
    key = "orb_b"
    spr = pixelize(key, 40)
    parts = parts_of(spr, key)
    glass = parts.pop("glass-orb")
    xs = [x for x, _ in glass]; ys = [y for _, y in glass]
    # the sphere's circle from the glass part (its top/left/right edges are free of the cradle)
    cx = (min(xs) + max(xs) + 1) / 2
    r = (max(xs) - min(xs) + 1) / 2
    cy = min(ys) + r
    dx, dy = 4, 5                                  # move into the 48 canvas, room for the glow
    cradle = {}
    for pname in ("cradle-base", "cradle-support", "cradle-side-arm", "cradle-knob", "cradle-bowl",
                  "cradle-prong"):
        if pname in parts:
            cradle[pname] = shift(tone_map(parts[pname], IRON), dx, dy)
    cx, cy = cx + dx, cy + dy
    occupied = {p for pix in cradle.values() for p in pix}

    # sphere tones
    if lit:
        base, deep, rim = P.warm.orb, P.warm.orb_deep, mix(P.warm.orb_deep, P.warm.russet, 0.45)
        inner, core, hot = mix(P.warm.orb, P.warm.orb_glow, 0.5), P.warm.orb_glow, lighter(P.warm.orb_glow, 1.4)
        spec, bounce = lighter(P.warm.orb_glow, 1.5), mix(P.warm.orb, P.warm.orb_deep, 0.35)
    else:
        base, deep, rim = P.warm.orb_dim, darker(P.warm.orb_dim, 0.82), mix(P.stone.dark, P.warm.orb_dim, 0.35)
        # a dying golden core (orb_deep, one ember_hot pixel) inside a dim orb_dim-to-orb haze
        inner, core, hot = mix(P.warm.orb_dim, P.warm.orb, 0.2), mix(P.warm.orb_dim, P.warm.orb_deep, 0.45), P.warm.orb_deep
        spec, bounce = P.stone.chalk, mix(P.warm.orb_dim, P.stone.light, 0.4)

    sphere, light, shine = {}, {}, {}
    lx, ly = cx - r * 0.28, cy - r * 0.28           # light from the top-left
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            px, py = x + 0.5, y + 0.5
            d = math.hypot(px - cx, py - cy)
            if d > r - 0.05 or (x, y) in occupied:
                continue
            ds = math.hypot(px - lx, py - ly)
            col = base
            if ds > r * 1.08:
                col = deep
            if ds > r * 1.24:
                col = rim
            sphere[(x, y)] = col
            # warm light glowing from inside (centre a touch up-left)
            dc = math.hypot(px - (cx - 0.5), py - (cy - 0.5))
            if lit:
                if dc < r * 0.62:
                    light[(x, y)] = inner
                if dc < r * 0.38:
                    light[(x, y)] = core
                if dc < r * 0.16:
                    light[(x, y)] = hot
            else:
                kx, ky = x - math.floor(cx - 0.5), y - math.floor(cy - 0.5)   # offset from the core pixel
                if dc < 3.3:
                    light[(x, y)] = inner
                if dc < 2.3:
                    light[(x, y)] = core
                if max(abs(kx), abs(ky)) <= 1:           # 3x3 core, rounded corners
                    light[(x, y)] = hot if abs(kx) + abs(ky) < 2 else core
                    if (kx, ky) == (0, 0):
                        light[(x, y)] = mix(P.warm.orb_deep, P.warm.orb, 0.55)      # brightest centre
                    if (kx, ky) in ((1, 0), (0, 1)):
                        light[(x, y)] = mix(P.warm.orb_deep, P.warm.ember_hot, 0.5)  # warm lower-right
            # glass: reflection arc upper-left, bounce light on the lower-right inner rim
            ang = math.degrees(math.atan2(py - cy, px - cx)) % 360
            if r - 3.4 < d < r - 1.9 and 200 < ang < 250:
                shine[(x, y)] = spec
            if r - 2.2 < d < r - 1.0 and 25 < ang < 70:
                shine[(x, y)] = bounce
    # small window glint
    gx, gy = int(cx - r * 0.42), int(cy - r * 0.5)
    for p in ((gx, gy), (gx + 1, gy), (gx, gy + 1)):
        if p in sphere:
            shine[p] = spec
    return cx, cy, r, sphere, light, shine, cradle


def make_orb(lit=True):
    cx, cy, r, sphere, light, shine, cradle = orb_parts(lit)
    glass_edge = mix(OUTLINE, P.warm.russet if lit else P.stone.dark, 0.45)

    def ol_col(x, y, union):
        n = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        return glass_edge if any(p in sphere for p in n) and not any(
            p in cradle[k] for k in cradle for p in n) else OUTLINE

    before = []
    if lit:                                         # glow ring: soft dithered halo around the glass
        bayer = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
        ring, ring2 = {}, {}
        for y in range(48):
            for x in range(48):
                d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                t = (bayer[y % 4][x % 4] + 0.5) / 16
                if y + 0.5 > cy + r * 0.55:          # the cradle sits below: no halo there
                    continue
                if r + 1.2 < d <= r + 2.3 and t < 0.75:
                    ring[(x, y)] = P.warm.orb_glow
                elif r + 2.3 < d <= r + 3.6 and t < 0.32:
                    ring2[(x, y)] = P.warm.orb_glow
                elif r + 3.6 < d <= r + 4.8 and t < 0.10:
                    ring2[(x, y)] = P.warm.orb
        before = [("glow-halo-outer", ring2), ("glow-halo", ring)]
    order = [("cradle-base", cradle.get("cradle-base", {})), ("cradle-support", cradle.get("cradle-support", {})),
             ("glass-sphere", sphere), ("inner-light" if lit else "last-ember", light), ("glass-shine", shine)]
    order += [(k, v) for k, v in cradle.items() if k not in ("cradle-base", "cradle-support")]
    # light/shine sit inside the sphere; the outline is taken around everything
    c = build("thing-orb", order, outline_for=ol_col, before=before)
    if lit:                                         # two tiny sparkles in the halo
        sp = c.layer("sparkles")
        for sx, sy in ((int(cx + r * 0.95), int(cy - r * 0.95)), (int(cx - r * 1.05), int(cy - r * 0.55))):
            if 1 <= sx < 47 and 1 <= sy < 47:
                sp.dot(sx, sy, lighter(P.warm.orb_glow, 1.4))
                for ex, ey in ((sx + 1, sy), (sx - 1, sy), (sx, sy + 1), (sx, sy - 1)):
                    sp.dot(ex, ey, P.warm.orb)
    return c


# ------------------------------------------------------------------------------------------------
# DRAKE
# ------------------------------------------------------------------------------------------------
def make_drake():
    """Drawn in code (things-a-drake.py): espresso's drakes read as thin horses, see that file."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("things_a_drake", Path(__file__).with_name("things-a-drake.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.make_drake()


# ------------------------------------------------------------------------------------------------
# HOLLOW
# ------------------------------------------------------------------------------------------------
def make_hollow():
    key = "hollow_a"
    parts = parts_of(pixelize(key), key)
    # crate on the shoulder: plain oak planks
    crate = parts.pop("crate")
    wood = {}
    for (x, y) in crate:
        col = P.earth.oak
        if y % 4 == 3:
            col = P.earth.wood                       # plank seams
        wood[(x, y)] = col
    xs = [x for x, _ in crate]; ys = [y for _, y in crate]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    for (x, y) in list(wood):                        # corner boards and a diagonal brace
        if x in (x0, x0 + 1, x1 - 1, x1):
            wood[(x, y)] = P.earth.brown
    for i in range(0, x1 - x0):
        p = (x0 + 2 + i, y1 - 1 - int(i * (y1 - y0 - 2) / max(1, x1 - x0 - 3)))
        if p in wood and x0 + 2 <= p[0] <= x1 - 2:
            wood[p] = P.earth.wood
    # shade lower-right edge of the crate
    for (x, y), col in list(wood.items()):
        if (x + 1, y) not in wood or (x, y + 1) not in wood:
            wood[(x, y)] = darker(col)
    parts["crate"] = wood
    for k in ("crate-corner-post", "crate-handle"):
        if k in parts:
            parts[k] = {p: P.earth.brown for p in parts[k]}
    # chest window: an empty dark window with a small aether light inside
    win = parts.pop("chest-light")
    wx = [x for x, _ in win]; wy = [y for _, y in win]
    cx, cy = (min(wx) + max(wx) + 1) / 2, (min(wy) + max(wy) + 1) / 2
    rr = (max(wx) - min(wx) + 1) / 2
    window, light = {}, {}
    for (x, y) in win:
        d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
        window[(x, y)] = P.stone.black if d < rr - 1.0 else P.stone.dark   # rim of the opening
        if y + 0.5 > cy + 1.5 and d < rr - 1.0:
            window[(x, y)] = mix(P.stone.black, P.aether.crystal_deep, 0.35)  # light falling inside
    for (x, y) in win:
        d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
        if d < 1.05:
            light[(x, y)] = P.aether.glow
        elif d < 1.9:
            light[(x, y)] = P.aether.light
        elif d < 2.7 and (x + y) % 2 == 0:
            light[(x, y)] = P.aether.crystal_deep     # faint halo inside the dark window
    parts["chest-window"] = window
    # no moss: greenish espresso tones on the joints become plain wood
    def greenish(h):
        r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
        return g > r + 6 and g >= b
    for k, pix in parts.items():
        if k in ("chest-window", "crate"):
            continue
        for q, col in list(pix.items()):
            if greenish(col):
                pix[q] = P.earth.wood
    order = [(k, v) for k, v in parts.items()]
    c = build("thing-hollow", order)
    l = c.layer("aether-light"); l.px.update(light)
    return c


# ------------------------------------------------------------------------------------------------
# AETHER LOOM
# ------------------------------------------------------------------------------------------------
def make_loom():
    key = "loom_a"
    parts = parts_of(pixelize(key), key)
    heddle = parts.pop("thread-heddle")
    warp = parts.pop("warp-thread")
    field = set(heddle) | set(warp)
    xs = [x for x, _ in field]; ys = [y for _, y in field]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    brass = ("brass-end-fitting", "brass-shaft", "brass-upper-roller")
    for k in brass[1:]:
        if k in parts:
            parts[k] = tone_map(parts[k], [darker(P.terrazone.hartmark_trim, 0.62),
                                           darker(P.terrazone.hartmark_trim, 0.8), P.terrazone.hartmark_trim,
                                           lighter(P.terrazone.hartmark_trim, 1.15)])
    for k in ("wooden-crossbar", "wooden-foot", "wooden-upright", "wooden-upright-support", "side-spindle",
              "brass-end-fitting"):
        if k in parts:
            parts[k] = tone_map(parts[k], [P.earth.darkest, P.earth.dark, P.earth.leather])
    # trim espresso's stray 1-2 px spikes off the outer uprights (feet keep their full width)
    for k in parts:
        if k != "wooden-foot":
            parts[k] = {q: col for q, col in parts[k].items() if 4 <= q[0] <= 42}
    # clear the espresso interior and string it again in code
    for k in parts:
        parts[k] = {q: col for q, col in parts[k].items()
                    if not (x0 <= q[0] <= x1 and y0 <= q[1] <= y1)}
    back, beam, threads, heddle_bar, cloth, shuttle = {}, {}, {}, {}, {}, {}
    cloth_top = y1 - 6
    bar_y = y0 + 7
    brass_c = P.terrazone.hartmark_trim
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            back[(x, y)] = P.earth.darkest
            if y <= y0 + 1:                          # warp beam wound with light thread
                beam[(x, y)] = P.aether.glow if y == y0 else P.aether.light
                if (x - x0) % 4 == 3:
                    beam[(x, y)] = P.aether.crystal
            elif y >= cloth_top:                     # woven cloth of light on the front beam
                if y == cloth_top:
                    cloth[(x, y)] = P.aether.crystal  # the fell: where the weave is beaten in
                else:                                # weft rows, with the warp ticking through
                    cloth[(x, y)] = P.aether.glow if (y - cloth_top) % 2 else P.aether.light
                    if (y - cloth_top) % 2 == 0 and (x - x0) % 2 == 0:
                        cloth[(x, y)] = P.aether.glow
                    if y == y1:
                        cloth[(x, y)] = P.aether.crystal
            elif (x - x0) % 2 == 0:                  # warp threads
                threads[(x, y)] = P.aether.glow if (x - x0) % 6 == 0 else P.aether.light
    for x in range(x0, x1 + 1):                      # brass heddle bar across the threads
        heddle_bar[(x, bar_y)] = brass_c
        heddle_bar[(x, bar_y + 1)] = darker(brass_c, 0.62)
    breast = {}                                      # wooden breast beam under the cloth
    for x in range(x0, x1 + 1):
        for y in range(y1 + 1, y1 + 4):
            if not any((x, y) in v for v in parts.values()):
                breast[(x, y)] = P.earth.wood if y == y1 + 1 else (P.earth.leather if y == y1 + 2 else P.earth.dark)
    sy = cloth_top - 2                               # shuttle resting on the fell
    for x in range(x0 + 7, x0 + 17):
        shuttle[(x, sy)] = P.earth.oak
        shuttle[(x, sy + 1)] = P.earth.brown
    shuttle[(x0 + 6, sy + 1)] = P.earth.brown
    shuttle[(x0 + 17, sy + 1)] = P.earth.brown
    shuttle[(x0 + 11, sy)] = P.aether.glow           # bobbin of light inside the shuttle
    shuttle[(x0 + 12, sy)] = P.aether.light
    order = [(k, v) for k, v in parts.items() if k not in brass]
    order += [("loom-back", back), ("warp-beam-threads", beam), ("light-threads", threads),
              ("heddle-bar", heddle_bar), ("light-cloth", cloth), ("breast-beam", breast),
              ("shuttle", shuttle)]
    order += [(k, parts[k]) for k in brass if k in parts]
    return build("thing-aether-loom", order)


# ------------------------------------------------------------------------------------------------
# EMBER: iron scuttle + code-drawn heap of dark stones with red-orange heat cracks
# ------------------------------------------------------------------------------------------------
def make_ember():
    key = "ember_b"
    parts = parts_of(pixelize(key), key)
    coal = parts.pop("coal")
    for k in list(parts):
        parts[k] = tone_map(parts[k], [P.stone.black, P.stone.dark, mix(P.stone.dark, P.stone.mid, 0.5)])
    import random
    rnd = random.Random(11)
    region = set(coal)
    xs = [x for x, _ in region]; ys = [y for _, y in region]
    hx, hy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    # lumps of stone: Voronoi cells over the coal heap; the seams between them glow with heat
    seeds = []
    for gy in range(min(ys) - 2, max(ys) + 3, 4):
        for gx in range(min(xs) - 2, max(xs) + 3, 5):
            seeds.append((gx + rnd.uniform(0, 4) + (2 if (gy // 4) % 2 else 0), gy + rnd.uniform(0, 3)))
    stone_cols = [P.earth.darkest, mix(P.stone.dark, P.earth.dark, 0.5), mix(P.stone.black, P.stone.dark, 0.6)]
    seam_hot = {i: rnd.random() for i in range(len(seeds))}
    heap, cracks, hot = {}, {}, {}
    for (x, y) in region:
        ds = sorted((math.hypot(x + 0.5 - sx, (y + 0.5 - sy) * 1.3), i) for i, (sx, sy) in enumerate(seeds))
        (d1, i1), (d2, i2) = ds[0], ds[1]
        col = stone_cols[i1 % 3]
        sx, sy = seeds[i1]
        if (x + 0.5 - sx) + (y + 0.5 - sy) < -2.2:
            col = mix(col, P.stone.mid, 0.35)        # top-left facet catches the light
        heap[(x, y)] = col
        if d2 - d1 < 0.9:
            centre = math.hypot((x - hx) / (max(xs) - min(xs) + 1), (y - hy) / (max(ys) - min(ys) + 1))
            heat = (seam_hot[i1] + seam_hot[i2]) / 2
            if heat > 0.32:
                cracks[(x, y)] = P.warm.ember if centre > 0.28 or heat < 0.55 else P.warm.ember_hot
                if centre < 0.22 and heat > 0.7:
                    hot[(x, y)] = P.ambio.flame_core
            else:
                cracks[(x, y)] = darker(P.stone.black, 0.7)
    order = [(k, v) for k, v in parts.items() if not k.startswith("handle")]
    order += [("ember-stones", heap)]
    order += [(k, v) for k, v in parts.items() if k.startswith("handle")]
    c = build("thing-ember", order)
    for lname, pix in (("heat-cracks", cracks), ("heat-core", hot)):
        l = c.layer(lname); l.px.update(pix)
    return c


if __name__ == "__main__":
    jobs = {"thing-orb": lambda: make_orb(True), "thing-orb-dim": lambda: make_orb(False),
            "thing-drake": make_drake, "thing-hollow": make_hollow, "thing-aether-loom": make_loom,
            "thing-ember": make_ember}
    only = sys.argv[1:] or list(jobs)
    for n in only:
        print(jobs[n]().save(OUT / f"{n}.svg"))
