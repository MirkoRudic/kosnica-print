"""Shared brand folder on top of the library (1.26.0): seeded once, same for all app parts, patterns tiled at true size."""
import os
import unittest

from PIL import Image

import brendovi
from tests.helpers import D, H, fresh


class BrendoviTest(unittest.TestCase):
    def setUp(self):
        self.s = fresh(); self.c = self.s.app.test_client()
        self.br = str(D / "brendovi_test")
        d = self.s.profili.ucitaj(); self.s.profili.app_iz(d)["brendovi"] = self.br; self.s.profili.sacuvaj(d)

    def test_seeded_once_and_same_for_every_part(self):
        for m in ("ramic", "printer", "prelom", "solja"):
            p = self.c.get("/api/pregledaj?put=@brend/Ožiljak/Paterni", headers={**H, "X-Modul": m}).json
            self.assertIn("Mm mreža.png", [x["ime"] for x in p["slike"]])
        moj = os.path.join(self.br, "Ožiljak", "Pozadine", "Papir.jpg")
        Image.new("RGB", (4, 4), "red").save(moj)               # user's file is never overwritten
        brendovi.pripremi(self.br)
        self.assertEqual(Image.open(moj).size, (4, 4))
        r = self.c.get("/api/biblioteka/diskovi", headers=H).json
        self.assertTrue(r["brendovi"]["postoji"])
        self.assertEqual(self.c.get("/api/pregledaj?put=@brend/../..", headers=H).status_code, 400)

    def test_pattern_tiles_whole_page_at_true_size(self):
        self.c.get("/api/pregledaj?put=@brend", headers=H)
        r = self.c.post("/api/biblioteka/patern", json={"put": "@brend/Ožiljak/Paterni/Mm mreža.png", "w": 154, "h": 216},
                        headers={**H, "X-Modul": "prelom"}).json
        self.assertTrue(r["ok"])
        put = self.s.SLIKE[r["slika"]["id"]]["putanja"]
        im = Image.open(put)
        self.assertEqual(im.size, (round(154 / 25.4 * 300), round(216 / 25.4 * 300)))
        self.assertEqual(round(im.info["dpi"][0]), 300)
        self.assertEqual(self.c.post("/api/biblioteka/patern", json={"put": "@brend/nema.png", "w": 10, "h": 10},
                                     headers=H).status_code, 404)

    def test_folder_kinds(self):
        self.assertTrue(brendovi.je_patern("@brend/CIM/Paterni/x.png"))
        self.assertTrue(brendovi.je_pozadina("@brend/Ožiljak/pozadine/x.jpg"))
        self.assertFalse(brendovi.je_patern("@brend/Ožiljak/x.png"))
        self.assertTrue(brendovi.je_patern("@brend/2 - Paterni/1 - CIM Paterni/x.png"))
        self.assertTrue(brendovi.je_pozadina("@brend/3 - Pozadine/2 - Ožiljak Pozadine/x.jpg"))


if __name__ == "__main__":
    unittest.main()
