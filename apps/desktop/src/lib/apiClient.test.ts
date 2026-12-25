import { afterEach, describe, expect, it, vi } from "vitest";

import { ApiError } from "@/core/errors";
import { apiRequest } from "@/lib/apiClient";

afterEach(() => {
  vi.restoreAllMocks();
});

describe("apiRequest", () => {
  it("attaches JSON content type and Bearer authorization header when token is provided", async () => {
    const fetchMock = vi.fn<typeof fetch>().mockResolvedValue(
      new Response(JSON.stringify({ id: "user-1" }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      }),
    );
    vi.stubGlobal("fetch", fetchMock);

    const result = await apiRequest<{ id: string }>("/auth/me", {
      method: "GET",
      token: "jwt-secret-token",
    });

    expect(result).toEqual({ id: "user-1" });
    expect(fetchMock).toHaveBeenCalledWith(
      "http://localhost:8000/auth/me",
      expect.objectContaining({
        method: "GET",
        headers: expect.objectContaining({
          "Content-Type": "application/json",
          Authorization: "Bearer jwt-secret-token",
        }),
      }),
    );
  });

  it("omits Authorization header when token is not provided", async () => {
    const fetchMock = vi.fn<typeof fetch>().mockResolvedValue(
      new Response(JSON.stringify({ access_token: "abc", token_type: "bearer" }), {
        status: 200,
      }),
    );
    vi.stubGlobal("fetch", fetchMock);

    await apiRequest("/auth/login", { method: "POST" });

    const [, requestInit] = fetchMock.mock.calls[0];
    const headers = requestInit?.headers as Record<string, string>;
    expect(headers.Authorization).toBeUndefined();
  });

  it("throws ApiError with string detail on 401 responses", async () => {
    const fetchMock = vi.fn<typeof fetch>().mockResolvedValue(
      new Response(JSON.stringify({ detail: "Invalid credentials" }), {
        status: 401,
      }),
    );
    vi.stubGlobal("fetch", fetchMock);

    await expect(apiRequest("/auth/login", { method: "POST" })).rejects.toMatchObject({
      name: "ApiError",
      status: 401,
      detail: "Invalid credentials",
    });
    await expect(apiRequest("/auth/login", { method: "POST" })).rejects.toBeInstanceOf(ApiError);
  });

  it("extracts first Pydantic validation message on 422 responses", async () => {
    const fetchMock = vi.fn<typeof fetch>().mockResolvedValue(
      new Response(
        JSON.stringify({
          detail: [{ msg: "String should have at least 8 characters" }],
        }),
        { status: 422 },
      ),
    );
    vi.stubGlobal("fetch", fetchMock);

    await expect(apiRequest("/auth/register", { method: "POST" })).rejects.toMatchObject({
      status: 422,
      detail: "String should have at least 8 characters",
    });
  });

  it("returns undefined for 204 No Content responses", async () => {
    const fetchMock = vi.fn<typeof fetch>().mockResolvedValue(new Response(null, { status: 204 }));
    vi.stubGlobal("fetch", fetchMock);

    const result = await apiRequest<void>("/sessions/1", { method: "DELETE" });
    expect(result).toBeUndefined();
  });

  it("omits JSON Content-Type header when body is FormData", async () => {
    const fetchMock = vi.fn<typeof fetch>().mockResolvedValue(
      new Response(JSON.stringify({ id: "vp-1" }), {
        status: 201,
        headers: { "Content-Type": "application/json" },
      }),
    );
    vi.stubGlobal("fetch", fetchMock);

    const formData = new FormData();
    formData.append("duration_seconds", "35");

    const result = await apiRequest<{ id: string }>("/voice-profile", {
      method: "POST",
      token: "jwt-secret-token",
      body: formData,
    });

    expect(result).toEqual({ id: "vp-1" });
    const [, requestInit] = fetchMock.mock.calls[0];
    const headers = requestInit?.headers as Record<string, string>;
    expect(headers["Content-Type"]).toBeUndefined();
    expect(headers.Authorization).toBe("Bearer jwt-secret-token");
  });
});
