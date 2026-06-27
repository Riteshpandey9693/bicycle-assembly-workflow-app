import os
import unittest

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_bicycle_workflow.db")

from app.auth.hashing import hash_password, verify_password
from app.auth.jwt_handler import create_access_token, verify_token
from app.database import Base, SessionLocal, engine
from app.services.auth_service import authenticate_user, ensure_default_user


class AuthModuleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        cls.session = SessionLocal()
        ensure_default_user(cls.session)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.session.close()

    def test_password_hash_and_verify(self) -> None:
        password = "password123"
        hashed = hash_password(password)

        self.assertTrue(hashed.startswith("$2"))
        self.assertTrue(verify_password(password, hashed))
        self.assertFalse(verify_password("wrong-password", hashed))

    def test_valid_credentials_authenticate(self) -> None:
        user = authenticate_user(self.session, "admin@example.com", "password123")

        self.assertIsNotNone(user)
        self.assertEqual(user.email, "admin@example.com")

    def test_invalid_credentials_are_rejected(self) -> None:
        user = authenticate_user(self.session, "admin@example.com", "wrong-password")

        self.assertIsNone(user)

    def test_jwt_contains_user_identity(self) -> None:
        token = create_access_token(subject=1, email="admin@example.com")
        payload = verify_token(token)

        self.assertEqual(payload["sub"], "1")
        self.assertEqual(payload["email"], "admin@example.com")


if __name__ == "__main__":
    unittest.main()
