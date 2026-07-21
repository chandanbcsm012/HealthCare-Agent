"use client";

import { useEffect, useState } from "react";

import { Button } from "@/components/ui/button";
import { MoonIcon, SunIcon } from "@/components/icons";

const STORAGE_KEY = "theme";
type Theme = "light" | "dark";

/**
 * Small client component — no theming library. Flips `document.documentElement.dataset.theme`
 * (the attribute the shared Tailwind preset's `darkMode: ["selector", '[data-theme="dark"]']`
 * targets) and persists the choice in `localStorage`. The initial theme (before this component
 * mounts) is set synchronously by the inline script in `src/app/layout.tsx` to avoid a
 * flash-of-incorrect-theme on load.
 */
export function ThemeToggle() {
  const [theme, setTheme] = useState<Theme | null>(null);

  useEffect(() => {
    const current = document.documentElement.dataset.theme === "dark" ? "dark" : "light";
    setTheme(current);
  }, []);

  function toggle() {
    const next: Theme = theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    try {
      window.localStorage.setItem(STORAGE_KEY, next);
    } catch {
      // localStorage can throw in private-browsing/storage-restricted contexts — theme still
      // applies for the current page load, it just won't persist.
    }
    setTheme(next);
  }

  const isDark = theme === "dark";

  return (
    <Button
      type="button"
      variant="ghost"
      size="icon"
      onClick={toggle}
      aria-label={isDark ? "Switch to light theme" : "Switch to dark theme"}
    >
      {isDark ? <SunIcon className="h-5 w-5" /> : <MoonIcon className="h-5 w-5" />}
    </Button>
  );
}
