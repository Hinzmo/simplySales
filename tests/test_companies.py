import unittest
from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models import User


class CompanyTests(unittest.TestCase):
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

    def _create_user_token(self, username, password="password123", role="user"):
        with self.app.app_context():
            user = User(
                username=username,
                password_hash=generate_password_hash(password),
                role=role,
            )
            db.session.add(user)
            db.session.commit()

        res = self.client.post("/login", json={"username": username, "password": password})
        return res.get_json()["access_token"]

    def test_create_list_get_patch_delete_company(self):
        token = self._create_user_token("salesrep1")
        headers = {"Authorization": f"Bearer {token}"}

        create_res = self.client.post(
            "/companies",
            headers=headers,
            json={"name": "Acme Corp", "contact": "jane@acme.com", "revenue": 50000},
        )
        self.assertEqual(create_res.status_code, 201)
        created = create_res.get_json()
        self.assertIn("id", created)
        company_id = created["id"]

        list_res = self.client.get("/companies", headers=headers)
        self.assertEqual(list_res.status_code, 200)
        self.assertEqual(list_res.get_json()["total"], 1)

        get_res = self.client.get(f"/companies/{company_id}", headers=headers)
        self.assertEqual(get_res.status_code, 200)
        self.assertEqual(get_res.get_json()["revenue"], 50000)

        patch_res = self.client.patch(
            f"/companies/{company_id}",
            headers=headers,
            json={"revenue": 75000},
        )
        self.assertEqual(patch_res.status_code, 200)
        self.assertEqual(patch_res.get_json()["revenue"], 75000)

        del_res = self.client.delete(f"/companies/{company_id}", headers=headers)
        self.assertEqual(del_res.status_code, 204)

        missing_res = self.client.get(f"/companies/{company_id}", headers=headers)
        self.assertEqual(missing_res.status_code, 404)

    def test_validation_errors(self):
        token = self._create_user_token("salesrep1")
        headers = {"Authorization": f"Bearer {token}"}

        self.assertEqual(self.client.post("/companies", headers=headers, json={}).status_code, 400)
        self.assertEqual(
            self.client.post(
                "/companies",
                headers=headers,
                json={"name": "Acme", "contact": "c", "revenue": "not-an-int"},
            ).status_code,
            400,
        )
        self.assertEqual(
            self.client.post(
                "/companies",
                headers=headers,
                json={"name": "Acme", "contact": "c", "revenue": True},
            ).status_code,
            400,
        )
        self.assertEqual(self.client.get("/companies?page=0", headers=headers).status_code, 400)
        self.assertEqual(self.client.get("/companies?per_page=999", headers=headers).status_code, 400)

        created = self.client.post(
            "/companies",
            headers=headers,
            json={"name": "Acme", "contact": "c", "revenue": 100},
        ).get_json()
        self.assertEqual(
            self.client.patch(f"/companies/{created['id']}", headers=headers, json={}).status_code,
            400,
        )
        self.assertEqual(
            self.client.patch(
                f"/companies/{created['id']}",
                headers=headers,
                json={"name": ""},
            ).status_code,
            400,
        )

    def test_ownership_and_admin_access(self):
        owner_token = self._create_user_token("salesrep1")
        other_token = self._create_user_token("salesrep2")
        admin_token = self._create_user_token("adminuser", role="admin")

        created = self.client.post(
            "/companies",
            headers={"Authorization": f"Bearer {owner_token}"},
            json={"name": "Owner Co", "contact": "owner@co.com", "revenue": 1000},
        ).get_json()
        company_id = created["id"]

        for method in ("get", "patch", "delete"):
            kwargs = {"headers": {"Authorization": f"Bearer {other_token}"}}
            if method == "patch":
                kwargs["json"] = {"name": "Hijacked"}
            res = getattr(self.client, method)(f"/companies/{company_id}", **kwargs)
            self.assertEqual(res.status_code, 403)

        admin_get = self.client.get(
            f"/companies/{company_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        self.assertEqual(admin_get.status_code, 200)
        self.assertEqual(admin_get.get_json()["name"], "Owner Co")

        admin_list = self.client.get(
            "/companies",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        self.assertEqual(admin_list.status_code, 200)
        self.assertEqual(admin_list.get_json()["total"], 1)


if __name__ == "__main__":
    unittest.main()
