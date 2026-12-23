import type { MeetingsAPI } from "@/types/electron";

function getDesktopAPI(): MeetingsAPI | null {
  if (typeof window === "undefined" || !window.meetingsAPI) {
    return null;
  }

  return window.meetingsAPI;
}

export async function saveAuthToken(token: string): Promise<void> {
  const api = getDesktopAPI();
  if (!api) {
    throw new Error("Desktop secure storage is unavailable.");
  }

  await api.saveToken(token);
}

export async function getAuthToken(): Promise<string | null> {
  const api = getDesktopAPI();
  if (!api) {
    return null;
  }

  return await api.getToken();
}

export async function clearAuthToken(): Promise<void> {
  const api = getDesktopAPI();
  if (!api) {
    return;
  }

  await api.clearToken();
}
