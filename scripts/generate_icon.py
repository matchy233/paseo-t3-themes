# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow==12.0.0"]
# ///
"""Draw assets/icon.png: one dot per theme, in its dark accent, on the T3 Code dark canvas.

Usage: uv run scripts/generate_icon.py
"""

import re
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SIZE = 512
SCALE = 4


def dark_colors(typescript: str, key: str) -> list[str]:
    blocks = re.findall(r"    dark: \{(.*?)\n    \},", typescript, re.DOTALL)
    return [re.search(rf'{key}: "(#\w+)"', block)[1] for block in blocks]


def draw(accents: list[str], canvas: str) -> Image.Image:
    side = SIZE * SCALE
    image = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    pen = ImageDraw.Draw(image)
    pen.rounded_rectangle((0, 0, side - 1, side - 1), radius=side * 0.22, fill=canvas)
    radius = side * 0.115
    for index, accent in enumerate(accents):
        x = side * (0.22 + 0.28 * (index % 3))
        y = side * (0.36 + 0.28 * (index // 3))
        pen.ellipse((x - radius, y - radius, x + radius, y + radius), fill=accent)
    return image.resize((SIZE, SIZE), Image.Resampling.LANCZOS)


def main() -> None:
    typescript = ROOT.joinpath("client", "palettes.ts").read_text(encoding="utf-8")
    canvas = dark_colors(typescript, "background")[0]
    draw(dark_colors(typescript, "accent"), canvas).save(ROOT / "assets" / "icon.png")


if __name__ == "__main__":
    main()
