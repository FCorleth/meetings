from fastapi.testclient import TestClient

from app.main import app
from app.services.providers.base import VoiceAIProvider, VoiceEnrollmentResult
from app.services.providers.factory import get_voice_provider


class FakeVoiceAIProvider(VoiceAIProvider):
    def __init__(self) -> None:
        self.calls: int = 0

    def enroll_voice(
        self,
        *,
        audio_bytes: bytes,
        filename: str,
        voice_name: str,
    ) -> VoiceEnrollmentResult:
        self.calls += 1
        return VoiceEnrollmentResult(
            provider="fake",
            provider_voice_id=f"fake-voice-{self.calls}",
        )


def _register_and_login(client: TestClient) -> dict[str, str]:
    client.post(
        "/auth/register",
        json={
            "username": "Fabio",
            "email": "fabio@example.com",
            "password": "strongpassword123",
        },
    )
    login_response = client.post(
        "/auth/login",
        json={
            "email": "fabio@example.com",
            "password": "strongpassword123",
        },
    )
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_voice_profile_endpoints_require_authentication(client: TestClient) -> None:
    me_response = client.get("/voice-profile/me")
    enroll_response = client.post(
        "/voice-profile",
        files={"audio": ("recording.webm", b"x" * 2048, "audio/webm")},
        data={"duration_seconds": "35"},
    )

    assert me_response.status_code == 401
    assert enroll_response.status_code == 401


def test_get_my_voice_profile_returns_404_when_not_enrolled(
    client: TestClient,
) -> None:
    headers = _register_and_login(client)

    response = client.get("/voice-profile/me", headers=headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Voice profile not found"


def test_enroll_rejects_unsupported_audio_format(client: TestClient) -> None:
    headers = _register_and_login(client)
    fake_provider = FakeVoiceAIProvider()
    app.dependency_overrides[get_voice_provider] = lambda: fake_provider

    response = client.post(
        "/voice-profile",
        headers=headers,
        files={"audio": ("notes.txt", b"x" * 2048, "text/plain")},
        data={"duration_seconds": "35"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Unsupported audio format"
    assert fake_provider.calls == 0


def test_enroll_rejects_too_small_audio_file(client: TestClient) -> None:
    headers = _register_and_login(client)
    fake_provider = FakeVoiceAIProvider()
    app.dependency_overrides[get_voice_provider] = lambda: fake_provider

    response = client.post(
        "/voice-profile",
        headers=headers,
        files={"audio": ("recording.webm", b"tiny", "audio/webm")},
        data={"duration_seconds": "35"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Audio file is too small"
    assert fake_provider.calls == 0


def test_enroll_rejects_too_short_audio_duration(client: TestClient) -> None:
    headers = _register_and_login(client)
    fake_provider = FakeVoiceAIProvider()
    app.dependency_overrides[get_voice_provider] = lambda: fake_provider

    response = client.post(
        "/voice-profile",
        headers=headers,
        files={"audio": ("recording.webm", b"x" * 2048, "audio/webm")},
        data={"duration_seconds": "10"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Audio recording is too short"
    assert fake_provider.calls == 0


def test_enroll_creates_voice_profile_and_me_returns_it(client: TestClient) -> None:
    headers = _register_and_login(client)
    fake_provider = FakeVoiceAIProvider()
    app.dependency_overrides[get_voice_provider] = lambda: fake_provider

    enroll_response = client.post(
        "/voice-profile",
        headers=headers,
        files={"audio": ("recording.webm", b"x" * 2048, "audio/webm;codecs=opus")},
        data={"duration_seconds": "35"},
    )

    assert enroll_response.status_code == 201
    enrolled = enroll_response.json()
    assert enrolled["provider"] == "fake"
    assert "provider_voice_id" not in enrolled
    assert fake_provider.calls == 1

    me_response = client.get("/voice-profile/me", headers=headers)
    assert me_response.status_code == 200
    assert me_response.json()["id"] == enrolled["id"]
    assert me_response.json()["provider"] == "fake"


def test_enroll_replaces_existing_voice_profile_keeping_same_id(
    client: TestClient,
) -> None:
    headers = _register_and_login(client)
    fake_provider = FakeVoiceAIProvider()
    app.dependency_overrides[get_voice_provider] = lambda: fake_provider

    first_response = client.post(
        "/voice-profile",
        headers=headers,
        files={"audio": ("first.webm", b"x" * 2048, "audio/webm")},
        data={"duration_seconds": "35"},
    )
    second_response = client.post(
        "/voice-profile",
        headers=headers,
        files={"audio": ("second.wav", b"y" * 2048, "audio/wav")},
        data={"duration_seconds": "40"},
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 201
    assert second_response.json()["id"] == first_response.json()["id"]
    assert fake_provider.calls == 2
