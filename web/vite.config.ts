import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

/** Search results and link previews show only these two, so they must say it too. */
const labelSample = {
  name: "label-sample",
  transformIndexHtml: (html: string) =>
    html
      .replace("</title>", " (made-up sample)</title>")
      .replace(
        /(name="description" content=")[^"]*/,
        "$1A sample with made-up settlements. It shows how a map of flooding and distance to services in Dhaka would work.",
      ),
};

// `--mode real` serves the real settlements, which git ignores. It builds into a folder of its own,
// so an ordinary build can never carry them.
export default defineConfig(({ mode }) => ({
  publicDir: mode === "real" ? "real" : "public",
  // Relative links, so the build works from any folder of a static host.
  base: "./",
  plugins: [react(), mode !== "real" && labelSample],
  build: {
    outDir: mode === "real" ? "dist-real" : "dist",
    chunkSizeWarningLimit: 1500, // MapLibre alone is about 1 MB.
  },
  test: { environment: "jsdom", restoreMocks: true },
}));
