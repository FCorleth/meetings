import { afterEach, describe, expect, it, vi } from "vitest";

import { ApiError } from "@/core/errors";
import { authApiRequest } from "@/lib/authApiClient";
import * as tokenStore from "@/lib/tokenStore";

afterEach(() => {
  vi.restoreAllMocks();
});

describe("authApiRequest", () => {
  it("throws 401 ApiError without calling fetch when token is missing", async () => {
    vi.spyOn(tokenStore, "getAuthToken").mockResolvedValue(null);
    const fetchMock = vi.fn<typeof fetch>();
    vi.stubGlobal("fetch", fetchMock);

    await expect(authApiRequest("/voice-profile/me")).rejects.toMatchObject({
      name: "ApiError",
      status: 401,
      detail: "Authentication required",
    });
    await expect(authApiRequest("/voice-profile/me")).rejects.toBeInstanceOf(ApiError);
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("attaches stored Bearer token and delegates to apiRequest", async () => {
    vi.spyOn(tokenStore, "getAuthToken").mockResolvedValue("stored-jwt");
    const fetchMock = vi.fn<typeof fetch>().mockResolvedValue(
      new Response(JSON.stringify({ id: "vp-1" }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      }),
    );
    vi.stubGlobal("fetch", fetchMock);

    const result = await authApiRequest<{ id: string }>("/voice-profile/me", {
      method: "GET",
    });

    expect(result).toEqual({ id: "vp-1" });
    expect(fetchMock).toHaveBeenCalledWith(
      "http://localhost:8000/voice-profile/me",
      expect.objectContaining({
        method: "GET",
        headers: expect.objectContaining({
          Authorization: "Bearer stored-jwt",
        }),
      }),
    );
  });
});
