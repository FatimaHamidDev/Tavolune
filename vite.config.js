import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Link previews need a full image address. Netlify gives the site's address in URL during the build.
const siteUrl = {
  name: "site-url",
  transformIndexHtml: html => html.replaceAll("__SITE_URL__", process.env.URL || "")
};

export default defineConfig(({ mode }) => ({
  plugins: [react(), siteUrl],
  // "vite build --mode preview" makes a copy that also works inside a sub-folder.
  base: mode === "preview" ? "./" : "/"
}));
