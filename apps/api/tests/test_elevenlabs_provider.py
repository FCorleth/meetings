from unittest.mock import MagicMock

import httpx
import pytest

from app.core.exceptions import (
    VoiceProviderConfigError,
    VoiceProviderTimeoutError,
)
from app.services.providers.base import VoiceAIProvider, VoiceEnrollmentResult
from app.services.providers.elevenlabs_provider import ElevenLabsProvider
from app.services.providers.factory import get_voice_provider


class FakeVoiceAIProvider(VoiceAIProvider):
    def enroll_voice(
        self,
        *,
        audio_bytes: bytes,
        filename: str,
        voice_name: str,
    ) -> VoiceEnrollmentResult:
        return VoiceEnrollmentResult(
            provider="fake",
            provider_voice_id=f"fake-{voice_name.lower()}",
        )


def test_fake_voice_provider_implements_contract() -> None:
    provider: VoiceAIProvider = FakeVoiceAIProvider()

    result = provider.enroll_voice(
        audio_bytes=b"fake-audio",
        filename="consent.webm",
        voice_name="Fabio",
    )

    assert result == VoiceEnrollmentResult(
        provider="fake",
        provider_voice_id="fake-fabio",
    )


def test_elevenlabs_provider_raises_when_api_key_is_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("ELEVENLABS_API_KEY", raising=False)

    with pytest.raises(VoiceProviderConfigError, match="ELEVENLABS_API_KEY"):
        ElevenLabsProvider()


def test_elevenlabs_provider_enrolls_voice_with_mocked_client() -> None:
    mock_client = MagicMock()
    mock_client.voices.ivc.create.return_value = MagicMock(voice_id="el_voice_123")
    provider = ElevenLabsProvider(client=mock_client)

    result = provider.enroll_voice(
        audio_bytes=b"audio-data",
        filename="consent.webm",
        voice_name="Fabio",
    )

    assert result == VoiceEnrollmentResult(
        provider="elevenlabs",
        provider_voice_id="el_voice_123",
    )
    mock_client.voices.ivc.create.assert_called_once()
    call_kwargs = mock_client.voices.ivc.create.call_args.kwargs
    assert call_kwargs["name"] == "Fabio"
    assert len(call_kwargs["files"]) == 1


def test_elevenlabs_provider_translates_timeout_error() -> None:
    mock_client = MagicMock()
    mock_client.voices.ivc.create.side_effect = httpx.TimeoutException("timed out")
    provider = ElevenLabsProvider(client=mock_client)

    with pytest.raises(VoiceProviderTimeoutError):
        provider.enroll_voice(
            audio_bytes=b"audio-data",
            filename="consent.webm",
            voice_name="Fabio",
        )


def test_get_voice_provider_raises_when_env_is_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("VOICE_AI_PROVIDER", raising=False)

    with pytest.raises(VoiceProviderConfigError, match="not configured"):
        get_voice_provider()


def test_get_voice_provider_raises_for_unsupported_provider(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("VOICE_AI_PROVIDER", "unknown")

    with pytest.raises(VoiceProviderConfigError, match="Unsupported"):
        get_voice_provider()
