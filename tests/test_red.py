"""The queue of photos (Nedavno) and their cropping survive a restart; leftover copies are removed (UI16, F1)."""
import io
import os
import unittest

from PIL import Image

from tests.helpers import H, fresh


class RedTest(unittest.TestCase):
    def test_restart_keeps_queue_and_cleans_orphans(self):
        s = fresh()
        c = s.app.test_client()
        b = io.BytesIO(); Image.new("RGB", (60, 40), "blue").save(b, "JPEG"); b.seek(0)
        r = c.post("/api/uvoz", data={"fajl": (b, "plava.jpg")}, headers=H, content_type="multipart/form-data")
        self.assertEqual(r.status_code, 200, r.data[:200])
        sid = s.REDOSLED[0]
        c.post(f"/api/podesi/{sid}", json={"zum": 1.7, "rotacija": 90}, headers=H)
        open(os.path.join(s.RADNA, "zaboravljena.jpg"), "wb").write(b"x")
        # restart: memory is gone
        s.SLIKE.clear(); s.REDOSLED.clear()
        s.ucitaj_red()
        self.assertEqual(s.REDOSLED, [sid])
        self.assertEqual(s.SLIKE[sid]["pod"]["zum"], 1.7)
        self.assertFalse(os.path.exists(os.path.join(s.RADNA, "zaboravljena.jpg")))
        self.assertTrue(os.path.exists(s.SLIKE[sid]["putanja"]))


if __name__ == "__main__":
    unittest.main()


class PresetiTekucaTest(unittest.TestCase):
    """Preset thumbnails show the selected photo, not the last imported one (C4)."""
    def test_thumbnail_of_selected(self):
        s = fresh(); c = s.app.test_client()
        for boja, ime in (("red", "crvena.jpg"), ("blue", "plava.jpg")):
            b = io.BytesIO(); Image.new("RGB", (80, 60), boja).save(b, "JPEG"); b.seek(0)
            c.post("/api/uvoz", data={"fajl": (b, ime)}, headers=H, content_type="multipart/form-data")
        crvena = s.REDOSLED[1]
        for url in (f"/api/preset_slika/original?sid={crvena}", f"/api/popuna_slika/boja?sid={crvena}"):
            r = c.get(url, headers=H)
            px = Image.open(io.BytesIO(r.data)).convert("RGB").resize((1, 1)).getpixel((0, 0))
            self.assertGreater(px[0], px[2], url)


class RedKvarTest(unittest.TestCase):
    def test_broken_red_deletes_nothing(self):
        s = fresh()
        put = os.path.join(s.RADNA, "x_foto.jpg"); open(put, "wb").write(b"x")
        open(s.RED_FAJL, "w").write('{"redosled": ["a7f0')
        s.ucitaj_red()
        self.assertTrue(os.path.exists(put))
        self.assertTrue(os.path.exists(s.RED_FAJL + ".pokvaren"))

    def test_parallel_saves_never_fail(self):
        s = fresh()
        import threading
        greske = []
        orig = s.dnevnik.greska
        s.dnevnik.greska = lambda *a, **k: greske.append(a)
        try:
            th = [threading.Thread(target=lambda: [s._sacuvaj_red() for _ in range(40)]) for _ in range(8)]
            [t.start() for t in th]; [t.join() for t in th]
        finally:
            s.dnevnik.greska = orig
        self.assertEqual(greske, [])


class PresetiPrazanStoTest(unittest.TestCase):
    """Empty desk (no ?sid=): preset thumbnails show the built-in sample, not a photo from memory (Mirko, 10.12.2026)."""
    def test_empty_desk_uses_sample(self):
        s = fresh(); c = s.app.test_client()
        b = io.BytesIO(); Image.new("RGB", (80, 60), "red").save(b, "JPEG"); b.seek(0)
        c.post("/api/uvoz", data={"fajl": (b, "crvena.jpg")}, headers=H, content_type="multipart/form-data")
        for url in ("/api/preset_slika/original", "/api/preset_slika/original?sid="):
            im = Image.open(io.BytesIO(c.get(url, headers=H).data)).convert("RGB")
            r, g, bb = im.resize((1, 1)).getpixel((0, 0))
            self.assertFalse(r > 150 and g < 80 and bb < 80, url + ": prikazana je slika iz pamćenja, ne uzorak")
