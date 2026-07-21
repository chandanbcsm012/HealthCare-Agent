// @ts-check
// Mirrors shared/shared-ts/eslint.config.js's flat-config style (js.configs.recommended +
// typescript-eslint recommended) for consistency across the workspace, with Next.js's build
// output and generated files ignored.
import js from "@eslint/js";
import tseslint from "typescript-eslint";

export default tseslint.config(
  { ignores: [".next/**", "node_modules/**", "next-env.d.ts"] },
  js.configs.recommended,
  ...tseslint.configs.recommended,
  {
    rules: {
      "@typescript-eslint/no-unused-vars": ["warn", { argsIgnorePattern: "^_" }],
    },
  },
);
