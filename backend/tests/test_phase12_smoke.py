import os
import unittest

from sqlalchemy.orm import Session

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_bicycle_workflow.db")

from app.database import SessionLocal, Base, engine
from app.models.user import User
from main import app


class Phase12SmokeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)

    def setUp(self) -> None:
        self.session: Session = SessionLocal()

    def tearDown(self) -> None:
        self.session.close()

    def test_root_endpoint(self) -> None:
        root_route = next(route for route in app.router.routes if getattr(route, "path", None) == "/")
        self.assertEqual(root_route.path, "/")

        response = root_route.endpoint()
        self.assertEqual(response, {"message": "Bicycle Workflow API is running"})

    def test_user_model_can_persist_and_query(self) -> None:
        user = User(email="phase2-smoke@example.com", hashed_password="hashed")
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)

        fetched = self.session.query(User).filter(User.email == "phase2-smoke@example.com").first()

        self.assertIsNotNone(fetched)
        self.assertEqual(fetched.email, "phase2-smoke@example.com")

        self.session.delete(fetched)
        self.session.commit()


if __name__ == "__main__":
    unittest.main()
