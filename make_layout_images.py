#!/usr/bin/env python3
"""Render keyboard-layout diagrams for the Lisu Unicode (Basic) layout."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

import build_lisu_layouts as layout

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)

ARIAL = "/System/Library/Fonts/Supplemental/Arial.ttf"
ARIAL_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
LISU_FONT = "/System/Library/Fonts/Supplemental/NotoSansLisu-Regular.ttf"

KEY_W, KEY_H, GAP = 62, 62, 6
ROWS = [
    [("E00", "`"), ("E01", "1"), ("E02", "2"), ("E03", "3"), ("E04", "4"),
     ("E05", "5"), ("E06", "6"), ("E07", "7"), ("E08", "8"), ("E09", "9"),
     ("E10", "0"), ("E11", "-"), ("E12", "=")],
    [("D01", "Q"), ("D02", "W"), ("D03", "E"), ("D04", "R"), ("D05", "T"),
     ("D06", "Y"), ("D07", "U"), ("D08", "I"), ("D09", "O"), ("D10", "P"),
     ("D11", "["), ("D12", "]")],
    [("C01", "A"), ("C02", "S"), ("C03", "D"), ("C04", "F"), ("C05", "G"),
     ("C06", "H"), ("C07", "J"), ("C08", "K"), ("C09", "L"), ("C10", ";"),
     ("C11", "'"), ("C12", "\\")],
    [("B01", "Z"), ("B02", "X"), ("B03", "C"), ("B04", "V"), ("B05", "B"),
     ("B06", "N"), ("B07", "M"), ("B08", ","), ("B09", "."), ("B10", "/")],
]
ROW_X = [56, 56, 78, 112]


def to_keycodes(layer):
    return {layout.ISO_TO_MAC[k]: v for k, v in layer.items() if k in layout.ISO_TO_MAC}


def render(layer, title, subtitle, accent):
    mapping = to_keycodes(layer)
    width = ROW_X[0] + 13 * (KEY_W + GAP) + 40
    height = 150 + 4 * (KEY_H + GAP) + 50
    img = Image.new("RGB", (width, height), "white")
    d = ImageDraw.Draw(img)
    d.text((40, 26), title, font=ImageFont.truetype(ARIAL_BOLD, 28), fill=(22, 39, 68))
    d.text((42, 66), subtitle, font=ImageFont.truetype(ARIAL, 15), fill=(88, 108, 138))
    d.rectangle((40, 100, width - 40, 103), fill=accent)

    for r, row in enumerate(ROWS):
        y = 130 + r * (KEY_H + GAP)
        for c, (iso, label) in enumerate(row):
            code = layout.ISO_TO_MAC[iso]
            value = mapping.get(code, "—") or "—"
            x = ROW_X[r] + c * (KEY_W + GAP)
            d.rounded_rectangle((x, y, x + KEY_W, y + KEY_H), radius=8,
                                fill=(244, 247, 251), outline=(203, 214, 228), width=1)
            d.text((x + 6, y + 4), label, font=ImageFont.truetype(ARIAL, 12),
                   fill=(120, 136, 156))
            font = ImageFont.truetype(LISU_FONT if any(0xA4D0 <= ord(ch) <= 0xA4FF for ch in value) else ARIAL,
                                      22 if len(value) == 1 else 17)
            d.text((x + KEY_W / 2, y + KEY_H / 2 + 5), value, font=font,
                   fill=accent, anchor="mm")

    d.text((42, height - 38),
           "Lisu Unicode (Basic) • Unicode CLDR 43 • macOS 27",
           font=ImageFont.truetype(ARIAL, 13), fill=(140, 154, 172))
    return img


def main():
    base = render(layout.BASIC_BASE, "Lisu Unicode (Basic) — Base layer",
                  "Unshifted keys • Lisu letters resemble Latin capitals by design",
                  (29, 116, 166))
    shift = render(layout.BASIC_SHIFT, "Lisu Unicode (Basic) — Shift layer",
                   "Hold Shift • vowels, tone marks and punctuation", (14, 122, 110))
    for name, img in [("keyboard-basic-base.png", base), ("keyboard-basic-shift.png", shift)]:
        path = DOCS / name
        img.save(path, optimize=True)
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
