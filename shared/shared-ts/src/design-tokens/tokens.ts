/**
 * Design tokens for the "premium SaaS" visual direction (ChatGPT/Linear/Stripe/Vercel/Notion
 * inspiration). Semantic colors are expressed as CSS custom properties so light/dark mode is a
 * pure attribute switch (`data-theme="dark"`), never a duplicated Tailwind config.
 *
 * Chart/data-visualization colors are intentionally NOT defined here — when a service adds its
 * first chart (Analytics/Recommendation dashboards), follow the `dataviz` skill's palette
 * methodology rather than inventing categorical colors ad hoc.
 */

export const radiusScale = {
  none: "0px",
  sm: "0.375rem",
  md: "0.625rem",
  lg: "0.875rem",
  xl: "1.25rem",
  full: "9999px",
} as const;

export const spacingScale = {
  "3xs": "0.125rem",
  "2xs": "0.25rem",
  xs: "0.5rem",
  sm: "0.75rem",
  md: "1rem",
  lg: "1.5rem",
  xl: "2rem",
  "2xl": "3rem",
  "3xl": "4rem",
  "4xl": "6rem",
} as const;

export const typographyScale = {
  xs: { fontSize: "0.75rem", lineHeight: "1rem" },
  sm: { fontSize: "0.875rem", lineHeight: "1.25rem" },
  base: { fontSize: "1rem", lineHeight: "1.5rem" },
  lg: { fontSize: "1.125rem", lineHeight: "1.75rem" },
  xl: { fontSize: "1.25rem", lineHeight: "1.75rem" },
  "2xl": { fontSize: "1.5rem", lineHeight: "2rem" },
  "3xl": { fontSize: "1.875rem", lineHeight: "2.25rem" },
  "4xl": { fontSize: "2.25rem", lineHeight: "2.5rem" },
} as const;

export const fontFamily = {
  sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"],
  mono: ["JetBrains Mono", "ui-monospace", "SFMono-Regular", "monospace"],
} as const;

/**
 * Semantic color variable names. Actual values live in `globals.css` as `:root` /
 * `[data-theme="dark"]` custom properties (frontend/src/app/globals.css) so Tailwind classes
 * like `bg-surface` resolve correctly in both themes without a rebuild.
 */
export const semanticColorVars = [
  "background",
  "surface",
  "surface-raised",
  "border",
  "foreground",
  "foreground-muted",
  "primary",
  "primary-foreground",
  "success",
  "warning",
  "danger",
  "info",
] as const;

export type SemanticColorVar = (typeof semanticColorVars)[number];

export const motionDurationsMs = {
  instant: 100,
  fast: 150,
  base: 200,
  slow: 300,
  slower: 450,
} as const;
