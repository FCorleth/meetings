from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.db.models import User
from app.db.session import get_db
from app.services.auth import get_current_user_service
from app.services.providers.base import VoiceAIProvider
from app.services.providers.factory import get_voice_provider

bearer_scheme = HTTPBearer()
DbSession = Annotated[Session, Depends(get_db)]


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)],
    db: DbSession,
) -> User:
    return get_current_user_service(credentials.credentials, db)


CurrentUser = Annotated[User, Depends(get_current_user)]
VoiceProvider = Annotated[VoiceAIProvider, Depends(get_voice_provider)]
