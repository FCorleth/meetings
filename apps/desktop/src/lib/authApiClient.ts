import { ApiError } from "@/core/errors";
import { apiRequest, type ApiRequestOptions } from "@/lib/apiClient";
import { getAuthToken } from "@/lib/tokenStore";

export type AuthApiRequestOptions = Omit<ApiRequestOptions, "token">;

export async function authApiRequest<T>(
  path: string,
  options: AuthApiRequestOptions = {},
): Promise<T> {
  const token = await getAuthToken();

  if (!token) {
    throw new ApiError(401, "Authentication required");
  }

  return apiRequest<T>(path, {
    ...options,
    token,
  });
}
