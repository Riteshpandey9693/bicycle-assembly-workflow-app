from app.database import SessionLocal
from app.services.auth_service import ensure_default_user


def seed_default_user() -> None:
    db = SessionLocal()
    try:
        ensure_default_user(db)
    finally:
        db.close()
