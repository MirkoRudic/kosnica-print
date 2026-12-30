"""F8: prekinuto čuvanje dokumenta (Prelom, Šolja) i lista Printera ne dira prethodno sačuvane slike i zapis."""
import io
import os
import unittest
from unittest import mock

from PIL import Image

import biblioteka
from tests.helpers import D, H, fresh

PUN = OSError(28, "No space left on device")


def slika(ime, boja):
    p = str(D / ime)
    Image.new("RGB", (40, 30), boja).save(p, "PNG")
    return p


class SlikeUPripremiTest(unittest.TestCase):
    def setUp(self):
        fresh()
        self.put = str(D / "dok")
        os.makedirs(self.put)
        self.cuvaj("a.png", "red", 1)

    def cuvaj(self, ime, boja, v):
        biblioteka.slike_u_pripremu(self.put, [(slika(ime, boja), "slike/" + ime)])
        biblioteka.upisi_json(os.path.join(self.put, "dok.json"), {"v": v, "fajl": "slike/" + ime})
        biblioteka.ocisti_slike(self.put, "dok.json")

    def stanje(self):
        z = biblioteka.procitaj_json(os.path.join(self.put, "dok.json"))
        self.assertTrue(os.path.isfile(os.path.join(self.put, z["fajl"])), os.listdir(os.path.join(self.put, "slike")))
        self.assertEqual([x for _, _, f in os.walk(self.put) for x in f if x.endswith(".cuva")], [])
        return z["v"]

    def test_prekid_kopiranja(self):
        with mock.patch.object(biblioteka.shutil, "copy2", side_effect=PUN), self.assertRaises(OSError):
            self.cuvaj("b.png", "blue", 2)
        self.assertEqual(self.stanje(), 1)

    def test_prekid_zapisa(self):
        with mock.patch.object(biblioteka.json, "dump", side_effect=PUN), self.assertRaises(OSError):
            self.cuvaj("b.png", "blue", 2)
        self.assertEqual(self.stanje(), 1)

    def test_rezerva_ima_svoje_slike_a_starije_se_brisu(self):
        self.cuvaj("b.png", "blue", 2)
        with open(os.path.join(self.put, "dok.json"), "w", encoding="utf-8") as f:
            f.write('{"v"')
        self.assertEqual(self.stanje(), 1)
        self.cuvaj("c.png", "green", 3)
        self.cuvaj("d.png", "white", 4)
        self.assertEqual(sorted(os.listdir(os.path.join(self.put, "slike"))), ["c.png", "d.png"])

    def test_ime_sa_nasim_slovima(self):
        self.cuvaj("šolja „1“.png", "blue", 2)
        self.assertEqual(self.stanje(), 2)


class RuteTest(unittest.TestCase):
    """Rute Preloma i Printera: disk se napuni usred ponovnog čuvanja, stara priprema se i dalje otvara cela."""
    def setUp(self):
        self.s = fresh()
        self.c = self.s.app.test_client()
        self.s.PRELOM_FAJL = str(D / "prelom.json")
        d = self.s.profili.ucitaj()
        d["app"].update(biblioteka_prelom=str(D / "bib_prelom"), biblioteka_printer=str(D / "bib_printer"))
        self.s.profili.sacuvaj(d)

    def uvezi(self, boja, h):
        b = io.BytesIO()
        Image.new("RGB", (300, 200), boja).save(b, "PNG")
        b.seek(0)
        return self.c.post("/api/uvoz", data={"fajl": (b, boja + ".png")}, headers=h,
                           content_type="multipart/form-data").get_json()["dodate"][0]["id"]

    def prekid(self, ruta, telo, h, put):
        def sadrzaj():
            return {str(p.relative_to(put)): p.read_bytes() for p in put.rglob("*") if p.is_file()}
        pre = sadrzaj()
        self.assertTrue(any(x.startswith("slike") for x in pre), pre.keys())
        for meta, ime in ((biblioteka.shutil, "copy2"), (biblioteka.os, "fsync")):
            with mock.patch.object(meta, ime, side_effect=PUN):
                self.assertEqual(self.c.post(ruta, json=telo, headers=h).status_code, 500)
            posle = sadrzaj()
            self.assertEqual({k: posle.get(k) for k in pre}, pre, ime)

    def test_printer(self):
        h = dict(H, **{"X-Modul": "printer"})
        a, b = self.uvezi("red", h), self.uvezi("blue", h)
        self.c.post("/api/printer?sid=" + a, json={"jedna": False, "format": "90x130", "mesta": [a]}, headers=h)
        f = self.c.post("/api/printer/sacuvaj", json={"sid": a, "naziv": "List", "projekat": "K"}, headers=h).get_json()["fascikla"]
        self.c.post("/api/printer?sid=" + a, json={"mesta": [b, b]}, headers=h)
        self.prekid("/api/printer/sacuvaj", {"sid": a, "naziv": f, "prepisi": f}, h, D / "bib_printer" / "K" / f)

    def test_prelom(self):
        h = dict(H, **{"X-Modul": "prelom"})
        d = self.c.get("/api/prelom", headers=h).get_json()["dok"]

        def stavi(sid):
            d["strane"]["lice"]["scena"]["objekti"] = [{"t": "slika", "cx": 70, "cy": 100, "sx": .2, "sy": .2,
                                                        "w": 300, "h": 200, "sid": sid}]
            d["strane"]["lice"]["fabric"] = {"objects": [{"type": "image", "sid": sid, "src": "/x"}]}
            self.assertTrue(self.c.post("/api/prelom", json={"dok": d}, headers=h).get_json()["ok"])
        stavi(self.uvezi("red", h))
        f = self.c.post("/api/prelom/sacuvaj", json={"naziv": "Letak", "projekat": "K"}, headers=h).get_json()["fascikla"]
        stavi(self.uvezi("blue", h))
        self.prekid("/api/prelom/sacuvaj", {"naziv": "Letak", "prepisi": f}, h, D / "bib_prelom" / "K" / f)


if __name__ == "__main__":
    unittest.main()
