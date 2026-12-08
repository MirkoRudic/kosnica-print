"""Bezbednost (QA 08.12.2026): zaglavlja protiv uramljivanja i putanje iz sačuvane pripreme.

B-02: tuđa stranica je uramila app i klikom unutar okvira obrisala sliku (zahtev iz okvira
      ide kao same-origin, pa ga F9 ne vidi) — odgovor mora da zabrani uramljivanje.
B-03: `fajl` iz prelom.json / solja.json i `izvor` iz priprema.json nisu prolazili kroz
      `_unutar`, pa je sačuvana priprema mogla da izvede app van biblioteke.
B-04: `_unutar` je koristio abspath, pa se simboličkim linkom unutar biblioteke izlazilo iz nje.
"""
import json
import os
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import biblioteka  # noqa: E402
import server  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from helpers import D, fresh  # noqa: E402

H = {"Host": "127.0.0.1:8733"}


class ZaglavljaTest(unittest.TestCase):
    """B-02"""

    def setUp(self):
        self.c = server.app.test_client()

    def test_stranica_se_ne_sme_uramiti(self):
        r = self.c.get("/", headers=H, base_url="http://127.0.0.1:8733")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.headers.get("X-Frame-Options"), "DENY")
        self.assertIn("frame-ancestors 'none'", r.headers.get("Content-Security-Policy", ""))

    def test_i_api_odgovor_nosi_zabranu(self):
        r = self.c.get("/health", headers=H, base_url="http://127.0.0.1:8733")
        self.assertEqual(r.headers.get("X-Frame-Options"), "DENY")


class PutanjeIzPripremeTest(unittest.TestCase):
    """B-03 i B-04"""

    def setUp(self):
        fresh()
        self.koren = D / "bib"
        self.koren.mkdir(parents=True, exist_ok=True)
        self.tajna = D / "tajna.txt"
        self.tajna.write_text("tajni sadrzaj", encoding="utf-8")

    def test_prelom_ne_sme_da_uzme_fajl_van_biblioteke(self):
        f = self.koren / "Podmetnuto"
        f.mkdir()
        (f / "prelom.json").write_text(json.dumps({
            "strane": {"lice": {"scena": {"objekti": [
                {"t": "slika", "fajl": str(self.tajna), "ime": "x.jpg"}]}, "fabric": {}},
                "poledjina": {"scena": {"objekti": []}, "fabric": {}}},
        }), encoding="utf-8")
        import prelom
        pre = set(os.listdir(server.RADNA))
        server._otvori_dok(str(self.koren), "Podmetnuto", "prelom.json", prelom.sredi)
        nove = set(os.listdir(server.RADNA)) - pre
        for n in nove:
            self.assertNotIn("tajni sadrzaj",
                             (Path(server.RADNA) / n).read_text(encoding="utf-8", errors="ignore"),
                             "fajl van biblioteke je prekopiran u Nedavno")
        self.assertEqual(nove, set(), "ništa van biblioteke ne sme da uđe u Nedavno")

    def test_priprema_ne_sme_da_pokaze_izvor_van_biblioteke(self):
        f = self.koren / "Ramic"
        f.mkdir()
        (f / "priprema.json").write_text(json.dumps({"izvor": "../../tajna.txt"}), encoding="utf-8")
        z = biblioteka.ucitaj(str(self.koren), "Ramic")
        if z and z.get("putanja_izvora"):
            self.assertTrue(
                os.path.realpath(z["putanja_izvora"]).startswith(os.path.realpath(str(self.koren))),
                "izvor pripreme pokazuje van biblioteke: " + z["putanja_izvora"])

    def test_link_ne_izvodi_iz_biblioteke(self):
        napolju = D / "napolju"
        napolju.mkdir(exist_ok=True)
        (napolju / "a.txt").write_text("van", encoding="utf-8")
        link = self.koren / "link"
        if link.exists() or link.is_symlink():
            link.unlink()
        os.symlink(napolju, link)
        with self.assertRaises(ValueError):
            server._unutar(str(self.koren), "link/a.txt")

    def tearDown(self):
        shutil.rmtree(D, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
