import io
import os

import httpx
from elevenlabs.client import ElevenLabs
from elevenlabs.core.api_error import ApiError

from app.core.exceptions import (
    VoiceProviderConfigError,
    VoiceProviderError,
    VoiceProviderTimeoutError,
)
from app.services.providers.base import VoiceAIProvider, VoiceEnrollmentResult

DEFAULT_TIMEOUT_SECONDS = 30.0


class ElevenLabsProvider(VoiceAIProvider):
    provider_name = "elevenlabs"

    def __init__(
        self,
        *,
        api_key: str | None = None,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
        client: ElevenLabs | None = None,
    ) -> None:
        resolved_key = (
            api_key if api_key is not None else os.getenv("ELEVENLABS_API_KEY")
        )
        if client is None and (not resolved_key or not resolved_key.strip()):
            raise VoiceProviderConfigError("ELEVENLABS_API_KEY is missing")

        self._client = client or ElevenLabs(api_key=resolved_key, timeout=timeout)

    def enroll_voice(
        self,
        *,
        audio_bytes: bytes,
        filename: str,
        voice_name: str,
    ) -> VoiceEnrollmentResult:
        audio_file = (filename, io.BytesIO(audio_bytes))

        try:
            voice = self._client.voices.ivc.create(
                name=voice_name,
                files=[audio_file],
            )
        except httpx.TimeoutException as exc:
            raise VoiceProviderTimeoutError(
                "ElevenLabs request timed out during voice enrollment"
            ) from exc
        except ApiError as exc:
            raise VoiceProviderError(
                f"ElevenLabs API error (status {exc.status_code})"
            ) from exc
        except httpx.HTTPError as exc:
            raise VoiceProviderError("Failed to communicate with ElevenLabs") from exc

        return VoiceEnrollmentResult(
            provider=self.provider_name,
            provider_voice_id=voice.voice_id,
        )
