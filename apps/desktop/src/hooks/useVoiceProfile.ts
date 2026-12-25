"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { ApiError } from "@/core/errors";
import { createVoiceProfile, getVoiceProfile } from "@/services/voiceProfile";
import type { VoiceProfile } from "@/types/voiceProfile";

export const VOICE_PROFILE_QUERY_KEY = ["voice-profile", "me"] as const;

async function fetchCurrentVoiceProfile(): Promise<VoiceProfile | null> {
  try {
    return await getVoiceProfile();
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) {
      return null;
    }

    throw error;
  }
}

export function useVoiceProfile(enabled = true) {
  const queryClient = useQueryClient();

  const voiceProfile = useQuery({
    queryKey: VOICE_PROFILE_QUERY_KEY,
    queryFn: fetchCurrentVoiceProfile,
    enabled,
    retry: false,
  });

  const saveVoiceProfile = useMutation({
    mutationFn: createVoiceProfile,
    onSuccess: (profile: VoiceProfile) => {
      queryClient.setQueryData(VOICE_PROFILE_QUERY_KEY, profile);
    },
  });

  return {
    voiceProfile,
    saveVoiceProfile,
  };
}
