from typing import Annotated

from fastapi import APIRouter, File, Form, UploadFile, status

from app.core.dependencies import CurrentUser, DbSession, VoiceProvider
from app.db.models import VoiceProfile
from app.schemas.voice_profile import VoiceProfileResponse
from app.services.voice_profile import (
    enroll_voice_profile_service,
    get_voice_profile_service,
)

router = APIRouter(prefix="/voice-profile", tags=["voice-profile"])


@router.get("/me", response_model=VoiceProfileResponse, status_code=status.HTTP_200_OK)
def get_voice_profile(current_user: CurrentUser, db: DbSession) -> VoiceProfile:
    return get_voice_profile_service(current_user.id, db)


@router.post(
    "",
    response_model=VoiceProfileResponse,
    status_code=status.HTTP_201_CREATED,
)
def enroll_voice_profile(
    audio: Annotated[UploadFile, File()],
    duration_seconds: Annotated[float, Form()],
    current_user: CurrentUser,
    provider: VoiceProvider,
    db: DbSession,
) -> VoiceProfile:
    audio_bytes = audio.file.read()
    filename = audio.filename or "recording.webm"

    return enroll_voice_profile_service(
        user=current_user,
        audio_bytes=audio_bytes,
        filename=filename,
        content_type=audio.content_type,
        duration_seconds=duration_seconds,
        provider=provider,
        db=db,
    )
