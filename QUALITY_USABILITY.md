# Košnica Print — korisnički pregled smislenosti (R20)

Dnevnik pregleda; ništa se ne briše. Sledeći pregled prvo čita ovaj fajl: ponovo proverava ISPRAVLJENO i OTVORENO, poredi klikove po zadatku, ne predlaže ODBIJENO bez novog razloga.
Statusi: OTVORENO · ISPRAVLJENO <verzija> · PREDLOG (čeka Mirka) · ODBIJENO — razlog.

## Pregled 1 — 08.12.2026, verzija 1.9.0
Agent bez koda i istorije, samo SPECIFICATION.md + pregledač (Playwright, Linux, bez štampača → „Sačuvaj kao PDF“). Test slike: foto1–4.jpg (jednobojne sa krugom), siroka.jpg, uska.jpg; logo.png je bio prazan (providan), HEIC fajla nije bilo — **sledeći put dati pravi logo i HEIC**.

### Zadaci (Tipični zadaci iz SPEC-a)
| # | Zadatak | Uspeo | Klikova | Gde je zapelo |
|---|---|---|---|---|
| 1 | Ramić: foto, ram, kadar, c/b, 2 kom | da (JPG) | 12 | ram se bira samo u Podešavanja → Ramovi |
| 2 | Ramić: 4 slike na jedan tabak | da | 11 | po slici: klik u Nedavno + Dodaj u korpu |
| 3 | Printer: A4 bez ivica, 3 kopije | da | 8 | — |
| 4 | Printer: 6 slika 10×15, ponovi sutra | delimično | 15 | na A4 staju 2 po 10×15; biblioteka čuva sliku, ne posao |
| 5 | Prelom: vizitka obostrano, 100 kom, PDF | da | 18 | vizitka uspravna; T ne kuca odmah; oznaka formata zastarela |
| 6 | Prelom: letak A5, foto preko napusta, boja, 10 | da | 14 (+6 čišćenje) | nema „Nova“; komada ostalo 100 |
| 7 | Šolja: serija 037–056, svaka 5. drugi crtež | da | ~50 | zamena slike = brisanje + klik, 7 puta |
| 8 | Šolja: ime, 3D, jedan list | da | 8 | Pre štampe sam bira „Cela korpa“ |
| 9 | Biblioteka: otvori, izmeni, novo ime, štampaj | da | 9 | nesačuvan rad tiho zamenjen |
| 10 | Korpa: izbaci, premesti, deo korpe | da | 8 | korpa pokazivala brojač umesto rednog broja |
| 11 | Kalibracija + tema | da | 14 | „U redu“ zatvara Podešavanja; tema se ne pamti bez „Sačuvaj“ |

### Nalazi
| Id | Merilo | Deo | Nalaz | Vrsta | Status |
|---|---|---|---|---|---|
| N1 | ćorsokak | Prelom/Šolja | klik u Biblioteci menja nesačuvan rad bez pitanja | TOK | ISPRAVLJENO 1.10.0 (Sačuvaj / Ne čuvaj / Odustani) |
| N2 | višak | Prelom/Šolja | nema „Nova priprema“; brisanje element po element | TOK | ISPRAVLJENO 1.10.0 (dugme Nova) |
| N3 | protivrečnost | svi | Sačuvaj uvek pravi „(2)“, otvorena priprema se ne prepisuje; nova stavka se ne vidi | TOK | ISPRAVLJENO 1.10.0 (Sačuvaj menja otvorenu, Sačuvaj kao novu; stavka naglašena) |
| N4 | protivrečnost | Printer | posao sa više slika (list/korpa) ne može u biblioteku | TOK | ISPRAVLJENO 1.10.0 (Printer čuva ceo list) |
| N5 | protivrečnost | Printer, više slika | klik u Nedavno i bira i menja izabrano mesto | TOK | ISPRAVLJENO 1.10.0 (klik bira, prevlačenje stavlja na mesto) |
| N6 | nejasno | Pre štampe | podrazumevano „Cela korpa“ kad korpa nije prazna; „1 kom“ a štampa 3 (popuna tabaka) | TOK | ISPRAVLJENO 1.10.0 (uvek „Ova priprema“, natpis sa dopunom) |
| N7 | nejasno | svi | posle PDF-a nema poruke gde je fajl | SITNICA | ISPRAVLJENO 1.9.1 (poruka sa imenom fajla) |
| N8 | protivrečnost | Podešavanja | tema traži „Sačuvaj“, kalibracija i ram se čuvaju odmah | TOK | ISPRAVLJENO 1.10.0 (sve se čuva odmah) |
| N9 | ćorsokak | Kalibracija | poruka o grešci zatvarala celo Podešavanja | SITNICA | ISPRAVLJENO 1.9.1 (greška ostaje u kartici) |
| N10 | ćorsokak | Ramić | ram se bira samo u Podešavanjima | TOK | ISPRAVLJENO 1.10.0 (izbor rama u kartici Tabak) |
| N11 | nejasno | Prelom/Šolja | novi tekst nije odmah za kucanje | SITNICA | ISPRAVLJENO 1.9.1 |
| N12 | protivrečnost | Prelom | oznaka formata se nije osvežavala; vizitka uspravna | SITNICA + TOK | oznaka ISPRAVLJENO 1.9.1; položeno ISPRAVLJENO 1.10.0 |
| N13 | protivrečnost | Prelom/Šolja | komada nije deo pripreme (ostaje od prethodne) | TOK | ISPRAVLJENO 1.10.0 (komada u pripremi, nova = 1) |
| N14 | nejasno | Korpa | brojač umesto rednog broja | SITNICA | ISPRAVLJENO 1.9.1 (redni broj levo, brojač uz ime) |
| N15 | višak | Šolja serija | zamena slike = 3 radnje | TOK | ISPRAVLJENO 1.10.0 (prevuci na sliku = zamena) |
| N16 | doslednost | Šolja | desna kolona odsečena ispod 3D | SITNICA | ISPRAVLJENO 1.9.1 (3D niži) — proveriti na pravom ekranu |
| N17 | doslednost | svi | Otkaži/Odustani, Listova/Tabaka, kopija/kom, dva „Levo“ | SITNICA | ISPRAVLJENO 1.9.1; pregled jednog komada (Ramić/Printer) vs tabaka (editor) OTVORENO |
| N18 | neslaganje sa SPEC | Printer | SPEC pominjao „Štampaj N kopija“, klizač veličine, staro zaglavlje | SITNICA | ISPRAVLJENO 1.9.1 (SPEC) |
| N19 | nejasno | Šolja kalibracija | nema kontrolnog lista | SITNICA + TOK | ISPRAVLJENO 1.10.0 (dugme Odštampaj kontrolni list) |
| N20 | nejasno | Boja | auto sredi na jednobojnoj slici zacrni | — | OTVORENO (proveriti na pravoj fotografiji) |
| N21 | višak | Prelom/Šolja | otvaranje iz biblioteke dupliralo slike u Nedavno | SITNICA | ISPRAVLJENO 1.9.1 |
| N22 | doslednost | tema | lenjiri editora ostajali svetli posle promene teme | SITNICA | ISPRAVLJENO 1.9.1 |

### Dobro, ostaje
Isti kostur svuda (Nedavno/Korpa/Biblioteka, traka, kartice, Sačuvaj/Korpa/komada/Štampaj); jedan prozor Pre štampe sa upozorenjima; tačni PDF-ovi (marke, lenjir, lice/poleđina, serija 037–056, deo korpe); brojač; prevlačenje i izmena u korpi; Po tabaku/Tabaka i provera dpi; 3D odmah prati izmene; margina 0 objašnjena.

**08.12.2026:** Mirko odobrio svih 12 predloga toka rada → urađeno u 1.10.0, provereno skriptom u pregledaču (nove.py: 21 provera, sve prolaze). Sledeći pregled: ponovo izbrojati klikove za zadatke 1, 4, 6, 7, 9 i 11.
