#!/usr/bin/env python3
"""Generate light/dark branded backgrounds for the Lisu Keyboard .pkg installer."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent
RES = ROOT / "installer" / "Resources"
RES.mkdir(parents=True, exist_ok=True)

W, H = 1227, 600
S = 2  # supersample
LISU = "\ua4ef"  # ꓯ - upside-down A, the keyboard's icon glyph

ARIAL_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
ARIAL = "/System/Library/Fonts/Supplemental/Arial.ttf"
LISU_FONT = "/System/Library/Fonts/Supplemental/NotoSansLisu-Regular.ttf"


def gradient(size, top, bottom):
    img = Image.new("RGB", size)
    d = ImageDraw.Draw(img)
    for y in range(size[1]):
        t = y / max(1, size[1] - 1)
        color = tuple(int(a + (b - a) * t) for a, b in zip(top, bottom))
        d.line((0, y, size[0], y), fill=color)
    return img


def centered_text(draw, xy, text, font, fill, anchor="mm"):
    draw.text(xy, text, font=font, fill=fill, anchor=anchor)


def make(dark: bool) -> Image.Image:
    w, h = W * S, H * S
    if dark:
        top, bottom = (10, 18, 34), (23, 42, 76)
        ink, muted = (245, 249, 255), (150, 175, 210)
        accent, chip = (110, 231, 209), (28, 48, 84, 190)
        glyph_fill = (110, 231, 209, 46)
    else:
        top, bottom = (247, 250, 255), (222, 233, 248)
        ink, muted = (22, 39, 68), (88, 108, 138)
        accent, chip = (29, 116, 166), (255, 255, 255, 210)
        glyph_fill = (29, 116, 166, 34)

    img = gradient((w, h), top, bottom).convert("RGBA")

    # Soft radial glow behind the glyph.
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gx, gy = int(w * 0.80), int(h * 0.48)
    gd.ellipse((gx - 300 * S, gy - 300 * S, gx + 300 * S, gy + 300 * S),
               fill=(*accent[:3], 38 if dark else 28))
    glow = glow.filter(ImageFilter.GaussianBlur(90 * S))
    img = Image.alpha_composite(img, glow)
    d = ImageDraw.Draw(img)

    # Over-sized Lisu glyph watermark.
    gfont = ImageFont.truetype(LISU_FONT, 380 * S)
    d.text((gx, gy), LISU, font=gfont, fill=glyph_fill, anchor="mm")

    # Thin frame and accent rule.
    d.rounded_rectangle((34 * S, 30 * S, w - 34 * S, h - 30 * S),
                        radius=22 * S, outline=(*accent[:3], 90), width=2 * S)
    d.rounded_rectangle((92 * S, 118 * S, 100 * S, 300 * S),
                        radius=4 * S, fill=accent)

    title_font = ImageFont.truetype(ARIAL_BOLD, 66 * S)
    sub_font = ImageFont.truetype(ARIAL, 27 * S)
    small_font = ImageFont.truetype(ARIAL, 19 * S)
    label_font = ImageFont.truetype(ARIAL_BOLD, 17 * S)

    d.text((132 * S, 130 * S), "Lisu Unicode Keyboard", font=title_font, fill=ink)
    d.text((134 * S, 216 * S), "Fraser script for macOS 27", font=sub_font, fill=muted)

    chips = ["48 Unicode characters", "1 CLDR layout", "Native .pkg installer"]
    x = 134 * S
    for label in chips:
        f = label_font.getbbox(label)
        tw = f[2] - f[0]
        d.rounded_rectangle((x, 290 * S, x + tw + 42 * S, 344 * S),
                            radius=27 * S, fill=chip)
        d.text((x + 21 * S, 317 * S), label, font=label_font, fill=accent, anchor="lm")
        x += tw + 60 * S

    d.text((134 * S, 470 * S), "U+A4D0–U+A4FF  •  Unicode 18.0  •  CLDR 43",
           font=small_font, fill=muted)
    d.text((134 * S, 508 * S), "ꓯ   ꓮ   ꓳ   ꓸꓼ   ꓹꓼ   ꓿", font=ImageFont.truetype(LISU_FONT, 21 * S), fill=muted)

    return img.resize((W, H), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    for dark, name in [(False, "background.png"), (True, "background-darkAqua.png")]:
        path = RES / name
        make(dark).convert("RGB").save(path, optimize=True)
        print(f"wrote {path}")
