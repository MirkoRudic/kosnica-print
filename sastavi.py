#!/usr/bin/env python3
"""
Sastavlja static/index.html iz delova.

Interfejs se pise u tri fajla da bi se nalazilo sta se menja:
    static/deo_glava.html    <head> i CSS
    static/deo_telo.html     markup, sa oznakom __SPRAJT__ na mestu ikonica
    static/deo_skripta.html  <script> i zatvaranje strane
    static/ikone.svg         Tabler sprajt, ulepljuje se umesto __SPRAJT__
    static/appwindow.js      VAJB modul (desni klik, P3), ulepljuje se pre skripte
    static/pill.js, hold.js  VAJB moduli (UI33: pilula klizi, brisanje držanjem), isto pre skripte
    static/deo_solja.js      Šolja, ulepljuje se na // __SOLJA__ u deo_skripta.html
    static/deo_prelom.js     Prelom, ulepljuje se na // __PRELOM__

CSS i JS se ulepljuju u index.html, pa nema spoljnih fajlova koje bi
pregledac mogao da drzi u kesu (zato UI11 ovde nema sta da resava).

Pokretanje posle svake izmene dela:   python sastavi.py
"""
import os
import sys

OVDE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(OVDE, "static")


def procitaj(ime):
    with open(os.path.join(S, ime), "r", encoding="utf-8") as f:
        return f.read()


def main():
    telo = procitaj("deo_telo.html")
    if "__SPRAJT__" not in telo:
        print("deo_telo.html nema oznaku __SPRAJT__", file=sys.stderr)
        return 1
    strana = (procitaj("deo_glava.html")
              + telo.replace("__SPRAJT__", procitaj("ikone.svg").strip())
              + "<script>\n" + procitaj("appwindow.js").strip() + "\n</script>\n"  # VAJB modul (P3), ulepljen
              + "<script>\n" + procitaj("pill.js").strip() + "\n" + procitaj("hold.js").strip() + "\n</script>\n"  # VAJB moduli (UI33)
              + procitaj("deo_skripta.html").replace("// __SOLJA__", procitaj("deo_solja.js"))
              .replace("// __PRELOM__", procitaj("deo_prelom.js")))
    put = os.path.join(S, "index.html")
    with open(put, "w", encoding="utf-8", newline="\n") as f:
        f.write(strana)
    print("index.html: %d KB" % (len(strana.encode("utf-8")) // 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main())
