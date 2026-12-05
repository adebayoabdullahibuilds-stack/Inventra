import { readFileSync } from "node:fs";
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { VitePWA } from "vite-plugin-pwa";

const certPath = process.env.INVENTRA_WEB_TLS_CERTFILE;
const keyPath = process.env.INVENTRA_WEB_TLS_KEYFILE;

if (Boolean(certPath) !== Boolean(keyPath)) {
  throw new Error(
    "Set both INVENTRA_WEB_TLS_CERTFILE and INVENTRA_WEB_TLS_KEYFILE.",
  );
}

const https =
  certPath && keyPath
    ? {
        cert: readFileSync(certPath),
        key: readFileSync(keyPath),
      }
    : undefined;

export default defineConfig({
  plugins: [
    react(),
    VitePWA({
      registerType: "autoUpdate",
      includeAssets: ["favicon.svg"],
      manifest: {
        name: "Inventra Mobile Dashboard",
        short_name: "Inventra",
        description: "Connected, read-only view of the Inventra dashboard.",
        theme_color: "#173B32",
        background_color: "#F7F8F5",
        display: "standalone",
        start_url: "/",
        icons: [
          {
            src: "/favicon.svg",
            sizes: "any",
            type: "image/svg+xml",
            purpose: "any maskable",
          },
        ],
      },
      workbox: {
        globPatterns: ["**/*.{html,js,css,svg,woff2}"],
        navigateFallback: "/index.html",
        navigateFallbackDenylist: [/^\/api\//],
      },
    }),
  ],
  server: {
    host: process.env.VITE_DEV_SERVER_HOST ?? "127.0.0.1",
    port: 5173,
    strictPort: true,
    https,
  },
  preview: {
    host: process.env.VITE_DEV_SERVER_HOST ?? "127.0.0.1",
    port: 4173,
    strictPort: true,
    https,
  },
});
