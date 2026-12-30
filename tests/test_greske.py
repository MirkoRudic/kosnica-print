"""PR3 (L4/L5): an unexpected error on a route goes to the log with traceback; the user gets a short Serbian message."""
import unittest
from unittest import mock

import dnevnik
from tests.helpers import H, fresh


class GreskeTest(unittest.TestCase):
    def setUp(self):
        self.s = fresh()
        self.c = self.s.app.test_client()
        self.redovi = []
        self.p = mock.patch.object(dnevnik.applog, "get")
        get = self.p.start()
        get.return_value.error.side_effect = lambda *a, **kw: self.redovi.append((a, kw))
        get.return_value.info.side_effect = lambda *a, **kw: None

    def tearDown(self):
        self.p.stop()

    def proveri(self, r, rec):
        self.assertEqual(r.status_code, 500, r.data[:200])
        j = r.get_json()
        self.assertIsNotNone(j, r.data[:200])
        poruka = j.get("poruka") or ""
        self.assertTrue(poruka)
        for los in ("Error", "Errno", "Traceback", "tajna-greska"):
            self.assertNotIn(los, poruka)
        self.assertTrue(any(kw.get("exc_info") for a, kw in self.redovi), self.redovi)
        self.assertTrue(any(rec in " ".join(map(str, a)) for a, kw in self.redovi), self.redovi)

    def test_unhandled_exception_logged_and_json(self):
        with mock.patch.object(self.s.biblioteka, "ucitaj", side_effect=KeyError("tajna-greska")):
            r = self.c.post("/api/biblioteka/otvori/Proba", headers=H)
        self.proveri(r, "/api/biblioteka/otvori/Proba")

    def test_print_error_text_not_shown(self):
        import sys
        import types
        lazni = types.SimpleNamespace(lista_stampaca=mock.Mock(return_value=[{"ime": "L18050"}]),
                                      podrazumevani=lambda: "L18050",
                                      tipovi_papira=mock.Mock(side_effect=OSError(5, "tajna-greska")))
        with mock.patch.dict(sys.modules, {"stampa_win": lazni}):
            r = self.c.get("/api/stampaci", headers=H)
        self.proveri(r, "/api/stampaci")

    def test_save_error_text_not_shown(self):
        import io
        from PIL import Image
        b = io.BytesIO(); Image.new("RGB", (60, 40), "blue").save(b, "JPEG"); b.seek(0)
        self.c.post("/api/uvoz", data={"fajl": (b, "plava.jpg")}, headers=H, content_type="multipart/form-data")
        sid = self.s.REDOSLED[0]
        with mock.patch.object(self.s.biblioteka, "sacuvaj", side_effect=OSError(28, "tajna-greska")):
            r = self.c.post("/api/biblioteka/sacuvaj", json={"id": sid, "projekat": "Klijent"}, headers=H)
        self.proveri(r, "/api/biblioteka/sacuvaj")


if __name__ == "__main__":
    unittest.main()
