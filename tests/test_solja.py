"""Modul Šolja: papir 210 x 100 mm, A4 sa 1-3 šolje, providnost, rotacija, biblioteka (SPEC §6)."""
import io
import os
import unittest

from PIL import Image

from tests.helpers import H, fresh
import solja

S = dict(H, **{"X-Modul": "solja"})


def uvezi(c, boja=(255, 0, 0, 255), vel=(100, 100), ime="x.png", providna=False):
    im = Image.new("RGBA", vel, (0, 0, 0, 0) if providna else boja)
    if providna:
        im.paste(Image.new("RGBA", (vel[0] // 2, vel[1] // 2), boja), (vel[0] // 4, vel[1] // 4))
    b = io.BytesIO(); im.save(b, "PNG"); b.seek(0)
    return c.post("/api/uvoz", data={"fajl": (b, ime)}, headers=S,
                  content_type="multipart/form-data").get_json()["dodate"][0]["id"]


def dok(objekti, pozadina="#FFFFFF", kom=1, linije=True):
    return solja.sredi({"strane": {"lice": {"scena": {"pozadina": pozadina, "objekti": objekti}}},
                        "sol": {"kom": kom, "linije": linije}})


def slika(x, y, w, h, ugao=0, sid="a", **k):
    """Slika iz editora: centar u mm, lokalno w x h, razmera 1 mm po jedinici."""
    return dict({"t": "slika", "sid": sid, "cx": x, "cy": y, "sx": 1, "sy": 1, "w": w, "h": h, "ugao": ugao}, **k)


def blizu(px, boja, tol=3):
    return all(abs(a - b) <= tol for a, b in zip(px, boja))


class CrtanjeTest(unittest.TestCase):
    def test_paper_size_background_and_image_place(self):
        crvena = Image.new("RGBA", (10, 10), (255, 0, 0, 255))
        p = solja.papir(dok([slika(105, 50, 20, 20)], "#0000FF"), lambda s: crvena, dpi=25.4)   # 1 px = 1 mm
        self.assertEqual(p.size, (210, 100))
        self.assertTrue(blizu(p.getpixel((105, 50)), (255, 0, 0)))
        self.assertTrue(blizu(p.getpixel((5, 5)), (0, 0, 255)))
        self.assertTrue(blizu(p.getpixel((93, 50)), (0, 0, 255)))     # 20 mm široka: 95..115

    def test_transparent_png_keeps_background(self):
        im = Image.new("RGBA", (10, 10), (0, 0, 0, 0))
        p = solja.papir(dok([slika(50, 50, 30, 30)], "#00FF00"), lambda s: im, dpi=25.4)
        self.assertTrue(blizu(p.getpixel((50, 50)), (0, 255, 0)))

    def test_rotation_clockwise_like_editor(self):
        traka = Image.new("RGBA", (40, 4), (0, 0, 0, 255))      # vodoravna crta
        p = solja.papir(dok([slika(100, 50, 40, 4, 90)]), lambda s: traka, dpi=25.4)
        self.assertTrue(blizu(p.getpixel((100, 65)), (0, 0, 0)))      # posle 90° je uspravna
        self.assertTrue(blizu(p.getpixel((115, 50)), (255, 255, 255)))

    def test_sheet_has_copies_and_cut_lines(self):
        crvena = Image.new("RGBA", (10, 10), (255, 0, 0, 255))
        d = dok([slika(105, 50, 10, 10)], kom=3)
        lst = solja.list_a4(d, lambda s: crvena, dpi=25.4)
        self.assertEqual(lst.size, (210, 297))
        for y in (50, 150, 250):
            self.assertTrue(blizu(lst.getpixel((105, y)), (255, 0, 0)))
        fino = solja.list_a4(d, lambda s: crvena, dpi=254)          # 10 px = 1 mm
        self.assertLess(min(fino.getpixel((50, y))[0] for y in range(996, 1004)), 200)   # siva linija za sečenje
        d["sol"]["kom"] = 1
        self.assertTrue(blizu(solja.list_a4(d, lambda s: crvena, dpi=25.4).getpixel((105, 150)), (255, 255, 255)))

    def test_bad_document_does_not_crash(self):
        d = solja.sredi({"sol": {"kom": 9}, "format": {"w": 1, "h": 1}, "napust": 5})
        self.assertEqual((d["sol"]["kom"], d["format"]["w"], d["format"]["h"], d["napust"]), (3, 210, 100, 0))

    def test_old_design_kept_for_editor(self):
        d = solja.sredi({"pozadina": "#FFEEDD", "kom": 2, "elementi": [{"t": "tekst", "tekst": "Ana"}, 5]})
        self.assertEqual(d["sol"]["kom"], 2)
        self.assertEqual(d["strane"]["lice"]["scena"]["pozadina"], "#FFEEDD")
        self.assertEqual(d["stari"], [{"t": "tekst", "tekst": "Ana"}])


class RuteTest(unittest.TestCase):
    def setUp(self):
        self.s = fresh(); self.c = self.s.app.test_client()
        if os.path.exists(self.s.SOLJA_FAJL):
            os.remove(self.s.SOLJA_FAJL)

    def test_design_saved_pdf_and_library_roundtrip(self):
        sid = uvezi(self.c, providna=True)
        d = dok([slika(105, 50, 40, 40, 10, sid=sid)], "#FFEEDD", kom=2)
        d["strane"]["lice"]["fabric"] = {"objects": [{"type": "image", "sid": sid}]}
        self.assertTrue(self.c.post("/api/solja", json={"dok": d}, headers=S).get_json()["ok"])
        self.assertEqual(self.c.get("/api/solja", headers=S).get_json()["dok"]["sol"]["kom"], 2)
        r = self.c.get(f"/api/solja/slika/{sid}?w=50", headers=S)
        self.assertEqual(Image.open(io.BytesIO(r.data)).mode, "RGBA")
        r = self.c.post("/api/solja/pdf", headers=S).get_json()
        self.assertTrue(r["ok"])
        import pymupdf
        with pymupdf.open(os.path.join(self.s.IZLAZ, r["ime"])) as doc:   # zatvoren pre brisanja (Windows)
            self.assertAlmostEqual(doc[0].rect.width / 72 * 25.4, 210, delta=0.5)
        os.remove(os.path.join(self.s.IZLAZ, r["ime"]))
        # biblioteka
        f = self.c.post("/api/solja/sacuvaj", json={"naziv": "Ana rođendan", "projekat": "Klijent"}, headers=S).get_json()["fascikla"]
        koren = self.c.get("/api/pregledaj?put=Klijent", headers=S).get_json()
        self.assertTrue(any(x["solja"] for x in koren["fascikle"] if x["ime"] == f))
        self.c.post("/api/solja", json={"dok": {}}, headers=S)
        r = self.c.post("/api/solja/otvori", json={"put": "Klijent/" + f}, headers=S).get_json()
        self.assertTrue(r["ok"])
        el = r["dok"]["strane"]["lice"]["scena"]["objekti"]
        self.assertEqual(len(el), 1)
        self.assertIn(el[0]["sid"], self.s.SLIKE)
        self.assertEqual(el[0]["sid"], sid)   # ista slika je već u Nedavno: bez duplikata (1.9.1)
        self.assertEqual(r["dok"]["strane"]["lice"]["fabric"]["objects"][0]["sid"], el[0]["sid"])
        # iz korpe (1.31.0): snimak dokumenta ide u biblioteku, tekući dokument se ne dira
        snimak = r["dok"]
        self.c.post("/api/solja", json={"dok": {}}, headers=S)
        f2 = self.c.post("/api/solja/sacuvaj", json={"naziv": "Iz korpe", "projekat": "Klijent", "dok": snimak},
                         headers=S).get_json()["fascikla"]
        r2 = self.c.post("/api/solja/otvori", json={"put": "Klijent/" + f2}, headers=S).get_json()
        self.assertEqual(len(r2["dok"]["strane"]["lice"]["scena"]["objekti"]), 1)
        import shutil
        shutil.rmtree(os.path.join(koren["koren"], "Klijent"))

    def test_solja_queue_is_separate(self):
        uvezi(self.c)
        self.assertEqual(len(self.c.get("/api/podaci", headers=H).get_json()["slike"]), 0)
        self.assertEqual(len(self.c.get("/api/podaci", headers=S).get_json()["slike"]), 1)

    def test_sublimation_printer_is_off_limits_for_ramic(self):
        d = {"solja": {"stampac": "EPSON L8050 Series"}}
        self.assertTrue(self.s._je_solja_stampac(d, "EPSON L8050 Series"))
        self.assertFalse(self.s._je_solja_stampac(d, "EPSON L18050 Series"))
        self.assertTrue(self.s._je_solja_stampac({}, "EPSON L8050 Series"))
        self.assertFalse(self.s._je_solja_stampac({}, "EPSON L18050 Series"))   # Ramićev štampač
        self.assertFalse(self.s._je_solja_stampac({}, "EPSON L18050"))


if __name__ == "__main__":
    unittest.main()


class KorekcijaSiveTest(unittest.TestCase):
    def test_siva_dobije_plavu_boja_ne(self):
        from PIL import Image
        import solja
        im = Image.new("RGB", (4, 1))
        im.putdata([(128, 128, 128), (217, 217, 217), (230, 30, 30), (255, 255, 255)])
        o = list(solja.korekcija_sive(im).getdata())
        self.assertGreater(o[0][2] - 128, 50)          # 50 % siva: oko +58 plave
        self.assertGreater(o[1][2] - 217, 25)          # 15 %: oko +32
        self.assertEqual(o[2], (230, 30, 30))          # zasićena crvena ostaje
        self.assertEqual(o[3], (255, 255, 255))        # belo ostaje belo


class SoljaTabakZajednickiTest(unittest.TestCase):
    """1.41.0: broj šolja po tabaku važi i za korpu, bez obzira na `sol` u stavkama."""

    def test_korpa_po_tri(self):
        s = fresh(); c = s.app.test_client(); h = {**H, "X-Modul": "solja"}
        dok = c.get("/api/solja", headers=h).json["dok"]
        c.post("/api/korpa", json={"stavke": [{"id": "a%d" % i, "kom": 1, "naziv": "x", "dok": dok} for i in range(14)]}, headers=h)
        self.assertEqual(c.post("/api/solja/plan", json={"izvor": "korpa"}, headers=h).json["tabaka"], 14)
        c.post("/api/solja/tabak", json={"kom": 3}, headers=h)
        r = c.post("/api/solja/plan", json={"izvor": "korpa"}, headers=h).json
        self.assertEqual((r["tabaka"], r["po_tabaku"]), (5, 3))
        self.assertEqual(c.get("/api/solja", headers=h).json["tabak"]["kom"], 3)
