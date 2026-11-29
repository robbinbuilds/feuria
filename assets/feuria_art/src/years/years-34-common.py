"""Shared helpers for unit "years-34" (year-3 and year-4 scene cards). Imported by the two scripts."""
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "feuria_art" / "tools"))
from pixl import Canvas, P, sprite, darker, lighter, mix, OUTLINE  # noqa: E402,F401

PY = sys.executable
WORK = ROOT / "feuria_art" / "work" / "years" / "years-34"
OUT = ROOT / "feuria_art" / "out" / "years"
W, H = 320, 180


def actor(name, size, chibi=True, flip=False):
    """espresso SVG (WORK/esp-<name>.svg) -> Feuria pixel sprite (WORK/px-<name>-<size>.svg)."""
    src = WORK / f"esp-{name}.svg"
    if not src.exists():
        print(f"  (missing espresso {name}, skipped)")
        return None
    dst = WORK / f"px-{name}-{size}.svg"
    args = [PY, str(ROOT / "feuria_art/tools/pixel_scene.py"), str(src), str(dst),
            "--size", size, "--fit", "contain", "--name", name]
    if chibi:
        args.append("--chibi")
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL)
    s = sprite(dst)
    return s.flipped() if flip else s


def put(c, spr, x, y, prefix):
    if spr is not None:
        c.place(spr, x, y, prefix=prefix, anchor="feet")


def bands(layer, y0, colors, heights, x0=0, w=W, edge_dither=True):
    """Horizontal colour bands, with a 2px ordered-dither seam between neighbours."""
    y = y0
    for i, (col, h) in enumerate(zip(colors, heights)):
        layer.rect(x0, y, w, h, col)
        if edge_dither and i + 1 < len(colors):
            layer.dither(x0, y + h - 2, w, 2, colors[i + 1], 0.5)
        y += h
    return y


def ridge(rng, x0, x1, base, amp, step=8):
    """Polyline points for a soft hill crest from x0 to x1 around y=base."""
    pts = []
    for x in range(x0, x1 + step, step):
        pts.append((min(x, x1), base + rng.randint(-amp, amp)))
    return pts


def banner(layer, x, y, w, h, cloth, trim=None, tails=True):
    """A hanging banner (cloth rectangle, swallow-tail bottom) whose top-left corner is (x, y)."""
    layer.rect(x, y, w, h, cloth)
    if tails:
        mid = x + w // 2
        layer.erase(mid - 1, y + h - 1, 3, 1)
        layer.erase(mid, y + h - 2, 1, 1)
    if trim:
        layer.rect(x, y, w, 1, trim)
    return layer
