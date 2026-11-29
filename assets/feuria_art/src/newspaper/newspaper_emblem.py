#!/usr/bin/env python3
"""paper-emblem (96x48): The Weekly Orb masthead. An orb rising like a sun over hills, short rays.
Run from the repo root: feuria_art/.venv/bin/python feuria_art/src/newspaper/newspaper_emblem.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from newspaper_lib import Canvas, K, M, L, W, print_ink  # noqa: E402

c = Canvas(96, 48)
CX, CY, R = 48, 37, 15          # orb centre sits on the hill line

rays = c.layer("rays")
N = 11
for i in range(N):
    a = math.pi + math.pi * (i + 0.5) / N         # upper half only
    long = i % 2 == 0
    r0, r1 = R + 5, R + (12 if long else 8)
    ca, sa = math.cos(a), math.sin(a)
    steps = (r1 - r0) * 4
    for k in range(steps + 1):
        t = r0 + (r1 - r0) * k / steps
        x, y = int(math.floor(CX + ca * t)), int(math.floor(CY + sa * t))
        rays.dot(x, y, K)
        if long and t < r1 - 1.5:                  # long rays are 2px thick, tapering at the tip
            if abs(sa) > abs(ca):
                rays.dot(x + 1, y, K)
            else:
                rays.dot(x, y + 1, K)

orb = c.layer("orb")
orb.ellipse(CX, CY, R + 2, R + 2, K)              # ink rim
orb.ellipse(CX, CY, R, R, W)                      # glass
glass = c.layer("orb-glass")
for y in range(CY - R, CY + R):                   # hatched crescent toward the lower-right
    for x in range(CX - R, CX + R):
        d0 = (x + 0.5 - CX) ** 2 + (y + 0.5 - CY) ** 2
        d1 = (x + 0.5 - CX + 5) ** 2 + (y + 0.5 - CY + 5) ** 2
        if d0 <= (R - 1) ** 2 and d1 > (R - 2) ** 2:
            glass.dot(x, y, M)
glint = c.layer("orb-glint")
glint.line(CX - 10, CY - 5, CX - 8, CY - 8, K).line(CX - 7, CY - 9, CX - 5, CY - 10, K)

hills = c.layer("hills-back")
hills.poly([(0, 39), (10, 33), (22, 30), (34, 34), (40, 37), (56, 37), (64, 33), (76, 29), (88, 33),
            (96, 38), (96, 44), (0, 44)], M)
for a, b in zip([(0, 39), (10, 33), (22, 30), (34, 34), (40, 37)], [(10, 33), (22, 30), (34, 34), (40, 37), (56, 37)]):
    hills.line(*a, *b, K)
for a, b in zip([(56, 37), (64, 33), (76, 29), (88, 33)], [(64, 33), (76, 29), (88, 33), (95, 38)]):
    hills.line(*a, *b, K)
front = c.layer("hills-front")
front.poly([(0, 48), (0, 43), (10, 40), (24, 39), (38, 41), (50, 39), (64, 41), (78, 39), (90, 40), (96, 43), (96, 48)], K)
furrow = c.layer("hills-furrows")
for y, x0, x1 in ((42, 16, 30), (44, 38, 58), (43, 68, 84), (46, 6, 22), (46, 74, 90), (46, 44, 52)):
    furrow.rect(x0, y, x1 - x0, 1, W)

print_ink(c, "paper-emblem")
