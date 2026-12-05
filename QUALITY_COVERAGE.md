# QUALITY COVERAGE: kosnica-print

Napravio `vajb-osnova/moduli/qa/popis.py`. Status: OK | NALAZ <id> | NE MOŽE <razlog>. Prazno = nije provereno.
QA nije gotov dok `popis.py <app> --provera` ne prođe. Redove koje skripta ne vidi agent dopiše pre provere.

## SPEC (20)

Za svaki red: radi kako piše, u svakoj varijanti koja se na to odnosi.

| # | Vrsta | Stavka | Mesto | Status | Dokaz / nalaz |
|---|---|---|---|---|---|
| 1 | SPEC | 1. Pokretanje: Prečica „Košnica Print“ na Desktopu → app u sopstvenom prozoru (WebView2; b | SPECIFICATION.md:11 | NE MOŽE Windows: prečica, WebView2, ikonica pored sata | Mirko: dvoklik na prečicu „Košnica Print“ na Desktopu → otvori se prozor app bez adresne trake i bez crnog prozora, ikonica pored sata → ako ne, pošalji snimak ekrana i podaci/logs dnevnik od danas [korisnik-status] |
| 2 | SPEC | 1. Pokretanje: Drugi klik → otvori se postojeći prozor, ne druga app. | SPECIFICATION.md:12 | NE MOŽE Windows prozor (delimično u oblaku: drugi `python3 server.py` na istom portu izađe za 0,4 s sa kodom 0 i pozove POST /api/prikazi (200), server ostaje isti pid) | Mirko: dok app radi, ponovo dvoklik na prečicu → isti prozor dođe napred, ne otvori se drugi → ako se otvori drugi, pošalji snimak i dnevnik [korisnik-status] |
| 3 | SPEC | 1. Pokretanje: Ugasi (dole levo, pored Podešavanja) → gasi server. X na prozoru → isto (P4 | SPECIFICATION.md:13 | NE MOŽE X na WebView2 prozoru (Ugasi (dole levo) → potvrda „Ugasiti Košnicu Print?“ → Odustani ne gasi (health 200), Ugasi → „Aplikacija je zaustavljena.“ i /health ne odgovara, f15.py) | Mirko: klikni X na prozoru → app se zatvori i ikonica pored sata nestane → ako ikonica ostane, pošalji snimak i dnevnik [korisnik-status] |
| 4 | SPEC | 2. Slike: Uvezi ili prevuci sliku (JPEG, PNG, HEIC, TIFF, WebP, BMP, PDF — prva strana 400 | SPECIFICATION.md:16 | OK | [korisnik-status] uvezeni JPG, PNG, PDF (A4, rub skinut), dugo ime prevlačenjem (DragEvent drop) → tekuća i na vrhu reda; pokvaren.jpg → poruka „Ovo nisam uspeo da otvorim: · pokvaren.jpg“; beli rub JPG samo uz Podešavanja→Biblioteka (obrezi_rub False/True) (f2, f13). HEIC/TIFF/WebP/BMP nisu probani u pregledaču. |
| 5 | SPEC | 2. Slike: Red slika (Nedavno) i podešavanja svake slike ostaju posle gašenja, restarta i a | SPECIFICATION.md:17 | OK | [korisnik-status] red i podešavanja (preset, jačina, crna/bela, zasićenje, kontrast, zum, pomak, rotacija, ogledalo, popuna, boja) isti posle osvežavanja i posle SIGKILL+restarta servera (f3, f9); stare profile učitava (f16). Napomena: tekuća slika se ne pamti — K5 |
| 6 | SPEC | 2. Slike: App **nikad ne kadrira umesto mene**: slika se postavi od ivice do ivice; kadrir | SPECIFICATION.md:18 | OK | [korisnik-status] slika pokriva prozor (geom = smesti), vučenje mišem menja pomak_x/y i čuva se, dvoklik vraća zum 1 i centar (f3); izuzetak na uskom prozoru — K1 (točkić menja zum) |
| 7 | SPEC | 2. Slike: Rotacija i ogledalo vide se odmah i u pregledu i u izvozu. | SPECIFICATION.md:19 | OK | [korisnik-status] rot 90 + ogledalo → odmah u editoru (snimak 20) i u PDF-u (B0_pdf_rot.png, vrpce okrenute zajedno sa ćelijom rama) |
| 8 | SPEC | 2. Slike: Kartice: **Boja** (auto nivoi, preseti sa klizačem jačine 0–100; sličice preseta | SPECIFICATION.md:20 | OK | [korisnik-status] kartice Boja/Preklop/Tabak; preseti + jačina 0–100 vidljiva samo kad preset ≠ Original; sličice preseta na izabranoj slici (?sid); Automatski sredi menja crna/bela/zas/kontrast; Preklop: 4 načina, paleta, birač boje (#123456 sačuvan posle osvežavanja); pipeta bez EyeDropper-a → poruka (f3, f4) |
| 9 | SPEC | 2. Slike: Zatamnjenje pokazuje deo slike koji ispada iz prozora rama (bez natpisa „odsečen | SPECIFICATION.md:21 | OK | [korisnik-status] zatamnjenje oko prozora i oko reza, bez natpisa (snimci 11, 20, 31) |
| 10 | SPEC | 3. Tabak i štampa: Tabak: raspored na A4 po profilu rama, crtice za rez, broj kopija; Marg | SPECIFICATION.md:24 | NALAZ K3 | [korisnik-status] raspored, crtice, kopije i lenjir rade (snimak 41); prevelika Margina/Razmak se prihvata → pregled tabaka nestaje, PDF 500 |
| 11 | SPEC | 3. Tabak i štampa: Štampaj (uvek dole desno) → dijalog pre štampe: obim (podrazumevano **t | SPECIFICATION.md:25 | OK | [korisnik-status] Štampaj dole desno na 1024/1280/1600; dijalog: obim podrazumevano „Samo <tekuća>“, štampač, papir (3 kratka imena; ceo spisak tek uz svi_papiri), kopije, Ukupno/Listova, pregled tekuće slike (page.route lažni /api/stampaci, f6); dvoklik na Pošalji = 1 zahtev. Ostalo: K7, K9 |
| 12 | SPEC | 3. Tabak i štampa: Posle štampe → zasebna poruka o uspehu (nije isti prozor kao potvrda). | SPECIFICATION.md:26 | OK | [korisnik-status] posle lažnog uspeha dijalog štampe se zatvara i otvara se zaseban „Štampa“ — „Poslato na štampač: 2 list(a), 6 po listu.“ (f6) |
| 13 | SPEC | 3. Tabak i štampa: Kalibracija se primenjuje pri izradi tabaka, nikad u dijalogu štampe. K | SPECIFICATION.md:27 | OK | [korisnik-status] 120 mm → odbijeno sa porukom; 151,5 mm dvoklik → faktor 0,9901 (=150/151,5) oba puta; kontrolni list (lažni odgovor) zatvara Podešavanja i daje poruku (f7). Stvaran otisak: Mirko: Podešavanja → Kalibracija → Odštampaj kontrolni list → izmeri liniju → mora 150,0 mm → ako ne, upiši meru i pošalji snimak Kalibracije |
| 14 | SPEC | 3. Tabak i štampa: Raspored bira orijentaciju sa već oduzetim mestom za lenjir. Ram koji s | SPECIFICATION.md:28 | OK | [korisnik-status] ram 250×300 → „Ram sa napustom ne staje na list (210×297 mm).“; ram 40×30 postavljen uspravno sa lenjirom (PDF B0). „samo za ovu app“: NE MOŽE (Windows) — Mirko: posle štampe iz app otvori Word → Štampaj → papir mora biti kao pre → ako nije, pošalji ime papira |
| 15 | SPEC | 3. Tabak i štampa: PDF tabaka ide u `izlaz/` (`magneti_YYYYMMDD_HHMMSS.pdf`). | SPECIFICATION.md:29 | OK | [korisnik-status] izlaz/magneti_20261205_010843.pdf, magneti_20261205_011603.pdf; dugme otvara /api/preuzmi/<ime> u novoj kartici |
| 16 | SPEC | 4. Biblioteka i podešavanja: Sačuvana priprema = obična fascikla (`priprema.json` + izvor | SPECIFICATION.md:32 | OK | [korisnik-status] „Svadba Petrović / jun“ → fascikla „Svadba Petrović jun“ sa izvor.jpg, priprema.json, pregled.jpg; u drvetu samo izvor.jpg; otvoreno pod imenom pripreme sa istim podešavanjima (f8). Ponovni klik: K4 |
| 17 | SPEC | 4. Biblioteka i podešavanja: Podešavanja (zupčanik): Izgled (tema svetla/tamna/sepija), Ra | SPECIFICATION.md:33 | OK | [korisnik-status] sve oblasti (Izgled, Ramovi+STL, Štampač+svi papiri, Kalibracija+lenjir, Biblioteka+beli rub, Dnevnik, Verzija) rade (f7, f13, f14). Napomene: K8, K9, K10 |
| 18 | SPEC | 4. Biblioteka i podešavanja: Uzak prozor (< 860 px): kolone jedna ispod druge, editor gore | SPECIFICATION.md:34 | NALAZ K1 | [korisnik-status] kolone jesu jedna ispod druge, ali strana ne može da se skroluje: ispod editora i Nedavno ništa nije dostupno |
| 19 | SPEC | Nije urađeno / nije provereno: Zaglavlje sa vrstama štampe (Ramić / Magneti / Šolja) — sim | SPECIFICATION.md:42 | OK | [korisnik-status] nije urađeno po SPEC-u; u app nema zaglavlja sa vrstama (snimak 01) — dosledno |
| 20 | SPEC | Nije urađeno / nije provereno: Pristup spolja preko Cloudflare Tunnel-a + Access — dogovor | SPECIFICATION.md:43 | OK | [korisnik-status] nije urađeno po SPEC-u; ništa ne sluša van 127.0.0.1 (server.py app.run host=127.0.0.1) |
| 21 | SPEC | 4. Uzak prozor (< 860 px): kolone jedna ispod druge, bez bočnog skrola | dopisano | NALAZ PR1 | [pravila-status] 390×800: sadržaj 1557 px, skrol 800 px, točak ne pomera (uzak2.py, uzak_390_posle_tocka.png) |

## Varijanta (8)

| # | Vrsta | Stavka | Mesto | Status | Dokaz / nalaz |
|---|---|---|---|---|---|
| 22 | Varijanta | Širina prozora 390 / 1024 / 1280+ px |  | NALAZ K1 | [korisnik-status] 1024/1280/1600 bez bočnog preliva i ništa pokriveno (f10, snimci 90_*); 390 i 800: strana se ne skroluje |
| 23 | Varijanta | Tamna i svetla tema |  | OK | [korisnik-status] svetla/tamna/sepija na 390/1024/1280/1600 (snimci 90_*); tema se pamti posle „Sačuvaj podešavanja“ (f13); tema bez Sačuvaj = poznato KOR-10 |
| 24 | Varijanta | Prazno stanje (prvo pokretanje, bez podataka) i puno stanje (mnogo stavki, dugačka imena) |  | OK | [korisnik-status] prazno: poruka „Prevuci sliku ovde“, Štampaj/Sačuvaj onemogućeni (snimak 01); puno: 9 slika, ime od 100 znakova, 3 rama, dugo ime štampača (snimci A3, 53, 61) |
| 25 | Varijanta | Stari podaci (projekat / podešavanja iz prethodne verzije) posle ažuriranja |  | OK | [korisnik-status] profili.json bez app, lenjir, lenjir_duzina, medij → app startuje, sve radi (f16). Napomena: bez ključa `lenjir` čekboks pokazuje isključen, a raspored na serveru računa sa lenjirom (tabak.py:41) — samo broj „Listova“ u dijalogu |
| 26 | Varijanta | Spoljni servis nije povezan / ne odgovara / vrati grešku |  | NALAZ K7 | [korisnik-status] lažni /api/stampaci i /api/stampaj: uspeh, greška JSON, HTML 500, prekinuta veza (f6); bez štampača: „Štampa nije dostupna… — napravi PDF“, Pošalji onemogućen; Verzija: „Najnovija verzija“ |
| 27 | Varijanta | Osvežavanje strane i restart app usred posla (stanje se vrati, ništa se ne izgubi ni ne ponovi) |  | NALAZ K5 | [korisnik-status] podešavanja slike prežive osvežavanje i restart; tekuća slika i kartica ne (K5); izmena <120 ms pre osvežavanja i izmene dok server ne radi se gube bez poruke (K6) |
| 28 | Varijanta | Dva zahteva istovremeno (dvoklik, dva prozora, dva posla odjednom) |  | NALAZ K2 | [korisnik-status] dvoklik: Pošalji na štampač 1 zahtev, Sačuvaj priprema 1 fascikla, Upiši meru isti faktor; Sačuvaj ram → 2 ista rama (K2); list u Biblioteci → 2 kopije u redu (K4) |
| 29 | Varijanta | Redosled van očekivanog (korisnik odobri / klikne pre nego što prethodni korak završi) |  | OK | [korisnik-status] rotacija pa odmah druga slika: rotacija ostaje na pravoj slici (f9); dvoklik na rotaciju = konačno stanje tačno; Uvezi onemogućen dok uvozi |
| 30 | Varijanta | Bezbednost: Uokvirivanje stranice sa tuđe strane (X-Frame-Options / frame-ancestors) | dopisano | NALAZ B1 | [bezbednost-status] `prip.py` |
| 31 | Varijanta | Bezbednost: `izvor` u priprema.json van fascikle pripreme | dopisano | NALAZ B2 | [bezbednost-status] `prip.py` |
| 32 | Varijanta | Bezbednost: Brisanje radne kopije samo unutar `podaci/slike` (tačna fascikla) | dopisano | NALAZ B3 | [bezbednost-status] `radna.py` |
| 33 | Varijanta | Bezbednost: Repo javan — lični podaci (korisničko ime, ime računara) | dopisano | OK | [bezbednost-status] `gh api repos/MirkoRudic/kosnica-print` → public |
| 34 | Varijanta | Uzak prozor 800 px (između 390 i 860) | dopisano | NALAZ K1 | [korisnik-status] f12.py: Štampaj na y=2132, scrollTop ostaje 0 posle točkića, End i PageDown |
| 35 | Varijanta | Točkić preko slike na uskom prozoru (pokušaj skrola) | dopisano | NALAZ K1 | [korisnik-status] f12.py: zum slike „Svadba“ sačuvan na 0.25 (vidi /api/pdf u B0_pdf_rot.png) |
| 36 | Varijanta | Spoljni servis štampač: HTML 500 / prekinuta veza | dopisano | NALAZ K7 | [korisnik-status] f6.py: „SyntaxError: Unexpected token '<'…“, „TypeError: Failed to fetch“ |
| 37 | Varijanta | Server ne radi dok korisnik menja sliku / čuva pripremu | dopisano | NALAZ K6 | [korisnik-status] f9.py: nema poruke, izmena izgubljena posle restarta |
| 38 | Varijanta | Stari profili.json (bez app, lenjir, medij) | dopisano | OK | [korisnik-status] f16.py |

## Ruta (44)

Za svaki red: pogrešan ili prazan ulaz, nepostojeći id, ponovljen poziv, tuđa stranica (F9).

| # | Vrsta | Stavka | Mesto | Status | Dokaz / nalaz |
|---|---|---|---|---|---|
| 39 | Ruta | GET / | server.py:174 | OK | [bezbednost-status] GET / : tuđ Host 403 (clickjacking vidi B1) |
| 40 | Ruta | GET /static/<path:p> | server.py:179 | OK | [bezbednost-status] GET /static : tuđ Host 403, `..%2F` 404 |
| 41 | Ruta | GET /api/podaci | server.py:186 | NALAZ L3 | [logika-status] posle POST /api/app {"ivica":"abc"} GET /api/podaci → 500 i posle restarta |
| 42 | Ruta | POST /api/podaci | server.py:205 | OK | [bezbednost-status] POST /api/podaci : 7 varijanti → 403 |
| 43 | Ruta | POST /api/kalibracija | server.py:224 | NALAZ L1 | [logika-status] mera sa lenjira na listu sa slikama se računa od faktora starog kontrolnog lista (kal_lenjir.py); prazno/abc/nan/inf/0/±10 % → 400, ponovljen upis isti faktor |
| 44 | Ruta | POST /api/uvoz | server.py:311 | OK | [bezbednost-status] POST /api/uvoz : 403 |
| 45 | Ruta | GET /api/izvor/<sid> | server.py:343 | NALAZ L13 | [logika-status] ?w=abc → 500; nepostojeći id 404; w=-5 → 200 (min 200); fajl nestao → 500 (L4) |
| 46 | Ruta | POST /api/auto/<sid> | server.py:375 | OK | [bezbednost-status] POST /api/auto : 403 |
| 47 | Ruta | POST /api/podesi/<sid> | server.py:394 | NALAZ L13 | [logika-status] telo [1,2] → 500; {"zum":"abc","nepostojece":5} se prihvati i sačuva u red.json |
| 48 | Ruta | DELETE /api/slika/<sid> | server.py:409 | NALAZ B3 | [bezbednost-status] DELETE /api/slika : F9 403; provera putanje pri brisanju podniskom |
| 49 | Ruta | GET /api/pregled/<sid> | server.py:436 | NALAZ L13 | [logika-status] ?dpi=x → 500; nepostojeći 404 |
| 50 | Ruta | POST /api/pdf | server.py:452 | NALAZ L5 | [logika-status] dva PDF-a u istoj sekundi isto ime (drugi prepisuje); ids samo nepostojeći → prazan PDF; kopija "x" → 500; jedna nestala slika obara ceo PDF (L4) |
| 51 | Ruta | POST /api/kontrolni | server.py:489 | OK | [bezbednost-status] POST /api/kontrolni : 403 |
| 52 | Ruta | GET /api/preuzmi/<ime> | server.py:499 | OK | [bezbednost-status] GET /api/preuzmi : tuđ Host 403, traversal 404 |
| 53 | Ruta | POST /api/ugasi | server.py:504 | OK | [bezbednost-status] POST /api/ugasi : 403 |
| 54 | Ruta | GET /api/stampaci | server.py:532 | OK | [bezbednost-status] GET /api/stampaci : tuđ Host 403 |
| 55 | Ruta | POST /api/stampac | server.py:551 | NALAZ L13 | [logika-status] medij "abc" → 500; ispravno se čuva (326 → int) |
| 56 | Ruta | POST /api/kontrolni_stampa | server.py:572 | OK | [bezbednost-status] POST /api/kontrolni_stampa : 403 |
| 57 | Ruta | POST /api/pre_stampe | server.py:601 | NALAZ L13 | [logika-status] kopija "x" → 500; ids nepostojeći → otisaka 0, tabaka 1 (UI računa sam) |
| 58 | Ruta | POST /api/stampaj | server.py:628 | OK | [bezbednost-status] POST /api/stampaj : 403 |
| 59 | Ruta | GET /api/popuna_slika/<kljuc> | server.py:692 | NALAZ L8 | [logika-status] keš sličice popune ne zavisi od podešavanja slike: isti md5 pre i posle rotacija 90 + cb + zum 2 |
| 60 | Ruta | GET /api/preset_slika/<kljuc> | server.py:738 | OK | [bezbednost-status] GET /api/preset_slika : tuđ Host 403 |
| 61 | Ruta | POST /api/ram | server.py:759 | NALAZ L7 | [logika-status] napust -20 / ostro -5 prihvaćeni (puna 14×4 mm, 120 po listu); nan napust → 500; indeks "abc" → 500 (L13) |
| 62 | Ruta | POST /api/izaberi_ram/<int:i> | server.py:803 | OK | [bezbednost-status] POST /api/izaberi_ram : 403 |
| 63 | Ruta | DELETE /api/ram/<int:i> | server.py:818 | NALAZ L6 | [logika-status] brisanje rama ispred izabranog prebaci aktivni ram (Treci → Cetvrti) |
| 64 | Ruta | POST /api/stl | server.py:838 | OK | [bezbednost-status] POST /api/stl : 403 |
| 65 | Ruta | POST /api/app | server.py:869 | NALAZ L3 | [logika-status] bez provere tipa i opsega: ivica "abc" ruši /api/podaci trajno; ivica 150 (može iz UI) → PDF 500 |
| 66 | Ruta | GET /api/dnevnik | server.py:891 | NALAZ L13 | [logika-status] dana=x → 500, dana=99999999 → 500; koliko=0 vrati sve |
| 67 | Ruta | DELETE /api/dnevnik | server.py:904 | NALAZ L10 | [logika-status] stariji_od=0 obriše današnji dnevnik |
| 68 | Ruta | POST /api/prikazi | server.py:912 | OK | [bezbednost-status] POST /api/prikazi : 403 (bez Origin, drugi start → 200) |
| 69 | Ruta | GET /health | server.py:921 | OK | [bezbednost-status] GET /health : tuđ Host 403 |
| 70 | Ruta | GET /api/update | server.py:935 | OK | [bezbednost-status] GET /api/update : tuđ Host 403 (sa ispravnim Host-om tuđa strana može da izazove `git fetch`, bez izmene app) |
| 71 | Ruta | POST /api/update | server.py:943 | NALAZ L12 | [logika-status] kroz server 200 changed:false; lažni git/pip: timeout → izuzetak, pip greška → restart ipak |
| 72 | Ruta | POST /api/izaberi_fasciklu | server.py:955 | OK | [bezbednost-status] POST /api/izaberi_fasciklu : 403 |
| 73 | Ruta | GET /api/pregledaj | server.py:1004 | OK | [bezbednost-status] GET /api/pregledaj : tuđ Host 403, traversal 400 |
| 74 | Ruta | GET /api/slicica | server.py:1038 | OK | [bezbednost-status] GET /api/slicica : tuđ Host 403, traversal 400 |
| 75 | Ruta | POST /api/otvori_iz_biblioteke | server.py:1059 | OK | [bezbednost-status] POST /api/otvori_iz_biblioteke : F9 403, traversal 400; izvor se traži samo u istoj fascikli (server.py:1034) |
| 76 | Ruta | GET /api/biblioteka | server.py:1097 | OK | [bezbednost-status] GET /api/biblioteka : tuđ Host 403 |
| 77 | Ruta | GET /api/biblioteka/pregled/<fascikla> | server.py:1103 | NALAZ L14 | [logika-status] „<80×D> (2)“ vraća pregled.jpg prve pripreme (md5 isti), na disku drugačiji |
| 78 | Ruta | POST /api/biblioteka/sacuvaj | server.py:1111 | OK | [bezbednost-status] POST /api/biblioteka/sacuvaj : 403 |
| 79 | Ruta | POST /api/biblioteka/otvori/<fascikla> | server.py:1139 | NALAZ B2 | [bezbednost-status] POST /api/biblioteka/otvori : F9 403; `izvor` iz priprema.json izlazi iz biblioteke |
| 80 | Ruta | DELETE /api/biblioteka/<fascikla> | server.py:1156 | OK | [bezbednost-status] DELETE /api/biblioteka : 403, `..`/`.` odbijeni |
| 81 | Ruta | POST /api/tabak_maks | server.py:1167 | OK | [bezbednost-status] POST /api/tabak_maks : 403 |
| 82 | Ruta | GET /api/tabak_pregled | server.py:1206 | NALAZ L3 | [logika-status] ivica 1e9 (UI dozvoljava) → 500; ivica "abc" → 500 |

## Kontrola (128)

Za svaki red: vidljiva i klikabilna (uitest.covered), radi, posle klika stanje sačuvano i posle osvežavanja.

| # | Vrsta | Stavka | Mesto | Status | Dokaz / nalaz |
|---|---|---|---|---|---|
| 83 | Kontrola | dugme „'+ikona('i-x')+'“ (deo_skripta.html) | static/deo_skripta.html:280 | OK | [korisnik-status] x u redu: covered prazno, uklanja sliku iz reda (f8) |
| 84 | Kontrola | input/checkbox ? (deo_skripta.html) | static/deo_skripta.html:1022 | OK | [korisnik-status] čekboks izabranog rama u listi ramova (tabindex -1), klik na red bira ram (f7) |
| 85 | Kontrola | dugme „Uvezi“ (deo_telo.html) | static/deo_telo.html:9 | OK | [korisnik-status] covered prazno, otvara izbor fajla, uvoz 4 fajla (f2) |
| 86 | Kontrola | dugme „Boja“ (deo_telo.html) | static/deo_telo.html:52 | OK | [korisnik-status] kartica radi; posle osvežavanja uvek Boja (K5) |
| 87 | Kontrola | dugme „Preklop“ (deo_telo.html) | static/deo_telo.html:53 | OK | [korisnik-status] prikazuje popunu i prsten (snimak 31) |
| 88 | Kontrola | dugme „Tabak“ (deo_telo.html) | static/deo_telo.html:54 | OK | [korisnik-status] pregled tabaka (snimak 41) |
| 89 | Kontrola | input/range b-jacina (deo_telo.html) | static/deo_telo.html:66 | OK | [korisnik-status] vidljiv samo uz preset ≠ Original, 60 sačuvano posle osvežavanja (f3) |
| 90 | Kontrola | dugme „Automatski sredi sliku“ (deo_telo.html) | static/deo_telo.html:69 | OK | [korisnik-status] crna 101, bela 222… upisano, dugme „Računam…“ dok radi (f3) |
| 91 | Kontrola | input/range b-crna (deo_telo.html) | static/deo_telo.html:71 | OK | [korisnik-status] 20 sačuvano posle osvežavanja (f3) |
| 92 | Kontrola | input/range b-bela (deo_telo.html) | static/deo_telo.html:73 | OK | [korisnik-status] 230 sačuvano (f3) |
| 93 | Kontrola | input/range b-zas (deo_telo.html) | static/deo_telo.html:75 | OK | [korisnik-status] 1.40 sačuvano; posle restarta 0.77 (f3, f9) |
| 94 | Kontrola | input/range b-jas (deo_telo.html) | static/deo_telo.html:77 | OK | [korisnik-status] 55 sačuvano (f3) |
| 95 | Kontrola | input/range b-zum (deo_telo.html) | static/deo_telo.html:81 | OK | [korisnik-status] 1.50 sačuvano; ispod 1 se pojavi Boja oko slike (f3, f4) |
| 96 | Kontrola | input/color boja-birac (deo_telo.html) | static/deo_telo.html:95 | OK | [korisnik-status] #123456 sačuvano posle osvežavanja (f4) |
| 97 | Kontrola | input/range kopija (deo_telo.html) | static/deo_telo.html:109 | OK | [korisnik-status] 3 → pregled tabaka sa 3 kopije, max = po_tabaku (f5); ne pamti se (nije traženo) |
| 98 | Kontrola | input/number t-ivica (deo_telo.html) | static/deo_telo.html:113 | NALAZ K3 | [korisnik-status] 15 i 1→3 rade i pamte se; 120 prihvaćeno → pregled nestaje, PDF 500 |
| 99 | Kontrola | input/number t-razmak (deo_telo.html) | static/deo_telo.html:115 | NALAZ K3 | [korisnik-status] isto kao Margina (nema gornje granice) |
| 100 | Kontrola | dugme „Iskoristi list do kraja“ (deo_telo.html) | static/deo_telo.html:117 | OK | [korisnik-status] ivica 10→6, 6→9 po listu (f5) |
| 101 | Kontrola | input/checkbox lenjir (deo_telo.html) | static/deo_telo.html:118 | OK | [korisnik-status] isključen → server false, posle osvežavanja false, p-lenjir usklađen (f5) |
| 102 | Kontrola | dugme „Napravi PDF umesto štampe“ (deo_telo.html) | static/deo_telo.html:119 | OK | [korisnik-status] pravi izlaz/magneti_*.pdf i otvara ga; uz preveliku marginu K3/K7 |
| 103 | Kontrola | dugme „Sačuvaj pripremu“ (deo_telo.html) | static/deo_telo.html:124 | OK | [korisnik-status] onemogućeno bez slike; otvara dijalog Naziv (f8) |
| 104 | Kontrola | dugme „Štampaj“ (deo_telo.html) | static/deo_telo.html:126 | OK | [korisnik-status] onemogućeno bez slika; otvara Pre štampe (f6); na uskom prozoru nedostupno K1 |
| 105 | Kontrola | dugme „U redu“ (deo_telo.html) | static/deo_telo.html:139 | OK | [korisnik-status] zatvara poruku, covered prazno (f2) |
| 106 | Kontrola | dugme „Odustani“ (deo_telo.html) | static/deo_telo.html:147 | OK | [korisnik-status] potvrda: ništa ne briše/ne gasi (f7, f13) |
| 107 | Kontrola | dugme „Obriši“ (deo_telo.html) | static/deo_telo.html:148 | OK | [korisnik-status] brisanje rama i dnevnika posle potvrde (f7) |
| 108 | Kontrola | input/text naziv-polje (deo_telo.html) | static/deo_telo.html:156 | OK | [korisnik-status] predlog = ime bez ekstenzije, Enter čuva (f8) |
| 109 | Kontrola | dugme „Otkaži“ (deo_telo.html) | static/deo_telo.html:159 | OK | [korisnik-status] ništa ne upisuje u biblioteku (f8) |
| 110 | Kontrola | dugme „Sačuvaj“ (deo_telo.html) | static/deo_telo.html:160 | OK | [korisnik-status] dvoklik = 1 fascikla (f8) |
| 111 | Kontrola | select s-stampac (deo_telo.html) | static/deo_telo.html:169 | NALAZ K9 | [korisnik-status] covered prazno; promena štampača ne osvežava listu papira |
| 112 | Kontrola | select s-papir (deo_telo.html) | static/deo_telo.html:170 | OK | [korisnik-status] 3 kratka imena, šalje se pre štampe (f6) |
| 113 | Kontrola | select s-opseg (deo_telo.html) | static/deo_telo.html:171 | OK | [korisnik-status] podrazumevano tekuća; Sve iz reda (4) → 4 otiska (f6) |
| 114 | Kontrola | input/range s-kopija (deo_telo.html) | static/deo_telo.html:175 | OK | [korisnik-status] 3 → Ukupno 3, Listova 1, max 9 (f15) |
| 115 | Kontrola | dugme „Pošalji na štampač“ (deo_telo.html) | static/deo_telo.html:185 | OK | [korisnik-status] dvoklik = 1 POST /api/stampaj; onemogućen bez štampača (f6, f15) |
| 116 | Kontrola | dugme „Osveži“ (deo_telo.html) | static/deo_telo.html:192 | OK | [korisnik-status] ponovo učitava dnevnik (f15) |
| 117 | Kontrola | input/text dnevnik-trazi (deo_telo.html) | static/deo_telo.html:195 | OK | [korisnik-status] „stampac“ → 1 red (f7) |
| 118 | Kontrola | select dnevnik-dana (deo_telo.html) | static/deo_telo.html:196 | OK | [korisnik-status] menja filter i učitava (f15) |
| 119 | Kontrola | input/checkbox dnevnik-greske (deo_telo.html) | static/deo_telo.html:202 | OK | [korisnik-status] „Nema redova za ovaj filter.“ (f7) |
| 120 | Kontrola | select dnevnik-starost (deo_telo.html) | static/deo_telo.html:207 | OK | [korisnik-status] 30 → potvrda → „Nema zapisa starijih od 30 dana.“ (f7) |
| 121 | Kontrola | dugme „Svetla“ (deo_telo.html) | static/deo_telo.html:225 | OK | [korisnik-status] tema se menja, pamti se uz Sačuvaj (f13) |
| 122 | Kontrola | dugme „Tamna“ (deo_telo.html) | static/deo_telo.html:226 | OK | [korisnik-status] snimak 90_tamna_1280 |
| 123 | Kontrola | dugme „Sepija“ (deo_telo.html) | static/deo_telo.html:227 | OK | [korisnik-status] sepija posle osvežavanja (f13) |
| 124 | Kontrola | dugme „Nov ram“ (deo_telo.html) | static/deo_telo.html:235 | OK | [korisnik-status] prazni obrazac, napust 3, oštro 1.5 (f7) |
| 125 | Kontrola | input/text r-naziv (deo_telo.html) | static/deo_telo.html:239 | OK | [korisnik-status] sačuvano (tiho skraćeno na 60 znakova) |
| 126 | Kontrola | input/number r-ps (deo_telo.html) | static/deo_telo.html:241 | OK | [korisnik-status] 0 → „Mera prozor_s = 0.00 mm nije razumna.“ (f7) |
| 127 | Kontrola | input/number r-pv (deo_telo.html) | static/deo_telo.html:242 | OK | [korisnik-status] (f7) |
| 128 | Kontrola | input/number r-rs (deo_telo.html) | static/deo_telo.html:243 | OK | [korisnik-status] (f7) |
| 129 | Kontrola | input/number r-rv (deo_telo.html) | static/deo_telo.html:244 | OK | [korisnik-status] (f7) |
| 130 | Kontrola | input/number r-nap (deo_telo.html) | static/deo_telo.html:245 | OK | [korisnik-status] (f7) |
| 131 | Kontrola | input/number r-ostro (deo_telo.html) | static/deo_telo.html:246 | OK | [korisnik-status] (f7) |
| 132 | Kontrola | dugme „Sačuvaj ram“ (deo_telo.html) | static/deo_telo.html:249 | NALAZ K2 | [korisnik-status] dvoklik pravi dva ista rama |
| 133 | Kontrola | dugme „Izmeri iz STL-a“ (deo_telo.html) | static/deo_telo.html:250 | NALAZ K10 | [korisnik-status] ram.stl 80×60 sa otvorom 60×40 → 59.58×39.72 / 63.58×43.72, ime „ram“; loš STL → poruka (f13, f14); ⚠ glif |
| 134 | Kontrola | input/file stl-fajl (deo_telo.html) | static/deo_telo.html:254 | OK | [korisnik-status] skriven, otvara ga Izmeri iz STL-a (f14) |
| 135 | Kontrola | select izbor-stampaca (deo_telo.html) | static/deo_telo.html:262 | OK | [korisnik-status] lažni spisak, covered prazno (f7) |
| 136 | Kontrola | select izbor-papira (deo_telo.html) | static/deo_telo.html:263 | NALAZ K9 | [korisnik-status] prikazuje „Običan papir“ dok je sačuvan medij 400 |
| 137 | Kontrola | input/checkbox p-svi-papiri (deo_telo.html) | static/deo_telo.html:268 | OK | [korisnik-status] ceo spisak drajvera posle Sačuvaj (f13) |
| 138 | Kontrola | input/number k-izmereno (deo_telo.html) | static/deo_telo.html:278 | OK | [korisnik-status] (f7) |
| 139 | Kontrola | input/text k-faktor (deo_telo.html) | static/deo_telo.html:280 | OK | [korisnik-status] samo čitanje, 0.9901 (99.01 %) posle upisa (f7) |
| 140 | Kontrola | dugme „Odštampaj kontrolni list“ (deo_telo.html) | static/deo_telo.html:283 | OK | [korisnik-status] lažni odgovor → poruka; stvarna štampa NE MOŽE (vidi #13) |
| 141 | Kontrola | dugme „Upiši meru“ (deo_telo.html) | static/deo_telo.html:284 | OK | [korisnik-status] ±10 % odbijeno, dvoklik isti faktor (f7) |
| 142 | Kontrola | input/checkbox p-lenjir (deo_telo.html) | static/deo_telo.html:287 | OK | [korisnik-status] usklađen sa Lenjir u Tabaku (f5) |
| 143 | Kontrola | input/text p-biblioteka (deo_telo.html) | static/deo_telo.html:294 | OK | [korisnik-status] /tmp/.../bibl sačuvano, drvo pokazuje „bibl“ (f1) |
| 144 | Kontrola | dugme „Izaberi…“ (deo_telo.html) | static/deo_telo.html:295 | NE MOŽE Windows izbor fascikle | Mirko: Podešavanja → Biblioteka → Izaberi… → Windows prozor za fasciklu ispred app → izabrana putanja upisana u polje → ako se ništa ne otvori, pošalji snimak [korisnik-status] |
| 145 | Kontrola | input/checkbox p-obrezi-rub (deo_telo.html) | static/deo_telo.html:297 | OK | [korisnik-status] uključen → nova slika obrezi_rub True (f13) |
| 146 | Kontrola | dugme „Sačuvaj podešavanja“ (deo_telo.html) | static/deo_telo.html:315 | OK | [korisnik-status] čuva i zatvara (f1, f13) |
| 147 | Kontrola | dugme „Uvezi“ (index.html) | static/index.html:359 | OK | [korisnik-status] covered prazno, otvara izbor fajla, uvoz 4 fajla (f2) |
| 148 | Kontrola | dugme „Boja“ (index.html) | static/index.html:402 | OK | [korisnik-status] kartica radi; posle osvežavanja uvek Boja (K5) |
| 149 | Kontrola | dugme „Preklop“ (index.html) | static/index.html:403 | OK | [korisnik-status] prikazuje popunu i prsten (snimak 31) |
| 150 | Kontrola | dugme „Tabak“ (index.html) | static/index.html:404 | OK | [korisnik-status] pregled tabaka (snimak 41) |
| 151 | Kontrola | input/range b-jacina (index.html) | static/index.html:416 | OK | [korisnik-status] vidljiv samo uz preset ≠ Original, 60 sačuvano posle osvežavanja (f3) |
| 152 | Kontrola | dugme „Automatski sredi sliku“ (index.html) | static/index.html:419 | OK | [korisnik-status] crna 101, bela 222… upisano, dugme „Računam…“ dok radi (f3) |
| 153 | Kontrola | input/range b-crna (index.html) | static/index.html:421 | OK | [korisnik-status] 20 sačuvano posle osvežavanja (f3) |
| 154 | Kontrola | input/range b-bela (index.html) | static/index.html:423 | OK | [korisnik-status] 230 sačuvano (f3) |
| 155 | Kontrola | input/range b-zas (index.html) | static/index.html:425 | OK | [korisnik-status] 1.40 sačuvano; posle restarta 0.77 (f3, f9) |
| 156 | Kontrola | input/range b-jas (index.html) | static/index.html:427 | OK | [korisnik-status] 55 sačuvano (f3) |
| 157 | Kontrola | input/range b-zum (index.html) | static/index.html:431 | OK | [korisnik-status] 1.50 sačuvano; ispod 1 se pojavi Boja oko slike (f3, f4) |
| 158 | Kontrola | input/color boja-birac (index.html) | static/index.html:445 | OK | [korisnik-status] #123456 sačuvano posle osvežavanja (f4) |
| 159 | Kontrola | input/range kopija (index.html) | static/index.html:459 | OK | [korisnik-status] 3 → pregled tabaka sa 3 kopije, max = po_tabaku (f5); ne pamti se (nije traženo) |
| 160 | Kontrola | input/number t-ivica (index.html) | static/index.html:463 | NALAZ K3 | [korisnik-status] 15 i 1→3 rade i pamte se; 120 prihvaćeno → pregled nestaje, PDF 500 |
| 161 | Kontrola | input/number t-razmak (index.html) | static/index.html:465 | NALAZ K3 | [korisnik-status] isto kao Margina (nema gornje granice) |
| 162 | Kontrola | dugme „Iskoristi list do kraja“ (index.html) | static/index.html:467 | OK | [korisnik-status] ivica 10→6, 6→9 po listu (f5) |
| 163 | Kontrola | input/checkbox lenjir (index.html) | static/index.html:468 | OK | [korisnik-status] isključen → server false, posle osvežavanja false, p-lenjir usklađen (f5) |
| 164 | Kontrola | dugme „Napravi PDF umesto štampe“ (index.html) | static/index.html:469 | OK | [korisnik-status] pravi izlaz/magneti_*.pdf i otvara ga; uz preveliku marginu K3/K7 |
| 165 | Kontrola | dugme „Sačuvaj pripremu“ (index.html) | static/index.html:474 | OK | [korisnik-status] onemogućeno bez slike; otvara dijalog Naziv (f8) |
| 166 | Kontrola | dugme „Štampaj“ (index.html) | static/index.html:476 | OK | [korisnik-status] onemogućeno bez slika; otvara Pre štampe (f6); na uskom prozoru nedostupno K1 |
| 167 | Kontrola | dugme „U redu“ (index.html) | static/index.html:489 | OK | [korisnik-status] zatvara poruku, covered prazno (f2) |
| 168 | Kontrola | dugme „Odustani“ (index.html) | static/index.html:497 | OK | [korisnik-status] potvrda: ništa ne briše/ne gasi (f7, f13) |
| 169 | Kontrola | dugme „Obriši“ (index.html) | static/index.html:498 | OK | [korisnik-status] brisanje rama i dnevnika posle potvrde (f7) |
| 170 | Kontrola | input/text naziv-polje (index.html) | static/index.html:506 | OK | [korisnik-status] predlog = ime bez ekstenzije, Enter čuva (f8) |
| 171 | Kontrola | dugme „Otkaži“ (index.html) | static/index.html:509 | OK | [korisnik-status] ništa ne upisuje u biblioteku (f8) |
| 172 | Kontrola | dugme „Sačuvaj“ (index.html) | static/index.html:510 | OK | [korisnik-status] dvoklik = 1 fascikla (f8) |
| 173 | Kontrola | select s-stampac (index.html) | static/index.html:519 | NALAZ K9 | [korisnik-status] covered prazno; promena štampača ne osvežava listu papira |
| 174 | Kontrola | select s-papir (index.html) | static/index.html:520 | OK | [korisnik-status] 3 kratka imena, šalje se pre štampe (f6) |
| 175 | Kontrola | select s-opseg (index.html) | static/index.html:521 | OK | [korisnik-status] podrazumevano tekuća; Sve iz reda (4) → 4 otiska (f6) |
| 176 | Kontrola | input/range s-kopija (index.html) | static/index.html:525 | OK | [korisnik-status] 3 → Ukupno 3, Listova 1, max 9 (f15) |
| 177 | Kontrola | dugme „Pošalji na štampač“ (index.html) | static/index.html:535 | OK | [korisnik-status] dvoklik = 1 POST /api/stampaj; onemogućen bez štampača (f6, f15) |
| 178 | Kontrola | dugme „Osveži“ (index.html) | static/index.html:542 | OK | [korisnik-status] ponovo učitava dnevnik (f15) |
| 179 | Kontrola | input/text dnevnik-trazi (index.html) | static/index.html:545 | OK | [korisnik-status] „stampac“ → 1 red (f7) |
| 180 | Kontrola | select dnevnik-dana (index.html) | static/index.html:546 | OK | [korisnik-status] menja filter i učitava (f15) |
| 181 | Kontrola | input/checkbox dnevnik-greske (index.html) | static/index.html:552 | OK | [korisnik-status] „Nema redova za ovaj filter.“ (f7) |
| 182 | Kontrola | select dnevnik-starost (index.html) | static/index.html:557 | OK | [korisnik-status] 30 → potvrda → „Nema zapisa starijih od 30 dana.“ (f7) |
| 183 | Kontrola | dugme „Svetla“ (index.html) | static/index.html:575 | OK | [korisnik-status] tema se menja, pamti se uz Sačuvaj (f13) |
| 184 | Kontrola | dugme „Tamna“ (index.html) | static/index.html:576 | OK | [korisnik-status] snimak 90_tamna_1280 |
| 185 | Kontrola | dugme „Sepija“ (index.html) | static/index.html:577 | OK | [korisnik-status] sepija posle osvežavanja (f13) |
| 186 | Kontrola | dugme „Nov ram“ (index.html) | static/index.html:585 | OK | [korisnik-status] prazni obrazac, napust 3, oštro 1.5 (f7) |
| 187 | Kontrola | input/text r-naziv (index.html) | static/index.html:589 | OK | [korisnik-status] sačuvano (tiho skraćeno na 60 znakova) |
| 188 | Kontrola | input/number r-ps (index.html) | static/index.html:591 | OK | [korisnik-status] 0 → „Mera prozor_s = 0.00 mm nije razumna.“ (f7) |
| 189 | Kontrola | input/number r-pv (index.html) | static/index.html:592 | OK | [korisnik-status] (f7) |
| 190 | Kontrola | input/number r-rs (index.html) | static/index.html:593 | OK | [korisnik-status] (f7) |
| 191 | Kontrola | input/number r-rv (index.html) | static/index.html:594 | OK | [korisnik-status] (f7) |
| 192 | Kontrola | input/number r-nap (index.html) | static/index.html:595 | OK | [korisnik-status] (f7) |
| 193 | Kontrola | input/number r-ostro (index.html) | static/index.html:596 | OK | [korisnik-status] (f7) |
| 194 | Kontrola | dugme „Sačuvaj ram“ (index.html) | static/index.html:599 | NALAZ K2 | [korisnik-status] dvoklik pravi dva ista rama |
| 195 | Kontrola | dugme „Izmeri iz STL-a“ (index.html) | static/index.html:600 | NALAZ K10 | [korisnik-status] ram.stl 80×60 sa otvorom 60×40 → 59.58×39.72 / 63.58×43.72, ime „ram“; loš STL → poruka (f13, f14); ⚠ glif |
| 196 | Kontrola | input/file stl-fajl (index.html) | static/index.html:604 | OK | [korisnik-status] skriven, otvara ga Izmeri iz STL-a (f14) |
| 197 | Kontrola | select izbor-stampaca (index.html) | static/index.html:612 | OK | [korisnik-status] lažni spisak, covered prazno (f7) |
| 198 | Kontrola | select izbor-papira (index.html) | static/index.html:613 | NALAZ K9 | [korisnik-status] prikazuje „Običan papir“ dok je sačuvan medij 400 |
| 199 | Kontrola | input/checkbox p-svi-papiri (index.html) | static/index.html:618 | OK | [korisnik-status] ceo spisak drajvera posle Sačuvaj (f13) |
| 200 | Kontrola | input/number k-izmereno (index.html) | static/index.html:628 | OK | [korisnik-status] (f7) |
| 201 | Kontrola | input/text k-faktor (index.html) | static/index.html:630 | OK | [korisnik-status] samo čitanje, 0.9901 (99.01 %) posle upisa (f7) |
| 202 | Kontrola | dugme „Odštampaj kontrolni list“ (index.html) | static/index.html:633 | OK | [korisnik-status] lažni odgovor → poruka; stvarna štampa NE MOŽE (vidi #13) |
| 203 | Kontrola | dugme „Upiši meru“ (index.html) | static/index.html:634 | OK | [korisnik-status] ±10 % odbijeno, dvoklik isti faktor (f7) |
| 204 | Kontrola | input/checkbox p-lenjir (index.html) | static/index.html:637 | OK | [korisnik-status] usklađen sa Lenjir u Tabaku (f5) |
| 205 | Kontrola | input/text p-biblioteka (index.html) | static/index.html:644 | OK | [korisnik-status] /tmp/.../bibl sačuvano, drvo pokazuje „bibl“ (f1) |
| 206 | Kontrola | dugme „Izaberi…“ (index.html) | static/index.html:645 | NE MOŽE Windows izbor fascikle | Mirko: Podešavanja → Biblioteka → Izaberi… → Windows prozor za fasciklu ispred app → izabrana putanja upisana u polje → ako se ništa ne otvori, pošalji snimak [korisnik-status] |
| 207 | Kontrola | input/checkbox p-obrezi-rub (index.html) | static/index.html:647 | OK | [korisnik-status] uključen → nova slika obrezi_rub True (f13) |
| 208 | Kontrola | dugme „Sačuvaj podešavanja“ (index.html) | static/index.html:665 | OK | [korisnik-status] čuva i zatvara (f1, f13) |
| 209 | Kontrola | dugme „'+ikona('i-x')+'“ (index.html) | static/index.html:993 | OK | [korisnik-status] x u redu: covered prazno, uklanja sliku iz reda (f8) |
| 210 | Kontrola | input/checkbox ? (index.html) | static/index.html:1735 | OK | [korisnik-status] čekboks izabranog rama u listi ramova (tabindex -1), klik na red bira ram (f7) |

## Dijalog (2)

Za svaki red: otvara se, Cancel ne menja ništa, OK radi, Esc, ništa ga ne pokriva.

| # | Vrsta | Stavka | Mesto | Status | Dokaz / nalaz |
|---|---|---|---|---|---|
| 211 | Dijalog | <dialog > (deo_telo.html) | static/deo_telo.html:136 | OK | [korisnik-status] poruka, potvrda, naziv, pre štampe, dnevnik, podešavanja: otvaraju se, covered prazno (i potvrda/poruka otvorene iz Dnevnika iznad njega), Odustani/Otkaži ne menja ništa, OK radi, Esc zatvara; klik van ne zatvara — K8 |
| 212 | Dijalog | <dialog > (index.html) | static/index.html:486 | OK | [korisnik-status] poruka, potvrda, naziv, pre štampe, dnevnik, podešavanja: otvaraju se, covered prazno (i potvrda/poruka otvorene iz Dnevnika iznad njega), Odustani/Otkaži ne menja ništa, OK radi, Esc zatvara; klik van ne zatvara — K8 |
| 213 | Dijalog | Klik van dijaloga (UI4) | dopisano | NALAZ K8 | [korisnik-status] f15.py: Podešavanja, Pre štampe, Dnevnik ostaju otvoreni |
| 214 | Dijalog | Dijalog otvoren iz dijaloga (potvrda/poruka iz Dnevnika, Dnevnik iz Podešavanja) | dopisano | OK | [korisnik-status] f7.py: covered prazno, Esc vraća u Podešavanja |

## Upis (17)

Za svaki red: atomski (tmp + os.replace), pokvaren fajl pri čitanju, istovremeni upis, svi putevi upisa čuvaju sva polja.

| # | Vrsta | Stavka | Mesto | Status | Dokaz / nalaz |
|---|---|---|---|---|---|
| 215 | Upis | applog.py:81 crash = open(_dir / "crash.log", "a", encoding="utf-8") | applog.py:81 | OK | [logika-status] crash.log se samo dopisuje (faulthandler), atomski upis ne treba |
| 216 | Upis | biblioteka.py:114 os.replace(tmp, cilj) | biblioteka.py:114 | OK | QA 05.12 popravka PR2/L9: tests/test_biblioteka.py BibliotekaF8Test (prekinut upis, prekinuta kopija, rezerva) prolazi; svez-2 pregledao diff |
| 217 | Upis | biblioteka.py:125 with open(tmp, "w", encoding="utf-8") as f: | biblioteka.py:125 | OK | QA 05.12 popravka PR2/L9: tests/test_biblioteka.py BibliotekaF8Test (prekinut upis, prekinuta kopija, rezerva) prolazi; svez-2 pregledao diff |
| 218 | Upis | biblioteka.py:126 json.dump(zapis, f, ensure_ascii=False, indent=2) | biblioteka.py:126 | NALAZ L9 | [logika-status] priprema.json bez tmp+os.replace; prepolovljen fajl → priprema nestaje iz spiska, izvor se otvara kao „izvor.jpg“ sa podrazumevanim podešavanjima |
| 219 | Upis | biblioteka.py:141 os.replace(tmp, fajl) | biblioteka.py:141 | OK | QA 05.12 popravka PR2/L9: tests/test_biblioteka.py BibliotekaF8Test (prekinut upis, prekinuta kopija, rezerva) prolazi; svez-2 pregledao diff |
| 220 | Upis | papiri.py:92 with open("papiri.json", "w", encoding="utf-8") as f: | papiri.py:92 | OK | [logika-status] papiri.py je dijagnostika (papiri.bat), papiri.json app ne čita |
| 221 | Upis | papiri.py:93 json.dump(d, f, ensure_ascii=False, indent=2) | papiri.py:93 | OK | [logika-status] isto kao #205 |
| 222 | Upis | profili.py:104 os.replace(FAJL, FAJL + ".pokvaren.json") | profili.py:104 | OK | [logika-status] „{pokvaren“ → profili.json.pokvaren.json + rad sa rezervom, /api/podaci 200 (test_upis.py) |
| 223 | Upis | profili.py:122 with open(tmp, "w", encoding="utf-8") as f: | profili.py:122 | OK | [logika-status] tmp + flush + fsync |
| 224 | Upis | profili.py:123 json.dump(d, f, ensure_ascii=False, indent=2) | profili.py:123 | OK | [logika-status] 20 dodavanja rama + 20 tema + 20 kalibracija istovremeno → 22 rama, JSON ispravan |
| 225 | Upis | profili.py:132 os.replace(tmp, FAJL) | profili.py:132 | OK | [logika-status] os.replace pod BRAVA; .rezerva samo od ispravnog |
| 226 | Upis | sastavi.py:39 with open(put, "w", encoding="utf-8", newline="\n") as f: | sastavi.py:39 | OK | [logika-status] sastavi.py alat za razvoj; ponovno sastavljanje = isti index.html kao u repou (git diff prazan) |
| 227 | Upis | server.py:79 with open(tmp, "w", encoding="utf-8") as f: | server.py:79 | OK | [logika-status] red.json.cuva pod _RED_BRAVA |
| 228 | Upis | server.py:82 json.dump({"redosled": red, "slike": slike}, f, ensure_ascii | server.py:82 | OK | [logika-status] snimak reda; posle Ugasi + restart vraćene sve slike sa podešavanjima |
| 229 | Upis | server.py:83 os.replace(tmp, put) | server.py:83 | OK | [logika-status] os.replace |
| 230 | Upis | server.py:106 os.replace(RED_FAJL, RED_FAJL + ".pokvaren") | server.py:106 | OK | [logika-status] pokvaren red.json i „slike“ kao lista → .pokvaren, radne kopije ostaju (1 → 1) |
| 231 | Upis | stampa_win.py:160 json.dump(opis, f, ensure_ascii=False, indent=2) | stampa_win.py:160 | OK | [logika-status] stampac.json piše samo proba_stampe.py (dijagnostika), app ga ne čita |
| 232 | Upis | biblioteka.py:106 json.dump(zapis, f, ensure_ascii=False, indent=2) | dopisano | NALAZ L9 | [logika-status] priprema.json bez tmp+os.replace; prepolovljen fajl → priprema nestaje iz spiska, izvor se otvara kao „izvor.jpg“ sa podrazumevanim podešavanjima |
| 233 | Upis | server.py:64 with open(tmp, "w", encoding="utf-8") as f: | dopisano | OK | [logika-status] red.json.cuva pod _RED_BRAVA |
| 234 | Upis | server.py:67 json.dump({"redosled": red, "slike": slike}, f, ensure_ascii | dopisano | OK | [logika-status] snimak reda; posle Ugasi + restart vraćene sve slike sa podešavanjima |
| 235 | Upis | server.py:68 os.replace(tmp, put) | dopisano | OK | [logika-status] os.replace |
| 236 | Upis | server.py:91 os.replace(RED_FAJL, RED_FAJL + ".pokvaren") | dopisano | OK | [logika-status] pokvaren red.json i „slike“ kao lista → .pokvaren, radne kopije ostaju (1 → 1) |
| 237 | Upis | Upis po polju: podešavanja slike (13 polja): klizač, vučenje, točkić, dvoklik, Auto, preset, paleta, birač, rotacija, og | dopisano | OK | [korisnik-status] f3, f4: sve preživi osvežavanje i restart (osim <120 ms, K6) |
| 238 | Upis | Upis po polju: ram: ručno, STL, Nov ram, brisanje | dopisano | NALAZ K2 | [korisnik-status] dvoklik duplira |
| 239 | Upis | Upis po polju: štampač/papir: Podešavanja, dijalog štampe, svi_papiri | dopisano | NALAZ K9 | [korisnik-status] prikaz ≠ sačuvan medij |
| 240 | Upis | Upis po polju: tabak ivica/razmak: polje, Iskoristi list do kraja | dopisano | NALAZ K3 | [korisnik-status] nema gornje granice |
| 241 | Upis | Upis po polju: lenjir: Tabak čekboks, Podešavanja→Kalibracija | dopisano | OK | [korisnik-status] f5: oba usklađena posle osvežavanja |
| 242 | Upis | Upis po polju: pod (slika): uvoz, podesi, auto, otvori iz biblioteke, biblioteka/otvori, red.json, restart | dopisano | OK | [logika-status] sva polja prežive; auto menja samo 4; podesi prima i nepoznate ključeve (L13) |
| 243 | Upis | Upis po polju: priprema (slika): sačuvaj, obriši pripremu, restart | dopisano | OK | [logika-status] null posle brisanja; slika ostaje sa nestalim fajlom (L4) |
| 244 | Upis | Upis po polju: tabak.ivica/razmak: Margina/Razmak (UI), tabak_maks, /api/app, /api/podaci, provera.py | dopisano | NALAZ L3,L2 | [logika-status] UI i /api/app bez gornje granice; provera.py menja |
| 245 | Upis | Upis po polju: tabak.lenjir: prekidač na Tabak, Podešavanja → Kalibracija | dopisano | OK | [logika-status] oba šalju /api/app, ostala polja ostaju |
| 246 | Upis | Upis po polju: stampač.kalibracija: Upiši meru, /api/podaci | dopisano | NALAZ L1 | [logika-status] mera sa lista sa slikama pogrešna osnova |
| 247 | Upis | Upis po polju: stampač.kalibracija_lista: kontrolni PDF, kontrolni štampa, prvi upis mere | dopisano | NALAZ L1 | [logika-status] ne upisuje se pri štampi/PDF-u listova sa slikama, a na njima piše „IZMERI SUBLEROM“ |
| 248 | Upis | Upis po polju: stampač.sistemsko_ime/medij/papir: Podešavanja → Štampač, dijalog štampe | dopisano | OK | [logika-status] oba idu /api/stampac, ostala polja (kalibracija) ostaju |
| 249 | Upis | Upis po polju: ramovi / izabrani_ram: sačuvaj ram, izaberi, obriši, /api/podaci, provera.py | dopisano | NALAZ L6,L7,L2 | [logika-status] — |
| 250 | Upis | Upis po polju: app.tema/biblioteka/svi_papiri/obrezi_rub: Sačuvaj podešavanja, dugmad teme | dopisano | OK | [logika-status] ostala polja ostaju; biblioteka null → podrazumevana |
| 251 | Upis | Upis po polju: dnevnik: rad app, brisanje starijih, testovi | dopisano | NALAZ L10,L11 | [logika-status] — |
| 252 | Upis | priprema.json (biblioteka.sacuvaj, prepisi) | dopisano | NALAZ PR2 | [pravila-status] f8.py: prekid upisa → fajl `{"naziv": "Pro`, priprema nestaje iz spiska, `ucitaj` baca JSONDecodeError |
| 253 | Upis | profili.json ručna izmena | dopisano | NALAZ PR8 | [pravila-status] f3.py: 70.0 → 69.1, odgovor bez upozorenja |

## Spolja (13)

Za svaki red: uspeh, greška, sporo / timeout, neočekivan oblik odgovora; za Claude i katalog odgovora iz QUALITY_ASSURANCE.md.

| # | Vrsta | Stavka | Mesto | Status | Dokaz / nalaz |
|---|---|---|---|---|---|
| 254 | Spolja | osvezi.py:11 z = urllib.request.Request(BAZA + putanja, method=metod) | osvezi.py:11 | OK | [logika-status] osvezi.py samo GET; POST rute daju 405 → ništa se ne menja |
| 255 | Spolja | osvezi.py:13 with urllib.request.urlopen(z, timeout=6) as o: | osvezi.py:13 | OK | [logika-status] timeout 6, HTTPError i izuzetak uhvaćeni |
| 256 | Spolja | provera.py:8 with urllib.request.urlopen(urllib.request.Request(B+put, me | provera.py:8 | NALAZ L2 | [logika-status] provera.py POST /api/tabak_maks i /api/izaberi_ram/0 menjaju ivicu/razmak i aktivni ram |
| 257 | Spolja | prozor.py:73 subprocess.Popen([exe, "--app=" + url, "--user-data-dir=" + | prozor.py:73 | OK | [logika-status] lažni msedge u PATH: tačni argumenti (--app, svoj profil); neizvršiv / bez Edge → webbrowser, bez izuzetka |
| 258 | Spolja | server.py:1296 with urllib.request.urlopen(url + "/health", timeout=2) as o | server.py:1296 | OK | QA 05.12 popravka PR5: tests/test_pokretanje.py RestartTest (stari server drži port → ugašen, novi se diže) i DrugiStartTest prolaze; svez-2 probao --restart uživo |
| 259 | Spolja | server.py:1335 z = urllib.request.Request(url + "/api/ugasi", data=b'{"osta | server.py:1335 | OK | [logika-status] lažni stari server „false“ (ne gasi se): čeka 30 s, nov proces izlazi rc=1 „Address already in use“, stari radi dalje |
| 260 | Spolja | server.py:1337 urllib.request.urlopen(z, timeout=3).read() | server.py:1337 | OK | [logika-status] izuzetak uhvaćen (sporo/prekid) |
| 261 | Spolja | server.py:1347 subprocess.run(["taskkill", "/F", "/PID", str(pid)], capture | server.py:1347 | NE MOŽE Windows (taskkill) | Mirko: Podešavanja → Verzija → Ažuriraj odmah (kad ima nova verzija) → za ≤ 20 s prozor se sam osveži sa novom verzijom, u Task Manager-u samo jedan proces Košnice Print → ako ne, pošalji podaci\logs dnevnik tog dana |
| 262 | Spolja | server.py:1366 z = urllib.request.Request(url + "/api/prikazi", data=b"{}", | server.py:1366 | OK | [logika-status] katalog 10 odgovora (ok, ok sa razmacima, false, smeće, prazno, 500, druga app 404, sporo 5 s, prekid veze, odsečen JSON): samo ispravan ok ne otvara prozor; nikad drugi server |
| 263 | Spolja | server.py:1368 return b'"ok":true' in urllib.request.urlopen(z, timeout=3). | server.py:1368 | OK | QA 05.12 popravka PR5: tests/test_pokretanje.py RestartTest (stari server drži port → ugašen, novi se diže) i DrugiStartTest prolaze; svez-2 probao --restart uživo |
| 264 | Spolja | update.py:47 r = subprocess.run([exe, *args], cwd=APP_DIR, capture_output | update.py:47 | NALAZ L12 | [logika-status] „ M server.py“ → local ["erver.py"]; git timeout u apply → izuzetak (500) |
| 265 | Spolja | update.py:84 r = subprocess.run([str(py), "-m", "pip", "install", "-q", " | update.py:84 | NALAZ L12 | [logika-status] pip greška → restart ipak; pip timeout → izuzetak posle pull-a, bez restarta |
| 266 | Spolja | update.py:97 subprocess.Popen([sys.executable, str(APP_DIR / LAUNCHER), " | update.py:97 | OK | [logika-status] restart se zove samo kad changed ili druga verzija na disku (lažni git ok/isti/vise) |
| 267 | Spolja | server.py:1255 z = urllib.request.Request(url + "/api/ugasi", data=b'{"osta | dopisano | OK | [logika-status] lažni stari server „false“ (ne gasi se): čeka 30 s, nov proces izlazi rc=1 „Address already in use“, stari radi dalje |
| 268 | Spolja | server.py:1257 urllib.request.urlopen(z, timeout=3).read() | dopisano | OK | [logika-status] izuzetak uhvaćen (sporo/prekid) |
| 269 | Spolja | server.py:1269 z = urllib.request.Request(url + "/api/prikazi", data=b"{}", | dopisano | OK | [logika-status] katalog 10 odgovora (ok, ok sa razmacima, false, smeće, prazno, 500, druga app 404, sporo 5 s, prekid veze, odsečen JSON): samo ispravan ok ne otvara prozor; nikad drugi server |
| 270 | Spolja | server.py:1271 prikazan = b'"ok":true' in urllib.request.urlopen(z, timeout | dopisano | OK | [logika-status] isto; sporo → 3,3 s pa otvori prozor |
| 271 | Spolja | git katalog: ispravan (2 iza, 1.6.0) | dopisano | OK | [logika-status] status behind 2, version 1.6.0 |
| 272 | Spolja | git katalog: drugi oblik („ 3 “, VERSION='1.6.0', izmenjen fajl) | dopisano | NALAZ L12 | [logika-status] behind 3 ok; version '' (jednostruki navodnici ne prepoznati — kod pravi samo "…", prihvatljivo); local „erver.py“ |
| 273 | Spolja | git katalog: pokvaren („two“, odsečen VERSION) | dopisano | OK | [logika-status] behind 0, version '' — bez pada |
| 274 | Spolja | git katalog: prazno | dopisano | OK | [logika-status] behind 0, bez pada |
| 275 | Spolja | git katalog: greška (fetch 128, pull lokalne izmene) | dopisano | OK | [logika-status] ok:false sa porukom, bez restarta |
| 276 | Spolja | git katalog: sporo (timeout) | dopisano | NALAZ L12 | [logika-status] status uhvati; apply → TimeoutExpired → 500 |
| 277 | Spolja | git katalog: ponavlja („2\n2“) | dopisano | OK | [logika-status] behind 0, bez pada |
| 278 | Spolja | git katalog: pull „multiple branches“ pa uspeh | dopisano | OK | [logika-status] drugi pokušaj, changed, restart |
| 279 | Spolja | pip katalog: greška / sporo | dopisano | NALAZ L12 | [logika-status] restart uprkos grešci; timeout → izuzetak |
| 280 | Spolja | stampa_win katalog: ok / bez štampača / izuzetak drajvera | dopisano | OK | [logika-status] test_stampa.py |
| 281 | Spolja | tkinter katalog: putanja / otkazano / () / izuzetak / sporo | dopisano | OK | [logika-status] test_fascikla.py |
