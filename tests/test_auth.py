import unittest
from datetime import datetime, timedelta, timezone
import jwt
from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models import User


class AuthTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app("testing")
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
            db.engine.dispose()

    def _register_and_login(self, username="salesrep1", password="password123"):
        self.client.post(
            "/register",
            json={"username": username, "password": password},
        )
        res = self.client.post(
            "/login",
            json={"username": username, "password": password},
        )
        return res.get_json()["access_token"]

    def test_register_success_and_duplicate(self):
        res = self.client.post(
            "/register",
            json={"username": "salesrep1", "password": "password123"},
        )
        self.assertEqual(res.status_code, 201)

        dup = self.client.post(
            "/register",
            json={"username": "salesrep1", "password": "password123"},
        )
        self.assertEqual(dup.status_code, 409)

    def test_register_validation_handles_bad_types_and_missing_body(self):
        self.assertEqual(self.client.post("/register").status_code, 400)
        self.assertEqual(
            self.client.post("/register", json={"username": 12345678, "password": "password123"}).status_code,
            400,
        )
        self.assertEqual(
            self.client.post("/register", json={"username": "        ", "password": "password123"}).status_code,
            400,
        )
        self.assertEqual(
            self.client.post("/register", json={"username": "salesrep1", "password": "short"}).status_code,
            400,
        )

    def test_login_bad_json_and_wrong_credentials(self):
        self.assertEqual(self.client.post("/login").status_code, 400)
        res = self.client.post(
            "/login",
            json={"username": "missinguser", "password": "password123"},
        )
        self.assertEqual(res.status_code, 401)
        self.assertEqual(res.get_json()["message"], "Username or password incorrect.")

    def test_token_validation_and_bad_tokens_return_401(self):
        token = self._register_and_login()

        ok_res = self.client.get(
            "/profile",
            headers={"Authorization": f"Bearer {token}"},
        )
        self.assertEqual(ok_res.status_code, 200)
        self.assertEqual(ok_res.get_json()["username"], "salesrep1")

        bad_res = self.client.get(
            "/profile",
            headers={"Authorization": "Bearer not-a-real-jwt"},
        )
        self.assertEqual(bad_res.status_code, 401)

        with self.app.app_context():
            expired_token = jwt.encode(
                {
                    "sub": "1",
                    "exp": datetime.now(timezone.utc) - timedelta(seconds=10),
                    "role": "user",
                },
                self.app.config["JWT_SECRET_KEY"],
                algorithm="HS256",
            )
        exp_res = self.client.get(
            "/profile",
            headers={"Authorization": f"Bearer {expired_token}"},
        )
        self.assertEqual(exp_res.status_code, 401)
        self.assertEqual(exp_res.get_json()["message"], "Token is expired")

    def test_admin_health_route(self):
        user_token = self._register_and_login("regularuser", "password123")
        forbidden = self.client.get(
            "/admin/server-health",
            headers={"Authorization": f"Bearer {user_token}"},
        )
        self.assertEqual(forbidden.status_code, 403)
        self.assertEqual(forbidden.get_json()["code"], "FORBIDDEN")

        with self.app.app_context():
            admin = User(
                username="adminuser",
                password_hash=generate_password_hash("password123"),
                role="admin",
            )
            db.session.add(admin)
            db.session.commit()

        login_res = self.client.post(
            "/login",
            json={"username": "adminuser", "password": "password123"},
        )
        admin_token = login_res.get_json()["access_token"]
        ok = self.client.get(
            "/admin/server-health",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.get_json()["status"], "ok")


if __name__ == "__main__":
    unittest.main()
