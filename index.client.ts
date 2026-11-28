import type { PluginClientContext } from "@getpaseo/plugin/client";
import { palettes } from "./client/palettes";
import { registerTheme } from "./client/register";

export default function contribute(client: PluginClientContext) {
  for (const palette of palettes) registerTheme(client, palette);
  return () => {};
}
