# Košnica Print

Lokalna aplikacija za pripremu i štampu fotografija za 3D štampane ramove i magnete.

Prozor samo crta interfejs. Obrada slike i izvoz rade u Python procesu na računaru,
pa između slike i štampača nema ničega što bi je skaliralo. To je ceo razlog za aplikaciju.

---

## Instalacija

`git clone https://github.com/MirkoRudic/kosnica-print` u `D:\VAJB\kosnica-print`, pa dvoklik na **`Install Kosnica Print.vbs`**.
Napravi okruženje, prečicu **Košnica Print** na Desktopu i otvori app.

---

## Pokretanje i gašenje

Dupli klik na prečicu **Košnica Print** na Desktopu. App se otvara u svom prozoru
(ako WebView2 nije dostupan, u Edge prozoru) na `http://127.0.0.1:8733`.

**Gašenje:** X na prozoru, dugme za gašenje dole levo pored Podešavanja, ili ikonica pored sata → Ugasi.
Dvostruko pokretanje samo dovede postojeći prozor napred.

Red slika (Nedavno) i podešavanja svake slike ostaju posle gašenja i ažuriranja.

### Kad nešto ne radi

Pokreni **`pokreni.bat`** u folderu aplikacije: isto pokretanje, ali sa vidljivim prozorom
u kom se čitaju greške. Taj prozor je server, pa se njegovim zatvaranjem gasi i aplikacija.
Dnevnik je i u Podešavanja → Dnevnik.

---

## Kako se radi

1. **Uvezi** slike: JPG, PNG, HEIC, TIFF, WebP, BMP ili PDF (prva strana). Više odjednom.
2. Slika se uklapa u prozor rama od ivice do ivice; kadar se pomera prevlačenjem i zumom,
   a ima i rotaciju i ogledalo.
3. Po želji: **Automatski sredi sliku**, preset (sličice su na izabranoj slici), boja.
4. **Štampaj** ili **Napravi PDF umesto štampe**: app slaže koliko komada staje na A4, sa crticama za rez.

Seče se po zamišljenoj liniji između dve naspramne crtice. Slika ide preko reza (napust),
da promašaj skalpela ne ostavi belu prugu. Beli rub PDF skena se skida sam; za skenirane
JPG/PNG uključi to u Podešavanja → Biblioteka.

---

## Kalibracija (po štampaču)

1. Podešavanja → Kalibracija → **Odštampaj kontrolni list** (linija od 150 mm).
2. Izmeri liniju **šublerom**. Razlika od 1 mm na 150 je 0,7 %, dovoljno da slika ne uđe u prorez.
3. **Upiši meru.** Faktor se primenjuje pri pripremi slike, ne u drajveru.

Kontrolni list se štampa sa trenutnim faktorom, pa ponovna provera samo dotera faktor
(od 1.5.0; ranije je svaka druga kalibracija vraćala grešku). Kad je kalibrisano, linija izlazi 150,0 mm.

---

## Profili ramova

Podešavanja → Ramovi. Mere se upisuju **izmerene na odštampanom ramu**, ne projektovane:
PLA se skuplja oko 0,7 % (prozor projektovan 69,60 × 48,00 izašao je 69,10 × 47,70).
Postoji i „Izmeri iz STL-a“. Ram koji sa napustom ne staje na list se ne prihvata.

---

## Fajlovi

```
server.py        lokalni server i API (Flask, 127.0.0.1:8733)
obrada.py        nivoi, jasnoća, kadar, napust, preseti, uvoz (PDF, HEIC)
tabak.py         raspored na A4, crtice za rez, lenjir, PDF
stampa_win.py    direktna štampa na Windows-u
profili.py       ramovi, štampači, kalibracija (podaci/profili.json)
biblioteka.py    sačuvane pripreme u biblioteci
static/          interfejs (index.html se sastavlja: python sastavi.py)
podaci/          profili.json, red.json (Nedavno), radne kopije slika, dnevnik
izlaz/           napravljeni PDF-ovi
tests/           python -m unittest discover tests
```
