import { defineConfig } from "astro/config";
import tailwind from "@astrojs/tailwind";
import mdx from "@astrojs/mdx";

export default defineConfig({
  site: "https://yourusername.github.io/ViralVerse",
  integrations: [tailwind(), mdx()],
  markdown: {
    syntaxHighlight: "prism",
  },
  output: "static"
});
