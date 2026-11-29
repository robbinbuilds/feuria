#!/usr/bin/env python3
"""Rasterize Feuria pixel SVGs (rects only, nested <g fill>, optional translate) to PNG for review,
and check the brief's file rules.

Usage:
  python preview.py OUT.png SCALE a.svg [b.svg ...]      contact sheet (one row, checkerboard behind)
  python preview.py --check a.svg [...]                   rule check, one line per file
Needs Pillow.
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

NS = "{http://www.w3.org/2000/svg}"


def draw(path):
    from PIL import Image
    root = ET.parse(path).getroot()
    _, _, w, h = (float(v) for v in root.get("viewBox").split())
    w, h = int(w), int(h)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def walk(el, fill, ox, oy):
        fill = el.get("fill", fill)
        m = re.search(r"translate\(\s*([-\d.]+)[ ,]+([-\d.]+)", el.get("transform", ""))
        if m:
            ox, oy = ox + float(m.group(1)), oy + float(m.group(2))
        if el.tag == NS + "rect" and fill and fill != "none":
            x = int(float(el.get("x", 0)) + ox); y = int(float(el.get("y", 0)) + oy)
            rw, rh = el.get("width"), el.get("height")
            rw = w if rw.endswith("%") else int(float(rw)); rh = h if rh.endswith("%") else int(float(rh))
            img.paste(fill, (x, y, x + rw, y + rh))
        if el.tag == NS + "path" and fill and fill != "none":
            d = el.get("d", "")
            if re.sub(r"M-?\d+ -?\d+h\d+v\d+h-\d+z", "", d).strip():
                raise ValueError(f"{path}: path is not whole-pixel rectangles: {d[:60]}")
            for a, b, c, dd in re.findall(r"M(-?\d+) (-?\d+)h(\d+)v(\d+)h-\d+z", d):
                x, y = int(a) + int(ox), int(b) + int(oy)
                img.paste(fill, (x, y, x + int(c), y + int(dd)))
        for c in el:
            walk(c, fill, ox, oy)
    walk(root, None, 0, 0)
    return img


def sheet(out, scale, files):
    from PIL import Image
    ims = [draw(f) for f in files]
    W = sum(i.width for i in ims) + 4 * (len(ims) + 1)
    H = max(i.height for i in ims) + 8
    bg = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    for y in range(0, H, 4):                      # light checkerboard shows transparency
        for x in range(0, W, 4):
            if (x // 4 + y // 4) % 2:
                bg.paste((232, 232, 232, 255), (x, y, x + 4, y + 4))
    x = 4
    for im in ims:
        bg.alpha_composite(im, (x, 4)); x += im.width + 4
    bg = bg.resize((W * scale, H * scale), Image.NEAREST)
    bg.convert("RGB").save(out)
    print(out, bg.size)


def check(path):
    txt = Path(path).read_text()
    problems = []
    root = ET.fromstring(txt)
    vb = root.get("viewBox", "")
    if not re.fullmatch(r"0 0 \d+ \d+", vb):
        problems.append(f"viewBox '{vb}'")
    if root.get("shape-rendering") != "crispEdges":
        problems.append("no crispEdges")
    for bad in ("<image", "<text", "<filter", "Gradient", "<script", "href=", "<style", "font"):
        if bad in txt:
            problems.append(f"contains {bad}")
    if re.search(r'(?:x|y|width|height)="-?\d+\.\d*[1-9]', txt):
        problems.append("half-pixel coordinates")
    kb = len(txt.encode()) / 1024
    if kb > 200:
        problems.append(f"{kb:.0f} KB > 200 KB")
    print(f"{'OK ' if not problems else 'BAD'} {path} [{vb}] {kb:.0f}KB {'; '.join(problems)}")
    return not problems


if __name__ == "__main__":
    if sys.argv[1] == "--check":
        ok = all([check(f) for f in sys.argv[2:]])
        sys.exit(0 if ok else 1)
    sheet(sys.argv[1], int(sys.argv[2]), sys.argv[3:])
