"""S1: no route may leave a profile where not a single magnet fits on the sheet (one shared check).

Paths that change the frame, the sheet or the scale: choosing a frame, saving/editing a frame,
deleting a frame, POST /api/podaci, POST /api/app, calibration, densest layout (tabak_maks).
Also: when a sheet cannot be made, the user is told why (PDF), and the print summary says 0, not 1.
"""
import io
import unittest

from PIL import Image

import profili
import tabak
from tests.helpers import H, fresh, serve

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # Playwright is optional on Mirko's machine; the UI test needs it
    sync_playwright = None

MALI = {"naziv": "Mali 20", "prozor_s": 20, "prozor_v": 20, "rez_s": 26, "rez_v": 26}


def po_tabaku():
    d = profili.ucitaj()
    return tabak.raspored(profili.ram_iz(d), d["tabak"], profili.faktor(d))["po_tabaku"]


def mali_sa_marginom_80(c):
    """Small frame (index 1) chosen, margin 80: fits only the small frame, not the default big one (index 0)."""
    c.get("/api/podaci", headers=H)
    assert c.post("/api/ram", json=MALI, headers=H).status_code == 200
    assert c.post("/api/app", json={"ivica": 80}, headers=H).status_code == 200
    assert profili.ucitaj()["izabrani_ram"] == 1 and po_tabaku() >= 1


class RamStajeTest(unittest.TestCase):
    def setUp(self):
        self.s = fresh()
        self.c = self.s.app.test_client()
        mali_sa_marginom_80(self.c)
        self.pre = profili.ucitaj()

    def odbijeno(self, r):
        self.assertEqual(r.status_code, 400, r.data[:200])
        j = r.get_json()
        self.assertFalse(j["ok"])
        self.assertIn("ne staje", j["poruka"])
        self.assertEqual(profili.ucitaj(), self.pre)       # nothing saved
        self.assertGreaterEqual(po_tabaku(), 1)

    def test_izaberi_ram(self):
        self.odbijeno(self.c.post("/api/izaberi_ram/0", headers=H))

    def test_izaberi_ram_koji_staje(self):
        self.c.post("/api/app", json={"ivica": 10}, headers=H)
        self.assertEqual(self.c.post("/api/izaberi_ram/0", headers=H).status_code, 200)
        self.assertEqual(profili.ucitaj()["izabrani_ram"], 0)

    def test_izmena_izabranog_rama(self):
        velik = dict(MALI, prozor_s=69.1, prozor_v=47.7, rez_s=73.1, rez_v=51.7, indeks=1)
        self.odbijeno(self.c.post("/api/ram", json=velik, headers=H))

    def test_izmena_drugog_rama_bez_izbora(self):
        velik = dict(MALI, prozor_s=60, prozor_v=50, rez_s=66, rez_v=56, indeks=0, izaberi=False)
        self.odbijeno(self.c.post("/api/ram", json=velik, headers=H))

    def test_brisanje_izabranog_rama(self):
        # deleting the chosen small frame would leave the big one chosen
        self.odbijeno(self.c.delete("/api/ram/1", headers=H))

    def test_api_podaci(self):
        for izmena in ({"izabrani_ram": 0}, {"tabak": dict(self.pre["tabak"], ivica=120)}):
            d = dict(self.pre, **izmena)
            self.odbijeno(self.c.post("/api/podaci", json=d, headers=H))

    def test_api_app(self):
        self.odbijeno(self.c.post("/api/app", json={"ivica": 120}, headers=H))

    def test_api_app_tema_na_vec_pokvarenom_profilu(self):
        # profile broken by an older version: theme and library folder can still be saved (P2-3)
        d = profili.ucitaj(); d["izabrani_ram"] = 0; profili.sacuvaj(d)
        t = dict(d["tabak"])
        r = self.c.post("/api/app", json={"tema": "tamna", "ivica": t["ivica"], "razmak": t["razmak"],
                                          "lenjir": t.get("lenjir", True)}, headers=H)
        self.assertEqual(r.status_code, 200, r.data[:200])
        self.assertEqual(profili.app_iz(profili.ucitaj())["tema"], "tamna")

    def test_kalibracija(self):
        d = profili.ucitaj()
        r = profili.ram_iz(d)
        # margin at which the small frame fits at 100 % but not at 110 %
        ivica = next(i / 2 for i in range(20, 290)
                     if tabak.raspored(r, dict(d["tabak"], ivica=i / 2), 1.0)["po_tabaku"] >= 1
                     and tabak.raspored(r, dict(d["tabak"], ivica=i / 2), 1.1)["po_tabaku"] < 1)
        d["tabak"]["ivica"] = ivica; profili.sacuvaj(d)
        self.pre = profili.ucitaj()
        L = d["tabak"].get("lenjir_duzina", 150.0)
        self.odbijeno(self.c.post("/api/kalibracija", json={"izmereno": round(L / 1.1, 1)}, headers=H))

    def test_tabak_maks(self):
        d = profili.ucitaj()
        d["ramovi"].append(dict(MALI, naziv="Ceo list", prozor_s=190, prozor_v=190, rez_s=196, rez_v=196))
        d["izabrani_ram"] = 2
        d["tabak"].update(ivica=3.0, razmak=12.0)
        profili.sacuvaj(d)
        self.pre = profili.ucitaj()
        self.assertEqual(po_tabaku(), 1)
        self.odbijeno(self.c.post("/api/tabak_maks", headers=H))


class PorukaKadNeStajeTest(unittest.TestCase):
    """Profile already broken (older version or hand edit): PDF says why, print summary says 0."""
    def setUp(self):
        self.s = fresh()
        self.c = self.s.app.test_client()
        self.c.get("/api/podaci", headers=H)
        b = io.BytesIO(); Image.new("RGB", (60, 40), "blue").save(b, "JPEG"); b.seek(0)
        self.c.post("/api/uvoz", data={"fajl": (b, "plava.jpg")}, headers=H, content_type="multipart/form-data")
        d = profili.ucitaj(); d["tabak"]["ivica"] = 120; profili.sacuvaj(d)

    def test_pdf_kaze_zasto(self):
        r = self.c.post("/api/pdf", json={}, headers=H)
        self.assertEqual(r.status_code, 400, r.data[:200])
        j = r.get_json()
        self.assertIn("ne staje", j["poruka"])
        self.assertNotIn("Nešto nije uspelo", j["poruka"])

    def test_pre_stampe_nula(self):
        j = self.c.post("/api/pre_stampe", json={}, headers=H).get_json()
        self.assertEqual(j["po_tabaku"], 0)
        self.assertEqual(j["tabaka"], 0)


@unittest.skipIf(sync_playwright is None, "Playwright nije instaliran")
class RamStajeUiTest(unittest.TestCase):
    PORT = 9118

    def setUp(self):
        self.srv = serve(self.PORT)
        mali_sa_marginom_80(self.srv.app.test_client())

    def tearDown(self):
        self.srv.shutdown()

    def strana(self, p):
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 844})
        pg.goto(f"http://127.0.0.1:{self.PORT}/")
        pg.wait_for_timeout(800)
        return b, pg

    def test_izbor_velikog_rama_poruka(self):
        with sync_playwright() as p:
            b, pg = self.strana(p)
            try:
                pg.click("#dugme-podesavanja")
                pg.evaluate("()=>vsn.show(document.querySelector('#dij-podesavanja .dij-telo'),'Ramovi')")
                pg.locator(".ram-red").nth(0).click()
                pg.wait_for_selector("#dij-poruka[open]", timeout=3000)
                self.assertIn("ne staje", pg.inner_text("#poruka-tekst"))
                self.assertEqual(profili.ucitaj()["izabrani_ram"], 1)
            finally:
                b.close()

    def test_stampaj_i_pdf_kad_ne_staje(self):
        d = profili.ucitaj(); d["izabrani_ram"] = 0; profili.sacuvaj(d)   # broken by an older version
        b_ = io.BytesIO(); Image.new("RGB", (60, 40), "blue").save(b_, "JPEG"); b_.seek(0)
        self.srv.app.test_client().post("/api/uvoz", data={"fajl": (b_, "plava.jpg")}, headers=H,
                                        content_type="multipart/form-data")
        with sync_playwright() as p:
            b, pg = self.strana(p)
            try:
                pg.click("#dugme-stampaj")
                pg.wait_for_selector("#dij-stampa[open]", timeout=3000)
                pg.wait_for_timeout(300)
                self.assertEqual(pg.inner_text("#s-otisaka").strip(), "0")
                self.assertEqual(pg.inner_text("#s-tabaka").strip(), "0")
                self.assertIn("ne staje", pg.inner_text("#s-poruka"))
                pg.click("#stampa-odustani")
                pg.click("button[data-tab=tabak]")
                pg.click("#dugme-pdf")
                pg.wait_for_selector("#dij-poruka[open]", timeout=5000)
                tekst = pg.inner_text("#poruka-tekst")
                self.assertIn("ne staje", tekst)
                self.assertNotIn("Nešto nije uspelo", tekst)
            finally:
                b.close()


if __name__ == "__main__":
    unittest.main()
