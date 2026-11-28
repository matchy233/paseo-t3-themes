<h3 align="center">
  <img src="assets/icon.png" width="80" alt="Logo"><br><br>
  ε⊤ Themes
</h3>

<p align="center">
  A port of <a href="https://github.com/pingdotgg/t3code">T3 Code</a> themes for <a href="https://paseo.sh">Paseo</a>
</p>

<p align="center">
  <a href="#previews">Previews</a>
  ·
  <a href="#install">Install</a>
  ·
  <a href="#choose-a-theme">Choose a theme</a>
  ·
  <a href="#what-changes">What changes</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Paseo-%E2%89%A5%200.16.0-7253b9?style=flat-square" alt="Paseo 0.16.0 or later">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-1b7d50?style=flat-square" alt="MIT license"></a>
</p>

<p align="center">
  <img src="assets/preview.png" alt="The Paseo sidebar in all six themes, light above dark: T3 Code, T3 Chat, T3 Grove, T3 Ocean, T3 Ember, T3 Iris">
</p>

<p align="center">
  Six color themes, each in light and dark:<br>
  <b>T3 Code</b>, <b>T3 Chat</b>, <b>T3 Grove</b>, <b>T3 Ocean</b>, <b>T3 Ember</b>, and <b>T3 Iris</b>.<br>
  An unofficial port, not affiliated with or endorsed by T3 Tools Inc.
</p>

## Previews

<details>
<summary>☀️ Light</summary>

![T3 Code Light, T3 Chat Light, T3 Grove Light, T3 Ocean Light, T3 Ember Light, and T3 Iris Light](assets/light.png)

| Theme | `background` | `sidebar` | `foreground` | `accent` |
| --- | --- | --- | --- | --- |
| **T3 Code Light** | `#fcfcfc` | `#fafafa` | `#27272a` | `#1b4ed8` |
| **T3 Chat Light** | `#fdf7fd` | `#f2e1f4` | `#501854` | `#db2777` |
| **T3 Grove Light** | `#f3f7f4` | `#e2ede7` | `#241523` | `#1b7d50` |
| **T3 Ocean Light** | `#f5f7f8` | `#e4ecf2` | `#241523` | `#2672af` |
| **T3 Ember Light** | `#f9f7f5` | `#f3eae5` | `#241523` | `#ae552a` |
| **T3 Iris Light** | `#f8f7f9` | `#edeaf4` | `#241523` | `#7253b9` |

</details>

<details>
<summary>🌙 Dark</summary>

![T3 Code Dark, T3 Chat Dark, T3 Grove Dark, T3 Ocean Dark, T3 Ember Dark, and T3 Iris Dark](assets/dark.png)

| Theme | `background` | `sidebar` | `foreground` | `accent` |
| --- | --- | --- | --- | --- |
| **T3 Code Dark** | `#0a0a0a` | `#000000` | `#f5f5f5` | `#346bf1` |
| **T3 Chat Dark** | `#1f1a24` | `#171018` | `#f9f8fb` | `#db2777` |
| **T3 Grove Dark** | `#1b2821` | `#21362b` | `#fffaff` | `#69d69a` |
| **T3 Ocean Dark** | `#17212b` | `#1e2d3b` | `#fffaff` | `#70b9ee` |
| **T3 Ember Dark** | `#291e1a` | `#39281f` | `#fffaff` | `#f09a64` |
| **T3 Iris Dark** | `#1d1929` | `#272139` | `#fffaff` | `#9d7df2` |

</details>

## Install

Requires Paseo **0.16.0** or later on both the daemon and the app, with plugins enabled on the daemon (**Settings → Plugins**).

```bash
paseo plugin install github:matchy233/paseo-t3-themes --ref main
```

(`paseo plugin add` is an alias for `paseo plugin install`.)

Update or remove the plugin with:

```bash
paseo plugin update t3-themes
paseo plugin remove t3-themes
```

## Choose a theme

Open **Settings → Appearance** and select one of these 12 entries:

| Theme | Light entry | Dark entry |
| --- | --- | --- |
| **T3 Code** | `T3 Code Light` | `T3 Code Dark` |
| **T3 Chat** | `T3 Chat Light` | `T3 Chat Dark` |
| **T3 Grove** | `T3 Grove Light` | `T3 Grove Dark` |
| **T3 Ocean** | `T3 Ocean Light` | `T3 Ocean Dark` |
| **T3 Ember** | `T3 Ember Light` | `T3 Ember Dark` |
| **T3 Iris** | `T3 Iris Light` | `T3 Iris Dark` |

Tested on the official Paseo web app (0.18.1). Phone apps and relay connections have not been tested.

## What changes

- Only app colors change (the 13 Paseo theme tokens in [`client/palettes.ts`](client/palettes.ts)).
- Error and warning colors, most terminal colors, syntax highlighting, and T3's sidebar artwork stay as Paseo draws them.
- Dark themes use T3's `focus` color for `accent`. Paseo labels accent buttons with the background color, and T3 Chat Dark's `accent` is too dim for button text (`focus` and `accent` are identical in the other five dark themes).

<details>
<summary>Color role mapping</summary>

| Paseo token | T3 role (light) | T3 role (dark) |
| --- | --- | --- |
| `background` | `canvas` | `canvas` |
| `foreground` | `text` | `text` |
| `border` | `border` | `border` |
| `mutedForeground` | `mutedForeground` | `mutedForeground` |
| `ring` | `textMuted` | `textMuted` |
| `sidebar` | `sidebar` | `sidebar` |
| `sidebarHover` | `sidebarRowHover` | `sidebarRowHover` |
| `sidebarSelected` | `sidebarRowSelected` | `sidebarRowSelected` |
| `surface3` | `messageSurface` | `messageSurface` |
| `surface4` | `input` | `input` |
| `raised` | `surfaceRaised` | `canvas` |
| `control` | `secondary` | `muted` |
| `accent` | `accent` | `focus` |

</details>

## Development

```bash
npm install
npm run typecheck
npm test
uv run --with pytest pytest
```

To regenerate [`client/palettes.ts`](client/palettes.ts) and [`assets/icon.png`](assets/icon.png) from T3 Code's `packages/shared/src/themePalettes.ts`:

```bash
python scripts/generate_palettes.py path/to/themePalettes.ts <upstream commit>
uv run scripts/generate_icon.py
```

## License

MIT, see [LICENSE](LICENSE). Colors are derived from [T3 Code](https://github.com/pingdotgg/t3code), MIT License, copyright T3 Tools Inc.; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
