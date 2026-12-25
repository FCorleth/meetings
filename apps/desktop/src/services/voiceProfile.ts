import { authApiRequest } from "@/lib/authApiClient";
import type { CreateVoiceProfilePayload, VoiceProfile } from "@/types/voiceProfile";

export function getVoiceProfile(): Promise<VoiceProfile> {
  return authApiRequest<VoiceProfile>("/voice-profile/me", {
    method: "GET",
  });
}

export function createVoiceProfile(payload: CreateVoiceProfilePayload): Promise<VoiceProfile> {
  const formData = new FormData();
  formData.append("audio", payload.audio, payload.filename);
  formData.append("duration_seconds", String(payload.durationSeconds));

  return authApiRequest<VoiceProfile>("/voice-profile", {
    method: "POST",
    body: formData,
  });
}
