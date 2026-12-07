#!/usr/bin/env python3
"""
Modul Šolja: dizajn papira za sublimaciju jedne šolje i A4 list za štampu.

Papir oko šolje je 210 x 100 mm (Mirkov šablon za šolje: tri trake na A4).
Sredina papira (x = 105 mm) je strana šolje naspram drške; krajevi su kod drške.
Na A4 idu 1-3 iste šolje, jedna ispod druge (y = 0, 100, 200 mm), kao u šablonu.

Dizajn se crta ovde, u Python procesu, ne u pregledaču (vidi AGENTS.md):
pregledač samo pokazuje i šalje mere elemenata u mm.
Ogledalo se NE radi ovde: radi ga Epsonov preset „Šolja A4“ zapamćen iz drajvera.
"""
from __future__ import annotations

import math
import os

from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps

PAPIR = (210.0, 100.0)                  # mm, papir oko jedne šolje
SOLJA = {"precnik": 82.0, "visina": 96.0}  # mm, privremeno (Mirko meri u radionici, 07.12.2026)
A4 = (210.0, 297.0)
MAKS_KOM = 3

FONTOVI = {                              # ime u pregledaču -> fajl u C:\Windows\Fonts
    "Arial": "arial.ttf",
    "Arial Black": "ariblk.ttf",
    "Georgia": "georgia.ttf",
    "Trebuchet MS": "trebuc.ttf",
    "Comic Sans MS": "comic.ttf",
    "Courier New": "cour.ttf",
    "Impact": "impact.ttf",
    "Segoe Script": "segoesc.ttf",
}
_ZAMENA = ("DejaVuSans.ttf", "LiberationSans-Regular.ttf")   # van Windows-a (testovi)

PODRAZUMEVANO = {"elementi": [], "pozadina": "#FFFFFF", "kom": 1, "linije": True}


def _broj(v, pod, lo, hi):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return pod
    return pod if math.isnan(v) else max(lo, min(hi, v))


def _boja(v, pod="#FFFFFF"):
    try:
        ImageColor.getrgb(v)
        return v
    except (ValueError, TypeError, AttributeError):
        return pod


def sredi(d: dict | None) -> dict:
    """Dopuni i ograniči dizajn: pokvaren ili stariji solja.json ne obara app."""
    d = dict(d or {})
    out = {"pozadina": _boja(d.get("pozadina")),
           "kom": int(_broj(d.get("kom"), 1, 1, MAKS_KOM)),
           "linije": bool(d.get("linije", True)),
           "elementi": []}
    for e in (d.get("elementi") or [])[:200]:
        if not isinstance(e, dict) or e.get("t") not in ("slika", "tekst"):
            continue
        n = {"t": e["t"],
             "x": _broj(e.get("x"), 105, -300, 500), "y": _broj(e.get("y"), 50, -300, 400),
             "r": _broj(e.get("r"), 0, -360, 360)}
        if e["t"] == "slika":
            if not isinstance(e.get("sid"), str):
                continue
            n.update(sid=e["sid"], w=_broj(e.get("w"), 50, 1, 600), h=_broj(e.get("h"), 50, 1, 600))
        else:
            n.update(tekst=str(e.get("tekst") or "")[:300],
                     font=e.get("font") if e.get("font") in FONTOVI else "Georgia",
                     boja=_boja(e.get("boja"), "#000000"),
                     vis=_broj(e.get("vis"), 10, 2, 120))
        out["elementi"].append(n)
    return out


# ----------------------------------------------------------------- slova

def _font(ime: str, px: int) -> ImageFont.FreeTypeFont:
    fajl = FONTOVI.get(ime, "arial.ttf")
    gde = [os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", fajl), fajl]
    for z in _ZAMENA:
        gde += [z, os.path.join("/usr/share/fonts/truetype/dejavu", z)]
    for p in gde:
        try:
            return ImageFont.truetype(p, px)
        except OSError:
            continue
    return ImageFont.load_default(px)


def _tekst(e: dict, dpi: float) -> Image.Image:
    """Tekst kao providna slika; visina slova (em) = e['vis'] mm, kao u pregledaču."""
    f = _font(e["font"], max(4, round(e["vis"] * dpi / 25.4)))
    x0, y0, x1, y1 = f.getbbox(e["tekst"] or " ", anchor="mm")
    sl = Image.new("RGBA", (max(1, x1 - x0 + 4), max(1, y1 - y0 + 4)), (0, 0, 0, 0))
    ImageDraw.Draw(sl).text((-x0 + 2, -y0 + 2), e["tekst"], font=f, fill=e["boja"], anchor="mm")
    return sl


# ----------------------------------------------------------------- crtanje

def ucitaj_sa_providnim(putanja: str) -> Image.Image:
    """Slika za šolju zadržava providnost (PNG sa providnom pozadinom ne dobija beli kvadrat)."""
    if putanja.lower().endswith(".pdf"):
        from obrada import ucitaj
        return ucitaj(putanja, prazna_ivica=False).convert("RGBA")
    try:
        import pillow_heif  # noqa: F401
        pillow_heif.register_heif_opener()
    except Exception:
        pass
    im = ImageOps.exif_transpose(Image.open(putanja))
    return im.convert("RGBA")


def _zalepi(platno: Image.Image, sl: Image.Image, cx: float, cy: float, r: float):
    if r:
        sl = sl.rotate(-r, resample=Image.BICUBIC, expand=True)   # pregledač: + je u smeru kazaljke
    platno.alpha_composite(sl, (round(cx - sl.size[0] / 2), round(cy - sl.size[1] / 2)))


def papir(dizajn: dict, slike, dpi: float = 300) -> Image.Image:
    """
    Papir oko jedne šolje (210 x 100 mm) kako je dizajniran (bez ogledala).
    `slike(sid)` vraća RGBA sliku ili None (slika uklonjena iz Nedavno - element se preskače).
    """
    d = sredi(dizajn)
    mm = dpi / 25.4
    W, H = round(PAPIR[0] * mm), round(PAPIR[1] * mm)
    out = Image.new("RGBA", (W, H), ImageColor.getrgb(d["pozadina"]) + (255,))
    for e in d["elementi"]:
        if e["t"] == "slika":
            im = slike(e["sid"])
            if im is None:
                continue
            sl = im.resize((max(1, round(e["w"] * mm)), max(1, round(e["h"] * mm))), Image.LANCZOS)
        else:
            if not e["tekst"].strip():
                continue
            sl = _tekst(e, dpi)
        _zalepi(out, sl, e["x"] * mm, e["y"] * mm, e["r"])
    return out.convert("RGB")


def list_a4(dizajn: dict, slike, dpi: float = 300) -> Image.Image:
    """A4 uspravno: `kom` istih papira jedan ispod drugog, po šablonu; tanke linije za sečenje."""
    d = sredi(dizajn)
    mm = dpi / 25.4
    W, H = round(A4[0] * mm), round(A4[1] * mm)
    lst = Image.new("RGB", (W, H), "white")
    p = papir(d, slike, dpi)
    for i in range(d["kom"]):
        lst.paste(p, (0, round(i * PAPIR[1] * mm)))          # treći se seče na dnu lista (297 mm)
    if d["linije"]:
        dr = ImageDraw.Draw(lst)
        deb = max(1, round(0.15 * mm))
        for i in range(1, d["kom"] + 1):
            y = round(i * PAPIR[1] * mm)
            if y < H - 1:
                dr.line([(0, y), (W, y)], fill=(150, 150, 150), width=deb)
    return lst
