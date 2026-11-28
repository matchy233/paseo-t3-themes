# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow==12.0.0"]
# ///
"""Draw assets/icon.png: "ε⊤" striped with each theme's dark accent on the T3 Code dark canvas.

Usage: uv run scripts/generate_icon.py
"""

import colorsys
import math
import re
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SIZE = 512
SCALE = 4
STROKE = 50
SLANT = 0.5
# "ε⊤" is T3 mirrored, in our own rounded strokes: T3's trademark policy rules out its wordmark.
LINES = [
    ((262, 156), (410, 156)),
    ((336, 156), (336, 356)),
    ((152, 256), (174, 256)),
]
# Center, radius, start and end angle in degrees, clockwise from the positive x axis.
BOWLS = [((152, 206), 50, 90, 328), ((152, 306), 50, 32, 270)]


def dark_colors(typescript: str, key: str) -> list[str]:
    blocks = re.findall(r"    dark: \{(.*?)\n    \},", typescript, re.DOTALL)
    return [re.search(rf'{key}: "(#\w+)"', block)[1] for block in blocks]


def by_hue(colors: list[str]) -> list[str]:
    """Order colors as a rainbow that starts at pink."""

    def turn(color: str) -> float:
        channels = (channel / 255 for channel in ImageColor.getrgb(color))
        return (colorsys.rgb_to_hsv(*channels)[0] - 300 / 360) % 1

    return sorted(colors, key=turn)


def _strokes() -> list[list[tuple[float, float]]]:
    """Each stroke as closely spaced points along its center line."""
    steps = 600
    strokes = [
        [
            (x1 + (x2 - x1) * t / steps, y1 + (y2 - y1) * t / steps)
            for t in range(steps + 1)
        ]
        for (x1, y1), (x2, y2) in LINES
    ]
    for (x, y), radius, start, end in BOWLS:
        angles = (
            math.radians(start + (end - start) * t / steps) for t in range(steps + 1)
        )
        strokes.append(
            [(x + radius * math.cos(a), y + radius * math.sin(a)) for a in angles]
        )
    return strokes


def _letters() -> Image.Image:
    mask = Image.new("L", (SIZE * SCALE, SIZE * SCALE), 0)
    pen = ImageDraw.Draw(mask)
    half = STROKE / 2
    for stroke in _strokes():
        for x, y in stroke:
            box = (x - half, y - half, x + half, y + half)
            pen.ellipse([edge * SCALE for edge in box], fill=255)
    return mask


def _stripes(colors: list[str]) -> Image.Image:
    """Equal slanted bands across the width the letters cover."""
    points = [(x + SLANT * y) for stroke in _strokes() for x, y in stroke]
    reach = STROKE / 2
    first, last = min(points) - reach, max(points) + reach
    width = (last - first) / len(colors)
    side = SIZE * SCALE
    image = Image.new("RGBA", (side, side), colors[0])
    pen = ImageDraw.Draw(image)
    for index, color in enumerate(colors[1:], start=1):
        left = (first + index * width) * SCALE
        pen.polygon(
            [(left, 0), (2 * side, 0), (2 * side, side), (left - SLANT * side, side)],
            fill=color,
        )
    return image


def draw(accents: list[str], canvas: str) -> Image.Image:
    side = SIZE * SCALE
    image = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    ImageDraw.Draw(image).rounded_rectangle(
        (0, 0, side - 1, side - 1), radius=side * 0.22, fill=canvas
    )
    image.paste(_stripes(by_hue(accents)), (0, 0), _letters())
    return image.resize((SIZE, SIZE), Image.Resampling.LANCZOS)


def main() -> None:
    typescript = ROOT.joinpath("client", "palettes.ts").read_text(encoding="utf-8")
    canvas = dark_colors(typescript, "background")[0]
    draw(dark_colors(typescript, "accent"), canvas).save(ROOT / "assets" / "icon.png")


if __name__ == "__main__":
    main()
