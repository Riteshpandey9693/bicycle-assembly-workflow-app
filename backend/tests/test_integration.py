import os
import unittest

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_integration.db")

from fastapi.testclient import TestClient

from app.auth.hashing import hash_password
from app.database import Base, SessionLocal, engine
from app.models.user import User
from main import app


class IntegrationTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        cls.client = TestClient(app)

    def setUp(self) -> None:
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        self.session = SessionLocal()

        self.admin = User(email="admin@example.com", hashed_password=hash_password("password123"))
        self.user_a = User(email="usera@example.com", hashed_password=hash_password("password123"))
        self.user_b = User(email="userb@example.com", hashed_password=hash_password("password123"))
        self.session.add_all([self.admin, self.user_a, self.user_b])
        self.session.commit()
        self.session.refresh(self.admin)
        self.session.refresh(self.user_a)
        self.session.refresh(self.user_b)

    def tearDown(self) -> None:
        self.session.close()

    def login(self, email: str, password: str) -> str:
        response = self.client.post("/auth/login", json={"email": email, "password": password})
        self.assertEqual(response.status_code, 200, response.text)
        data = response.json()
        self.assertTrue(data["success"])
        self.assertIn("access_token", data)
        self.assertEqual(data["token_type"], "bearer")
        return data["access_token"]

    def auth_headers(self, token: str) -> dict[str, str]:
        return {"Authorization": f"Bearer {token}"}

    # ------------------------------------------------------------------
    # Authentication
    # ------------------------------------------------------------------

    def test_valid_login_returns_jwt(self) -> None:
        token = self.login("admin@example.com", "password123")
        self.assertTrue(len(token) > 0)

    def test_invalid_login_returns_401(self) -> None:
        response = self.client.post(
            "/auth/login",
            json={"email": "admin@example.com", "password": "wrong"},
        )
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["detail"], "Invalid credentials")

    def test_protected_route_without_token_returns_401(self) -> None:
        response = self.client.get("/bicycles")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["detail"], "Authentication required")

    def test_auth_me_returns_current_user(self) -> None:
        token = self.login("admin@example.com", "password123")
        response = self.client.get("/auth/me", headers=self.auth_headers(token))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["email"], "admin@example.com")
        self.assertEqual(data["id"], self.admin.id)

    # ------------------------------------------------------------------
    # Bicycle creation
    # ------------------------------------------------------------------

    def test_create_bicycle_returns_201_with_auto_parts(self) -> None:
        token = self.login("admin@example.com", "password123")
        response = self.client.post(
            "/bicycles",
            json={"name": "Mountain Bike"},
            headers=self.auth_headers(token),
        )
        self.assertEqual(response.status_code, 201, response.text)
        data = response.json()

        self.assertEqual(data["name"], "Mountain Bike")
        self.assertEqual(data["status"], "In Progress")
        self.assertEqual(len(data["parts"]), 3)
        self.assertEqual([part["name"] for part in data["parts"]], ["Body", "Wheel", "Handle"])
        self.assertTrue(all(part["quantity"] == 1 for part in data["parts"]))
        self.assertTrue(all(part["stage"] == "Procurement" for part in data["parts"]))

    def test_create_bicycle_rejects_blank_name(self) -> None:
        token = self.login("admin@example.com", "password123")
        response = self.client.post(
            "/bicycles",
            json={"name": "   "},
            headers=self.auth_headers(token),
        )
        self.assertEqual(response.status_code, 422)

    # ------------------------------------------------------------------
    # Bicycle list & ownership
    # ------------------------------------------------------------------

    def test_list_bicycles_returns_only_current_user_records(self) -> None:
        token_a = self.login("usera@example.com", "password123")
        token_b = self.login("userb@example.com", "password123")

        self.client.post(
            "/bicycles",
            json={"name": "User A Bike"},
            headers=self.auth_headers(token_a),
        )
        self.client.post(
            "/bicycles",
            json={"name": "User B Bike"},
            headers=self.auth_headers(token_b),
        )

        response_a = self.client.get("/bicycles", headers=self.auth_headers(token_a))
        response_b = self.client.get("/bicycles", headers=self.auth_headers(token_b))

        self.assertEqual(response_a.status_code, 200)
        self.assertEqual(response_b.status_code, 200)
        self.assertEqual(len(response_a.json()), 1)
        self.assertEqual(len(response_b.json()), 1)
        self.assertEqual(response_a.json()[0]["name"], "User A Bike")
        self.assertEqual(response_b.json()[0]["name"], "User B Bike")

    def test_bicycle_list_includes_required_fields(self) -> None:
        token = self.login("admin@example.com", "password123")
        self.client.post(
            "/bicycles",
            json={"name": "Road Bike"},
            headers=self.auth_headers(token),
        )

        response = self.client.get("/bicycles", headers=self.auth_headers(token))
        self.assertEqual(response.status_code, 200)
        bicycle = response.json()[0]

        self.assertIn("id", bicycle)
        self.assertIn("name", bicycle)
        self.assertIn("status", bicycle)
        self.assertIn("created_at", bicycle)

    # ------------------------------------------------------------------
    # Bicycle detail
    # ------------------------------------------------------------------

    def test_bicycle_detail_includes_parts(self) -> None:
        token = self.login("admin@example.com", "password123")
        created = self.client.post(
            "/bicycles",
            json={"name": "Detail Bike"},
            headers=self.auth_headers(token),
        ).json()

        response = self.client.get(
            f"/bicycles/{created['id']}",
            headers=self.auth_headers(token),
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["name"], "Detail Bike")
        self.assertEqual(len(data["parts"]), 3)

    def test_bicycle_detail_returns_404_for_missing_id(self) -> None:
        token = self.login("admin@example.com", "password123")
        response = self.client.get("/bicycles/99999", headers=self.auth_headers(token))
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Bicycle not found")

    def test_bicycle_detail_returns_403_for_other_users_bicycle(self) -> None:
        token_a = self.login("usera@example.com", "password123")
        token_b = self.login("userb@example.com", "password123")

        created = self.client.post(
            "/bicycles",
            json={"name": "Private Bike"},
            headers=self.auth_headers(token_a),
        ).json()

        response = self.client.get(
            f"/bicycles/{created['id']}",
            headers=self.auth_headers(token_b),
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json()["detail"], "Access denied")

    # ------------------------------------------------------------------
    # Quantity updates
    # ------------------------------------------------------------------

    def test_update_quantity_success(self) -> None:
        token = self.login("admin@example.com", "password123")
        created = self.client.post(
            "/bicycles",
            json={"name": "Qty Bike"},
            headers=self.auth_headers(token),
        ).json()
        wheel = next(part for part in created["parts"] if part["name"] == "Wheel")

        response = self.client.put(
            f"/parts/{wheel['id']}/quantity",
            json={"quantity": 3},
            headers=self.auth_headers(token),
        )
        self.assertEqual(response.status_code, 200, response.text)
        data = response.json()
        self.assertTrue(data["success"])
        self.assertEqual(data["part"]["quantity"], 3)
        self.assertEqual(data["part"]["part_name"], "Wheel")

    def test_update_quantity_rejects_zero(self) -> None:
        token = self.login("admin@example.com", "password123")
        created = self.client.post(
            "/bicycles",
            json={"name": "Zero Bike"},
            headers=self.auth_headers(token),
        ).json()
        part_id = created["parts"][0]["id"]

        response = self.client.put(
            f"/parts/{part_id}/quantity",
            json={"quantity": 0},
            headers=self.auth_headers(token),
        )
        self.assertEqual(response.status_code, 422)

    def test_update_quantity_rejects_negative(self) -> None:
        token = self.login("admin@example.com", "password123")
        created = self.client.post(
            "/bicycles",
            json={"name": "Negative Bike"},
            headers=self.auth_headers(token),
        ).json()
        part_id = created["parts"][0]["id"]

        response = self.client.put(
            f"/parts/{part_id}/quantity",
            json={"quantity": -1},
            headers=self.auth_headers(token),
        )
        self.assertEqual(response.status_code, 422)

    def test_update_quantity_returns_403_for_other_users_part(self) -> None:
        token_a = self.login("usera@example.com", "password123")
        token_b = self.login("userb@example.com", "password123")

        created = self.client.post(
            "/bicycles",
            json={"name": "Owner Bike"},
            headers=self.auth_headers(token_a),
        ).json()
        part_id = created["parts"][0]["id"]

        response = self.client.put(
            f"/parts/{part_id}/quantity",
            json={"quantity": 5},
            headers=self.auth_headers(token_b),
        )
        self.assertEqual(response.status_code, 403)

    # ------------------------------------------------------------------
    # Workflow progression
    # ------------------------------------------------------------------

    def test_progress_procurement_to_assembly_to_done(self) -> None:
        token = self.login("admin@example.com", "password123")
        created = self.client.post(
            "/bicycles",
            json={"name": "Workflow Bike"},
            headers=self.auth_headers(token),
        ).json()
        part_id = created["parts"][0]["id"]

        first = self.client.put(
            f"/parts/{part_id}/next-stage",
            headers=self.auth_headers(token),
        )
        self.assertEqual(first.status_code, 200)
        self.assertEqual(first.json()["part"]["stage"], "Assembly")

        second = self.client.put(
            f"/parts/{part_id}/next-stage",
            headers=self.auth_headers(token),
        )
        self.assertEqual(second.status_code, 200)
        self.assertEqual(second.json()["part"]["stage"], "Done")

    def test_progress_done_part_returns_400(self) -> None:
        token = self.login("admin@example.com", "password123")
        created = self.client.post(
            "/bicycles",
            json={"name": "Done Bike"},
            headers=self.auth_headers(token),
        ).json()
        part_id = created["parts"][0]["id"]

        self.client.put(f"/parts/{part_id}/next-stage", headers=self.auth_headers(token))
        self.client.put(f"/parts/{part_id}/next-stage", headers=self.auth_headers(token))

        response = self.client.put(
            f"/parts/{part_id}/next-stage",
            headers=self.auth_headers(token),
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["detail"], "Part is already completed")

    def test_progress_part_returns_403_for_other_user(self) -> None:
        token_a = self.login("usera@example.com", "password123")
        token_b = self.login("userb@example.com", "password123")

        created = self.client.post(
            "/bicycles",
            json={"name": "Protected Bike"},
            headers=self.auth_headers(token_a),
        ).json()
        part_id = created["parts"][0]["id"]

        response = self.client.put(
            f"/parts/{part_id}/next-stage",
            headers=self.auth_headers(token_b),
        )
        self.assertEqual(response.status_code, 403)

    # ------------------------------------------------------------------
    # Bicycle status (derived)
    # ------------------------------------------------------------------

    def test_bicycle_status_in_progress_when_any_part_incomplete(self) -> None:
        token = self.login("admin@example.com", "password123")
        created = self.client.post(
            "/bicycles",
            json={"name": "Partial Bike"},
            headers=self.auth_headers(token),
        ).json()

        body = created["parts"][0]
        self.client.put(f"/parts/{body['id']}/next-stage", headers=self.auth_headers(token))
        self.client.put(f"/parts/{body['id']}/next-stage", headers=self.auth_headers(token))

        detail = self.client.get(
            f"/bicycles/{created['id']}",
            headers=self.auth_headers(token),
        ).json()
        self.assertEqual(detail["status"], "In Progress")

    def test_bicycle_status_done_when_all_parts_done(self) -> None:
        token = self.login("admin@example.com", "password123")
        created = self.client.post(
            "/bicycles",
            json={"name": "Complete Bike"},
            headers=self.auth_headers(token),
        ).json()

        for part in created["parts"]:
            self.client.put(f"/parts/{part['id']}/next-stage", headers=self.auth_headers(token))
            self.client.put(f"/parts/{part['id']}/next-stage", headers=self.auth_headers(token))

        detail = self.client.get(
            f"/bicycles/{created['id']}",
            headers=self.auth_headers(token),
        ).json()
        self.assertEqual(detail["status"], "Done")

    # ------------------------------------------------------------------
    # End-to-end scenario
    # ------------------------------------------------------------------

    def test_end_to_end_road_bike_workflow(self) -> None:
        token = self.login("admin@example.com", "password123")

        created = self.client.post(
            "/bicycles",
            json={"name": "Road Bike"},
            headers=self.auth_headers(token),
        ).json()
        self.assertEqual(created["name"], "Road Bike")
        self.assertEqual(len(created["parts"]), 3)

        parts_by_name = {part["name"]: part for part in created["parts"]}

        quantities = {"Body": 1, "Wheel": 2, "Handle": 1}
        for name, quantity in quantities.items():
            response = self.client.put(
                f"/parts/{parts_by_name[name]['id']}/quantity",
                json={"quantity": quantity},
                headers=self.auth_headers(token),
            )
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["part"]["quantity"], quantity)

        for part in created["parts"]:
            first = self.client.put(
                f"/parts/{part['id']}/next-stage",
                headers=self.auth_headers(token),
            )
            self.assertEqual(first.status_code, 200)
            self.assertEqual(first.json()["part"]["stage"], "Assembly")

            second = self.client.put(
                f"/parts/{part['id']}/next-stage",
                headers=self.auth_headers(token),
            )
            self.assertEqual(second.status_code, 200)
            self.assertEqual(second.json()["part"]["stage"], "Done")

        final = self.client.get(
            f"/bicycles/{created['id']}",
            headers=self.auth_headers(token),
        ).json()
        self.assertEqual(final["name"], "Road Bike")
        self.assertEqual(final["status"], "Done")
        self.assertTrue(all(part["stage"] == "Done" for part in final["parts"]))
        wheel = next(part for part in final["parts"] if part["name"] == "Wheel")
        self.assertEqual(wheel["quantity"], 2)


if __name__ == "__main__":
    unittest.main()
