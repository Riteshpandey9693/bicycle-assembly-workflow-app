import os
import unittest

from pydantic import ValidationError

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_bicycle_workflow.db")

from app.auth.hashing import hash_password
from app.database import Base, SessionLocal, engine
from app.models.part import Part
from app.models.user import User
from app.schemas.part import QuantityUpdateRequest
from app.services.bicycle_service import create_bicycle, get_bicycle_by_id
from app.core.exceptions import (
    InvalidQuantityError,
    InvalidStageError,
    PartAlreadyCompletedError,
    PartForbiddenError,
    PartNotFoundError,
)
from app.services.part_service import (
    get_next_stage,
    progress_part_to_next_stage,
    update_part_quantity,
)
from main import app


class PartPhase5Test(unittest.TestCase):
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

        self.bicycle = create_bicycle(self.session, name="Mountain Bike", user_id=self.user.id)
        self.part_id = self.bicycle["parts"][0]["id"]

    def tearDown(self) -> None:
        self.session.close()

    def test_update_quantity_success(self) -> None:
        result = update_part_quantity(
            self.session,
            part_id=self.part_id,
            quantity=5,
            user_id=self.user.id,
        )

        self.assertTrue(result["success"])
        self.assertEqual(result["message"], "Quantity updated successfully")
        self.assertEqual(result["part"]["quantity"], 5)
        self.assertEqual(result["bicycle_status"], "In Progress")

    def test_quantity_schema_rejects_zero_and_negative_values(self) -> None:
        with self.assertRaises(ValidationError):
            QuantityUpdateRequest(quantity=0)

        with self.assertRaises(ValidationError):
            QuantityUpdateRequest(quantity=-1)

    def test_service_rejects_invalid_quantity(self) -> None:
        with self.assertRaises(InvalidQuantityError):
            update_part_quantity(
                self.session,
                part_id=self.part_id,
                quantity=0,
                user_id=self.user.id,
            )

    def test_get_next_stage_enforces_one_step_forward_workflow(self) -> None:
        self.assertEqual(get_next_stage("Procurement"), "Assembly")
        self.assertEqual(get_next_stage("Assembly"), "Done")
        self.assertIsNone(get_next_stage("Done"))

    def test_progress_procurement_to_assembly(self) -> None:
        result = progress_part_to_next_stage(
            self.session,
            part_id=self.part_id,
            user_id=self.user.id,
        )

        self.assertEqual(result["part"]["stage"], "Assembly")
        self.assertEqual(result["bicycle_status"], "In Progress")

    def test_progress_assembly_to_done(self) -> None:
        progress_part_to_next_stage(self.session, part_id=self.part_id, user_id=self.user.id)
        result = progress_part_to_next_stage(
            self.session,
            part_id=self.part_id,
            user_id=self.user.id,
        )

        self.assertEqual(result["part"]["stage"], "Done")
        self.assertEqual(result["bicycle_status"], "In Progress")

    def test_done_part_cannot_progress_further(self) -> None:
        progress_part_to_next_stage(self.session, part_id=self.part_id, user_id=self.user.id)
        progress_part_to_next_stage(self.session, part_id=self.part_id, user_id=self.user.id)

        with self.assertRaises(PartAlreadyCompletedError):
            progress_part_to_next_stage(self.session, part_id=self.part_id, user_id=self.user.id)

    def test_part_not_found(self) -> None:
        with self.assertRaises(PartNotFoundError):
            update_part_quantity(
                self.session,
                part_id=9999,
                quantity=2,
                user_id=self.user.id,
            )

    def test_ownership_validation_blocks_other_users_part(self) -> None:
        other_bicycle = create_bicycle(self.session, name="Road Bike", user_id=self.other_user.id)
        other_part_id = other_bicycle["parts"][0]["id"]

        with self.assertRaises(PartForbiddenError):
            update_part_quantity(
                self.session,
                part_id=other_part_id,
                quantity=3,
                user_id=self.user.id,
            )

    def test_all_parts_done_returns_done_bicycle_status(self) -> None:
        for part in self.bicycle["parts"]:
            progress_part_to_next_stage(self.session, part_id=part["id"], user_id=self.user.id)
            result = progress_part_to_next_stage(
                self.session,
                part_id=part["id"],
                user_id=self.user.id,
            )

        self.assertEqual(result["bicycle_status"], "Done")

        detail = get_bicycle_by_id(
            self.session,
            bicycle_id=self.bicycle["id"],
            user_id=self.user.id,
        )
        self.assertEqual(detail["status"], "Done")

    def test_one_pending_part_keeps_bicycle_in_progress(self) -> None:
        for part in self.bicycle["parts"][:2]:
            progress_part_to_next_stage(self.session, part_id=part["id"], user_id=self.user.id)
            progress_part_to_next_stage(self.session, part_id=part["id"], user_id=self.user.id)

        detail = get_bicycle_by_id(
            self.session,
            bicycle_id=self.bicycle["id"],
            user_id=self.user.id,
        )
        self.assertEqual(detail["status"], "In Progress")

    def test_invalid_custom_stage_is_rejected(self) -> None:
        with self.assertRaises(InvalidStageError):
            get_next_stage("Finished")

    def test_part_routes_are_registered(self) -> None:
        paths = app.openapi()["paths"]

        self.assertIn("/parts/{part_id}/quantity", paths)
        self.assertIn("/parts/{part_id}/next-stage", paths)
        self.assertIn("put", paths["/parts/{part_id}/quantity"])
        self.assertIn("put", paths["/parts/{part_id}/next-stage"])


if __name__ == "__main__":
    unittest.main()
