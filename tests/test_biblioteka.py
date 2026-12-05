"""PR2/L9 (F8): an interrupted save never leaves a half priprema.json or a preparation without its source photo."""
import json
import os
import unittest
from unittest import mock

from PIL import Image

import biblioteka
from tests.helpers import D, H, fresh


def slika(ime, boja):
    p = str(D / ime)
    Image.new("RGB", (40, 30), boja).save(p, "JPEG")
    return p


class BibliotekaF8Test(unittest.TestCase):
    def setUp(self):
        self.s = fresh()
        self.koren = str(D / "biblioteka")
        z = biblioteka.sacuvaj(self.koren, "Proba", slika("a.jpg", "red"), {"zum": 1.5}, {"naziv": "R"})
        self.f = z["fascikla"]

    def test_interrupted_json_keeps_old(self):
        def pola(obj, f, **kw):
            f.write('{\n  "naziv": "P')
            raise OSError(28, "No space left on device")
        with mock.patch.object(biblioteka.json, "dump", pola):
            with self.assertRaises(OSError):
                biblioteka.sacuvaj(self.koren, "Proba", slika("a2.jpg", "blue"), {"zum": 2.0}, {"naziv": "R"},
                                   prepisi=self.f)
        self.assertEqual([z["fascikla"] for z in biblioteka.spisak(self.koren)], [self.f])
        z = biblioteka.ucitaj(self.koren, self.f)
        self.assertEqual(z["podesavanja"]["zum"], 1.5)
        with Image.open(z["putanja_izvora"]) as im:          # old photo stays with old settings
            self.assertGreater(im.convert("RGB").getpixel((20, 15))[0], 200)
        self.assertEqual([x for x in os.listdir(os.path.join(self.koren, self.f)) if x.endswith(".cuva")], [])

    def test_interrupted_copy_keeps_old_source(self):
        with mock.patch.object(biblioteka.shutil, "copy2", side_effect=OSError(28, "No space left on device")):
            with self.assertRaises(OSError):
                biblioteka.sacuvaj(self.koren, "Proba", slika("b.png", "blue"), {"zum": 2.0}, {"naziv": "R"},
                                   prepisi=self.f)
        z = biblioteka.ucitaj(self.koren, self.f)
        self.assertTrue(os.path.isfile(z["putanja_izvora"]), os.listdir(os.path.join(self.koren, self.f)))

    def test_overwrite_replaces_source_and_keeps_backup(self):
        biblioteka.sacuvaj(self.koren, "Proba", slika("b.png", "blue"), {"zum": 2.0}, {"naziv": "R"}, prepisi=self.f)
        put = os.path.join(self.koren, self.f)
        self.assertEqual(sorted(x for x in os.listdir(put) if x.startswith("izvor")), ["izvor.png"])
        self.assertEqual(biblioteka.ucitaj(self.koren, self.f)["podesavanja"]["zum"], 2.0)
        with open(os.path.join(put, "priprema.json.rezerva"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["podesavanja"]["zum"], 1.5)

    def test_broken_file_falls_back_to_backup(self):
        biblioteka.sacuvaj(self.koren, "Proba", slika("a.jpg", "red"), {"zum": 2.0}, {"naziv": "R"}, prepisi=self.f)
        with open(os.path.join(self.koren, self.f, "priprema.json"), "w", encoding="utf-8") as f:
            f.write('{"naz')
        self.assertEqual([z["fascikla"] for z in biblioteka.spisak(self.koren)], [self.f])
        self.assertEqual(biblioteka.ucitaj(self.koren, self.f)["podesavanja"]["zum"], 1.5)


    def test_open_photo_uses_backup_settings(self):
        s = self.s
        biblioteka.sacuvaj(self.koren, "Proba", slika("a.jpg", "red"), {"zum": 2.0}, {"naziv": "R"}, prepisi=self.f)
        with open(os.path.join(self.koren, self.f, "priprema.json"), "w", encoding="utf-8") as f:
            f.write('{"naz')
        c = s.app.test_client()
        c.post("/api/app", json={"biblioteka": self.koren}, headers=H)
        r = c.post("/api/otvori_iz_biblioteke", json={"put": self.f + "/izvor.jpg"}, headers=H)
        self.assertEqual(r.status_code, 200, r.data[:200])
        self.assertEqual(s.SLIKE[s.REDOSLED[0]]["pod"]["zum"], 1.5)


if __name__ == "__main__":
    unittest.main()
