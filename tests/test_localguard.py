"""F9: the server answers only its own window (DNS rebinding, CSRF from another page)."""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import server  # noqa: E402

EVIL = {"Origin": "https://evil.example", "Sec-Fetch-Site": "cross-site", "Content-Type": "text/plain"}


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.c = server.app.test_client()

    def test_cross_site_post_refused(self):
        r = self.c.post("/api/tabak_maks", data="{}", headers=EVIL, base_url="http://127.0.0.1:8733")
        self.assertEqual(r.status_code, 403)
        r = self.c.delete("/api/slika/nepostoji", headers=EVIL, base_url="http://127.0.0.1:8733")
        self.assertEqual(r.status_code, 403)
        r = self.c.post("/api/tabak_maks", data="{}", base_url="http://127.0.0.1:8733",
                        headers={"Origin": "http://127.0.0.1:8733", "Sec-Fetch-Site": "same-origin"})
        self.assertNotEqual(r.status_code, 403)

    def test_cross_site_get_refused(self):
        """localguard 1.1+: GET from another page too (an <img> or a link on a foreign site)"""
        for h in ({"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Dest": "image"},
                  {"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "document"}):
            self.assertEqual(self.c.get("/health", headers=h, base_url="http://127.0.0.1:8733").status_code, 403)
        r = self.c.get("/health", headers={"Sec-Fetch-Site": "same-origin"}, base_url="http://127.0.0.1:8733")
        self.assertEqual(r.status_code, 200)

    def test_foreign_host_refused(self):
        r = self.c.get("/health", base_url="http://evil.example:8733")
        self.assertEqual(r.status_code, 403)

    def test_own_page_allowed(self):
        r = self.c.get("/health", base_url="http://127.0.0.1:8733")
        self.assertEqual(r.status_code, 200)
        r = self.c.get("/health", base_url="http://localhost:8733")
        self.assertEqual(r.status_code, 200)


if __name__ == "__main__":
    unittest.main()
