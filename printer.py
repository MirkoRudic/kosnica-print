#!/usr/bin/env python3
"""
Modul Printer: slike na A4 bez profila rama.

Jedna slika preko celog lista (sa marginama) ili više slika istog formata
(9x13, 10x15...) poređanih po listu. Sve mere su u milimetrima na listu
okrenutom onako kako se gleda (položeno = 297 x 210).

Raspored računa samo ovaj modul; pregledač ga dobija gotovog sa servera
i po njemu crta, pa se pregled i otisak ne razilaze.
"""
from __future__ import annotations

import math

from PIL import Image, ImageColor, ImageFilter

from obrada import (Podesavanja, auto_nivoi, nivoi, okreni,
                    primeni_preset, ucitaj)

A4 = (210.0, 297.0)

FORMATI = {          # ime -> (širina, visina) u mm, uspravno
    "90x130": (90.0, 130.0),
    "100x150": (100.0, 150.0),
    "130x180": (130.0, 180.0),
    "a6": (105.0, 148.0),
    "a5": (148.0, 210.0),
}

PODRAZUMEVANO = {
    "jedna": True,               # jedna slika na listu ili više istog formata
    "orijentacija": "auto",      # auto | u (uspravno) | p (položeno)
    "uklapanje": "popuni",       # popuni (višak se kadrira) | cela (vidi se cela slika)
    "margine": [6.0, 6.0, 6.0, 6.0],   # gore, dole, levo, desno
    "sve_iste": True,
    "velicina": 100,             # % površine unutar margina (samo jedna slika)
    "format": "100x150",         # ime iz FORMATI ili "svoj"
    "svoj": [70.0, 100.0],
    "razmak": 4.0,
    "mesta": [],                 # id slike za svako mesto (više slika)
    "medij": 1,                  # Epsonova šifra papira za Printer: 1 = običan papir (Ramić ima svoj)
    "marke": True,               # 1.39.0: sive linije za sečenje kad je više slika (kao Šolja)
}

POZADINE = {"papir": "Papir", "boja": "Boja", "zamucena": "Zamućena slika"}


def _broj(v, pod, lo, hi):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return pod
    if math.isnan(v):
        return pod
    return max(lo, min(hi, v))


def sredi(pp: dict | None) -> dict:
    """Dopuni i ograniči podešavanja (pokvaren ili stariji profili.json ne obara app)."""
    p = dict(PODRAZUMEVANO)
    p.update({k: v for k, v in (pp or {}).items() if k in PODRAZUMEVANO})
    p["jedna"] = bool(p["jedna"])
    if p["orijentacija"] not in ("auto", "u", "p"):
        p["orijentacija"] = "auto"
    if p["uklapanje"] not in ("popuni", "cela"):
        p["uklapanje"] = "popuni"
    m = p["margine"] if isinstance(p["margine"], (list, tuple)) and len(p["margine"]) == 4 else [6.0] * 4
    p["margine"] = [_broj(x, 6.0, 0.0, 60.0) for x in m]
    p["sve_iste"] = bool(p["sve_iste"])
    p["marke"] = bool(p["marke"])
    p["velicina"] = int(_broj(p["velicina"], 100, 20, 100))
    if p["format"] not in FORMATI and p["format"] != "svoj":
        p["format"] = "100x150"
    s = p["svoj"] if isinstance(p["svoj"], (list, tuple)) and len(p["svoj"]) == 2 else [70.0, 100.0]
    p["svoj"] = [_broj(x, 70.0, 10.0, 297.0) for x in s]
    p["razmak"] = _broj(p["razmak"], 4.0, 0.0, 30.0)
    p["mesta"] = [x if isinstance(x, str) else None for x in (p["mesta"] or [])][:200]
    try:
        p["medij"] = int(p["medij"]) if p["medij"] else 1
    except (TypeError, ValueError):
        p["medij"] = 1
    return p


def linije_reza(mesta: list, W: float, H: float) -> list:
    """Sive linije za sečenje preko celog lista na svakoj ivici mesta (1.39.0, isto kao Šolja i probni):
    [(x0, y0, x1, y1), ...] u mm; slike idu preko njih, pa se vide u razmacima i na marginama."""
    xs = sorted({round(v, 2) for x, y, w, h in mesta for v in (x, x + w)})
    ys = sorted({round(v, 2) for x, y, w, h in mesta for v in (y, y + h)})
    return [(x, 0.0, x, H) for x in xs] + [(0.0, y, W, y) for y in ys]


def format_mm(p: dict) -> tuple[float, float]:
    return tuple(p["svoj"]) if p["format"] == "svoj" else FORMATI[p["format"]]


def _list(polozeno: bool) -> tuple[float, float]:
    return (A4[1], A4[0]) if polozeno else A4


def _povrsina(W, H, m):
    g, d, l, r = m
    return l, g, W - l - r, H - g - d


def _mreza(aw, ah, a, b, razmak):
    if a <= 0 or b <= 0:
        return 0, 0
    k = int((aw + razmak + 1e-6) // (a + razmak))
    r = int((ah + razmak + 1e-6) // (b + razmak))
    return max(0, k), max(0, r)


def raspored(p: dict, odnos: float | None = None) -> dict:
    """
    Gde su slike na listu.

    `odnos` je širina/visina tekuće slike (posle rotacije): po njemu se bira
    položaj lista „po slici“ i oblik mesta kad se vidi cela slika.
    Vraća {list: [W, H], polozeno, mesta: [[x, y, w, h], ...], format, upozorenje}.
    """
    p = sredi(p)
    m = p["margine"]
    if p["jedna"]:
        if p["orijentacija"] == "auto":
            polozeno = bool(odnos and odnos > 1.0)
        else:
            polozeno = p["orijentacija"] == "p"
        W, H = _list(polozeno)
        x0, y0, aw, ah = _povrsina(W, H, m)
        if aw < 10 or ah < 10:
            return {"list": [W, H], "polozeno": polozeno, "mesta": [], "format": None,
                    "upozorenje": "Margine su veće od lista."}
        v = p["velicina"] / 100.0
        pw, ph = aw * v, ah * v
        if p["uklapanje"] == "cela" and odnos:
            if pw / ph > odnos:
                pw = ph * odnos
            else:
                ph = pw / odnos
        mesto = [x0 + (aw - pw) / 2.0, y0 + (ah - ph) / 2.0, pw, ph]
        return {"list": [W, H], "polozeno": polozeno, "mesta": [[round(c, 3) for c in mesto]],
                "format": [round(pw, 1), round(ph, 1)], "upozorenje": None}

    a, b = format_mm(p)
    g = p["razmak"]
    kandidati = [False, True] if p["orijentacija"] == "auto" else [p["orijentacija"] == "p"]
    najbolje = None
    for polozeno in kandidati:
        W, H = _list(polozeno)
        x0, y0, aw, ah = _povrsina(W, H, m)
        for (sa, sb) in ((a, b), (b, a)):
            k, r = _mreza(aw, ah, sa, sb, g)
            if najbolje is None or k * r > najbolje[0]:
                najbolje = (k * r, polozeno, W, H, x0, y0, aw, ah, sa, sb, k, r)
    n, polozeno, W, H, x0, y0, aw, ah, sa, sb, k, r = najbolje
    if n == 0:
        return {"list": [W, H], "polozeno": polozeno, "mesta": [], "format": [a, b],
                "upozorenje": "Format %g × %g mm ne staje na list sa ovim marginama." % (a, b)}
    uw, uh = k * sa + (k - 1) * g, r * sb + (r - 1) * g
    bx, by = x0 + (aw - uw) / 2.0, y0 + (ah - uh) / 2.0
    mesta = []
    for i in range(n):
        red, kol = divmod(i, k)
        mesta.append([round(bx + kol * (sa + g), 3), round(by + red * (sb + g), 3), sa, sb])
    return {"list": [W, H], "polozeno": polozeno, "mesta": mesta, "format": [sa, sb],
            "kolona": k, "redova": r, "upozorenje": None}


def ids_mesta(p: dict, n: int, tekuca: str | None, postoje) -> list[str | None]:
    """Koja slika ide na koje mesto: upisana, a gde je nema ili je obrisana - tekuća."""
    p = sredi(p)
    out = []
    for i in range(n):
        s = p["mesta"][i] if i < len(p["mesta"]) else None
        out.append(s if s and s in postoje else tekuca)
    return out


# ----------------------------------------------------------------- slika u mestu

def obradi(izvor, pod: Podesavanja) -> Image.Image:
    """Boja, preset, rotacija - isti lanac kao obrada.pripremi, bez kadriranja.
    Printer nikad ne seče sam (ni beli rub skenera ni prazan rub PDF-a): slika ide na list cela (Mirko, 07.12.2026)."""
    im = ucitaj(izvor, prazna_ivica=False) if not isinstance(izvor, Image.Image) else izvor
    crna, bela = pod.crna, pod.bela
    if crna < 0 or bela < 0:
        crna, bela = auto_nivoi(im)
    im = nivoi(im, crna, bela, pod.zasicenje)
    im = primeni_preset(im, pod)
    return okreni(im, pod)


def odnos_slike(im: Image.Image, pod: Podesavanja) -> float:
    w, h = im.size
    if (pod.rotacija or 0) % 180:
        w, h = h, w
    return w / max(1, h)


def _pozadina(im: Image.Image, w: int, h: int, pod: Podesavanja) -> Image.Image:
    vrsta = getattr(pod, "pozadina_lista", "papir")
    if vrsta == "zamucena":
        s = max(w / im.size[0], h / im.size[1])
        v = im.resize((max(1, round(im.size[0] * s)), max(1, round(im.size[1] * s))), Image.BILINEAR)
        x, y = (v.size[0] - w) // 2, (v.size[1] - h) // 2
        return v.crop((x, y, x + w, y + h)).filter(ImageFilter.GaussianBlur(max(w, h) / 40))
    boja = getattr(pod, "boja_lista", "#FFFFFF") if vrsta == "boja" else "#FFFFFF"
    try:
        c = ImageColor.getrgb(boja)
    except ValueError:
        c = (255, 255, 255)
    return Image.new("RGB", (w, h), c)


def u_mesto(im: Image.Image, w: int, h: int, pod: Podesavanja, uklapanje: str) -> Image.Image:
    """
    Smesti obrađenu sliku u mesto od w x h piksela.
    popuni: pokrije mesto, višak se seče po pomak_x/pomak_y (kao obrada.smesti sa zum=1).
    cela:   cela slika u mestu, ostatak je pozadina lista (papir, boja, zamućena slika).
    """
    W, H = im.size
    if uklapanje == "cela":
        s = min(w / W, h / H)
    else:
        s = max(w / W, h / H)
    nw, nh = max(1, int(round(W * s))), max(1, int(round(H * s)))
    mala = im.resize((nw, nh), Image.LANCZOS)
    out = _pozadina(im, w, h, pod) if (nw < w or nh < h) else Image.new("RGB", (w, h), "white")
    px = min(max(float(pod.pomak_x), 0.0), 1.0)
    py = min(max(float(pod.pomak_y), 0.0), 1.0)
    out.paste(mala, (int(round((w - nw) * px)), int(round((h - nh) * py))))
    return out


def kalibrisi(mesto, lst, faktor: float):
    """Mesto u mm, skalirano oko sredine lista: štampač koji štampa 1 % veće dobije 1 % manje."""
    cx, cy = lst[0] / 2.0, lst[1] / 2.0
    x, y, w, h = mesto
    return [cx + (x - cx) * faktor, cy + (y - cy) * faktor, w * faktor, h * faktor]


def na_uspravan(mesto, lst):
    """Položen list ide u štampač uspravno: mesto se okrene za 90° (vrh lista postaje leva ivica papira)."""
    x, y, w, h = mesto
    return [y, lst[0] - x - w, h, w]


def bez_ivica(p: dict) -> bool:
    return all(v <= 0.0 for v in sredi(p)["margine"])
