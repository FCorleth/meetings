import uuid

from jwt import InvalidTokenError
from sqlalchemy.orm import Session

from app.core.exceptions import UnauthorizedError
from app.core.security import decode_access_token
from app.db.models import User


def get_current_user_service(token: str, db: Session) -> User:
    try:
        decoded_subject = decode_access_token(token)
        user_id = uuid.UUID(decoded_subject)
    except (InvalidTokenError, ValueError) as exc:
        raise UnauthorizedError("Could not validate credentials") from exc

    user = db.get(User, user_id)
    if user is None:
        raise UnauthorizedError("Could not validate credentials")

    return user
