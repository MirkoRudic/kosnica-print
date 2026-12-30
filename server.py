#!/usr/bin/env python3
"""
Lokalni server za pripremu magneta.

Pregledac samo crta interfejs. Obrada i izvoz rade u ovom procesu,
pa izmedju slike i stampaca nema nikoga ko bi je skalirao.

Pokretanje:   python server.py
Zatim otvori: http://127.0.0.1:8733
"""
from __future__ import annotations

import hashlib
import io
import json
import math
import os
import re
import shutil
import socket
import sys
import threading
import time
import uuid

from flask import (Flask, jsonify, request, send_file, send_from_directory)
from PIL import Image, ImageDraw

import biblioteka
import brendovi
import localguard
import dnevnik
import profili
import tabak
import printer
import solja
import prelom
import probni
import prozor
import version

OVDE_APP = os.path.dirname(os.path.abspath(__file__))
from obrada import (POPUNE, PRESETI, Podesavanja, auto_nivoi, auto_sve, napust,
                    nivoi, obrezi_rub, okreni, primeni_preset, pripremi, smesti,
                    u_png, ucitaj)

OVDE = os.path.dirname(os.path.abspath(__file__))
RADNA = os.path.join(OVDE, "podaci", "slike")
IZLAZ = os.path.join(OVDE, "izlaz")
os.makedirs(RADNA, exist_ok=True)
os.makedirs(IZLAZ, exist_ok=True)

app = Flask(__name__, static_folder=None)


def _tekst_greske(e: BaseException, zamena: str) -> str:
    """L4: naša poruka (ValueError / RuntimeError iz koda app) ide korisniku, tuđ izuzetak samo u dnevnik."""
    tb = e.__traceback__
    while tb and tb.tb_next:
        tb = tb.tb_next
    gde = tb.tb_frame.f_code.co_filename if tb else ""
    if type(e) in (ValueError, RuntimeError) and os.path.dirname(os.path.abspath(gde)) == OVDE:
        return str(e)
    return zamena


def _greska(radnja: str, e: BaseException, zamena: str, kontekst: str = "", kod: int = 500):
    """L4: pun traceback u dnevnik (sa rutom), korisniku kratka poruka."""
    dnevnik.greska(radnja, e, ("%s %s %s" % (request.method, request.path, kontekst)).strip())
    poruka = _tekst_greske(e, zamena)
    return jsonify({"ok": False, "poruka": poruka, "greska": poruka}), kod


@app.errorhandler(Exception)
def _neuhvacena(e):
    """L5: greška koju ruta nije uhvatila ide u dnevnik (pythonw nema stderr), ne kao HTML 500."""
    from werkzeug.exceptions import HTTPException
    if isinstance(e, HTTPException):
        return e
    return _greska("ruta", e, "Nešto nije uspelo. Detalji su u dnevniku.")


RED_FAJL = os.path.join(OVDE, "podaci", "red.json")


_RED_BRAVA = threading.Lock()


def _sacuvaj_red() -> None:
    """Nedavno i podešavanja svake slike preživljavaju restart i ažuriranje (UI16). Atomski upis (F8)."""
    with _RED_BRAVA:
        _upisi_red()


def _upisi_red() -> None:
    put = RED_FAJL
    tmp = put + ".cuva"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            red = list(REDOSLED)
            slike = {i: dict(SLIKE[i]) for i in red if i in SLIKE}  # snimak: druga ruta može da menja SLIKE
            json.dump({"redosled": red, "slike": slike}, f, ensure_ascii=False)
        os.replace(tmp, put)
    except (OSError, TypeError, ValueError, RuntimeError, KeyError) as e:
        dnevnik.greska("red", e, "red slika nije sačuvan")


CUVAJ_U_REDU = 80   # po delu app; Nedavno se ne vidi od 1.20.0, pa red ne sme da raste bez kraja


def _potkresi_red() -> None:
    """Pri startu: najstarije slike preko CUVAJ_U_REDU koje ništa ne koristi (korpa, otvoren
    Prelom/Šolja, mesta Printera) izlaze iz reda; njihove radne kopije zatim briše čišćenje."""
    tekst = ""
    for put in (os.path.join(OVDE, "podaci", "korpa.json"), os.path.join(OVDE, "podaci", "solja.json"),
                os.path.join(OVDE, "podaci", "prelom.json"), os.path.join(OVDE, "podaci", "tabovi.json"),
                profili.FAJL):
        try:
            with open(put, "r", encoding="utf-8") as f:
                tekst += f.read()
        except OSError:
            pass
    po_modulu: dict = {}
    for sid in list(REDOSLED):
        m = SLIKE[sid].get("modul") or "ramic"
        po_modulu[m] = po_modulu.get(m, 0) + 1
        if po_modulu[m] > CUVAJ_U_REDU and sid not in tekst:
            REDOSLED.remove(sid)
            SLIKE.pop(sid, None)


def ucitaj_red() -> None:
    """Pri startu: vrati red slika; radne kopije koje niko ne koristi se brišu (F1)."""
    try:
        with open(RED_FAJL, "r", encoding="utf-8") as f:
            z = json.load(f)
        for i in z.get("redosled", []):
            s = z.get("slike", {}).get(i)
            if s and os.path.isfile(s.get("putanja", "")) and i not in SLIKE:
                p = Podesavanja().__dict__.copy()
                p.update({k: v for k, v in (s.get("pod") or {}).items() if k in p})
                if s.get("modul") in ("prelom", "solja") and p["crna"] < 0 and p["bela"] < 0 \
                        and p["preset"] == "original":
                    p.update(NEUTRALNO)   # pre 1.8.5 editor nije menjao boju slike
                s["pod"] = p
                SLIKE[i] = s
                REDOSLED.append(i)
    except FileNotFoundError:
        pass  # prvi start
    except (OSError, ValueError, AttributeError, TypeError) as e:
        dnevnik.greska("red", e, "red slika nije učitan; radne kopije ostaju")
        try:
            os.replace(RED_FAJL, RED_FAJL + ".pokvaren")
        except OSError as e2:
            dnevnik.greska("red", e2, "pokvaren red.json nije sklonjen")
        return  # bez reda se ne zna šta je višak: ništa se ne briše
    _potkresi_red()
    u_redu = {os.path.abspath(s[k]) for s in SLIKE.values() for k in ("putanja", "original") if s.get(k)}
    for ime in os.listdir(RADNA):
        put = os.path.abspath(os.path.join(RADNA, ime))
        if os.path.isfile(put) and put not in u_redu:
            try:
                os.remove(put)
            except OSError as e:
                dnevnik.greska("red", e, "radna kopija nije obrisana: " + ime)


@app.after_request
def _posle(odg):
    if request.method in ("POST", "DELETE") and request.path.startswith("/api/"):
        _sacuvaj_red()
    # tuđa stranica u okviru: klik u njemu je same-origin, pa ga localguard ne vidi
    odg.headers["X-Frame-Options"] = "DENY"
    odg.headers["Content-Security-Policy"] = "frame-ancestors 'none'"
    return odg


@app.before_request
def _samo_svoj_prozor():
    """F9 (localguard 1.2): tuđ Host (DNS rebinding) i svaki zahtev sa tuđe stranice (CSRF, i GET) se odbijaju."""
    r = localguard.check(request.host, request.method, request.headers.get("Origin"),
                         request.headers.get("Sec-Fetch-Site"))
    if r:
        dnevnik.upisi("odbijen zahtev", f"{request.method} {request.path}: {r}")
        return jsonify(ok=False, error="nedozvoljen zahtev"), 403
SLIKE: dict[str, dict] = {}          # id -> {ime, putanja, pod, priprema}
REDOSLED: list[str] = []             # najnovije prvo
_KES_IZVOR: dict[str, tuple] = {}    # sid -> (kljuc, jpeg bajtovi)
_KES_PRESETA: dict[str, bytes] = {}
_KES_MALA: dict[str, tuple] = {}


def _modul() -> str:
    """Koji deo app pita (zaglavlje X-Modul ili ?modul=): Ramić i Printer imaju svoj red i svoju biblioteku."""
    try:
        m = request.headers.get("X-Modul") or request.args.get("modul")
    except RuntimeError:            # van zahteva (testovi, start)
        m = None
    return m if m in ("printer", "solja", "prelom") else "ramic"


def _red(modul: str | None = None) -> list[str]:
    """Nedavno jednog dela app; slike od pre 1.6.6 nemaju oznaku i pripadaju Ramiću."""
    m = modul or _modul()
    return [i for i in REDOSLED if i in SLIKE and SLIKE[i].get("modul", "ramic") == m]


def _pod(d: dict) -> Podesavanja:
    p = Podesavanja()
    for k, v in (d or {}).items():
        if not hasattr(p, k):
            continue
        tip = type(getattr(p, k))
        try:
            setattr(p, k, (v if tip is bool else tip(v)) if tip is not bool
                    else (v if isinstance(v, bool) else str(v).lower() == "true"))
        except (TypeError, ValueError):
            pass
    return p


def _stanje():
    d = profili.ucitaj()
    return d, profili.ram_iz(d)


def _ne_staje(d: dict, i: int | None = None, lenjir: bool | None = None) -> str | None:
    """Jedna provera za sve što menja ram, tabak ili kalibraciju: poruka ako na list ne staje nijedan magnet."""
    r, t = profili.ram_iz(d, i), d["tabak"]
    if tabak.raspored(r, t, profili.faktor(d), lenjir)["po_tabaku"] >= 1:
        return None
    return ("Ram „%s“ sa napustom ne staje na list %.0f × %.0f mm uz marginu %g mm. "
            "Smanji marginu ili izaberi manji ram." % (r.naziv, t["sirina"], t["visina"], t["ivica"]))


# ----------------------------------------------------------------- interfejs

@app.get("/")
def pocetna():
    return send_from_directory(os.path.join(OVDE, "static"), "index.html")


@app.get("/static/<path:p>")
def statika(p):
    return send_from_directory(os.path.join(OVDE, "static"), p)


# ----------------------------------------------------------------- podaci

@app.get("/api/podaci")
def podaci():
    d, r = _stanje()
    return jsonify({
        "podesavanja": d,
        "ram": {"naziv": r.naziv, "prozor": [r.prozor_s, r.prozor_v],
                "rez": [r.rez_s, r.rez_v], "puna": [r.puna_s, r.puna_v],
                "napust": r.napust, "ostro": r.ostro,
                "preklop": [r.preklop_s, r.preklop_v], "odnos": r.odnos},
        "preseti": [{"kljuc": k, "ime": v[0]} for k, v in PRESETI.items()],
        "raspored": tabak.raspored(r, d["tabak"], profili.faktor(d)),
        "ne_staje": _ne_staje(d),
        "slike": [{"id": i, "ime": SLIKE[i]["ime"], "pod": SLIKE[i]["pod"],
                   "priprema": SLIKE[i].get("priprema"), "bez_pozadine": bool(SLIKE[i].get("original"))}
                  for i in _red()],
        "popune": [{"kljuc": k, "ime": v} for k, v in POPUNE.items()],
        "app": profili.app_iz(d),
    })


@app.post("/api/podaci")
@profili.menja
def sacuvaj_podatke():
    d = request.get_json(force=True, silent=True)
    if not isinstance(d, dict) or "ramovi" not in d:
        return jsonify({"ok": False, "poruka": "Prazna ili nepotpuna podešavanja."}), 400
    try:  # pokvarena podešavanja bi oborila app i pri sledećem startu
        if not isinstance(d["ramovi"], list) or not d["ramovi"]:
            raise TypeError("ramovi")
        profili.ram_iz(d), profili.stampac_iz(d), profili.faktor(d)
        nema = _ne_staje(d)
    except (KeyError, TypeError, ValueError, IndexError, AttributeError) as e:
        return jsonify({"ok": False, "poruka": "Podešavanja nisu ispravna."}), 400
    if nema:
        return jsonify({"ok": False, "poruka": nema}), 400
    profili.sacuvaj(d)
    return jsonify({"ok": True})


@app.post("/api/kalibracija")
@profili.menja
def kalibracija():
    try:
        izm = float((request.get_json(force=True, silent=True) or {}).get("izmereno", 150.0))
    except (TypeError, ValueError):
        izm = 0.0
    d, _ = _stanje()
    L = d["tabak"].get("lenjir_duzina", 150.0)
    st = profili.stampac_iz(d)
    staro = st.get("kalibracija_lista", st.get("kalibracija", 100.0)) / 100.0  # faktor sa kojim je list odštampan
    if not (0.9 * L <= izm <= 1.1 * L):
        return jsonify({"ok": False, "poruka": "Izmereno %.1f mm je predaleko od %.0f mm. Izmeri lenjir na "
                        "kontrolnom listu ponovo." % (izm, L)}), 400
    # Kontrolni list je odštampan sa trenutnim faktorom, pa nova mera ispravlja stari faktor, ne zamenjuje ga
    # (pre 1.5.0 je svaka druga kalibracija vraćala grešku).
    st.setdefault("kalibracija_lista", round(staro * 100.0, 2))  # list odštampan pre 1.5.0: ova osnova važi i za sledeći upis
    f = round(staro * profili.iz_merenja(izm, L), 2)
    if not (85.0 <= f <= 115.0):
        return jsonify({"ok": False, "poruka": "Ukupna ispravka bi bila %.1f %%. Odštampaj novi kontrolni list "
                        "i izmeri njega." % f}), 400
    profili.stampac_iz(d)["kalibracija"] = f
    nema = _ne_staje(d)
    if nema:
        return jsonify({"ok": False, "poruka": nema}), 400
    profili.sacuvaj(d)
    dnevnik.upisi("kalibracija", "izmereno %.1f mm" % izm, faktor=round(f, 3))
    return jsonify({"ok": True, "faktor": f})


# ----------------------------------------------------------------- slike

MALA_STRANA = 1400          # na toliko se smanji izvor za sve preglede


def _mala(sid: str, cela: bool = False) -> Image.Image:
    """
    Smanjena kopija izvorne slike, drzi se u memoriji.

    Svi pregledi (editor, prsten, trake preklopa, tabak) rade nad njom, a ne
    nad fajlom od nekoliko hiljada piksela. Bez ovoga svaka promena popune
    znaci ponovo citanje, nivoe i Gaussian blur nad punom slikom - otuda je
    osvezavanje trajalo sekundama.
    """
    s = SLIKE[sid]
    kljuc = (s["putanja"], s["pod"].get("obrezi_rub"), cela)   # cela: Printer, bez ikakvog sečenja
    pogodak = _KES_MALA.get((sid, cela))
    if pogodak and pogodak[0] == kljuc:
        return pogodak[1]
    im = ucitaj(s["putanja"], prazna_ivica=not cela)
    if s["pod"].get("obrezi_rub") and not cela:
        im = obrezi_rub(im)
    if max(im.size) > MALA_STRANA:
        im = im.copy()
        im.thumbnail((MALA_STRANA, MALA_STRANA), Image.LANCZOS)
    if len(_KES_MALA) > 12:
        _KES_MALA.clear()
    _KES_MALA[(sid, cela)] = (kljuc, im)
    return im


NEUTRALNO = {"crna": 0.0, "bela": 255.0, "zasicenje": 1.0, "jasnoca": 0, "preset": "original"}


def boja_i_preset(im: Image.Image, p: Podesavanja) -> Image.Image:
    """Nivoi, zasicenje, pa preset - isti lanac kao u obradi."""
    crna, bela = p.crna, p.bela
    if crna < 0 or bela < 0:
        crna, bela = auto_nivoi(im)
    im = nivoi(im, crna, bela, p.zasicenje)
    return primeni_preset(im, p)


def _upisi(ime: str, putanja: str, pod: dict | None = None,
           izvor_biblioteke: str | None = None) -> dict:
    """Ubaci sliku u red, uvek na vrh."""
    sid = uuid.uuid4().hex[:10]
    p = Podesavanja().__dict__.copy()
    try:
        p["obrezi_rub"] = bool(profili.app_iz(profili.ucitaj()).get("obrezi_rub", False))
    except Exception:
        pass
    if pod:
        p.update({k: v for k, v in pod.items() if k in p})
    if not pod:
        p.update(NEUTRALNO)           # nova slika je netaknuta (original) u svim delovima, dok Boja ne kaže drugačije
    SLIKE[sid] = {"ime": ime, "putanja": putanja, "pod": p,
                  "priprema": izvor_biblioteke, "modul": _modul()}
    REDOSLED.insert(0, sid)
    return {"id": sid, "ime": ime, "pod": p, "priprema": izvor_biblioteke}


@app.post("/api/uvoz")
def uvoz():
    """
    Prima bilo koji format koji umemo da otvorimo, ukljucujuci PDF sken.
    Novouvezena slika ide na vrh reda i postaje tekuca.
    """
    dodate, odbijene = [], []
    for f in request.files.getlist("fajl"):
        if not f.filename:
            continue
        ime = os.path.basename(f.filename)
        sid = uuid.uuid4().hex[:10]
        put = os.path.join(RADNA, sid + "_" + ime)
        f.save(put)
        try:
            im = ucitaj(put)                 # pravi test: da li se otvara
            if min(im.size) < 8:
                raise ValueError("slika je premala")
        except Exception as e:
            try:
                os.remove(put)
            except OSError:
                pass
            dnevnik.greska("uvoz", e, ime)
            odbijene.append({"ime": ime, "razlog": _tekst_greske(e, "fajl nije slika ili je oštećen")})
            continue
        dodate.append(_upisi(ime, put))
        dnevnik.upisi("uvoz", ime, piksela="%dx%d" % im.size)
    for o in odbijene:
        dnevnik.upisi("uvoz", "odbijen " + o["ime"], razlog=o["razlog"])
    return jsonify({"dodate": dodate, "odbijene": odbijene})


@app.get("/api/izvor/<sid>")
def izvor(sid):
    """
    Slika sa sredjenom bojom, ali BEZ kadriranja - podloga za editor.
    Kadriranje se crta u pregledacu, pa je pomeranje trenutno.
    """
    if sid not in SLIKE:
        return jsonify({"greska": "nema te slike"}), 404
    s = SLIKE[sid]
    p = _pod(s["pod"])
    sirina = max(200, min(2000, int(request.args.get("w", 1100))))
    cela = request.args.get("cela") == "1"          # Printer: bez sečenja ruba
    kljuc = (s["putanja"], p.crna, p.bela, p.zasicenje, p.jasnoca, p.preset,
             p.jacina_preseta, p.obrezi_rub, p.rotacija, p.ogledalo, sirina, cela)
    pogodak = _KES_IZVOR.get((sid, cela))
    if pogodak and pogodak[0] == kljuc:
        podaci = pogodak[1]
    else:
        im = _mala(sid, cela)
        im = boja_i_preset(im, p)
        im = okreni(im, p)            # rotacija i ogledalo se vide i u editoru
        if im.size[0] > sirina:
            im = im.resize((sirina, max(1, round(im.size[1] * sirina / im.size[0]))),
                           Image.LANCZOS)
        b = io.BytesIO()
        im.save(b, "JPEG", quality=88)
        podaci = b.getvalue()
        _KES_IZVOR[(sid, cela)] = (kljuc, podaci)
    odg = send_file(io.BytesIO(podaci), mimetype="image/jpeg")
    odg.headers["Cache-Control"] = "no-store"
    return odg


@app.post("/api/auto/<sid>")
def auto(sid):
    """Jedno dugme koje sredi sliku: nivoi, zasicenje i lokalni kontrast."""
    if sid not in SLIKE:
        return jsonify({"greska": "nema te slike"}), 404
    s = SLIKE[sid]
    im = ucitaj(s["putanja"])
    if s["pod"].get("obrezi_rub"):
        im = obrezi_rub(im)
    if max(im.size) > 1400:                 # dovoljno za procenu, a brzo
        im = im.copy()
        im.thumbnail((1400, 1400))
    pred = auto_sve(im)
    s["pod"].update(pred)
    dnevnik.upisi("auto", s["ime"], **pred)
    _KES_IZVOR.pop((sid, False), None); _KES_IZVOR.pop((sid, True), None)
    return jsonify({"ok": True, "pod": s["pod"], "predlog": pred})


@app.post("/api/podesi/<sid>")
def podesi(sid):
    if sid not in SLIKE:
        return jsonify({"greska": "nema te slike"}), 404
    novo = request.get_json(force=True, silent=True) or {}
    staro = dict(SLIKE[sid]["pod"])
    SLIKE[sid]["pod"].update(novo)
    promene = {k: v for k, v in SLIKE[sid]["pod"].items() if staro.get(k) != v}
    if promene:
        dnevnik.upisi("podesi", SLIKE[sid]["ime"],
                      **{k: v for k, v in list(promene.items())[:6]})
    _KES_IZVOR.pop((sid, False), None); _KES_IZVOR.pop((sid, True), None)
    return jsonify({"ok": True, "pod": SLIKE[sid]["pod"]})


@app.delete("/api/slika/<sid>")
def obrisi(sid):
    s = SLIKE.pop(sid, None)
    _KES_IZVOR.pop((sid, False), None); _KES_IZVOR.pop((sid, True), None)
    if sid in REDOSLED:
        REDOSLED.remove(sid)
    if s:
        dnevnik.upisi("ukloni", s["ime"])
    for k in ("putanja", "original"):
        if s and s.get(k) and os.path.exists(s[k]) and RADNA in os.path.abspath(s[k]):
            try:
                os.remove(s[k])
            except OSError:
                pass
    return jsonify({"ok": True})


# ------------------------------------------------------------- probni otisak (1.23.0)
def _probni_stavke(modul: str, sid: str | None, popuni: bool, umanji: bool = False,
                   strana: str = "lice") -> tuple[list, dict]:
    """Tekući dizajn dela app kao komad prave mere, raspoređen na uspravan A4 (probni.raspored).
    Prelom sa poleđinom (1.30.3): `strana="ledja"` daje poleđinu za isti list, okretanje po dužoj ivici."""
    if modul in ("prelom", "solja"):
        d = _solja_dizajn() if modul == "solja" else _prelom_dok()
        if strana == "ledja":
            if modul != "prelom" or not prelom.ima_ledja(d):
                raise ValueError("Priprema nema poleđinu.")
            sl = prelom.iscrtaj(prelom.pdf_komada(d, _prelom_slika, "ledja"), 300)[0]
        else:
            sl = prelom.iscrtaj(prelom.pdf_komada(d, _prelom_slika), 300)[0]
        n, W, H = d["napust"], d["format"]["w"], d["format"]["h"]
        if n:                                    # gotov komad, bez napusta (A4 letak staje na A4)
            kx, ky = sl.width / (W + 2 * n), sl.height / (H + 2 * n)
            sl = sl.crop((round(n * kx), round(n * ky), round((n + W) * kx), round((n + H) * ky)))
        stavke, R = probni.komadi(sl, W, H, popuni, umanji)
        if strana == "ledja":
            stavke = probni.poledjina(stavke, R, bool(profili.app_iz(profili.ucitaj()).get("ledja_180")))
        return stavke, R
    if modul == "printer":
        ids, sid2 = _printer_ids({"sid": sid})
        pp, listovi = _printer_listovi(ids, sid2)
        if not listovi:
            raise ValueError("Nema slike na listu.")
        (R, gotove), = _printer_slike(pp, listovi[:1], dpi=300)
        W, H = R["list"]
        im = Image.new("RGB", (int(W / 25.4 * 300), int(H / 25.4 * 300)), "white")
        for sl, m in gotove:
            im.paste(sl.resize((max(1, int(m[2] / 25.4 * 300)), max(1, int(m[3] / 25.4 * 300)))),
                     (int(m[0] / 25.4 * 300), int(m[1] / 25.4 * 300)))
        if W > H:
            im, W, H = im.rotate(90, expand=True), H, W
        return [(im, [0.0, 0.0, W, H])], {"mesta": [[0, 0, W, H]], "okrenut": False, "umanjen": False}
    if sid not in SLIKE:
        raise ValueError("Nema slike na radnom stolu.")
    d = profili.ucitaj()
    r = profili.ram_iz(d)
    p = _pod(SLIKE[sid]["pod"])
    p.dpi = 300
    im, _ = pripremi(SLIKE[sid]["putanja"], r, p)
    # 1.37.2: kao Prelom — probni je gotov komad bez napusta, ivica slike = linija reza (nije bilo markera)
    n, W, H = r.napust, r.puna_s, r.puna_v
    if n:
        kx, ky = im.width / W, im.height / H
        im = im.crop((round(n * kx), round(n * ky), round((W - n) * kx), round((H - n) * ky)))
    return probni.komadi(im, W - 2 * n, H - 2 * n, popuni, umanji)


@app.get("/api/probni/pregled")
def probni_pregled():
    """List probnog otiska kao slika, za prozor pre štampe."""
    try:
        stavke, R = _probni_stavke(_modul(), request.args.get("sid"), request.args.get("popuni") == "1",
                                   request.args.get("umanji") == "1", request.args.get("strana") or "lice")
    except ValueError as e:
        return jsonify({"ok": False, "poruka": str(e)}), 400
    ledja = False
    if _modul() == "prelom":
        try:
            ledja = prelom.ima_ledja(_prelom_dok())
        except Exception:
            pass
    b = io.BytesIO()
    probni.pregled([(sl.copy().reduce(4) if max(sl.size) > 1600 else sl, m) for sl, m in stavke]).save(b, "PNG")
    odg = send_file(io.BytesIO(b.getvalue()), mimetype="image/png")
    odg.headers["Cache-Control"] = "no-store"
    odg.headers["X-Komada"] = str(len(stavke))
    odg.headers["X-Vece"] = "1" if R.get("vece") else "0"
    odg.headers["X-Ledja"] = "1" if ledja else "0"
    return odg


@app.post("/api/probni")
def probni_stampaj():
    """Probni otisak na običnom papiru, na Ramićevom štampaču (L18050), sa njegovom kalibracijom."""
    try:
        import stampa_win
    except ImportError:
        return jsonify({"ok": False, "poruka": "Štampa radi samo na Windowsu, na mašini sa štampačem."}), 501
    t = request.get_json(force=True, silent=True) or {}
    modul = _modul()
    t0 = time.time()
    try:
        stavke, R = _probni_stavke(modul, t.get("sid"), bool(t.get("popuni")), bool(t.get("umanji")),
                                   "ledja" if t.get("strana") == "ledja" else "lice")
    except ValueError as e:
        return jsonify({"ok": False, "poruka": str(e)}), 400
    if R.get("vece") and not R.get("umanjen"):
        return jsonify({"ok": False, "vece": True, "poruka": "Veće od A4."}), 400
    d = profili.ucitaj()
    ime, _, ulaz = _cilj(d)
    if _je_solja_stampac(d, ime):
        return jsonify({"ok": False, "poruka": "%s je štampač za šolje (sublimaciona boja). Izaberi drugi štampač." % ime}), 400
    f = profili.faktor(d)
    if modul != "printer":
        stavke = probni.sa_linijama(stavke)        # sive linije za sečenje kao na šolji (1.37.3)
    strana = [(sl, printer.kalibrisi(m, probni.LIST, f)) for sl, m in stavke]
    try:
        izv = stampa_win.odstampaj_listove([strana], stampac=ime, medij=1, ulaz=ulaz,
                                           probno=bool(t.get("probno")), naziv="Košnica Print - probni otisak")
    except Exception as e:
        return _greska("stampa", e, "Štampa nije uspela. Detalji su u dnevniku.", "probni otisak, %s na %s" % (modul, ime))
    izv["ok"] = True
    dnevnik.upisi("stampa", "probni otisak: %s, %d kom, %s" % (modul, len(stavke), ime),
                  sekundi_ukupno=round(time.time() - t0, 1), sekundi_slanje=izv.get("sekundi_slanje"))
    return jsonify(izv)


@app.post("/api/slika/<sid>/duplikat")
def slika_duplikat(sid):
    """Nova slika sa istom slikom i podešavanjima (za varijante iste slike); radne kopije se kopiraju,
    da brisanje jedne ne obriše drugu."""
    s = SLIKE.get(sid)
    if not s:
        return jsonify({"ok": False, "poruka": "Nema te slike."}), 404

    def kopija(put):
        if put and RADNA in os.path.abspath(put) and os.path.isfile(put):
            nov = os.path.join(RADNA, uuid.uuid4().hex[:10] + os.path.splitext(put)[1])
            shutil.copy2(put, nov)
            return nov
        return put
    ime, nast = os.path.splitext(s["ime"])
    nova = _upisi(ime + " (kopija)" + nast, kopija(s["putanja"]), dict(s["pod"]), s.get("priprema"))
    x = SLIKE[nova["id"]]
    if s.get("original"):
        x["original"] = kopija(s["original"])
    _sacuvaj_red()
    dnevnik.upisi("duplikat", s["ime"])
    nova["bez_pozadine"] = bool(x.get("original"))
    return jsonify({"ok": True, "slika": nova})


# ------------------------------------------------------------- pozadina (1.18.0)
MODELI = os.path.join(OVDE, "podaci", "modeli")
REMBG_MODEL = "isnet-general-use"
_REMBG: dict = {}
_REMBG_BRAVA = threading.Lock()


def ukloni_pozadinu(izvor: str, cilj: str) -> None:
    """AI odvajanje predmeta od pozadine (rembg, lokalno); rezultat je PNG sa providnošću, iste mere."""
    os.makedirs(MODELI, exist_ok=True)
    os.environ.setdefault("U2NET_HOME", MODELI)
    for ime in ("stdout", "stderr"):          # pythonw nema konzolu, a preuzimanje modela piše napredak
        if getattr(sys, ime) is None:
            setattr(sys, ime, open(os.devnull, "w", encoding="utf-8"))
    from rembg import new_session, remove          # tek kad zatreba: onnxruntime je težak
    with _REMBG_BRAVA:
        if "s" not in _REMBG:
            _REMBG["s"] = new_session(REMBG_MODEL)
        out = remove(ucitaj(izvor), session=_REMBG["s"])
    out.save(cilj, "PNG")


def _zaboravi_kes(sid: str) -> None:
    for k in list(_KES_IZVOR):
        if k == sid or (isinstance(k, tuple) and k[0] == sid):
            _KES_IZVOR.pop(k, None)
    _KES_MALA.pop((sid, False), None); _KES_MALA.pop((sid, True), None)
    _KES_SOLJA.pop(sid, None); _KES_OBOJENA.pop(sid, None)
    for k in [k for k in _KES_PRESETA if k.startswith(sid + ":")]:
        _KES_PRESETA.pop(k, None)               # sličice preseta i popune


@app.post("/api/slika/<sid>/pozadina")
def slika_pozadina(sid):
    """Ukloni pozadinu (nova radna kopija PNG) ili vrati original."""
    s = SLIKE.get(sid)
    if not s:
        return jsonify({"ok": False, "poruka": "Nema te slike."}), 404
    ukloni = bool((request.get_json(force=True, silent=True) or {}).get("ukloni", True))
    if ukloni and not s.get("original"):
        cilj = os.path.join(RADNA, sid + "_bez_pozadine_" + uuid.uuid4().hex[:6] + ".png")
        try:
            ukloni_pozadinu(s["putanja"], cilj)
        except ImportError as e:
            dnevnik.greska("pozadina", e, "rembg nije instaliran")
            return jsonify({"ok": False, "poruka": "Nedostaje paket za uklanjanje pozadine (rembg). "
                            "Ažuriraj app iz Podešavanja → Verzija, pa probaj ponovo."})
        except Exception as e:
            dnevnik.greska("pozadina", e, "uklanjanje pozadine " + s["ime"])
            try:
                os.remove(cilj)
            except OSError:
                pass
            prvi = not os.listdir(MODELI) if os.path.isdir(MODELI) else True
            return jsonify({"ok": False, "poruka": ("Model za uklanjanje pozadine nije preuzet — proveri internet "
                            "(prvi put se skida oko 170 MB)." if prvi else "Pozadina nije uklonjena. Detalji su u dnevniku.")})
        s["original"], s["putanja"] = s["putanja"], cilj
        dnevnik.upisi("pozadina", "uklonjena " + s["ime"])
    elif not ukloni and s.get("original"):
        tek = s["putanja"]
        s["putanja"] = s.pop("original")
        if RADNA in os.path.abspath(tek):
            try:
                os.remove(tek)
            except OSError:
                pass
        dnevnik.upisi("pozadina", "vraćena " + s["ime"])
    _zaboravi_kes(sid)
    _sacuvaj_red()
    return jsonify({"ok": True, "bez_pozadine": bool(s.get("original"))})


def otisak(sid, ram, dpi=150, izvor=None):
    """Gotov otisak (jezgro + napust) nad smanjenom kopijom - brzo, za preglede."""
    p = _pod(SLIKE[sid]["pod"])
    p.dpi = dpi
    im = izvor if izvor is not None else _mala(sid)
    im = okreni(boja_i_preset(im, p), p)
    px = lambda mm: int(round(mm * dpi / 25.4))
    jezgro = smesti(im, px(ram.prozor_s), px(ram.prozor_v), p)
    return napust(jezgro, ram, dpi, p.popuna, p.boja_popune)


@app.get("/api/pregled/<sid>")
def pregled(sid):
    if sid not in SLIKE:
        return jsonify({"greska": "nema te slike"}), 404
    d, r = _stanje()
    dpi = max(40, min(400, int(request.args.get("dpi", 150))))
    im = otisak(sid, r, dpi)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=88)
    odg = send_file(io.BytesIO(b.getvalue()), mimetype="image/jpeg")
    odg.headers["Cache-Control"] = "no-store"
    return odg


# ----------------------------------------------------------------- izlaz

@app.post("/api/pdf")
def pdf():
    telo = request.get_json(force=True, silent=True) or {}
    redosled = telo.get("ids") or list(SLIKE.keys())
    kopija = max(1, int(telo.get("kopija", 1)))
    if not redosled:
        return jsonify({"greska": "nema slika"}), 400

    d, r = _stanje()
    f = profili.faktor(d)
    lenjir = bool(telo.get("lenjir", d["tabak"].get("lenjir", True)))
    nema = _ne_staje(d, lenjir=lenjir)
    if nema:
        return jsonify({"ok": False, "poruka": nema, "greska": nema}), 400
    slike = []
    for sid in redosled:
        if sid not in SLIKE:
            continue
        p = _pod(SLIKE[sid]["pod"])
        im, _ = pripremi(SLIKE[sid]["putanja"], r, p)
        slike.extend([im] * kopija)

    ime = "magneti_%s.pdf" % time.strftime("%Y%m%d_%H%M%S")
    put = os.path.join(IZLAZ, ime)
    info = tabak.slozi_pdf(slike, r, d["tabak"], put, faktor=f, lenjir=lenjir)
    info["ime"] = ime
    return jsonify(info)


@profili.menja
def _zapamti_kontrolni(d):
    """Faktor kojim je kontrolni list odštampan: od njega se računa upisana mera (ponovljen upis = isti faktor)."""
    d2 = profili.ucitaj()
    profili.stampac_iz(d2, d.get("izabrani_stampac"))["kalibracija_lista"] = profili.stampac_iz(d).get("kalibracija", 100.0)
    profili.sacuvaj(d2)


@app.post("/api/kontrolni")
def kontrolni():
    d, r = _stanje()
    ime = "kalibracija.pdf"
    put = tabak.kontrolni_list(r, d["tabak"], os.path.join(IZLAZ, ime),
                               faktor=profili.faktor(d))
    _zapamti_kontrolni(d)
    return jsonify({"ime": ime, "putanja": put})


_VIDEO_ODREDISTA: dict = {}


def _izbor_fajla(naslov: str, pocetak: str, ime: str) -> tuple[str | None, str | None]:
    """Sistemski prozor „Sačuvaj kao“ -> (putanja ili None ako je otkazano, greška)."""
    rezultat = {}

    def dijalog():
        try:
            import tkinter
            from tkinter import filedialog
            k = tkinter.Tk()
            k.withdraw()
            k.attributes("-topmost", True)
            p = filedialog.asksaveasfilename(title=naslov, initialdir=pocetak, initialfile=ime,
                                             defaultextension=".mp4", filetypes=[("MP4 video", "*.mp4")])
            k.destroy()
            rezultat["put"] = p or None
        except Exception as e:
            dnevnik.greska("dijalog", e, naslov)
            rezultat["greska"] = "Prozor za izbor nije otvoren. Detalji su u dnevniku."

    n = threading.Thread(target=dijalog)
    n.start()
    n.join(timeout=300)
    return rezultat.get("put"), rezultat.get("greska")


@app.post("/api/solja/video/odrediste")
def solja_video_odrediste():
    """Pre pravljenja videa: gde da se sačuva (predlog: ime pripreme, poslednja fascikla videa ili Desktop)."""
    t = request.get_json(force=True, silent=True) or {}
    ime = biblioteka._bezbedno(str(t.get("ime") or "Šolja - pregled"))[:120] + ".mp4"
    a = profili.app_iz(profili.ucitaj())
    pocetak = a.get("video_fascikla") if a.get("video_fascikla") and os.path.isdir(a["video_fascikla"]) else _desktop()
    put, greska = _izbor_fajla("Sačuvaj video za pregled", pocetak, ime)
    if greska:
        dnevnik.upisi("solja video", "izbor mesta nije uspeo", razlog=greska)
        return jsonify({"ok": False, "poruka": "Sistemski prozor za čuvanje nije dostupan; video ide u izlaz."})
    if not put:
        return jsonify({"ok": False, "otkazano": True})
    put = os.path.normpath(put)
    if not put.lower().endswith(".mp4"):
        put += ".mp4"
    with profili.BRAVA:
        d = profili.ucitaj()
        profili.app_iz(d)["video_fascikla"] = os.path.dirname(put)
        profili.sacuvaj(d)
    k = uuid.uuid4().hex[:12]
    _VIDEO_ODREDISTA[k] = put
    return jsonify({"ok": True, "kljuc": k, "put": put})


@app.post("/api/solja/video")
def solja_video():
    """Video šolje za pregled (pravi ga pregledač iz 3D pogleda): na izabrano mesto, inače u izlaz."""
    tip = (request.content_type or "").lower()
    nast = ".mp4" if "mp4" in tip else ".webm" if "webm" in tip else None
    podaci = request.get_data()
    if not nast or not podaci or len(podaci) > 200 * 1024 * 1024:
        return jsonify({"ok": False, "poruka": "Video nije snimljen."}), 400
    put = _VIDEO_ODREDISTA.pop(request.args.get("k") or "", None)
    if put:
        put = os.path.splitext(put)[0] + nast
        try:
            with open(put, "wb") as f:
                f.write(podaci)
            dnevnik.upisi("solja video", put, bajtova=len(podaci))
            return jsonify({"ok": True, "put": put})
        except OSError as e:
            dnevnik.greska("solja video", e, "upis u " + put)
    ime = "solja_pregled_%s%s" % (time.strftime("%Y%m%d_%H%M%S"), nast)
    os.makedirs(IZLAZ, exist_ok=True)
    with open(os.path.join(IZLAZ, ime), "wb") as f:
        f.write(podaci)
    dnevnik.upisi("solja video", ime, bajtova=len(podaci))
    return jsonify({"ok": True, "ime": ime})


@app.get("/api/preuzmi/<ime>")
def preuzmi(ime):
    return send_from_directory(IZLAZ, ime, as_attachment=True)


@app.post("/api/ugasi")
def ugasi():
    """Gasi server iz interfejsa, da korisnik ne mora da trazi prozor.
    {"ostavi_prozor": true}: restart posle azuriranja (V2), prozor ostaje i sam se ponovo ucita."""
    ostavi = bool((request.get_json(force=True, silent=True) or {}).get("ostavi_prozor"))

    def kasnije():
        time.sleep(0.4)
        dnevnik.upisi("gasenje", "restart" if ostavi else "dugme Ugasi")
        if not ostavi:
            prozor.zatvori()
        os._exit(0)
    threading.Thread(target=kasnije, daemon=True).start()
    return jsonify({"ok": True})


def _cilj(d):
    """Koji Windows stampac i sa kojim papirom."""
    import stampa_win
    s = profili.stampac_iz(d)
    ime = s.get("sistemsko_ime")
    if not ime:
        meta = [p["ime"] for p in stampa_win.lista_stampaca()
                if "L18050" in p["ime"].upper()]
        ime = meta[0] if meta else stampa_win.podrazumevani()
    return ime, s.get("medij"), s.get("ulaz")


@app.get("/api/stampaci")
def stampaci():
    """Spisak stampaca i, za izabranog, tipovi papira koje drajver nudi."""
    try:
        import stampa_win
    except ImportError:
        return jsonify({"ok": False, "poruka": "Štampa nije dostupna na ovoj mašini."}), 501
    d, _ = _stanje()
    ime, medij, ulaz = _cilj(d)
    try:
        return jsonify({"ok": True, "izabrani": ime,
                        "bez_ivica": stampa_win.papir_bez_ivica(ime) is not None,
                        "stampaci": stampa_win.lista_stampaca(),
                        "papiri": stampa_win.tipovi_papira(ime),
                        "ulazi": stampa_win.izvori_papira(ime),
                        "medij": medij, "ulaz": ulaz, "drajveri": _drajveri_za(ime)})
    except Exception as e:
        return _greska("stampac", e, "Štampač nije pročitan. Detalji su u dnevniku.", ime)


def _kljuc_drajvera(ime: str, medij) -> str:
    return "%s|%d" % (ime, int(medij))


def _zapamceno_drajver(ime: str, medij: int):
    return (profili.ucitaj().get("drajveri") or {}).get(_kljuc_drajvera(ime, medij))


def _drajveri_za(ime: str) -> list:
    return sorted(int(k.rsplit("|", 1)[1]) for k in (profili.ucitaj().get("drajveri") or {})
                  if k.rsplit("|", 1)[0] == ime)


try:                                    # 1.39.0: štampa (Ramić, Prelom, Printer, probni) uzima zapamćeno za papir
    import stampa_win as _sw
    _sw.ZAPAMCENO = _zapamceno_drajver
except Exception:
    pass


@app.post("/api/stampac/drajver")
def stampac_drajver():
    """Epsonov prozor za izabrani štampač i papir (kao kod šolja): kvalitet i ostalo što se iz koda
    ne može nametnuti zapamti se za taj papir. `zaboravi` briše zapamćeno."""
    try:
        import stampa_win
    except ImportError:
        return jsonify({"ok": False, "poruka": "Štampa radi samo na Windowsu."}), 501
    t = request.get_json(force=True, silent=True) or {}
    ime = (t.get("stampac") or "").strip()
    try:
        medij = int(t.get("medij"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "poruka": "Prvo izaberi papir."}), 400
    if not ime:
        return jsonify({"ok": False, "poruka": "Prvo izaberi štampač."}), 400
    if _je_solja_stampac(profili.ucitaj(), ime):
        return jsonify({"ok": False, "poruka": "Za štampač šolja drajver se podešava u Šolji."}), 400
    k = _kljuc_drajvera(ime, medij)
    if t.get("stanje"):
        return jsonify({"ok": True, "drajveri": _drajveri_za(ime)})
    if t.get("zaboravi"):
        with profili.BRAVA:
            d = profili.ucitaj(); (d.setdefault("drajveri", {})).pop(k, None); profili.sacuvaj(d)
        return jsonify({"ok": True, "drajveri": _drajveri_za(ime)})
    try:
        staro = _zapamceno_drajver(ime, medij) or stampa_win.pocetno(ime, medij)
        z = stampa_win.zapamti_podesavanja(ime, staro)
    except Exception as e:
        return _greska("stampac", e, "Podešavanja drajvera nisu zapamćena. Detalji su u dnevniku.", "drajver " + ime)
    if z is None:
        return jsonify({"ok": False, "otkazano": True})
    uz = (z.get("polja") or {}).get("MediaType")
    with profili.BRAVA:
        d = profili.ucitaj()
        d.setdefault("drajveri", {})[k] = z
        profili.sacuvaj(d)
    dnevnik.upisi("stampac", "zapamćena podešavanja drajvera", stampac=ime, medij=medij, u_prozoru=uz)
    return jsonify({"ok": True, "drajveri": _drajveri_za(ime),
                    "drugi_papir": bool(uz) and int(uz) != medij})


@app.post("/api/stampac")
@profili.menja
def podesi_stampac():
    """Pamti izbor stampaca, tipa papira i ulaza."""
    t = request.get_json(force=True, silent=True) or {}
    d, _ = _stanje()
    s = profili.stampac_iz(d)
    if "sistemsko_ime" in t:
        s["sistemsko_ime"] = t["sistemsko_ime"] or None
    if "medij" in t:
        s["medij"] = int(t["medij"]) if t["medij"] else None
    if "ulaz" in t:
        s["ulaz"] = int(t["ulaz"]) if t["ulaz"] else None
    if "papir" in t:
        s["papir"] = t["papir"]
    profili.sacuvaj(d)
    dnevnik.upisi("stampac", s.get("sistemsko_ime") or "", papir=s.get("papir"),
                  medij=s.get("medij"), ulaz=s.get("ulaz"))
    return jsonify({"ok": True, "stampac": s})


@app.post("/api/kontrolni_stampa")
def kontrolni_stampa():
    try:
        import stampa_win
    except ImportError:
        return jsonify({"ok": False, "poruka": "Štampa nije dostupna na ovoj mašini."}), 501
    d, r = _stanje()
    ime, medij, ulaz = _cilj(d)
    if _je_solja_stampac(d, ime):
        return jsonify({"ok": False, "poruka": "%s je štampač za šolje (sublimaciona boja). Izaberi drugi štampač." % ime}), 400
    try:
        izv = stampa_win.odstampaj_kontrolni(r, d["tabak"], profili.faktor(d), ime,
                                             medij=medij, ulaz=ulaz)
        _zapamti_kontrolni(d)
        izv["ok"] = True
        return jsonify(izv)
    except Exception as e:
        return _greska("stampa", e, "Štampa nije uspela. Detalji su u dnevniku.", "kontrolni list na " + ime)


def _otisci(ids, kopija, ram):
    """Pripremljene slike za slaganje na tabak, redom kojim su trazene."""
    out = []
    for sid in ids:
        if sid not in SLIKE:
            continue
        im, _ = pripremi(SLIKE[sid]["putanja"], ram, _pod(SLIKE[sid]["pod"]))
        out.extend([im] * max(1, int(kopija)))
    return out


@app.post("/api/pre_stampe")
def pre_stampe():
    """Šta će se odštampati - za prozor potvrde pre slanja na štampač."""
    t = request.get_json(force=True, silent=True) or {}
    d, r = _stanje()
    ids = [s for s in (t.get("ids") or _red("ramic")) if s in SLIKE]
    kopija = max(1, int(t.get("kopija", 1)))
    f = profili.faktor(d)
    rasp = tabak.raspored(r, d["tabak"], f, bool(t.get("lenjir", d["tabak"].get("lenjir", True))))
    ukupno = len(ids) * kopija
    po = rasp["po_tabaku"]                          # 0 kad ništa ne staje
    try:
        import stampa_win
        s = profili.stampac_iz(d)
        ime, medij, ulaz = _cilj(d)
        if _je_solja_stampac(d, ime):
            return jsonify({"ok": False, "poruka": "%s je štampač za šolje (sublimaciona boja). Izaberi drugi štampač." % ime}), 400
        papiri = {p["sifra"]: p["ime"] for p in stampa_win.tipovi_papira(ime)}
        papir = papiri.get(medij, "kako je podešeno u drajveru")
        dostupna = True
    except Exception:
        ime, papir, dostupna = "—", "—", False
    return jsonify({"ok": True, "slika": len(ids), "kopija": kopija,
                    "otisaka": ukupno if po else 0, "po_tabaku": po,
                    "tabaka": max(1, math.ceil(ukupno / po)) if po else 0,
                    "stampac": ime, "papir": papir, "stampa_moguca": dostupna})


@app.post("/api/stampaj")
def stampaj():
    try:
        import stampa_win
    except ImportError:
        return jsonify({
            "ok": False,
            "poruka": "Štampa radi samo na Windowsu, na mašini sa štampačem."
        }), 501
    t = request.get_json(force=True, silent=True) or {}
    d, r = _stanje()
    ids = [s for s in (t.get("ids") or _red("ramic")) if s in SLIKE]
    if not ids:
        return jsonify({"ok": False, "poruka": "Nijedna slika nije izabrana."}), 400
    kopija = max(1, int(t.get("kopija", 1)))
    lenjir = bool(t.get("lenjir", d["tabak"].get("lenjir", True)))
    f = profili.faktor(d)
    nema = _ne_staje(d, lenjir=lenjir)
    if nema:
        return jsonify({"ok": False, "poruka": nema}), 400
    ime, medij, ulaz = _cilj(d)
    if _je_solja_stampac(d, ime):
        return jsonify({"ok": False, "poruka": "%s je štampač za šolje (sublimaciona boja). Izaberi drugi štampač." % ime}), 400
    t0 = time.time()
    try:
        slike = _otisci(ids, kopija, r)
        t1 = time.time()
        rasp = tabak.raspored(r, d["tabak"], f, lenjir)
        izv = stampa_win.odstampaj_tabake(slike, r, d["tabak"], rasp, f, stampac=ime,
                                          lenjir=lenjir, probno=bool(t.get("probno")),
                                          medij=medij, ulaz=ulaz)
    except Exception as e:
        return _greska("stampa", e, "Štampa nije uspela. Detalji su u dnevniku.", "%d slika na %s" % (len(ids), ime))
    izv["ok"] = True
    dnevnik.upisi("stampa", "ramić: %d otisaka na %d tabaka, %s" %
                  (len(slike), izv.get("tabaka", 1), ime),
                  sekundi_ukupno=round(time.time() - t0, 1), sekundi_priprema=round(t1 - t0, 1))
    return jsonify(izv)


# ------------------------------------------------------------- preseti

def _izabrana() -> str | None:
    """Slika koju korisnik gleda (?sid=), inače prva iz reda (C4: ranije uvek prva)."""
    sid = request.args.get("sid")
    if sid in SLIKE:
        return sid
    return next(iter(_red()), None)


def _na_stolu() -> str | None:
    """Slika na radnom stolu (?sid=); bez nje None — sličice tada pokazuju uzorak, ne sliku iz pamćenja."""
    sid = request.args.get("sid")
    return sid if sid in SLIKE else None


def _uzorak(prvi: str | None = None) -> Image.Image:
    """Slika na kojoj se prikazuju preseti: slika sa stola, inače ugrađeni uzorak (prazan sto, Mirko 10.12.2026)."""
    for sid in ([prvi] if prvi else []):
        if sid in SLIKE and os.path.isfile(SLIKE[sid]["putanja"]):
            try:
                im = _mala(sid).copy()  # smanjena kopija iz keša, ne ponovno čitanje celog fajla
                im.thumbnail((420, 420))
                return im
            except Exception:
                continue
    p = os.path.join(OVDE, "static", "uzorak.jpg")
    if os.path.isfile(p):
        im = ucitaj(p)
        im.thumbnail((420, 420))
        return im
    return Image.new("RGB", (240, 170), (200, 190, 180))


@app.get("/api/popuna_slika/<kljuc>")
def popuna_slika(kljuc):
    """
    Uvecana ivica otiska za dati nacin popune, da se vidi sta ide ispod
    lajsne. Secemo levu ivicu: pola prozora, pa ceo preklop i napust.
    """
    if kljuc not in POPUNE:
        return jsonify({"greska": "nema te popune"}), 404
    d, r = _stanje()
    sid = _na_stolu()
    boja = (SLIKE[sid]["pod"].get("boja_popune") if sid else None) or "#FFFFFF"
    oznaka = "%s:%s:%s:%s" % (sid or "uzorak", kljuc, boja, r.naziv)
    if oznaka not in _KES_PRESETA:
        try:
            if sid:
                p = _pod(SLIKE[sid]["pod"])
                mala = _mala(sid)
            else:
                p = Podesavanja()
                mala = ucitaj(os.path.join(OVDE, "static", "uzorak.jpg"))
            p.popuna, p.boja_popune, p.dpi = kljuc, boja, 110
            mala = okreni(boja_i_preset(mala, p), p)
            px = lambda mm: int(round(mm * p.dpi / 25.4))
            jezgro = smesti(mala, px(r.prozor_s), px(r.prozor_v), p)
            puna = napust(jezgro, r, p.dpi, kljuc, boja)
        except Exception as e:
            return _greska("prsten", e, "Slika nije napravljena. Detalji su u dnevniku.")
        w, h = puna.size
        rub = h * (r.napust + r.preklop_v) / r.puna_v        # napust + preklop, u px
        visina = max(8, int(rub * 2.4))
        isecak = puna.crop((0, 0, w, min(h, visina)))
        s = 360.0 / isecak.size[0]
        isecak = isecak.resize((360, max(6, int(isecak.size[1] * s))), Image.LANCZOS)
        crt = ImageDraw.Draw(isecak)
        y = rub * s                                          # gde pocinje prozor
        crt.line([0, y, 360, y], fill=(255, 253, 248), width=2)
        b = io.BytesIO()
        isecak.save(b, "JPEG", quality=86)
        if len(_KES_PRESETA) > 40:
            _KES_PRESETA.clear()
        _KES_PRESETA[oznaka] = b.getvalue()
    odg = send_file(io.BytesIO(_KES_PRESETA[oznaka]), mimetype="image/jpeg")
    odg.headers["Cache-Control"] = "no-store"
    return odg


@app.get("/api/preset_slika/<kljuc>")
def preset_slika(kljuc):
    """Slicica jednog preseta. Kesira se dok se red ne promeni."""
    if kljuc not in PRESETI:
        return jsonify({"greska": "nema tog preseta"}), 404
    sid = _na_stolu()
    oznaka = (sid or "uzorak") + ":" + kljuc
    if oznaka not in _KES_PRESETA:
        im = PRESETI[kljuc][1](_uzorak(sid))
        b = io.BytesIO()
        im.convert("RGB").save(b, "JPEG", quality=84)
        if len(_KES_PRESETA) > 40:
            _KES_PRESETA.clear()
        _KES_PRESETA[oznaka] = b.getvalue()
    odg = send_file(io.BytesIO(_KES_PRESETA[oznaka]), mimetype="image/jpeg")
    odg.headers["Cache-Control"] = "no-store"
    return odg


# ------------------------------------------------------------- ramovi

@app.post("/api/ram")
@profili.menja
def sacuvaj_ram():
    """Dodaj nov ram ili prepisi postojeci. `indeks` = -1 znaci nov."""
    t = request.get_json(force=True, silent=True) or {}
    d = profili.ucitaj()
    try:
        nov = {
            "naziv": (t.get("naziv") or "Bez naziva").strip()[:60],
            "prozor_s": float(t["prozor_s"]), "prozor_v": float(t["prozor_v"]),
            "rez_s": float(t["rez_s"]), "rez_v": float(t["rez_v"]),
            "napust": float(t.get("napust", 3.0)),
            "ostro": float(t.get("ostro", 1.5)),
            "beleska": (t.get("beleska") or "").strip()[:400],
        }
    except (KeyError, TypeError, ValueError):
        return jsonify({"ok": False, "poruka": "Nedostaje neka mera."}), 400
    for k in ("prozor_s", "prozor_v", "rez_s", "rez_v"):
        if not (5.0 <= nov[k] <= 400.0):
            return jsonify({"ok": False,
                            "poruka": "Mera %s = %.2f mm nije razumna." % (k, nov[k])}), 400
    if nov["rez_s"] <= nov["prozor_s"] or nov["rez_v"] <= nov["prozor_v"]:
        return jsonify({"ok": False,
                        "poruka": "Rez mora biti veći od prozora, inače nema preklopa."}), 400

    i = int(t.get("indeks", -1))
    if 0 <= i < len(d["ramovi"]):
        d["ramovi"][i] = nov
    else:
        d["ramovi"].append(nov)
        i = len(d["ramovi"]) - 1
    nema = _ne_staje(d, i)                          # i kad se menja ram koji nije izabran
    if nema:
        return jsonify({"ok": False, "poruka": nema}), 400
    if t.get("izaberi", True):
        d["izabrani_ram"] = i
    profili.sacuvaj(d)
    dnevnik.upisi("ram", "sačuvan " + nov["naziv"],
                  prozor="%.2fx%.2f" % (nov["prozor_s"], nov["prozor_v"]),
                  rez="%.2fx%.2f" % (nov["rez_s"], nov["rez_v"]))
    return jsonify({"ok": True, "indeks": i, "ramovi": d["ramovi"],
                    "izabrani_ram": d["izabrani_ram"]})


@app.post("/api/izaberi_ram/<int:i>")
@profili.menja
def izaberi_ram(i):
    d = profili.ucitaj()
    if not (0 <= i < len(d["ramovi"])):
        return jsonify({"ok": False, "poruka": "Nema tog rama."}), 404
    d["izabrani_ram"] = i
    nema = _ne_staje(d)
    if nema:
        return jsonify({"ok": False, "poruka": nema}), 400
    profili.sacuvaj(d)
    dnevnik.upisi("ram", "izabran " + d["ramovi"][i].get("naziv", "?"))
    return jsonify({"ok": True, "izabrani_ram": i})


@app.delete("/api/ram/<int:i>")
@profili.menja
def obrisi_ram(i):
    d = profili.ucitaj()
    if len(d["ramovi"]) <= 1:
        return jsonify({"ok": False, "poruka": "Mora ostati bar jedan ram."}), 400
    if not (0 <= i < len(d["ramovi"])):
        return jsonify({"ok": False, "poruka": "Nema tog rama."}), 404
    obrisan = d["ramovi"].pop(i)
    if i < d["izabrani_ram"]:                       # izabrani ram ostaje izabran i kad se spisak pomeri
        d["izabrani_ram"] -= 1
    d["izabrani_ram"] = min(d["izabrani_ram"], len(d["ramovi"]) - 1)
    nema = _ne_staje(d)
    if nema:
        return jsonify({"ok": False, "poruka": "Posle brisanja bi bio izabran drugi ram. " + nema}), 400
    profili.sacuvaj(d)
    dnevnik.upisi("ram", "obrisan " + obrisan.get("naziv", "?"))
    return jsonify({"ok": True, "ramovi": d["ramovi"], "izabrani_ram": d["izabrani_ram"]})


@app.post("/api/stl")
def iz_stl():
    """Izmeri otvor iz STL fajla i predloži mere rama."""
    f = request.files.get("fajl")
    if not f or not f.filename:
        return jsonify({"ok": False, "poruka": "Nije poslat fajl."}), 400
    put = os.path.join(IZLAZ, "mera_" + uuid.uuid4().hex[:8] + ".stl")
    f.save(put)
    try:
        import stl_mere
        d = profili.ucitaj()
        a = profili.app_iz(d)
        izv = stl_mere.izmeri(put, skupljanje=float(a.get("skupljanje", 0.7)))
        izv["ok"] = True
        izv["ime"] = os.path.basename(f.filename)
        if not izv.get("predlog", {}).get("prozor"):
            izv["ok"] = False
            izv["poruka"] = ("U modelu nije nađen pravougaoni otvor na sredini. "
                             "Unesi mere ručno.")
        return jsonify(izv)
    except Exception as e:
        return _greska("stl", e, "Ne mogu da pročitam STL.", kod=400)
    finally:
        try:
            os.remove(put)
        except OSError:
            pass


# ------------------------------------------------------------- podesavanja

@app.post("/api/app")
@profili.menja
def podesi_app():
    t = request.get_json(force=True, silent=True) or {}
    d = profili.ucitaj()
    a = profili.app_iz(d)
    for k in ("tema", "biblioteka", "biblioteka_printer", "biblioteka_solja", "biblioteka_prelom", "brendovi", "omiljeno", "ledja_180", "svi_papiri", "obrezi_rub",
              "skupljanje", "modul"):
        if k == "modul" and t.get(k) not in ("ramic", "printer", "prelom", "magneti", "solja"):
            continue
        if k in t:
            a[k] = t[k]
    nov = dict(d["tabak"], **{k: t[k] for k in ("ivica", "razmak", "lenjir", "lenjir_duzina", "marke") if k in t})
    if nov != d["tabak"]:                           # tema i fascikle se čuvaju i kad u starom profilu ništa ne staje
        nema = _ne_staje(dict(d, tabak=nov))
        if nema:
            return jsonify({"ok": False, "poruka": nema}), 400
        d["tabak"] = nov
    profili.sacuvaj(d)
    dnevnik.upisi("podesavanja", "", **{k: v for k, v in t.items() if not k.startswith("biblioteka")})
    return jsonify({"ok": True, "app": a, "tabak": d["tabak"]})


# ------------------------------------------------------------- dnevnik

@app.get("/api/dnevnik")
def citaj_dnevnik():
    a = request.args
    return jsonify({
        "ok": True,
        "redovi": dnevnik.procitaj(dana=int(a.get("dana", 2)),
                                   samo_greske=a.get("greske") == "1",
                                   trazi=(a.get("trazi") or "").strip() or None,
                                   koliko=int(a.get("koliko", 800))),
        "mb": dnevnik.velicina_mb(),
        "fajlova": dnevnik.broj_fajlova()})


@app.delete("/api/dnevnik")
def obrisi_dnevnik():
    """Brise samo fajlove starije od N dana; dnevnik se ne brise ceo (L1)."""
    n = dnevnik.obrisi_starije(int(request.args.get("stariji_od", 30)))
    return jsonify({"ok": True, "obrisano": n, "mb": dnevnik.velicina_mb(),
                    "fajlova": dnevnik.broj_fajlova()})


@app.post("/api/prikazi")
def prikazi():
    """Drugi start (prečica dok app radi) dovodi sopstveni prozor napred."""
    if prozor.VLASTITI["da"]:
        prozor.appwindow.show()
        return jsonify({"ok": True})
    return jsonify({"ok": False})


@app.get("/health")
def health():
    """P2: potvrda da na ovom portu stoji ova aplikacija (pid i version za version.js, V3)."""
    return jsonify({"app": version.APP_NAME, "verzija": version.VERSION, "version": version.VERSION,
                    "pid": os.getpid(), "oznaka": version.label()})


# ------------------------------------------------------------- azuriranje (V2, V3)

def _git_spreman():
    import update
    return os.path.isdir(os.path.join(OVDE_APP, ".git")) and bool(update.git_exe())


@app.get("/api/update")
def azuriranje_stanje():
    if not _git_spreman():
        return jsonify({"ok": False, "error": "Ažuriranje nije podešeno na ovom računaru."})
    import update
    return jsonify(update.status(version.VERSION))


@app.post("/api/update")
def azuriranje():
    if not _git_spreman():
        return jsonify({"ok": False, "error": "Ažuriranje nije podešeno na ovom računaru."})
    import update
    r = update.apply(version.VERSION)
    return jsonify({"ok": r.get("ok"), "changed": r.get("changed"),
                    "error": None if r.get("ok") else "Ažuriranje nije uspelo (detalji u dnevniku)."})


# ------------------------------------------------------------- izbor fascikle

def _izbor_fascikle(naslov: str, pocetak: str | None) -> tuple[str | None, str | None]:
    """Sistemski prozor za izbor fascikle -> (putanja ili None ako je otkazano, greška)."""
    rezultat = {}

    def dijalog():
        try:
            import tkinter
            from tkinter import filedialog
            k = tkinter.Tk()
            k.withdraw()
            k.attributes("-topmost", True)
            p = filedialog.askdirectory(title=naslov, initialdir=pocetak or os.path.expanduser("~"))
            k.destroy()
            rezultat["put"] = p or None
        except Exception as e:
            dnevnik.greska("dijalog", e, naslov)
            rezultat["greska"] = "Prozor za izbor nije otvoren. Detalji su u dnevniku."

    n = threading.Thread(target=dijalog)
    n.start()
    n.join(timeout=180)
    return rezultat.get("put"), rezultat.get("greska")


@app.post("/api/izaberi_fasciklu")
def izaberi_fasciklu():
    """
    Otvori sistemski prozor za izbor fascikle. Radi zato sto server zivi
    na istoj masini kao i korisnik; da je na mrezi, ovo ne bi imalo smisla.
    """
    za = request.args.get("za")
    if za == "brendovi":
        put, greska = _izbor_fascikle("Izaberi fasciklu sa brendovima",
                                      profili.app_iz(profili.ucitaj()).get("brendovi"))
    elif za == "omiljeno":
        put, greska = _izbor_fascikle("Izaberi fasciklu Omiljeno", _omiljeno())
    else:
        put, greska = _izbor_fascikle("Izaberi fasciklu sa finalima",
                                      _koren(za if za in ("printer", "solja", "prelom") else "ramic"))
    if greska:
        dnevnik.upisi("biblioteka", "izbor fascikle nije uspeo", razlog=greska)
        return jsonify({"ok": False, "poruka":
                        "Sistemski izbor fascikle nije dostupan, upiši putanju ručno."}), 501
    if not put:
        return jsonify({"ok": False, "otkazano": True})
    return jsonify({"ok": True, "putanja": os.path.normpath(put)})


def uvezi_fasciklu_u(izvor: str, koren: str) -> dict:
    """
    Kopiraj slike iz fascikle (i podfascikli) u biblioteku, pod istim imenom.
    Original se ne dira; ime koje već postoji dobija „ (2)“, „ (3)“...
    """
    izvor, koren = os.path.abspath(izvor), os.path.abspath(koren)
    if not os.path.isdir(izvor):
        raise ValueError("Fascikla ne postoji.")
    try:
        zajedno = os.path.commonpath([izvor, koren]) in (izvor, koren)
    except ValueError:                      # različiti diskovi (C: i D:)
        zajedno = False
    if zajedno:
        raise ValueError("Ta fascikla je već deo biblioteke (ili biblioteka nje).")
    osnova = os.path.basename(izvor.rstrip("\\/")) or "Uvezeno"
    cilj, i = os.path.join(koren, osnova), 2
    while os.path.exists(cilj):
        cilj, i = os.path.join(koren, "%s (%d)" % (osnova, i)), i + 1
    n = 0
    for gde, fascikle, fajlovi in os.walk(izvor):
        fascikle[:] = sorted(f for f in fascikle if not f.startswith("."))
        for ime in sorted(fajlovi):
            if os.path.splitext(ime)[1].lower() not in SLIKOVNI:
                continue
            dest = os.path.join(cilj, os.path.relpath(gde, izvor), ime)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copy2(os.path.join(gde, ime), dest)
            n += 1
    os.makedirs(cilj, exist_ok=True)
    return {"ime": os.path.basename(cilj), "put": os.path.basename(cilj), "slika": n}


@app.post("/api/biblioteka/uvezi_fasciklu")
def biblioteka_uvezi_fasciklu():
    """Plus u Biblioteci: izaberi fasciklu na računaru, njene slike se kopiraju u biblioteku."""
    put, greska = _izbor_fascikle("Dodaj fasciklu u omiljene", _desktop())
    if greska:
        dnevnik.upisi("biblioteka", "izbor fascikle nije uspeo", razlog=greska)
        return jsonify({"ok": False, "poruka": "Sistemski izbor fascikle nije dostupan."}), 501
    if not put:
        return jsonify({"ok": False, "otkazano": True})
    # 1.25.0: „+“ više ne kopira fasciklu u finale, nego je dodaje u omiljene (Mirko, 10.12.2026)
    pun = os.path.abspath(put)
    with profili.BRAVA:
        d = profili.ucitaj()
        a = profili.app_iz(d)
        a["omiljene"][SVI] = [p for p in _om_lista(a) if _kljuc_puta(p) != _kljuc_puta(pun)] + [pun]
        profili.sacuvaj(d)
    dnevnik.upisi("biblioteka", "omiljena " + pun)
    return jsonify({"ok": True, "ime": os.path.basename(pun.rstrip("\\/")) or pun})


# ------------------------------------------------------------- biblioteka

SLIKOVNI = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp", ".webp", ".heic", ".pdf"}


DESKTOP = "@desktop"   # putanja u biblioteci koja počinje ovim ide na Desktop (Biblioteka kao Explorer, 1.21.0)
OMILJENA = "@om-"      # @om-<ključ>/... = omiljena fascikla tekućeg dela app (zvezdica u Biblioteci, 1.24.0)
BREND = "@brend"      # @brend/... = zajednička fascikla brendova (Ožiljak, CIM, Svratište…), ista za sve delove app (1.26.0)
OMILJENO = "@omiljeno"  # @omiljeno/... = fascikla Omiljeno na vrhu biblioteke: kopije omiljenih slika, ista za sve delove (1.37.0)
APS = "@abs:"          # @abs:<puna putanja>/... = bilo gde na računaru (diskovi, prečice sa Desktopa, 1.25.0)


def _diskovi() -> list:
    """Diskovi računara za drvo „Ovaj računar“ (Windows: slova sa imenom diska)."""
    if sys.platform != "win32":
        return [{"ime": "/", "put": "/"}]
    out = []
    for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        koren = c + ":\\"
        if not os.path.exists(koren):
            continue
        ime = c + ":"
        try:
            import win32api
            oznaka = win32api.GetVolumeInformation(koren)[0]
            if oznaka:
                ime = "%s (%s)" % (oznaka, ime)
        except Exception:        # disk bez oznake ili nedostupan (CD bez diska): samo slovo
            pass
        out.append({"ime": ime, "put": koren})
    return out


def _lnk_cilj(p: str) -> str | None:
    """Kuda vodi Windows prečica (.lnk), npr. fascikla Google Drive-a na Desktopu; None ako se ne zna."""
    if sys.platform != "win32":
        return None
    try:
        import pythoncom
        import win32com.client
        pythoncom.CoInitialize()
        return win32com.client.Dispatch("WScript.Shell").CreateShortcut(p).TargetPath or None
    except Exception as e:
        dnevnik.greska("biblioteka", e, "prečica " + p)
        return None


SVI = "*"     # 1.36.3: omiljene su iste za sve delove app (Mirko, 15.12.2026); ključ u app.omiljene


def _om_lista(a: dict) -> list:
    """Zajednički spisak omiljenih; prvi put se prepiše Šoljin (kako ga je Mirko sredio), inače spoj svih."""
    om = a.setdefault("omiljene", {})
    if SVI not in om:
        l = list(om.get("solja") or [])
        for m, x in om.items():
            if m != "solja":
                l += [p for p in (x or []) if _kljuc_puta(p) not in {_kljuc_puta(q) for q in l}]
        om[SVI] = l
    return om[SVI]


def _omiljene() -> list:
    """Omiljene fascikle (pune putanje), redom kako su dodate — iste u svim delovima app."""
    return list(_om_lista(profili.app_iz(profili.ucitaj())))


def _kljuc_omiljene(p: str) -> str:
    return hashlib.sha1(_kljuc_puta(p).encode("utf-8")).hexdigest()[:10]


def _desktop() -> str:
    """Desktop korisnika (na Windows-u iz registra: može biti i na OneDrive-u)."""
    if sys.platform == "win32":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders") as k:
                p = os.path.expandvars(winreg.QueryValueEx(k, "Desktop")[0])
                if os.path.isdir(p):
                    return p
        except OSError:
            pass
    p = os.path.join(os.path.expanduser("~"), "Desktop")
    return p if os.path.isdir(p) else os.path.expanduser("~")


def _unutar(koren: str, rel: str) -> str:
    """Sprečava izlazak iz fascikle biblioteke preko ../ . `@desktop/...` = Desktop."""
    r = (rel or "").replace("\\", "/")
    if r == DESKTOP or r.startswith(DESKTOP + "/"):
        koren = _desktop()
        rel = r[len(DESKTOP):].lstrip("/")
    elif r == BREND or r.startswith(BREND + "/"):
        koren = _brendovi()
        rel = r[len(BREND):].lstrip("/")
    elif r == OMILJENO or r.startswith(OMILJENO + "/"):
        koren = _omiljeno()
        rel = r[len(OMILJENO):].lstrip("/")
    elif r.startswith(APS):
        ostatak = r[len(APS):]
        if not ostatak.strip("/\\"):          # prazno bi bilo radni folder app (os.path.abspath("")) — nikad
            raise ValueError("prazna putanja")
        if re.fullmatch(r"[A-Za-z]:", ostatak):   # „C:“ bez kose crte je tekući folder na C:, ne disk
            ostatak += "/"
        return os.path.abspath(ostatak)
    elif r.startswith(OMILJENA):
        kljuc, _, rel = r[len(OMILJENA):].partition("/")
        koren = next((p for p in _omiljene() if _kljuc_omiljene(p) == kljuc), None)
        if not koren:
            raise ValueError("nema te omiljene fascikle")
    k = os.path.abspath(koren)
    pun = os.path.abspath(os.path.join(k, rel or ""))
    if os.path.commonpath([k, pun]) != k:  # ne startswith: "Foto Ramići stare" počinje sa "Foto Ramići"
        raise ValueError("izlazak iz biblioteke")
    return pun


def _brendovi() -> str:
    """Fascikla brendova; pri prvom korišćenju se napravi sa Ožiljkom (pozadine i paterni po brend buku)."""
    k = profili.app_iz(profili.ucitaj()).get("brendovi") or ""
    try:
        brendovi.pripremi(k)
    except Exception as e:
        dnevnik.greska("biblioteka", e, "fascikla brendova " + k)
    return k


def _omiljeno() -> str:
    """Fascikla Omiljeno (1.37.0): na Google Drive-u („My Drive\\Košnica Omiljeno“) da je ista na svim računarima,
    bez Drive-a u Documents. Prvi put se upiše u podešavanja, posle se menja u Podešavanja → Biblioteka."""
    d = profili.ucitaj()
    a = profili.app_iz(d)
    k = a.get("omiljeno")
    if not k:
        md = _moj_disk()
        k = os.path.join(md, "Košnica Omiljeno") if md else biblioteka.podrazumevana_fascikla("Košnica Omiljeno")
        with profili.BRAVA:
            d = profili.ucitaj(); profili.app_iz(d)["omiljeno"] = k; profili.sacuvaj(d)
    try:
        os.makedirs(k, exist_ok=True)
    except OSError as e:
        dnevnik.greska("biblioteka", e, "fascikla Omiljeno " + k)
    return k


def _otisak(p: str):
    try:
        return (os.path.basename(p).lower(), os.path.getsize(p))
    except OSError:
        return None


def _u_omiljenom() -> set:
    """Ime + veličina svake slike u Omiljenom (sa podfasciklama): po tome original dobija punu zvezdicu."""
    k, out = _omiljeno(), set()
    for kor, _, fajlovi in os.walk(k):
        for f in fajlovi:
            if os.path.splitext(f)[1].lower() in SLIKOVNI:
                o = _otisak(os.path.join(kor, f))
                if o:
                    out.add(o)
    return out


def _moj_disk() -> str | None:
    """Google Drive za računar: „My Drive“ na disku Google Drive-a (G: ili drugo slovo)."""
    if sys.platform != "win32":
        return None
    for d in _diskovi():
        for ime in ("My Drive", "Moj disk", "Moja disk jedinica"):
            p = os.path.join(d["put"], ime)
            if os.path.isdir(p):
                return p
    return None


def _kljuc_puta(p: str) -> str:
    return os.path.normcase(os.path.normpath(os.path.abspath(p)))


def _sklonjene() -> set:
    """Fascikle sklonjene iz prikaza biblioteke (na disku ostaju)."""
    return {_kljuc_puta(p) for p in (profili.app_iz(profili.ucitaj()).get("sklonjene") or [])}


@app.post("/api/biblioteka/skloni")
@profili.menja
def biblioteka_skloni():
    """Skloni fasciklu iz prikaza biblioteke; ništa se ne briše."""
    t = request.get_json(force=True, silent=True) or {}
    rel = (t.get("put") or "").strip("/\\")
    if not rel or rel == DESKTOP:
        return jsonify({"ok": False, "poruka": "Koren biblioteke se ne sklanja."}), 400
    try:
        pun = _unutar(_koren(), rel)
    except ValueError:
        return jsonify({"ok": False, "poruka": "Nedozvoljena putanja."}), 400
    d = profili.ucitaj()
    a = profili.app_iz(d)
    lista = [p for p in (a.get("sklonjene") or []) if _kljuc_puta(p) != _kljuc_puta(pun)]
    a["sklonjene"] = lista + [pun]
    profili.sacuvaj(d)
    dnevnik.upisi("biblioteka", "sklonjena iz prikaza " + rel)
    return jsonify({"ok": True})


@app.get("/api/biblioteka/omiljene")
def biblioteka_omiljene():
    """Omiljene fascikle tekućeg dela, za drvo odmah ispod fascikle sa finalima."""
    out = [{"ime": os.path.basename(p.rstrip("\\/")) or p, "put": OMILJENA + _kljuc_omiljene(p), "pun": p,
            "postoji": os.path.isdir(p)} for p in _omiljene()]
    return jsonify({"ok": True, "omiljene": out})


@app.post("/api/biblioteka/omiljena")
@profili.menja
def biblioteka_omiljena():
    """Zvezdica: dodaj fasciklu u omiljene ili je skloni iz njih (na disku se ništa ne menja)."""
    t = request.get_json(force=True, silent=True) or {}
    try:
        pun = _unutar(_koren(), (t.get("put") or "").strip("/\\"))
    except ValueError:
        return jsonify({"ok": False, "poruka": "Nedozvoljena putanja."}), 400
    if not os.path.isdir(pun):
        return jsonify({"ok": False, "poruka": "Fascikla ne postoji."}), 404
    d = profili.ucitaj()
    a = profili.app_iz(d)
    lista = [p for p in _om_lista(a) if _kljuc_puta(p) != _kljuc_puta(pun)]
    if t.get("dodaj"):
        lista.append(pun)
    a["omiljene"][SVI] = lista
    profili.sacuvaj(d)
    dnevnik.upisi("biblioteka", ("omiljena " if t.get("dodaj") else "nije više omiljena ") + pun)
    return jsonify({"ok": True})


@app.post("/api/biblioteka/omiljena_slika")
def biblioteka_omiljena_slika():
    """Zvezdica na slici (1.37.0): kopija ide u koren Omiljenog; original ostaje gde je.
    Ista slika (ime + veličina) se ne kopira dvaput; drugo sadržaje istog imena dobija „ (2)“."""
    t = request.get_json(force=True, silent=True) or {}
    try:
        izvor = _unutar(_koren(), t.get("put") or "")
    except ValueError:
        return jsonify({"ok": False, "poruka": "Nedozvoljena putanja."}), 400
    if not os.path.isfile(izvor) or os.path.splitext(izvor)[1].lower() not in SLIKOVNI:
        return jsonify({"ok": False, "poruka": "Toga više nema na disku."}), 404
    if _otisak(izvor) in _u_omiljenom():
        return jsonify({"ok": True, "vec": True})
    k = _omiljeno()
    osn, nast = os.path.splitext(os.path.basename(izvor))
    cilj, i = os.path.join(k, osn + nast), 2
    while os.path.exists(cilj):
        cilj, i = os.path.join(k, f"{osn} ({i}){nast}"), i + 1
    try:
        shutil.copy2(izvor, cilj)
    except OSError as e:
        dnevnik.greska("biblioteka", e, "kopija u Omiljeno " + izvor)
        return jsonify({"ok": False, "poruka": "Kopiranje u Omiljeno nije uspelo."}), 500
    dnevnik.upisi("biblioteka", "u Omiljeno " + izvor + " → " + cilj)
    return jsonify({"ok": True, "ime": os.path.basename(cilj)})


@app.post("/api/biblioteka/nova_fascikla")
def biblioteka_nova_fascikla():
    """Nova fascikla u biblioteci (pravi se i na disku, vidi se u Exploreru)."""
    t = request.get_json(force=True, silent=True) or {}
    ime = biblioteka._bezbedno(t.get("ime") or "")
    if not (t.get("ime") or "").strip():
        return jsonify({"ok": False, "poruka": "Upiši ime fascikle."}), 400
    try:
        gde = _unutar(_koren(), (t.get("put") or "").strip("/\\"))
    except ValueError:
        return jsonify({"ok": False, "poruka": "Nedozvoljena putanja."}), 400
    if not _u_finalima(gde, i_koren=True):
        return jsonify({"ok": False, "poruka": "Nova fascikla se pravi samo u fascikli sa finalima."}), 400
    nova = os.path.join(gde, ime)
    if os.path.exists(nova):
        return jsonify({"ok": False, "poruka": "Fascikla „%s“ već postoji." % ime}), 409
    try:
        os.makedirs(nova)
    except OSError as e:
        dnevnik.greska("biblioteka", e, "nova fascikla " + nova)
        return jsonify({"ok": False, "poruka": "Fascikla nije napravljena."}), 500
    dnevnik.upisi("biblioteka", "nova fascikla " + nova)
    return jsonify({"ok": True, "ime": ime})


def _sistemska(ime: str, p: str) -> bool:
    if ime.startswith((".", "$", "~$")) or ime.lower() in ("desktop.ini", "thumbs.db", "system volume information"):
        return True
    if sys.platform == "win32":
        try:
            return bool(os.stat(p, follow_symlinks=False).st_file_attributes & 0x6)   # HIDDEN | SYSTEM
        except OSError:
            return True
    return False


@app.get("/api/biblioteka/diskovi")
def biblioteka_diskovi():
    md = _moj_disk()
    br = _brendovi()
    return jsonify({"ok": True, "diskovi": [{"ime": d["ime"], "put": APS + d["put"].replace("\\", "/")}
                                            for d in _diskovi()],
                    "moj_disk": (APS + md.replace("\\", "/")) if md else None,
                    "omiljeno": {"pun": _omiljeno()},
                    "brendovi": {"ime": os.path.basename(os.path.normpath(br)) if br else "Brendovi",
                                 "pun": br, "postoji": bool(br) and os.path.isdir(br)}})


@app.post("/api/biblioteka/premesti")
@profili.menja
def biblioteka_premesti():
    """Prevlačenje u Biblioteci: fascikla, priprema ili slika se premešta na disku u drugu fasciklu (kao u Exploreru)."""
    t = request.get_json(force=True, silent=True) or {}
    od, u = (t.get("od") or "").strip("/\\"), (t.get("u") or "").strip("/\\")
    if not od or od == DESKTOP or (od.startswith(OMILJENA) and "/" not in od):
        return jsonify({"ok": False, "poruka": "Ta fascikla se ne premešta."}), 400
    try:
        izvor, gde = _unutar(_koren(), od), _unutar(_koren(), u)
    except ValueError:
        return jsonify({"ok": False, "poruka": "Nedozvoljena putanja."}), 400
    if not os.path.exists(izvor) or not os.path.isdir(gde):
        return jsonify({"ok": False, "poruka": "Nema te fascikle."}), 404
    if not _u_finalima(izvor) or _oblast(izvor) != _oblast(gde, i_koren=True):
        return jsonify({"ok": False, "poruka": "Premešta se samo unutar fascikle sa finalima ili unutar Omiljenog."}), 400
    if _kljuc_puta(os.path.dirname(izvor)) == _kljuc_puta(gde):
        return jsonify({"ok": True, "isto": True})
    try:
        u_sebe = os.path.isdir(izvor) and os.path.commonpath([_kljuc_puta(izvor), _kljuc_puta(gde)]) == _kljuc_puta(izvor)
    except ValueError:                  # drugi disk
        u_sebe = False
    if u_sebe:
        return jsonify({"ok": False, "poruka": "Fascikla ne može u samu sebe."}), 400
    cilj = os.path.join(gde, os.path.basename(izvor))
    if os.path.exists(cilj):
        return jsonify({"ok": False, "poruka": "U toj fascikli već postoji „%s“." % os.path.basename(izvor)}), 409
    try:
        shutil.move(izvor, cilj)
    except OSError as e:
        dnevnik.greska("biblioteka", e, "premeštanje " + izvor)
        return jsonify({"ok": False, "poruka": "Nije premešteno (fajl je možda otvoren u drugom programu)."}), 500
    d = profili.ucitaj()                # omiljene i sklonjene idu za fasciklom
    a = profili.app_iz(d)
    k = _kljuc_puta(izvor)
    nova = lambda p: cilj + p[len(izvor):] if _kljuc_puta(p) == k or _kljuc_puta(p).startswith(k + os.sep) else p
    a["sklonjene"] = [nova(p) for p in (a.get("sklonjene") or [])]
    a["omiljene"] = {m: [nova(p) for p in l] for m, l in (a.get("omiljene") or {}).items()}
    profili.sacuvaj(d)
    dnevnik.upisi("biblioteka", "premešteno " + izvor + " → " + gde)
    return jsonify({"ok": True})


def _oblast(pun: str, i_koren: bool = False) -> str | None:
    """'fin' = fascikla sa finalima, 'om' = Omiljeno (1.37.0); van njih se disk ne menja."""
    p = _kljuc_puta(pun)
    for ime, koren in (("fin", _koren()), ("om", _omiljeno())):
        if not koren:
            continue
        k = _kljuc_puta(koren)
        try:
            if os.path.commonpath([k, p]) == k and (i_koren or p != k):
                return ime
        except ValueError:             # drugi disk
            pass
    return None


def _u_finalima(pun: str, i_koren: bool = False) -> bool:
    """Izmene na disku (nova fascikla, premeštanje, preimenovanje) samo u fascikli sa finalima (Mirko, 10.12.2026)
    i u Omiljenom (1.37.0)."""
    return _oblast(pun, i_koren) is not None


@app.post("/api/biblioteka/preimenuj")
@profili.menja
def biblioteka_preimenuj():
    """Preimenuj fasciklu, pripremu ili sliku — samo u fascikli sa finalima (1.25.0; brisanja u app nema, Mirko)."""
    t = request.get_json(force=True, silent=True) or {}
    try:
        pun = _unutar(_koren(), t.get("put") or "")
    except ValueError:
        return jsonify({"ok": False, "poruka": "Nedozvoljena putanja."}), 400
    if not _u_finalima(pun):
        return jsonify({"ok": False, "poruka": "Preimenuje se samo u fascikli sa finalima."}), 400
    if not os.path.exists(pun):
        return jsonify({"ok": False, "poruka": "Toga više nema na disku."}), 404
    if not (t.get("ime") or "").strip():
        return jsonify({"ok": False, "poruka": "Upiši ime."}), 400
    ime = biblioteka._bezbedno(t["ime"])
    if os.path.isfile(pun):
        ime = os.path.splitext(ime)[0] + os.path.splitext(pun)[1]      # nastavak ostaje
    novo = os.path.join(os.path.dirname(pun), ime)
    if _kljuc_puta(novo) == _kljuc_puta(pun):
        return jsonify({"ok": True})
    if os.path.exists(novo):
        return jsonify({"ok": False, "poruka": "„%s“ već postoji." % ime}), 409
    try:
        os.rename(pun, novo)
    except OSError as e:
        dnevnik.greska("biblioteka", e, "preimenovanje " + pun)
        return jsonify({"ok": False, "poruka": "Nije preimenovano (fajl je možda otvoren u drugom programu)."}), 500
    if os.path.isdir(novo):
        _ime_u_pripremi(novo, ime)
    d = profili.ucitaj()
    a = profili.app_iz(d)
    k = _kljuc_puta(pun)
    nova = lambda p: novo + p[len(pun):] if _kljuc_puta(p) == k or _kljuc_puta(p).startswith(k + os.sep) else p
    a["sklonjene"] = [nova(p) for p in (a.get("sklonjene") or [])]
    a["omiljene"] = {m: [nova(p) for p in l] for m, l in (a.get("omiljene") or {}).items()}
    profili.sacuvaj(d)
    dnevnik.upisi("biblioteka", "preimenovano " + pun + " → " + ime)
    return jsonify({"ok": True, "ime": ime})


@app.post("/api/biblioteka/dupliraj")
@profili.menja
def biblioteka_dupliraj():
    """Kopija pripreme ili slike pored originala, „<ime> (kopija)“ — samo u finalima (Mirko 16.12.2026)."""
    t = request.get_json(force=True, silent=True) or {}
    try:
        pun = _unutar(_koren(), t.get("put") or "")
    except ValueError:
        return jsonify({"ok": False, "poruka": "Nedozvoljena putanja."}), 400
    if not _u_finalima(pun):
        return jsonify({"ok": False, "poruka": "Duplira se samo u fascikli sa finalima."}), 400
    if not os.path.exists(pun):
        return jsonify({"ok": False, "poruka": "Toga više nema na disku."}), 404
    gde = os.path.dirname(pun)
    if os.path.isfile(pun):
        osnova, nast = os.path.splitext(os.path.basename(pun))
        ime, n = "%s (kopija)%s" % (osnova, nast), 2
        while os.path.exists(os.path.join(gde, ime)):
            ime, n = "%s (kopija %d)%s" % (osnova, n, nast), n + 1
    else:
        osnova = os.path.basename(pun)
        ime, n = "%s (kopija)" % osnova, 2
        while os.path.exists(os.path.join(gde, ime)):
            ime, n = "%s (kopija %d)" % (osnova, n), n + 1
    novo = os.path.join(gde, ime)
    try:
        if os.path.isfile(pun):
            shutil.copy2(pun, novo)
        else:
            shutil.copytree(pun, novo)
    except OSError as e:
        dnevnik.greska("biblioteka", e, "dupliranje " + pun)
        return jsonify({"ok": False, "poruka": "Nije duplirano."}), 500
    if os.path.isdir(novo):
        _ime_u_pripremi(novo, ime)
    dnevnik.upisi("biblioteka", "duplirano " + pun + " → " + ime)
    stari = (t.get("put") or "").replace("\\", "/").rstrip("/")
    rel = (stari.rsplit("/", 1)[0] + "/" + ime) if "/" in stari else ime
    return jsonify({"ok": True, "ime": ime, "put": rel})


def _ime_u_pripremi(fascikla: str, ime: str) -> None:
    """Ime u priprema/solja/prelom.json prati ime fascikle, da „Sačuvaj“ nađe pravu."""
    for jf, polja in (("priprema.json", ("naziv", "fascikla")), ("solja.json", ("ime",)), ("prelom.json", ("ime",))):
        f = os.path.join(fascikla, jf)
        if os.path.isfile(f):
            try:
                with open(f, "r", encoding="utf-8") as h:
                    z = json.load(h)
                for k in polja:
                    z[k] = ime
                with open(f + ".tmp", "w", encoding="utf-8") as h:
                    json.dump(z, h, ensure_ascii=False)
                os.replace(f + ".tmp", f)
            except (OSError, ValueError) as e:
                dnevnik.greska("biblioteka", e, "ime u " + f)


@app.get("/api/biblioteka/sklonjene")
def biblioteka_sklonjene():
    """Sklonjene fascikle tekuće biblioteke (dela app)."""
    koreni = [(os.path.abspath(_koren()), ""), (os.path.abspath(_desktop()), "Desktop/")]
    out = []
    for p in profili.app_iz(profili.ucitaj()).get("sklonjene") or []:
        for k, oznaka in koreni:
            try:
                if os.path.commonpath([_kljuc_puta(k), _kljuc_puta(p)]) != _kljuc_puta(k):
                    continue
            except ValueError:          # drugi disk
                continue
            out.append({"pun": p, "put": oznaka + os.path.relpath(p, k).replace("\\", "/"),
                        "postoji": os.path.exists(p)})
            break
    return jsonify({"ok": True, "sklonjene": out})


@app.post("/api/biblioteka/vrati")
@profili.menja
def biblioteka_vrati():
    t = request.get_json(force=True, silent=True) or {}
    pun = t.get("pun") or ""
    d = profili.ucitaj()
    a = profili.app_iz(d)
    a["sklonjene"] = [p for p in (a.get("sklonjene") or []) if _kljuc_puta(p) != _kljuc_puta(pun)]
    profili.sacuvaj(d)
    dnevnik.upisi("biblioteka", "vraćena u prikaz " + pun)
    return jsonify({"ok": True})


@app.get("/api/pregledaj")
def pregledaj():
    """Sadržaj fascikle u biblioteci: podfascikle i slike."""
    koren = _koren()
    rel = request.args.get("put", "")
    try:
        pun = _unutar(koren, rel)
    except ValueError:
        return jsonify({"ok": False, "poruka": "Nedozvoljena putanja."}), 400
    if not os.path.isdir(pun):
        return jsonify({"ok": True, "koren": koren, "put": "", "fascikle": [],
                        "slike": [], "poruka": "Fascikla ne postoji."})
    fascikle, slike = [], []
    u_om = _oblast(pun, i_koren=True) == "om"
    om_slike = set() if u_om else _u_omiljenom()
    sklonjene = _sklonjene()
    omiljene = {_kljuc_puta(x) for x in _omiljene()}
    priprema = (os.path.isfile(os.path.join(pun, "priprema.json"))
                or os.path.isfile(os.path.join(pun, "solja.json"))     # sačuvana šolja se otvara cela
                or os.path.isfile(os.path.join(pun, "prelom.json"))    # i prelom
                or os.path.isfile(os.path.join(pun, "list.json")))     # i list Printera
    try:
        for ime in sorted(os.listdir(pun)):
            if priprema and not ime.lower().startswith("izvor."):
                continue  # pregled.jpg je već obrađena sličica: otvorena kao slika bi se obradila dvaput
            p = os.path.join(pun, ime)
            if _sistemska(ime, p):
                continue  # skrivene i sistemske fascikle Windowsa ($Recycle.Bin, AppData…) se ne vide
            if os.path.isdir(p):
                if _kljuc_puta(p) in sklonjene:
                    continue  # sklonjena iz prikaza (fascikla ostaje na disku)
                fascikle.append({"ime": ime,
                                 "put": os.path.join(rel, ime).replace("\\", "/"),
                                 "omiljena": _kljuc_puta(p) in omiljene,
                                 "priprema": os.path.isfile(os.path.join(p, "priprema.json")),
                                 "solja": os.path.isfile(os.path.join(p, "solja.json")),
                                 "prelom": os.path.isfile(os.path.join(p, "prelom.json")),
                                 "list": os.path.isfile(os.path.join(p, "list.json"))})
            elif ime.lower().endswith(".lnk") and not priprema:
                cilj = _lnk_cilj(p)                     # prečica do fascikle (Google Drive na Desktopu)
                if cilj and os.path.isdir(cilj) and _kljuc_puta(cilj) not in sklonjene:
                    fascikle.append({"ime": ime[:-4], "put": APS + cilj.replace("\\", "/"),
                                     "omiljena": _kljuc_puta(cilj) in omiljene,
                                     "priprema": False, "solja": False, "prelom": False, "list": False})
            elif os.path.splitext(ime)[1].lower() in SLIKOVNI:
                if _kljuc_puta(p) in sklonjene:
                    continue
                slike.append({"ime": ime,
                              "put": os.path.join(rel, ime).replace("\\", "/"),
                              "bajtova": os.path.getsize(p),
                              "omiljena": None if u_om else _otisak(p) in om_slike})   # None = već u Omiljenom
    except OSError as e:
        return _greska("biblioteka", e, "Folder nije pročitan. Detalji su u dnevniku.", rel)
    return jsonify({"ok": True, "koren": koren, "put": rel.replace("\\", "/"),
                    "gore": os.path.dirname(rel.rstrip("/")).replace("\\", "/") if rel else None,
                    "fascikle": fascikle, "slike": slike})


@app.get("/api/slicica")
def slicica():
    """Mala sličica bilo koje slike iz biblioteke."""
    try:
        pun = _unutar(_koren(), request.args.get("put", ""))
    except ValueError:
        return jsonify({"greska": "nedozvoljeno"}), 400
    if not os.path.isfile(pun):
        return jsonify({"greska": "nema fajla"}), 404
    try:
        im = ucitaj(pun)
        v = max(60, min(400, int(request.args.get("w", 160))))   # Ctrl + točkić u Biblioteci traži veće
        im.thumbnail((v, v))
        b = io.BytesIO()
        im.save(b, "JPEG", quality=80)
    except Exception:
        return jsonify({"greska": "ne mogu da otvorim"}), 415
    odg = send_file(io.BytesIO(b.getvalue()), mimetype="image/jpeg")
    odg.headers["Cache-Control"] = "no-store"
    return odg


@app.post("/api/otvori_iz_biblioteke")
def otvori_iz_biblioteke():
    """Ubaci sliku iz biblioteke u editor, sa podešavanjima ako ih ima."""
    t = request.get_json(force=True, silent=True) or {}
    try:
        pun = _unutar(_koren(), t.get("put", ""))
    except ValueError:
        return jsonify({"ok": False, "poruka": "Nedozvoljena putanja."}), 400
    if not os.path.isfile(pun):
        return jsonify({"ok": False, "poruka": "Fajl ne postoji."}), 404
    pod = None
    fas = os.path.dirname(pun)
    zapis = os.path.join(fas, "priprema.json")
    oznaka, ime = None, None
    if os.path.isfile(zapis):
        try:
            z = biblioteka.procitaj_json(zapis)          # pokvaren → rezerva (F8)
            pod = z.get("podesavanja")
            oznaka = os.path.basename(fas)
            if not os.path.basename(pun).lower().startswith("izvor."):
                # podešavanja pripreme važe samo za izvor, nikad za pregled.jpg
                kand = [os.path.join(fas, f) for f in os.listdir(fas) if f.lower().startswith("izvor.")]
                if not kand:
                    return jsonify({"ok": False, "poruka": "Priprema nema izvornu sliku."}), 404
                pun = kand[0]
            ime = z.get("naziv") or oznaka
        except Exception as e:
            dnevnik.greska("biblioteka", e, "priprema.json nije pročitan")
    if not oznaka:      # ista slika iz biblioteke se vraća sa svojim podešavanjima (nema Nedavno, 1.20.0)
        k = _kljuc_puta(pun)
        for sid in _red():
            x = SLIKE[sid]
            if _kljuc_puta(x.get("original") or x["putanja"]) == k:
                REDOSLED.remove(sid); REDOSLED.insert(0, sid)
                _sacuvaj_red()
                return jsonify({"ok": True, "slika": {"id": sid, "ime": x["ime"], "pod": x["pod"],
                                                      "priprema": x.get("priprema"),
                                                      "bez_pozadine": bool(x.get("original"))}})
    nova = _upisi(ime if oznaka else os.path.basename(pun), pun, pod, oznaka)
    dnevnik.upisi("biblioteka", "otvoreno " + os.path.basename(pun))
    return jsonify({"ok": True, "slika": nova})


@app.post("/api/biblioteka/patern")
def biblioteka_patern():
    """Patern iz brendova preko cele strane editora (w × h mm, sa napustom): nova slika u pamćenju radnog stola."""
    t = request.get_json(force=True, silent=True) or {}
    try:
        pun = _unutar(_koren(), t.get("put", ""))
        w, h = float(t.get("w")), float(t.get("h"))
    except (ValueError, TypeError):
        return jsonify({"ok": False, "poruka": "Nedozvoljena putanja."}), 400
    if not os.path.isfile(pun) or not (5 <= w <= 1000 and 5 <= h <= 1000):
        return jsonify({"ok": False, "poruka": "Nema tog paterna."}), 404
    try:
        put = brendovi.poplocaj(pun, w, h, RADNA)
    except Exception as e:
        dnevnik.greska("biblioteka", e, "patern " + pun)
        return jsonify({"ok": False, "poruka": "Patern nije napravljen. Detalji su u dnevniku."}), 500
    nova = _upisi(os.path.splitext(os.path.basename(pun))[0], put)
    _sacuvaj_red()
    return jsonify({"ok": True, "slika": nova})


def _cilj_cuvanja(koren: str, t: dict) -> tuple[str | None, str | None]:
    """Gde se čuva nova priprema: projekat (podfascikla finala) je obavezan; izmena postojeće ide na njeno mesto."""
    if t.get("prepisi"):
        return koren, None
    projekat = (t.get("projekat") or "").strip()
    if not projekat:
        return None, "Izaberi projekat."
    put = os.path.join(koren, biblioteka._bezbedno(projekat))
    os.makedirs(put, exist_ok=True)
    return put, None


@app.get("/api/biblioteka/projekti")
def biblioteka_projekti():
    """Projekti = fascikle u fascikli sa finalima (bez sačuvanih priprema)."""
    k = _koren()
    jsoni = ("priprema.json", "solja.json", "prelom.json", "list.json")
    try:
        imena = sorted(i for i in os.listdir(k) if os.path.isdir(os.path.join(k, i))
                       and not any(os.path.isfile(os.path.join(k, i, j)) for j in jsoni)
                       and _kljuc_puta(os.path.join(k, i)) not in _sklonjene())
    except OSError:
        imena = []
    return jsonify({"ok": True, "projekti": imena})


def _koren(modul: str | None = None):
    """Fascikla biblioteke: Ramić i Printer imaju svaki svoju (Mirko, 07.12.2026)."""
    a = profili.app_iz(profili.ucitaj())
    m = modul or _modul()
    return a.get({"printer": "biblioteka_printer", "solja": "biblioteka_solja",
                  "prelom": "biblioteka_prelom"}.get(m, "biblioteka"))


@app.get("/api/biblioteka")
def biblioteka_spisak():
    k = _koren()
    return jsonify({"ok": True, "koren": k, "stavke": biblioteka.spisak(k)})


@app.get("/api/biblioteka/pregled/<fascikla>")
def biblioteka_pregled(fascikla):
    p = biblioteka.putanja_pregleda(_koren(), fascikla)
    if not p:
        return jsonify({"greska": "nema pregleda"}), 404
    return send_file(p, mimetype="image/jpeg")


@app.post("/api/biblioteka/sacuvaj")
def biblioteka_sacuvaj():
    t = request.get_json(force=True, silent=True) or {}
    sid = t.get("id")
    if sid not in SLIKE:
        return jsonify({"ok": False, "poruka": "Nema te slike."}), 404
    s = SLIKE[sid]
    d, r = _stanje()
    p = _pod(s["pod"])
    p.dpi = 110
    try:
        im, _ = pripremi(s["putanja"], r, p)
    except Exception:
        im = None
    naziv = (t.get("naziv") or os.path.splitext(s["ime"])[0]).strip()
    gde, greska = _cilj_cuvanja(_koren(), t)
    if greska:
        return jsonify({"ok": False, "poruka": greska}), 400
    try:
        z = biblioteka.sacuvaj(gde, naziv, s["putanja"], s["pod"],
                               {"naziv": r.naziv, "prozor": [r.prozor_s, r.prozor_v],
                                "rez": [r.rez_s, r.rez_v], "napust": r.napust,
                                "ostro": r.ostro},
                               pregled=im, prepisi=t.get("prepisi") or None)
    except Exception as e:
        return _greska("priprema", e, "Priprema nije sačuvana. Detalji su u dnevniku.", naziv)
    s["priprema"] = z["fascikla"]
    dnevnik.upisi("priprema", "sačuvana " + z["fascikla"])
    return jsonify({"ok": True, "zapis": z})


@app.post("/api/biblioteka/otvori/<fascikla>")
def biblioteka_otvori(fascikla):
    z = biblioteka.ucitaj(_koren(), fascikla)
    if not z or not os.path.isfile(z.get("putanja_izvora", "")):
        return jsonify({"ok": False, "poruka": "Priprema nije potpuna."}), 404
    for sid in _red():
        if SLIKE.get(sid, {}).get("priprema") == fascikla:
            REDOSLED.remove(sid)
            REDOSLED.insert(0, sid)
            return jsonify({"ok": True, "slika": {"id": sid, "ime": SLIKE[sid]["ime"],
                                                  "pod": SLIKE[sid]["pod"],
                                                  "priprema": fascikla}})
    nova = _upisi(z.get("naziv") or fascikla, z["putanja_izvora"],
                  z.get("podesavanja"), fascikla)
    return jsonify({"ok": True, "slika": nova, "ram": z.get("ram")})


@app.delete("/api/biblioteka/<fascikla>")
def biblioteka_obrisi(fascikla):
    ok = biblioteka.obrisi(_koren(), fascikla)
    for s in SLIKE.values():
        if s.get("priprema") == fascikla:
            s["priprema"] = None
    return jsonify({"ok": ok})


# ------------------------------------------------------------- tabak

@app.post("/api/tabak_maks")
@profili.menja
def tabak_maks():
    """
    Nadji razmak i ivicu pri kojima na list stane najvise komada.

    Donja granica razmaka je 5 mm: marke za rez idu 5 mm preko linije reza,
    a oko svake slike vec stoji napust, pa ispod toga marke susednih slika
    pocinju da se dodiruju.
    """
    d, r = _stanje()
    t = dict(d["tabak"])
    f = profili.faktor(d)
    lenjir = bool(t.get("lenjir", True))
    najbolji, izbor = None, None
    for ivica in (10.0, 8.0, 6.0, 5.0):
        for razmak in (12.0, 10.0, 8.0, 6.0, 5.0):
            proba = dict(t, ivica=ivica, razmak=razmak)
            rasp = tabak.raspored(r, proba, f, lenjir)
            kljuc = (rasp["po_tabaku"], razmak, ivica)   # vise komada, pa siri razmak
            if najbolji is None or kljuc > najbolji:
                najbolji, izbor = kljuc, (ivica, razmak, rasp)
    sada = tabak.raspored(r, t, f, lenjir)
    ivica, razmak, rasp = izbor
    if request.args.get("probno") == "1":
        return jsonify({"ok": True, "sada": sada["po_tabaku"], "moze": rasp["po_tabaku"],
                        "ivica": ivica, "razmak": razmak})
    d["tabak"]["ivica"] = ivica
    d["tabak"]["razmak"] = razmak
    nema = _ne_staje(d)
    if nema:
        return jsonify({"ok": False, "poruka": nema}), 400
    profili.sacuvaj(d)
    dnevnik.upisi("tabak", "najgušći raspored", ivica=ivica, razmak=razmak,
                  po_tabaku=rasp["po_tabaku"])
    return jsonify({"ok": True, "pre": sada["po_tabaku"], "po_tabaku": rasp["po_tabaku"],
                    "ivica": ivica, "razmak": razmak, "raspored": rasp})


@app.get("/api/tabak_pregled")
def tabak_pregled():
    """Slika celog A4 lista sa rasporedom, za tab Tabak."""
    d, r = _stanje()
    t, f = d["tabak"], profili.faktor(d)
    lenjir = bool(request.args.get("lenjir", "1") != "0")
    rasp = tabak.raspored(r, t, f, lenjir)
    razmera = 3.2                                  # px po mm
    W = int(t["sirina"] * razmera)
    H = int(t["visina"] * razmera)
    im = Image.new("RGB", (W, H), "white")
    crt = ImageDraw.Draw(im)
    mm = lambda v: v * razmera

    k, red = rasp["kolona"], rasp["redova"]
    pw, ph = rasp["pw"], rasp["ph"]
    rez_w, rez_h = r.rez_s * f, r.rez_v * f
    if rasp["uspravno"]:
        rez_w, rez_h = rez_h, rez_w
    uk = k * pw + (k - 1) * t["razmak"]
    x0 = (t["sirina"] - uk) / 2.0

    # koji otisci stvarno idu na prvi list
    ids = [x for x in (request.args.get("ids", "").split(",") if request.args.get("ids")
                       else _red("ramic")) if x in SLIKE]
    kopija = max(1, int(request.args.get("kopija", 1)))
    niz = []
    for sid in ids:
        niz.extend([sid] * kopija)
    po_tabaku = k * red                              # 0 kad ništa ne staje: prazan list
    prvi = niz[:po_tabaku]

    kes = {}
    for i in range(po_tabaku):
        rr, kk = divmod(i, k)
        bx = x0 + kk * (pw + t["razmak"])
        by = t["ivica"] + rr * (ph + t["razmak"])
        tx = bx + (pw - rez_w) / 2.0
        ty = by + (ph - rez_h) / 2.0
        kutija = (int(mm(tx)), int(mm(ty)), int(mm(tx + rez_w)), int(mm(ty + rez_h)))
        if i < len(prvi):
            sid = prvi[i]
            if sid not in kes:
                try:
                    o = otisak(sid, r, dpi=90)
                    if rasp["uspravno"]:
                        o = o.rotate(90, expand=True)
                    kes[sid] = o
                except Exception:
                    kes[sid] = None
            o = kes[sid]
            if o is not None:
                sir, vis = kutija[2] - kutija[0], kutija[3] - kutija[1]
                crt.rectangle([mm(bx), mm(by), mm(bx + pw), mm(by + ph)], fill="#F2EDE4")
                im.paste(o.resize((max(1, sir), max(1, vis)), Image.LANCZOS),
                         (kutija[0], kutija[1]))
            else:
                crt.rectangle([mm(bx), mm(by), mm(bx + pw), mm(by + ph)], fill="#E8E2D8")
            crt.rectangle(list(kutija), outline="#4A443A", width=2)
        else:
            crt.rectangle(list(kutija), outline="#D4CCBD", width=2)
        if t.get("marke", True):                     # marke za sečenje, kao na odštampanom (1.38.0)
            for x in (tx, tx + rez_w):
                for y0, y1 in ((ty - 1, ty - 5), (ty + rez_h + 1, ty + rez_h + 5)):
                    crt.line([mm(x), mm(y0), mm(x), mm(y1)], fill="#000000", width=1)
            for y in (ty, ty + rez_h):
                for x0_, x1_ in ((tx - 1, tx - 5), (tx + rez_w + 1, tx + rez_w + 5)):
                    crt.line([mm(x0_), mm(y), mm(x1_), mm(y)], fill="#000000", width=1)
    if lenjir:
        L = t.get("lenjir_duzina", 150.0) * f
        lx = (t["sirina"] - L) / 2.0
        ly = t["visina"] - t["ivica"] - 6.0
        crt.line([mm(lx), mm(ly), mm(lx + L), mm(ly)], fill="#8A7F6B", width=2)
        n = int(round(t.get("lenjir_duzina", 150.0) / 10.0))
        for i in range(n + 1):
            x = lx + i * L / n
            crt.line([mm(x), mm(ly), mm(x), mm(ly - (4 if i % 5 == 0 else 2.5))],
                     fill="#8A7F6B", width=2)
    crt.rectangle([0, 0, W - 1, H - 1], outline="#B8AE9C")
    b = io.BytesIO()
    im.save(b, "PNG")
    odg = send_file(io.BytesIO(b.getvalue()), mimetype="image/png")
    odg.headers["X-Po-Tabaku"] = str(rasp["po_tabaku"])
    odg.headers["X-Na-Listu"] = str(len(prvi))
    odg.headers["Cache-Control"] = "no-store"
    return odg


# ------------------------------------------------------------- printer (slike na A4 bez rama)

def _pp(d: dict) -> dict:
    return printer.sredi(d.get("printer"))


def _odnos(sid: str | None) -> float | None:
    if sid not in SLIKE:
        return None
    try:
        return printer.odnos_slike(_mala(sid, True), _pod(SLIKE[sid]["pod"]))
    except Exception:
        return None


def _printer_odgovor(sid: str | None):
    d = profili.ucitaj()
    pp = _pp(d)
    R = printer.raspored(pp, _odnos(sid))
    n = len(R["mesta"])
    ids = [sid] * n if pp["jedna"] else printer.ids_mesta(pp, n, sid, SLIKE)
    return jsonify({"ok": True, "podesavanja": pp, "raspored": R, "ids": ids,
                    "formati": [{"kljuc": k, "mm": v} for k, v in printer.FORMATI.items()],
                    "bez_ivica": printer.bez_ivica(pp)})


@app.get("/api/printer")
def printer_stanje():
    return _printer_odgovor(_na_stolu())      # prazan sto ostaje prazan (Nova, Zatvori sliku; 1.25.0)


@app.post("/api/printer")
@profili.menja
def printer_podesi():
    t = request.get_json(force=True, silent=True) or {}
    d = profili.ucitaj()
    pp = _pp(d)
    novo = {k: v for k, v in t.items() if k in printer.PODRAZUMEVANO}
    pp.update(novo)
    d["printer"] = printer.sredi(pp)
    profili.sacuvaj(d)
    dnevnik.upisi("printer", "", **{k: v for k, v in list(novo.items())[:6] if k != "mesta"})
    return _printer_odgovor(_na_stolu())


def _printer_listovi(ids: list[str], sid: str | None, redom: bool = False) -> tuple[dict, list]:
    """Listovi za izlaz: [(raspored, [(id slike, mesto_mm), ...]), ...] - bez kopija.
    `redom` (korpa, više slika): slike popunjavaju mesta redom, tabak za tabakom."""
    d = profili.ucitaj()
    pp = _pp(d)
    out = []
    if redom and not pp["jedna"] and ids:
        R = printer.raspored(pp, _odnos(ids[0]))
        n = len(R["mesta"])
        for i in range(0, len(ids), max(1, n)):
            out.append((R, list(zip(ids[i:i + n], R["mesta"]))))
        return pp, out
    if pp["jedna"]:
        for s in ids:
            R = printer.raspored(pp, _odnos(s))
            if R["mesta"]:
                out.append((R, [(s, R["mesta"][0])]))
    else:
        R = printer.raspored(pp, _odnos(sid))
        mesta = printer.ids_mesta(pp, len(R["mesta"]), sid, SLIKE)
        stavke = [(s, m) for s, m in zip(mesta, R["mesta"]) if s in SLIKE]
        if stavke:
            out.append((R, stavke))
    return pp, out


def _printer_ids(t: dict) -> tuple[list[str], str | None]:
    sid = t.get("sid") if t.get("sid") in SLIKE else next(iter(_red("printer")), None)
    ids = [s for s in (t.get("ids") or [sid]) if s in SLIKE]
    return ids, sid


def _printer_slike(pp: dict, listovi: list, dpi: int, mala: bool = False) -> list:
    """Isto kao listovi, ali umesto id-a gotova slika mesta (obrada u Python procesu, SPEC)."""
    obr = {}
    out = []
    for R, stavke in listovi:
        gotove = []
        for s, m in stavke:
            if s not in obr:
                obr[s] = printer.obradi(_mala(s, True) if mala else SLIKE[s]["putanja"], _pod(SLIKE[s]["pod"]))
            px = lambda mm: max(1, int(round(mm * dpi / 25.4)))
            gotove.append((printer.u_mesto(obr[s], px(m[2]), px(m[3]), _pod(SLIKE[s]["pod"]),
                                           pp["uklapanje"]), m))
        out.append((R, gotove))
    return out


def _printer_marke(pp: dict) -> bool:
    return not pp["jedna"] and pp.get("marke", True)


def _printer_slika_lista(pp: dict, listovi: list, razmera: float = 3.0) -> Image.Image:
    """Prvi list posla kao slika (pregled pre štampe i sličica u biblioteci)."""
    (R, gotove), = _printer_slike(pp, listovi[:1], dpi=int(razmera * 25.4), mala=True)
    W, H = R["list"]
    im = Image.new("RGB", (int(W * razmera), int(H * razmera)), "white")
    if _printer_marke(pp):
        crt = ImageDraw.Draw(im)
        for x0, y0, x1, y1 in printer.linije_reza([m for _, m in gotove], W, H):
            crt.line([x0 * razmera, y0 * razmera, x1 * razmera, y1 * razmera], fill=(153, 153, 153), width=1)
    for sl, m in gotove:
        im.paste(sl.resize((max(1, int(m[2] * razmera)), max(1, int(m[3] * razmera)))),
                 (int(m[0] * razmera), int(m[1] * razmera)))
    ImageDraw.Draw(im).rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], outline="#B8AE9C")
    return im


BOJA_POLJA = ("crna", "bela", "zasicenje", "jasnoca", "preset", "jacina_preseta", "rotacija", "ogledalo",
              "pomak_x", "pomak_y", "zum", "boja_pozadine")


@app.post("/api/printer/sacuvaj")
def printer_sacuvaj():
    """Printer u biblioteku: ceo list (podešavanja, slike i ko je na kom mestu) — list.json, slike/, pregled.jpg."""
    t = request.get_json(force=True, silent=True) or {}
    sid = t.get("sid") if t.get("sid") in SLIKE else None
    if not sid:
        return jsonify({"ok": False, "poruka": "Nema slike."}), 400
    d = profili.ucitaj()
    pp = _pp(d)
    R = printer.raspored(pp, _odnos(sid))
    mesta = [sid] if pp["jedna"] else printer.ids_mesta(pp, len(R["mesta"]), sid, SLIKE)
    koren, greska = _cilj_cuvanja(_koren("printer"), t)
    if greska:
        return jsonify({"ok": False, "poruka": greska}), 400
    os.makedirs(koren, exist_ok=True)
    if t.get("prepisi"):
        try:
            put = biblioteka._postojeca(koren, t["prepisi"])
        except ValueError:
            return jsonify({"ok": False, "poruka": "Neispravno ime pripreme."}), 400
        if not os.path.isfile(os.path.join(put, "list.json")):
            return jsonify({"ok": False, "poruka": "Nema te pripreme u biblioteci."}), 404
    else:
        put = os.path.join(koren, biblioteka._jedinstveno(koren, biblioteka._bezbedno(t.get("naziv") or "List")))
    slike, fajl, parovi = [], {}, []
    for x in [sid] + [m for m in mesta if m]:
        if x in fajl or x not in SLIKE:
            continue
        src = SLIKE[x]["putanja"]
        ime = x + os.path.splitext(src)[1].lower()
        fajl[x] = "slike/" + ime
        parovi.append((src, fajl[x]))
        slike.append({"fajl": fajl[x], "ime": SLIKE[x]["ime"],
                      "pod": {k: SLIKE[x]["pod"].get(k) for k in BOJA_POLJA}})
    zapis = {"printer": {k: v for k, v in pp.items() if k not in ("mesta", "medij")},
             "tekuca": fajl[sid], "mesta": [fajl.get(m) for m in mesta], "slike": slike}
    biblioteka.slike_u_pripremu(put, parovi)       # F8: slike, pa zapis, pa tek onda brisanje starih slika
    biblioteka.upisi_json(os.path.join(put, "list.json"), zapis, indent=1)
    biblioteka.ocisti_slike(put, "list.json")
    try:
        _, listovi = _printer_listovi([sid], sid)
        im = _printer_slika_lista(pp, listovi, 1.5)
        im.thumbnail((360, 360))
        im.save(os.path.join(put, "pregled.jpg"), "JPEG", quality=85)
    except Exception as e:
        dnevnik.greska("biblioteka", e, "pregled lista")
    for x in fajl:
        SLIKE[x]["priprema"] = os.path.basename(put)
    dnevnik.upisi("biblioteka", "sačuvan list " + os.path.basename(put))
    return jsonify({"ok": True, "fascikla": os.path.basename(put)})


@app.post("/api/printer/otvori")
@profili.menja
def printer_otvori():
    """Sačuvan list: slike u Nedavno (Printer), podešavanja i mesta kao kad je sačuvan."""
    t = request.get_json(force=True, silent=True) or {}
    try:
        put = _unutar(_koren("printer"), t.get("put", ""))
        z = biblioteka.procitaj_json(os.path.join(put, "list.json"))
    except (ValueError, OSError):
        return jsonify({"ok": False, "poruka": "List nije pronađen."}), 404
    novi = {}
    for x in z.get("slike") or []:
        src = biblioteka.u_pripremi(put, x.get("fajl"))
        if not os.path.isfile(src):
            continue
        pod = {k: v for k, v in (x.get("pod") or {}).items() if v is not None}
        isti = _ista_u_redu(x.get("ime") or os.path.basename(src), src, pod)
        if isti:
            REDOSLED.remove(isti)
            REDOSLED.insert(0, isti)
            SLIKE[isti]["pod"].update(pod)
            novi[x["fajl"]] = isti
            continue
        os.makedirs(RADNA, exist_ok=True)
        dest = os.path.join(RADNA, uuid.uuid4().hex[:10] + os.path.splitext(src)[1])
        shutil.copy2(src, dest)
        novi[x["fajl"]] = _upisi(x.get("ime") or os.path.basename(src), dest, pod or NEUTRALNO,
                                 os.path.basename(put))["id"]
    d = profili.ucitaj()
    pp = _pp(d)
    pp.update({k: v for k, v in (z.get("printer") or {}).items() if k in printer.PODRAZUMEVANO and k != "medij"})
    pp["mesta"] = [novi.get(m) for m in z.get("mesta") or []]
    d["printer"] = printer.sredi(pp)
    profili.sacuvaj(d)
    tek = novi.get(z.get("tekuca")) or next(iter(novi.values()), None)
    if tek:
        REDOSLED.remove(tek)
        REDOSLED.insert(0, tek)
    _sacuvaj_red()
    dnevnik.upisi("biblioteka", "otvoren list " + os.path.basename(put))
    return jsonify({"ok": True, "sid": tek, "fascikla": os.path.basename(put)})


@app.get("/api/printer/pregled")
def printer_pregled():
    """Prvi list kako će izaći (za prozor pre štampe), nad smanjenim kopijama."""
    sid = _izabrana()
    ids = [s for s in request.args.get("ids", "").split(",") if s in SLIKE] or [sid]
    pp, listovi = _printer_listovi(ids, sid, request.args.get("redom") == "1")
    if not listovi:
        return jsonify({"greska": "nema šta da se štampa"}), 404
    im = _printer_slika_lista(pp, listovi)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=85)
    odg = send_file(io.BytesIO(b.getvalue()), mimetype="image/jpeg")
    odg.headers["Cache-Control"] = "no-store"
    return odg


@app.post("/api/printer/pdf")
def printer_pdf():
    t = request.get_json(force=True, silent=True) or {}
    ids, sid = _printer_ids(t)
    kopija = max(1, min(99, int(t.get("kopija", 1) or 1)))
    pp, listovi = _printer_listovi(ids, sid, bool(t.get("redom")))
    if not listovi:
        return jsonify({"ok": False, "poruka": "Nema slika za list."}), 400
    d = profili.ucitaj()
    f = profili.faktor(d)
    ime = "printer_%s.pdf" % time.strftime("%Y%m%d_%H%M%S")
    put = os.path.join(IZLAZ, ime)
    from reportlab.lib.units import mm as MM
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfgen import canvas
    c = canvas.Canvas(put)
    for R, gotove in _printer_slike(pp, listovi, dpi=300):
        W, H = R["list"]
        for _ in range(kopija):
            c.setPageSize((W * MM, H * MM))
            if _printer_marke(pp):
                c.setStrokeColorRGB(0.6, 0.6, 0.6); c.setLineWidth(0.2 * MM)
                for x0, y0, x1, y1 in printer.linije_reza([printer.kalibrisi(m, R["list"], f) for _, m in gotove], W, H):
                    c.line(x0 * MM, (H - y0) * MM, x1 * MM, (H - y1) * MM)
            for sl, m in gotove:
                x, y, w, h = printer.kalibrisi(m, R["list"], f)
                c.drawImage(ImageReader(sl), x * MM, (H - y - h) * MM, w * MM, h * MM)
            c.showPage()
    c.save()
    dnevnik.upisi("printer pdf", ime, listova=len(listovi) * kopija)
    return jsonify({"ok": True, "ime": ime, "listova": len(listovi) * kopija})


@app.post("/api/printer/stampaj")
def printer_stampaj():
    try:
        import stampa_win
    except ImportError:
        return jsonify({"ok": False, "poruka": "Štampa radi samo na Windowsu, na mašini sa štampačem."}), 501
    t_start = time.time()
    t = request.get_json(force=True, silent=True) or {}
    ids, sid = _printer_ids(t)
    kopija = max(1, min(99, int(t.get("kopija", 1) or 1)))
    pp, listovi = _printer_listovi(ids, sid, bool(t.get("redom")))
    if not listovi:
        return jsonify({"ok": False, "poruka": "Nema slika za list."}), 400
    d = profili.ucitaj()
    f = profili.faktor(d)
    ime, _, ulaz = _cilj(d)
    if _je_solja_stampac(d, ime):
        return jsonify({"ok": False, "poruka": "%s je štampač za šolje (sublimaciona boja). Izaberi drugi štampač." % ime}), 400
    medij = pp["medij"]                 # Printer ima svoj papir (podrazumevano običan), ne Ramićev
    try:
        strane, linije = [], []
        for R, gotove in _printer_slike(pp, listovi, dpi=350):
            strana = []
            for sl, m in gotove:
                k = printer.kalibrisi(m, R["list"], f)
                if R["polozeno"]:          # štampač dobija uspravan A4
                    k = printer.na_uspravan(k, R["list"])
                    sl = sl.rotate(90, expand=True)
                strana.append((sl, k))
            strane.append(strana)
            linije.append(printer.linije_reza([k for _, k in strana], 210.0, 297.0) if _printer_marke(pp) else [])
        izv = stampa_win.odstampaj_listove(strane, stampac=ime, medij=medij, ulaz=ulaz, kopija=kopija,
                                           bez_ivica=printer.bez_ivica(pp),
                                           probno=bool(t.get("probno")), linije=linije)
    except Exception as e:
        return _greska("stampa", e, "Štampa nije uspela. Detalji su u dnevniku.", "printer, %d listova na %s" % (len(listovi) * kopija, ime))
    izv["ok"] = True
    dnevnik.upisi("stampa", "printer: %d listova, %s" % (izv.get("listova", 0), ime),
                  sekundi_ukupno=round(time.time() - t_start, 1), sekundi_slanje=izv.get("sekundi_slanje"),
                  kopije_drajver=izv.get("kopije_drajver"),
                  upozorenja="; ".join(izv.get("upozorenja") or []) or None)
    return jsonify(izv)



# ------------------------------------------------------------- korpa (svi delovi app, SPEC „Korpa“)

KORPA_FAJL = os.path.join(OVDE, "podaci", "korpa.json")


def _korpe() -> dict:
    try:
        with open(KORPA_FAJL, "r", encoding="utf-8") as f:
            z = json.load(f)
        return z if isinstance(z, dict) else {}
    except (OSError, ValueError):
        return {}


def _korpa(modul: str | None = None) -> list:
    st = _korpe().get(modul or _modul()) or []
    return [x for x in st if isinstance(x, dict)]


@app.get("/api/korpa")
def korpa_stanje():
    return jsonify({"ok": True, "stavke": _korpa()})


@app.post("/api/korpa")
def korpa_cuvaj():
    """Ceo spisak korpe jednog dela app (pregledač je menja: dodaj, izbaci, premesti, izmeni)."""
    t = request.get_json(force=True, silent=True) or {}
    st = []
    for x in (t.get("stavke") or [])[:2000]:
        if not isinstance(x, dict):
            continue
        try:
            kom = max(1, min(9999, int(x.get("kom", 1))))
        except (TypeError, ValueError):
            kom = 1
        n = {"id": str(x.get("id") or uuid.uuid4().hex[:10])[:20], "kom": kom,
             "naziv": str(x.get("naziv") or "")[:120]}
        if isinstance(x.get("sid"), str):
            n["sid"] = x["sid"]
        if isinstance(x.get("dok"), dict):
            n["dok"] = x["dok"]
        if isinstance(x.get("broj"), (int, str)):
            n["broj"] = x["broj"]
        if x.get("preimenovana"):
            n["preimenovana"] = True
        if isinstance(x.get("osnova"), str):
            n["osnova"] = x["osnova"][:120]
        st.append(n)
    z = _korpe()
    z[_modul()] = st
    os.makedirs(os.path.dirname(KORPA_FAJL), exist_ok=True)
    tmp = KORPA_FAJL + ".cuva"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(z, f, ensure_ascii=False)
    os.replace(tmp, KORPA_FAJL)
    return jsonify({"ok": True, "stavke": st})


TABOVI_FAJL = os.path.join(OVDE, "podaci", "tabovi.json")
TABOVA_NAJVISE = 8


@app.get("/api/tabovi")
def tabovi_stanje():
    """Otvoreni tabovi svih delova app (1.32.0): {modul: {lista: [...], akt: i}}."""
    try:
        with open(TABOVI_FAJL, "r", encoding="utf-8") as f:
            z = json.load(f)
    except (OSError, ValueError):
        z = {}
    return jsonify({"ok": True, "tabovi": z if isinstance(z, dict) else {}, "najvise": TABOVA_NAJVISE})


@app.post("/api/tabovi")
def tabovi_cuvaj():
    t = request.get_json(force=True, silent=True) or {}
    z = {}
    for m, v in (t.get("tabovi") or {}).items():
        if m not in ("ramic", "printer", "prelom", "solja") or not isinstance(v, dict):
            continue
        lista = [x for x in (v.get("lista") or []) if isinstance(x, dict)][:TABOVA_NAJVISE]
        try:
            akt = max(0, min(len(lista) - 1, int(v.get("akt", 0))))
        except (TypeError, ValueError):
            akt = 0
        z[m] = {"lista": lista, "akt": akt}
    os.makedirs(os.path.dirname(TABOVI_FAJL), exist_ok=True)
    tmp = TABOVI_FAJL + ".cuva"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(z, f, ensure_ascii=False)
    os.replace(tmp, TABOVI_FAJL)
    return jsonify({"ok": True})


def _posao(t: dict, modul: str) -> tuple[list, bool]:
    """
    Šta se štampa: (stavke, popuni). `izvor` = ova (tekuća priprema × kom, puni tabaci),
    korpa (cela) ili deo (od-do, redni brojevi u korpi). Za Prelom i Šolju stavka je dokument.
    """
    izvor = t.get("izvor") or "ova"
    try:
        kom = max(1, min(9999, int(t.get("kom", 1) or 1)))
    except (TypeError, ValueError):
        kom = 1
    sredi = prelom.sredi if modul == "prelom" else solja.sredi
    if izvor == "ova":
        return [(_prelom_dok() if modul == "prelom" else _solja_dizajn(), kom)], True
    st = [x for x in _korpa(modul) if isinstance(x.get("dok"), dict)]
    if izvor == "deo":
        try:
            od, do = max(1, int(t.get("od") or 1)), int(t.get("do") or len(st))
        except (TypeError, ValueError):
            od, do = 1, len(st)
        st = st[od - 1:do]
    return [(sredi(x["dok"]), x.get("kom", 1)) for x in st], False


def _parametri() -> dict:
    """Posao iz GET-a (pregled u prozoru pre štampe) ili iz tela POST-a."""
    if request.method == "GET":
        return {k: request.args.get(k) for k in ("izvor", "kom", "od", "do", "strana")}
    return request.get_json(force=True, silent=True) or {}


# ------------------------------------------------------------- šolja (sublimacija, SPEC §6)

SOLJA_FAJL = os.path.join(OVDE, "podaci", "solja.json")


def _solja_podesavanja(d: dict) -> dict:
    return d.setdefault("solja", {})


def _solja_stampac(d: dict, stampaci=None) -> str | None:
    """Štampač za šolje: izabran u Podešavanjima, inače prvi čije ime ima „8050“ (Epson L8050)."""
    s = _solja_podesavanja(d).get("stampac")
    if s:
        return s
    try:
        import stampa_win
        imena = [p["ime"] for p in (stampaci or stampa_win.lista_stampaca())]
    except Exception:
        return None
    return next((i for i in imena if "L8050" in i.upper()), None)   # „L18050“ nije šolja


def _je_solja_stampac(d: dict, ime: str) -> bool:
    """Epson L8050 ima sublimacionu boju: Ramić i Printer na njemu ne štampaju (uputstvo za šolje)."""
    s = _solja_podesavanja(d).get("stampac")
    return bool(ime) and (ime == s or (not s and "L8050" in ime.upper()))


def _solja_dizajn() -> dict:
    try:
        with open(SOLJA_FAJL, "r", encoding="utf-8") as f:
            return solja.sredi(json.load(f))
    except (OSError, ValueError):
        return solja.sredi(None)


def _solja_upisi(dz: dict) -> None:
    os.makedirs(os.path.dirname(SOLJA_FAJL), exist_ok=True)
    tmp = SOLJA_FAJL + ".cuva"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dz, f, ensure_ascii=False)
    os.replace(tmp, SOLJA_FAJL)


_KES_SOLJA: dict = {}


def _solja_slika(sid: str):
    """Slika iz Nedavno sa providnošću, keširana po putanji."""
    s = SLIKE.get(sid)
    if not s:
        return None
    p = s["putanja"]
    if _KES_SOLJA.get(sid, (None,))[0] != p:
        try:
            _KES_SOLJA[sid] = (p, solja.ucitaj_sa_providnim(p))
        except Exception as e:
            dnevnik.greska("solja", e, "slika " + s["ime"])
            return None
    return _KES_SOLJA[sid][1]


_KES_OBOJENA: dict = {}


def _obojena(sid: str):
    """Slika za Prelom i Šolju: original sa providnošću i bojom iz kartice Boja (isti lanac kao Ramić)."""
    base = _solja_slika(sid)
    if base is None:
        return None
    p = _pod(SLIKE[sid]["pod"])
    if p.crna == 0 and p.bela == 255 and abs(p.zasicenje - 1) < 1e-3 and p.preset == "original" and p.jasnoca <= 0:
        return base
    kljuc = (id(base), p.crna, p.bela, p.zasicenje, p.jasnoca, p.preset, p.jacina_preseta)
    if _KES_OBOJENA.get(sid, (None,))[0] != kljuc:
        rgb = boja_i_preset(base.convert("RGB"), p)
        rgb.putalpha(base.getchannel("A"))
        if len(_KES_OBOJENA) > 12:
            _KES_OBOJENA.clear()
        _KES_OBOJENA[sid] = (kljuc, rgb)
    return _KES_OBOJENA[sid][1]


def _opis_drajvera(drj: dict) -> dict:
    """Šta je zapamćeno, da se vidi bez otvaranja Epsonovog prozora (1.33.4)."""
    p = drj.get("polja") or {}
    return {"a4": p.get("PaperSize") == 9, "papir": p.get("PaperSize"), "medij": p.get("MediaType"),
            "kvalitet": p.get("PrintQuality"), "icm": p.get("ICMMethod"), "privatno": bool(drj.get("privatno"))}


@app.get("/api/solja")
def solja_stanje():
    d = profili.ucitaj()
    sp = _solja_podesavanja(d)
    drj = sp.get("drajver") or {}
    st = _solja_stampac(d) if sys.platform == "win32" else sp.get("stampac")
    return jsonify({"ok": True, "dok": _solja_dizajn(), "papir": solja.PAPIR, "solja": solja.SOLJA,
                    "fontovi": prelom.spisak_fontova(), "stampac": st,
                    "drajver": bool(drj) and drj.get("stampac") == st,
                    "drajver_opis": _opis_drajvera(drj) if drj.get("stampac") == st else None,
                    "kalibracija": float(sp.get("kalibracija") or 100.0),
                    "maks_kom": solja.MAKS_KOM, "tabak": _solja_tabak(), "korekcija_sive": bool(sp.get("korekcija_sive", True))})


@app.post("/api/solja")
def solja_cuvaj():
    t = request.get_json(force=True, silent=True) or {}
    _solja_upisi(solja.sredi(t.get("dok")))
    return jsonify({"ok": True})


@app.get("/api/solja/slika/<sid>")
def solja_slika(sid):
    """Slika za editor šolje: PNG sa providnošću, manja (pregledač samo pokazuje)."""
    s = SLIKE.get(sid)
    if not s:
        return jsonify({"greska": "nema slike"}), 404
    w = int(request.args.get("w", 900))
    oznaka = uuid.uuid5(uuid.NAMESPACE_URL, repr((s["putanja"], w, sorted(
        (k, s["pod"].get(k)) for k in ("crna", "bela", "zasicenje", "jasnoca", "preset", "jacina_preseta"))))).hex
    if oznaka in request.if_none_match:
        return "", 304                    # ista slika i boja: pregledač zadrži svoju (pozadina menja putanju)
    im = _obojena(sid)
    if im is None:
        return jsonify({"greska": "nema slike"}), 404
    sl = im.copy()
    sl.thumbnail((w,) * 2, Image.LANCZOS)
    b = io.BytesIO()
    sl.save(b, "PNG")
    odg = send_file(io.BytesIO(b.getvalue()), mimetype="image/png")
    odg.headers["Cache-Control"] = "no-cache"
    odg.set_etag(oznaka)
    return odg


def _solja_tabak() -> dict | None:
    """1.41.0: broj šolja po tabaku i marke su podešavanje Šolje (kartica Tabak), ne pojedine pripreme —
    inače korpa štampa po 1 jer stavke nose staro `sol` (Mirko, 18.12.2026: 14 šolja, a 3 na tabak)."""
    g = _solja_podesavanja(profili.ucitaj()).get("tabak")
    if not isinstance(g, dict):
        return None
    return {"kom": int(max(1, min(solja.MAKS_KOM, int(g.get("kom") or 1)))), "linije": bool(g.get("linije", True))}


def _solja_stranice(t: dict):
    """A4 tabaci posla; broj šolja po tabaku i linije iz kartice Tabak (zajedničko za sve pripreme Šolje)."""
    tek = _solja_dizajn()
    g = _solja_tabak()
    if g:
        tek["sol"] = g
    stavke, popuni = _posao(t, "solja")
    if not stavke:
        return tek, [], popuni
    return tek, solja.tabaci(stavke, tek["sol"]["kom"], popuni), popuni


def _solja_list(dpi: float, t: dict | None = None):
    tek, stranice, _ = _solja_stranice(t or {})
    b = solja.pdf_tabaka(stranice[:1] or [[tek]], _obojena, tek["sol"]["linije"])
    return tek, prelom.iscrtaj(b, dpi)[0]


@app.get("/api/solja/pregled")
def solja_pregled():
    """Prvi A4 posla kako ide u štampač (bez ogledala: njega radi drajver) - za prozor pre štampe."""
    _, im = _solja_list(60, _parametri())
    b = io.BytesIO()
    im.save(b, "JPEG", quality=85)
    odg = send_file(io.BytesIO(b.getvalue()), mimetype="image/jpeg")
    odg.headers["Cache-Control"] = "no-store"
    return odg


@app.post("/api/solja/korekcija")
@profili.menja
def solja_korekcija():
    t = request.get_json(force=True, silent=True) or {}
    d = profili.ucitaj()
    d.setdefault("solja", {})["korekcija_sive"] = bool(t.get("ukljuceno", True))
    profili.sacuvaj(d)
    return solja_stanje()


@app.post("/api/solja/kalibracija")
@profili.menja
def solja_kalibracija():
    """Izmeren razmak između linija za sečenje na odštampanom listu (treba 100 mm)."""
    t = request.get_json(force=True, silent=True) or {}
    try:
        izm = float(t.get("izmereno"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "poruka": "Upiši izmereni razmak u mm."}), 400
    if not 80 <= izm <= 120:
        return jsonify({"ok": False, "poruka": "Razmak mora biti oko 100 mm."}), 400
    d = profili.ucitaj()
    sp = d.setdefault("solja", {})
    staro = float(sp.get("kalibracija") or 100.0)
    sp["kalibracija"] = round(staro * 100.0 / izm, 2)   # list je odštampan sa starim faktorom
    profili.sacuvaj(d)
    dnevnik.upisi("kalibracija", "šolja: izmereno %.1f mm" % izm, faktor=sp["kalibracija"])
    return jsonify({"ok": True, "kalibracija": sp["kalibracija"]})


@app.post("/api/solja/plan")
def solja_plan():
    tek, stranice, _ = _solja_stranice(_parametri())
    return jsonify({"ok": True, "tabaka": len(stranice), "komada": sum(len(x) for x in stranice),
                    "po_tabaku": tek["sol"]["kom"]})


@app.post("/api/solja/pdf")
def solja_pdf():
    tek, stranice, _ = _solja_stranice(_parametri())
    if not stranice:
        return jsonify({"ok": False, "poruka": "Nema šolja za PDF."}), 400
    ime = "solja_%s.pdf" % time.strftime("%Y%m%d_%H%M%S")
    os.makedirs(IZLAZ, exist_ok=True)
    with open(os.path.join(IZLAZ, ime), "wb") as f:
        f.write(solja.pdf_tabaka(stranice, _obojena, tek["sol"]["linije"]))
    dnevnik.upisi("solja pdf", ime)
    return jsonify({"ok": True, "ime": ime})


@app.post("/api/solja/stampac")
@profili.menja
def solja_izaberi_stampac():
    t = request.get_json(force=True, silent=True) or {}
    d = profili.ucitaj()
    sp = _solja_podesavanja(d)
    if t.get("stampac") != sp.get("stampac"):
        sp["stampac"] = t.get("stampac") or None
        sp.pop("drajver", None)            # podešavanja su vezana za štampač
    profili.sacuvaj(d)
    return solja_stanje()


@app.post("/api/solja/tabak")
def solja_tabak():
    t = request.get_json(force=True, silent=True) or {}
    with profili.BRAVA:
        d = profili.ucitaj()
        g = _solja_podesavanja(d).setdefault("tabak", {"kom": 1, "linije": True})
        if "kom" in t:
            g["kom"] = int(max(1, min(solja.MAKS_KOM, int(t.get("kom") or 1))))
        if "linije" in t:
            g["linije"] = bool(t["linije"])
        profili.sacuvaj(d)
    return jsonify({"ok": True, "tabak": _solja_tabak()})


@app.post("/api/solja/drajver")
def solja_drajver():
    """Otvori Epsonov prozor; Mirko izabere preset „Šolja A4“, app ga zapamti (ogledalo radi drajver)."""
    try:
        import stampa_win
    except ImportError:
        return jsonify({"ok": False, "poruka": "Štampa radi samo na Windowsu."}), 501
    d = profili.ucitaj()
    ime = _solja_stampac(d)
    if not ime:
        return jsonify({"ok": False, "poruka": "Nema štampača za šolje (Epson L8050)."}), 400
    staro = _solja_podesavanja(d).get("drajver") or None
    if staro and staro.get("stampac") != ime:
        staro = None
    try:
        z = stampa_win.zapamti_podesavanja(ime, staro)
    except Exception as e:
        return _greska("solja", e, "Podešavanja drajvera nisu zapamćena. Detalji su u dnevniku.", "drajver " + ime)
    if z is None:
        return jsonify({"ok": False, "otkazano": True})
    with profili.BRAVA:
        d = profili.ucitaj()
        _solja_podesavanja(d)["drajver"] = z
        profili.sacuvaj(d)
    dnevnik.upisi("solja", "zapamćena podešavanja drajvera", stampac=ime)
    return solja_stanje()


@app.post("/api/solja/stampaj")
def solja_stampaj():
    try:
        import stampa_win
    except ImportError:
        return jsonify({"ok": False, "poruka": "Štampa radi samo na Windowsu, na mašini sa štampačem."}), 501
    t0 = time.time()
    t = request.get_json(force=True, silent=True) or {}
    tek, stranice, popuni = _solja_stranice(t)
    if not stranice:
        return jsonify({"ok": False, "poruka": "Nema šolja za štampu."}), 400
    d = profili.ucitaj()
    ime = _solja_stampac(d)
    drj = _solja_podesavanja(d).get("drajver")
    if not ime:
        return jsonify({"ok": False, "poruka": "Nema štampača za šolje (Epson L8050)."}), 400
    if not drj or drj.get("stampac") != ime:
        return jsonify({"ok": False, "drajver": False,
                        "poruka": "Prvo zapamti podešavanja drajvera (preset Šolja A4)."}), 400
    f = float(_solja_podesavanja(d).get("kalibracija") or 100.0) / 100.0   # svoja kalibracija (L8050)
    kopija = len(stranice)
    try:
        if popuni:                       # iste šolje: jedan list, kopije pravi drajver
            b = solja.pdf_tabaka(stranice[:1], _obojena, tek["sol"]["linije"])
            izv = stampa_win.odstampaj_list_solja(ime, drj, _za_solju(prelom.iscrtaj(b, 300)[0], f, d), kopija)
        else:                            # korpa: svaki tabak je drugačiji
            for st in stranice:
                b = solja.pdf_tabaka([st], _obojena, tek["sol"]["linije"])
                izv = stampa_win.odstampaj_list_solja(ime, drj, _za_solju(prelom.iscrtaj(b, 300)[0], f, d), 1)
    except Exception as e:
        return _greska("stampa", e, "Štampa nije uspela. Detalji su u dnevniku.", "šolja na " + ime)
    izv["listova"] = kopija
    dnevnik.upisi("stampa", "šolja: %d listova, %s" % (kopija, ime),
                  sekundi_ukupno=round(time.time() - t0, 1), kopije_drajver=izv.get("kopije_drajver"))
    izv["ok"] = True
    return jsonify(izv)


def _za_solju(im, f, d):
    """List za L8050: korekcija sive (sublimaciono mastilo, Podešavanja → Šolja), pa kalibracija veličine."""
    if _solja_podesavanja(d).get("korekcija_sive", True):
        im = solja.korekcija_sive(im)
    return solja.kalibrisi(im, f)


@app.post("/api/solja/kontrolni")
def solja_kontrolni():
    """Kontrolni list za kalibraciju Šolje: tri prazne šolje sa linijama za sečenje (razmak 100 mm)."""
    try:
        import stampa_win
    except ImportError:
        return jsonify({"ok": False, "poruka": "Štampa radi samo na Windowsu, na mašini sa štampačem."}), 501
    d = profili.ucitaj()
    ime = _solja_stampac(d)
    drj = _solja_podesavanja(d).get("drajver")
    if not ime:
        return jsonify({"ok": False, "poruka": "Nema štampača za šolje (Epson L8050)."}), 400
    if not drj or drj.get("stampac") != ime:
        return jsonify({"ok": False, "poruka": "Prvo zapamti podešavanja drajvera (preset Šolja A4)."}), 400
    f = float(_solja_podesavanja(d).get("kalibracija") or 100.0) / 100.0
    prazna = solja.sredi({})
    try:
        b = solja.pdf_tabaka([[prazna] * solja.MAKS_KOM], _obojena, True)
        stampa_win.odstampaj_list_solja(ime, drj, _za_solju(prelom.iscrtaj(b, 300)[0], f, d), 1)
    except Exception as e:
        return _greska("stampa", e, "Štampa nije uspela. Detalji su u dnevniku.", "kontrolni list šolje")
    dnevnik.upisi("stampa", "kontrolni list šolje, " + ime)
    return jsonify({"ok": True})


@app.post("/api/solja/sacuvaj")
def solja_sacuvaj():
    """Šolja u biblioteku: fascikla sa solja.json, slikama i pregledom; otvara se klikom u Biblioteci."""
    t = request.get_json(force=True, silent=True) or {}
    dok = solja.sredi(t["dok"]) if isinstance(t.get("dok"), dict) else _solja_dizajn()   # `dok`: stavka iz korpe (1.31.0)
    return _sacuvaj_dok(dok, _koren("solja"), t.get("naziv") or "Šolja", "solja.json",
                        lambda: solja.papir(dok, _obojena, 60), t.get("prepisi"))


@app.post("/api/solja/otvori")
def solja_otvori():
    """Otvori sačuvanu šolju: slike idu u Nedavno (Šolja), dokument postaje tekući."""
    t = request.get_json(force=True, silent=True) or {}
    dok = _otvori_dok(_koren("solja"), t.get("put", ""), "solja.json", solja.sredi)
    if dok is None:
        return jsonify({"ok": False, "poruka": "Šolja nije pronađena."}), 404
    _solja_upisi(dok)
    return jsonify({"ok": True, "dok": dok})


# ------------------------------------------------------------- biblioteka editora (Prelom, Šolja)

def _sacuvaj_dok(dok: dict, koren: str, naziv: str, ime_json: str, pregled_fn, prepisi: str | None = None):
    """Fascikla sa dokumentom, kopijama slika (slike/) i pregled.jpg.
    `prepisi`: ime postojeće pripreme iste vrste koja se menja (otvorena iz biblioteke)."""
    naziv = biblioteka._bezbedno(naziv)
    koren, greska = _cilj_cuvanja(koren, {"prepisi": prepisi, "projekat": (request.get_json(silent=True) or {}).get("projekat")})
    if greska:
        return jsonify({"ok": False, "poruka": greska}), 400
    os.makedirs(koren, exist_ok=True)
    if prepisi:
        try:
            put = biblioteka._postojeca(koren, prepisi)
        except ValueError:
            return jsonify({"ok": False, "poruka": "Neispravno ime pripreme."}), 400
        if not os.path.isfile(os.path.join(put, ime_json)):
            return jsonify({"ok": False, "poruka": "Nema te pripreme u biblioteci."}), 404
    else:
        put = os.path.join(koren, biblioteka._jedinstveno(koren, naziv))
    parovi = {}
    objekti = [o for s in dok["strane"].values() for o in s["scena"]["objekti"]] + list(dok.get("stari") or [])
    for o in objekti:
        if o.get("t") == "slika" and o.get("sid") in SLIKE:
            src = SLIKE[o["sid"]]["putanja"]
            ime = o["sid"] + os.path.splitext(src)[1].lower()
            parovi["slike/" + ime] = src
            o["fajl"] = "slike/" + ime
            o["ime"] = SLIKE[o["sid"]]["ime"]
            o["boja"] = {k: SLIKE[o["sid"]]["pod"].get(k) for k in
                         ("crna", "bela", "zasicenje", "jasnoca", "preset", "jacina_preseta")}
    dok["ime"] = os.path.basename(put)
    biblioteka.slike_u_pripremu(put, [(src, rel) for rel, src in parovi.items()])   # F8: isto kao list Printera
    biblioteka.upisi_json(os.path.join(put, ime_json), dok)
    biblioteka.ocisti_slike(put, ime_json)
    try:
        pregled_fn().save(os.path.join(put, "pregled.jpg"), "JPEG", quality=85)
    except Exception as e:
        dnevnik.greska("biblioteka", e, "pregled " + naziv)
    dnevnik.upisi("biblioteka", "sačuvano " + os.path.basename(put))
    return jsonify({"ok": True, "fascikla": os.path.basename(put)})


def _zameni_sid(fab, stari: str, novi: str):
    """Fabric JSON: slika nosi sid i adresu; posle otvaranja iz biblioteke sid je nov."""
    if isinstance(fab, dict):
        if fab.get("type") == "image" and fab.get("sid") == stari:
            fab["sid"] = novi
            fab["src"] = "/api/solja/slika/%s?w=1600" % novi
        for v in fab.values():
            _zameni_sid(v, stari, novi)
    elif isinstance(fab, list):
        for v in fab:
            _zameni_sid(v, stari, novi)


def _ista_u_redu(ime: str, src: str, boja: dict) -> str | None:
    """sid slike iz Nedavno tekućeg dela app sa istim imenom, sadržajem i bojom (ili None)."""
    import filecmp
    m = _modul()
    for sid in REDOSLED:
        x = SLIKE.get(sid) or {}
        if (x.get("modul") or "ramic") != m or x.get("ime") != ime:
            continue
        if any(x["pod"].get(k) != v for k, v in boja.items() if k in x["pod"]):
            continue
        try:
            if filecmp.cmp(x["putanja"], src, shallow=False):
                return sid
        except OSError:
            pass   # nema fajla na disku: nije ista, uvozi se kao nova
    return None


def _otvori_dok(koren: str, rel: str, ime_json: str, sredi_fn):
    """Sačuvan dokument: slike idu u Nedavno tekućeg dela app i dobijaju nov sid."""
    try:
        put = _unutar(koren, rel)
        dok = sredi_fn(biblioteka.procitaj_json(os.path.join(put, ime_json)))
    except (ValueError, OSError):
        return None
    novi = {}
    for s in dok["strane"].values():
        for o in s["scena"]["objekti"] + (list(dok.get("stari") or []) if s is dok["strane"]["lice"] else []):
            if o.get("t") != "slika" or not o.get("fajl"):
                continue
            if o["fajl"] not in novi:
                src = biblioteka.u_pripremi(put, o["fajl"])
                if not os.path.isfile(src):
                    continue
                isti = _ista_u_redu(o.get("ime") or os.path.basename(src), src, o.get("boja") or NEUTRALNO)
                if isti:                   # ista slika sa istom bojom je već u Nedavno: bez duplikata
                    novi[o["fajl"]] = isti
                    REDOSLED.remove(isti)
                    REDOSLED.insert(0, isti)
                    stari, o["sid"] = o.get("sid"), isti
                    _zameni_sid(s["fabric"], stari, isti)
                    continue
                os.makedirs(RADNA, exist_ok=True)
                dest = os.path.join(RADNA, uuid.uuid4().hex[:10] + os.path.splitext(src)[1])
                shutil.copy2(src, dest)
                novi[o["fajl"]] = _upisi(o.get("ime") or os.path.basename(src), dest,
                                         o.get("boja") or NEUTRALNO)["id"]
            stari, o["sid"] = o.get("sid"), novi[o["fajl"]]
            _zameni_sid(s["fabric"], stari, o["sid"])
    dok["ime"] = os.path.basename(put)
    _sacuvaj_red()
    return dok


# ------------------------------------------------------------- prelom (letak, vizitka..., SPEC §7)

PRELOM_FAJL = os.path.join(OVDE, "podaci", "prelom.json")
DMPAPER_A3 = 8


def _prelom_dok() -> dict:
    try:
        with open(PRELOM_FAJL, "r", encoding="utf-8") as f:
            return prelom.sredi(json.load(f))
    except (OSError, ValueError):
        return prelom.sredi(None)


def _prelom_upisi(dok: dict):
    os.makedirs(os.path.dirname(PRELOM_FAJL), exist_ok=True)
    tmp = PRELOM_FAJL + ".cuva"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dok, f, ensure_ascii=False)
    os.replace(tmp, PRELOM_FAJL)


@app.get("/api/prelom")
def prelom_stanje():
    return jsonify({"ok": True, "dok": _prelom_dok(), "formati": prelom.FORMATI, "papiri": prelom.PAPIRI,
                    "fontovi": prelom.spisak_fontova()})


@app.post("/api/prelom")
def prelom_cuvaj():
    t = request.get_json(force=True, silent=True) or {}
    dok = prelom.sredi(t.get("dok"))
    _prelom_upisi(dok)
    return jsonify({"ok": True})


@app.get("/api/prelom/font")
def prelom_font():
    """TTF za pregledač: isti fajl koji ide u PDF, pa su mere slova iste."""
    put = prelom.put_fonta(request.args.get("ime", ""), request.args.get("s", "r"))
    if not put or not os.path.isfile(put):
        return jsonify({"greska": "nema fonta"}), 404
    odg = send_file(put, mimetype="font/ttf")
    odg.headers["Cache-Control"] = "max-age=86400"
    return odg


@app.post("/api/prelom/font")
def prelom_dodaj_font():
    """Mirkov font (.ttf) ide u podaci/fontovi; reportlab mora da ga pročita, inače ne ide u PDF."""
    f = request.files.get("fajl")
    if not f or not f.filename.lower().endswith(".ttf"):
        return jsonify({"ok": False, "poruka": "Treba TTF fajl (.ttf)."}), 400
    os.makedirs(prelom.FONTOVI_MOJI, exist_ok=True)
    ime = biblioteka._bezbedno(os.path.splitext(os.path.basename(f.filename))[0]) + ".ttf"
    put = os.path.join(prelom.FONTOVI_MOJI, ime)
    f.save(put)
    try:
        prelom._pokrivenost(put)
    except Exception:
        os.remove(put)
        return jsonify({"ok": False, "poruka": "Ovaj font ne može da ide u PDF (verovatno OpenType/CFF)."}), 400
    dnevnik.upisi("prelom", "dodat font " + ime)
    return jsonify({"ok": True, "fontovi": prelom.spisak_fontova() if prelom.fontovi(True) else []})


def _prelom_slika(sid):
    return _obojena(sid)              # original sa providnošću i bojom iz kartice Boja


def _prelom_pdf(dok: dict, strane=None, tabaka=None):
    return prelom.pdf(dok, _prelom_slika, strane, tabaka)


def _prelom_listovi(t: dict):
    stavke, popuni = _posao(t, "prelom")
    return (prelom.tabaci(stavke, popuni) if stavke else []), stavke, popuni


@app.post("/api/prelom/provera")
def prelom_provera():
    """Plan posla i upozorenja (za karticu Tabak i prozor pre štampe)."""
    t = request.get_json(force=True, silent=True) or {}
    if t.get("dok"):                          # kartica Tabak: tekući, nesačuvan dokument
        dokovi = [prelom.sredi(t["dok"])]
        try:
            listovi = prelom.tabaci([(dokovi[0], dokovi[0]["tabak"]["kolicina"])], True)
        except ValueError:
            listovi = []
    else:
        try:
            listovi, stavke, _ = _prelom_listovi(t)
        except ValueError as e:
            return jsonify({"ok": True, "upozorenja": [str(e)], "tabaka": 0, "komada": 0,
                            "raspored": None, "ledja": False, "papiri": []})
        dokovi = [x for x, _ in stavke]
    upoz = []
    for x in dokovi[:50]:
        for u in prelom.provera(x, "lice", _prelom_slika) + prelom.provera(x, "ledja", _prelom_slika):
            if u not in upoz:
                upoz.append(u)
    R = listovi[0][0] if listovi else None
    return jsonify({"ok": True, "upozorenja": upoz,
                    "raspored": R and {k: R[k] for k in ("pw", "ph", "rot", "k", "r", "n", "polozeno")},
                    "tabaka": len(listovi), "komada": sum(len(k) for _, _, k in listovi),
                    "ledja": any(prelom.ima_ledja(x) for x in dokovi),
                    "papiri": sorted({x["tabak"]["papir"] for x in dokovi})})


@app.get("/api/prelom/pregled")
def prelom_pregled():
    """Prvi tabak posla, jedna strana, kako ide u štampač - za prozor pre štampe."""
    t = _parametri()
    strana = "ledja" if t.get("strana") == "ledja" else "lice"
    try:
        listovi, _, _ = _prelom_listovi(t)
        im = prelom.iscrtaj(prelom.pdf_tabaka(listovi[:1], _prelom_slika, [strana]), 50)[0]
    except (ValueError, IndexError):
        im = Image.new("RGB", (413, 585), "white")
    bb = io.BytesIO()
    im.save(bb, "JPEG", quality=85)
    odg = send_file(io.BytesIO(bb.getvalue()), mimetype="image/jpeg")
    odg.headers["Cache-Control"] = "no-store"
    return odg


@app.post("/api/prelom/pdf")
def prelom_napravi_pdf():
    t = _parametri()
    try:
        listovi, _, _ = _prelom_listovi(t)
    except ValueError as e:
        return jsonify({"ok": False, "poruka": str(e)}), 400
    if not listovi:
        return jsonify({"ok": False, "poruka": "Nema šta da se stavi u PDF."}), 400
    b = prelom.pdf_tabaka(listovi, _prelom_slika)
    ime = "prelom_%s.pdf" % time.strftime("%Y%m%d_%H%M%S")
    os.makedirs(IZLAZ, exist_ok=True)
    with open(os.path.join(IZLAZ, ime), "wb") as f:
        f.write(b)
    dnevnik.upisi("prelom pdf", ime, tabaka=len(listovi))
    return jsonify({"ok": True, "ime": ime})


@app.post("/api/prelom/okretanje")
def prelom_okretanje():
    """Probni list za obostranu štampu: lice „1“ gore levo, poleđina „2“ tačno iza nje (okretanje po dužoj ivici)."""
    try:
        import stampa_win
    except ImportError:
        return jsonify({"ok": False, "poruka": "Štampa radi samo na Windowsu, na mašini sa štampačem."}), 501
    from PIL import ImageFont
    t = request.get_json(force=True, silent=True) or {}
    strana = "ledja" if t.get("strana") == "ledja" else "lice"
    d = profili.ucitaj()
    ime, _, ulaz = _cilj(d)
    if _je_solja_stampac(d, ime):
        return jsonify({"ok": False, "poruka": "%s je štampač za šolje. Izaberi drugi štampač." % ime}), 400
    k = 300 / 25.4
    sl = Image.new("RGB", (round(210 * k), round(297 * k)), "white")
    g = ImageDraw.Draw(sl)
    cx = 50 if strana == "lice" else 160               # iza tačke (x, y) lica je (210 − x, y) poleđine
    try:
        font = ImageFont.truetype(prelom.put_fonta("IBM Plex Sans", "b") or "arial.ttf", round(60 * k))
    except Exception:
        font = ImageFont.load_default()
    g.ellipse([(cx - 32) * k, 28 * k, (cx + 32) * k, 92 * k], outline="black", width=round(1.2 * k))
    g.text((cx * k, 60 * k), "1" if strana == "lice" else "2", fill="black", font=font, anchor="mm")
    for x in (cx,):                                     # strelica „gore“
        g.line([(x * k, 120 * k), (x * k, 100 * k)], fill="black", width=round(1.5 * k))
        g.line([((x - 6) * k, 106 * k), (x * k, 100 * k), ((x + 6) * k, 106 * k)], fill="black", width=round(1.5 * k))
    if strana == "ledja" and profili.app_iz(d).get("ledja_180"):
        sl = sl.rotate(180)
    m = printer.kalibrisi([0, 0, 210, 297], (210, 297), profili.faktor(d))
    try:
        r = stampa_win.odstampaj_listove([[(sl, m)]], stampac=ime, medij=1, ulaz=ulaz, kopija=1,
                                         naziv="Košnica Print - okretanje")
    except Exception as e:
        return _greska("stampa", e, "Štampa nije uspela. Detalji su u dnevniku.", "probni list okretanja")
    return jsonify({"ok": True, **r})


@app.post("/api/prelom/stampaj")
def prelom_stampaj():
    """Jedna strana (lice ili poleđina) svih tabaka posla; poleđina ide posle okretanja papira."""
    try:
        import stampa_win
    except ImportError:
        return jsonify({"ok": False, "poruka": "Štampa radi samo na Windowsu, na mašini sa štampačem."}), 501
    t0 = time.time()
    t = request.get_json(force=True, silent=True) or {}
    strana = "ledja" if t.get("strana") == "ledja" else "lice"
    try:
        listovi, _, popuni = _prelom_listovi(t)
    except ValueError as e:
        return jsonify({"ok": False, "poruka": str(e)}), 400
    if not listovi:
        return jsonify({"ok": False, "poruka": "Nema šta da se štampa."}), 400
    for R, d0, _ in listovi:
        P = prelom.papir(d0["tabak"]["papir"])
        if not P["stampa"]:
            return jsonify({"ok": False, "poruka": "%s se ne štampa ovde: napravi PDF za štampariju." % P["ime"]}), 400
    d = profili.ucitaj()
    ime, _, ulaz = _cilj(d)
    if _je_solja_stampac(d, ime):
        return jsonify({"ok": False, "poruka": "%s je štampač za šolje (sublimaciona boja). Izaberi drugi štampač." % ime}), 400
    pp = printer.sredi(d.get("printer"))       # Prelom štampa na papir Printera
    f = profili.faktor(d)

    mer = {"priprema": 0.0}

    def strana_lista(R, lst):
        tp = time.time()
        sl = prelom.iscrtaj(prelom.pdf_tabaka([lst], _prelom_slika, [strana]), 300)[0]
        mere = (R["pw"], R["ph"])
        m = printer.kalibrisi([0, 0, mere[0], mere[1]], mere, f)
        if R["polozeno"]:                       # štampač dobija uspravan list
            m = printer.na_uspravan(m, mere)
            sl = sl.rotate(90, expand=True)
        if strana == "ledja" and profili.app_iz(d).get("ledja_180"):
            sl = sl.rotate(180)                 # ovaj štampač/ulaz okreće list drugačije (probni list za okretanje)
        mer["priprema"] += time.time() - tp
        return [(sl, m)]

    izv = {"listova": 0, "upozorenja": []}
    try:
        if popuni:                              # isti tabak: jednom, kopije pravi drajver
            R, d0, _ = listovi[0]
            r = stampa_win.odstampaj_listove([strana_lista(R, listovi[0])], stampac=ime, medij=pp["medij"],
                                             ulaz=ulaz, kopija=len(listovi), probno=bool(t.get("probno")),
                                             format_papira=DMPAPER_A3 if d0["tabak"]["papir"] == "A3" else None,
                                             naziv="Košnica Print - Prelom")
            izv.update(r)
        else:                                   # korpa: tabaci se razlikuju, šalju se po četiri
            for i in range(0, len(listovi), 4):
                deo = listovi[i:i + 4]
                papir = deo[0][1]["tabak"]["papir"]
                r = stampa_win.odstampaj_listove([strana_lista(R, x) for x in deo for R in [x[0]]],
                                                 stampac=ime, medij=pp["medij"], ulaz=ulaz, kopija=1,
                                                 probno=bool(t.get("probno")),
                                                 format_papira=DMPAPER_A3 if papir == "A3" else None,
                                                 naziv="Košnica Print - Prelom")
                izv["upozorenja"] += r.get("upozorenja") or []
                izv["listova"] += r.get("listova", 0)
    except Exception as e:
        return _greska("stampa", e, "Štampa nije uspela. Detalji su u dnevniku.", "prelom %s na %s" % (strana, ime))
    izv["ok"] = True
    # napust i marke uvek idu u rub štampača; to nije greška pa se ne javlja (1.32.3)
    izv["upozorenja"] = [u for u in izv.get("upozorenja") or [] if not u.startswith("deo slike pada u rub")]
    dnevnik.upisi("stampa", "prelom %s: %d tabaka, %s" % (strana, izv.get("listova", 0), ime),
                  sekundi_ukupno=round(time.time() - t0, 1), sekundi_priprema=round(mer["priprema"], 1),
                  upozorenja="; ".join(izv.get("upozorenja") or []) or None)
    return jsonify(izv)


@app.post("/api/prelom/sacuvaj")
def prelom_sacuvaj():
    """Prelom u biblioteku: fascikla sa prelom.json, slikama i pregledom lica."""
    t = request.get_json(force=True, silent=True) or {}
    dok = prelom.sredi(t["dok"]) if isinstance(t.get("dok"), dict) else _prelom_dok()   # `dok`: stavka iz korpe (1.31.0)
    return _sacuvaj_dok(dok, _koren("prelom"), t.get("naziv") or "Prelom", "prelom.json",
                        lambda: prelom.iscrtaj(prelom.pdf_komada(dok, _prelom_slika), 50)[0], t.get("prepisi"))


@app.post("/api/prelom/otvori")
def prelom_otvori():
    """Otvori sačuvan prelom: slike idu u Nedavno (Prelom), dokument postaje tekući."""
    t = request.get_json(force=True, silent=True) or {}
    dok = _otvori_dok(_koren("prelom"), t.get("put", ""), "prelom.json", prelom.sredi)
    if dok is None:
        return jsonify({"ok": False, "poruka": "Prelom nije pronađen."}), 404
    _prelom_upisi(dok)
    return jsonify({"ok": True, "dok": dok})


def vec_radi(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.4)
        return s.connect_ex(("127.0.0.1", port)) == 0


def _health(url: str) -> dict | None:
    import urllib.request
    try:
        with urllib.request.urlopen(url + "/health", timeout=2) as o:
            z = json.loads(o.read())
        return z if z.get("app") == version.APP_NAME else None
    except Exception:
        return None  # nema servera ili nije ova app: pozivalac odlučuje šta dalje


def prikazi_postojeci(url: str) -> bool:
    """P3: drugi start (Windows mu je dao prvi plan) prenosi to pravo na pokrenutu app, pa tek onda /api/prikazi."""
    import urllib.request
    pid = (_health(url) or {}).get("pid")
    if pid:
        prozor.appwindow.allow_foreground(pid)
    try:
        z = urllib.request.Request(url + "/api/prikazi", data=b"{}", headers={"Content-Type": "application/json"},
                                   method="POST")
        return b'"ok":true' in urllib.request.urlopen(z, timeout=3).read().replace(b" ", b"")
    except Exception:
        return False  # ne odgovara: prozor otvara pozivalac


def port_slobodan(port: int) -> bool:
    """V2: stari server prestane da odgovara pre nego što pusti port, zato bind, a ne connect."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        if sys.platform != "win32":     # TIME_WAIT ne smeta; na Windows-u SO_REUSEADDR bi prošao i na zauzetom portu
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False


def _cekaj_port(port: int, sekundi: float) -> bool:
    kraj = time.time() + sekundi
    while not port_slobodan(port):
        if time.time() >= kraj:
            return False
        time.sleep(0.2)
    return True


def ugasi_stari(port: int, cekaj: float = 15.0) -> bool:
    """V2: /api/ugasi, pa čekanje porta; ako ga stari server ove app i dalje drži, gasi se njegov pid (iz /health).
    False = port je zauzet i novi server se ne diže."""
    import urllib.request
    url = "http://127.0.0.1:%d" % port
    pid = (_health(url) or {}).get("pid")
    try:
        z = urllib.request.Request(url + "/api/ugasi", data=b'{"ostavi_prozor": true}',
                                   headers={"Content-Type": "application/json"}, method="POST")
        urllib.request.urlopen(z, timeout=3).read()
    except Exception as e:
        dnevnik.upisi("restart", "stari server ne odgovara na /api/ugasi", razlog=type(e).__name__)
    if _cekaj_port(port, cekaj):
        return True
    if pid and int(pid) != os.getpid():
        dnevnik.upisi("restart", "stari server nije pustio port, gasim ga", pid=pid)
        try:
            if sys.platform == "win32":
                import subprocess
                subprocess.run(["taskkill", "/F", "/PID", str(int(pid))], capture_output=True, creationflags=0x08000000)
            else:
                import signal
                os.kill(int(pid), signal.SIGTERM)
        except OSError as e:
            dnevnik.greska("restart", e, "stari server (pid %s) nije ugašen" % pid)
        if _cekaj_port(port, 5.0):
            return True
    dnevnik.applog.get("restart").error("port %d je i dalje zauzet, novi server se ne pokreće", port)
    return False


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8733))
    url = "http://127.0.0.1:%d" % port
    import update
    update.init(OVDE_APP, version_file="version.py", launcher="server.py")

    if "--restart" in sys.argv:
        # posle azuriranja: stari server se gasi (prozor ostaje i sam se ucita), pa se dize novi
        if not ugasi_stari(port):
            sys.exit(1)
        sys.argv.append("--bez-pregledaca")
    # Dvoklik dok vec radi: ne rusi se na "port zauzet", samo otvori prozor.
    elif vec_radi(port):
        if not prikazi_postojeci(url):
            prozor.otvori(url)
        sys.exit(0)

    if "--restart" not in sys.argv and update.on_start():
        sys.exit(0)  # V5 git klon: povučena nova verzija je pokrenuta, ona otvara prozor
    ucitaj_red()  # posle provere da li app već radi: drugi klik ne dira radne kopije
    threading.Thread(target=prelom.fontovi, daemon=True).start()   # Windows fontovi za Prelom, keš u podaci/fontovi.json
    d, r = _stanje()
    print("Priprema magneta")
    print("  ram        %s  (prozor %.2f x %.2f, rez %.2f x %.2f)"
          % (r.naziv, r.prozor_s, r.prozor_v, r.rez_s, r.rez_v))
    print("  kalibracija %.2f %%" % profili.stampac_iz(d)["kalibracija"])
    print("  otvori      http://127.0.0.1:%d" % port)
    vlastiti = prozor.vlastiti_dostupan()
    dnevnik.upisi("prozor", "sopstveni (WebView2)" if vlastiti else "Edge --app")
    if "--bez-pregledaca" not in sys.argv and not vlastiti:
        threading.Timer(1.0, prozor.otvori, args=(url,)).start()

    def ugasi_iz_ikonice():
        dnevnik.upisi("gasenje", "ikonica pored sata")
        prozor.zatvori()
        os._exit(0)
    prozor.ikonica(url, ugasi_iz_ikonice)
    dnevnik.upisi("start", version.label(), port=port)
    if vlastiti:
        # prozor mora na glavnu nit, server ide u svoju; restart posle azuriranja otvara novi prozor
        threading.Thread(target=lambda: app.run(host="127.0.0.1", port=port, debug=False, threaded=True,
                                                use_reloader=False), name="server", daemon=True).start()
        try:
            prozor.vlastiti(url, ugasi_iz_ikonice)
        except Exception as e:
            dnevnik.upisi("prozor", "sopstveni nije uspeo, Edge --app: %s" % e)
            prozor.VLASTITI["da"] = False
            prozor.otvori(url)
            while True:
                time.sleep(3600)
        os._exit(0)
    app.run(host="127.0.0.1", port=port, debug=False, threaded=True)
