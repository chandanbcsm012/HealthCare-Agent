export type ClassValue =
  | string
  | number
  | null
  | false
  | undefined
  | ClassValue[]
  | Record<string, boolean | null | undefined>;

/**
 * Small, dependency-free classnames combinator (clsx-alike) used across `components/ui` in the
 * Shadcn composition style: `cn(baseClasses, variantClasses[variant], className)`.
 *
 * Intentionally does not dedupe/merge conflicting Tailwind utilities (that's `tailwind-merge`'s
 * job) — none of this milestone's components pass conflicting utility classes, so the extra
 * dependency isn't pulled in yet. Revisit if `className` overrides start fighting variant classes.
 */
export function cn(...inputs: ClassValue[]): string {
  const classes: string[] = [];

  const push = (input: ClassValue): void => {
    if (!input) return;

    if (typeof input === "string" || typeof input === "number") {
      classes.push(String(input));
      return;
    }

    if (Array.isArray(input)) {
      for (const item of input) push(item);
      return;
    }

    for (const [key, value] of Object.entries(input)) {
      if (value) classes.push(key);
    }
  };

  for (const input of inputs) push(input);

  return classes.join(" ");
}
