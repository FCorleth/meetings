"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { ApiError } from "@/core/errors";
import { clearAuthToken, saveAuthToken } from "@/lib/tokenStore";
import { getCurrentUser, loginUser, registerUser } from "@/services/auth";
import type { LoginPayload, RegisterPayload, User } from "@/types/auth";

export const AUTH_ME_QUERY_KEY = ["auth", "me"] as const;

async function fetchSessionUser(): Promise<User | null> {
  try {
    return await getCurrentUser();
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) {
      await clearAuthToken();
      return null;
    }

    throw error;
  }
}

export function useAuth() {
  const queryClient = useQueryClient();

  const session = useQuery({
    queryKey: AUTH_ME_QUERY_KEY,
    queryFn: fetchSessionUser,
    retry: false,
  });

  const login = useMutation({
    mutationFn: async (payload: LoginPayload) => {
      const { access_token } = await loginUser(payload);
      await saveAuthToken(access_token);
      return await getCurrentUser();
    },
    onSuccess: (user: User) => {
      queryClient.setQueryData(AUTH_ME_QUERY_KEY, user);
    },
  });

  const register = useMutation({
    mutationFn: async (payload: RegisterPayload) => {
      await registerUser(payload);
      const { access_token } = await loginUser({
        email: payload.email,
        password: payload.password,
      });
      await saveAuthToken(access_token);
      return await getCurrentUser();
    },
    onSuccess: (user: User) => {
      queryClient.setQueryData(AUTH_ME_QUERY_KEY, user);
    },
  });

  async function logout(): Promise<void> {
    await clearAuthToken();
    queryClient.setQueryData(AUTH_ME_QUERY_KEY, null);
    queryClient.removeQueries({
      predicate: (query) => query.queryKey[0] !== "auth",
    });
  }

  return {
    session,
    login,
    register,
    logout,
  };
}
