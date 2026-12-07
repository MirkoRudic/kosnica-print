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


class PripremaIzBibliotekeTest(unittest.TestCase):
    """pregled.jpg in a saved preparation is not offered and never gets the settings applied twice (C2)."""
    def test_pregled_not_listed_and_opens_source(self):
        s = fresh()
        koren = str(D / "lib2"); os.makedirs(koren)
        img = str(D / "b.jpg")
        from PIL import Image
        Image.new("RGB", (300, 200), "green").save(img)
        biblioteka.sacuvaj(koren, "Moja", img, {"rotacija": 90}, {}, pregled=Image.new("RGB", (30, 20)))
        c = s.app.test_client()
        c.post("/api/app", json={"biblioteka": koren}, headers=H)
        imena = [x["ime"] for x in c.get("/api/pregledaj?put=Moja", headers=H).get_json()["slike"]]
        self.assertNotIn("pregled.jpg", imena)
        r = c.post("/api/otvori_iz_biblioteke", json={"put": "Moja/pregled.jpg"}, headers=H).get_json()
        sl = s.SLIKE[r["slika"]["id"]]
        self.assertTrue(os.path.basename(sl["putanja"]).startswith("izvor."))
        self.assertEqual(sl["ime"], "Moja")


class UvozFasciklaTest(unittest.TestCase):
    """Plus u Biblioteci: slike iz fascikle se kopiraju u biblioteku, original ostaje."""
    def test_copies_images_keeps_tree_and_renames(self):
        import tempfile
        from PIL import Image
        s = fresh()
        with tempfile.TemporaryDirectory() as t:
            izv = os.path.join(t, "Rođendan"); os.makedirs(os.path.join(izv, "drugi dan"))
            Image.new("RGB", (20, 20)).save(os.path.join(izv, "a.jpg"))
            Image.new("RGB", (20, 20)).save(os.path.join(izv, "drugi dan", "b.png"))
            open(os.path.join(izv, "beleska.txt"), "w").write("x")
            bib = os.path.join(t, "bib"); os.makedirs(bib)
            r = s.uvezi_fasciklu_u(izv, bib)
            self.assertEqual((r["ime"], r["slika"]), ("Rođendan", 2))
            self.assertTrue(os.path.isfile(os.path.join(bib, "Rođendan", "drugi dan", "b.png")))
            self.assertFalse(os.path.exists(os.path.join(bib, "Rođendan", "beleska.txt")))
            self.assertTrue(os.path.isfile(os.path.join(izv, "a.jpg")))
            self.assertEqual(s.uvezi_fasciklu_u(izv, bib)["ime"], "Rođendan (2)")
            with self.assertRaises(ValueError):
                s.uvezi_fasciklu_u(bib, os.path.join(bib, "Rođendan"))
