"""Regenerating from a new T3 Code release must either port every color or stop loudly."""

import re

import generate_palettes as gen
import pytest

ROLES = sorted({role for mapping in gen.ROLES.values() for role in mapping.values()})
CONSTANTS = ["T3_CHAT_THEME", "GROVE_THEME", "OCEAN_THEME", "EMBER_THEME", "IRIS_THEME"]


def colors(value: str) -> str:
    return "".join(f'\n    {role}: "{value}",' for role in ROLES)


def t3_source(constants: list[str] = CONSTANTS, appearance: str = "light") -> str:
    themes = "".join(
        f"""
export const {name}: ThemeDefinition = {{
  id: "x",
  appearance: "{appearance}",
  colors: {{{colors("oklch(1 0 0)")}
  }},
  variants: {{
    dark: {{{colors("oklch(0 0 0)")}
    }},
  }},
  sidebarArtwork: true,
}};
"""
        for name in CONSTANTS
    )
    return f"""
export const T3_CODE_LIGHT_THEME_COLORS: ThemeColors = {{{colors("#FCFCFC")}
}};
export const T3_CODE_DARK_THEME_COLORS: ThemeColors = {{{colors("#0A0A0A")}
}};
{themes}
export const BUILT_IN_THEMES: ReadonlyArray<ThemeDefinition> = [
  {", ".join(constants)},
];
"""


def test_command_writes_every_theme_with_the_source_commit(tmp_path, monkeypatch):
    source = tmp_path / "themePalettes.ts"
    source.write_text(t3_source(), encoding="utf-8")
    output = tmp_path / "palettes.ts"
    monkeypatch.setattr(gen, "OUTPUT", output)

    gen.main([str(source), "0123abc"])

    written = output.read_text(encoding="utf-8")
    assert "// Commit: 0123abc\n" in written
    assert re.findall(r'^    id: "(.+)",$', written, re.MULTILINE) == [
        "t3-code", "t3-chat", "grove", "ocean", "ember", "iris",
    ]  # fmt: skip
    assert '      background: "#fcfcfc", // canvas\n' in written
    assert '      background: "#000000", // canvas\n' in written


@pytest.mark.parametrize(
    ("css", "expected"),
    [
        ("#1B4ED8", "#1b4ed8"),
        ("oklch(1 0 0)", "#ffffff"),
        ("oklch(0.627955 0.257683 29.2339)", "#ff0000"),
        ("oklch(0.866440 0.294827 142.4953)", "#00ff00"),
        ("oklch(0.452014 0.313214 264.052)", "#0000ff"),
        # T3 Iris: dark end of the sRGB curve and a mid tone.
        ("oklch(0.976531 0.003855 303.226)", "#f8f7f9"),
    ],
)
def test_css_colors_become_srgb_hex(css, expected):
    assert gen.to_hex(css) == expected


def test_channels_outside_srgb_are_clipped():
    green = gen.to_hex("oklch(0.7 0.4 150)")
    assert (green[1:3], green[5:7]) == ("00", "00")


@pytest.mark.parametrize(
    "css", ["rgb(0 0 0)", "oklch(0.5 0.1 20 / 50%)", "#fff", "var(--accent)"]
)
def test_a_color_format_paseo_cannot_take_stops_generation(css):
    with pytest.raises(ValueError, match="Unsupported color"):
        gen.to_hex(css)


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (t3_source(constants=[*CONSTANTS, "NEW_THEME"]), "built-in themes changed"),
        (t3_source(constants=CONSTANTS[:-1]), "built-in themes changed"),
        (t3_source(appearance="dark"), "no longer light-first"),
        (t3_source().replace("BUILT_IN_THEMES", "THEMES"), "built-in themes changed"),
        (t3_source().replace("export const GROVE_THEME", "const RENAMED"), "Not found"),
        ("export const T3_CODE_LIGHT_THEME_COLORS: ThemeColors = {", "Unclosed block"),
    ],
)
def test_an_upstream_layout_change_stops_generation(source, message):
    with pytest.raises(ValueError, match=message):
        gen.parse_themes(source)


def test_accent_comes_from_focus_in_dark_and_accent_in_light():
    raw = {role: "#000000" for role in ROLES} | {
        "accent": "#a3004c",
        "focus": "#db2777",
    }
    assert gen.map_colors(raw, "dark")["accent"] == "#db2777"
    assert gen.map_colors(raw, "light")["accent"] == "#a3004c"
