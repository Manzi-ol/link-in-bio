import os
import sqlite3
import tempfile
import unittest

_tmp = tempfile.TemporaryDirectory()
os.environ["LINKS_DB"] = os.path.join(_tmp.name, "test.db")

from app import app, init_db  # noqa: E402


class LinkInBioTests(unittest.TestCase):
    def setUp(self):
        app.testing = True
        self.client = app.test_client()
        init_db()
        with sqlite3.connect(os.environ["LINKS_DB"]) as connection:
            connection.execute("DELETE FROM links")

    def create(self, label="GitHub", url="github.com/Manzi-ol"):
        return self.client.post("/api/links", json={"label": label, "url": url})

    def test_create_adds_scheme(self):
        response = self.create()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.get_json()["url"], "https://github.com/Manzi-ol")

    def test_public_page_lists_active_links(self):
        created = self.create().get_json()
        body = self.client.get("/").get_data(as_text=True)
        self.assertIn("GitHub", body)
        self.assertIn(f"/go/{created['id']}", body)

    def test_redirect_counts_click(self):
        created = self.create().get_json()
        response = self.client.get(f"/go/{created['id']}")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "https://github.com/Manzi-ol")

        links = self.client.get("/api/links").get_json()
        self.assertEqual(links[0]["clicks"], 1)

    def test_hidden_link_is_not_public(self):
        created = self.create().get_json()
        self.client.patch(f"/api/links/{created['id']}", json={"active": False})
        body = self.client.get("/").get_data(as_text=True)
        self.assertNotIn("GitHub", body)
        self.assertEqual(self.client.get(f"/go/{created['id']}").status_code, 404)

    def test_delete(self):
        created = self.create().get_json()
        self.assertEqual(self.client.delete(f"/api/links/{created['id']}").status_code, 204)
        self.assertEqual(self.client.get("/api/links").get_json(), [])

    def test_requires_label(self):
        self.assertEqual(self.create(label="").status_code, 400)


if __name__ == "__main__":
    unittest.main()