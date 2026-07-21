import { describe, expect, it } from "vitest";

import { cn } from "./cn";

describe("cn", () => {
  it("joins plain string arguments", () => {
    expect(cn("a", "b", "c")).toBe("a b c");
  });

  it("drops falsy values", () => {
    expect(cn("a", false, undefined, null, "", "b")).toBe("a b");
  });

  it("flattens nested arrays", () => {
    expect(cn("a", ["b", "c", ["d"]])).toBe("a b c d");
  });

  it("includes object keys only when their value is truthy", () => {
    expect(cn({ a: true, b: false, c: undefined, d: 1 > 0 })).toBe("a d");
  });

  it("supports the variant-class composition pattern used by components/ui", () => {
    const variant = "primary";
    const variantClasses: Record<string, string> = {
      primary: "bg-primary text-primary-foreground",
      ghost: "bg-transparent",
    };
    expect(cn("inline-flex items-center", variantClasses[variant], undefined)).toBe(
      "inline-flex items-center bg-primary text-primary-foreground",
    );
  });
});
