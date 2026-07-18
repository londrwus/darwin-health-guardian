/// <reference types="vitest/config" />
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    host: true, // listen on LAN so the app opens on a phone via the PC's IP
    allowedHosts: true, // demo box sits behind a tunnel (trycloudflare hostname)
  },
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: ["./src/test/setup.ts"],
    css: false,
    // Tests are pinned to MSW handlers on localhost:8000 — override the
    // deployment .env.local (empty base = relative URLs behind nginx).
    env: { VITE_API_BASE_URL: "http://localhost:8000" },
  },
});
