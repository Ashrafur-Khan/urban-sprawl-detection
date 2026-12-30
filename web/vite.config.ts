import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  // Relative links, so the build works from any folder of a static host.
  base: "./",
  plugins: [react()],
  build: { chunkSizeWarningLimit: 1500 }, // MapLibre alone is about 1 MB.
  test: { environment: "jsdom", restoreMocks: true },
});
