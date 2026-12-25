import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import VoiceProfile


def get_voice_profile_by_user_id(
    user_id: uuid.UUID, db: Session
) -> VoiceProfile | None:
    return db.scalar(select(VoiceProfile).where(VoiceProfile.user_id == user_id))


def upsert_voice_profile(
    user_id: uuid.UUID,
    provider: str,
    provider_voice_id: str,
    db: Session,
) -> VoiceProfile:
    voice_profile = get_voice_profile_by_user_id(user_id, db)

    if voice_profile:
        voice_profile.provider = provider
        voice_profile.provider_voice_id = provider_voice_id
    else:
        voice_profile = VoiceProfile(
            user_id=user_id,
            provider=provider,
            provider_voice_id=provider_voice_id,
        )

        db.add(voice_profile)

    db.commit()
    db.refresh(voice_profile)

    return voice_profile
