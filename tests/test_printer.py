"""Modul Printer: raspored na A4, mesta za više slika, PDF sa tačnim merama (SPEC §5)."""
import io
import os
import unittest

from PIL import Image

from tests.helpers import H, fresh
import printer


def uvezi(c, boja="red", vel=(300, 200), ime="slika.jpg"):
    b = io.BytesIO(); Image.new("RGB", vel, boja).save(b, "JPEG"); b.seek(0)
    r = c.post("/api/uvoz", data={"fajl": (b, ime)}, headers=H, content_type="multipart/form-data")
    return r.get_json()["dodate"][0]["id"]


class RasporedTest(unittest.TestCase):
    def test_one_photo_fills_sheet_inside_margins(self):
        R = printer.raspored({"margine": [6, 6, 6, 6]}, odnos=1.5)
        self.assertTrue(R["polozeno"])                       # široka slika -> položen list
        self.assertEqual(R["list"], [297.0, 210.0])
        self.assertEqual(R["mesta"], [[6.0, 6.0, 285.0, 198.0]])

    def test_tall_photo_turns_sheet_upright(self):
        R = printer.raspored({}, odnos=0.7)
        self.assertFalse(R["polozeno"])

    def test_whole_photo_keeps_its_shape(self):
        x, y, w, h = printer.raspored({"uklapanje": "cela", "margine": [0, 0, 0, 0]}, odnos=2.0)["mesta"][0]
        self.assertAlmostEqual(w / h, 2.0, places=3)
        self.assertAlmostEqual(w, 297.0)
        self.assertAlmostEqual(y, (210 - h) / 2)

    def test_separate_margins(self):
        x, y, w, h = printer.raspored({"margine": [10, 20, 30, 5], "orijentacija": "u"})["mesta"][0]
        self.assertEqual((x, y, w, h), (30.0, 10.0, 175.0, 267.0))

    def test_size_below_100_is_centered(self):
        x, y, w, h = printer.raspored({"velicina": 50, "margine": [0] * 4, "orijentacija": "u"})["mesta"][0]
        self.assertEqual((w, h), (105.0, 148.5))
        self.assertEqual((x, y), (52.5, 74.25))

    def test_many_counts(self):
        n = lambda f: len(printer.raspored({"jedna": False, "format": f})["mesta"])
        self.assertEqual(n("90x130"), 4)
        self.assertEqual(n("100x150"), 2)
        self.assertEqual(n("a6"), 2)                         # 2 x 105 + 4 > 198: uz margine 6 mm staju dve
        self.assertEqual(len(printer.raspored({"jedna": False, "format": "a6", "razmak": 0,
                                               "margine": [0] * 4})["mesta"]), 4)
        self.assertEqual(n("a5"), 1)

    def test_slots_stay_inside_margins_and_do_not_overlap(self):
        p = {"jedna": False, "format": "svoj", "svoj": [40, 55], "razmak": 3, "margine": [8, 8, 8, 8]}
        R = printer.raspored(p)
        W, H_ = R["list"]
        for x, y, w, h in R["mesta"]:
            self.assertGreaterEqual(x, 8 - 1e-6); self.assertGreaterEqual(y, 8 - 1e-6)
            self.assertLessEqual(x + w, W - 8 + 1e-6); self.assertLessEqual(y + h, H_ - 8 + 1e-6)
        for i, a in enumerate(R["mesta"]):
            for b in R["mesta"][i + 1:]:
                self.assertTrue(a[0] + a[2] <= b[0] + 1e-6 or b[0] + b[2] <= a[0] + 1e-6
                                or a[1] + a[3] <= b[1] + 1e-6 or b[1] + b[3] <= a[1] + 1e-6)

    def test_too_big_format_says_so(self):
        R = printer.raspored({"jedna": False, "format": "svoj", "svoj": [250, 297]})
        self.assertEqual(R["mesta"], [])
        self.assertTrue(R["upozorenje"])

    def test_bad_settings_do_not_crash(self):
        p = printer.sredi({"margine": "x", "velicina": "abc", "format": "??", "orijentacija": 5,
                           "svoj": [None, float("nan")], "mesta": [1, "ab"]})
        self.assertEqual(p["margine"], [6.0] * 4)
        self.assertEqual(p["format"], "100x150")
        self.assertEqual(p["mesta"], [None, "ab"])

    def test_landscape_goes_to_printer_upright(self):
        # gornji levi ugao položenog lista je donji levi ugao uspravnog papira
        self.assertEqual(printer.na_uspravan([0, 0, 50, 20], [297, 210]), [0, 247, 20, 50])

    def test_calibration_scales_around_center(self):
        k = printer.kalibrisi([0, 0, 210, 297], [210, 297], 0.99)
        for a, b in zip(k, [1.05, 1.485, 207.9, 294.03]):
            self.assertAlmostEqual(a, b)


class PrinterRuteTest(unittest.TestCase):
    def setUp(self):
        self.s = fresh(); self.c = self.s.app.test_client()

    def test_settings_saved_and_slots_follow_current(self):
        a = uvezi(self.c, "red"); b = uvezi(self.c, "blue")
        r = self.c.post(f"/api/printer?sid={b}", json={"jedna": False, "format": "90x130",
                                                        "mesta": [a, None, "nema"]}, headers=H).get_json()
        self.assertEqual(len(r["ids"]), 4)
        self.assertEqual(r["ids"], [a, b, b, b])            # prazno i obrisano -> tekuća
        r = self.c.get(f"/api/printer?sid={a}", headers=H).get_json()
        self.assertFalse(r["podesavanja"]["jedna"])

    def test_pdf_page_and_photo_size(self):
        a = uvezi(self.c, "red", (300, 200))
        self.c.post("/api/printer", json={"margine": [10, 10, 10, 10]}, headers=H)
        r = self.c.post("/api/printer/pdf", json={"sid": a, "kopija": 2}, headers=H).get_json()
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["listova"], 2)
        import pymupdf
        doc = pymupdf.open(os.path.join(self.s.IZLAZ, r["ime"]))
        self.assertEqual(doc.page_count, 2)
        st = doc[0]
        self.assertAlmostEqual(st.rect.width / 72 * 25.4, 297, delta=0.1)
        sl = st.get_image_info()[0]["bbox"]
        self.assertAlmostEqual((sl[2] - sl[0]) / 72 * 25.4, 277, delta=0.2)
        self.assertAlmostEqual(sl[0] / 72 * 25.4, 10, delta=0.2)
        doc.close()                       # Windows ne briše otvoren fajl (WinError 32)
        os.remove(os.path.join(self.s.IZLAZ, r["ime"]))

    def test_preview_image(self):
        a = uvezi(self.c)
        r = self.c.get(f"/api/printer/pregled?sid={a}", headers=H)
        self.assertEqual(r.status_code, 200)
        im = Image.open(io.BytesIO(r.data))
        self.assertGreater(im.size[0], im.size[1])          # položen list

    def test_cover_crops_whole_keeps_paper(self):
        from obrada import Podesavanja
        im = Image.new("RGB", (200, 100), "black")
        cela = printer.u_mesto(im, 100, 100, Podesavanja(), "cela")
        self.assertEqual(cela.getpixel((50, 5)), (255, 255, 255))
        self.assertEqual(cela.getpixel((50, 50)), (0, 0, 0))
        pop = printer.u_mesto(im, 100, 100, Podesavanja(), "popuni")
        self.assertEqual(pop.getpixel((50, 5)), (0, 0, 0))


if __name__ == "__main__":
    unittest.main()


class BezSecenjaTest(unittest.TestCase):
    """Printer nikad ne seče sam, ni kad je uključeno „Skini beli rub“ (07.12.2026)."""
    def test_whole_image_even_with_scanner_edge_option(self):
        s = fresh(); c = s.app.test_client()
        c.post("/api/app", json={"obrezi_rub": True}, headers=H)
        b = io.BytesIO(); im = Image.new("RGB", (400, 600), "white")
        from PIL import ImageDraw
        ImageDraw.Draw(im).rectangle((20, 20, 380, 560), outline="black", width=6)
        im.save(b, "PNG"); b.seek(0)
        sid = c.post("/api/uvoz", data={"fajl": (b, "bojanka.png")}, headers=H,
                     content_type="multipart/form-data").get_json()["dodate"][0]["id"]
        self.assertTrue(s.SLIKE[sid]["pod"]["obrezi_rub"])
        self.assertEqual(s._mala(sid, True).size, (400, 600))
        r = c.get(f"/api/izvor/{sid}?w=400&cela=1", headers=H)
        self.assertEqual(Image.open(io.BytesIO(r.data)).size, (400, 600))
        self.assertLess(s._mala(sid).size[1], 600)          # Ramić i dalje skida rub
        ob = printer.obradi(s.SLIKE[sid]["putanja"], s._pod(s.SLIKE[sid]["pod"]))
        self.assertEqual(ob.size, (400, 600))


class PapirTest(unittest.TestCase):
    def test_plain_paper_default_and_separate_from_ramic(self):
        s = fresh(); c = s.app.test_client()
        self.assertEqual(c.get("/api/printer", headers=H).get_json()["podesavanja"]["medij"], 1)
        c.post("/api/printer", json={"medij": 326}, headers=H)
        import profili
        d = profili.ucitaj()
        self.assertEqual(d["printer"]["medij"], 326)
        self.assertIsNone(profili.stampac_iz(d).get("medij"))     # Ramićev papir nedirnut


class OdvojenoTest(unittest.TestCase):
    """Ramić i Printer imaju svoj red (Nedavno) i svoju biblioteku (07.12.2026)."""
    def test_queue_and_library_per_module(self):
        s = fresh(); c = s.app.test_client()
        b = io.BytesIO(); Image.new("RGB", (40, 30), "red").save(b, "JPEG"); b.seek(0)
        c.post("/api/uvoz", data={"fajl": (b, "ram.jpg")}, headers=H, content_type="multipart/form-data")
        P = dict(H, **{"X-Modul": "printer"})
        b = io.BytesIO(); Image.new("RGB", (40, 30), "blue").save(b, "JPEG"); b.seek(0)
        c.post("/api/uvoz", data={"fajl": (b, "print.jpg")}, headers=P, content_type="multipart/form-data")
        ram = [x["ime"] for x in c.get("/api/podaci", headers=H).get_json()["slike"]]
        pr = [x["ime"] for x in c.get("/api/podaci", headers=P).get_json()["slike"]]
        self.assertEqual((ram, pr), (["ram.jpg"], ["print.jpg"]))
        k1 = c.get("/api/pregledaj", headers=H).get_json()["koren"]
        k2 = c.get("/api/pregledaj", headers=P).get_json()["koren"]
        self.assertNotEqual(k1, k2)
        self.assertTrue(k2.endswith("Košnica Printer"))


class PrinterBibliotekaTest(unittest.TestCase):
    """Ceo list u biblioteku i nazad, i čuvanje u istu pripremu (korisnički pregled 1, N3/N4)."""
    def setUp(self):
        from tests.helpers import D
        self.s = fresh(); self.c = self.s.app.test_client()
        self.PR = dict(H, **{"X-Modul": "printer"})
        d = self.s.profili.ucitaj(); d["app"]["biblioteka_printer"] = str(D / "bib_printer"); self.s.profili.sacuvaj(d)

    def uvezi(self, boja):
        b = io.BytesIO(); Image.new("RGB", (300, 200), boja).save(b, "JPEG"); b.seek(0)
        r = self.c.post("/api/uvoz", data={"fajl": (b, boja + ".jpg")}, headers=self.PR,
                        content_type="multipart/form-data")
        return r.get_json()["dodate"][0]["id"]

    def test_sheet_roundtrip_and_overwrite(self):
        a, b = self.uvezi("red"), self.uvezi("blue")
        self.c.post(f"/api/printer?sid={a}", json={"jedna": False, "format": "90x130", "mesta": [a, b, b, a],
                                                   "razmak": 7}, headers=self.PR)
        r = self.c.post("/api/printer/sacuvaj", json={"sid": a, "naziv": "Porudžbina", "projekat": "Klijent"}, headers=self.PR).get_json()
        self.assertTrue(r["ok"]); f = r["fascikla"]
        sad = self.c.get("/api/pregledaj?put=Klijent", headers=self.PR).get_json()
        self.assertTrue([x for x in sad["fascikle"] if x["ime"] == f][0]["list"])
        # drugačiji list, pa otvaranje vraća sačuvan
        self.c.post(f"/api/printer?sid={a}", json={"jedna": True, "razmak": 2}, headers=self.PR)
        o = self.c.post("/api/printer/otvori", json={"put": "Klijent/" + f}, headers=self.PR).get_json()
        self.assertTrue(o["ok"]); self.assertEqual(o["sid"], a)      # iste slike nisu duplirane u Nedavno
        st = self.c.get(f"/api/printer?sid={a}", headers=self.PR).get_json()
        self.assertFalse(st["podesavanja"]["jedna"]); self.assertEqual(st["podesavanja"]["razmak"], 7)
        self.assertEqual(st["ids"][:4], [a, b, b, a])
        self.assertEqual(self.s.REDOSLED.count(a), 1)
        # Sačuvaj u istu pripremu: nema „(2)“
        r2 = self.c.post("/api/printer/sacuvaj", json={"sid": a, "naziv": f, "prepisi": f}, headers=self.PR).get_json()
        self.assertEqual(r2["fascikla"], f)
        sad = self.c.get("/api/pregledaj?put=Klijent", headers=self.PR).get_json()
        self.assertEqual(len(sad["fascikle"]), 1)
        bad = self.c.post("/api/printer/sacuvaj", json={"sid": a, "prepisi": "../x"}, headers=self.PR)
        self.assertEqual(bad.status_code, 400)


class SklanjanjeTest(unittest.TestCase):
    """Skloni iz biblioteke: fascikla nestaje iz prikaza, na disku ostaje (1.16.0)."""
    def test_skloni_i_vrati(self):
        from tests.helpers import D
        s = fresh(); c = s.app.test_client()
        PR = dict(H, **{"X-Modul": "printer"})
        koren = D / "bib_skloni"; (koren / "Greska" / "pod").mkdir(parents=True, exist_ok=True)
        (koren / "Dobra").mkdir(exist_ok=True)
        d = s.profili.ucitaj(); d["app"]["biblioteka_printer"] = str(koren); d["app"]["sklonjene"] = []
        s.profili.sacuvaj(d)
        imena = lambda: [x["ime"] for x in c.get("/api/pregledaj?put=", headers=PR).get_json()["fascikle"]]
        self.assertIn("Greska", imena())
        self.assertTrue(c.post("/api/biblioteka/skloni", json={"put": "Greska"}, headers=PR).get_json()["ok"])
        self.assertEqual(imena(), ["Dobra"])
        self.assertTrue((koren / "Greska" / "pod").is_dir())                 # ništa nije obrisano
        sk = c.get("/api/biblioteka/sklonjene", headers=PR).get_json()["sklonjene"]
        self.assertEqual([x["put"] for x in sk], ["Greska"])
        # Ramić ima svoju biblioteku: tamo se ne vidi
        self.assertEqual(c.get("/api/biblioteka/sklonjene", headers=H).get_json()["sklonjene"], [])
        self.assertEqual(c.post("/api/biblioteka/skloni", json={"put": ""}, headers=PR).status_code, 400)
        self.assertEqual(c.post("/api/biblioteka/skloni", json={"put": "../x"}, headers=PR).status_code, 400)
        c.post("/api/biblioteka/vrati", json={"pun": sk[0]["pun"]}, headers=PR)
        self.assertIn("Greska", imena())


class PozadinaTest(unittest.TestCase):
    """Ukloni/vrati pozadinu: nova radna kopija PNG, original ostaje za vraćanje (1.18.0)."""
    def test_ukloni_i_vrati(self):
        s = fresh(); c = s.app.test_client()
        b = io.BytesIO(); Image.new("RGB", (120, 80), "red").save(b, "JPEG"); b.seek(0)
        sid = c.post("/api/uvoz", data={"fajl": (b, "a.jpg")}, headers=H,
                     content_type="multipart/form-data").get_json()["dodate"][0]["id"]
        orig = s.SLIKE[sid]["putanja"]

        def lazna(izvor, cilj):
            im = Image.open(izvor).convert("RGBA"); im.putalpha(Image.new("L", im.size, 0)); im.save(cilj)
        stara = s.ukloni_pozadinu; s.ukloni_pozadinu = lazna
        try:
            r = c.post(f"/api/slika/{sid}/pozadina", json={"ukloni": True}, headers=H).get_json()
        finally:
            s.ukloni_pozadinu = stara
        self.assertTrue(r["ok"] and r["bez_pozadine"])
        nova = s.SLIKE[sid]["putanja"]
        self.assertTrue(nova.endswith(".png") and os.path.isfile(nova) and os.path.isfile(orig))
        e = c.get(f"/api/solja/slika/{sid}?w=100", headers=H)
        self.assertEqual(Image.open(io.BytesIO(e.data)).getchannel("A").getextrema(), (0, 0))
        self.assertEqual(c.get(f"/api/solja/slika/{sid}?w=100", headers=dict(H, **{"If-None-Match": e.headers["ETag"]})).status_code, 304)
        r = c.post(f"/api/slika/{sid}/pozadina", json={"ukloni": False}, headers=H).get_json()
        self.assertFalse(r["bez_pozadine"]); self.assertEqual(s.SLIKE[sid]["putanja"], orig)
        self.assertFalse(os.path.exists(nova))


class DesktopTest(unittest.TestCase):
    """Desktop ispod crte u Biblioteci (kao Explorer) i ista slika bez dupliranja (1.21.0)."""
    def test_desktop_i_bez_duplikata(self):
        from tests.helpers import D
        s = fresh(); c = s.app.test_client()
        dk = D / "desktop"; (dk / "Sertifikati").mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (60, 40), "blue").save(dk / "final.jpg")
        s._desktop = lambda: str(dk)
        d = s.profili.ucitaj(); d["app"]["sklonjene"] = []; s.profili.sacuvaj(d)
        r = c.get("/api/pregledaj?put=@desktop", headers=H).get_json()
        self.assertEqual([x["put"] for x in r["fascikle"]], ["@desktop/Sertifikati"])
        self.assertEqual([x["put"] for x in r["slike"]], ["@desktop/final.jpg"])
        self.assertEqual(c.get("/api/slicica?put=@desktop/final.jpg&w=50", headers=H).status_code, 200)
        a = c.post("/api/otvori_iz_biblioteke", json={"put": "@desktop/final.jpg"}, headers=H).get_json()["slika"]["id"]
        b = c.post("/api/otvori_iz_biblioteke", json={"put": "@desktop/final.jpg"}, headers=H).get_json()["slika"]["id"]
        self.assertEqual(a, b)                               # ista slika, ista podešavanja
        self.assertEqual(c.post("/api/biblioteka/skloni", json={"put": "@desktop"}, headers=H).status_code, 400)
        c.post("/api/biblioteka/skloni", json={"put": "@desktop/final.jpg"}, headers=H)
        self.assertEqual(c.get("/api/pregledaj?put=@desktop", headers=H).get_json()["slike"], [])
        self.assertEqual(c.get("/api/biblioteka/sklonjene", headers=H).get_json()["sklonjene"][0]["put"], "Desktop/final.jpg")
        self.assertEqual(c.get("/api/pregledaj?put=@desktop/../..", headers=H).status_code, 400)


class DuplikatTest(unittest.TestCase):
    def test_duplikat_ima_svoju_kopiju(self):
        s = fresh(); c = s.app.test_client()
        b = io.BytesIO(); Image.new("RGB", (50, 40), "red").save(b, "JPEG"); b.seek(0)
        sid = c.post("/api/uvoz", data={"fajl": (b, "a.jpg")}, headers=H,
                     content_type="multipart/form-data").get_json()["dodate"][0]["id"]
        s.SLIKE[sid]["pod"]["zasicenje"] = 1.5
        r = c.post(f"/api/slika/{sid}/duplikat", json={}, headers=H).get_json()
        d = r["slika"]["id"]
        self.assertNotEqual(d, sid); self.assertEqual(s.SLIKE[d]["pod"]["zasicenje"], 1.5)
        self.assertNotEqual(s.SLIKE[d]["putanja"], s.SLIKE[sid]["putanja"])
        c.delete(f"/api/slika/{sid}", headers=H)
        self.assertTrue(os.path.isfile(s.SLIKE[d]["putanja"]))


class PrazanStoTest(unittest.TestCase):
    """Nova / Zatvori sliku u Printeru: prazan sto ostaje prazan, ne vraća se slika iz pamćenja (Mirko, 10.12.2026)."""
    def test_empty_desk_has_no_images(self):
        s = fresh(); c = s.app.test_client()
        PR = dict(H, **{"X-Modul": "printer"})
        b = io.BytesIO(); Image.new("RGB", (300, 200), "red").save(b, "JPEG"); b.seek(0)
        c.post("/api/uvoz", data={"fajl": (b, "bojanka.jpg")}, headers=PR, content_type="multipart/form-data")
        for jedna in (True, False):
            c.post("/api/printer", json={"jedna": jedna, "mesta": []}, headers=PR)
            r = c.get("/api/printer?sid=", headers=PR).get_json()
            self.assertEqual(set(r["ids"]), {None}, "jedna=%s: %s" % (jedna, r["ids"]))
            r = c.post("/api/printer?sid=", json={"razmak": 3}, headers=PR).get_json()
            self.assertEqual(set(r["ids"]), {None})
