"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";

import { Button } from "@/components/ui/button";
import { ThemeToggle } from "@/components/theme-toggle";

export function SiteHeader() {
  const pathname = usePathname();
  const [isLoggedIn, setIsLoggedIn] = useState(false);

  useEffect(() => {
    const status = localStorage.getItem("aarogya_logged_in");
    if (status === "true") {
      setIsLoggedIn(true);
    }

    const handleAuthChange = () => {
      const currentStatus = localStorage.getItem("aarogya_logged_in");
      setIsLoggedIn(currentStatus === "true");
    };

    window.addEventListener("aarogya_auth_change", handleAuthChange);
    return () => {
      window.removeEventListener("aarogya_auth_change", handleAuthChange);
    };
  }, []);

  function handleSignIn() {
    localStorage.setItem("aarogya_logged_in", "true");
    setIsLoggedIn(true);
    window.dispatchEvent(new Event("aarogya_auth_change"));
  }

  function handleSignOut() {
    localStorage.removeItem("aarogya_logged_in");
    setIsLoggedIn(false);
    window.dispatchEvent(new Event("aarogya_auth_change"));
  }

  return (
    <header className="sticky top-0 z-40 border-b border-border bg-background/80 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="mx-auto flex h-16 max-w-6xl items-center gap-4 px-4 sm:px-6">
        <Link
          href="/"
          className="shrink-0 rounded-md text-lg font-semibold tracking-tight text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
        >
          Aarogya
        </Link>

        {isLoggedIn && (
          <nav className="hidden md:flex items-center gap-6 ml-6 text-sm font-medium">
            <Link
              href="/dashboard"
              className={`transition-colors hover:text-foreground ${
                pathname === "/dashboard" ? "text-foreground" : "text-foreground-muted"
              }`}
            >
              Dashboard
            </Link>
            <Link
              href="/doctors"
              className={`transition-colors hover:text-foreground ${
                pathname === "/doctors" ? "text-foreground" : "text-foreground-muted"
              }`}
            >
              Doctors
            </Link>
            <Link
              href="/labs"
              className={`transition-colors hover:text-foreground ${
                pathname === "/labs" ? "text-foreground" : "text-foreground-muted"
              }`}
            >
              Labs
            </Link>
            <Link
              href="/family"
              className={`transition-colors hover:text-foreground ${
                pathname === "/family" ? "text-foreground" : "text-foreground-muted"
              }`}
            >
              Family
            </Link>
            <Link
              href="/admin"
              className={`transition-colors hover:text-foreground ${
                pathname === "/admin" ? "text-foreground" : "text-foreground-muted"
              }`}
            >
              Admin Onboarding
            </Link>
          </nav>
        )}

        <div className="ml-auto flex items-center gap-3">
          <ThemeToggle />

          {isLoggedIn ? (
            <div className="flex items-center gap-3">
              <span className="hidden sm:inline text-sm font-medium text-foreground-muted">
                Chandan Kumar
              </span>
              <Button type="button" variant="secondary" size="sm" onClick={handleSignOut}>
                Sign out
              </Button>
            </div>
          ) : (
            <Button type="button" variant="primary" size="sm" onClick={handleSignIn}>
              Sign in
            </Button>
          )}
        </div>
      </div>
    </header>
  );
}
