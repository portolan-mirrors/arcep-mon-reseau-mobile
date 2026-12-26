#!/usr/bin/env python3
"""Draw the catalog icon as a 64 px PNG: a radio mast with coverage rings.

Not an ARCEP logo; ARCEP's marks are not used. stac-js rejects SVG icons,
hence PNG.

    python3 tools/icon.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "catalog" / "_assets" / "icon.png"
S = 256  # drawn at 4x, saved at 64 px
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=48, fill=255)
card = Image.new("RGBA", (S, S), "#eef3f8")
d = ImageDraw.Draw(card)
cx, cy = 128, 96
for r, c in ((96, "#9ecae1"), (68, "#4292c6"), (40, "#08519c")):  # coverage rings
    d.arc([cx - r, cy - r, cx + r, cy + r], start=200, end=340, fill=c, width=14)
d.polygon([(cx, cy), (cx - 44, 228), (cx + 44, 228)], outline="#1f2d3d", width=12)  # mast
d.line([(cx - 30, 180), (cx + 30, 180)], fill="#1f2d3d", width=10)
d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill="#c51b7d")  # antenna
img.paste(card, (0, 0), mask)
OUT.parent.mkdir(parents=True, exist_ok=True)
img.resize((64, 64), Image.LANCZOS).save(OUT)
print(OUT)
