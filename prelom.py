"""
Modul Prelom (SPEC §7): letak, vizitka, razglednica... sa napustom, na tabaku.

Pregledač (Fabric.js) samo crta i šalje scenu u milimetrima; PDF pravi ovaj modul
kroz reportlab, sa ugrađenim fontovima i slikama iz originala. Štampa je isti PDF
iscrtan kroz pymupdf, pa nema dva puta istog posla.

Scena jedne strane (koordinate u mm od gornjeg levog ugla napusta, y nadole):
    {"pozadina": "#RRGGBB", "objekti": [ {t, cx, cy, ugao, sx, sy, prov, ...} ]}
Objekat se crta u svojim lokalnim jedinicama (Fabric px) oko svog centra;
sx/sy su mm po lokalnoj jedinici (Fabric scale / px po mm).
"""
from __future__ import annotations

import glob
import hashlib
import io
import json
import math
import os

from PIL import Image, ImageColor, ImageFilter, ImageFont

OVDE = os.path.dirname(os.path.abspath(__file__))
FONTOVI_APP = os.path.join(OVDE, "fontovi")              # Ožiljak, idu uz app
FONTOVI_MOJI = os.path.join(OVDE, "podaci", "fontovi")   # Mirko ih dodaje iz app
FONTOVI_WIN = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
OZILJAK = ["Special Elite", "Saira Stencil One", "IBM Plex Sans", "Courier Prime", "Ruslan Display", "Inter"]

FORMATI = [
    {"ime": "A6", "w": 105, "h": 148},
    {"ime": "A5", "w": 148, "h": 210},
    {"ime": "DL", "w": 99, "h": 210},
    {"ime": "A4", "w": 210, "h": 297},
    {"ime": "Vizitka", "w": 85, "h": 55},
    {"ime": "Razglednica", "w": 148, "h": 105},
    {"ime": "Kvadrat", "w": 148, "h": 148},
]
PAPIRI = [
    {"id": "A4", "ime": "A4", "w": 210, "h": 297, "stampa": True},
    {"id": "A3", "ime": "A3", "w": 297, "h": 420, "stampa": True},
    {"id": "SRA3", "ime": "SRA3", "w": 320, "h": 450, "stampa": False},   # samo PDF, za štampariju
]
MARKA = 4.0       # dužina marke za sečenje, mm
ZAZOR = 1.0       # marka počinje 1 mm od komada
MAKS_DPI = 400    # slika veća od ovoga za svoju meru se smanji pre ugradnje

PRAZNA = {"pozadina": "#FFFFFF", "objekti": []}
PODRAZUMEVANO = {
    "format": {"ime": "A5", "w": 148, "h": 210},
    "napust": 3.0, "sigurno": 4.0, "vodice": True,
    "strane": {"lice": {"scena": PRAZNA, "fabric": None}, "ledja": {"scena": PRAZNA, "fabric": None}},
    "tabak": {"papir": "A4", "kolicina": 1, "razmak": 2.0, "margina": 5.0, "marke": True},
}


# ----------------------------------------------------------------- sređivanje

def _broj(v, pod, lo, hi):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return pod
    if math.isnan(v):
        return pod
    return max(lo, min(hi, v))


def _boja(v, pod="#FFFFFF"):
    if isinstance(v, str) and len(v) == 7 and v[0] == "#":
        try:
            int(v[1:], 16)
            return v.upper()
        except ValueError:
            pass
    return pod


def _scena(s) -> dict:
    s = s if isinstance(s, dict) else {}
    obj = [o for o in (s.get("objekti") or []) if isinstance(o, dict)
           and o.get("t") in ("tekst", "slika", "pravougaonik", "krug", "linija")]
    return {"pozadina": _boja(s.get("pozadina"), "#FFFFFF"), "objekti": obj}


def _pomocne(p) -> dict:
    p = p if isinstance(p, dict) else {}
    out = {}
    for k in ("v", "h"):
        l = p.get(k) if isinstance(p.get(k), list) else []
        out[k] = [round(float(x), 2) for x in l if isinstance(x, (int, float)) and -500 < x < 1000][:40]
    return out


def sredi(d: dict | None) -> dict:
    """Dopuni i ograniči dokument: pokvaren prelom.json ne obara app."""
    d = d if isinstance(d, dict) else {}
    f = d.get("format") if isinstance(d.get("format"), dict) else dict(PODRAZUMEVANO["format"])
    t = d.get("tabak") if isinstance(d.get("tabak"), dict) else {}
    pt = PODRAZUMEVANO["tabak"]
    papir = t.get("papir") if t.get("papir") in [p["id"] for p in PAPIRI] else pt["papir"]
    strane = {}
    for k in ("lice", "ledja"):
        s = (d.get("strane") or {}).get(k) if isinstance(d.get("strane"), dict) else None
        s = s if isinstance(s, dict) else {}
        strane[k] = {"scena": _scena(s.get("scena")),
                     "fabric": s.get("fabric") if isinstance(s.get("fabric"), dict) else None}
    return {
        "ime": str(d.get("ime") or "")[:120],          # priprema u biblioteci iz koje je otvoren / u koju je sačuvan
        "format": {"ime": str(f.get("ime") or "Ručno")[:30],
                   "w": _broj(f.get("w"), 148, 20, 450), "h": _broj(f.get("h"), 210, 20, 450)},
        "napust": _broj(d.get("napust"), 3.0, 0, 10),
        "sigurno": _broj(d.get("sigurno"), 4.0, 0, 20),
        "vodice": bool(d.get("vodice", True)),
        "pomocne": _pomocne(d.get("pomocne")),   # vodilje povučene iz lenjira, mm od linije reza (1.36.0)
        "strane": strane,
        "tabak": {"papir": papir,
                  "kolicina": int(_broj(t.get("kolicina"), pt["kolicina"], 1, 9999)),
                  "razmak": _broj(t.get("razmak"), pt["razmak"], 0, 20),
                  "margina": _broj(t.get("margina"), pt["margina"], 0, 20),
                  "marke": bool(t.get("marke", True)),
                  "marke_unutra": bool(t.get("marke_unutra", True)),   # uglovi između komada (1.33.0)
                  "zajednicki": bool(t.get("zajednicki", False)),
                  "skala": _broj(t.get("skala"), 1.0, 0.3, 1.0)},   # komadi se dodiruju, napust samo spolja (1.27.0)
    }


def ima_ledja(d: dict) -> bool:
    return bool(d["strane"]["ledja"]["scena"]["objekti"])


# ----------------------------------------------------------------- raspored na tabaku

def papir(pid: str) -> dict:
    return next((p for p in PAPIRI if p["id"] == pid), PAPIRI[0])


def raspored(d: dict) -> dict | None:
    """
    Najviše komada (sa napustom) na tabaku. Proba tabak uspravno i položeno i komad
    uspravno i okrenut; pri istom broju bira uspravan tabak. Isto računa i pregledač
    u kartici Tabak (samo za prikaz) - ovde je merodavno.
    """
    P, t = papir(d["tabak"]["papir"]), d["tabak"]
    sk = float(t.get("skala") or 1.0)          # „Uklopi u list“: ceo komad (sa napustom) umanjen na tabaku (1.28.0)
    m, n = t["margina"], d["napust"] * sk
    zaj = bool(t.get("zajednicki"))
    g = -2 * n if zaj else t["razmak"]        # zajednički rez: susedni komadi dele liniju reza, napust se preklapa
    w, h = (d["format"]["w"] + 2 * d["napust"]) * sk, (d["format"]["h"] + 2 * d["napust"]) * sk
    rub = (ZAZOR + MARKA) if t["marke"] else 0.0
    najbolja = None
    for pw, ph in ((P["w"], P["h"]), (P["h"], P["w"])):
        for rot in (False, True):
            a, b = (h, w) if rot else (w, h)
            uw, uh = pw - 2 * m - 2 * rub, ph - 2 * m - 2 * rub
            k, r = int((uw + g) // (a + g)), int((uh + g) // (b + g))
            if k <= 0 or r <= 0:
                continue
            o = {"pw": pw, "ph": ph, "rot": rot, "k": k, "r": r, "a": a, "b": b, "n": k * r, "g": g, "zaj": zaj, "nap": n, "sk": sk}
            if najbolja is None or o["n"] > najbolja["n"]:
                najbolja = o
    if not najbolja:
        return None
    R = najbolja
    R["ox"] = (R["pw"] - (R["k"] * R["a"] + (R["k"] - 1) * g)) / 2
    R["oy"] = (R["ph"] - (R["r"] * R["b"] + (R["r"] - 1) * g)) / 2
    R["mesta"] = [[R["ox"] + i * (R["a"] + g), R["oy"] + j * (R["b"] + g)]
                  for j in range(R["r"]) for i in range(R["k"])]
    R["tabaka"] = math.ceil(t["kolicina"] / R["n"])
    R["polozeno"] = R["pw"] > R["ph"]
    return R


def uklopi_skala(d: dict) -> float:
    """
    Koliko umanjiti komad da na tabak stane onoliko komada koliko bi stalo da nema napusta,
    margine i maraka (A6 na A4 → 4). Vraća 1.0 ako se ništa ne dobija umanjenjem.
    """
    P, t = papir(d["tabak"]["papir"]), d["tabak"]
    n, m = d["napust"], t["margina"]
    rub = (ZAZOR + MARKA) if t["marke"] else 0.0
    fw, fh = d["format"]["w"], d["format"]["h"]
    sad = raspored({**d, "tabak": {**t, "skala": 1.0}})
    imamo = sad["n"] if sad else 0
    najbolja = 1.0
    for pw, ph in ((P["w"], P["h"]), (P["h"], P["w"])):
        for rot in (False, True):
            cw, ch = (fh, fw) if rot else (fw, fh)
            k, r = int(pw // cw + 1e-9), int(ph // ch + 1e-9)
            if k * r <= imamo or k <= 0 or r <= 0:
                continue
            a, b = cw + 2 * n, ch + 2 * n
            uw, uh = pw - 2 * m - 2 * rub, ph - 2 * m - 2 * rub
            if t.get("zajednicki"):      # blok k komada + napust spolja
                s = min(uw / (k * cw + 2 * n), uh / (r * ch + 2 * n))
            else:
                g = t["razmak"]
                s = min((uw - (k - 1) * g) / (k * a), (uh - (r - 1) * g) / (r * b))
            s = math.floor(s * 1000) / 1000
            if 0.3 <= s < 1 and (najbolja == 1.0 or s > najbolja):
                najbolja = s
    return najbolja


# ----------------------------------------------------------------- fontovi

_FONTOVI: dict | None = None
_RL_IMENA: dict[str, str] = {}


def _stil(sti: str) -> str:
    s = (sti or "").lower()
    b = "bold" in s or "black" in s or "heavy" in s
    i = "italic" in s or "oblique" in s
    return {(False, False): "r", (True, False): "b", (False, True): "i", (True, True): "bi"}[(b, i)]


def _pokrivenost(put: str) -> tuple[bool, bool]:
    from reportlab.pdfbase.ttfonts import TTFont
    m = TTFont("x", put).face.charToGlyph
    return all(ord(c) in m for c in "čćđšžČĆĐŠŽ"), ord("Ћ") in m


def _skeniraj(fascikla: str, grupa: str, fontovi: dict, kes: dict):
    for put in sorted(glob.glob(os.path.join(fascikla, "*.ttf")) + glob.glob(os.path.join(fascikla, "*.TTF"))):
        try:
            if os.path.getsize(put) > 30_000_000:   # ogromni (CJK, emotikoni) ne trebaju letku
                continue
            kljuc = "%s|%d" % (put, os.path.getmtime(put))
            if kljuc not in kes:
                fam, sti = ImageFont.truetype(put, 10).getname()
                lat, cir = _pokrivenost(put)       # reportlab mora da ga pročita, inače ne ide u PDF
                kes[kljuc] = [fam, sti, lat, cir]
            fam, sti, lat, cir = kes[kljuc]
        except Exception:
            continue
        f = fontovi.setdefault(fam, {"ime": fam, "grupa": grupa, "stilovi": {}, "lat": lat, "cir": cir})
        f["stilovi"].setdefault(_stil(sti), put)
        if _stil(sti) == "r":
            f["lat"], f["cir"] = lat, cir


def fontovi(osvezi: bool = False) -> dict:
    """Porodica -> {ime, grupa (ozi/moji/win), stilovi {r,b,i,bi: putanja}, lat, cir}. Keš u podaci/fontovi.json."""
    global _FONTOVI
    if _FONTOVI is not None and not osvezi:
        return _FONTOVI
    kes_put = os.path.join(OVDE, "podaci", "fontovi.json")
    try:
        with open(kes_put, "r", encoding="utf-8") as f:
            kes = json.load(f)
    except (OSError, ValueError):
        kes = {}
    out: dict = {}
    _skeniraj(FONTOVI_APP, "ozi", out, kes)
    _skeniraj(FONTOVI_MOJI, "moji", out, kes)
    if os.path.isdir(FONTOVI_WIN):
        _skeniraj(FONTOVI_WIN, "win", out, kes)
    out = {k: v for k, v in out.items() if "r" in v["stilovi"] or v["stilovi"]}
    for v in out.values():
        v["stilovi"].setdefault("r", next(iter(v["stilovi"].values())))
    try:
        os.makedirs(os.path.dirname(kes_put), exist_ok=True)
        with open(kes_put, "w", encoding="utf-8") as f:
            json.dump(kes, f)
    except OSError:
        pass
    _FONTOVI = out
    return out


def spisak_fontova() -> list[dict]:
    """Za pregledač: Ožiljak prvi (njihovim redom), pa moji, pa Windows po abecedi."""
    f = fontovi()
    red = {"ozi": 0, "moji": 1, "win": 2}
    def kljuc(v):
        return (red[v["grupa"]], OZILJAK.index(v["ime"]) if v["ime"] in OZILJAK else 99, v["ime"].lower())
    return [{"ime": v["ime"], "grupa": v["grupa"], "stilovi": sorted(v["stilovi"]), "lat": v["lat"], "cir": v["cir"]}
            for v in sorted(f.values(), key=kljuc)]


def put_fonta(ime: str, stil: str = "r") -> str | None:
    v = fontovi().get(ime)
    if not v:
        return None
    s = v["stilovi"]
    return s.get(stil) or (s.get("b") if stil == "bi" else None) or s.get("r")


def _rl_font(ime: str, b: bool, i: bool) -> str:
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    put = put_fonta(ime, ("b" if b else "") + ("i" if i else "") or "r") or put_fonta(OZILJAK[2])
    if not put:
        return "Helvetica"
    if put not in _RL_IMENA:
        nm = "F" + hashlib.md5(put.encode("utf-8")).hexdigest()[:10]
        pdfmetrics.registerFont(TTFont(nm, put))
        _RL_IMENA[put] = nm
    return _RL_IMENA[put]


# ----------------------------------------------------------------- slike

def _filteri(im: Image.Image, f: dict | None) -> Image.Image:
    """Isti filteri kao Fabric u pregledaču (svetlo/kontrast/zasićenje -1..1, crno-belo)."""
    f = f or {}
    sv, ko, za = (float(f.get(k) or 0) for k in ("svetlo", "kontrast", "zasicenje"))
    cb = bool(f.get("cb"))
    if not (sv or ko or za or cb):
        return im
    import numpy as np
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    rgb = a[..., :3]
    if sv:                                    # Fabric Brightness: + v*255
        rgb += sv * 255
    if ko:                                    # Fabric Contrast
        c = ko * 255
        F = 259 * (c + 255) / (255 * (259 - c))
        rgb[:] = F * (rgb - 128) + 128
    if za:                                    # Fabric Saturation
        mx = rgb.max(axis=2, keepdims=True)
        rgb += (mx - rgb) * -za
    if cb:                                    # Fabric Grayscale (average)
        sr = rgb.mean(axis=2, keepdims=True)
        rgb[:] = sr
    a[..., :3] = np.clip(rgb, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def _isecena(im, k):
    """Isečen deo originala (krop iz editora: x, y, w, h kao deo širine i visine 0..1)."""
    if not isinstance(k, dict):
        return im
    x, y = _broj(k.get("x"), 0, 0, 1), _broj(k.get("y"), 0, 0, 1)
    w, h = _broj(k.get("w"), 1, 0.001, 1), _broj(k.get("h"), 1, 0.001, 1)
    box = (int(round(x * im.width)), int(round(y * im.height)),
           int(round(min(1, x + w) * im.width)), int(round(min(1, y + h) * im.height)))
    if box[2] - box[0] < 1 or box[3] - box[1] < 1 or box == (0, 0, im.width, im.height):
        return im
    return im.crop(box)


_KES_SLIKA: dict = {}   # 1.32.2: umanjena slika i spremna za PDF, po (slika, isečak, mera, filteri)


def _slika_za(o: dict, slika_fn):
    im = slika_fn(o.get("sid"))
    if im is None:
        return None
    kljuc = (id(im), json.dumps(o.get("krop"), sort_keys=True), round(abs(float(o.get("w", 1)) * float(o.get("sx", 1))), 2),
             round(abs(float(o.get("h", 1)) * float(o.get("sy", 1))), 2), json.dumps(o.get("filteri"), sort_keys=True))
    z = _KES_SLIKA.get(kljuc)
    if z is not None and z[0] is im:
        return z[1]
    rez = _slika_za_racunaj(o, im)
    if len(_KES_SLIKA) > 40:
        _KES_SLIKA.clear()
    _KES_SLIKA[kljuc] = (im, rez)          # drži i original, da id() ne pripadne drugoj slici
    return rez


def _za_pdf(im):
    """Neprovidna slika ide u PDF kao JPEG (mali PDF, brzo), providna kao PNG sa maskom."""
    from reportlab.lib.utils import ImageReader
    z = getattr(im, "_kp_pdf", None)
    if z is not None:
        return z
    if im.mode in ("RGBA", "LA", "P"):
        a = im.convert("RGBA").getchannel("A")
        if a.getextrema()[0] < 255:
            z = ImageReader(im)
            im._kp_pdf = z
            return z
    b = io.BytesIO()
    im.convert("RGB").save(b, "JPEG", quality=93, subsampling=0)
    b.seek(0)
    z = ImageReader(b)
    im._kp_pdf = z
    return z


def _slika_za_racunaj(o: dict, im):
    im = _isecena(im, o.get("krop"))
    w_mm = abs(float(o.get("w", 1)) * float(o.get("sx", 1)))
    h_mm = abs(float(o.get("h", 1)) * float(o.get("sy", 1)))
    maks = (max(1, int(w_mm / 25.4 * MAKS_DPI)), max(1, int(h_mm / 25.4 * MAKS_DPI)))
    if im.width > maks[0] * 1.05 or im.height > maks[1] * 1.05:
        im = im.resize(maks, Image.LANCZOS)
    return _filteri(im, o.get("filteri"))


# ----------------------------------------------------------------- crtanje jedne strane

def _boja_rl(c, h, alfa=1.0, puni=True):
    from reportlab.lib.colors import HexColor
    if not h or h == "transparent":
        return False
    try:
        col = HexColor(h[:7])
    except Exception:
        return False
    if puni:
        c.setFillColor(col, alpha=alfa)
    else:
        c.setStrokeColor(col, alpha=alfa)
    return True


def _crte(c, tekst: str, font: str, vel: float, razmak: float, podvuci: bool, precrtaj: bool, vel_crte: float | None = None):
    """Podvučeno i precrtano (1.29.0): crta u boji teksta, u koordinatama sa osnovnom linijom na 0 i y nagore."""
    if not (podvuci or precrtaj) or not tekst:
        return
    from reportlab.pdfbase.pdfmetrics import stringWidth
    sirina = stringWidth(tekst, font, vel) + razmak * max(0, len(tekst) - 1)
    vel = vel_crte or vel                    # razmak između reči: širina je zadata, debljina i visina po slovima
    c.saveState()
    c.setStrokeColor(c._fillColorObj)
    c.setLineWidth(max(0.05, vel * 0.06))
    if podvuci:
        c.line(0, -vel * 0.12, sirina, -vel * 0.12)
    if precrtaj:
        c.line(0, vel * 0.3, sirina, vel * 0.3)
    c.restoreState()


def _crtaj_objekat(c, o: dict, slika_fn):
    from reportlab.lib.utils import ImageReader
    t = o.get("t")
    prov = _broj(o.get("prov"), 1.0, 0, 1)
    c.saveState()
    c.translate(float(o.get("cx", 0)), float(o.get("cy", 0)))
    if o.get("ugao"):
        c.rotate(float(o["ugao"]))            # y nadole: pozitivan ugao je u smeru kazaljke, kao u Fabricu
    c.scale(float(o.get("sx", 1)) or 1e-6, float(o.get("sy", 1)) or 1e-6)
    sw = float(o.get("sw") or 0)
    ima_potez = sw > 0 and _boja_rl(c, o.get("potez"), prov, puni=False)
    if ima_potez:
        c.setLineWidth(sw)
    if t == "pravougaonik":
        w, h = float(o.get("w", 0)), float(o.get("h", 0))
        puni = _boja_rl(c, o.get("boja"), prov)
        r = float(o.get("rx") or 0)
        if r > 0:
            c.roundRect(-w / 2, -h / 2, w, h, r, stroke=int(ima_potez), fill=int(puni))
        else:
            c.rect(-w / 2, -h / 2, w, h, stroke=int(ima_potez), fill=int(puni))
    elif t == "krug":
        r = float(o.get("r", 0))
        puni = _boja_rl(c, o.get("boja"), prov)
        c.circle(0, 0, r, stroke=int(ima_potez), fill=int(puni))
    elif t == "linija":
        if ima_potez:
            c.line(float(o["x1"]), float(o["y1"]), float(o["x2"]), float(o["y2"]))
    elif t == "slika":
        im = _slika_za(o, slika_fn)
        if im is not None:
            w, h = float(o.get("w", 0)), float(o.get("h", 0))
            c.saveState()
            c.translate(-w / 2, h / 2)
            c.scale(1, -1)                    # slika se crta u y-nagore, ovde je y nadole
            if prov < 1:
                c.setFillAlpha(prov)
            c.drawImage(_za_pdf(im), 0, 0, w, h, mask="auto")
            c.restoreState()
    elif t == "tekst":
        from reportlab.pdfbase.pdfmetrics import stringWidth
        ime = _rl_font(o.get("font") or "", bool(o.get("b")), bool(o.get("i")))
        vel = float(o.get("vel", 12))
        razmak = float(o.get("razmak") or 0)
        w = float(o.get("w", 0))
        _boja_rl(c, o.get("boja") or "#000000", prov)
        for red in o.get("redovi") or []:
            tekst = str(red.get("t", ""))
            if not tekst:
                continue
            if isinstance(red.get("delovi"), list) and red["delovi"]:
                # delovi reda (reči i promene stila) sa x koji je izmerio editor: mešani fontovi, veličine, boje, obostrano
                pre = None                       # prethodni deo: podvučeno/precrtano ide i preko razmaka između reči
                for d in red["delovi"][:400]:
                    if not isinstance(d, dict) or not d.get("t"):
                        continue
                    f = _rl_font(d.get("font") or o.get("font") or "", bool(d.get("b")), bool(d.get("i")))
                    v = _broj(d.get("vel"), vel, 0.5, 2000)
                    _boja_rl(c, d.get("boja") or o.get("boja") or "#000000", prov)
                    c.saveState()
                    c.translate(_broj(d.get("x"), 0, -1e5, 1e5), float(red.get("y", 0)))
                    c.scale(1, -1)
                    to = c.beginText(0, 0)
                    to.setFont(f, v)
                    if razmak:
                        to.setCharSpace(razmak)
                    to.textOut(str(d["t"]))
                    c.drawText(to)
                    _crte(c, str(d["t"]), f, v, razmak, bool(d.get("u")), bool(d.get("s")))
                    c.restoreState()
                    x0 = _broj(d.get("x"), 0, -1e5, 1e5)
                    if pre and (pre[1] and d.get("u") or pre[2] and d.get("s")) and x0 > pre[0]:
                        c.saveState()
                        c.translate(pre[0], float(red.get("y", 0)))
                        c.scale(1, -1)
                        _crte(c, " ", f, (x0 - pre[0]) / max(1e-6, stringWidth(" ", f, 1)), 0,
                              bool(pre[1] and d.get("u")), bool(pre[2] and d.get("s")), vel_crte=v)
                        c.restoreState()
                    pre = (x0 + stringWidth(str(d["t"]), f, v) + razmak * max(0, len(str(d["t"])) - 1),
                           bool(d.get("u")), bool(d.get("s")))
                continue
            sirina = stringWidth(tekst, ime, vel) + razmak * max(0, len(tekst) - 1)
            por = o.get("poravnanje")
            x = -w / 2 + ((w - sirina) / 2 if por == "center" else (w - sirina) if por == "right" else 0)
            c.saveState()
            c.translate(x, float(red.get("y", 0)))
            c.scale(1, -1)
            to = c.beginText(0, 0)
            to.setFont(ime, vel)
            if razmak:
                to.setCharSpace(razmak)
            to.textOut(tekst)
            c.drawText(to)
            _crte(c, tekst, ime, vel, razmak, bool(o.get("u")), bool(o.get("s")))
            c.restoreState()
    c.restoreState()


SENKA_DPI = 150


def _senka(c, o: dict, W: float, H: float, slika_fn):
    """Senka elementa: sam element se iscrta (reportlab → pymupdf, providno), njegov oblik se zamuti,
    oboji i spusti ispod elementa, pomeren po strani (kao senka u Fabricu, koja se ne okreće sa elementom)."""
    s = o.get("senka")
    if not isinstance(s, dict):
        return
    import fitz
    from reportlab.lib.units import mm
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfgen import canvas as rl_canvas
    b = io.BytesIO()
    c2 = rl_canvas.Canvas(b, pagesize=(W * mm, H * mm))
    c2.translate(0, H * mm)
    c2.scale(mm, -mm)
    o2 = {k: v for k, v in o.items() if k != "senka"}
    o2["prov"] = 1
    _crtaj_objekat(c2, o2, slika_fn)
    c2.showPage()
    c2.save()
    with fitz.open("pdf", b.getvalue()) as doc:
        pix = doc[0].get_pixmap(dpi=SENKA_DPI, alpha=True)
        a = Image.frombytes("RGBA", (pix.width, pix.height), pix.samples).getchannel("A")
    pxmm = pix.width / W
    zam = _broj(s.get("zam"), 2.0, 0, 50)
    if zam > 0:
        a = a.filter(ImageFilter.GaussianBlur(zam / 2 * pxmm))       # canvas shadowBlur ≈ 2 σ
    jacina = _broj(s.get("prov"), 0.4, 0, 1) * _broj(o.get("prov"), 1.0, 0, 1)
    a = a.point(lambda v: int(v * jacina + 0.5))
    im = Image.new("RGB", a.size, ImageColor.getrgb(_boja(s.get("boja"), "#000000")))
    im.putalpha(a)
    c.saveState()
    c.translate(_broj(s.get("x"), 1.5, -200, 200), H + _broj(s.get("y"), 1.5, -200, 200))
    c.scale(1, -1)
    c.drawImage(ImageReader(im), 0, 0, W, H, mask="auto")
    c.restoreState()


def crtaj_stranu(c, d: dict, strana: str, slika_fn):
    """Strana sa napustom u tekućem koordinatnom sistemu (mm, y nadole, 0,0 = ugao napusta)."""
    n = d["napust"]
    W, H = d["format"]["w"] + 2 * n, d["format"]["h"] + 2 * n
    sc = d["strane"][strana]["scena"]
    c.saveState()
    p = c.beginPath()
    p.rect(0, 0, W, H)
    c.clipPath(p, stroke=0, fill=0)
    if _boja_rl(c, sc["pozadina"]):
        c.rect(0, 0, W, H, stroke=0, fill=1)
    for o in sc["objekti"]:
        try:
            if o.get("senka"):
                try:
                    _senka(c, o, W, H, slika_fn)
                except Exception:             # senka nikad ne kvari stranu: element se crta i bez nje
                    pass
            _crtaj_objekat(c, o, slika_fn)
        except (TypeError, ValueError, KeyError):
            continue                          # jedan pokvaren objekat ne kvari ceo letak
    c.restoreState()


# ----------------------------------------------------------------- PDF tabaka

def _marke(c, R, d):
    n = R.get("nap", d["napust"])
    g = R.get("g", d["tabak"]["razmak"])
    gx = R["ox"] + R["k"] * R["a"] + (R["k"] - 1) * g
    gy = R["oy"] + R["r"] * R["b"] + (R["r"] - 1) * g
    c.setStrokeColorRGB(0, 0, 0)
    c.setLineWidth(0.1)
    for i in range(R["k"]):
        x0 = R["ox"] + i * (R["a"] + g)
        for x in (x0 + n, x0 + R["a"] - n):
            c.line(x, R["oy"] - ZAZOR, x, R["oy"] - ZAZOR - MARKA)
            c.line(x, gy + ZAZOR, x, gy + ZAZOR + MARKA)
    for j in range(R["r"]):
        y0 = R["oy"] + j * (R["b"] + g)
        for y in (y0 + n, y0 + R["b"] - n):
            c.line(R["ox"] - ZAZOR, y, R["ox"] - ZAZOR - MARKA, y)
            c.line(gx + ZAZOR, y, gx + ZAZOR + MARKA, y)
    if d["tabak"].get("marke_unutra", True) and not R.get("zaj"):
        _marke_unutra(c, R, n, g)


UGAO = 1.5     # unutrašnja marka: krak ugla, mm


def _marke_unutra(c, R, n, g):
    """Kratko L na svakom uglu komada koji gleda u razmak između komada (spolja su obične marke).
    Krak ide od ugla reza napolje, kroz napust u razmak, i ne prelazi polovinu razmaka."""
    L = min(UGAO, n + g / 2 - 0.2)
    if L < 0.4:
        return
    for i in range(R["k"]):
        for j in range(R["r"]):
            x0, y0 = R["ox"] + i * (R["a"] + g), R["oy"] + j * (R["b"] + g)
            for sx, x in ((-1, x0 + n), (1, x0 + R["a"] - n)):
                for sy, y in ((-1, y0 + n), (1, y0 + R["b"] - n)):
                    if (sx < 0 and i > 0) or (sx > 0 and i < R["k"] - 1):
                        c.line(x, y, x + sx * L, y)          # nastavak vodoravnog reza u razmak levo/desno
                    if (sy < 0 and j > 0) or (sy > 0 and j < R["r"] - 1):
                        c.line(x, y, x, y + sy * L)          # nastavak uspravnog reza gore/dole


def _kljuc_rasporeda(d: dict) -> tuple:
    return (d["format"]["w"], d["format"]["h"], d["napust"], d["tabak"]["papir"], d["tabak"]["razmak"],
            d["tabak"]["margina"], d["tabak"]["marke"], d["tabak"].get("marke_unutra", True), bool(d["tabak"].get("zajednicki")), d["tabak"].get("skala", 1.0))


def tabaci(stavke: list, popuni: bool = False) -> list:
    """
    Raspored posla na tabake: [(R, prvi_dok, [dok po mestu, ...]), ...].
    `stavke` = [(dok, komada), ...]. `popuni` (jedna priprema): svaki tabak pun, koliko god
    tabaka treba za `komada` - višak na tabaku je besplatan. Inače (korpa) dokumenti idu redom,
    istog formata zajedno, a poslednji tabak grupe može ostati nepun.
    """
    out = []
    if popuni:
        d, k = stavke[0]
        R = raspored(d)
        if R is None:
            raise ValueError("Format sa napustom ne staje na izabrani tabak.")
        for _ in range(max(1, math.ceil(k / R["n"]))):
            out.append((R, d, [d] * R["n"]))
        return out
    ravno = [d for d, k in stavke for _ in range(max(1, int(k)))]
    i = 0
    while i < len(ravno):
        d = ravno[i]
        R = raspored(d)
        if R is None:
            raise ValueError("Format %s sa napustom ne staje na izabrani tabak." % d["format"]["ime"])
        grupa = []
        while i < len(ravno) and _kljuc_rasporeda(ravno[i]) == _kljuc_rasporeda(d):
            grupa.append(ravno[i])
            i += 1
        for j in range(0, len(grupa), R["n"]):
            out.append((R, d, grupa[j:j + R["n"]]))
    return out


def pdf_tabaka(listovi: list, slika_fn, strane: list[str] | None = None) -> bytes:
    """
    PDF datih tabaka. `strane` None: lice, pa poleđina ako je bar jedan komad tabaka ima
    (naizmenično, za štampariju); ["lice"] ili ["ledja"]: samo ta strana svakog tabaka.
    Poleđina je preslikana levo-desno (okretanje po dužoj ivici). Svaki dokument se crta
    jednom, kao XObject, koliko god puta da se ponavlja.
    """
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas
    b = io.BytesIO()
    c = canvas.Canvas(b)
    c.setTitle("Košnica Print - Prelom")
    forme = {}

    def forma(d, s):
        k = (id(d), s)
        if k not in forme:
            ime = "f%d_%s" % (len(forme), s)
            W, H = d["format"]["w"] + 2 * d["napust"], d["format"]["h"] + 2 * d["napust"]
            c.beginForm(ime, 0, 0, W, H)
            crtaj_stranu(c, d, s, slika_fn)
            c.endForm()
            forme[k] = ime
        return forme[k]

    for R, d0, komadi in listovi:
        sve = strane or (["lice", "ledja"] if any(ima_ledja(x) for x in komadi) else ["lice"])
        for s in sve:
            imena = [forma(x, s) for x in komadi]
            c.setPageSize((R["pw"] * mm, R["ph"] * mm))
            c.saveState()
            c.translate(0, R["ph"] * mm)
            c.scale(mm, -mm)                            # mm, y nadole, kao u pregledaču
            # poleđina = okretanje lista po DUŽOJ ivici (1.30.2): uspravan list oko uspravne ose (ogledalo levo-desno),
            # položen list oko vodoravne (ogledalo gore-dole) — ranije je i položen išao levo-desno, što je kraća ivica.
            lezi = R["pw"] > R["ph"]
            for idx, ((x, y), ime) in enumerate(zip(R["mesta"], imena)):
                c.saveState()
                i, j = idx % R["k"], idx // R["k"]
                if s == "ledja":
                    if lezi:
                        y, j = R["ph"] - y - R["b"], R["r"] - 1 - j
                    else:
                        x, i = R["pw"] - x - R["a"], R["k"] - 1 - i
                if R.get("zaj") and R.get("nap"):       # zajednički rez: napust ostaje samo na spoljnim ivicama bloka
                    n = R["nap"]
                    x0, x1 = x + (0 if i == 0 else n), x + R["a"] - (0 if i == R["k"] - 1 else n)
                    y0, y1 = y + (0 if j == 0 else n), y + R["b"] - (0 if j == R["r"] - 1 else n)
                    p = c.beginPath(); p.rect(x0, y0, x1 - x0, y1 - y0); c.clipPath(p, stroke=0, fill=0)
                # komad se okreće sa listom: ako osa okretanja ide uz visinu komada, poleđina stoji isto kao lice,
                # a ako ide poprečno, poleđina je za 180° (da bude uspravna kad se isečen komad okrene levo-desno)
                okret = 0 if s == "lice" else (180 if (lezi != bool(R["rot"])) else 0)
                ugao = (90 if R["rot"] else 0) + okret
                ugao %= 360
                tx = {0: (x, y), 90: (x + R["a"], y), 180: (x + R["a"], y + R["b"]), 270: (x, y + R["b"])}[ugao]
                c.translate(*tx)
                if ugao:
                    c.rotate(ugao)
                if R.get("sk", 1.0) != 1.0:
                    c.scale(R["sk"], R["sk"])
                c.doForm(ime)
                c.restoreState()
            if d0["tabak"]["marke"]:
                if s == "ledja":                         # marke se ogledaju zajedno sa komadima
                    if lezi:
                        c.translate(0, R["ph"])
                        c.scale(1, -1)
                    else:
                        c.translate(R["pw"], 0)
                        c.scale(-1, 1)
                _marke(c, R, d0)
            c.restoreState()
            c.showPage()
    c.save()
    return b.getvalue()


def pdf(d: dict, slika_fn, strane: list[str] | None = None, tabaka: int | None = None) -> tuple[bytes, dict]:
    """Jedna priprema, puni tabaci (ranije jedini način). Vraća (bajtovi, raspored)."""
    R = raspored(d)
    if R is None:
        raise ValueError("Format sa napustom ne staje na izabrani tabak.")
    n_tab = tabaka or R["tabaka"]
    listovi = [(R, d, [d] * R["n"]) for _ in range(n_tab)]
    if strane is None:
        strane = ["lice", "ledja"] if ima_ledja(d) else ["lice"]
    return pdf_tabaka(listovi, slika_fn, strane), R


def pdf_komada(d: dict, slika_fn, strana: str = "lice") -> bytes:
    """Jedan komad sa napustom (za pregled u biblioteci)."""
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas
    W, H = d["format"]["w"] + 2 * d["napust"], d["format"]["h"] + 2 * d["napust"]
    b = io.BytesIO()
    c = canvas.Canvas(b, pagesize=(W * mm, H * mm))
    c.translate(0, H * mm)
    c.scale(mm, -mm)
    crtaj_stranu(c, d, strana, slika_fn)
    c.showPage()
    c.save()
    return b.getvalue()


def iscrtaj(pdf_bajtovi: bytes, dpi: float) -> list[Image.Image]:
    """Strane PDF-a kao slike (za štampu i pregled)."""
    import fitz
    out = []
    with fitz.open(stream=pdf_bajtovi, filetype="pdf") as doc:
        for p in doc:
            pm = p.get_pixmap(matrix=fitz.Matrix(dpi / 72.0, dpi / 72.0), alpha=False)
            out.append(Image.frombytes("RGB", (pm.width, pm.height), pm.samples))
    return out


def provera(d: dict, strana: str = "lice", slika_fn=None) -> list[str]:
    """Upozorenja pre štampe: tekst van sigurne zone, slika sa malo tačaka."""
    out = []
    n, s = d["napust"], d["sigurno"]
    x0, y0 = n + s, n + s
    x1, y1 = n + d["format"]["w"] - s, n + d["format"]["h"] - s
    for o in d["strane"][strana]["scena"]["objekti"]:
        try:
            if o["t"] == "tekst":
                hw, hh = abs(o["w"] * o["sx"]) / 2, abs(o["h"] * o["sy"]) / 2
                a = math.radians(float(o.get("ugao") or 0))
                ex = hw * abs(math.cos(a)) + hh * abs(math.sin(a))
                ey = hw * abs(math.sin(a)) + hh * abs(math.cos(a))
                if o["cx"] - ex < x0 - 0.1 or o["cx"] + ex > x1 + 0.1 or o["cy"] - ey < y0 - 0.1 or o["cy"] + ey > y1 + 0.1:
                    prvi = ((o.get("redovi") or [{}])[0].get("t") or "")[:30]
                    out.append("Tekst izlazi iz sigurne zone: „%s“" % prvi)
            elif o["t"] == "slika" and slika_fn:
                im = slika_fn(o.get("sid"))
                if im is None:
                    continue
                im = _isecena(im, o.get("krop"))
                dpi = im.width / (abs(o["w"] * o["sx"]) / 25.4)
                if dpi < 200:
                    out.append("Slika ima %d dpi: „%s“" % (dpi, o.get("ime") or "slika"))
        except (KeyError, TypeError, ZeroDivisionError, ValueError):
            continue
    return out
