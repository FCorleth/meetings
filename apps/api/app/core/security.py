import os
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash


def get_jwt_secret_key() -> str:
    secret_key = os.getenv("JWT_SECRET_KEY")

    if not secret_key:
        raise RuntimeError("JWT_SECRET_KEY is not configured")

    return secret_key

def get_jwt_algorithm() -> str:
    algorithm = os.getenv("JWT_ALGORITHM")
    
    if not algorithm:
        return "HS256"

    return algorithm

def get_jwt_access_token_expire_minutes() -> int:
    jwt_access_token_expire_minutes = os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES")

    if not jwt_access_token_expire_minutes:
        return 30

    return int(jwt_access_token_expire_minutes)

password_hash = PasswordHash.recommended()

def generate_hash(password: str) -> str:
    hashed_password = password_hash.hash(password)

    return hashed_password
    

def verify_hash(password: str, hashed_password: str) -> bool:
    is_correct_password = password_hash.verify(password, hashed_password)

    return is_correct_password

def create_access_token(
    subject: str,
    expires_delta: timedelta | None = None, 
) -> str:
    now = datetime.now(timezone.utc)
    expire = now + (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=get_jwt_access_token_expire_minutes())
    )

    payload = {
        "sub": subject, # quem é o dono daquele token
        "iat": now, # data de criação do token
        "exp": expire, # data de expiração do token
    }

    return jwt.encode(
        payload,
        get_jwt_secret_key(),
        algorithm=get_jwt_algorithm(),
    )

def decode_access_token(token: str) -> str:
    payload = jwt.decode(
        token,
        get_jwt_secret_key(),
        algorithms=[get_jwt_algorithm()],
        options={"require": ["sub", "exp"]}
    )

    subject = payload.get("sub")

    if not isinstance(subject, str) or not subject:
        raise jwt.InvalidTokenError("Invalid token subject")
     
    return subject
