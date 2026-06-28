from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user, get_db
from app.core.exceptions import InvalidCredentialsError
from app.core.logger import logger
from app.models.user import User
from app.schemas.auth import LoginRequest, LoginResponse, UserResponse
from app.services.auth_service import login_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Login",
    description="Authenticate with email and password. Returns a JWT bearer token.",
    responses={
        401: {"description": "Invalid credentials"},
    },
)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> LoginResponse:
    result = login_user(db, payload.email, payload.password)
    if not result:
        logger.warning("Failed login attempt for email=%s", payload.email)
        raise InvalidCredentialsError()

    logger.info("User logged in successfully: email=%s", payload.email)
    return LoginResponse(**result)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user",
    description="Returns the authenticated user's profile.",
    responses={
        401: {"description": "Authentication required or invalid token"},
    },
)
def me(current_user: User = Depends(get_current_user)) -> UserResponse:
    return UserResponse(id=current_user.id, email=current_user.email)
