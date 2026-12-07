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


class CrtanjeTest(unittest.TestCase):
    def test_paper_size_background_and_image_place(self):
        crvena = Image.new("RGBA", (10, 10), (255, 0, 0, 255))
        dz = {"pozadina": "#0000FF", "elementi": [{"t": "slika", "sid": "a", "x": 105, "y": 50, "w": 20, "h": 20, "r": 0}]}
        p = solja.papir(dz, lambda s: crvena, dpi=25.4)          # 1 px = 1 mm
        self.assertEqual(p.size, (210, 100))
        self.assertEqual(p.getpixel((105, 50)), (255, 0, 0))
        self.assertEqual(p.getpixel((5, 5)), (0, 0, 255))
        self.assertEqual(p.getpixel((94, 50)), (0, 0, 255))     # 20 mm široka: 95..115

    def test_transparent_png_keeps_background(self):
        im = Image.new("RGBA", (10, 10), (0, 0, 0, 0))
        dz = {"pozadina": "#00FF00", "elementi": [{"t": "slika", "sid": "a", "x": 50, "y": 50, "w": 30, "h": 30}]}
        self.assertEqual(solja.papir(dz, lambda s: im, dpi=25.4).getpixel((50, 50)), (0, 255, 0))

    def test_rotation_clockwise_like_editor(self):
        traka = Image.new("RGBA", (40, 4), (0, 0, 0, 255))      # vodoravna crta
        dz = {"elementi": [{"t": "slika", "sid": "a", "x": 100, "y": 50, "w": 40, "h": 4, "r": 90}]}
        p = solja.papir(dz, lambda s: traka, dpi=25.4)
        self.assertEqual(p.getpixel((100, 65)), (0, 0, 0))      # posle 90° je uspravna
        self.assertEqual(p.getpixel((115, 50)), (255, 255, 255))

    def test_text_is_drawn(self):
        dz = {"elementi": [{"t": "tekst", "tekst": "ANA", "font": "Arial Black", "boja": "#FF0000", "vis": 30, "x": 105, "y": 50}]}
        p = solja.papir(dz, lambda s: None, dpi=50)
        crv = sum(1 for px in p.convert('RGB').tobytes()[0::3] if px > 200) - sum(1 for g in p.convert('RGB').tobytes()[1::3] if g > 200)
        self.assertGreater(crv, 100)

    def test_sheet_has_copies_and_cut_lines(self):
        crvena = Image.new("RGBA", (10, 10), (255, 0, 0, 255))
        dz = {"kom": 3, "elementi": [{"t": "slika", "sid": "a", "x": 105, "y": 50, "w": 10, "h": 10}]}
        lst = solja.list_a4(dz, lambda s: crvena, dpi=25.4)
        self.assertEqual(lst.size, (210, 297))
        for y in (50, 150, 250):
            self.assertEqual(lst.getpixel((105, y)), (255, 0, 0))
        self.assertEqual(lst.getpixel((5, 100)), (150, 150, 150))
        dz["kom"] = 1
        self.assertEqual(solja.list_a4(dz, lambda s: crvena, dpi=25.4).getpixel((105, 150)), (255, 255, 255))

    def test_bad_design_does_not_crash(self):
        d = solja.sredi({"kom": 9, "pozadina": "ne", "elementi": [{"t": "x"}, {"t": "slika"},
                         {"t": "tekst", "vis": "a", "font": "?"}]})
        self.assertEqual((d["kom"], d["pozadina"], len(d["elementi"])), (3, "#FFFFFF", 1))
        self.assertEqual(d["elementi"][0]["font"], "Georgia")


class RuteTest(unittest.TestCase):
    def setUp(self):
        self.s = fresh(); self.c = self.s.app.test_client()
        if os.path.exists(self.s.SOLJA_FAJL):
            os.remove(self.s.SOLJA_FAJL)

    def test_design_saved_pdf_and_library_roundtrip(self):
        sid = uvezi(self.c, providna=True)
        dz = {"pozadina": "#FFEEDD", "kom": 2,
              "elementi": [{"t": "slika", "sid": sid, "x": 105, "y": 50, "w": 40, "h": 40, "r": 10},
                           {"t": "tekst", "tekst": "Ana", "font": "Georgia", "boja": "#8A2E2E", "vis": 9, "x": 105, "y": 84}]}
        self.assertTrue(self.c.post("/api/solja", json={"dizajn": dz}, headers=S).get_json()["ok"])
        self.assertEqual(self.c.get("/api/solja", headers=S).get_json()["dizajn"]["kom"], 2)
        r = self.c.get(f"/api/solja/slika/{sid}?w=50", headers=S)
        self.assertEqual(Image.open(io.BytesIO(r.data)).mode, "RGBA")
        r = self.c.post("/api/solja/pdf", headers=S).get_json()
        self.assertTrue(r["ok"])
        import pymupdf
        st = pymupdf.open(os.path.join(self.s.IZLAZ, r["ime"]))[0]
        self.assertAlmostEqual(st.rect.width / 72 * 25.4, 210, delta=0.5)
        os.remove(os.path.join(self.s.IZLAZ, r["ime"]))
        # biblioteka
        f = self.c.post("/api/solja/sacuvaj", json={"naziv": "Ana rođendan"}, headers=S).get_json()["fascikla"]
        koren = self.c.get("/api/pregledaj", headers=S).get_json()
        self.assertTrue(any(x["solja"] for x in koren["fascikle"] if x["ime"] == f))
        self.c.post("/api/solja", json={"dizajn": {}}, headers=S)
        r = self.c.post("/api/solja/otvori", json={"put": f}, headers=S).get_json()
        self.assertTrue(r["ok"])
        el = r["dizajn"]["elementi"]
        self.assertEqual(len(el), 2)
        self.assertIn(el[0]["sid"], self.s.SLIKE)
        self.assertNotEqual(el[0]["sid"], sid)
        import shutil
        shutil.rmtree(os.path.join(koren["koren"], f))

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
