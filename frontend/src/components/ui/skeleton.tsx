import type { HTMLAttributes } from "react";

import { cn } from "@/lib/cn";

/**
 * Loading primitive used to build skeleton screens that match the final layout's dimensions
 * (avoids layout shift on data arrival) — see the "every screen implements loading/empty/error/
 * success" contract in docs/architecture/07-frontend-architecture.md.
 */
export function Skeleton({ className, ...props }: HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      className={cn(
        "animate-pulse rounded-md bg-border/70 motion-reduce:animate-none",
        className,
      )}
      {...props}
    />
  );
}
