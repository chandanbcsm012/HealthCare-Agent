import type { Config } from "tailwindcss";

import { fontFamily, radiusScale, semanticColorVars, spacingScale, typographyScale } from "./tokens";

function semanticColors(): Record<string, string> {
  return Object.fromEntries(semanticColorVars.map((name) => [name, `var(--color-${name})`]));
}

/**
 * Shared Tailwind preset — frontend/tailwind.config.ts does:
 *
 *   import sharedPreset from "@healthcare/shared-ts/tailwind-preset";
 *   export default { presets: [sharedPreset], content: [...] } satisfies Config;
 */
const preset: Partial<Config> = {
  darkMode: ["selector", '[data-theme="dark"]'],
  theme: {
    extend: {
      colors: semanticColors(),
      borderRadius: radiusScale,
      spacing: spacingScale,
      fontFamily: { sans: [...fontFamily.sans], mono: [...fontFamily.mono] },
      fontSize: Object.fromEntries(
        Object.entries(typographyScale).map(([key, { fontSize, lineHeight }]) => [
          key,
          [fontSize, { lineHeight }],
        ]),
      ),
    },
  },
};

export default preset;
