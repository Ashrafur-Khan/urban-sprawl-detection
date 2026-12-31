import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

// `--mode real` serves the real settlements, which git ignores. It builds into a folder of its own,
// so an ordinary build can never carry them.
export default defineConfig(({ mode }) => ({
  publicDir: mode === "real" ? "real" : "public",
  // Relative links, so the build works from any folder of a static host.
  base: "./",
  plugins: [react()],
  build: {
    outDir: mode === "real" ? "dist-real" : "dist",
    chunkSizeWarningLimit: 1500, // MapLibre alone is about 1 MB.
  },
  test: { environment: "jsdom", restoreMocks: true },
}));
