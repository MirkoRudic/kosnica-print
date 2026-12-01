# Košnica Print — pun QA (R20), 01.12.2026

Polazna verzija 1.4.3 (`main`, 7ef360c), popravke na grani `qa-2026-12-01` → 1.5.0. Postupak: `vajb-osnova/moduli/qa/QUALITY_ASSURANCE.md`.

## Ukratko
| Nađeno | Potvrđeno | Popravljeno | Ostalo | Krugova |
|---|---|---|---|---|
| 59 nalaza od 5 pregledača (dosta ponavljanja) + 2 GREŠKE iz `provera.py` | 16 od 16 proverenih | 16 + 2 iz kruga 2 + 3 iz kruga 3 | P2 sa spiska ispod | 3 |

Polazno: nijedan test, `provera.py` 2 GREŠKE (F9, P3). Na kraju: 29 testova (svaki pada bez svoje popravke), `provera.py` bez GREŠKE.

## Popravljeno
| Nalaz | Šta je bilo | Popravka | Test / provera |
|---|---|---|---|
| F9 (provera.py), SEC-1…5 (P0) | Bilo koja stranica na računaru mogla je da menja kalibraciju (tiho pogrešne mere), ubaci fotografiju sa diska u red i pošalje 100.000 kopija na štampu, pokvari `profili.json` (app ne startuje), ugasi app; preko DNS rebindinga da čita slike sa celog diska i briše fascikle | `localguard.py` 1.0 u `before_request` | `test_localguard.py` |
| LOG-1, DOK-1 (P0) | Kontrolni list se štampa sa trenutnim faktorom, a nova mera je PREPISIVALA faktor: svaka druga kalibracija vraćala je grešku (npr. otisak 151,5 mm umesto 150) | Mera se računa od faktora kojim je list odštampan; ponovljen upis daje isti faktor; mera van ±10 % i ukupno van 85–115 % se odbijaju sa porukom (sada vidljivom) | `test_kalibracija.py` |
| LOG-2, PRA-2 (P0) | `profili.json` bez atomskog upisa i brave: čitanje u toku upisa → 500, prekinut upis → app ne startuje, istovremeni zahtevi gube ramove | Atomski upis, `.rezerva`, pokvaren fajl → rezerva, `@profili.menja` | `test_profili.py` |
| KOR-1 (P0) | PDF sa velikom stranom (A1) renderovan na 400 dpi: >4 GB RAM, server pada | Najviše 7000 px po dužoj strani | `PdfTest` |
| SEC-4 (P1) | `/api/podaci` prihvatao pokvarena podešavanja (500 i posle restarta) | Provera pre upisa | `test_profili.py` |
| B2, KOR-4, PRA-1 (P1) | Red slika i kadriranje nestajali pri restartu/ažuriranju; kopije u `podaci/slike` rasle zauvek | `podaci/red.json` (sa bravom), zaostale kopije se brišu pri startu; pokvaren red ništa ne briše | `test_red.py` |
| A3, LOG-3 (P1) | Raster: pregled i otisak različiti (tačka u pikselima izvora) | Tačka i zamućenje srazmerni slici | `RasterTest` |
| A2, LOG-4 (P1) | Jasnoća 30 (podrazumevana!) nije imala dejstvo, 29 i 31 jesu | Primenjuje se uvek — **ranije sačuvane pripreme sada izlaze malo kontrastnije** | `JasnocaTest` |
| A4, LOG-5 (P1) | Orijentacija birana bez mesta za lenjir: manje komada po listu | Lenjir se računa pri izboru | `test_raspored.py` |
| C5, KOR-2 (P1) | Beli rub PDF skena ostajao u prozoru rama (~0,6 mm, napust ga udvostruči) | Rub se skida do kraja | `PdfTest` |
| A5, DOK-2 (P1) | SPEC: „beli rub se skida“, za JPG/PNG nije bilo načina | Prekidač u Podešavanja → Biblioteka | Chromium |
| C2, KOR-3 (P1) | Biblioteka nudila `pregled.jpg`; otvoren, dobijao je podešavanja pripreme još jednom → pogrešan isečak niske rezolucije na papiru | Drvo nudi samo izvor; priprema se otvara iz izvora, pod svojim imenom | `test_putanje.py` |
| B3, B4, LOG-8 (P1/P2) | `prepisi` pisao/brisao van biblioteke; `_unutar` propuštao susedne fascikle; duga imena brisala tuđu pripremu | Tačno ime fascikle, `commonpath` | `test_putanje.py` |
| B6, LOG-6 | Ram veći od lista prihvaćen, pa 500 na tabaku i PDF-u | Odbija se | `test_profili.py` |
| C4, KOR-9 | Sličice preseta na poslednje uvezenoj, ne na izabranoj slici | `?sid=` | `test_red.py` |
| C3, KOR-5 (P1) | Uzak prozor: bočni skrol, editor nestaje | Kolone jedna ispod druge | Chromium 390/1280 |
| P3 (provera.py) | Meni pregledača na desni klik | `appwindow.js` ulepljen, `writingsuggestions=false` | provera.py |
| KOR-8 | Poruka kalibracije u oblasti Ramovi (nevidljiva) | Svoja poruka u Kalibraciji | — |
| DOK-3…10, PRA-5, PRA-9 | PROCITAJ zastareo, STATUS 1.4.0, update.py mešan, restartuj/osvezi.bat tražili stari folder | Osveženo; update.py 1.4 | — |

## Odluke (Mirko: „odluči ti“)
Izuzeci upisani u AGENTS.md: V5 (bez samoinstalacije, kao Nadzor), P1 (pythonw.exe do P8), P4/UI18 (Ugasi dole levo, bez zaglavlja — kako SPEC kaže), UI12/P9 (bez „O programu“ i „Deinstaliraj“ do P8), UI17 (bez Poništi), P11 (`os._exit`; stanje se čuva odmah), UI4 dopuna (izvorni select i izbor boje).

## Na spisku (P2, nije menjano)
- Posle pokvarenog `red.json` radne kopije prežive samo jedan start (`.pokvaren` ostaje za ručni povratak).
- POST `/api/podaci` (ne koristi ga interfejs) ne proverava `kalibracija_lista` ni opseg kalibracije.
- `pdf2image` rezerva (bez PyMuPDF) nema granicu 7000 px.
- Ram visok 263–285 mm koji staje samo bez lenjira se odbija (lenjir se bira pri štampi).
- Beli rub: 1 px se seče i kad ruba nema (≈0,06 mm).
- `_postojeca` propušta „…“ na Windows-u (samo ako je biblioteka baš fascikla pripreme).
- Ako `profili.json` nestane a `.rezerva` postoji, pravi se podrazumevani umesto rezerve.
- LOG-7: pregled tabaka sabija sliku sa napustom u okvir reza (~3 %); PDF i štampa su tačni.
- LOG-11: predugo ime fajla obori ceo uvoz.
- KOR-7 (`title=` na 17 elemenata), KOR-10 (tema bez „Sačuvaj“), PRA-10/11 (izvorni meniji, format brojeva), DOK-10 jednokratne dijagnostičke skripte u korenu (predlog: `alati/`), DOK-11/PRA-12 ATTEMPTS bez datuma.

## Nije provereno
Windows: štampa (`stampa_win.py`), WebView2, `.vbs`/`.bat`, ikonica pored sata. **Prva stvar u radionici:** odštampati kontrolni list i izmeriti — treba da izađe 150,0 mm (ako je stari faktor bio pogrešan zbog greške u kalibraciji, upisati meru jednom).

## Potrošnja
11 agenata (5 pregledača, 3 potvrde, 3 ponovne provere), ~1,7 M tokena agenata, ~90 min.
