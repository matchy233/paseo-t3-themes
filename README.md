# T3 Themes for Paseo

The six color themes of [T3 Code](https://github.com/pingdotgg/t3code), each in light and dark, as a
[Paseo](https://paseo.sh) plugin: T3 Code, T3 Chat, Grove, Ocean, Ember and Iris.

This is an unofficial port. It is not affiliated with or endorsed by T3 Tools Inc.

![The six light themes](assets/light.png)

![The six dark themes](assets/dark.png)

## Install

Requires Paseo 0.16.0 or later, on both the daemon and the app.

```bash
paseo plugin install github:matchy233/paseo-t3-themes
```

Then pick a theme under Settings → Appearance.

## What you see in the theme list

| App                                                                 | Entries                                                 |
| ------------------------------------------------------------------- | ------------------------------------------------------- |
| Official Paseo apps                                                 | 12: a light and a dark entry for each theme             |
| Apps built from [matchy233/paseo](https://github.com/matchy233/paseo) | 6: each entry follows the system light/dark setting     |

Each app decides this for itself, so one daemon serves both kinds, also over relay.

## How colors are ported

Paseo themes take 13 colors; T3 Code themes define many more. `scripts/generate_palettes.py` maps
the T3 roles to Paseo's and converts `oklch` to sRGB hex. Each line of `client/palettes.ts` names
the T3 role it came from.

Two choices differ from a one-to-one mapping:

- Dark themes use T3's `focus` color as the accent, because Paseo labels accent buttons with the
  background color and T3 Chat's dark `accent` is too dim for that.
- Dark themes paint the workspace with T3's chat canvas.

Error and warning colors, most terminal colors, syntax highlighting and T3's sidebar artwork stay as
Paseo draws them.

## Development

```bash
npm install
npm run typecheck
npm test
uv run --with pytest pytest
```

To pick up color changes from T3 Code, download `packages/shared/src/themePalettes.ts` and run:

```bash
python scripts/generate_palettes.py path/to/themePalettes.ts <upstream commit>
uv run scripts/generate_icon.py
```

The generator stops with an error if T3 Code adds or removes a theme or changes its color format.

## License

MIT, see [LICENSE](LICENSE). Colors come from T3 Code, MIT, copyright T3 Tools Inc.; see
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
