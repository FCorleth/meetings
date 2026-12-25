import { apiRequest } from "@/lib/apiClient";
import { authApiRequest } from "@/lib/authApiClient";
import type { LoginPayload, RegisterPayload, TokenResponse, User } from "@/types/auth";

export function registerUser(payload: RegisterPayload): Promise<User> {
  return apiRequest<User>("/auth/register", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function loginUser(payload: LoginPayload): Promise<TokenResponse> {
  return apiRequest<TokenResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function getCurrentUser(): Promise<User> {
  return authApiRequest<User>("/auth/me", {
    method: "GET",
  });
}
