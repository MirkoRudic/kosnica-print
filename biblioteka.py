#!/usr/bin/env python3
"""
Biblioteka pripremljenih slika.

Priprema = izvorna slika + sva podesavanja + mera rama na kom je radjena.
Cuva se kao obicna fascikla, da se i bez aplikacije vidi sta je unutra:

    <biblioteka>/<naziv>/
        priprema.json     podesavanja, ram, datum
        izvor.<ext>       kopija izvorne slike, netaknuta
        pregled.jpg       slicica za listu

Fascikla biblioteke se bira u Podesavanjima. Podrazumevano ide u Dokumenta,
da korisnik moze da je kopira ili bekapuje bez aplikacije.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import time

import dnevnik

OVDE = os.path.dirname(os.path.abspath(__file__))
PODACI = os.path.join(OVDE, "podaci")


def podrazumevana_fascikla(ime_fascikle: str = "Foto Ramići") -> str:
    dom = os.path.expanduser("~")
    for ime in ("Documents", "Dokumenti"):
        p = os.path.join(dom, ime)
        if os.path.isdir(p):
            return os.path.join(p, ime_fascikle)
    return os.path.join(dom, ime_fascikle)


def _bezbedno(ime: str) -> str:
    ime = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", (ime or "").strip())
    ime = re.sub(r"\s+", " ", ime).strip(" .")
    return ime[:80] or "priprema"


def _postojeca(koren: str, fascikla: str) -> str:
    """Putanja postojeće pripreme po TAČNOM imenu fascikle (ne skraćenom); nikad van korena biblioteke."""
    f = (fascikla or "").strip()
    if not f or f in (".", "..") or any(z in f for z in '/\\:') or f != os.path.basename(f):
        raise ValueError("neispravno ime fascikle: %r" % fascikla)
    put = os.path.join(koren, f)
    if os.path.isdir(put) or not os.path.isdir(koren):
        return put
    # priprema premeštena u podfasciklu biblioteke (raspoređivanje finala, 1.24.0): jedinstveno po imenu
    nadjene = [os.path.join(g, f) for g, fas, _ in os.walk(koren) if f in fas]
    if len(nadjene) > 1:
        raise ValueError("više priprema se zove %r" % fascikla)
    return nadjene[0] if nadjene else put


def _jedinstveno(koren: str, ime: str) -> str:
    kandidat, n = ime, 2
    while os.path.exists(os.path.join(koren, kandidat)):
        kandidat = "%s (%d)" % (ime, n)
        n += 1
    return kandidat


def osiguraj(koren: str) -> str:
    os.makedirs(koren, exist_ok=True)
    return koren


# ------------------------------------------------------------------ pisanje

def sacuvaj(koren: str, naziv: str, izvor_putanja: str, pod: dict,
            ram: dict, pregled=None, prepisi: str | None = None) -> dict:
    """
    Snimi pripremu.

    Podrazumevano se NIKAD ne prepisuje postojeca: ako je naziv zauzet,
    dobija broj na kraju. Prepisivanje se trazi izricito, preko `prepisi`.
    """
    osiguraj(koren)
    if prepisi:  # samo postojeća priprema u ovoj biblioteci, po tačnom imenu
        put = _postojeca(koren, prepisi)
        if not os.path.isfile(os.path.join(put, "priprema.json")):
            raise ValueError("nema pripreme %r za prepisivanje" % prepisi)
    else:
        put = os.path.join(koren, _jedinstveno(koren, _bezbedno(naziv)))
    os.makedirs(put, exist_ok=True)

    nastavak = os.path.splitext(izvor_putanja)[1].lower() or ".jpg"
    cilj = os.path.join(put, "izvor" + nastavak)
    # F8: nov izvor prvo pod privremenim imenom; stara slika i priprema.json ostaju dok novi nisu celi
    tmp = None
    if os.path.abspath(izvor_putanja) != os.path.abspath(cilj):
        tmp = os.path.join(put, "novi-izvor.cuva")
        _kopiraj(izvor_putanja, tmp)

    if pregled is not None:
        p = pregled.copy()
        p.thumbnail((360, 360))
        p.convert("RGB").save(os.path.join(put, "pregled.jpg"), quality=86)

    zapis = {
        "naziv": naziv or os.path.basename(put),
        "fascikla": os.path.basename(put),
        "izvor": os.path.basename(cilj),
        "izvorno_ime": os.path.basename(izvor_putanja),
        "podesavanja": pod,
        "ram": ram,
        "izmenjeno": time.time(),
    }
    try:
        upisi_json(os.path.join(put, "priprema.json"), zapis, indent=2)
    except BaseException:
        if tmp:
            _ukloni(tmp)
        raise
    if tmp:
        os.replace(tmp, cilj)
        for stari in os.listdir(put):
            p = os.path.join(put, stari)
            if stari.startswith("izvor.") and not os.path.samefile(p, cilj):   # samefile: izvor.JPG = izvor.jpg na Windows-u
                os.remove(p)
    return zapis


def _ukloni(fajl: str) -> None:
    try:
        os.remove(fajl)
    except OSError:
        pass  # privremeni fajl: original je netaknut, a sledeće čuvanje ga prepisuje


def _kopiraj(izvor: str, cilj: str) -> None:
    """Cela kopija ili ništa: prekinuta kopija ne ostaje na disku."""
    try:
        shutil.copy2(izvor, cilj)
    except BaseException:
        _ukloni(cilj)
        raise


def upisi_json(fajl: str, zapis: dict, indent: int | None = None) -> None:
    """F8: privremeni fajl + os.replace; prethodna ispravna verzija ostaje kao .rezerva (kao profili.sacuvaj)."""
    tmp = fajl + ".cuva"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(zapis, f, ensure_ascii=False, indent=indent)
            f.flush()
            os.fsync(f.fileno())
        if os.path.exists(fajl):
            try:
                _procitaj(fajl)
                rez = fajl + ".rezerva"
                shutil.copyfile(fajl, rez + ".cuva")
                os.replace(rez + ".cuva", rez)
            except (OSError, ValueError) as e:       # trenutni fajl je pokvaren: ne postaje rezerva
                dnevnik.greska("biblioteka", e, "rezerva nije napravljena: %s" % fajl)
        os.replace(tmp, fajl)
    except BaseException:
        _ukloni(tmp)
        raise


def _procitaj(fajl: str) -> dict:
    with open(fajl, "r", encoding="utf-8") as f:
        z = json.load(f)
    if not isinstance(z, dict):
        raise ValueError("priprema nije zapis")
    return z


def procitaj_json(fajl: str) -> dict:
    """Pokvaren zapis pripreme → .rezerva, uz red u dnevniku (L6); bez rezerve izuzetak ide dalje."""
    try:
        return _procitaj(fajl)
    except (OSError, ValueError) as e:
        if not os.path.isfile(fajl + ".rezerva"):
            raise
        dnevnik.greska("biblioteka", e, "zapis nije pročitan, učitava se rezerva: %s" % fajl)
        return _procitaj(fajl + ".rezerva")


def slike_u_pripremu(put: str, parovi: list[tuple[str, str]]) -> None:
    """Prelom, Šolja i list Printera: `parovi` = (izvor, "slike/ime"). Stare slike ostaju dok nov zapis nije upisan."""
    os.makedirs(os.path.join(put, "slike"), exist_ok=True)
    for izvor, rel in parovi:
        cilj = os.path.join(put, *rel.split("/"))
        if os.path.exists(cilj) and os.path.samefile(izvor, cilj):
            continue
        _kopiraj(izvor, cilj + ".cuva")
        os.replace(cilj + ".cuva", cilj)


def ocisti_slike(put: str, ime_json: str) -> None:
    """Posle upisa: briše iz slike/ ono što ne pominju ni nov zapis ni njegova rezerva."""
    tekst = ""
    for f in (ime_json, ime_json + ".rezerva"):
        p = os.path.join(put, f)
        if os.path.isfile(p):
            with open(p, "r", encoding="utf-8") as h:
                tekst += h.read()
    fas = os.path.join(put, "slike")
    for ime in os.listdir(fas):
        p = os.path.join(fas, ime)
        if os.path.isfile(p) and json.dumps("slike/" + ime, ensure_ascii=False) not in tekst:
            try:
                os.remove(p)
            except OSError as e:
                dnevnik.greska("biblioteka", e, "stara slika nije obrisana: %s" % p)


def obrisi(koren: str, fascikla: str) -> bool:
    try:
        put = _postojeca(koren, fascikla)
    except ValueError:
        return False
    if not os.path.isdir(put) or not os.path.exists(os.path.join(put, "priprema.json")):
        return False
    shutil.rmtree(put)
    return True


# ------------------------------------------------------------------ citanje

def spisak(koren: str) -> list[dict]:
    if not os.path.isdir(koren):
        return []
    out = []
    for ime in os.listdir(koren):
        put = os.path.join(koren, ime)
        fajl = os.path.join(put, "priprema.json")
        if not os.path.isfile(fajl):
            continue
        try:
            z = procitaj_json(fajl)
        except (OSError, ValueError) as e:
            dnevnik.greska("biblioteka", e, "priprema bez ispravne rezerve, nije u spisku: %s" % ime)
            continue
        z["fascikla"] = ime
        z["ima_pregled"] = os.path.isfile(os.path.join(put, "pregled.jpg"))
        out.append(z)
    out.sort(key=lambda z: z.get("izmenjeno", 0), reverse=True)
    return out


def ucitaj(koren: str, fascikla: str) -> dict | None:
    try:
        put = _postojeca(koren, fascikla)
    except ValueError:
        return None
    fajl = os.path.join(put, "priprema.json")
    if not os.path.isfile(fajl):
        return None
    z = procitaj_json(fajl)
    z["fascikla"] = fascikla
    z["putanja_izvora"] = u_pripremi(put, z.get("izvor"))
    if not os.path.isfile(z["putanja_izvora"]):
        for ime in os.listdir(put):
            if ime.startswith("izvor."):
                z["putanja_izvora"] = os.path.join(put, ime)
                break
    return z


def u_pripremi(put: str, rel) -> str:
    """Putanja fajla koji zapis pripreme pominje, ili "" kad vodi van njene fascikle (zapis može biti podmetnut)."""
    koren = os.path.realpath(put)
    p = os.path.realpath(os.path.join(koren, str(rel or "")))
    try:
        return p if p != koren and os.path.commonpath([koren, p]) == koren else ""
    except ValueError:          # drugi disk
        return ""


def putanja_pregleda(koren: str, fascikla: str) -> str | None:
    p = os.path.join(koren, _bezbedno(fascikla), "pregled.jpg")
    return p if os.path.isfile(p) else None
