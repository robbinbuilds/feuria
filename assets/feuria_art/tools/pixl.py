#!/usr/bin/env python3
"""pixl: draw Feuria pixel art in code and save it as layered, whole-pixel SVG.

    import sys; sys.path.insert(0, "feuria_art/tools")
    from pixl import Canvas, P, sprite
    c = Canvas(320, 180)
    sky = c.layer("sky");      sky.rect(0, 0, 320, 90, P.sky.spring)
    hill = c.layer("hill");    hill.poly([(0,120),(80,90),(200,110),(320,95),(320,180),(0,180)], P.green.field)
    hill.shade()                                   # cel shadow on the lower-right edge
    house = c.layer("house");  house.rect(100, 100, 30, 20, P.earth.wood); house.outline()
    c.place(sprite("feuria_art/work/x/keeper.svg"), 150, 60, prefix="keeper")   # an espresso actor
    c.save("feuria_art/out/C/crisis-x.svg")

Layers paint in creation order (later = on top). Each layer becomes <g id=name>; pixels are merged
into rectangles per colour. Hidden pixels are dropped on save, so files stay small.
Coordinates are whole pixels. Colours are '#rrggbb' strings; P gives the shared palette by role.
"""
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTLINE = "#222020"
SHADE = 0.78
LIGHT = 1.15
NS = "{http://www.w3.org/2000/svg}"


class _Ns(dict):
    __getattr__ = dict.__getitem__


def _load_palette():
    data = json.loads((ROOT / "feuria_art" / "style" / "palette.json").read_text())
    return _Ns({k: _Ns(v) for k, v in data.items() if not k.startswith("_")})


P = _load_palette()


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def hexc(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(round(v)))) for v in c)


def darker(h, k=SHADE):
    return hexc([v * k for v in rgb(h)])


def lighter(h, k=LIGHT):
    return hexc([v + (255 - v) * (k - 1) * 2 for v in rgb(h)])


def mix(a, b, t=0.5):
    return hexc([x * (1 - t) + y * t for x, y in zip(rgb(a), rgb(b))])


class Layer:
    def __init__(self, canvas, name):
        self.canvas, self.name, self.px = canvas, name, {}

    # --- primitives -------------------------------------------------------------------------
    def dot(self, x, y, c):
        if 0 <= x < self.canvas.w and 0 <= y < self.canvas.h:
            self.px[(int(x), int(y))] = c
        return self

    def rect(self, x, y, w, h, c):
        for yy in range(int(y), int(y + h)):
            for xx in range(int(x), int(x + w)):
                self.dot(xx, yy, c)
        return self

    def frame(self, x, y, w, h, c):
        self.rect(x, y, w, 1, c); self.rect(x, y + h - 1, w, 1, c)
        self.rect(x, y, 1, h, c); self.rect(x + w - 1, y, 1, h, c)
        return self

    def line(self, x0, y0, x1, y1, c):
        x0, y0, x1, y1 = map(int, (x0, y0, x1, y1))
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            self.dot(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy; x0 += sx
            if e2 <= dx:
                err += dx; y0 += sy
        return self

    def poly(self, pts, c):
        """Filled polygon (scanline, pixel centres)."""
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            cy = y + 0.5
            xs = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if (y0 <= cy < y1) or (y1 <= cy < y0):
                    xs.append(x0 + (cy - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for a, b in zip(xs[0::2], xs[1::2]):
                for x in range(int(round(a)), int(round(b))):
                    self.dot(x, y, c)
        return self

    def ellipse(self, cx, cy, rx, ry, c, fill=True):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                d = ((x + 0.5 - cx) / max(rx, 0.5)) ** 2 + ((y + 0.5 - cy) / max(ry, 0.5)) ** 2
                if d <= 1 and (fill or d > 0.6):
                    self.dot(x, y, c)
        return self

    def dither(self, x, y, w, h, c, density=0.5):
        """Ordered (Bayer 4x4) dither of colour c over a rectangle: density 0..1."""
        bayer = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
        for yy in range(int(y), int(y + h)):
            for xx in range(int(x), int(x + w)):
                if (bayer[yy % 4][xx % 4] + 0.5) / 16 < density:
                    self.dot(xx, yy, c)
        return self

    def grid(self, rows, x, y, colors):
        """Draw ASCII pixel art: rows of chars, colors maps char -> '#hex' ('.' or ' ' = empty)."""
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in colors:
                    self.dot(x + i, y + j, colors[ch])
        return self

    # --- styling ----------------------------------------------------------------------------
    def shade(self, k=SHADE):
        """Cel shadow: darken pixels on the lower-right edge of each colour region."""
        src = dict(self.px)
        for (x, y), c in src.items():
            if src.get((x + 1, y)) != c or src.get((x, y + 1)) != c:
                self.px[(x, y)] = darker(c, k)
        return self

    def highlight(self, k=LIGHT):
        """Light from the top-left: lighten pixels on the upper edge of each colour region."""
        src = dict(self.px)
        for (x, y), c in src.items():
            if src.get((x, y - 1)) != c:
                self.px[(x, y)] = lighter(c, k)
        return self

    def outline(self, c=OUTLINE):
        """1px outline around this layer's silhouette (drawn outside it, in the same layer)."""
        for (x, y) in list(self.px):
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if (nx, ny) not in self.px:
                    self.dot(nx, ny, c)
        return self

    def recolor(self, mapping):
        self.px = {p: mapping.get(c, c) for p, c in self.px.items()}
        return self

    def keep_only(self, x, y, w, h):
        self.px = {(a, b): c for (a, b), c in self.px.items() if x <= a < x + w and y <= b < y + h}
        return self

    def erase(self, x, y, w, h):
        self.px = {(a, b): c for (a, b), c in self.px.items() if not (x <= a < x + w and y <= b < y + h)}
        return self


class Sprite:
    """Pixels of an existing pixel SVG, grouped by part: {part_name: {(x,y): color}}."""

    def __init__(self, parts, w, h):
        self.parts, self.w, self.h = parts, w, h

    def flipped(self):
        return Sprite({k: {(self.w - 1 - x, y): c for (x, y), c in v.items()} for k, v in self.parts.items()},
                      self.w, self.h)

    def bbox(self):
        pts = [p for v in self.parts.values() for p in v]
        xs = [x for x, _ in pts]; ys = [y for _, y in pts]
        return min(xs), min(ys), max(xs) + 1, max(ys) + 1


def sprite(path):
    """Load a pixel SVG made by pixel_scene.py / pixl (rects inside <g fill>, parts = <g data-part|id>)."""
    root = ET.parse(path).getroot()
    _, _, w, h = (int(float(v)) for v in root.get("viewBox").split())
    parts = {}

    def walk(el, fill, part, ox, oy):
        fill = el.get("fill", fill)
        part = el.get("data-part") or (el.get("id") if el.tag == NS + "g" and el.get("id") else part)
        m = re.search(r"translate\(\s*([-\d.]+)[ ,]+([-\d.]+)", el.get("transform", ""))
        if m:
            ox, oy = ox + int(float(m.group(1))), oy + int(float(m.group(2)))
        if fill and fill != "none" and el.get("id") != "background":
            for x0, y0, rw, rh in shapes(el):
                for yy in range(y0 + oy, y0 + oy + rh):
                    for xx in range(x0 + ox, x0 + ox + rw):
                        parts.setdefault(part or "sprite", {})[(xx, yy)] = fill
        for ch in el:
            walk(ch, fill, part, ox, oy)
    walk(root, None, None, 0, 0)
    return Sprite(parts, w, h)


class Canvas:
    def __init__(self, w, h):
        self.w, self.h, self.layers = w, h, []

    def layer(self, name):
        name = re.sub(r"[^a-zA-Z0-9_-]+", "-", name).strip("-")
        for l in self.layers:
            if l.name == name:
                return l
        l = Layer(self, name)
        self.layers.append(l)
        return l

    def place(self, spr, x, y, prefix="sprite", anchor="topleft"):
        """Copy a Sprite onto the canvas as layers '<prefix>_<part>'. anchor='feet' puts the sprite's
        bottom-centre at (x, y) (use for figures standing on a ground line)."""
        if anchor == "feet":
            bx0, by0, bx1, by1 = spr.bbox()
            x, y = x - (bx0 + bx1) // 2, y - by1
        for part, pix in spr.parts.items():
            short = part.split("_", 1)[-1] if part.startswith(prefix) else part
            l = self.layer(f"{prefix}_{short}")
            for (px, py), c in pix.items():
                l.dot(px + x, py + y, c)
        return self

    def save(self, path, title=None):
        """Write the SVG. Pixels covered by later layers are dropped. Empty layers are skipped."""
        owner = {}
        for i, l in enumerate(self.layers):
            for p in l.px:
                owner[p] = i
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
               f'width="{self.w * 4}" height="{self.h * 4}" shape-rendering="crispEdges">']
        for i, l in enumerate(self.layers):
            by_color = {}
            for p, c in l.px.items():
                if owner.get(p) == i:
                    by_color.setdefault(c, []).append(p)
            if not by_color:
                continue
            out.append(f'<g id="{l.name}">')
            for c, cells in sorted(by_color.items()):
                out.append(f'<path fill="{c}" d="{_path(cells)}"/>')
            out.append("</g>")
        out.append("</svg>")
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text("\n".join(out) + "\n")
        return path


def shapes(el):
    """Whole-pixel rectangles of a <rect> or a compact <path d="Mx yhWvHh-Wz...">."""
    if el.tag == NS + "rect":
        return [(int(float(el.get("x", 0))), int(float(el.get("y", 0))),
                 int(float(el.get("width"))), int(float(el.get("height"))))]
    if el.tag == NS + "path":
        return [(int(a), int(b), int(c), int(d)) for a, b, c, d in
                re.findall(r"M(-?\d+) (-?\d+)h(\d+)v(\d+)h-\d+z", el.get("d", ""))]
    return []


def _path(cells):
    """Merged rectangles as one compact path: M x y h w v h h -w z per rectangle."""
    out = []
    for r in re.finditer(r'x="(\d+)" y="(\d+)" width="(\d+)" height="(\d+)"', _rects(cells)):
        x, y, w, h = r.groups()
        out.append(f"M{x} {y}h{w}v{h}h-{w}z")
    return "".join(out)


def _rects(cells):
    rows = {}
    for x, y in cells:
        rows.setdefault(y, []).append(x)
    runs = {}
    for y in sorted(rows):
        xs = sorted(rows[y])
        s = p = xs[0]
        for x in xs[1:] + [None]:
            if x is not None and x == p + 1:
                p = x; continue
            runs.setdefault((s, p), []).append(y)
            if x is not None:
                s = p = x
    out = []
    for (a, b), ys in runs.items():
        y0 = p = ys[0]
        for y in ys[1:] + [None]:
            if y is not None and y == p + 1:
                p = y; continue
            out.append(f'<rect x="{a}" y="{y0}" width="{b - a + 1}" height="{p - y0 + 1}"/>')
            if y is not None:
                y0 = p = y
    return "".join(out)
