
from fastapi import APIRouter, HTTPException, status

from app.api.dependencies import CurrentUser, DbSession
from app.core.exceptions import ConflictError, UnauthorizedError
from app.db.models import User
from app.schemas.auth import TokenResponse, UserLogin, UserRegister, UserResponse
from app.services.auth import login_user_service, register_user_service

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(
    payload: UserRegister,
    db: DbSession,
) -> User:
    try:
        return register_user_service(
            payload.username, payload.email, payload.password, db
        )
    except ConflictError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.detail
        ) from exc

@router.post("/login", response_model=TokenResponse)
def login(
    payload: UserLogin,
    db:DbSession,
) -> TokenResponse:
    try:
        access_token = login_user_service(
            payload.email, payload.password, db
        )
    except UnauthorizedError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=exc.detail,
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    
    return TokenResponse(access_token=access_token)

@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: CurrentUser,
) -> User:
    return current_user


