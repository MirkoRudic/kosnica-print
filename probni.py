"""Probni otisak (1.23.0): tekući dizajn bilo kog dela app na običan A4 na Epsonu L18050,
da se na papiru vidi kako izgleda. Nije štampa modula: uvek običan papir, bez maraka i korpe.
Komad stiže kao slika i njegova prava mera u mm; ovde se samo raspoređuje na list."""
from __future__ import annotations

from PIL import Image, ImageDraw

LIST = (210.0, 297.0)
MARGINA = 7.0
RAZMAK = 4.0


DO_IVICE = 3.0     # komad širok kao list (šolja 210 × 100): bez margine i razmaka, sme da pređe list 3 mm (kao tabak Šolje: 3 kom)


def _staje(w: float, h: float, margina: float = MARGINA) -> tuple[int, int]:
    raz, tol = (RAZMAK, 0.0) if margina else (0.0, DO_IVICE)
    uw, uh = LIST[0] - 2 * margina + tol, LIST[1] - 2 * margina + tol
    k = int((uw + raz + 1e-6) // (w + raz)) if w <= uw + 1e-6 else 0
    r = int((uh + raz + 1e-6) // (h + raz)) if h <= uh + 1e-6 else 0
    return k, r


def raspored(w: float, h: float, popuni: bool, umanji: bool = False) -> dict:
    """Mesta komada na uspravnom A4: {"mesta": [[x, y, w, h], ...], "okrenut": bool, "umanjen": bool}.
    Ceo list = najviše komada (uspravno ili okrenuto); inače jedan na sredini. Uvek 1 : 1; komad veći od A4
    (i okrenut) je `vece` i štampa se samo umanjen (`umanji`), posle pitanja."""
    if w >= LIST[0] - 0.5 and h >= LIST[1] - 0.5 and abs(w - LIST[0]) < 1 and abs(h - LIST[1]) < 1:
        return {"mesta": [[0.0, 0.0, LIST[0], LIST[1]]], "okrenut": False, "umanjen": False}   # ceo A4 (Printer)
    # sa marginom, osim kad bez nje staje više (šolja 210 mm je široka kao list: rub štampača odseče malo)
    marg, uspr, okr = max(((m, _staje(w, h, m), _staje(h, w, m)) for m in ((MARGINA, 0.0) if max(w, h) > LIST[0] - 2 * MARGINA else (MARGINA,))),
                          key=lambda x: (max(x[1][0] * x[1][1], x[2][0] * x[2][1]), x[0]))
    n_u, n_o = uspr[0] * uspr[1], okr[0] * okr[1]
    okrenut = n_o > n_u or (n_u == 0 and n_o > 0)
    cw, ch = (h, w) if okrenut else (w, h)
    umanjen = False                              # uvek 1 : 1, nikad se ne umanjuje
    if max(n_u, n_o) == 0:                       # veće od A4 (A3 i više): 1 : 1 ne može; uz `umanji` se smanji da stane
        okrenut = (w > h) != (LIST[0] > LIST[1])
        cw, ch = (h, w) if okrenut else (w, h)
        if umanji:
            k = min(LIST[0] / cw, LIST[1] / ch)
            cw, ch, umanjen = cw * k, ch * k, True
        return {"mesta": [[(LIST[0] - cw) / 2, (LIST[1] - ch) / 2, cw, ch]], "okrenut": okrenut, "umanjen": umanjen,
                "vece": True}
    k, r = _staje(cw, ch, marg)
    if not popuni:
        k, r = 1, 1
    raz = RAZMAK if marg else 0.0
    sirina = k * cw + (k - 1) * raz
    visina = r * ch + (r - 1) * raz
    x0, y0 = (LIST[0] - sirina) / 2, (LIST[1] - visina) / 2
    if not marg:                                   # do ivice: od vrha lista, višak pada na dno (kao tabak Šolje)
        x0, y0 = max(0.0, x0), max(0.0, y0)
    mesta = [[x0 + i * (cw + raz), y0 + j * (ch + raz), cw, ch] for j in range(r) for i in range(k)]
    return {"mesta": mesta, "okrenut": okrenut, "umanjen": umanjen}


def komadi(slika: Image.Image, w: float, h: float, popuni: bool, umanji: bool = False) -> tuple[list, dict]:
    """[(slika, [x, y, w, h] mm), ...] za uspravan A4 i raspored."""
    R = raspored(w, h, popuni, umanji)
    sl = slika.convert("RGB")
    if R["okrenut"]:
        sl = sl.rotate(90, expand=True)
    return [(sl, m) for m in R["mesta"]], R


SIVA = (153, 153, 153)      # kao linije za sečenje na listu šolja (solja.pdf_tabaka, 0.6)


def _linije(d: ImageDraw.ImageDraw, stavke: list, k: float, debljina: int) -> None:
    """Tanke sive linije preko celog lista na svakoj ivici reza (1.37.3); slike idu preko njih,
    pa se linije vide samo u razmacima i na marginama — makazama ili nožem se ide od ivice do ivice."""
    xs = sorted({round(v, 2) for _, (x, y, w, h) in stavke for v in (x, x + w)})
    ys = sorted({round(v, 2) for _, (x, y, w, h) in stavke for v in (y, y + h)})
    W, H = LIST[0] * k, LIST[1] * k
    for x in xs:
        d.line([(x * k, 0), (x * k, H)], fill=SIVA, width=debljina)
    for y in ys:
        d.line([(0, y * k), (W, y * k)], fill=SIVA, width=debljina)


def sa_linijama(stavke: list, dpi: int = 300) -> list:
    """Ceo list kao jedna slika: linije za sečenje pa komadi (za štampu probnog otiska)."""
    k = dpi / 25.4
    im = Image.new("RGB", (round(LIST[0] * k), round(LIST[1] * k)), "white")
    _linije(ImageDraw.Draw(im), stavke, k, max(1, round(0.2 * k)))
    for sl, (x, y, w, h) in stavke:
        im.paste(sl.convert("RGB").resize((max(1, round(w * k)), max(1, round(h * k))), Image.LANCZOS),
                 (round(x * k), round(y * k)))
    return [(im, [0.0, 0.0, LIST[0], LIST[1]])]


def pregled(stavke: list, razmera: float = 2.4) -> Image.Image:
    """List kao slika za prozor pre štampe (iste sive linije za sečenje kao na odštampanom)."""
    W, H = int(LIST[0] * razmera), int(LIST[1] * razmera)
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    if not (len(stavke) == 1 and stavke[0][1] == [0.0, 0.0, LIST[0], LIST[1]]):   # ceo list (Printer): bez linija
        _linije(d, stavke, razmera, 1)
    for sl, (x, y, w, h) in stavke:
        m = sl.copy()
        m.thumbnail((max(1, int(w * razmera)), max(1, int(h * razmera))))
        im.paste(m.resize((max(1, int(w * razmera)), max(1, int(h * razmera)))), (int(x * razmera), int(y * razmera)))
    d.rectangle([0, 0, W - 1, H - 1], outline="#B8AE9C")
    return im


def poledjina(stavke: list, R: dict, naopako: bool = False) -> list:
    """Poleđina istog lista za okretanje po dužoj ivici (kao stranica knjige): mesto se ogleda levo-desno;
    komad okrenut na listu dobija još 180° (osa okretanja ide poprečno na njega). `naopako`: ceo list još 180°
    (štampač/ulaz okreće list drugačije, Podešavanja → Obostrana štampa)."""
    out = []
    for sl, (x, y, w, h) in stavke:
        x = LIST[0] - x - w
        if R.get("okrenut"):
            sl = sl.rotate(180)
        if naopako:
            x, y, sl = LIST[0] - x - w, LIST[1] - y - h, sl.rotate(180)
        out.append((sl, [x, y, w, h]))
    return out
