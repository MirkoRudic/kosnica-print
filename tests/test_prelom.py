"""Modul Prelom: dokument, raspored na tabaku, PDF sa napustom i markama, biblioteka (SPEC §7)."""
import io
import json
import os
import unittest

from PIL import Image

from tests.helpers import H, D, fresh
import prelom

P = dict(H, **{"X-Modul": "prelom"})


def dok(**k):
    d = {"format": {"ime": "A6", "w": 105, "h": 148}, "napust": 3, "sigurno": 4}
    d.update(k)
    return prelom.sredi(d)


def strane_slike(b, dpi=40):
    return prelom.iscrtaj(b, dpi)


class DokumentTest(unittest.TestCase):
    def test_broken_document_gets_defaults(self):
        d = prelom.sredi({"format": "x", "napust": "nan", "tabak": {"papir": "B1", "kolicina": -5},
                          "strane": {"lice": {"scena": {"objekti": [{"t": "zmaj"}, 3, {"t": "krug"}]}}}})
        self.assertEqual(d["format"]["ime"], "A5")
        self.assertEqual(d["napust"], 3.0)
        self.assertEqual(d["tabak"]["papir"], "A4")
        self.assertEqual(d["tabak"]["kolicina"], 1)
        self.assertEqual([o["t"] for o in d["strane"]["lice"]["scena"]["objekti"]], ["krug"])
        self.assertFalse(prelom.ima_ledja(d))


class RasporedTest(unittest.TestCase):
    def test_a6_with_bleed_and_marks_two_per_a4(self):
        d = dok()
        self.assertEqual(d["tabak"]["kolicina"], 1)   # nov dokument: 1 komad, kao u svim delovima (1.10.0)
        d["tabak"]["kolicina"] = 10
        R = prelom.raspored(d)
        self.assertEqual(R["n"], 2)
        self.assertEqual(R["tabaka"], 5)              # 10 komada

    def test_no_bleed_no_marks_no_margin_four_a6(self):
        d = dok(napust=0, tabak={"margina": 0, "razmak": 0, "marke": False, "kolicina": 8})
        R = prelom.raspored(d)
        self.assertEqual(R["n"], 4)
        self.assertEqual(R["tabaka"], 2)

    def test_too_big_for_sheet(self):
        self.assertIsNone(prelom.raspored(dok(format={"w": 300, "h": 420})))
        with self.assertRaises(ValueError):
            prelom.pdf(dok(format={"w": 300, "h": 420}), lambda s: None)

    def test_business_cards_on_a3(self):
        d = dok(format={"ime": "Vizitka", "w": 85, "h": 55}, tabak={"papir": "A3", "kolicina": 100})
        R = prelom.raspored(d)
        self.assertEqual((R["pw"], R["ph"]), (297, 420))   # pri istom broju uspravan tabak
        self.assertGreaterEqual(R["n"], 18)


class PdfTest(unittest.TestCase):
    def test_background_fills_bleed_marks_outside(self):
        d = dok(tabak={"kolicina": 2, "marke": True})
        d["strane"]["lice"]["scena"]["pozadina"] = "#C10E1A"
        b, R = prelom.pdf(d, lambda s: None)
        str_ = strane_slike(b, 25.4)                 # 1 px = 1 mm
        self.assertEqual(len(str_), 1)
        im = str_[0]
        x, y = R["mesta"][0]
        self.assertEqual(im.getpixel((int(x + 2), int(y + 2)))[:3], (193, 14, 26))    # napust je obojen
        self.assertEqual(im.getpixel((int(x - 0.5) - 1, int(y - 0.5) - 1))[:3], (255, 255, 255))

    def test_back_is_mirrored_and_pages_alternate(self):
        d = dok(tabak={"kolicina": 3, "marke": False, "margina": 0, "razmak": 0})
        crvena = {"t": "pravougaonik", "cx": 10, "cy": 77, "sx": 1, "sy": 1, "w": 20, "h": 154, "boja": "#C10E1A"}
        d["strane"]["lice"]["scena"]["objekti"] = [crvena]
        d["strane"]["ledja"]["scena"]["objekti"] = [dict(crvena, boja="#1E3A5F")]
        b, R = prelom.pdf(d, lambda s: None)
        s = strane_slike(b, 25.4)
        self.assertEqual(len(s), 2 * R["tabaka"])
        self.assertTrue(R["rot"])                      # A6 sa napustom: dva okrenuta komada
        # lice: traka levo na komadu, okrenut 90° nadesno -> traka gore u komadu
        x, y = R["mesta"][0]
        px = s[0].getpixel((int(x + R["a"] / 2), int(y + 5)))
        self.assertTrue(all(abs(a - b) <= 2 for a, b in zip(px, (193, 14, 26))), px)
        # poleđina se okreće na drugu stranu: traka dole
        px = s[1].getpixel((int(R["pw"] - x - R["a"] / 2), int(y + R["b"] - 5)))
        self.assertTrue(all(abs(a - b) <= 2 for a, b in zip(px, (30, 58, 95))), px)

    def test_text_font_embedded_and_image(self):
        d = dok()
        d["strane"]["lice"]["scena"]["objekti"] = [
            {"t": "tekst", "cx": 50, "cy": 30, "sx": .25, "sy": .25, "w": 300, "h": 50, "font": "IBM Plex Sans",
             "vel": 40, "boja": "#222221", "poravnanje": "center", "redovi": [{"t": "Ožiljak Ћ", "y": 10}]},
            {"t": "slika", "cx": 50, "cy": 100, "sx": .1, "sy": .1, "w": 200, "h": 100, "sid": "a",
             "filteri": {"cb": True}}]
        b, _ = prelom.pdf(d, lambda s: Image.new("RGB", (200, 100), (255, 0, 0)))
        import fitz
        with fitz.open(stream=b, filetype="pdf") as p:
            fontovi = [f[3] for f in p[0].get_fonts()]
            self.assertTrue(any("IBMPlexSans" in f for f in fontovi), fontovi)
            self.assertEqual(len(p[0].get_images()), 1)

    def test_crop_part_of_original(self):
        im = Image.new("RGB", (200, 100), (255, 0, 0)); im.paste((0, 0, 255), (100, 0, 200, 100))
        k = prelom._isecena(im, {"x": .5, "y": 0, "w": .5, "h": 1})
        self.assertEqual(k.size, (100, 100)); self.assertEqual(k.getpixel((10, 10)), (0, 0, 255))
        self.assertIs(prelom._isecena(im, None), im)
        self.assertEqual(prelom._isecena(im, {"x": .9, "w": .5}).size, (20, 100))   # ne izlazi iz originala

    def test_mixed_styles_in_one_text(self):
        # delovi reda: drugi font, podebljano i druga boja u istom okviru (1.14.0)
        d = dok()
        d["strane"]["lice"]["scena"]["objekti"] = [
            {"t": "tekst", "cx": 50, "cy": 30, "sx": .25, "sy": .25, "w": 300, "h": 50, "font": "IBM Plex Sans", "vel": 20,
             "boja": "#222221", "redovi": [{"t": "Petar pet", "y": 10, "delovi": [
                 {"t": "Petar", "x": -150, "font": "IBM Plex Sans", "vel": 20, "boja": "#222221"},
                 {"t": "pet", "x": -60, "font": "Caveat", "b": True, "vel": 40, "boja": "#C10E1A"}]}]}]
        b, _ = prelom.pdf(d, lambda s: None)
        import fitz
        with fitz.open(stream=b, filetype="pdf") as p:
            fontovi = " ".join(f[3] for f in p[0].get_fonts())
            self.assertIn("IBMPlexSans", fontovi)
            self.assertIn("Caveat", fontovi)
            self.assertEqual(p[0].get_text().split()[:2], ["Petar", "pet"])

    def test_filters_match_fabric(self):
        im = Image.new("RGB", (2, 1), (100, 150, 200))
        cb = prelom._filteri(im, {"cb": True}).getpixel((0, 0))
        self.assertEqual(cb[:3], (150, 150, 150))
        sv = prelom._filteri(im, {"svetlo": 0.2}).getpixel((0, 0))
        self.assertEqual(sv[:3], (151, 201, 251))

    def test_check_text_outside_safe_zone(self):
        d = dok()
        d["strane"]["lice"]["scena"]["objekti"] = [
            {"t": "tekst", "cx": 5, "cy": 30, "sx": .25, "sy": .25, "w": 200, "h": 40, "redovi": [{"t": "Ivica"}]}]
        self.assertEqual(prelom.provera(d), ["Tekst izlazi iz sigurne zone: „Ivica“"])


class RuteTest(unittest.TestCase):
    def setUp(self):
        self.s = fresh(); self.c = self.s.app.test_client()
        self.s.PRELOM_FAJL = str(D / "prelom.json")
        d = self.s.profili.ucitaj(); d["app"]["biblioteka_prelom"] = str(D / "bib_prelom"); self.s.profili.sacuvaj(d)

    def test_state_save_and_library_roundtrip(self):
        r = self.c.get("/api/prelom", headers=P).get_json()
        self.assertTrue(any(f["ime"] == "Special Elite" for f in r["fontovi"]))
        b = io.BytesIO(); Image.new("RGB", (300, 200), (0, 255, 0)).save(b, "PNG"); b.seek(0)
        sid = self.c.post("/api/uvoz", data={"fajl": (b, "z.png")}, headers=P,
                          content_type="multipart/form-data").get_json()["dodate"][0]["id"]
        d = r["dok"]
        d["strane"]["lice"]["scena"]["objekti"] = [{"t": "slika", "cx": 70, "cy": 100, "sx": .2, "sy": .2,
                                                    "w": 300, "h": 200, "sid": sid}]
        d["strane"]["lice"]["fabric"] = {"objects": [{"type": "image", "sid": sid, "src": "/api/solja/slika/%s?w=1600" % sid}]}
        self.assertTrue(self.c.post("/api/prelom", json={"dok": d}, headers=P).get_json()["ok"])
        r = self.c.post("/api/prelom/sacuvaj", json={"naziv": "Letak", "projekat": "Klijent"}, headers=P).get_json()
        put = D / "bib_prelom" / "Klijent" / r["fascikla"]           # nova priprema ide u projekat (1.25.0)
        self.assertTrue((put / "prelom.json").is_file() and (put / "pregled.jpg").is_file())
        sad = self.c.get("/api/pregledaj?put=Klijent", headers=P).get_json()
        self.assertTrue(sad["fascikle"][0]["prelom"])
        o = self.c.post("/api/prelom/otvori", json={"put": "Klijent/" + r["fascikla"]}, headers=P).get_json()
        novi = o["dok"]["strane"]["lice"]["scena"]["objekti"][0]["sid"]
        self.assertEqual(novi, sid)   # ista slika je već u Nedavno: bez duplikata (1.9.1)
        self.assertEqual(self.s.REDOSLED.count(sid), 1)
        self.assertEqual(o["dok"]["strane"]["lice"]["fabric"]["objects"][0]["src"], "/api/solja/slika/%s?w=1600" % novi)
        self.assertEqual(self.s.SLIKE[novi]["modul"], "prelom")
        self.assertEqual(o["dok"]["ime"], r["fascikla"])
        # Sačuvaj u otvorenu pripremu: ista fascikla, bez „(2)“ (korisnički pregled 1, N3)
        r2 = self.c.post("/api/prelom/sacuvaj", json={"naziv": "Letak", "prepisi": r["fascikla"]}, headers=P).get_json()
        self.assertEqual(r2["fascikla"], r["fascikla"])
        self.assertEqual(len(self.c.get("/api/pregledaj?put=Klijent", headers=P).get_json()["fascikle"]), 1)
        self.assertEqual(self.c.post("/api/prelom/sacuvaj", json={"naziv": "Bez projekta"}, headers=P).status_code, 400)
        self.assertEqual(self.c.post("/api/prelom/sacuvaj", json={"prepisi": "nema"}, headers=P).status_code, 404)
        pdf = self.c.post("/api/prelom/pdf", headers=P).get_json()
        self.assertTrue(pdf["ok"])
        os.remove(os.path.join(self.s.IZLAZ, pdf["ime"]))


class SenkaTest(unittest.TestCase):
    def test_shadow_under_rect(self):
        # beli pravougaonik na beloj strani: vidi se samo senka, pomerena dole-desno (1.19.0)
        d = dok()
        d["strane"]["lice"]["scena"]["objekti"] = [
            {"t": "pravougaonik", "cx": 50, "cy": 50, "sx": 1, "sy": 1, "w": 40, "h": 40, "boja": "#FFFFFF",
             "senka": {"boja": "#000000", "prov": 1, "x": 5, "y": 5, "zam": 0}}]
        d = prelom.sredi(d)
        self.assertTrue(d["strane"]["lice"]["scena"]["objekti"][0].get("senka"))
        b = prelom.pdf_komada(d, lambda s: None)
        st = prelom.iscrtaj(b, 72)[0].convert("L")
        mm = st.width / (105 + 6)
        tacka = lambda x, y: st.getpixel((int(x * mm), int(y * mm)))
        self.assertLess(tacka(72, 72), 60)      # senka: ivica pravougaonika 70 + 5 mm pomak
        self.assertGreater(tacka(60, 60), 240)  # sam pravougaonik je beo, preko senke
        self.assertGreater(tacka(28, 28), 240)  # levo-gore nema senke


class ZajednickiRezTest(unittest.TestCase):
    """A6 sa napustom 3 mm: odvojeno 2 na A4, zajednički rez 4 (napust samo oko bloka, 1.27.0)."""
    def test_a6_on_a4(self):
        import prelom
        d = prelom.sredi({"format": {"ime": "A6", "w": 105, "h": 148}, "napust": 3,
                          "tabak": {"papir": "a4", "margina": 0, "razmak": 0, "marke": False}})
        self.assertEqual(prelom.raspored(d)["n"], 2)
        d["tabak"]["zajednicki"] = True
        R = prelom.raspored(d)
        self.assertEqual(R["n"], 2)                     # 2×105+6 = 216 > 210: ni zajednički ne staje 4 sa napustom
        d["format"] = {"ime": "x", "w": 100, "h": 140}
        R = prelom.raspored(d)
        self.assertEqual(R["n"], 4)                     # 2×100+6 = 206, 2×140+6 = 286
        self.assertAlmostEqual(R["mesta"][1][0] - R["mesta"][0][0], 100)   # komadi dele liniju reza
        b = prelom.pdf_tabaka([(R, d, [d] * 4)], lambda *a: None, ["lice"])
        self.assertTrue(b.startswith(b"%PDF"))


class UklopiUListTest(unittest.TestCase):
    """A6 sa napustom 3 mm na A4: „Uklopi u list“ umanji komad da stane 4 (1.28.0)."""
    def test_a6_four_on_a4(self):
        import prelom
        d = prelom.sredi({"format": {"ime": "A6", "w": 105, "h": 148}, "napust": 3,
                          "tabak": {"papir": "a4", "margina": 5, "razmak": 2, "marke": True}})
        self.assertEqual(prelom.raspored(d)["n"], 2)
        s = prelom.uklopi_skala(d)
        self.assertTrue(0.7 < s < 1)
        d["tabak"]["skala"] = s
        R = prelom.raspored(d)
        self.assertEqual(R["n"], 4)
        b = prelom.pdf_tabaka([(R, d, [d] * 4)], lambda *a: None, ["lice"])
        self.assertTrue(b.startswith(b"%PDF"))
        d["tabak"]["skala"] = 1.0
        d["format"] = {"ime": "x", "w": 200, "h": 280}
        self.assertIsNone(prelom.raspored(d))          # prevelik komad: uklapanje ga umanji da stane bar jedan
        d["tabak"]["skala"] = prelom.uklopi_skala(d)
        self.assertEqual(prelom.raspored(d)["n"], 1)


class UnutrasnjeMarkeTest(unittest.TestCase):
    def test_uglovi_izmedju_komada(self):
        import fitz
        d = prelom.sredi({"format": {"ime": "A7", "w": 74, "h": 105}, "napust": 2,
                          "tabak": {"papir": "A4", "razmak": 4, "marke": True}})
        L = prelom.tabaci([(d, 4)], True)
        def linije(dd):
            pdf = prelom.pdf_tabaka([prelom.tabaci([(dd, 4)], True)[0]], lambda s: None, ["lice"])
            with fitz.open("pdf", pdf) as doc:
                return len([x for x in doc[0].get_drawings() for _ in x["items"]])
        sa = linije(d)
        d2 = prelom.sredi({**d, "tabak": {**d["tabak"], "marke_unutra": False}})
        bez = linije(d2)
        self.assertGreater(sa, bez)
        R = L[0][0]
        self.assertGreater(R["k"] * R["r"], 1)
