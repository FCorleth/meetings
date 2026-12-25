from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class VoiceEnrollmentResult:
    provider: str
    provider_voice_id: str


class VoiceAIProvider(ABC):
    @abstractmethod
    def enroll_voice(
        self,
        *,
        audio_bytes: bytes,
        filename: str,
        voice_name: str,
    ) -> VoiceEnrollmentResult:
        """Register a cloned voice with the AI provider and return its reference."""
        ...
