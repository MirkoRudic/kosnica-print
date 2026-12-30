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
        # 1.36.3: the same favorites in every part of the app
        self.assertEqual([x["ime"] for x in self.c.get("/api/biblioteka/omiljene", headers={**H, "X-Modul": "solja"}).json["omiljene"]], ["Venčanja"])
        self.c.post("/api/biblioteka/omiljena", json={"put": om[0]["put"], "dodaj": False}, headers=H)
        self.assertEqual(self.c.get("/api/biblioteka/omiljene", headers=H).json["omiljene"], [])
        self.assertTrue(os.path.isdir(os.path.join(self.kor, "Klijent A", "Venčanja")))   # disk untouched

    def test_shared_favorites_start_from_solja(self):
        import profili
        d = profili.ucitaj(); a = profili.app_iz(d)
        sol = os.path.join(self.kor, "S"); ram = os.path.join(self.kor, "R"); os.makedirs(sol); os.makedirs(ram)
        a["omiljene"] = {"solja": [sol], "ramic": [ram, sol]}; profili.sacuvaj(d)
        for m in ("ramic", "printer", "prelom", "solja"):
            om = self.c.get("/api/biblioteka/omiljene", headers={**H, "X-Modul": m}).json["omiljene"]
            self.assertEqual([x["pun"] for x in om], [sol, ram])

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


class PremestiTest(unittest.TestCase):
    def setUp(self):
        self.s = fresh(); self.c = self.s.app.test_client()
        self.kor = str(D / "finali"); os.makedirs(os.path.join(self.kor, "Klijent A"))
        os.makedirs(os.path.join(self.kor, "Mladen i Ana")); open(os.path.join(self.kor, "Mladen i Ana", "solja.json"), "w").write("{}")
        d = self.s.profili.ucitaj(); self.s.profili.app_iz(d)["biblioteka"] = self.kor; self.s.profili.sacuvaj(d)

    def test_move_on_disk_keeps_favorites_and_refuses_bad_moves(self):
        self.c.post("/api/biblioteka/omiljena", json={"put": "Mladen i Ana", "dodaj": True}, headers=H)
        r = self.c.post("/api/biblioteka/premesti", json={"od": "Mladen i Ana", "u": "Klijent A"}, headers=H)
        self.assertTrue(r.json["ok"], r.json)
        self.assertTrue(os.path.isfile(os.path.join(self.kor, "Klijent A", "Mladen i Ana", "solja.json")))
        self.assertFalse(os.path.exists(os.path.join(self.kor, "Mladen i Ana")))
        om = self.c.get("/api/biblioteka/omiljene", headers=H).json["omiljene"]
        self.assertTrue(om[0]["postoji"])
        self.assertEqual(self.c.post("/api/biblioteka/premesti", json={"od": "Klijent A", "u": "Klijent A/Mladen i Ana"},
                                     headers=H).status_code, 400)          # into itself
        os.makedirs(os.path.join(self.kor, "Mladen i Ana"))
        self.assertEqual(self.c.post("/api/biblioteka/premesti", json={"od": "Mladen i Ana", "u": "Klijent A"},
                                     headers=H).status_code, 409)          # no overwrite
        self.assertEqual(self.c.post("/api/biblioteka/premesti", json={"od": "", "u": "Klijent A"}, headers=H).status_code, 400)


class PreimenujTest(unittest.TestCase):
    def test_rename_only_in_finali_keeps_extension_and_name_in_json(self):
        s = fresh(); c = s.app.test_client()
        kor = str(D / "finali"); os.makedirs(os.path.join(kor, "Klijent", "Šolja 1"))
        open(os.path.join(kor, "Klijent", "Šolja 1", "solja.json"), "w", encoding="utf-8").write('{"ime": "Šolja 1"}')
        open(os.path.join(kor, "Klijent", "foto.jpg"), "wb").write(b"x")
        d = s.profili.ucitaj(); s.profili.app_iz(d)["biblioteka"] = kor; s.profili.sacuvaj(d)
        self.assertTrue(c.post("/api/biblioteka/preimenuj", json={"put": "Klijent/Šolja 1", "ime": "Ana šolja"}, headers=H).json["ok"])
        self.assertEqual(json.load(open(os.path.join(kor, "Klijent", "Ana šolja", "solja.json"), encoding="utf-8"))["ime"], "Ana šolja")
        self.assertEqual(c.post("/api/biblioteka/preimenuj", json={"put": "Klijent/foto.jpg", "ime": "venčanje"}, headers=H).json["ime"], "venčanje.jpg")
        self.assertEqual(c.post("/api/biblioteka/preimenuj", json={"put": "@desktop", "ime": "x"}, headers=H).status_code, 400)
        self.assertEqual(c.post("/api/biblioteka/preimenuj", json={"put": "", "ime": "x"}, headers=H).status_code, 400)
        self.assertEqual(c.post("/api/biblioteka/preimenuj", json={"put": "@abs:", "ime": "x"}, headers=H).status_code, 400)
        self.assertFalse(hasattr(s, "biblioteka_obrisi_stavku"))                 # brisanja u app nema (Mirko, 10.12.2026)


class RacunarTest(unittest.TestCase):
    """1.25.0: ceo računar ispod crte (@abs:), „+“ dodaje u omiljene (ne kopira), Desktop prečice do fascikli."""
    def test_abs_paths_drives_and_projects(self):
        s = fresh(); c = s.app.test_client()
        kor = str(D / "finali"); os.makedirs(os.path.join(kor, "Mladen i Ana")); os.makedirs(os.path.join(kor, "Stara priprema"))
        open(os.path.join(kor, "Stara priprema", "solja.json"), "w", encoding="utf-8").write("{}")
        d = s.profili.ucitaj(); s.profili.app_iz(d)["biblioteka"] = kor; s.profili.sacuvaj(d)
        drugde = str(D / "Google Drive" / "Deca Crteži"); os.makedirs(drugde)
        self.assertTrue(c.get("/api/biblioteka/diskovi", headers=H).json["diskovi"])
        p = c.get("/api/pregledaj?put=@abs:" + str(D / "Google Drive"), headers=H).json
        self.assertEqual([f["ime"] for f in p["fascikle"]], ["Deca Crteži"])
        self.assertTrue(c.post("/api/biblioteka/omiljena", json={"put": p["fascikle"][0]["put"], "dodaj": True}, headers=H).json["ok"])
        om = c.get("/api/biblioteka/omiljene", headers=H).json["omiljene"]
        self.assertEqual(om[0]["pun"], drugde)
        self.assertEqual(os.listdir(kor).count("Deca Crteži"), 0)                    # ništa se ne kopira u finale
        self.assertEqual(c.get("/api/biblioteka/projekti", headers=H).json["projekti"], ["Mladen i Ana"])
        self.assertEqual(c.post("/api/biblioteka/premesti", json={"od": "@abs:", "u": "Mladen i Ana"}, headers=H).status_code, 400)

    def test_desktop_shortcut_to_folder_is_a_folder(self):
        s = fresh(); c = s.app.test_client()
        desk = D / "desk"; desk.mkdir(); (desk / "Radni sto.lnk").write_bytes(b"x")
        cilj = D / "drive" / "Radni sto"; cilj.mkdir(parents=True)
        stari = (s._desktop, s._lnk_cilj)
        s._desktop, s._lnk_cilj = (lambda: str(desk)), (lambda p: str(cilj))
        try:
            f = c.get("/api/pregledaj?put=@desktop", headers=H).json["fascikle"]
        finally:
            s._desktop, s._lnk_cilj = stari
        self.assertEqual([(x["ime"], x["put"]) for x in f], [("Radni sto", "@abs:" + str(cilj).replace("\\", "/"))])


class SamoFinaliTest(unittest.TestCase):
    """Disk se menja samo u fascikli sa finalima; Desktop i ostatak računara se samo gledaju (Mirko, 10.12.2026)."""
    def test_outside_finali_nothing_changes_on_disk(self):
        s = fresh(); c = s.app.test_client()
        kor = str(D / "finali"); os.makedirs(os.path.join(kor, "Klijent"))
        van = D / "drugde"; (van / "Stvar").mkdir(parents=True)
        d = s.profili.ucitaj(); s.profili.app_iz(d)["biblioteka"] = kor; s.profili.sacuvaj(d)
        a = "@abs:" + str(van).replace("\\\\", "/")
        self.assertEqual(c.post("/api/biblioteka/nova_fascikla", json={"put": a, "ime": "X"}, headers=H).status_code, 400)
        self.assertEqual(c.post("/api/biblioteka/premesti", json={"od": a + "/Stvar", "u": "Klijent"}, headers=H).status_code, 400)
        self.assertEqual(c.post("/api/biblioteka/premesti", json={"od": "Klijent", "u": a}, headers=H).status_code, 400)
        self.assertEqual(c.post("/api/biblioteka/preimenuj", json={"put": a + "/Stvar", "ime": "Y"}, headers=H).status_code, 400)
        self.assertEqual(sorted(os.listdir(van)), ["Stvar"]); self.assertEqual(os.listdir(kor), ["Klijent"])
        self.assertTrue(c.post("/api/biblioteka/nova_fascikla", json={"put": "", "ime": "Novi"}, headers=H).json["ok"])


class OmiljenoSlikeTest(unittest.TestCase):
    """1.37.0: zvezdica na slici kopira je u fasciklu Omiljeno; tamo se prave fascikle i premešta."""

    def setUp(self):
        self.s = fresh(); self.c = self.s.app.test_client()
        self.kor = str(D / "finali"); os.makedirs(self.kor, exist_ok=True)
        d = self.s.profili.ucitaj(); self.s.profili.app_iz(d)["biblioteka"] = self.kor; self.s.profili.sacuvaj(d)

    def test_star_copies_once_and_groups(self):
        from PIL import Image
        profili = self.s.profili
        os.makedirs(os.path.join(self.kor, "Crteži"))
        Image.new("RGB", (20, 20), "red").save(os.path.join(self.kor, "Crteži", "mačka.png"))
        sl = self.c.get("/api/pregledaj?put=Crteži", headers=H).json["slike"]
        self.assertIs(sl[0]["omiljena"], False)
        self.assertTrue(self.c.post("/api/biblioteka/omiljena_slika", json={"put": "Crteži/mačka.png"}, headers=H).json["ok"])
        self.assertTrue(self.c.post("/api/biblioteka/omiljena_slika", json={"put": "Crteži/mačka.png"}, headers=H).json["vec"])
        om = profili.app_iz(profili.ucitaj())["omiljeno"]
        self.assertEqual(os.listdir(om), ["mačka.png"])
        self.assertTrue(os.path.isfile(os.path.join(self.kor, "Crteži", "mačka.png")))     # original ostaje
        self.assertIs(self.c.get("/api/pregledaj?put=Crteži", headers=H).json["slike"][0]["omiljena"], True)
        # u Omiljenom: nova fascikla i premeštanje rade, zvezdice nema
        self.assertTrue(self.c.post("/api/biblioteka/nova_fascikla", json={"put": "@omiljeno", "ime": "Mace"}, headers=H).json["ok"])
        self.assertTrue(self.c.post("/api/biblioteka/premesti", json={"od": "@omiljeno/mačka.png", "u": "@omiljeno/Mace"}, headers=H).json["ok"])
        p = self.c.get("/api/pregledaj?put=@omiljeno/Mace", headers=H).json
        self.assertIsNone(p["slike"][0]["omiljena"])
        # iz Omiljenog se ne premešta u finale
        r = self.c.post("/api/biblioteka/premesti", json={"od": "@omiljeno/Mace", "u": ""}, headers=H).json
        self.assertFalse(r["ok"])
