import os
import unittest

from pydantic import ValidationError

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_bicycle_workflow.db")

from app.auth.hashing import hash_password
from app.auth.jwt_handler import create_access_token
from app.database import Base, SessionLocal, engine
from app.models.bicycle import Bicycle
from app.models.part import Part
from app.models.user import User
from app.schemas.bicycle import BicycleCreate
from app.core.exceptions import BicycleForbiddenError, BicycleNotFoundError
from app.services.bicycle_service import (
    create_bicycle,
    get_bicycle_by_id,
    get_bicycles,
)
from main import app


class BicyclePhase4Test(unittest.TestCase):
    def setUp(self) -> None:
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        self.session = SessionLocal()
        self.user = User(email="owner@example.com", hashed_password=hash_password("password123"))
        self.other_user = User(email="other@example.com", hashed_password=hash_password("password123"))
        self.session.add_all([self.user, self.other_user])
        self.session.commit()
        self.session.refresh(self.user)
        self.session.refresh(self.other_user)
        self.token = create_access_token(subject=self.user.id, email=self.user.email)
        self.other_token = create_access_token(subject=self.other_user.id, email=self.other_user.email)

    def tearDown(self) -> None:
        self.session.close()

    def test_create_bicycle_auto_creates_fixed_parts(self) -> None:
        data = create_bicycle(self.session, name="Mountain Bike", user_id=self.user.id)

        self.assertEqual(data["name"], "Mountain Bike")
        self.assertEqual(data["status"], "In Progress")
        self.assertEqual([part["name"] for part in data["parts"]], ["Body", "Wheel", "Handle"])
        self.assertTrue(all(part["quantity"] == 1 for part in data["parts"]))
        self.assertTrue(all(part["stage"] == "Procurement" for part in data["parts"]))

    def test_list_returns_only_current_users_bicycles(self) -> None:
        create_bicycle(self.session, name="Owner Bike", user_id=self.user.id)
        create_bicycle(self.session, name="Other Bike", user_id=self.other_user.id)

        data = get_bicycles(self.session, user_id=self.user.id)

        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["name"], "Owner Bike")

    def test_detail_includes_parts_and_calculated_done_status(self) -> None:
        created = create_bicycle(self.session, name="Road Bike", user_id=self.user.id)
        bicycle_id = created["id"]

        self.session.query(Part).filter(Part.bicycle_id == bicycle_id).update({"stage": "Done"})
        self.session.commit()

        data = get_bicycle_by_id(self.session, bicycle_id=bicycle_id, user_id=self.user.id)

        self.assertEqual(data["status"], "Done")
        self.assertEqual(len(data["parts"]), 3)

    def test_detail_rejects_other_users_bicycle(self) -> None:
        other_bicycle = Bicycle(name="Private Bike", user_id=self.other_user.id)
        self.session.add(other_bicycle)
        self.session.commit()
        self.session.refresh(other_bicycle)

        with self.assertRaises(BicycleForbiddenError):
            get_bicycle_by_id(self.session, bicycle_id=other_bicycle.id, user_id=self.user.id)

    def test_detail_returns_404_for_missing_bicycle(self) -> None:
        with self.assertRaises(BicycleNotFoundError):
            get_bicycle_by_id(self.session, bicycle_id=9999, user_id=self.user.id)

    def test_bicycle_routes_are_registered(self) -> None:
        paths = app.openapi()["paths"]

        self.assertIn("/bicycles", paths)
        self.assertIn("/bicycles/{bicycle_id}", paths)
        self.assertIn("post", paths["/bicycles"])
        self.assertIn("get", paths["/bicycles"])
        self.assertIn("get", paths["/bicycles/{bicycle_id}"])

    def test_create_rejects_blank_name(self) -> None:
        with self.assertRaises(ValidationError):
            BicycleCreate(name="   ")


if __name__ == "__main__":
    unittest.main()
