import Link from "next/link";

import { Button } from "@/components/ui/button";
import { ThemeToggle } from "@/components/theme-toggle";

export function SiteHeader() {
  return (
    <header className="sticky top-0 z-40 border-b border-border bg-background/80 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="mx-auto flex h-16 max-w-6xl items-center gap-4 px-4 sm:px-6">
        <Link
          href="/"
          className="shrink-0 rounded-md text-lg font-semibold tracking-tight text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
        >
          Aarogya
        </Link>

        <div className="ml-auto flex items-center gap-3">
          <div className="hidden w-64 sm:block">
            <label htmlFor="site-search" className="sr-only">
              Search doctors, labs, appointments
            </label>
            <input
              id="site-search"
              type="search"
              placeholder="Search..."
              className="w-full rounded-lg border border-border bg-surface px-3 py-2 text-sm text-foreground placeholder:text-foreground-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
            />
          </div>

          <ThemeToggle />

          <Button type="button" variant="primary" size="sm">
            Sign in
          </Button>
        </div>
      </div>
    </header>
  );
}
