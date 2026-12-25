import uuid

from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestError, NotFoundError
from app.db.models import User, VoiceProfile
from app.repositories.voice_profiles import (
    get_voice_profile_by_user_id,
    upsert_voice_profile,
)
from app.services.providers.base import VoiceAIProvider

ALLOWED_AUDIO_CONTENT_TYPES = {
    "audio/webm",
    "audio/wav",
    "audio/x-wav",
    "audio/mpeg",
    "audio/mp3",
    "audio/ogg",
    "audio/mp4",
}
MIN_AUDIO_BYTES = 1024
MAX_AUDIO_BYTES = 10 * 1024 * 1024
MIN_AUDIO_DURATION_SECONDS = 30.0


def get_voice_profile_service(user_id: uuid.UUID, db: Session) -> VoiceProfile:
    voice_profile = get_voice_profile_by_user_id(user_id, db)

    if not voice_profile:
        raise NotFoundError("Voice profile not found")

    return voice_profile


def enroll_voice_profile_service(
    user: User,
    audio_bytes: bytes,
    filename: str,
    content_type: str | None,
    duration_seconds: float,
    provider: VoiceAIProvider,
    db: Session,
) -> VoiceProfile:
    normalized_content_type = (
        content_type.split(";")[0].strip().lower() if content_type else ""
    )

    if normalized_content_type not in ALLOWED_AUDIO_CONTENT_TYPES:
        raise BadRequestError("Unsupported audio format")

    if len(audio_bytes) < MIN_AUDIO_BYTES:
        raise BadRequestError("Audio file is too small")

    if len(audio_bytes) > MAX_AUDIO_BYTES:
        raise BadRequestError("Audio file exceeds the 10 MB limit")

    if duration_seconds < MIN_AUDIO_DURATION_SECONDS:
        raise BadRequestError("Audio recording is too short")

    provider_voice = provider.enroll_voice(
        audio_bytes=audio_bytes, filename=filename, voice_name=user.username
    )

    return upsert_voice_profile(
        user.id,
        provider_voice.provider,
        provider_voice.provider_voice_id,
        db,
    )
