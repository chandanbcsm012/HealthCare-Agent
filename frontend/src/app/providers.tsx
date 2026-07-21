"use client";

import { useState } from "react";
import type { ReactNode } from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";

/**
 * React Query is the sole server-state layer (see docs/architecture/07-frontend-architecture.md
 * — "no Redux/Zustand duplicating server data"). One `QueryClient` per browser session, created
 * lazily in state so it survives re-renders but not full reloads (App Router SSR-safe pattern).
 */
export function Providers({ children }: { children: ReactNode }) {
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            staleTime: 30_000,
            refetchOnWindowFocus: false,
            retry: 1,
          },
        },
      }),
  );

  return <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>;
}
