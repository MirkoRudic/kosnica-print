"""Library paths never leave the library folder (QA 2026-12-01 B3, B4, LOG-8)."""
import os
import tempfile
import unittest

from tests.helpers import D, H, fresh
import biblioteka


class PutanjeTest(unittest.TestCase):
    def setUp(self):
        self.s = fresh()
        self.koren = str(D / "lib")
        os.makedirs(self.koren)
        self.van = str(D / "van"); os.makedirs(self.van)
        open(os.path.join(self.van, "izvor.txt"), "w").write("vazno")
        self.img = str(D / "a.jpg")
        from PIL import Image
        Image.new("RGB", (40, 30), "red").save(self.img)

    def test_prepisi_outside_refused(self):
        for p in ("../van", self.van, "a/../../van"):
            with self.assertRaises(ValueError, msg=p):
                biblioteka.sacuvaj(self.koren, "x", self.img, {}, {}, prepisi=p)
        self.assertEqual(os.listdir(self.van), ["izvor.txt"])

    def test_prepisi_existing_works(self):
        z = biblioteka.sacuvaj(self.koren, "Moja", self.img, {}, {})
        biblioteka.sacuvaj(self.koren, "Moja", self.img, {"a": 1}, {}, prepisi="Moja")
        self.assertEqual(sorted(os.listdir(self.koren)), ["Moja"])

    def test_long_names_do_not_mix(self):
        ime = "N" * 88
        biblioteka.sacuvaj(self.koren, ime, self.img, {"k": 1}, {})
        biblioteka.sacuvaj(self.koren, ime, self.img, {"k": 2}, {})
        druga = [z["fascikla"] for z in biblioteka.spisak(self.koren) if z["podesavanja"] == {"k": 2}][0]
        self.assertEqual(biblioteka.ucitaj(self.koren, druga)["podesavanja"], {"k": 2})
        self.assertTrue(biblioteka.obrisi(self.koren, druga))
        self.assertEqual([z["podesavanja"] for z in biblioteka.spisak(self.koren)], [{"k": 1}])

    def test_unutar_sibling_refused(self):
        os.makedirs(self.koren + "_tajno")
        with self.assertRaises(ValueError):
            self.s._unutar(self.koren, "../lib_tajno")
        self.assertTrue(self.s._unutar(self.koren, "pod").endswith("pod"))
        self.assertEqual(self.s._unutar(self.koren, ""), os.path.abspath(self.koren))


if __name__ == "__main__":
    unittest.main()
