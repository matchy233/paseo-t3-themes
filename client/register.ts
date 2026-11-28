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

export function registerTheme(client: PluginClientContext, { id, name, light, dark }: Palette) {
  try {
    (client as unknown as SystemThemeHost).addTheme({ id, name, appearance: "system", light, dark });
  } catch {
    // Every app runs this itself, so one daemon serves both kinds of app. Other apps reject
    // "system" before recording the theme, which leaves the ids below free.
    client.addTheme({ id: `${id}-light`, name: `${name} Light`, appearance: "light", colors: light });
    client.addTheme({ id: `${id}-dark`, name: `${name} Dark`, appearance: "dark", colors: dark });
  }
}
