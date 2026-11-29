#!/usr/bin/env python3
"""Create a macOS input-source icon: a gray rounded badge with a white ꓯ.

ꓯ (U+A4EF, Lisu letter AE) is the script's upside-down A. The badge style
matches the familiar macOS rounded-square app icon look.
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FONT_PATH = Path("/System/Library/Fonts/Supplemental/NotoSansLisu-Regular.ttf")
GLYPH = "\ua4ef"  # ꓯ LISU LETTER AE - visually an upside-down A
ICONSET = ROOT / "LisuIcons.iconset"
ICNS = ROOT / "LisuUnicode.icns"

SIZES = [16, 32, 128, 256, 512]


def render(size: int) -> Image.Image:
    # Supersample for clean edges at small menu-bar sizes.
    scale = 4
    canvas = size * scale
    image = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    # Rounded-square badge, similar to macOS app icons.
    inset = max(1, int(canvas * 0.02))
    draw.rounded_rectangle(
        (inset, inset, canvas - inset, canvas - inset),
        radius=max(2, int(canvas * 0.22)),
        fill=(142, 142, 147, 255),  # system gray
    )

    # White upside-down A glyph, centered.
    font = ImageFont.truetype(str(FONT_PATH), int(canvas * 0.74))
    box = draw.textbbox((0, 0), GLYPH, font=font)
    width, height = box[2] - box[0], box[3] - box[1]
    x = (canvas - width) / 2 - box[0]
    y = (canvas - height) / 2 - box[1]
    draw.text((x, y), GLYPH, font=font, fill=(255, 255, 255, 255))
    return image.resize((size, size), Image.Resampling.LANCZOS)


def main():
    ICONSET.mkdir(exist_ok=True)
    for size in SIZES:
        image = render(size)
        image.save(ICONSET / f"icon_{size}x{size}.png")
        image.resize((size * 2, size * 2), Image.Resampling.LANCZOS).save(
            ICONSET / f"icon_{size}x{size}@2x.png"
        )
    print(f"rendered icon set in {ICONSET}")


if __name__ == "__main__":
    main()
