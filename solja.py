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
    p["sigurno"] = float(_broj(d.get("sigurno"), SIGURNO, 0, 30))   # menja se u kartici Strana; podrazumevano 10 mm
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


def tabaci(stavke: list, po_tabaku: int, popuni: bool = False) -> list:
    """
    [[dok, ...], ...] po A4 tabaku. `stavke` = [(dok, komada)]. `popuni` (jedna šolja): svaki
    tabak pun. Inače (korpa) šolje idu redom, a poslednji tabak može ostati nepun.
    """
    po = max(1, min(MAKS_KOM, int(po_tabaku)))
    if popuni:
        d, k = stavke[0]
        return [[d] * po for _ in range(max(1, math.ceil(k / po)))]
    ravno = [d for d, k in stavke for _ in range(max(1, int(k)))]
    return [ravno[i:i + po] for i in range(0, len(ravno), po)]


def pdf_tabaka(stranice: list, slika_fn, linije: bool = True) -> bytes:
    """A4 uspravno: šolje jedna ispod druge (y = 0, 100, 200 mm), po šablonu; sive linije za sečenje."""
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas
    W, H = PAPIR
    b = io.BytesIO()
    c = canvas.Canvas(b, pagesize=(A4[0] * mm, A4[1] * mm))
    c.setTitle("Košnica Print - Šolja")
    forme = {}
    for stranica in stranice:
        for d in stranica:
            if id(d) not in forme:
                forme[id(d)] = "s%d" % len(forme)
                c.beginForm(forme[id(d)], 0, 0, W, H)
                prelom.crtaj_stranu(c, d, "lice", slika_fn)
                c.endForm()
        c.saveState()
        c.translate(0, A4[1] * mm)
        c.scale(mm, -mm)
        for i, d in enumerate(stranica):
            c.saveState()
            c.translate(0, i * H)
            p = c.beginPath()
            p.rect(0, 0, W, min(H, A4[1] - i * H))
            c.clipPath(p, stroke=0, fill=0)
            c.doForm(forme[id(d)])
            c.restoreState()
        if linije:
            c.setStrokeColorRGB(0.6, 0.6, 0.6)
            c.setLineWidth(0.2)
            for i in range(1, len(stranica) + 1):
                if i * H < A4[1]:
                    c.line(0, i * H, W, i * H)
        c.restoreState()
        c.showPage()
    c.save()
    return b.getvalue()


def list_pdf(dok: dict, slika_fn) -> bytes:
    """Jedan A4 sa `sol.kom` istih šolja (ranije jedini način)."""
    return pdf_tabaka([[dok] * dok["sol"]["kom"]], slika_fn, dok["sol"]["linije"])


def _kriva_sive():
    """Koliko plave (i malo manje zelene) dobija siva po tonu — izmereno na šoljama (Test 2 i 3,
    14.12.2026, L8050 sa sublimacionim mastilom, preset Šolja A4): bez toga siva izlazi žuto-maslinasta."""
    import math
    t = [i / 255 for i in range(256)]                  # 0 = belo, 1 = crno (zatamnjenje)
    t = [1 - v for v in t]
    plava = [58 * math.sin(math.pi * min(1.0, z / 0.95)) ** 0.8 for z in t]
    return plava


_PLAVA = None


def korekcija_sive(im: Image.Image) -> Image.Image:
    """Sive i skoro sive (senke, olovka, crno-beli crteži) dobiju plavu prema krivoj; zasićene boje
    skoro ništa — inače bi žuta izbledela, a nebo otišlo u ljubičasto. Samo za štampu šolje (1.34.0)."""
    import numpy as np
    global _PLAVA
    if _PLAVA is None:
        _PLAVA = np.array(_kriva_sive(), dtype=np.float32)
    a = np.asarray(im.convert("RGB"), dtype=np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a.max(axis=2), a.min(axis=2)
    hrom = (mx - mn) / 255.0                            # 0 = siva
    w = np.clip(1.0 - hrom / 0.30, 0.0, 1.0)            # od 30 % hrome naviše korekcije nema
    sv = np.clip((r + g + b) / 3.0, 0, 255).astype(np.uint8)
    p = _PLAVA[sv] * w
    out = np.empty_like(a)
    out[..., 0] = r
    out[..., 1] = g - 3.0 * w * (p > 0.5)
    out[..., 2] = b + p
    return Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8), "RGB")


def kalibrisi(im: Image.Image, faktor: float) -> Image.Image:
    """Ceo A4 skaliran oko sredine: L8050 koji štampa 1 % veće dobije 1 % manju sliku."""
    if abs(faktor - 1.0) < 1e-4:
        return im
    w, h = im.size
    nov = im.resize((max(1, round(w * faktor)), max(1, round(h * faktor))), Image.LANCZOS)
    out = Image.new("RGB", (w, h), "white")
    out.paste(nov, ((w - nov.width) // 2, (h - nov.height) // 2))
    return out


def list_a4(dok: dict, slika_fn, dpi: float = 300) -> Image.Image:
    return prelom.iscrtaj(list_pdf(dok, slika_fn), dpi)[0]


def papir(dok: dict, slika_fn, dpi: float = 300) -> Image.Image:
    return prelom.iscrtaj(prelom.pdf_komada(dok, slika_fn), dpi)[0]
