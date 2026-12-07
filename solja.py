#!/usr/bin/env python3
"""
Modul Šolja: papir za sublimaciju jedne šolje i A4 list za štampu.

Papir oko šolje je 210 x 100 mm (Mirkov šablon za šolje: tri trake na A4).
Sredina papira (x = 105 mm) je strana šolje naspram drške; krajevi su kod drške.
Na A4 idu 1-3 iste šolje, jedna ispod druge (y = 0, 100, 200 mm), kao u šablonu.

Od 1.8.1 Šolja ima isti editor kao Prelom (Fabric.js u pregledaču) i isti
dokument: scena u mm, bez napusta, jedna strana. Crta je prelom.crtaj_stranu;
ovde je samo raspored na A4. Ogledalo se NE radi ovde: radi ga Epsonov preset
„Šolja A4“ zapamćen iz drajvera.
"""
from __future__ import annotations

import io
import math

from PIL import Image, ImageOps

import prelom

PAPIR = (210.0, 100.0)                  # mm, papir oko jedne šolje
SOLJA = {"precnik": 82.0, "visina": 96.0}  # mm, privremeno (Mirko meri u radionici, 07.12.2026)
A4 = (210.0, 297.0)
MAKS_KOM = 3
SIGURNO = 10.0                          # mm, sigurna zona od ivice papira


def _broj(v, pod, lo, hi):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return pod
    return pod if math.isnan(v) else max(lo, min(hi, v))


def sredi(d: dict | None) -> dict:
    """
    Dokument šolje = dokument Preloma sa stalnim formatom 210 x 100, bez napusta i poleđine,
    plus `sol` (kom, linije). Dizajn iz 1.7.0 (`elementi`) se ne gubi: ide u `stari`,
    a editor ga pretvori u svoje elemente pri prvom otvaranju.
    """
    d = dict(d or {}) if isinstance(d, dict) else {}
    stari = None
    if "elementi" in d and "strane" not in d:          # 1.7.0
        stari = [e for e in (d.get("elementi") or []) if isinstance(e, dict)][:200]
        d = {"strane": {"lice": {"scena": {"pozadina": d.get("pozadina"), "objekti": []}}},
             "sol": {"kom": d.get("kom"), "linije": d.get("linije", True)}}
    p = prelom.sredi({**d, "format": {"ime": "Šolja", "w": PAPIR[0], "h": PAPIR[1]}, "napust": 0})
    p["sigurno"] = SIGURNO
    p["strane"]["ledja"] = {"scena": {"pozadina": "#FFFFFF", "objekti": []}, "fabric": None}
    s = d.get("sol") if isinstance(d.get("sol"), dict) else {}
    p["sol"] = {"kom": int(_broj(s.get("kom"), 1, 1, MAKS_KOM)), "linije": bool(s.get("linije", True))}
    stari = stari if stari is not None else d.get("stari")
    if isinstance(stari, list) and stari and not p["strane"]["lice"]["fabric"]:
        p["stari"] = stari
    return p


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


def list_pdf(dok: dict, slika_fn) -> bytes:
    """A4 uspravno: `kom` istih papira jedan ispod drugog, po šablonu; tanke sive linije za sečenje."""
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas
    W, H = PAPIR
    kom = dok["sol"]["kom"]
    b = io.BytesIO()
    c = canvas.Canvas(b, pagesize=(A4[0] * mm, A4[1] * mm))
    c.setTitle("Košnica Print - Šolja")
    c.beginForm("solja", 0, 0, W, H)
    prelom.crtaj_stranu(c, dok, "lice", slika_fn)
    c.endForm()
    c.translate(0, A4[1] * mm)
    c.scale(mm, -mm)
    for i in range(kom):
        c.saveState()
        c.translate(0, i * H)
        p = c.beginPath()
        p.rect(0, 0, W, min(H, A4[1] - i * H))
        c.clipPath(p, stroke=0, fill=0)
        c.doForm("solja")
        c.restoreState()
    if dok["sol"]["linije"]:
        c.setStrokeColorRGB(0.6, 0.6, 0.6)
        c.setLineWidth(0.2)
        for i in range(1, kom + 1):
            if i * H < A4[1]:
                c.line(0, i * H, W, i * H)
    c.showPage()
    c.save()
    return b.getvalue()


def list_a4(dok: dict, slika_fn, dpi: float = 300) -> Image.Image:
    return prelom.iscrtaj(list_pdf(dok, slika_fn), dpi)[0]


def papir(dok: dict, slika_fn, dpi: float = 300) -> Image.Image:
    return prelom.iscrtaj(prelom.pdf_komada(dok, slika_fn), dpi)[0]
