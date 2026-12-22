import uuid

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.models import User


def get_user_by_id(user_id: uuid.UUID, db: Session) -> User | None:
    return db.get(User, user_id)


def get_user_by_email(email: str, db: Session) -> User | None:
    return db.scalar(select(User).where(User.email == email))


def create_user(
    username: str,
    email: str,
    password_hash: str,
    db: Session,
) -> User:
    user = User(
        username=username,
        email=email,
        password_hash=password_hash,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise

    db.refresh(user)
    return user
