"""K3: margin/spacing/ruler that leave no room for a magnet are refused (400) and nothing is saved."""
import unittest

import profili
from tests.helpers import H, fresh, serve

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # Playwright is optional on Mirko's machine; the UI test needs it
    sync_playwright = None


class IvicaTest(unittest.TestCase):
    def setUp(self):
        self.s = fresh()
        self.c = self.s.app.test_client()
        self.c.get("/api/podaci", headers=H)          # creates profili.json with defaults
        self.pre = dict(profili.ucitaj()["tabak"])

    def test_margin_without_room_refused(self):
        for telo in ({"ivica": 120}, {"ivica": 80, "razmak": 5}, {"ivica": 80, "lenjir": False}):
            r = self.c.post("/api/app", json=telo, headers=H)
            self.assertEqual(r.status_code, 400, (telo, r.data[:200]))
            j = r.get_json()
            self.assertFalse(j["ok"])
            self.assertTrue(j["poruka"])
            self.assertEqual(profili.ucitaj()["tabak"], self.pre, telo)
        self.assertEqual(self.c.get("/api/tabak_pregled", headers=H).status_code, 200)

    def test_normal_margin_saved(self):
        r = self.c.post("/api/app", json={"ivica": 8, "razmak": 10}, headers=H)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(profili.ucitaj()["tabak"]["ivica"], 8)

    def test_broken_profile_preview_does_not_crash(self):
        d = profili.ucitaj(); d["tabak"]["ivica"] = 120; profili.sacuvaj(d)
        self.assertEqual(self.c.get("/api/tabak_pregled", headers=H).status_code, 200)


@unittest.skipIf(sync_playwright is None, "Playwright nije instaliran")
class IvicaUiTest(unittest.TestCase):
    def test_refused_margin_shows_message_and_restores_field(self):
        srv = serve(9118)
        try:
            with sync_playwright() as p:
                b = p.chromium.launch()
                pg = b.new_page(viewport={"width": 1280, "height": 844})
                pg.goto("http://127.0.0.1:9118/")
                pg.wait_for_timeout(800)
                pg.click("button[data-tab=tabak]")
                pg.fill("#t-ivica", "120")
                pg.keyboard.press("Tab")
                pg.wait_for_selector("#dij-poruka[open]", timeout=3000)
                self.assertIn("ne staje", pg.inner_text("#poruka-tekst"))
                self.assertEqual(float(pg.input_value("#t-ivica")), 10.0)
                b.close()
        finally:
            srv.shutdown()


if __name__ == "__main__":
    unittest.main()
