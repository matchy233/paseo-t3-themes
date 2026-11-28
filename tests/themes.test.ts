import type { PluginClientContext } from "@getpaseo/plugin/client";
import { describe, expect, test } from "vitest";
import contribute from "../index.client";

const COLOR_KEYS = [
  "accent",
  "background",
  "border",
  "control",
  "foreground",
  "mutedForeground",
  "raised",
  "ring",
  "sidebar",
  "sidebarHover",
  "sidebarSelected",
  "surface3",
  "surface4",
];

type Contribution = {
  id: string;
  name: string;
  appearance: "light" | "dark" | "system";
  colors?: Record<string, string>;
  light?: Record<string, string>;
  dark?: Record<string, string>;
};

/** Stands in for a Paseo app: `official` rejects "system", `fork` accepts it. */
function load(app: "official" | "fork") {
  const themes: Contribution[] = [];
  contribute({
    addTheme(theme: Contribution) {
      if (app === "official" && theme.appearance === "system") throw new Error("Invalid input");
      if (themes.some(({ id }) => id === theme.id)) throw new Error(`Duplicate theme: ${theme.id}`);
      themes.push(theme);
      return () => {};
    },
  } as unknown as PluginClientContext);
  return themes;
}

const palettesOf = (theme: Contribution) =>
  theme.appearance === "system" ? [theme.light, theme.dark] : [theme.colors];

describe("official Paseo apps", () => {
  test("list a light and a dark entry for each T3 theme", () => {
    expect(load("official").map(({ name }) => name)).toEqual(
      ["T3 Code", "T3 Chat", "T3 Grove", "T3 Ocean", "T3 Ember", "T3 Iris"].flatMap((name) => [
        `${name} Light`,
        `${name} Dark`,
      ]),
    );
  });

  test("keep stable ids, because the app stores the selected theme by id", () => {
    expect(load("official").map(({ id }) => id)).toEqual(
      ["t3-code", "t3-chat", "grove", "ocean", "ember", "iris"].flatMap((id) => [
        `${id}-light`,
        `${id}-dark`,
      ]),
    );
  });
});

describe("apps with system themes", () => {
  test("list one entry per T3 theme that holds both palettes", () => {
    const themes = load("fork");
    expect(themes.map(({ id, appearance }) => [id, appearance])).toEqual(
      ["t3-code", "t3-chat", "grove", "ocean", "ember", "iris"].map((id) => [id, "system"]),
    );
  });

  test("paint the same colors as the separate entries on official apps", () => {
    expect(load("fork").flatMap(palettesOf)).toEqual(load("official").flatMap(palettesOf));
  });
});

test.each(["official", "fork"] as const)("every %s palette passes Paseo's color schema", (app) => {
  for (const colors of load(app).flatMap(palettesOf)) {
    expect(Object.keys(colors!).sort()).toEqual(COLOR_KEYS);
    for (const color of Object.values(colors!)) expect(color).toMatch(/^#[0-9a-f]{6}$/);
  }
});

test("a theme no app accepts fails the plugin load instead of disappearing", () => {
  const rejectAll = {
    addTheme() {
      throw new Error("Must be a hex color");
    },
  } as unknown as PluginClientContext;
  expect(() => contribute(rejectAll)).toThrow("Must be a hex color");
});
