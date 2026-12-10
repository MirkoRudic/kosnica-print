"""
Brendovi (1.26.0): zajednička fascikla za sve delove app, na vrhu Biblioteke.
Svaki brend je podfascikla (Ožiljak, CIM, Svratište…). Slika iz podfascikle „Pozadine“
pokriva celu stranu, iz „Paterni“ se ponavlja preko cele strane; ostalo je obična slika.

Pri prvom pokretanju se napravi „Ožiljak“ sa pozadinama i paternima po brend buku
(iste kao u simulaciji Preloma). Postojeći fajlovi se nikad ne prepisuju.
Paterni se čuvaju na 254 dpi = 10 px po mm, pa je veličina pločice tačna u milimetrima.
"""
import math
import os
import random
import uuid

from PIL import Image, ImageDraw

DPI_PATERNA = 254                     # 10 px = 1 mm
PAPIR, KRAFT, GRAFIT, NACRT = (241, 237, 227), (200, 169, 122), (34, 34, 33), (30, 58, 95)
MM_BOJA = (217, 165, 140)


def je_pozadina(put: str) -> bool:
    return any(d.lower() == "pozadine" for d in put.replace("\\", "/").split("/")[:-1])


def je_patern(put: str) -> bool:
    return any(d.lower() == "paterni" for d in put.replace("\\", "/").split("/")[:-1])


def _sum(im: Image.Image, jacina: float, seme: int):
    rnd = random.Random(seme)
    d = ImageDraw.Draw(im, "RGBA")
    w, h = im.size
    for _ in range(w * h // 18):
        a = int(rnd.random() * jacina * 255)
        boja = (60, 40, 20, a) if rnd.random() < .5 else (255, 250, 240, a)
        x, y = rnd.random() * w, rnd.random() * h
        d.rectangle([x, y, x + 1 + rnd.random() * 2, y + 1], fill=boja)


def _mm_mreza(d: ImageDraw.ImageDraw, w: int, h: int, korak: float, tanka, debela):
    i = 0
    while i * korak <= w:
        x = round(i * korak)
        d.rectangle([x, 0, x + (1 if i % 10 == 0 else 0), h], fill=debela if i % 10 == 0 else tanka)
        i += 1
    j = 0
    while j * korak <= h:
        y = round(j * korak)
        d.rectangle([0, y, w, y + (1 if j % 10 == 0 else 0)], fill=debela if j % 10 == 0 else tanka)
        j += 1


def _sace(d: ImageDraw.ImageDraw, w: int, h: int, r: float, boja, debljina: int):
    hw = math.sqrt(3) * r
    red = 0
    y = 0.0
    while y < h + 2 * r:
        x0 = 0 if red % 2 == 0 else hw / 2
        x = x0 - hw
        while x < w + hw:
            tacke = [(x + r * math.cos(math.pi / 6 + k * math.pi / 3), y + r * math.sin(math.pi / 6 + k * math.pi / 3))
                     for k in range(7)]
            d.line(tacke, fill=boja, width=debljina)
            x += hw
        y += 1.5 * r
        red += 1


def pozadine(w: int = 2480, h: int = 3508) -> dict:
    """Pozadine za A4 na 300 dpi (pokrivaju stranu, pa se umanje/iseku po formatu)."""
    out = {}
    im = Image.new("RGB", (w, h), PAPIR); _sum(im, .08, 1); out["Papir"] = im
    im = Image.new("RGB", (w, h), KRAFT); _sum(im, .18, 2)
    d = ImageDraw.Draw(im, "RGBA"); rnd = random.Random(3)
    for _ in range(w * h // 1200):
        a, b = rnd.random() * w, rnd.random() * h
        d.line([a, b, a + rnd.random() * 90 - 45, b + rnd.random() * 90 - 45], fill=(90, 60, 30, 30), width=2)
    out["Kraft"] = im
    gr = Image.linear_gradient("L").resize((w, h)).rotate(-35, expand=False, fillcolor=128)
    im = Image.composite(Image.new("RGB", (w, h), (26, 26, 25)), Image.new("RGB", (w, h), (51, 50, 47)), gr)
    _sum(im, .05, 4); out["Grafit"] = im
    im = Image.new("RGB", (w, h), NACRT); d = ImageDraw.Draw(im, "RGBA")
    _mm_mreza(d, w, h, 300 / 25.4 * 1, (241, 237, 227, 26), (241, 237, 227, 82)); out["Nacrt"] = im
    im = Image.new("RGB", (w, h), PAPIR); d = ImageDraw.Draw(im, "RGBA")
    _mm_mreza(d, w, h, 300 / 25.4 * 1, MM_BOJA + (90,), MM_BOJA + (190,)); out["Mm papir"] = im
    im = Image.new("RGB", (w, h), PAPIR); d = ImageDraw.Draw(im, "RGBA")
    _sace(d, w, h, 300 / 25.4 * 8, (184, 145, 58, 140), 5); out["Saće"] = im
    return out


def paterni() -> dict:
    """Pločice paterna na 254 dpi (10 px/mm), providne, da se slažu preko bilo koje boje."""
    out = {}
    im = Image.new("RGBA", (100, 100), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    _mm_mreza(d, 99, 99, 10, MM_BOJA + (90,), MM_BOJA + (200,)); out["Mm mreža"] = im          # 10 × 10 mm
    r = 40; hw = math.sqrt(3) * r                                                               # saće 8 mm
    im = Image.new("RGBA", (round(hw), round(3 * r)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    _sace(d, im.width, im.height, r, (184, 145, 58, 150), 3); out["Saće"] = im
    im = Image.new("RGBA", (60, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)                     # tačke 6 mm
    for cx, cy in ((15, 15), (45, 45)):
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(34, 34, 33, 115))
    out["Tačke"] = im
    im = Image.new("RGBA", (60, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)                     # pruge 6 mm
    for k in (-60, 0, 60):
        d.line([(k - 10, 70), (k + 70, -10)], fill=(193, 14, 26, 90), width=8)
    out["Pruge"] = im
    im = Image.new("RGBA", (80, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im)                     # šah 4 mm
    d.rectangle([0, 0, 39, 39], fill=(30, 58, 95, 46)); d.rectangle([40, 40, 79, 79], fill=(30, 58, 95, 46))
    out["Kvadrati"] = im
    return out


def pripremi(koren: str) -> None:
    """Napravi fasciklu brendova sa Ožiljkom ako je nema (ništa postojeće se ne dira)."""
    if not koren or os.path.exists(koren):
        return
    oz = os.path.join(koren, "Ožiljak")
    os.makedirs(os.path.join(oz, "Pozadine"), exist_ok=True)
    os.makedirs(os.path.join(oz, "Paterni"), exist_ok=True)
    for ime, im in pozadine().items():
        p = os.path.join(oz, "Pozadine", ime + ".jpg")
        if not os.path.exists(p):
            im.save(p, "JPEG", quality=90, dpi=(300, 300))
    for ime, im in paterni().items():
        p = os.path.join(oz, "Paterni", ime + ".png")
        if not os.path.exists(p):
            im.save(p, "PNG", dpi=(DPI_PATERNA, DPI_PATERNA))


def poplocaj(izvor: str, w_mm: float, h_mm: float, cilj_fascikla: str, dpi: int = 300) -> str:
    """Patern preko cele strane (w × h mm): pločica se ponavlja u svojoj pravoj veličini; vraća putanju PNG-a."""
    with Image.open(izvor) as p0:
        p0.load()
        izv_dpi = (p0.info.get("dpi") or (DPI_PATERNA, DPI_PATERNA))[0] or DPI_PATERNA
        plocica = p0.convert("RGBA")
    k = dpi / float(izv_dpi)
    pw, ph = max(1, round(plocica.width * k)), max(1, round(plocica.height * k))
    if (pw, ph) != plocica.size:
        plocica = plocica.resize((pw, ph), Image.LANCZOS)
    W, H = max(1, round(w_mm / 25.4 * dpi)), max(1, round(h_mm / 25.4 * dpi))
    os.makedirs(cilj_fascikla, exist_ok=True)
    ime = os.path.splitext(os.path.basename(izvor))[0]
    cilj = os.path.join(cilj_fascikla, "%s_patern_%s.png" % (uuid.uuid4().hex[:10], ime))   # svaka strana svoja radna kopija
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for y in range(0, H, ph):
        for x in range(0, W, pw):
            out.alpha_composite(plocica, (x, y))
    out.save(cilj, "PNG", dpi=(dpi, dpi))
    return cilj
