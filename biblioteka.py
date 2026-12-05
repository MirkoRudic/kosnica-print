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


def podrazumevana_fascikla() -> str:
    dom = os.path.expanduser("~")
    for ime in ("Documents", "Dokumenti"):
        p = os.path.join(dom, ime)
        if os.path.isdir(p):
            return os.path.join(p, "Foto Ramići")
    return os.path.join(dom, "Foto Ramići")


def _bezbedno(ime: str) -> str:
    ime = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", (ime or "").strip())
    ime = re.sub(r"\s+", " ", ime).strip(" .")
    return ime[:80] or "priprema"


def _postojeca(koren: str, fascikla: str) -> str:
    """Putanja postojeće pripreme po TAČNOM imenu fascikle (ne skraćenom); nikad van korena biblioteke."""
    f = (fascikla or "").strip()
    if not f or f in (".", "..") or any(z in f for z in '/\\:') or f != os.path.basename(f):
        raise ValueError("neispravno ime fascikle: %r" % fascikla)
    return os.path.join(koren, f)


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
    # F8: novi izvor prvo pod privremenim imenom; stari izvor i priprema.json ostaju dok novi nisu celi
    tmp = None
    if os.path.abspath(izvor_putanja) != os.path.abspath(cilj):
        tmp = os.path.join(put, "novi-izvor" + nastavak + ".cuva")
        shutil.copy2(izvor_putanja, tmp)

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
        _upisi(os.path.join(put, "priprema.json"), zapis)
    except BaseException:
        if tmp:
            os.remove(tmp)
        raise
    if tmp:
        os.replace(tmp, cilj)
        for stari in os.listdir(put):
            if stari.startswith("izvor.") and stari != os.path.basename(cilj):
                os.remove(os.path.join(put, stari))
    return zapis


def _upisi(fajl: str, zapis: dict) -> None:
    """F8: privremeni fajl + os.replace; prethodna ispravna verzija ostaje kao .rezerva (kao profili.sacuvaj)."""
    tmp = fajl + ".cuva"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(zapis, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass  # pola-upisan privremeni fajl: original je ionako netaknut
        raise
    if os.path.exists(fajl):
        try:
            _procitaj(fajl)
            shutil.copyfile(fajl, fajl + ".rezerva")
        except (OSError, ValueError):
            pass  # trenutni fajl je pokvaren: ne postaje rezerva
    os.replace(tmp, fajl)


def _procitaj(fajl: str) -> dict:
    with open(fajl, "r", encoding="utf-8") as f:
        return json.load(f)


def procitaj_pripremu(fajl: str) -> dict:
    """Pokvaren priprema.json → .rezerva, uz red u dnevniku (L6); bez rezerve izuzetak ide dalje."""
    try:
        return _procitaj(fajl)
    except (OSError, ValueError) as e:
        dnevnik.greska("biblioteka", e, "priprema.json nije pročitan: %s" % fajl)
        z = _procitaj(fajl + ".rezerva")
        dnevnik.upisi("biblioteka", "učitana rezerva", fajl=fajl)
        return z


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
            z = procitaj_pripremu(fajl)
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
    z = procitaj_pripremu(fajl)
    z["fascikla"] = fascikla
    z["putanja_izvora"] = os.path.join(put, z.get("izvor", ""))
    if not os.path.isfile(z["putanja_izvora"]):
        for ime in os.listdir(put):
            if ime.startswith("izvor."):
                z["putanja_izvora"] = os.path.join(put, ime)
                break
    return z


def putanja_pregleda(koren: str, fascikla: str) -> str | None:
    p = os.path.join(koren, _bezbedno(fascikla), "pregled.jpg")
    return p if os.path.isfile(p) else None
