from fastapi import APIRouter, status

from app.core.dependencies import CurrentUser, DbSession
from app.db.models import User
from app.schemas.auth import TokenResponse, UserLogin, UserRegister, UserResponse
from app.services.auth import login_user_service, register_user_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
def register(
    payload: UserRegister,
    db: DbSession,
) -> User:
    return register_user_service(payload.username, payload.email, payload.password, db)


@router.post("/login", response_model=TokenResponse)
def login(
    payload: UserLogin,
    db: DbSession,
) -> TokenResponse:
    access_token = login_user_service(payload.email, payload.password, db)
    return TokenResponse(access_token=access_token)


@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: CurrentUser,
) -> User:
    return current_user
