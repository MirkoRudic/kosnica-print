# Košnica Print

Lokalna aplikacija za pripremu i štampu: fotografije za 3D štampane ramove i magnete (Ramić),
slike na A4 (Printer), vizitke i letke sa napustom (Prelom) i sublimacija na šolje (Šolja).

Prozor samo crta interfejs. Obrada slike i izvoz rade u Python procesu na računaru,
pa između slike i štampača nema ničega što bi je skaliralo. To je ceo razlog za aplikaciju.

---

## Pokretanje i gašenje

Dupli klik na prečicu **Košnica Print** na Desktopu. App se otvara u svom prozoru
(ako WebView2 nije dostupan, u Edge prozoru) na `http://127.0.0.1:8733`.

**Gašenje:** X na prozoru, dugme za gašenje **gore desno** pored Podešavanja, ili ikonica pored sata → Ugasi.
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
4. **Štampaj** → prozor **Pre štampe** (štampač, papir, šta se štampa, komada i tabaka):
   **Pošalji na štampač** ili **Sačuvaj kao PDF**. App slaže koliko komada staje na A4, sa crticama za rez.

Seče se po zamišljenoj liniji između dve naspramne crtice. Slika ide preko reza (napust),
da promašaj skalpela ne ostavi belu prugu. Beli rub PDF skena se skida sam; za skenirane
JPG/PNG uključi to u Podešavanja → Slike.

---

## Delovi app

Tabovi u zaglavlju: **Printer · Prelom · Šolja · Magnet · Ramić** (Magnet još nema sadržaj).
App pamti koji je deo bio otvoren.

- **Ramić** — fotografija u prozor 3D štampanog rama ili magneta, raspored na A4 sa crticama za rez.
- **Printer** — jedna ili više slika na A4, margine po stranama, svoj papir i svoja biblioteka.
- **Prelom** — vizitka, letak, razglednica, plakat: komad sa napustom raspoređen na tabak (A4, A3, SRA3).
- **Šolja** — papir za sublimaciju 210 × 100 mm, 3D pregled šolje, 1–3 šolje po tabaku, štampa samo na Epson L8050.

Svaki deo ima svoj Nedavno, svoju biblioteku, svoju **Korpu** (leva kolona, između Nedavno i
Biblioteke) i svoje oblasti u Podešavanjima. Korpa ostaje posle gašenja.

**Korpa:** „Dodaj u korpu“ dole desno stavlja tekuću pripremu u korpu; prevlačenjem se menja
redosled, × briše red, kanta prazni korpu, klik na red otvara tu pripremu za izmenu.
U prozoru Pre štampe „Šta se štampa“ bira celu korpu, opseg redova ili tekuću sliku.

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
tabak.py         raspored na A4 za Ramić, crtice za rez, lenjir, PDF
printer.py       slike na A4 u delu Printer (PDF i štampa)
prelom.py        Prelom: PDF i štampa tabaka (reportlab, pymupdf)
solja.py         Šolja: papir 210 × 100 mm, 1–3 šolje po tabaku
stampa_win.py    direktna štampa na Windows-u
profili.py       ramovi, štampači, kalibracija (podaci/profili.json)
biblioteka.py    sačuvane pripreme u biblioteci
stl_mere.py      „Izmeri iz STL-a“ za profile ramova
prozor.py        sopstveni prozor app (WebView2, Edge kao rezerva)
version.py       verzija app
update.py        samoažuriranje iz git repoa
applog.py        dnevnik po danu (podaci/logs)
localguard.py    propušta samo zahteve sa 127.0.0.1
sastavi.py       sastavlja static/index.html iz delova
static/          interfejs (index.html se sastavlja: python sastavi.py)
fontovi/         fontovi Ožiljka za Prelom i Šolju
podaci/          profili.json, red.json (Nedavno), korpa.json (korpe svih delova),
                 solja.json, fontovi.json, radne kopije slika, dnevnik (logs/)
izlaz/           napravljeni PDF-ovi
tests/           python -m unittest discover tests
```
