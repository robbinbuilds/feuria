#!/usr/bin/env python3
"""Print any Feuria pixel SVG in one ink colour, like a woodcut (newspaper pictures, list H).

Usage: python ink.py IN.svg OUT.svg [--size 192x128] [--levels 3]
  Resizes (nearest) to --size if given, then: dark -> solid ink, mid -> sparse hatching/dots,
  light -> paper (transparent). Only #2b2118 or nothing: no greys.
Output keeps one <g id> per ink level (solid / hatch / dots) so the print can be retouched.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pixl import Canvas  # noqa: E402
from preview import draw  # noqa: E402

INK = "#2b2118"


def main():
    a = sys.argv[1:]
    src, dst = a[0], a[1]
    img = draw(src).convert("RGBA")
    if "--size" in a:
        W, H = map(int, a[a.index("--size") + 1].split("x"))
        img = img.resize((W, H))
    W, H = img.size
    c = Canvas(W, H)
    solid, hatch, dots = c.layer("ink-solid"), c.layer("ink-hatch"), c.layer("ink-dots")
    for y in range(H):
        for x in range(W):
            r, g, b, al = img.getpixel((x, y))
            if al < 128:
                continue
            l = (0.299 * r + 0.587 * g + 0.114 * b) / 255
            if l < 0.33:
                solid.dot(x, y, INK)
            elif l < 0.55 and (x + y) % 3 == 0:          # diagonal hatching
                hatch.dot(x, y, INK)
            elif l < 0.75 and x % 3 == 0 and y % 3 == 0:  # sparse dots
                dots.dot(x, y, INK)
    c.save(dst)
    print(dst, f"{W}x{H}", f"{Path(dst).stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
