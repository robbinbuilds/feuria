#!/usr/bin/env python3
"""Build review sheets of every generated element, grouped by category. Nothing is placed on the map.

Usage: feuria_art/.venv/bin/python feuria_art/tools/make_sheets.py
Writes:
  feuria_art/sheets/<category>.svg   one SVG sheet per category (elements scaled up, labelled)
  feuria_art/sheets/<category>.png   raster preview of the same (no labels)
  feuria_art/sheets/index.html       one page with every category; it loads the SVGs from ../out/
Sheets are review documents (they have text labels); the game files are the ones in out/.
"""
import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from preview import draw  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "feuria_art" / "out"
SHEETS = ROOT / "feuria_art" / "sheets"
ALL = []  # (cat, W, H, inner svg) of every category sheet, for the combined sheet
ORDER = [("map", "Base map (neutral)"), ("map-terrain", "Map: terrain pieces"), ("map-places", "Map: places"),
         ("map-units", "Map: ships, units, banners, beacons"), ("map-seasons", "Map: season kits"),
         ("map-states", "Map: parameter states"), ("things", "Things 48×48"), ("icons", "Icons 16×16"),
         ("portraits", "Portraits 64×64"), ("crises", "Crises 320×180"), ("years", "Year scenes 320×180"),
         ("troubles", "Troubles 320×180"), ("turning-points", "Turning points 320×180"),
         ("newspaper", "Newspaper"), ("ui", "Interface")]


def size_of(svg):
    m = re.search(r'viewBox="0 0 (\d+) (\d+)"', svg.read_text()[:400])
    return int(m.group(1)), int(m.group(2))


def scale_for(w, h):
    big = max(w, h)
    return 1 if big >= 300 else 2 if big >= 120 else 3 if big >= 60 else 4 if big >= 30 else 6


def inner(svg, prefix):
    t = svg.read_text()
    body = re.search(r"<svg[^>]*>(.*)</svg>", t, re.S).group(1)
    return re.sub(r'id="([^"]+)"', lambda m: f'id="{prefix}__{m.group(1)}"', body)


def category_sheet(cat, title, files):
    pad, label_h, max_w = 12, 14, 1400
    cells, x, y, row_h = [], pad, pad + 22, 0
    for f in files:
        w, h = size_of(f)
        s = scale_for(w, h)
        cw, ch = w * s, h * s
        if x + cw > max_w and x > pad:
            x, y, row_h = pad, y + row_h + label_h + pad, 0
        cells.append((f, x, y, s, w, h))
        x += max(cw, len(f.stem) * 6) + pad
        row_h = max(row_h, ch)
    W = max(max_w, x) + pad
    H = y + row_h + label_h + pad
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
             f'<rect width="{W}" height="{H}" fill="#efe4c6"/>',
             f'<text x="{pad}" y="18" font-family="monospace" font-size="14" fill="#2b2118">{html.escape(title)}</text>']
    for f, cx, cy, s, w, h in cells:
        parts.append(f'<rect x="{cx}" y="{cy}" width="{w * s}" height="{h * s}" fill="#d9ceb0"/>')
        parts.append(f'<g transform="translate({cx} {cy}) scale({s})" shape-rendering="crispEdges">{inner(f, f.stem)}</g>')
        parts.append(f'<text x="{cx}" y="{cy + h * s + 11}" font-family="monospace" font-size="9" fill="#2b2118">'
                     f'{html.escape(f.stem)} {w}×{h}</text>')
    parts.append("</svg>")
    (SHEETS / f"{cat}.svg").write_text("\n".join(parts))
    ALL.append((cat, W, H, "\n".join(parts[1:-1])))
    # raster preview
    from PIL import Image
    img = Image.new("RGBA", (W, H), (239, 228, 198, 255))
    for f, cx, cy, s, w, h in cells:
        try:
            el = draw(f)
        except Exception as e:  # noqa: BLE001
            print("  preview failed", f.name, e)
            continue
        img.paste((217, 206, 176, 255), (cx, cy, cx + w * s, cy + h * s))
        img.alpha_composite(el.resize((w * s, h * s), Image.NEAREST), (cx, cy))
    from PIL import ImageDraw, ImageFont
    d = ImageDraw.Draw(img)
    try:
        big, small = ImageFont.load_default(size=15), ImageFont.load_default(size=10)
    except TypeError:
        big = small = ImageFont.load_default()
    d.text((pad, 4), title, fill=(43, 33, 24), font=big)
    for f, cx, cy, s, w, h in cells:
        d.text((cx, cy + h * s + 2), f"{f.stem} {w}x{h}", fill=(43, 33, 24), font=small)
    img.convert("RGB").save(SHEETS / f"{cat}.png")
    return cells


def all_sheet(total):
    """Every category sheet stacked into one SVG + PNG (feuria_art/sheets/all.svg / all.png)."""
    from PIL import Image
    W = max(w for _, w, _, _ in ALL)
    head, gap = 40, 10
    H = head + sum(h + gap for _, _, h, _ in ALL)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
           f'<rect width="{W}" height="{H}" fill="#2b2118"/>',
           f'<text x="12" y="27" font-family="monospace" font-size="18" fill="#efe4c6">'
           f'Feuria: every element by category ({total} SVGs, none placed on the map)</text>']
    img = Image.new("RGB", (W, H), (43, 33, 24))
    y = head
    for cat, w, h, body in ALL:
        out.append(f'<svg id="sheet-{cat}" x="0" y="{y}" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>')
        img.paste(Image.open(SHEETS / f"{cat}.png"), (0, y))
        y += h + gap
    out.append("</svg>")
    (SHEETS / "all.svg").write_text("\n".join(out))
    img.save(SHEETS / "all.png")
    print("all.svg / all.png", W, "x", H)


def main():
    SHEETS.mkdir(parents=True, exist_ok=True)
    sections, total = [], 0
    for cat, title in ORDER:
        d = OUT / cat
        files = sorted(d.glob("*.svg")) if d.exists() else []
        if not files:
            continue
        category_sheet(cat, title, files)
        total += len(files)
        items = []
        for f in files:
            w, h = size_of(f)
            s = scale_for(w, h)
            items.append(f'<figure><div class="px" style="width:{w * s}px;height:{h * s}px">'
                         f'<img src="../out/{cat}/{f.name}" width="{w * s}" height="{h * s}" alt="{f.stem}"></div>'
                         f'<figcaption>{f.stem}<span>{w}×{h}</span></figcaption></figure>')
        sections.append(f'<section><h2>{html.escape(title)} <small>{len(files)}</small></h2>'
                        f'<div class="grid">{"".join(items)}</div></section>')
        print(f"{cat}: {len(files)} files")
    page = f"""<!doctype html><html><head><meta charset="utf-8"><title>Feuria elements</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{{background:#2b2118;color:#efe4c6;font:14px/1.4 ui-monospace,monospace;margin:0;padding:16px}}
h1{{font-size:20px;margin:0 0 4px}} h2{{font-size:15px;border-bottom:1px solid #5f432f;padding-bottom:4px;margin:28px 0 10px}}
h2 small{{color:#c7ab80;font-weight:normal}}
.grid{{display:flex;flex-wrap:wrap;gap:14px;align-items:flex-end}}
figure{{margin:0;max-width:100%}}
.px{{max-width:100%;background:repeating-conic-gradient(#d9ceb0 0 25%,#efe4c6 0 50%) 0 0/8px 8px}}
.px img{{image-rendering:pixelated;display:block;max-width:100%;height:auto}}
figcaption{{font-size:11px;color:#e0cfa8;margin-top:3px}} figcaption span{{color:#a5835a;margin-left:6px}}
</style></head><body><h1>Feuria · every element, by category</h1>
<p>{total} separate SVGs, none placed on the map yet. Scaled up with crisp pixels; the checkerboard shows transparency.</p>
{''.join(sections)}</body></html>"""
    (SHEETS / "index.html").write_text(page)
    all_sheet(total)
    print(f"total {total} files -> {SHEETS}")


if __name__ == "__main__":
    main()
