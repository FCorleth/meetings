import uuid

from jwt import InvalidTokenError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.security import (
    create_access_token,
    decode_access_token,
    generate_hash,
    verify_hash,
)
from app.db.models import User
from app.repositories.users import create_user, get_user_by_email, get_user_by_id


def register_user_service(
    username: str,
    email: str,
    password: str,
    db: Session,
) -> User:
    normalized_username = username.strip()
    normalized_email = email.strip().lower()

    existing_user = get_user_by_email(normalized_email, db)
    if existing_user is not None:
        raise ConflictError("Email already registered")

    password_hash = generate_hash(password)
    try:
        return create_user(
            username=normalized_username,
            email=normalized_email,
            password_hash=password_hash,
            db=db,
        )
    except IntegrityError as exc:
        raise ConflictError("Email already registered") from exc


def login_user_service(email: str, password: str, db: Session) -> str:
    normalized_email = email.strip().lower()

    user = get_user_by_email(normalized_email, db)
    if user is None or not verify_hash(password, user.password_hash):
        raise UnauthorizedError("Invalid email or password")

    return create_access_token(subject=str(user.id))


def get_current_user_service(token: str, db: Session) -> User:
    try:
        decoded_subject = decode_access_token(token)
        user_id = uuid.UUID(decoded_subject)
    except (InvalidTokenError, ValueError) as exc:
        raise UnauthorizedError("Could not validate credentials") from exc

    user = get_user_by_id(user_id, db)
    if user is None:
        raise UnauthorizedError("Could not validate credentials")

    return user
