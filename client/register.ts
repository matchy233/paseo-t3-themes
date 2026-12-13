import type { PluginClientContext } from "@getpaseo/plugin/client";
import type { palettes } from "./palettes";

type Palette = (typeof palettes)[number];
type Colors = Parameters<PluginClientContext["addTheme"]>[0]["colors"];

// Not in the published SDK: only apps built from github.com/matchy233/paseo accept it.
interface SystemThemeHost {
  addTheme(contribution: {
    id: string;
    name: string;
    appearance: "system";
    light: Colors;
    dark: Colors;
  }): unknown;
}

export function registerTheme(client: PluginClientContext, palette: Palette) {
  if (registerSystemTheme(client, palette)) return;
  const { id, name, light, dark } = palette;
  client.addTheme({ id: `${id}-light`, name: `${name} Light`, appearance: "light", colors: light });
  client.addTheme({ id: `${id}-dark`, name: `${name} Dark`, appearance: "dark", colors: dark });
}

/** Returns whether this app took the theme: one daemon serves apps that do and apps that don't. */
function registerSystemTheme(client: PluginClientContext, { id, name, light, dark }: Palette) {
  try {
    (client as unknown as SystemThemeHost).addTheme({ id, name, appearance: "system", light, dark });
  } catch {
    return false;
  }
  // Since 0.21 an app skips an unsupported theme without throwing (getpaseo/paseo#12874), so
  // reuse the id: it is a duplicate only where the theme above was registered.
  let removeProbe: () => void;
  try {
    removeProbe = client.addTheme({ id, name, appearance: "light", colors: light });
  } catch {
    return true;
  }
  removeProbe();
  return false;
}
