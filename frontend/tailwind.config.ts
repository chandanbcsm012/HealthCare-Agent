import type { Config } from "tailwindcss";
// `@healthcare/shared-ts`'s package.json `exports` map points "./tailwind-preset" at the raw
// `.ts` source file (no build step ships a `.js`/`.d.ts` for it — see shared/shared-ts/package.json).
// Tailwind v3.4+ loads `tailwind.config.ts` itself via `jiti`, which transparently transpiles any
// `.ts` file it resolves at runtime — including this one pulled in from a workspace package via
// pnpm's symlinked `node_modules` — so a plain ES `import` works with no extra build step on our
// side. If shared-ts ever ships a compiled `dist/tailwind-preset.js`, switch this import to that.
import sharedPreset from "@healthcare/shared-ts/tailwind-preset";

const config: Config = {
  // darkMode is inherited from sharedPreset (["selector", '[data-theme="dark"]']) — not restated
  // here to keep a single source of truth.
  presets: [sharedPreset],
  content: [
    "./src/app/**/*.{ts,tsx}",
    "./src/components/**/*.{ts,tsx}",
    "./src/hooks/**/*.{ts,tsx}",
    "./src/lib/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {},
  },
};

export default config;
