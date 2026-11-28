"""Generate client/palettes.ts from T3 Code's themePalettes.ts.

Usage: python scripts/generate_palettes.py <themePalettes.ts> <upstream commit>
"""

import json
import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

Appearance = Literal["light", "dark"]

OUTPUT = Path(__file__).resolve().parent.parent / "client" / "palettes.ts"

_BUILT_INS = {
    "T3_CHAT_THEME": ("t3-chat", "T3 Chat"),
    "GROVE_THEME": ("grove", "T3 Grove"),
    "OCEAN_THEME": ("ocean", "T3 Ocean"),
    "EMBER_THEME": ("ember", "T3 Ember"),
    "IRIS_THEME": ("iris", "T3 Iris"),
}

_SHARED_ROLES = {
    "background": "canvas",
    "foreground": "text",
    "border": "border",
    "mutedForeground": "mutedForeground",
    # Paseo also paints dim terminal text with `ring`, so it takes gray text, not T3's focus color.
    "ring": "textMuted",
    "sidebar": "sidebar",
    "sidebarHover": "sidebarRowHover",
    "sidebarSelected": "sidebarRowSelected",
    "surface3": "messageSurface",
    "surface4": "input",
}

ROLES: dict[Appearance, dict[str, str]] = {
    "light": _SHARED_ROLES
    | {"raised": "surfaceRaised", "control": "secondary", "accent": "accent"},
    # Paseo paints the dark workspace with `raised`, so it takes the T3 chat canvas.
    # Paseo labels accent buttons with the canvas color, and T3 Chat's dark `accent` is too dim
    # for that, so dark takes `focus` (identical to `accent` in the other themes).
    "dark": _SHARED_ROLES | {"raised": "canvas", "control": "muted", "accent": "focus"},
}


@dataclass(frozen=True)
class Theme:
    id: str
    label: str
    light: dict[str, str]
    dark: dict[str, str]


def _linear_to_srgb(channel: float) -> int:
    channel = min(max(channel, 0.0), 1.0)
    if channel <= 0.0031308:
        encoded = 12.92 * channel
    else:
        encoded = 1.055 * channel ** (1 / 2.4) - 0.055
    return round(encoded * 255)


def _oklch_to_hex(lightness: float, chroma: float, hue: float) -> str:
    a = chroma * math.cos(math.radians(hue))
    b = chroma * math.sin(math.radians(hue))
    long = (lightness + 0.3963377774 * a + 0.2158037573 * b) ** 3
    medium = (lightness - 0.1055613458 * a - 0.0638541728 * b) ** 3
    short = (lightness - 0.0894841775 * a - 1.2914855480 * b) ** 3
    red = 4.0767416621 * long - 3.3077115913 * medium + 0.2309699292 * short
    green = -1.2684380046 * long + 2.6097574011 * medium - 0.3413193965 * short
    blue = -0.0041960863 * long - 0.7034186147 * medium + 1.7076150703 * short
    return "#" + "".join(f"{_linear_to_srgb(c):02x}" for c in (red, green, blue))


def to_hex(css: str) -> str:
    if re.fullmatch(r"#[0-9a-fA-F]{6}", css):
        return css.lower()
    match = re.fullmatch(
        r"oklch\(([\d.]+) ([\d.]+) ([\d.]+)\)|oklch\(([01]) 0 0\)", css
    )
    if not match:
        raise ValueError(f"Unsupported color: {css}")
    if match[4]:
        return _oklch_to_hex(float(match[4]), 0.0, 0.0)
    return _oklch_to_hex(float(match[1]), float(match[2]), float(match[3]))


def _block(source: str, opening: str) -> str:
    """Return the text between the braces that follow `opening`."""
    match = re.search(opening, source)
    if not match:
        raise ValueError(f"Not found in the T3 source: {opening}")
    depth = 1
    for index in range(match.end(), len(source)):
        depth += {"{": 1, "}": -1}.get(source[index], 0)
        if depth == 0:
            return source[match.end() : index]
    raise ValueError(f"Unclosed block: {opening}")


def _colors(block: str) -> dict[str, str]:
    return dict(re.findall(r'(\w+): "((?:#|oklch\()[^"]*)"', block))


def _built_in(source: str, constant: str) -> Theme:
    theme_id, label = _BUILT_INS[constant]
    body = _block(source, rf"export const {constant}: ThemeDefinition = \{{")
    if 'appearance: "light"' not in body:
        raise ValueError(f"{constant} is no longer light-first")
    variants = _block(body, r"variants: \{")
    return Theme(
        theme_id,
        label,
        light=_colors(_block(body, r"colors: \{")),
        dark=_colors(_block(variants, r"dark: \{")),
    )


def parse_themes(source: str) -> list[Theme]:
    default = Theme(
        "t3-code",
        "T3 Code",
        light=_colors(_block(source, r"T3_CODE_LIGHT_THEME_COLORS: ThemeColors = \{")),
        dark=_colors(_block(source, r"T3_CODE_DARK_THEME_COLORS: ThemeColors = \{")),
    )
    listed = re.search(r"BUILT_IN_THEMES[^=]*= \[([^\]]*)\]", source)
    constants = re.findall(r"\w+_THEME\b", listed[1]) if listed else []
    if constants != list(_BUILT_INS):
        raise ValueError(f"T3 built-in themes changed: {constants}")
    return [default, *(_built_in(source, constant) for constant in constants)]


def map_colors(colors: dict[str, str], appearance: Appearance) -> dict[str, str]:
    return {key: to_hex(colors[role]) for key, role in ROLES[appearance].items()}


def _render_palette(theme: Theme, appearance: Appearance) -> list[str]:
    mapped = map_colors(getattr(theme, appearance), appearance)
    lines = [
        f'      {key}: "{value}", // {ROLES[appearance][key]}'
        for key, value in mapped.items()
    ]
    return [f"    {appearance}: {{", *lines, "    },"]


def render(themes: list[Theme], commit: str) -> str:
    lines = [
        "// Generated by scripts/generate_palettes.py. Do not edit.",
        "// Source: pingdotgg/t3code packages/shared/src/themePalettes.ts (MIT)",
        f"// Commit: {commit}",
        "// Each trailing comment names the T3 color role.",
        "export const palettes = [",
    ]
    for theme in themes:
        lines += [
            "  {",
            f"    id: {json.dumps(theme.id)},",
            f"    name: {json.dumps(theme.label)},",
            *_render_palette(theme, "light"),
            *_render_palette(theme, "dark"),
            "  },",
        ]
    return "\n".join([*lines, "] as const;", ""])


def main(argv: list[str]) -> None:
    source_path, commit = argv
    themes = parse_themes(Path(source_path).read_text(encoding="utf-8"))
    OUTPUT.write_text(render(themes, commit), encoding="utf-8", newline="\n")
    print(f"Wrote {len(themes)} themes to {OUTPUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
