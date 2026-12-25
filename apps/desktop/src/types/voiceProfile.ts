export type VoiceProfile = {
  id: string;
  provider: string;
  created_at: string;
  updated_at: string;
};

export type CreateVoiceProfilePayload = {
  audio: Blob;
  filename: string;
  durationSeconds: number;
};
