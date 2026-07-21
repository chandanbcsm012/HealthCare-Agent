import path from "node:path";
import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Small runtime image: only the traced production dependency graph ships, not the full
  // node_modules tree. The Dockerfile copies `.next/standalone` + `.next/static` + `public`.
  output: "standalone",
  reactStrictMode: true,

  // This app lives in a pnpm workspace (`frontend/` + `shared/shared-ts/`). Without this, Next's
  // file tracing anchors at `frontend/` and can mis-resolve the monorepo root, which matters for
  // `output: "standalone"` correctly bundling the workspace-linked `@healthcare/shared-ts`
  // package. See https://nextjs.org/docs/app/api-reference/config/next-config-js/output.
  outputFileTracingRoot: path.join(__dirname, ".."),
};

export default nextConfig;
