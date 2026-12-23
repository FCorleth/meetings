import { describe, expect, it } from "vitest";

import { loginSchema, registerSchema } from "@/schemas/auth";

describe("loginSchema", () => {
  it("accepts valid email and password", () => {
    const parsed = loginSchema.safeParse({
      email: "user@example.com",
      password: "secret",
    });

    expect(parsed.success).toBe(true);
  });

  it("rejects invalid email and empty password", () => {
    const parsed = loginSchema.safeParse({
      email: "not-an-email",
      password: "",
    });

    expect(parsed.success).toBe(false);
  });
});

describe("registerSchema", () => {
  it("accepts valid registration data and trims username whitespace", () => {
    const parsed = registerSchema.safeParse({
      username: "  Jane Doe  ",
      email: "jane@example.com",
      password: "strongpassword123",
    });

    expect(parsed.success).toBe(true);
    if (parsed.success) {
      expect(parsed.data.username).toBe("Jane Doe");
    }
  });

  it("rejects username shorter than 2 characters", () => {
    const parsed = registerSchema.safeParse({
      username: "A",
      email: "jane@example.com",
      password: "strongpassword123",
    });

    expect(parsed.success).toBe(false);
  });

  it("rejects password shorter than 8 characters", () => {
    const parsed = registerSchema.safeParse({
      username: "Jane Doe",
      email: "jane@example.com",
      password: "short",
    });

    expect(parsed.success).toBe(false);
  });
});
