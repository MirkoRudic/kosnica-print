# Košnica Print — pun QA (R20), 05.12.2026

**Pokrivenost 281/281 (OK 211, NALAZ 64, NE MOŽE 6); sveži prolaz: čist (drugi).**

Polazna verzija 1.5.0 (`main`, c49afa5), popravke na grani `qa-2026-12-05` → **1.5.2**. Na `main` ništa nije išlo (tiho ažuriranje u radionici ne vuče popravke dok se grana ne pogleda).

## Ukratko
| Nađeno | Potvrđeno (P0/P1 ≥ 80) | Popravljeno | Ostalo | Krugova |
|---|---|---|---|---|
| 46 nalaza od 5 pregledača + 1 P1 / 14 P2 iz svežih prolaza | 13 od 13 proverenih (+ S1) | 9 (+ localguard 1.2) | P2 spisak ispod; L1 kalibracija (P1, sigurnost 75) | 2 (sveži prolaz 1: S1; sveži prolaz 2: čist) |

## Popravljeno (svaka sa testom koji pada bez nje)
- **K1/PR1** uzak prozor (< 860 px) nije mogao da se skroluje — Štampaj, kartice, Podešavanja nedostupni (`test_uzak`).
- **K3 + S1** margina/razmak/ram pri kojima na list ne staje nijedan magnet: sada odbijeno na svim putevima (izbor, izmena, brisanje rama, margina, razmak, kalibracija, Iskoristi list do kraja, `/api/podaci`) jednom proverom `_ne_staje`; PDF/štampa kažu razlog; Štampaj ne piše „1 otisak“ kad je 0 (`test_tabak_ivica`, `test_ram_staje`).
- **L2** `provera.py` je menjao Mirkova podešavanja (ivica, razmak, ram) — sada samo `probno=1` (`test_provera`).
- **PR2/L9** `priprema.json` atomski sa rezervom; stari izvor se ne briše pre nego što je novi upisan (F8; izuzetak: jedna `.rezerva` pored fajla, upisano u AGENTS) (`test_biblioteka`).
- **PR3** greške ruta (500) idu u dnevnik sa tracebackom; korisnik dobija kratku poruku na srpskom, ne tekst izuzetka (`test_greske`).
- **PR4** appwindow 1.4: drugi start dovodi prozor napred (`allow_foreground`) — *nije provereno na Windows-u*.
- **PR5** restart posle ažuriranja po V2: bind proba porta do 15 s, pa gašenje starog procesa — *taskkill nije proveren na Windows-u*.
- **localguard 1.0 → 1.2** (iz vajb-osnova): tuđa stranica se odbija i za GET (bilo je samo za POST).

## Ostalo (nije popravljano)
- **L1 (P1, sigurnost 75):** mera sa lenjira na listu **sa slikama** deli se faktorom poslednjeg kontrolnog lista, ne faktorom kojim je taj list odštampan — tačno izmerenih 150,0 mm vraća staru grešku (sledeći otisak 151,49 mm). Treba Mirkova potvrda da li se ta mera koristi.
- **D3 (P1, 70):** SPEC „Nije provereno“ ne navodi šta nije provereno na pravom računaru (samo STATUS).
- P2: PR6 imena sa „…“ (UI1); D1/PR15 ATTEMPTS bez datuma; K2 dvoklik Sačuvaj ram → dva rama; K4 dvoklik na pripremu u Biblioteci; K5 tekuća slika/kartica posle osvežavanja; K6 izmene u poslednjih 120 ms; K8 klik van dijaloga; K9 papir prikazan ≠ sačuvan; K10 glif ⚠; L3/L13 API bez provere tipova (500); L4 nestao fajl obara PDF celog reda; L5 dva PDF-a u istoj sekundi isto ime; L7 negativan napust; L8 keš sličica popune; L10 `stariji_od=0`; L11 testovi pišu u pravi dnevnik; L12 update.py (popravljeno u modulu update 1.5 na grani vajb-osnova, kopija ovde još 1.4); L14 pregled pripreme dugog imena; B1 nema `X-Frame-Options`; B2 `izvor` iz priprema.json; B3 brisanje iz reda proverava putanju podniskom; PR7–PR14; svez: Iskoristi list do kraja ne uzima trenutne vrednosti, negativna margina kroz API, SPEC „< 860“ a granica je ≤ 860.

## Proveri ti
1. **Štampa na pravom štampaču** (najviše se koristi): Ramić → Štampaj → izaberi štampač i papir → odštampa se onoliko magneta koliko piše u dijalogu → ako ne, pošalji snimak dijaloga i `podaci/logs` dnevnik.
2. **Ažuriranje u radionici:** Podešavanja → Verzija → Ažuriraj odmah (kad grana uđe u main) → za ≤ 20 s prozor se sam osveži, u Task Manager-u jedan proces → ako ne, dnevnik.
3. **Prečica i prozor:** dvoklik na „Košnica Print“ → prozor bez adresne trake, ikonica pored sata; ponovni dvoklik dok radi → isti prozor napred; X → app se ugasi i ikonica nestane → ako ne, snimak + dnevnik.
4. **Izaberi… fascikla biblioteke:** Podešavanja → Biblioteka → Izaberi… → Windows prozor ispred app → putanja upisana → ako ne, snimak.

Potrošnja: 5 pregledača + 2 potvrde + 2 kruga popravki + 2 sveža prolaza; zajedno sa ostale 4 app 40 agenata, ~8 M tokena, ~2 h 10 min.

---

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
