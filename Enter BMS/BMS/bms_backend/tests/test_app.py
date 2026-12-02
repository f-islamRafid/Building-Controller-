import os
import unittest
from unittest.mock import patch

os.environ["DATABASE_URL"] = "sqlite://"
os.environ.pop("APP_ENV", None)
os.environ.pop("RENDER", None)
os.environ.pop("SETUP_SECRET_KEY", None)
os.environ.pop("INITIAL_ADMIN_EMAIL", None)
os.environ.pop("INITIAL_ADMIN_PASSWORD", None)

from app import Apartment, User, app, db
from flask_jwt_extended import create_access_token
from werkzeug.security import check_password_hash, generate_password_hash
from sqlalchemy import inspect


with app.app_context():
    STARTUP_TABLES = set(inspect(db.engine).get_table_names())
EXPECTED_TABLES = {
    "user",
    "apartment",
    "notice",
    "private_notice",
    "complaint",
    "chat_message",
}


class AppApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        cls.client = app.test_client()

    def setUp(self):
        with app.app_context():
            db.drop_all()
            db.create_all()

    def tearDown(self):
        with app.app_context():
            db.session.remove()

    def test_tables_are_created_on_application_startup(self):
        self.assertTrue(EXPECTED_TABLES.issubset(STARTUP_TABLES))

    def test_table_backed_read_endpoints_work_on_an_empty_database(self):
        stats = self.client.get("/api/stats")
        notices = self.client.get("/api/notices")
        vacant_apartments = self.client.get("/api/apartments/vacant")

        self.assertEqual(stats.status_code, 200)
        self.assertEqual(stats.get_json(), {
            "flats": {"total": 0, "occupied": 0, "vacant": 0},
            "notices": 0,
            "complaints": {"total": 0, "pending": 0, "resolved": 0},
        })
        self.assertEqual(notices.status_code, 200)
        self.assertEqual(notices.get_json(), [])
        self.assertEqual(vacant_apartments.status_code, 200)
        self.assertEqual(vacant_apartments.get_json(), [])

    def test_setup_requires_a_secret_and_post(self):
        with patch.dict(os.environ, {"SETUP_SECRET_KEY": ""}):
            response = self.client.post("/database-setup-migrate")

        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.client.get("/database-setup-migrate").status_code, 405)

    def test_setup_rejects_partial_admin_credentials(self):
        setup_env = {
            "SETUP_SECRET_KEY": "test-setup-secret",
            "INITIAL_ADMIN_EMAIL": "admin@example.test",
            "INITIAL_ADMIN_PASSWORD": "",
        }
        with patch.dict(os.environ, setup_env):
            response = self.client.post(
                "/database-setup-migrate",
                headers={"X-Setup-Key": "test-setup-secret"},
            )

        self.assertEqual(response.status_code, 400)
        with app.app_context():
            self.assertEqual(Apartment.query.count(), 0)

    def test_user_info_includes_the_user_id_used_by_chat(self):
        with app.app_context():
            user = User(
                full_name="Test Resident",
                email="resident@example.test",
                password_hash=generate_password_hash("test-password"),
            )
            db.session.add(user)
            db.session.commit()
            token = create_access_token(identity=user.email)
            user_id = user.id

        response = self.client.get(
            "/api/user_info",
            headers={"Authorization": f"Bearer {token}"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["user_id"], user_id)

    def test_setup_is_idempotent_and_never_resets_existing_admin_password(self):
        original_password = "existing-admin-password"
        with app.app_context():
            db.session.add(User(
                full_name="Existing Admin",
                email="admin@example.test",
                password_hash=generate_password_hash(original_password),
                role="admin",
                must_change_password=False,
            ))
            db.session.commit()

        setup_env = {
            "SETUP_SECRET_KEY": "test-setup-secret",
            "INITIAL_ADMIN_EMAIL": "admin@example.test",
            "INITIAL_ADMIN_PASSWORD": "replacement-password",
        }
        with patch.dict(os.environ, setup_env):
            first_response = self.client.post(
                "/database-setup-migrate",
                headers={"X-Setup-Key": "test-setup-secret"},
            )
            second_response = self.client.post(
                "/database-setup-migrate",
                headers={"X-Setup-Key": "test-setup-secret"},
            )

        self.assertEqual(first_response.status_code, 200)
        self.assertEqual(second_response.status_code, 200)
        with app.app_context():
            admin = User.query.filter_by(email="admin@example.test").one()
            self.assertTrue(check_password_hash(admin.password_hash, original_password))
            self.assertEqual(Apartment.query.count(), 10)


if __name__ == "__main__":
    unittest.main()
