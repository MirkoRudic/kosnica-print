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

    def test_veci_od_lista_se_umanji(self):
        R = probni.raspored(400, 300, True)
        self.assertTrue(R["umanjen"]); self.assertEqual(len(R["mesta"]), 1)
        x, y, w, h = R["mesta"][0]
        self.assertLessEqual(x + w, 210); self.assertLessEqual(y + h, 297)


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
