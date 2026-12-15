"""Probni otisak: raspored komada na A4 i pregled u svim delovima app (1.23.0)."""
import io
import unittest

from PIL import Image

from tests.helpers import H, fresh
import probni


class RasporedTest(unittest.TestCase):
    def test_jedan_i_ceo_list(self):
        R = probni.raspored(95, 74, False)
        self.assertEqual(len(R["mesta"]), 1)
        x, y, w, h = R["mesta"][0]
        self.assertAlmostEqual(x + w / 2, 105, 3); self.assertAlmostEqual(y + h / 2, 148.5, 3)
        self.assertEqual(len(probni.raspored(95, 74, True)["mesta"]), 6)         # 2 × 3 (okrenuto 3 × 2 isto)
        self.assertGreaterEqual(len(probni.raspored(85, 55, True)["mesta"]), 8)   # vizitke
        R = probni.raspored(210, 100, True)                                         # šolja: cela širina lista, 3 kom kao tabak Šolje
        self.assertFalse(R["umanjen"]); self.assertEqual(len(R["mesta"]), 3)
        self.assertEqual([m[1] for m in R["mesta"]], [0, 100, 200])

    def test_vece_od_a4_samo_umanjeno(self):
        R = probni.raspored(297, 420, True)                     # A3
        self.assertTrue(R["vece"]); self.assertFalse(R["umanjen"])
        R = probni.raspored(420, 297, True, umanji=True)        # položen A3: okrene se i umanji na A4
        self.assertTrue(R["umanjen"] and R["okrenut"])
        x, y, w, h = R["mesta"][0]
        self.assertLessEqual(w, 210.01); self.assertLessEqual(h, 297.01)
        self.assertFalse(probni.raspored(210, 297, False).get("vece"))   # A4 letak (bez napusta) staje 1 : 1


class PregledTest(unittest.TestCase):
    def test_pregled_svaki_deo(self):
        s = fresh(); c = s.app.test_client()
        b = io.BytesIO(); Image.new("RGB", (300, 200), "red").save(b, "JPEG"); b.seek(0)
        sid = c.post("/api/uvoz", data={"fajl": (b, "a.jpg")}, headers=H,
                     content_type="multipart/form-data").get_json()["dodate"][0]["id"]
        r = c.get("/api/probni/pregled?popuni=1&sid=" + sid, headers=H)
        self.assertEqual(r.status_code, 200); self.assertGreater(int(r.headers["X-Komada"]), 1)
        for m in ("prelom", "solja"):
            r = c.get("/api/probni/pregled?popuni=0", headers=dict(H, **{"X-Modul": m}))
            self.assertEqual(r.status_code, 200, m); self.assertEqual(r.headers["X-Komada"], "1")
        self.assertEqual(c.get("/api/probni/pregled?sid=nema", headers=H).status_code, 400)


class PoledjinaTest(unittest.TestCase):
    """Probni otisak poleđine (1.30.3): mesto ogledano levo-desno, okrenut komad još 180°, „naopako“ ceo list 180°."""
    def test_mirror(self):
        from PIL import Image
        import probni
        sl = Image.new("RGB", (20, 10), "white"); sl.putpixel((0, 0), (255, 0, 0))
        st = [(sl, [10.0, 20.0, 50.0, 30.0])]
        (s1, m1), = probni.poledjina(st, {"okrenut": False})
        self.assertEqual(m1, [150.0, 20.0, 50.0, 30.0]); self.assertEqual(s1.getpixel((0, 0)), (255, 0, 0))
        (s2, m2), = probni.poledjina(st, {"okrenut": True})
        self.assertEqual(s2.getpixel((19, 9)), (255, 0, 0))
        (s3, m3), = probni.poledjina(st, {"okrenut": False}, naopako=True)
        self.assertEqual(m3, [10.0, 247.0, 50.0, 30.0])


class PrinterMarkeTest(unittest.TestCase):
    """1.39.0: linije za sečenje u Printeru (više slika) — svaka ivica mesta, preko celog lista."""

    def test_linije(self):
        import printer
        l = printer.linije_reza([[10, 10, 100, 150], [114, 10, 100, 150]], 297, 210)
        self.assertEqual(sorted({x0 for x0, y0, x1, y1 in l if x0 == x1}), [10, 110, 114, 214])
        self.assertEqual(sorted({y0 for x0, y0, x1, y1 in l if y0 == y1}), [10, 160])
        self.assertTrue(all(y1 == 210 for x0, y0, x1, y1 in l if x0 == x1))
        self.assertTrue(printer.sredi({})["marke"])
        self.assertFalse(printer.sredi({"marke": 0})["marke"])
