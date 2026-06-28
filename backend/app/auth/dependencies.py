from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.auth.jwt_handler import verify_token
from app.core.exceptions import (
    AuthenticationRequiredError,
    InvalidTokenError,
    UserNotFoundError,
)
from app.database import SessionLocal
from app.models.user import User

security = HTTPBearer(auto_error=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None:
        raise AuthenticationRequiredError()

    try:
        payload = verify_token(credentials.credentials)
    except Exception:
        raise InvalidTokenError()

    user_id = payload.get("sub")
    if not user_id:
        raise InvalidTokenError()

    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user:
        raise UserNotFoundError()

    return user
