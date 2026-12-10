"""Library star (favorite folders per app part), new folder on disk, pripreme moved into subfolders (1.24.0)."""
import json
import os
import unittest

import biblioteka
from tests.helpers import D, H, fresh


class OmiljeneTest(unittest.TestCase):
    def setUp(self):
        self.s = fresh(); self.c = self.s.app.test_client()
        self.kor = str(D / "finali"); os.makedirs(os.path.join(self.kor, "Klijent A", "Venčanja"))
        d = self.s.profili.ucitaj(); self.s.profili.app_iz(d)["biblioteka"] = self.kor; self.s.profili.sacuvaj(d)

    def test_star_adds_favorite_and_browses_it(self):
        r = self.c.post("/api/biblioteka/omiljena", json={"put": "Klijent A/Venčanja", "dodaj": True}, headers=H)
        self.assertTrue(r.json["ok"])
        om = self.c.get("/api/biblioteka/omiljene", headers=H).json["omiljene"]
        self.assertEqual([x["ime"] for x in om], ["Venčanja"])
        os.makedirs(os.path.join(self.kor, "Klijent A", "Venčanja", "Mladenci"))
        p = self.c.get("/api/pregledaj?put=" + om[0]["put"], headers=H).json
        self.assertEqual([f["ime"] for f in p["fascikle"]], ["Mladenci"])
        p = self.c.get("/api/pregledaj?put=Klijent A", headers=H).json
        self.assertTrue(p["fascikle"][0]["omiljena"])
        # other part of the app has its own favorites
        self.assertEqual(self.c.get("/api/biblioteka/omiljene", headers={**H, "X-Modul": "solja"}).json["omiljene"], [])
        self.c.post("/api/biblioteka/omiljena", json={"put": om[0]["put"], "dodaj": False}, headers=H)
        self.assertEqual(self.c.get("/api/biblioteka/omiljene", headers=H).json["omiljene"], [])
        self.assertTrue(os.path.isdir(os.path.join(self.kor, "Klijent A", "Venčanja")))   # disk untouched

    def test_new_folder_on_disk_no_escape_no_overwrite(self):
        r = self.c.post("/api/biblioteka/nova_fascikla", json={"put": "Klijent A", "ime": "Krštenja"}, headers=H)
        self.assertTrue(r.json["ok"]); self.assertTrue(os.path.isdir(os.path.join(self.kor, "Klijent A", "Krštenja")))
        r = self.c.post("/api/biblioteka/nova_fascikla", json={"put": "Klijent A", "ime": "Krštenja"}, headers=H)
        self.assertEqual(r.status_code, 409)
        r = self.c.post("/api/biblioteka/nova_fascikla", json={"put": "../..", "ime": "x"}, headers=H)
        self.assertEqual(r.status_code, 400)
        r = self.c.post("/api/biblioteka/nova_fascikla", json={"put": "", "ime": "../van"}, headers=H)
        self.assertFalse(os.path.exists(os.path.join(os.path.dirname(self.kor), "van")))

    def test_priprema_moved_to_subfolder_is_found_for_overwrite(self):
        put = os.path.join(self.kor, "Klijent A", "Mladen i Ana"); os.makedirs(put)
        json.dump({"ime": "Mladen i Ana"}, open(os.path.join(put, "solja.json"), "w"))
        self.assertEqual(biblioteka._postojeca(self.kor, "Mladen i Ana"), put)
        os.makedirs(os.path.join(self.kor, "Mladen i Ana"))
        self.assertEqual(biblioteka._postojeca(self.kor, "Mladen i Ana"), os.path.join(self.kor, "Mladen i Ana"))


if __name__ == "__main__":
    unittest.main()
