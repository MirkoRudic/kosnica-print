# QUALITY COVERAGE: kosnica-print

Napravio `vajb-osnova/moduli/qa/popis.py`. Status: OK | NALAZ <id> | NE MOŽE <razlog>. Prazno = nije provereno.
QA nije gotov dok `popis.py <app> --provera` ne prođe. Redove koje skripta ne vidi agent dopiše pre provere.

## SPEC (87)

Za svaki red: radi kako piše, u svakoj varijanti koja se na to odnosi.

| # | Vrsta | Stavka | Mesto | Status | Dokaz / nalaz |
|---|---|---|---|---|---|
| 1 | SPEC | 1. Pokretanje: Prečica „Košnica Print“ na Desktopu → app u sopstvenom prozoru (WebView2; b | SPECIFICATION.md:11 |  |  |
| 2 | SPEC | 1. Pokretanje: Drugi klik → otvori se postojeći prozor, ne druga app. | SPECIFICATION.md:12 |  |  |
| 3 | SPEC | 1. Pokretanje: Zaglavlje: logo levo, delovi app u sredini (**Printer · Prelom · Šolja · Ma | SPECIFICATION.md:13 |  |  |
| 4 | SPEC | 1. Pokretanje: Podešavanja: gore tabovi delova app (otvara se na tekućem). Zajedničko (Izg | SPECIFICATION.md:14 |  |  |
| 5 | SPEC | 1. Pokretanje: Nova verzija: pri pokretanju se app sama ažurira (ako ima mrežu); dok radi | SPECIFICATION.md:15 |  |  |
| 6 | SPEC | 1. Pokretanje: Ugasi (gore desno, pored Podešavanja) → gasi server. X na prozoru → isto (P | SPECIFICATION.md:16 |  |  |
| 7 | SPEC | 2. Slike: Opcija „Skini beli rub“ skida samo prazan rub (red ili kolona sa manje od 2 % sa | SPECIFICATION.md:19 |  |  |
| 8 | SPEC | 2. Slike: Uvezi ili prevuci sliku (JPEG, PNG, HEIC, TIFF, WebP, BMP, PDF — prva strana 400 | SPECIFICATION.md:20 |  |  |
| 9 | SPEC | 2. Slike: Red slika (Nedavno) i podešavanja svake slike ostaju posle gašenja, restarta i a | SPECIFICATION.md:21 |  |  |
| 10 | SPEC | 2. Slike: App **nikad ne kadrira umesto mene**: slika se postavi od ivice do ivice; kadrir | SPECIFICATION.md:22 |  |  |
| 11 | SPEC | 2. Slike: Rotacija i ogledalo vide se odmah i u pregledu i u izvozu. | SPECIFICATION.md:23 |  |  |
| 12 | SPEC | 2. Slike: Kartice: **Boja** (auto nivoi, preseti sa klizačem jačine 0–100; sličice preseta | SPECIFICATION.md:24 |  |  |
| 13 | SPEC | 2. Slike: Zatamnjenje pokazuje deo slike koji ispada iz prozora rama (bez natpisa „odsečen | SPECIFICATION.md:25 |  |  |
| 14 | SPEC | 3. Tabak i štampa: Tabak: raspored na A4 po profilu rama, crtice za rez, broj kopija; Marg | SPECIFICATION.md:28 |  |  |
| 15 | SPEC | 3. Tabak i štampa: Štampaj (uvek dole desno) → dijalog pre štampe: obim (podrazumevano **t | SPECIFICATION.md:29 |  |  |
| 16 | SPEC | 3. Tabak i štampa: Posle štampe → zasebna poruka o uspehu (nije isti prozor kao potvrda). | SPECIFICATION.md:30 |  |  |
| 17 | SPEC | 3. Tabak i štampa: Kalibracija se primenjuje pri izradi tabaka, nikad u dijalogu štampe. K | SPECIFICATION.md:31 |  |  |
| 18 | SPEC | 3. Tabak i štampa: Raspored bira orijentaciju sa već oduzetim mestom za lenjir. Ram koji s | SPECIFICATION.md:32 |  |  |
| 19 | SPEC | 3. Tabak i štampa: PDF tabaka ide u `izlaz/` (`magneti_YYYYMMDD_HHMMSS.pdf`). | SPECIFICATION.md:33 |  |  |
| 20 | SPEC | 4. Biblioteka i podešavanja: +** pored naslova Biblioteka → sistemski izbor fascikle; njen | SPECIFICATION.md:36 |  |  |
| 21 | SPEC | 4. Biblioteka i podešavanja: Sačuvana priprema = obična fascikla (`priprema.json` + izvor | SPECIFICATION.md:37 |  |  |
| 22 | SPEC | 4. Biblioteka i podešavanja: Podešavanja (zupčanik): Izgled (tema svetla/tamna/sepija), Ra | SPECIFICATION.md:38 |  |  |
| 23 | SPEC | 4. Biblioteka i podešavanja: Uzak prozor (< 860 px): kolone jedna ispod druge, editor gore | SPECIFICATION.md:39 |  |  |
| 24 | SPEC | 5. Printer (od 1.6.0): Na listu: Jedna slika** → slika preko celog lista unutar margina. T | SPECIFICATION.md:43 |  |  |
| 25 | SPEC | 5. Printer (od 1.6.0): Više slika** → format 9×13, 10×15, 13×18, A6, A5 ili svoj (š × v mm | SPECIFICATION.md:44 |  |  |
| 26 | SPEC | 5. Printer (od 1.6.0): Orijentacija tabaka:** po slici (široka → položeno), uspravno, polo | SPECIFICATION.md:45 |  |  |
| 27 | SPEC | 5. Printer (od 1.6.0): Uklapanje: Popuni** → slika pokriva mesto, višak se pomera mišem (d | SPECIFICATION.md:46 |  |  |
| 28 | SPEC | 5. Printer (od 1.6.0): Margina** po stranama (gore, dole, levo, desno) ili „sve iste“ sa k | SPECIFICATION.md:47 |  |  |
| 29 | SPEC | 5. Printer (od 1.6.0): Komada** (− broj +) je pored dugmeta Štampaj. Komad = ceo list još | SPECIFICATION.md:48 |  |  |
| 30 | SPEC | 5. Printer (od 1.6.0): Štampaj → isti prozor „Pre štampe“ kao svuda (vidi „Korpa“); PDF je | SPECIFICATION.md:49 |  |  |
| 31 | SPEC | 5. Printer (od 1.6.0): Odvojeno od Ramića:** Printer ima svoj Nedavno i svoju biblioteku ( | SPECIFICATION.md:50 |  |  |
| 32 | SPEC | 5. Printer (od 1.6.0): Papir: Printer pamti svoj, odvojeno od Ramića; podrazumevano **obič | SPECIFICATION.md:51 |  |  |
| 33 | SPEC | 5. Printer (od 1.6.0): Printer **nikad ne seče sam**: ni „Skini beli rub“ iz Podešavanja n | SPECIFICATION.md:52 |  |  |
| 34 | SPEC | 5. Printer (od 1.6.0): Položen list ide u štampač kao uspravan A4 okrenut za 90°; kalibrac | SPECIFICATION.md:53 |  |  |
| 35 | SPEC | 6. Šolja (od 1.7.0; od 1.8.1 i: Editor je isti kao u Prelomu** (§7): alati, kartica Elemen | SPECIFICATION.md:57 |  |  |
| 36 | SPEC | 6. Šolja (od 1.7.0; od 1.8.1 i: Kartice: **Element**; **Strana** (boja pozadine, „bez boje | SPECIFICATION.md:58 |  |  |
| 37 | SPEC | 6. Šolja (od 1.7.0; od 1.8.1 i: Ispod kartica je **3D šolja** sa dizajnom; vrti se mišem u | SPECIFICATION.md:59 |  |  |
| 38 | SPEC | 6. Šolja (od 1.7.0; od 1.8.1 i: PNG sa providnom pozadinom ostaje providan (nema belog kva | SPECIFICATION.md:60 |  |  |
| 39 | SPEC | 6. Šolja (od 1.7.0; od 1.8.1 i: Štampa samo na Epson L8050** (Podešavanja → Šolja → Štampa | SPECIFICATION.md:61 |  |  |
| 40 | SPEC | 6. Šolja (od 1.7.0; od 1.8.1 i: „Sačuvaj pripremu“ → fascikla u biblioteci Šolje (`Documen | SPECIFICATION.md:62 |  |  |
| 41 | SPEC | 6. Šolja (od 1.7.0; od 1.8.1 i: Šolja ima svoj Nedavno i svoju biblioteku, kao Printer. | SPECIFICATION.md:63 |  |  |
| 42 | SPEC | 7. Prelom (od 1.8.0): Strana** (kartica): format A6, A5, DL, A4, Vizitka 85×55, Razglednic | SPECIFICATION.md:67 |  |  |
| 43 | SPEC | 7. Prelom (od 1.8.0): Lice / Poleđina** iznad platna; svaka strana ima svoje elemente i sv | SPECIFICATION.md:68 |  |  |
| 44 | SPEC | 7. Prelom (od 1.8.0): Alati:** tekst, pravougaonik, krug, linija; klik na sliku u Nedavno | SPECIFICATION.md:69 |  |  |
| 45 | SPEC | 7. Prelom (od 1.8.0): Desna kolona ima isti raspored u Prelomu i Šolji: kartice, pa „Sačuv | SPECIFICATION.md:70 |  |  |
| 46 | SPEC | 7. Prelom (od 1.8.0): Element** (kartica, siva dok ništa nije izabrano; bez izbora je otvo | SPECIFICATION.md:71 |  |  |
| 47 | SPEC | 7. Prelom (od 1.8.0): Boja** (prva kartica, siva dok slika na strani nije izabrana): isti | SPECIFICATION.md:72 |  |  |
| 48 | SPEC | 7. Prelom (od 1.8.0): Fontovi:** Ožiljak (Special Elite, Saira Stencil One, IBM Plex Sans, | SPECIFICATION.md:73 |  |  |
| 49 | SPEC | 7. Prelom (od 1.8.0): Tabak** (kartica): A4, A3 ili SRA3; komada, razmak, margina, marke z | SPECIFICATION.md:74 |  |  |
| 50 | SPEC | 7. Prelom (od 1.8.0): Štampaj** → potvrda (broj tabaka, upozorenja) → lice na svim tabacim | SPECIFICATION.md:75 |  |  |
| 51 | SPEC | 7. Prelom (od 1.8.0): Sačuvaj kao PDF** (prozor Pre štampe) → ceo tabak (lice, poleđina na | SPECIFICATION.md:76 |  |  |
| 52 | SPEC | 7. Prelom (od 1.8.0): Sačuvaj pripremu** → fascikla u biblioteci Preloma (`Documents\Košni | SPECIFICATION.md:77 |  |  |
| 53 | SPEC | Isto u svim delovima app (1.8.: Nulti list:** platno uvek pokazuje prazan list ili komad u | SPECIFICATION.md:80 |  |  |
| 54 | SPEC | Isto u svim delovima app (1.8.: Traka alata** je iznad platna u svim delovima (Ramić i Pri | SPECIFICATION.md:81 |  |  |
| 55 | SPEC | Isto u svim delovima app (1.8.: Kartice:** Boja je uvek prva, Tabak uvek poslednji; između | SPECIFICATION.md:82 |  |  |
| 56 | SPEC | Isto u svim delovima app (1.8.: Položaj, veličina i ugao** se nameštaju mišem u svim delov | SPECIFICATION.md:83 |  |  |
| 57 | SPEC | Isto u svim delovima app (1.8.: Lenjiri** u mm levo i gore u svim delovima; 0 je na ivici | SPECIFICATION.md:84 |  |  |
| 58 | SPEC | Isto u svim delovima app (1.8.: Sačuvaj pripremu** i **Štampaj** su sivi dok nema sadržaja | SPECIFICATION.md:85 |  |  |
| 59 | SPEC | Isto u svim delovima app (1.8.: Pre štampe:** isti prozor za sve (pregled, štampač, papir, | SPECIFICATION.md:86 |  |  |
| 60 | SPEC | Isto u svim delovima app (1.8.: Biblioteka:** sačuvana priprema svakog dela je jedna stavk | SPECIFICATION.md:87 |  |  |
| 61 | SPEC | Korpa i štampa (1.9.0, isto u : Dole desno:** „Sačuvaj pripremu“ i „Dodaj u korpu“, ispod | SPECIFICATION.md:90 |  |  |
| 62 | SPEC | Korpa i štampa (1.9.0, isto u : Korpa** je u levoj koloni, između Nedavno i Biblioteke: sp | SPECIFICATION.md:91 |  |  |
| 63 | SPEC | Korpa i štampa (1.9.0, isto u : Dodaj u korpu** ubacuje tekuću pripremu sa brojem komada. | SPECIFICATION.md:92 |  |  |
| 64 | SPEC | Korpa i štampa (1.9.0, isto u : Pre štampe → Šta se štampa:** Ova priprema (N kom, popunja | SPECIFICATION.md:93 |  |  |
| 65 | SPEC | Korpa i štampa (1.9.0, isto u : Nova slika je netaknuta** u svim delovima (preset Original | SPECIFICATION.md:94 |  |  |
| 66 | SPEC | Korpa i štampa (1.9.0, isto u : Paleta** je ista svuda (Bela, Papir, Kraft, Mesing, CIM cr | SPECIFICATION.md:95 |  |  |
| 67 | SPEC | Korpa i štampa (1.9.0, isto u : Miš:** točkić u Ramiću menja veličinu slike u prozoru, u P | SPECIFICATION.md:96 |  |  |
| 68 | SPEC | Korpa i štampa (1.9.0, isto u : Šolja → Podešavanja → Kalibracija:** odštampa se list, izm | SPECIFICATION.md:97 |  |  |
| 69 | SPEC | Korpa i štampa (1.9.0, isto u : Ramić uvek štampa marke za rez; Printer sa više slika nema | SPECIFICATION.md:98 |  |  |
| 70 | SPEC | Nedavno i Biblioteka: Traka iznad platna je ista u svim delovima: levo ime pripreme ili sl | SPECIFICATION.md:101 |  |  |
| 71 | SPEC | Nedavno i Biblioteka: Interfejs se ne obeležava mišem ni sa Ctrl+A (UI27); obeležava se sa | SPECIFICATION.md:102 |  |  |
| 72 | SPEC | Nedavno i Biblioteka: Ctrl + točkić** iznad Nedavno ili Biblioteke menja veličinu sličica | SPECIFICATION.md:103 |  |  |
| 73 | SPEC | Tipični zadaci (za korisnički : Ramić:** uvezi fotografiju sa telefona (HEIC), izaberi ram | SPECIFICATION.md:107 |  |  |
| 74 | SPEC | Tipični zadaci (za korisnički : Ramić, porudžbina:** 4 različite slike u isti ram, svaka p | SPECIFICATION.md:108 |  |  |
| 75 | SPEC | Tipični zadaci (za korisnički : Printer:** jedna slika preko celog A4 bez ivica, 3 kopije. | SPECIFICATION.md:109 |  |  |
| 76 | SPEC | Tipični zadaci (za korisnički : Printer:** 6 različitih slika 10×15 na A4, pa ponovi štamp | SPECIFICATION.md:110 |  |  |
| 77 | SPEC | Tipični zadaci (za korisnički : Prelom:** vizitka obostrano (lice sa logom i tekstom, pole | SPECIFICATION.md:111 |  |  |
| 78 | SPEC | Tipični zadaci (za korisnički : Prelom:** letak A5 sa fotografijom preko napusta, popravi | SPECIFICATION.md:112 |  |  |
| 79 | SPEC | Tipični zadaci (za korisnički : Šolja:** serija 20 šolja sa brojevima 037–056, na svakoj p | SPECIFICATION.md:113 |  |  |
| 80 | SPEC | Tipični zadaci (za korisnički : Šolja:** šolja sa imenom za poklon, provera u 3D, štampa j | SPECIFICATION.md:114 |  |  |
| 81 | SPEC | Tipični zadaci (za korisnički : Bilo koji deo:** otvori pripremu od juče iz biblioteke, pr | SPECIFICATION.md:115 |  |  |
| 82 | SPEC | Tipični zadaci (za korisnički : Bilo koji deo:** pogrešno dodato u korpu — izbaci stavku, | SPECIFICATION.md:116 |  |  |
| 83 | SPEC | Tipični zadaci (za korisnički : Podešavanja:** kalibracija štampača (kontrolni list, upis | SPECIFICATION.md:117 |  |  |
| 84 | SPEC | Nije urađeno / nije provereno: Štampa korpe (Ramić, Printer, Prelom, Šolja) i kalibracija | SPECIFICATION.md:125 |  |  |
| 85 | SPEC | Nije urađeno / nije provereno: Prelom na Windows-u: štampa lica i poleđine, A3 iz drajvera | SPECIFICATION.md:126 |  |  |
| 86 | SPEC | Nije urađeno / nije provereno: Printer na Windows-u: štampa, položen list, bez ivica (traž | SPECIFICATION.md:127 |  |  |
| 87 | SPEC | Nije urađeno / nije provereno: Pristup spolja preko Cloudflare Tunnel-a + Access — dogovor | SPECIFICATION.md:128 |  |  |

## Varijanta (8)

| # | Vrsta | Stavka | Mesto | Status | Dokaz / nalaz |
|---|---|---|---|---|---|
| 88 | Varijanta | Širina prozora 390 / 1024 / 1280+ px |  |  |  |
| 89 | Varijanta | Tamna i svetla tema |  |  |  |
| 90 | Varijanta | Prazno stanje (prvo pokretanje, bez podataka) i puno stanje (mnogo stavki, dugačka imena) |  |  |  |
| 91 | Varijanta | Stari podaci (projekat / podešavanja iz prethodne verzije) posle ažuriranja |  |  |  |
| 92 | Varijanta | Spoljni servis nije povezan / ne odgovara / vrati grešku |  |  |  |
| 93 | Varijanta | Osvežavanje strane i restart app usred posla (stanje se vrati, ništa se ne izgubi ni ne ponovi) |  |  |  |
| 94 | Varijanta | Dva zahteva istovremeno (dvoklik, dva prozora, dva posla odjednom) |  |  |  |
| 95 | Varijanta | Redosled van očekivanog (korisnik odobri / klikne pre nego što prethodni korak završi) |  |  |  |

## Ruta (74)

Za svaki red: pogrešan ili prazan ulaz, nepostojeći id, ponovljen poziv, tuđa stranica (F9).

| # | Vrsta | Stavka | Mesto | Status | Dokaz / nalaz |
|---|---|---|---|---|---|
| 96 | Ruta | GET / | server.py:170 |  |  |
| 97 | Ruta | GET /static/<path:p> | server.py:175 |  |  |
| 98 | Ruta | GET /api/podaci | server.py:182 |  |  |
| 99 | Ruta | POST /api/podaci | server.py:201 |  |  |
| 100 | Ruta | POST /api/kalibracija | server.py:218 |  |  |
| 101 | Ruta | POST /api/uvoz | server.py:307 |  |  |
| 102 | Ruta | GET /api/izvor/<sid> | server.py:339 |  |  |
| 103 | Ruta | POST /api/auto/<sid> | server.py:372 |  |  |
| 104 | Ruta | POST /api/podesi/<sid> | server.py:391 |  |  |
| 105 | Ruta | DELETE /api/slika/<sid> | server.py:406 |  |  |
| 106 | Ruta | GET /api/pregled/<sid> | server.py:433 |  |  |
| 107 | Ruta | POST /api/pdf | server.py:449 |  |  |
| 108 | Ruta | POST /api/kontrolni | server.py:483 |  |  |
| 109 | Ruta | GET /api/preuzmi/<ime> | server.py:493 |  |  |
| 110 | Ruta | POST /api/ugasi | server.py:498 |  |  |
| 111 | Ruta | GET /api/stampaci | server.py:526 |  |  |
| 112 | Ruta | POST /api/stampac | server.py:546 |  |  |
| 113 | Ruta | POST /api/kontrolni_stampa | server.py:567 |  |  |
| 114 | Ruta | POST /api/pre_stampe | server.py:598 |  |  |
| 115 | Ruta | POST /api/stampaj | server.py:626 |  |  |
| 116 | Ruta | GET /api/popuna_slika/<kljuc> | server.py:689 |  |  |
| 117 | Ruta | GET /api/preset_slika/<kljuc> | server.py:735 |  |  |
| 118 | Ruta | POST /api/ram | server.py:756 |  |  |
| 119 | Ruta | POST /api/izaberi_ram/<int:i> | server.py:802 |  |  |
| 120 | Ruta | DELETE /api/ram/<int:i> | server.py:814 |  |  |
| 121 | Ruta | POST /api/stl | server.py:829 |  |  |
| 122 | Ruta | POST /api/app | server.py:860 |  |  |
| 123 | Ruta | GET /api/dnevnik | server.py:882 |  |  |
| 124 | Ruta | DELETE /api/dnevnik | server.py:895 |  |  |
| 125 | Ruta | POST /api/prikazi | server.py:903 |  |  |
| 126 | Ruta | GET /health | server.py:912 |  |  |
| 127 | Ruta | GET /api/update | server.py:926 |  |  |
| 128 | Ruta | POST /api/update | server.py:934 |  |  |
| 129 | Ruta | POST /api/izaberi_fasciklu | server.py:969 |  |  |
| 130 | Ruta | POST /api/biblioteka/uvezi_fasciklu | server.py:1019 |  |  |
| 131 | Ruta | GET /api/pregledaj | server.py:1052 |  |  |
| 132 | Ruta | GET /api/slicica | server.py:1090 |  |  |
| 133 | Ruta | POST /api/otvori_iz_biblioteke | server.py:1112 |  |  |
| 134 | Ruta | GET /api/biblioteka | server.py:1154 |  |  |
| 135 | Ruta | GET /api/biblioteka/pregled/<fascikla> | server.py:1160 |  |  |
| 136 | Ruta | POST /api/biblioteka/sacuvaj | server.py:1168 |  |  |
| 137 | Ruta | POST /api/biblioteka/otvori/<fascikla> | server.py:1197 |  |  |
| 138 | Ruta | DELETE /api/biblioteka/<fascikla> | server.py:1214 |  |  |
| 139 | Ruta | POST /api/tabak_maks | server.py:1225 |  |  |
| 140 | Ruta | GET /api/tabak_pregled | server.py:1261 |  |  |
| 141 | Ruta | GET /api/printer | server.py:1368 |  |  |
| 142 | Ruta | POST /api/printer | server.py:1373 |  |  |
| 143 | Ruta | GET /api/printer/pregled | server.py:1435 |  |  |
| 144 | Ruta | POST /api/printer/pdf | server.py:1458 |  |  |
| 145 | Ruta | POST /api/printer/stampaj | server.py:1487 |  |  |
| 146 | Ruta | GET /api/korpa | server.py:1551 |  |  |
| 147 | Ruta | POST /api/korpa | server.py:1556 |  |  |
| 148 | Ruta | GET /api/solja | server.py:1700 |  |  |
| 149 | Ruta | POST /api/solja | server.py:1713 |  |  |
| 150 | Ruta | GET /api/solja/slika/<sid> | server.py:1720 |  |  |
| 151 | Ruta | GET /api/solja/pregled | server.py:1750 |  |  |
| 152 | Ruta | POST /api/solja/kalibracija | server.py:1761 |  |  |
| 153 | Ruta | POST /api/solja/plan | server.py:1781 |  |  |
| 154 | Ruta | POST /api/solja/pdf | server.py:1788 |  |  |
| 155 | Ruta | POST /api/solja/stampac | server.py:1801 |  |  |
| 156 | Ruta | POST /api/solja/drajver | server.py:1814 |  |  |
| 157 | Ruta | POST /api/solja/stampaj | server.py:1840 |  |  |
| 158 | Ruta | POST /api/solja/sacuvaj | server.py:1879 |  |  |
| 159 | Ruta | POST /api/solja/otvori | server.py:1888 |  |  |
| 160 | Ruta | GET /api/prelom | server.py:2018 |  |  |
| 161 | Ruta | POST /api/prelom | server.py:2024 |  |  |
| 162 | Ruta | GET /api/prelom/font | server.py:2032 |  |  |
| 163 | Ruta | POST /api/prelom/font | server.py:2043 |  |  |
| 164 | Ruta | POST /api/prelom/provera | server.py:2075 |  |  |
| 165 | Ruta | GET /api/prelom/pregled | server.py:2105 |  |  |
| 166 | Ruta | POST /api/prelom/pdf | server.py:2122 |  |  |
| 167 | Ruta | POST /api/prelom/stampaj | server.py:2140 |  |  |
| 168 | Ruta | POST /api/prelom/sacuvaj | server.py:2206 |  |  |
| 169 | Ruta | POST /api/prelom/otvori | server.py:2215 |  |  |

## Kontrola (253)

Za svaki red: vidljiva i klikabilna (uitest.covered), radi, posle klika stanje sačuvano i posle osvežavanja.

| # | Vrsta | Stavka | Mesto | Status | Dokaz / nalaz |
|---|---|---|---|---|---|
| 170 | Kontrola | input/color ? (deo_prelom.js) | static/deo_prelom.js:246 |  |  |
| 171 | Kontrola | dugme „Vrati u korpu“ (deo_prelom.js) | static/deo_prelom.js:277 |  |  |
| 172 | Kontrola | dugme „Odustani“ (deo_prelom.js) | static/deo_prelom.js:277 |  |  |
| 173 | Kontrola | dugme „'+['⇤','↔','⇥','⤒','↕','⤓'][i]+'“ (deo_prelom.js) | static/deo_prelom.js:295 |  |  |
| 174 | Kontrola | input/range ? (deo_prelom.js) | static/deo_prelom.js:297 |  |  |
| 175 | Kontrola | select pl-font (deo_prelom.js) | static/deo_prelom.js:301 |  |  |
| 176 | Kontrola | dugme „+“ (deo_prelom.js) | static/deo_prelom.js:302 |  |  |
| 177 | Kontrola | input/number ? (deo_prelom.js) | static/deo_prelom.js:304 |  |  |
| 178 | Kontrola | dugme „'+n+'“ (deo_prelom.js) | static/deo_prelom.js:309 |  |  |
| 179 | Kontrola | input/checkbox pl-brojac (deo_prelom.js) | static/deo_prelom.js:311 |  |  |
| 180 | Kontrola | dugme „Popuni stranu“ (deo_prelom.js) | static/deo_prelom.js:314 |  |  |
| 181 | Kontrola | dugme „U sigurnu zonu“ (deo_prelom.js) | static/deo_prelom.js:314 |  |  |
| 182 | Kontrola | dugme „Ogledalo“ (deo_prelom.js) | static/deo_prelom.js:323 |  |  |
| 183 | Kontrola | dugme „Napred“ (deo_prelom.js) | static/deo_prelom.js:323 |  |  |
| 184 | Kontrola | dugme „Nazad“ (deo_prelom.js) | static/deo_prelom.js:323 |  |  |
| 185 | Kontrola | dugme „Dupliraj“ (deo_prelom.js) | static/deo_prelom.js:324 |  |  |
| 186 | Kontrola | dugme „Obriši“ (deo_prelom.js) | static/deo_prelom.js:324 |  |  |
| 187 | Kontrola | dugme „'+x.ime+'“ (deo_prelom.js) | static/deo_prelom.js:457 |  |  |
| 188 | Kontrola | dugme „Uspravno“ (deo_prelom.js) | static/deo_prelom.js:460 |  |  |
| 189 | Kontrola | dugme „Položeno“ (deo_prelom.js) | static/deo_prelom.js:460 |  |  |
| 190 | Kontrola | input/checkbox ? (deo_prelom.js) | static/deo_prelom.js:465 |  |  |
| 191 | Kontrola | dugme „Obriši poleđinu“ (deo_prelom.js) | static/deo_prelom.js:466 |  |  |
| 192 | Kontrola | dugme „'+p.ime+'“ (deo_prelom.js) | static/deo_prelom.js:527 |  |  |
| 193 | Kontrola | dugme „'+ikona('i-x')+'“ (deo_skripta.html) | static/deo_skripta.html:310 |  |  |
| 194 | Kontrola | input/checkbox ? (deo_skripta.html) | static/deo_skripta.html:1536 |  |  |
| 195 | Kontrola | input/checkbox ? (deo_solja.js) | static/deo_solja.js:9 |  |  |
| 196 | Kontrola | dugme „'+n+'“ (deo_solja.js) | static/deo_solja.js:21 |  |  |
| 197 | Kontrola | dugme „Printer“ (deo_telo.html) | static/deo_telo.html:7 |  |  |
| 198 | Kontrola | dugme „Prelom“ (deo_telo.html) | static/deo_telo.html:8 |  |  |
| 199 | Kontrola | dugme „Šolja“ (deo_telo.html) | static/deo_telo.html:9 |  |  |
| 200 | Kontrola | dugme „Magnet“ (deo_telo.html) | static/deo_telo.html:10 |  |  |
| 201 | Kontrola | dugme „Ramić“ (deo_telo.html) | static/deo_telo.html:11 |  |  |
| 202 | Kontrola | dugme „Uvezi“ (deo_telo.html) | static/deo_telo.html:30 |  |  |
| 203 | Kontrola | dugme „−“ (deo_telo.html) | static/deo_telo.html:68 |  |  |
| 204 | Kontrola | dugme „100%“ (deo_telo.html) | static/deo_telo.html:69 |  |  |
| 205 | Kontrola | dugme „+“ (deo_telo.html) | static/deo_telo.html:70 |  |  |
| 206 | Kontrola | dugme „Lice“ (deo_telo.html) | static/deo_telo.html:76 |  |  |
| 207 | Kontrola | dugme „Poleđina“ (deo_telo.html) | static/deo_telo.html:76 |  |  |
| 208 | Kontrola | dugme „Boja“ (deo_telo.html) | static/deo_telo.html:98 |  |  |
| 209 | Kontrola | dugme „Preklop“ (deo_telo.html) | static/deo_telo.html:99 |  |  |
| 210 | Kontrola | dugme „Tabak“ (deo_telo.html) | static/deo_telo.html:100 |  |  |
| 211 | Kontrola | input/range b-jacina (deo_telo.html) | static/deo_telo.html:113 |  |  |
| 212 | Kontrola | dugme „Automatski sredi sliku“ (deo_telo.html) | static/deo_telo.html:116 |  |  |
| 213 | Kontrola | input/range b-crna (deo_telo.html) | static/deo_telo.html:118 |  |  |
| 214 | Kontrola | input/range b-bela (deo_telo.html) | static/deo_telo.html:120 |  |  |
| 215 | Kontrola | input/range b-zas (deo_telo.html) | static/deo_telo.html:122 |  |  |
| 216 | Kontrola | input/range b-jas (deo_telo.html) | static/deo_telo.html:124 |  |  |
| 217 | Kontrola | dugme „Papir“ (deo_telo.html) | static/deo_telo.html:133 |  |  |
| 218 | Kontrola | dugme „Zamućena slika“ (deo_telo.html) | static/deo_telo.html:133 |  |  |
| 219 | Kontrola | input/color boja-lista-birac (deo_telo.html) | static/deo_telo.html:138 |  |  |
| 220 | Kontrola | input/color boja-birac (deo_telo.html) | static/deo_telo.html:154 |  |  |
| 221 | Kontrola | input/number t-ivica (deo_telo.html) | static/deo_telo.html:169 |  |  |
| 222 | Kontrola | input/number t-razmak (deo_telo.html) | static/deo_telo.html:171 |  |  |
| 223 | Kontrola | dugme „Iskoristi tabak do kraja“ (deo_telo.html) | static/deo_telo.html:173 |  |  |
| 224 | Kontrola | input/checkbox lenjir (deo_telo.html) | static/deo_telo.html:174 |  |  |
| 225 | Kontrola | dugme „Jedna slika“ (deo_telo.html) | static/deo_telo.html:181 |  |  |
| 226 | Kontrola | dugme „Više slika“ (deo_telo.html) | static/deo_telo.html:181 |  |  |
| 227 | Kontrola | select p-format (deo_telo.html) | static/deo_telo.html:185 |  |  |
| 228 | Kontrola | input/number p-svoj-s (deo_telo.html) | static/deo_telo.html:191 |  |  |
| 229 | Kontrola | input/number p-svoj-v (deo_telo.html) | static/deo_telo.html:191 |  |  |
| 230 | Kontrola | input/number p-razmak (deo_telo.html) | static/deo_telo.html:193 |  |  |
| 231 | Kontrola | dugme „Po slici“ (deo_telo.html) | static/deo_telo.html:199 |  |  |
| 232 | Kontrola | dugme „Uspravno“ (deo_telo.html) | static/deo_telo.html:199 |  |  |
| 233 | Kontrola | dugme „Položeno“ (deo_telo.html) | static/deo_telo.html:199 |  |  |
| 234 | Kontrola | dugme „Popuni“ (deo_telo.html) | static/deo_telo.html:203 |  |  |
| 235 | Kontrola | dugme „Cela slika“ (deo_telo.html) | static/deo_telo.html:203 |  |  |
| 236 | Kontrola | input/checkbox p-sve-iste (deo_telo.html) | static/deo_telo.html:207 |  |  |
| 237 | Kontrola | input/number ? (deo_telo.html) | static/deo_telo.html:209 |  |  |
| 238 | Kontrola | input/range p-margina (deo_telo.html) | static/deo_telo.html:214 |  |  |
| 239 | Kontrola | dugme „Sačuvaj pripremu“ (deo_telo.html) | static/deo_telo.html:225 |  |  |
| 240 | Kontrola | dugme „Dodaj u korpu“ (deo_telo.html) | static/deo_telo.html:226 |  |  |
| 241 | Kontrola | input/number kop-broj (deo_telo.html) | static/deo_telo.html:231 |  |  |
| 242 | Kontrola | dugme „Štampaj“ (deo_telo.html) | static/deo_telo.html:234 |  |  |
| 243 | Kontrola | dugme „Element“ (deo_telo.html) | static/deo_telo.html:242 |  |  |
| 244 | Kontrola | dugme „Strana“ (deo_telo.html) | static/deo_telo.html:242 |  |  |
| 245 | Kontrola | dugme „Spreda“ (deo_telo.html) | static/deo_telo.html:246 |  |  |
| 246 | Kontrola | dugme „Sleva“ (deo_telo.html) | static/deo_telo.html:246 |  |  |
| 247 | Kontrola | dugme „Zdesna“ (deo_telo.html) | static/deo_telo.html:246 |  |  |
| 248 | Kontrola | input/number pl-kop (deo_telo.html) | static/deo_telo.html:255 |  |  |
| 249 | Kontrola | input/file pl-font-fajl (deo_telo.html) | static/deo_telo.html:261 |  |  |
| 250 | Kontrola | dugme „U redu“ (deo_telo.html) | static/deo_telo.html:272 |  |  |
| 251 | Kontrola | dugme „Odustani“ (deo_telo.html) | static/deo_telo.html:280 |  |  |
| 252 | Kontrola | dugme „Obriši“ (deo_telo.html) | static/deo_telo.html:281 |  |  |
| 253 | Kontrola | input/text naziv-polje (deo_telo.html) | static/deo_telo.html:289 |  |  |
| 254 | Kontrola | dugme „Sačuvaj“ (deo_telo.html) | static/deo_telo.html:293 |  |  |
| 255 | Kontrola | select s-stampac (deo_telo.html) | static/deo_telo.html:302 |  |  |
| 256 | Kontrola | select s-papir (deo_telo.html) | static/deo_telo.html:303 |  |  |
| 257 | Kontrola | select s-opseg (deo_telo.html) | static/deo_telo.html:304 |  |  |
| 258 | Kontrola | input/number s-od (deo_telo.html) | static/deo_telo.html:306 |  |  |
| 259 | Kontrola | input/number s-do (deo_telo.html) | static/deo_telo.html:307 |  |  |
| 260 | Kontrola | select s-strane (deo_telo.html) | static/deo_telo.html:310 |  |  |
| 261 | Kontrola | dugme „Sačuvaj kao PDF“ (deo_telo.html) | static/deo_telo.html:318 |  |  |
| 262 | Kontrola | dugme „Pošalji na štampač“ (deo_telo.html) | static/deo_telo.html:320 |  |  |
| 263 | Kontrola | dugme „Svetla“ (deo_telo.html) | static/deo_telo.html:339 |  |  |
| 264 | Kontrola | dugme „Tamna“ (deo_telo.html) | static/deo_telo.html:340 |  |  |
| 265 | Kontrola | dugme „Sepija“ (deo_telo.html) | static/deo_telo.html:341 |  |  |
| 266 | Kontrola | dugme „Nov ram“ (deo_telo.html) | static/deo_telo.html:349 |  |  |
| 267 | Kontrola | input/text r-naziv (deo_telo.html) | static/deo_telo.html:353 |  |  |
| 268 | Kontrola | input/number r-ps (deo_telo.html) | static/deo_telo.html:355 |  |  |
| 269 | Kontrola | input/number r-pv (deo_telo.html) | static/deo_telo.html:356 |  |  |
| 270 | Kontrola | input/number r-rs (deo_telo.html) | static/deo_telo.html:357 |  |  |
| 271 | Kontrola | input/number r-rv (deo_telo.html) | static/deo_telo.html:358 |  |  |
| 272 | Kontrola | input/number r-nap (deo_telo.html) | static/deo_telo.html:359 |  |  |
| 273 | Kontrola | input/number r-ostro (deo_telo.html) | static/deo_telo.html:360 |  |  |
| 274 | Kontrola | dugme „Sačuvaj ram“ (deo_telo.html) | static/deo_telo.html:363 |  |  |
| 275 | Kontrola | dugme „Izmeri iz STL-a“ (deo_telo.html) | static/deo_telo.html:364 |  |  |
| 276 | Kontrola | input/file stl-fajl (deo_telo.html) | static/deo_telo.html:368 |  |  |
| 277 | Kontrola | select izbor-stampaca (deo_telo.html) | static/deo_telo.html:376 |  |  |
| 278 | Kontrola | select izbor-papira (deo_telo.html) | static/deo_telo.html:377 |  |  |
| 279 | Kontrola | input/checkbox p-svi-papiri (deo_telo.html) | static/deo_telo.html:382 |  |  |
| 280 | Kontrola | select so-izbor-stampaca (deo_telo.html) | static/deo_telo.html:388 |  |  |
| 281 | Kontrola | dugme „Zapamti podešavanja drajvera…“ (deo_telo.html) | static/deo_telo.html:390 |  |  |
| 282 | Kontrola | input/number so-kal (deo_telo.html) | static/deo_telo.html:402 |  |  |
| 283 | Kontrola | input/text so-kal-faktor (deo_telo.html) | static/deo_telo.html:404 |  |  |
| 284 | Kontrola | dugme „Upiši meru“ (deo_telo.html) | static/deo_telo.html:406 |  |  |
| 285 | Kontrola | input/number k-izmereno (deo_telo.html) | static/deo_telo.html:416 |  |  |
| 286 | Kontrola | input/text k-faktor (deo_telo.html) | static/deo_telo.html:418 |  |  |
| 287 | Kontrola | dugme „Odštampaj kontrolni list“ (deo_telo.html) | static/deo_telo.html:421 |  |  |
| 288 | Kontrola | input/checkbox p-lenjir (deo_telo.html) | static/deo_telo.html:425 |  |  |
| 289 | Kontrola | input/checkbox p-obrezi-rub (deo_telo.html) | static/deo_telo.html:431 |  |  |
| 290 | Kontrola | input/text p-biblioteka (deo_telo.html) | static/deo_telo.html:439 |  |  |
| 291 | Kontrola | dugme „Izaberi…“ (deo_telo.html) | static/deo_telo.html:440 |  |  |
| 292 | Kontrola | input/text p-biblioteka-solja (deo_telo.html) | static/deo_telo.html:444 |  |  |
| 293 | Kontrola | input/text p-biblioteka-prelom (deo_telo.html) | static/deo_telo.html:449 |  |  |
| 294 | Kontrola | input/text p-biblioteka-printer (deo_telo.html) | static/deo_telo.html:454 |  |  |
| 295 | Kontrola | input/text dnevnik-trazi (deo_telo.html) | static/deo_telo.html:464 |  |  |
| 296 | Kontrola | select dnevnik-dana (deo_telo.html) | static/deo_telo.html:465 |  |  |
| 297 | Kontrola | input/checkbox dnevnik-greske (deo_telo.html) | static/deo_telo.html:469 |  |  |
| 298 | Kontrola | dugme „Osveži“ (deo_telo.html) | static/deo_telo.html:470 |  |  |
| 299 | Kontrola | select dnevnik-starost (deo_telo.html) | static/deo_telo.html:474 |  |  |
| 300 | Kontrola | dugme „Sačuvaj podešavanja“ (deo_telo.html) | static/deo_telo.html:489 |  |  |
| 301 | Kontrola | dugme „Printer“ (index.html) | static/index.html:495 |  |  |
| 302 | Kontrola | dugme „Prelom“ (index.html) | static/index.html:496 |  |  |
| 303 | Kontrola | dugme „Šolja“ (index.html) | static/index.html:497 |  |  |
| 304 | Kontrola | dugme „Magnet“ (index.html) | static/index.html:498 |  |  |
| 305 | Kontrola | dugme „Ramić“ (index.html) | static/index.html:499 |  |  |
| 306 | Kontrola | dugme „Uvezi“ (index.html) | static/index.html:518 |  |  |
| 307 | Kontrola | dugme „−“ (index.html) | static/index.html:556 |  |  |
| 308 | Kontrola | dugme „100%“ (index.html) | static/index.html:557 |  |  |
| 309 | Kontrola | dugme „+“ (index.html) | static/index.html:558 |  |  |
| 310 | Kontrola | dugme „Lice“ (index.html) | static/index.html:564 |  |  |
| 311 | Kontrola | dugme „Poleđina“ (index.html) | static/index.html:564 |  |  |
| 312 | Kontrola | dugme „Boja“ (index.html) | static/index.html:586 |  |  |
| 313 | Kontrola | dugme „Preklop“ (index.html) | static/index.html:587 |  |  |
| 314 | Kontrola | dugme „Tabak“ (index.html) | static/index.html:588 |  |  |
| 315 | Kontrola | input/range b-jacina (index.html) | static/index.html:601 |  |  |
| 316 | Kontrola | dugme „Automatski sredi sliku“ (index.html) | static/index.html:604 |  |  |
| 317 | Kontrola | input/range b-crna (index.html) | static/index.html:606 |  |  |
| 318 | Kontrola | input/range b-bela (index.html) | static/index.html:608 |  |  |
| 319 | Kontrola | input/range b-zas (index.html) | static/index.html:610 |  |  |
| 320 | Kontrola | input/range b-jas (index.html) | static/index.html:612 |  |  |
| 321 | Kontrola | dugme „Papir“ (index.html) | static/index.html:621 |  |  |
| 322 | Kontrola | dugme „Zamućena slika“ (index.html) | static/index.html:621 |  |  |
| 323 | Kontrola | input/color boja-lista-birac (index.html) | static/index.html:626 |  |  |
| 324 | Kontrola | input/color boja-birac (index.html) | static/index.html:642 |  |  |
| 325 | Kontrola | input/number t-ivica (index.html) | static/index.html:657 |  |  |
| 326 | Kontrola | input/number t-razmak (index.html) | static/index.html:659 |  |  |
| 327 | Kontrola | dugme „Iskoristi tabak do kraja“ (index.html) | static/index.html:661 |  |  |
| 328 | Kontrola | input/checkbox lenjir (index.html) | static/index.html:662 |  |  |
| 329 | Kontrola | dugme „Jedna slika“ (index.html) | static/index.html:669 |  |  |
| 330 | Kontrola | dugme „Više slika“ (index.html) | static/index.html:669 |  |  |
| 331 | Kontrola | select p-format (index.html) | static/index.html:673 |  |  |
| 332 | Kontrola | input/number p-svoj-s (index.html) | static/index.html:679 |  |  |
| 333 | Kontrola | input/number p-svoj-v (index.html) | static/index.html:679 |  |  |
| 334 | Kontrola | input/number p-razmak (index.html) | static/index.html:681 |  |  |
| 335 | Kontrola | dugme „Po slici“ (index.html) | static/index.html:687 |  |  |
| 336 | Kontrola | dugme „Uspravno“ (index.html) | static/index.html:687 |  |  |
| 337 | Kontrola | dugme „Položeno“ (index.html) | static/index.html:687 |  |  |
| 338 | Kontrola | dugme „Popuni“ (index.html) | static/index.html:691 |  |  |
| 339 | Kontrola | dugme „Cela slika“ (index.html) | static/index.html:691 |  |  |
| 340 | Kontrola | input/checkbox p-sve-iste (index.html) | static/index.html:695 |  |  |
| 341 | Kontrola | input/number ? (index.html) | static/index.html:697 |  |  |
| 342 | Kontrola | input/range p-margina (index.html) | static/index.html:702 |  |  |
| 343 | Kontrola | dugme „Sačuvaj pripremu“ (index.html) | static/index.html:713 |  |  |
| 344 | Kontrola | dugme „Dodaj u korpu“ (index.html) | static/index.html:714 |  |  |
| 345 | Kontrola | input/number kop-broj (index.html) | static/index.html:719 |  |  |
| 346 | Kontrola | dugme „Štampaj“ (index.html) | static/index.html:722 |  |  |
| 347 | Kontrola | dugme „Element“ (index.html) | static/index.html:730 |  |  |
| 348 | Kontrola | dugme „Strana“ (index.html) | static/index.html:730 |  |  |
| 349 | Kontrola | dugme „Spreda“ (index.html) | static/index.html:734 |  |  |
| 350 | Kontrola | dugme „Sleva“ (index.html) | static/index.html:734 |  |  |
| 351 | Kontrola | dugme „Zdesna“ (index.html) | static/index.html:734 |  |  |
| 352 | Kontrola | input/number pl-kop (index.html) | static/index.html:743 |  |  |
| 353 | Kontrola | input/file pl-font-fajl (index.html) | static/index.html:749 |  |  |
| 354 | Kontrola | dugme „U redu“ (index.html) | static/index.html:760 |  |  |
| 355 | Kontrola | dugme „Odustani“ (index.html) | static/index.html:768 |  |  |
| 356 | Kontrola | dugme „Obriši“ (index.html) | static/index.html:769 |  |  |
| 357 | Kontrola | input/text naziv-polje (index.html) | static/index.html:777 |  |  |
| 358 | Kontrola | dugme „Sačuvaj“ (index.html) | static/index.html:781 |  |  |
| 359 | Kontrola | select s-stampac (index.html) | static/index.html:790 |  |  |
| 360 | Kontrola | select s-papir (index.html) | static/index.html:791 |  |  |
| 361 | Kontrola | select s-opseg (index.html) | static/index.html:792 |  |  |
| 362 | Kontrola | input/number s-od (index.html) | static/index.html:794 |  |  |
| 363 | Kontrola | input/number s-do (index.html) | static/index.html:795 |  |  |
| 364 | Kontrola | select s-strane (index.html) | static/index.html:798 |  |  |
| 365 | Kontrola | dugme „Sačuvaj kao PDF“ (index.html) | static/index.html:806 |  |  |
| 366 | Kontrola | dugme „Pošalji na štampač“ (index.html) | static/index.html:808 |  |  |
| 367 | Kontrola | dugme „Svetla“ (index.html) | static/index.html:827 |  |  |
| 368 | Kontrola | dugme „Tamna“ (index.html) | static/index.html:828 |  |  |
| 369 | Kontrola | dugme „Sepija“ (index.html) | static/index.html:829 |  |  |
| 370 | Kontrola | dugme „Nov ram“ (index.html) | static/index.html:837 |  |  |
| 371 | Kontrola | input/text r-naziv (index.html) | static/index.html:841 |  |  |
| 372 | Kontrola | input/number r-ps (index.html) | static/index.html:843 |  |  |
| 373 | Kontrola | input/number r-pv (index.html) | static/index.html:844 |  |  |
| 374 | Kontrola | input/number r-rs (index.html) | static/index.html:845 |  |  |
| 375 | Kontrola | input/number r-rv (index.html) | static/index.html:846 |  |  |
| 376 | Kontrola | input/number r-nap (index.html) | static/index.html:847 |  |  |
| 377 | Kontrola | input/number r-ostro (index.html) | static/index.html:848 |  |  |
| 378 | Kontrola | dugme „Sačuvaj ram“ (index.html) | static/index.html:851 |  |  |
| 379 | Kontrola | dugme „Izmeri iz STL-a“ (index.html) | static/index.html:852 |  |  |
| 380 | Kontrola | input/file stl-fajl (index.html) | static/index.html:856 |  |  |
| 381 | Kontrola | select izbor-stampaca (index.html) | static/index.html:864 |  |  |
| 382 | Kontrola | select izbor-papira (index.html) | static/index.html:865 |  |  |
| 383 | Kontrola | input/checkbox p-svi-papiri (index.html) | static/index.html:870 |  |  |
| 384 | Kontrola | select so-izbor-stampaca (index.html) | static/index.html:876 |  |  |
| 385 | Kontrola | dugme „Zapamti podešavanja drajvera…“ (index.html) | static/index.html:878 |  |  |
| 386 | Kontrola | input/number so-kal (index.html) | static/index.html:890 |  |  |
| 387 | Kontrola | input/text so-kal-faktor (index.html) | static/index.html:892 |  |  |
| 388 | Kontrola | dugme „Upiši meru“ (index.html) | static/index.html:894 |  |  |
| 389 | Kontrola | input/number k-izmereno (index.html) | static/index.html:904 |  |  |
| 390 | Kontrola | input/text k-faktor (index.html) | static/index.html:906 |  |  |
| 391 | Kontrola | dugme „Odštampaj kontrolni list“ (index.html) | static/index.html:909 |  |  |
| 392 | Kontrola | input/checkbox p-lenjir (index.html) | static/index.html:913 |  |  |
| 393 | Kontrola | input/checkbox p-obrezi-rub (index.html) | static/index.html:919 |  |  |
| 394 | Kontrola | input/text p-biblioteka (index.html) | static/index.html:927 |  |  |
| 395 | Kontrola | dugme „Izaberi…“ (index.html) | static/index.html:928 |  |  |
| 396 | Kontrola | input/text p-biblioteka-solja (index.html) | static/index.html:932 |  |  |
| 397 | Kontrola | input/text p-biblioteka-prelom (index.html) | static/index.html:937 |  |  |
| 398 | Kontrola | input/text p-biblioteka-printer (index.html) | static/index.html:942 |  |  |
| 399 | Kontrola | input/text dnevnik-trazi (index.html) | static/index.html:952 |  |  |
| 400 | Kontrola | select dnevnik-dana (index.html) | static/index.html:953 |  |  |
| 401 | Kontrola | input/checkbox dnevnik-greske (index.html) | static/index.html:957 |  |  |
| 402 | Kontrola | dugme „Osveži“ (index.html) | static/index.html:958 |  |  |
| 403 | Kontrola | select dnevnik-starost (index.html) | static/index.html:962 |  |  |
| 404 | Kontrola | dugme „Sačuvaj podešavanja“ (index.html) | static/index.html:977 |  |  |
| 405 | Kontrola | dugme „'+ikona('i-x')+'“ (index.html) | static/index.html:1335 |  |  |
| 406 | Kontrola | input/checkbox ? (index.html) | static/index.html:2561 |  |  |
| 407 | Kontrola | dugme „'+n+'“ (index.html) | static/index.html:2704 |  |  |
| 408 | Kontrola | input/color ? (index.html) | static/index.html:3038 |  |  |
| 409 | Kontrola | dugme „Vrati u korpu“ (index.html) | static/index.html:3069 |  |  |
| 410 | Kontrola | dugme „'+['⇤','↔','⇥','⤒','↕','⤓'][i]+'“ (index.html) | static/index.html:3087 |  |  |
| 411 | Kontrola | input/range ? (index.html) | static/index.html:3089 |  |  |
| 412 | Kontrola | select pl-font (index.html) | static/index.html:3093 |  |  |
| 413 | Kontrola | input/checkbox pl-brojac (index.html) | static/index.html:3103 |  |  |
| 414 | Kontrola | dugme „Popuni stranu“ (index.html) | static/index.html:3106 |  |  |
| 415 | Kontrola | dugme „U sigurnu zonu“ (index.html) | static/index.html:3106 |  |  |
| 416 | Kontrola | dugme „Ogledalo“ (index.html) | static/index.html:3115 |  |  |
| 417 | Kontrola | dugme „Napred“ (index.html) | static/index.html:3115 |  |  |
| 418 | Kontrola | dugme „Nazad“ (index.html) | static/index.html:3115 |  |  |
| 419 | Kontrola | dugme „Dupliraj“ (index.html) | static/index.html:3116 |  |  |
| 420 | Kontrola | dugme „'+x.ime+'“ (index.html) | static/index.html:3249 |  |  |
| 421 | Kontrola | dugme „Obriši poleđinu“ (index.html) | static/index.html:3258 |  |  |
| 422 | Kontrola | dugme „'+p.ime+'“ (index.html) | static/index.html:3319 |  |  |

## Dijalog (2)

Za svaki red: otvara se, Cancel ne menja ništa, OK radi, Esc, ništa ga ne pokriva.

| # | Vrsta | Stavka | Mesto | Status | Dokaz / nalaz |
|---|---|---|---|---|---|
| 423 | Dijalog | <dialog > (deo_telo.html) | static/deo_telo.html:269 |  |  |
| 424 | Dijalog | <dialog > (index.html) | static/index.html:757 |  |  |

## Upis (26)

Za svaki red: atomski (tmp + os.replace), pokvaren fajl pri čitanju, istovremeni upis, svi putevi upisa čuvaju sva polja.

| # | Vrsta | Stavka | Mesto | Status | Dokaz / nalaz |
|---|---|---|---|---|---|
| 425 | Upis | applog.py:81 crash = open(_dir / "crash.log", "a", encoding="utf-8") | applog.py:81 |  |  |
| 426 | Upis | biblioteka.py:106 json.dump(zapis, f, ensure_ascii=False, indent=2) | biblioteka.py:106 |  |  |
| 427 | Upis | papiri.py:92 with open("papiri.json", "w", encoding="utf-8") as f: | papiri.py:92 |  |  |
| 428 | Upis | papiri.py:93 json.dump(d, f, ensure_ascii=False, indent=2) | papiri.py:93 |  |  |
| 429 | Upis | prelom.py:216 with open(kes_put, "w", encoding="utf-8") as f: | prelom.py:216 |  |  |
| 430 | Upis | prelom.py:217 json.dump(kes, f) | prelom.py:217 |  |  |
| 431 | Upis | profili.py:110 os.replace(FAJL, FAJL + ".pokvaren.json") | profili.py:110 |  |  |
| 432 | Upis | profili.py:128 with open(tmp, "w", encoding="utf-8") as f: | profili.py:128 |  |  |
| 433 | Upis | profili.py:129 json.dump(d, f, ensure_ascii=False, indent=2) | profili.py:129 |  |  |
| 434 | Upis | profili.py:138 os.replace(tmp, FAJL) | profili.py:138 |  |  |
| 435 | Upis | sastavi.py:42 with open(put, "w", encoding="utf-8", newline="\n") as f: | sastavi.py:42 |  |  |
| 436 | Upis | server.py:68 with open(tmp, "w", encoding="utf-8") as f: | server.py:68 |  |  |
| 437 | Upis | server.py:71 json.dump({"redosled": red, "slike": slike}, f, ensure_ascii | server.py:71 |  |  |
| 438 | Upis | server.py:72 os.replace(tmp, put) | server.py:72 |  |  |
| 439 | Upis | server.py:98 os.replace(RED_FAJL, RED_FAJL + ".pokvaren") | server.py:98 |  |  |
| 440 | Upis | server.py:1581 with open(tmp, "w", encoding="utf-8") as f: | server.py:1581 |  |  |
| 441 | Upis | server.py:1582 json.dump(z, f, ensure_ascii=False) | server.py:1582 |  |  |
| 442 | Upis | server.py:1583 os.replace(tmp, KORPA_FAJL) | server.py:1583 |  |  |
| 443 | Upis | server.py:1656 with open(tmp, "w", encoding="utf-8") as f: | server.py:1656 |  |  |
| 444 | Upis | server.py:1657 json.dump(dz, f, ensure_ascii=False) | server.py:1657 |  |  |
| 445 | Upis | server.py:1658 os.replace(tmp, SOLJA_FAJL) | server.py:1658 |  |  |
| 446 | Upis | server.py:1920 json.dump(dok, f, ensure_ascii=False) | server.py:1920 |  |  |
| 447 | Upis | server.py:2013 with open(tmp, "w", encoding="utf-8") as f: | server.py:2013 |  |  |
| 448 | Upis | server.py:2014 json.dump(dok, f, ensure_ascii=False) | server.py:2014 |  |  |
| 449 | Upis | server.py:2015 os.replace(tmp, PRELOM_FAJL) | server.py:2015 |  |  |
| 450 | Upis | stampa_win.py:203 json.dump(opis, f, ensure_ascii=False, indent=2) | stampa_win.py:203 |  |  |

## Spolja (12)

Za svaki red: uspeh, greška, sporo / timeout, neočekivan oblik odgovora; za Claude i katalog odgovora iz QUALITY_ASSURANCE.md.

| # | Vrsta | Stavka | Mesto | Status | Dokaz / nalaz |
|---|---|---|---|---|---|
| 451 | Spolja | osvezi.py:11 z = urllib.request.Request(BAZA + putanja, method=metod) | osvezi.py:11 |  |  |
| 452 | Spolja | osvezi.py:13 with urllib.request.urlopen(z, timeout=6) as o: | osvezi.py:13 |  |  |
| 453 | Spolja | provera.py:8 with urllib.request.urlopen(urllib.request.Request(B+put, me | provera.py:8 |  |  |
| 454 | Spolja | prozor.py:73 subprocess.Popen([exe, "--app=" + url, "--user-data-dir=" + | prozor.py:73 |  |  |
| 455 | Spolja | server.py:2242 z = urllib.request.Request(url + "/api/ugasi", data=b'{"osta | server.py:2242 |  |  |
| 456 | Spolja | server.py:2244 urllib.request.urlopen(z, timeout=3).read() | server.py:2244 |  |  |
| 457 | Spolja | server.py:2256 z = urllib.request.Request(url + "/api/prikazi", data=b"{}", | server.py:2256 |  |  |
| 458 | Spolja | server.py:2258 prikazan = b'"ok":true' in urllib.request.urlopen(z, timeout | server.py:2258 |  |  |
| 459 | Spolja | update.py:49 r = subprocess.run([exe, *args], cwd=APP_DIR, capture_output | update.py:49 |  |  |
| 460 | Spolja | update.py:86 r = subprocess.run([str(py), "-m", "pip", "install", "-q", " | update.py:86 |  |  |
| 461 | Spolja | update.py:99 subprocess.Popen([sys.executable, str(APP_DIR / LAUNCHER), " | update.py:99 |  |  |
| 462 | Spolja | update.py:156 subprocess.Popen([sys.executable, str(APP_DIR / LAUNCHER), * | update.py:156 |  |  |
