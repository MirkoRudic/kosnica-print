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
