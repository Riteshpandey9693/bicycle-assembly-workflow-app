from typing import Optional

from sqlalchemy.orm import Session

from app.auth.hashing import hash_password, verify_password
from app.auth.jwt_handler import create_access_token
from app.models.user import User


def ensure_default_user(session: Session) -> User:
    existing = session.query(User).filter(User.email == "admin@example.com").first()
    if existing is None:
        user = User(email="admin@example.com", hashed_password=hash_password("password123"))
        session.add(user)
        session.commit()
        session.refresh(user)
        return user
    return existing


def authenticate_user(session: Session, email: str, password: str) -> Optional[User]:
    user = session.query(User).filter(User.email == email).first()
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def login_user(session: Session, email: str, password: str) -> Optional[dict]:
    user = authenticate_user(session, email, password)
    if not user:
        return None
    token = create_access_token(subject=user.id, email=user.email)
    return {"success": True, "access_token": token, "token_type": "bearer"}
