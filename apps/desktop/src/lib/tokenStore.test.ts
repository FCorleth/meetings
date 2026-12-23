import { afterEach, describe, expect, it, vi } from "vitest";

import { clearAuthToken, getAuthToken, saveAuthToken } from "@/lib/tokenStore";
import type { MeetingsAPI } from "@/types/electron";

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("tokenStore", () => {
  it("delegates save, get, and clear to window.meetingsAPI when running in Electron", async () => {
    const meetingsAPI: MeetingsAPI = {
      desktop: true,
      saveToken: vi.fn().mockResolvedValue(undefined),
      getToken: vi.fn().mockResolvedValue("encrypted-jwt"),
      clearToken: vi.fn().mockResolvedValue(undefined),
    };
    vi.stubGlobal("window", { meetingsAPI });

    await saveAuthToken("new-jwt");
    const token = await getAuthToken();
    await clearAuthToken();

    expect(meetingsAPI.saveToken).toHaveBeenCalledWith("new-jwt");
    expect(token).toBe("encrypted-jwt");
    expect(meetingsAPI.clearToken).toHaveBeenCalledTimes(1);
  });

  it("fails fast on save and returns null on get when Electron API is unavailable", async () => {
    vi.stubGlobal("window", {});

    await expect(saveAuthToken("new-jwt")).rejects.toThrow(
      "Desktop secure storage is unavailable.",
    );
    await expect(getAuthToken()).resolves.toBeNull();
    await expect(clearAuthToken()).resolves.toBeUndefined();
  });
});
