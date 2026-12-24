import os

from app.core.exceptions import VoiceProviderConfigError
from app.services.providers.base import VoiceAIProvider
from app.services.providers.elevenlabs_provider import ElevenLabsProvider


def get_voice_provider() -> VoiceAIProvider:
    provider_name = os.getenv("VOICE_AI_PROVIDER", "").strip().lower()

    if not provider_name:
        raise VoiceProviderConfigError("VOICE_AI_PROVIDER is not configured")

    if provider_name == "elevenlabs":
        return ElevenLabsProvider()

    raise VoiceProviderConfigError(f"Unsupported voice provider: {provider_name}")
