"""profili.json: atomic write, no lost updates between threads, broken file does not stop the app (F2, F8)."""
import json
import threading
import unittest

from tests.helpers import H, fresh
import profili

RAM = {"prozor_s": 69.1, "prozor_v": 47.7, "rez_s": 73.1, "rez_v": 51.7}


class ProfiliTest(unittest.TestCase):
    def setUp(self):
        self.s = fresh()
        self.c = self.s.app.test_client()

    def test_parallel_new_frames_all_kept(self):
        n0 = len(profili.ucitaj()["ramovi"])
        th = [threading.Thread(target=lambda i=i: self.c.post("/api/ram", json={**RAM, "naziv": f"r{i}"}, headers=H))
              for i in range(8)]
        [t.start() for t in th]; [t.join() for t in th]
        self.assertEqual(len(profili.ucitaj()["ramovi"]), n0 + 8)

    def test_reads_during_writes_never_fail(self):
        d = profili.ucitaj(); errs = []
        def w():
            for _ in range(150): profili.sacuvaj(d)
        def r():
            for _ in range(150):
                try: profili.ucitaj()
                except Exception as e: errs.append(e)
        th = [threading.Thread(target=f) for f in (w, w, r, r, r)]
        [t.start() for t in th]; [t.join() for t in th]
        self.assertEqual(errs, [])

    def test_broken_file_falls_back(self):
        profili.sacuvaj(profili.ucitaj())
        profili.sacuvaj(profili.ucitaj())  # second save leaves a backup of the first
        with open(profili.FAJL, "w", encoding="utf-8") as f:
            f.write('{"ramovi": [')
        d = profili.ucitaj()
        self.assertIn("ramovi", d)
        self.assertTrue(d["ramovi"])

    def test_bad_settings_refused(self):
        r = self.c.post("/api/podaci", data=json.dumps({"ramovi": "x"}), headers=H)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.c.get("/api/podaci", headers=H).status_code, 200)

    def test_frame_bigger_than_sheet_refused(self):
        r = self.c.post("/api/ram", json={"prozor_s": 200, "prozor_v": 200, "rez_s": 210, "rez_v": 210}, headers=H)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.c.get("/api/tabak_pregled", headers=H).status_code, 200)


if __name__ == "__main__":
    unittest.main()
