# Košnica Print — specifikacija

Šta app radi iz ugla korisnika. Svaka izmena ponašanja prvo se upiše ovde, pa u kod.
Oblik: **kad uradim X → desi se Y**. Tehnika i zamke su u `AGENTS.md`, gde smo stali u `STATUS.md`.

## Svrha
Priprema fotografija za ramiće i magnete i štampa na Epson L18050 u radionici Ožiljak. Obrada i izvoz rade u Python procesu, pa se između slike i štampača ništa ne skalira — mere na papiru su tačne.
Ranije „Foto Ramići“. Radi potpuno odvojeno od Košnice 3D.

## 1. Pokretanje
- Prečica „Košnica Print“ na Desktopu → app u sopstvenom prozoru (WebView2; bez njega Edge bez adresne trake), ikonica pored sata. Bez crnog prozora.
- Drugi klik → otvori se postojeći prozor, ne druga app.
- Zaglavlje: logo levo, delovi app u sredini (**Printer · Prelom · Šolja · Magnet · Ramić**), Podešavanja i Ugasi desno. App pamti poslednji otvoren deo. Magnet još nema sadržaj.
- Podešavanja: gore tabovi delova app (otvara se na tekućem). Zajedničko (Izgled, Dnevnik, Verzija) se vidi svuda; Ramić još ima Ramove, Slike (beli rub), Štampač, Kalibraciju i Biblioteku; Printer Štampač (sa svojim papirom), Kalibraciju i Biblioteku. Dnevnik je izlistan u svojoj oblasti, ispod veličine i broja fajlova.
- Nova verzija: pri pokretanju se app sama ažurira (ako ima mrežu); dok radi i pojavi se nova, gore desno stoji dugme „Nova verzija X“ → klik ažurira, prozor se sam osveži.
- Ugasi (gore desno, pored Podešavanja) → gasi server. X na prozoru → isto (P4). Prozor je sopstveni prozor app (WebView2); bez WebView2 Edge bez adresne trake, kao ranije.

## 2. Slike
- Opcija „Skini beli rub“ skida samo prazan rub (red ili kolona sa manje od 2 % sadržaja), ne i deo crteža ispod linije okvira.
- Uvezi ili prevuci sliku (JPEG, PNG, HEIC, TIFF, WebP, BMP, PDF — prva strana 400 dpi, najviše 7000 px po dužoj strani) → slika postaje tekuća i ide na vrh liste. Beli rub PDF skena se skida uvek; kod slika uz Podešavanja → Biblioteka → „Skini beli rub i kod skeniranih slika“.
- Slike koje su bile na radnom stolu i njihova podešavanja ostaju posle gašenja, restarta i ažuriranja (app ih pamti iznutra; spiska Nedavno nema od 1.20.0). Ista slika iz biblioteke, otvorena ponovo, dolazi sa svojim podešavanjima. Radne kopije koje više nigde ne trebaju brišu se pri startu.
- App **nikad ne kadrira umesto mene**: slika se postavi od ivice do ivice; kadriranje mišem kao u Canvi.
- Rotacija i ogledalo vide se odmah i u pregledu i u izvozu.
- Kartice: **Slika** (do 1.18.0 „Boja“; **Ukloni pozadinu** / Vrati pozadinu — AI model rembg radi lokalno i besplatno, prvi put preuzme model od oko 170 MB, pa traje nekoliko sekundi po slici; providni deo se u Ramiću i Printeru štampa kao beo papir, u Prelomu i Šolji ostaje providan; auto nivoi, preseti sa klizačem jačine 0–100; sličice preseta na slici sa radnog stola, a kad je sto prazan na ugrađenom uzorku (pas u šumi); pregled preseta i otisak izgledaju isto i kod Rastera i Plakata; jasnoća (podrazumevano 30) se primenjuje uvek — do 1.5.0 baš 30 nije imala dejstvo, pa ranije sačuvane pripreme sada izlaze malo kontrastnije), **Preklop** (puna boja ili zamućena kopija, paleta + pipeta), **Tabak**.
- Zatamnjenje pokazuje deo slike koji ispada iz prozora rama (bez natpisa „odsečeno“).

## 3. Tabak i štampa
- Tabak: gore izbor rama (padajući; mere i nov ram su u Podešavanja → Ramovi), raspored na A4 po profilu rama, crtice za rez; Margina i Razmak vidljivi.
- Štampaj (uvek dole desno) → dijalog pre štampe: obim (podrazumevano **tekuća slika**), štampač, papir (tri imena; ceo spisak drajvera samo uz `svi_papiri`), kopije, pregled sa pravom slikom.
- Posle štampe → zasebna poruka o uspehu (nije isti prozor kao potvrda).
- Kalibracija se primenjuje pri izradi tabaka, nikad u dijalogu štampe. Kontrolni list se štampa sa trenutnim faktorom, pa se upisana mera računa od faktora kojim je list odštampan (ponovna provera samo dotera; isti upis dvaput daje isti faktor); mera dalja od ±10 % od 150 mm i ukupni faktor van 85–115 % se odbijaju sa porukom.
- Raspored bira orijentaciju sa već oduzetim mestom za lenjir. Ram koji sa napustom ne staje na list se ne prihvata. Podešavanje štampača važi samo za ovu app, nikad za sistem.
- PDF tabaka ide u `izlaz/` (`magneti_YYYYMMDD_HHMMSS.pdf`).

## 4. Biblioteka i podešavanja
- **+** dole u Biblioteci → sistemski izbor fascikle → fascikla ide u omiljene (do 1.24 se kopirala u finale).
- **Skloni iz biblioteke** (desni klik na fasciklu ili sačuvanu pripremu u drvetu): stavka se više ne vidi u app, fascikla na disku ostaje netaknuta. Sklonjene se vide u Podešavanja → Biblioteka → „Sklonjene fascikle“, gde ih „Vrati“ ponovo prikazuje. Pamti se po delu app (svaki ima svoju biblioteku).
- Sačuvana priprema = obična fascikla (`priprema.json` + izvor + pregled), vidljiva i bez app; drvo fascikli levo. U fascikli pripreme drvo nudi samo izvor (pregled.jpg je sličica); otvara se pod imenom pripreme.
- **Sačuvaj pripremu** (svi delovi): kad je tekuća priprema otvorena iz biblioteke ili već sačuvana, prozor nudi „Sačuvaj“ (menja tu pripremu, ime ostaje) i „Sačuvaj kao novu“; inače pravi novu (zauzeto ime dobija „ (2)“). Sačuvana stavka se u Biblioteci odmah vidi i kratko je naglašena.
- Podešavanja (zupčanik) se čuvaju odmah, bez dugmeta „Sačuvaj“: Izgled (tema svetla/tamna/sepija), Ramovi (i „Izmeri iz STL-a“), Štampač (i „Prikaži sve tipove papira“), Kalibracija (kontrolni list → šubler → upis mere; „Lenjir i na listovima sa slikama“), Biblioteka (fascikla, beli rub), Dnevnik, Verzija i ažuriranje.
- Uzak prozor (< 860 px): kolone jedna ispod druge, editor gore, bez bočnog skrola.

## 5. Printer (od 1.6.0)
Isto kao Ramić (uvoz, Biblioteka, Slika, rotacija i ogledalo, kalibracija, dijalog pre štampe), ali bez profila rama: slike idu na A4. Kartica je **Tabak**, kao u ostalim delovima (do 1.8.4 se zvala List).
- **Na listu: Jedna slika** → slika preko celog lista unutar margina. Točkić miša nad slikom je smanjuje ispod 100 % → slika na sredini, okolo papir.
- **Više slika** → format 9×13, 10×15, 13×18, A6, A5 ili svoj (š × v mm) i razmak; app sama okreće mesta i list tako da stane najviše i piše „Staje N na list“. Klik na mesto na listu ga izabere (i ta slika postaje tekuća); klik na sliku u Biblioteci je stavlja na izabrano mesto, a može se i **prevući** iz Biblioteke na bilo koje mesto. Mesto bez dodeljene slike dobija tekuću.
- **Sačuvaj pripremu** čuva ceo list: podešavanja, slike i koja je na kom mestu (`list.json`, slike, pregled). Klik u Biblioteci vraća list kakav je bio; slike se ne dupliraju.
- **Orijentacija tabaka:** po slici (široka → položeno), uspravno, položeno.
- **Uklapanje: Popuni** → slika pokriva mesto, višak se pomera mišem (dvoklik vraća na sredinu). **Cela slika** → vidi se cela, ostatak mesta je ono iz kartice Preklop: papir, boja ili zamućena slika.
- **Margina** po stranama (gore, dole, levo, desno) ili „sve iste“ sa klizačem. **0 mm** → štampa bez ivica: app traži A4 bez ivica u drajveru; ako ga nema, štampa običan A4 i javlja da je ostao rub štampača.
- **Komada** (− broj +) je pored dugmeta Štampaj. Komad = ceo list još jednom.
- Štampaj → isti prozor „Pre štampe“ kao svuda (vidi „Korpa“); PDF je u tom prozoru („Sačuvaj kao PDF“, `izlaz/printer_YYYYMMDD_HHMMSS.pdf`).
- **Odvojeno od Ramića:** Printer ima svoju biblioteku (podrazumevano `Documents\Košnica Printer`, menja se u Podešavanja → Biblioteka → Printer). Slika uvezena u Printeru se ne vidi u Ramiću i obrnuto; slike uvezene pre 1.6.6 su u Ramiću.
- Papir: Printer pamti svoj, odvojeno od Ramića; podrazumevano **običan papir**. Promena papira u prozoru pre štampe u Printeru ne menja papir Ramića.
- Printer **nikad ne seče sam**: ni „Skini beli rub“ iz Podešavanja ni prazan rub PDF-a ne važe ovde — slika ide na list cela (to važi samo za Ramić).
- Položen list ide u štampač kao uspravan A4 okrenut za 90°; kalibracija skalira ceo list oko sredine.

## 6. Šolja (od 1.7.0; od 1.8.1 isti editor kao Prelom)
Papir za sublimaciju jedne šolje: **210 × 100 mm** (Mirkov šablon za šolje). Sredina papira je strana naspram drške, krajevi su kod drške. Šolja privremeno Ø 8,2 × 9,6 cm (Mirko meri).
- **Editor je isti kao u Prelomu** (§7): alati, kartica Element, Poništi/Ponovi, prečice, fontovi. Razlike: format je stalan, nema napusta ni poleđine.
- Kartice: **Element**; **Strana** (boja pozadine, „bez boje“ vraća čist papir; sigurna zona 1 cm); **Tabak** (komada na tabaku 1–3 po šablonu, marke za sečenje).
- Ispod kartica je **3D šolja** na milimetarskom papiru; vrti se mišem u svim pravcima. Gore desno: preuzimanje videa i **Uvećaj** (ili dupli klik) — šolja se otvara u plutajućem prozoru, 30 mm od ivica app, gde točkić približava/udaljava, a dole desno je **kocka pogleda** kao u slajseru (vuče se mišem i okreće šolju; klik na stranu: SPREDA, POZADI, LEVO, DESNO, GORE, DOLE; kućica = početni 3/4 pogled). Isto dugme ili Esc zatvara. Ispod šolje „Sačuvaj pripremu“ i „Dodaj u korpu“, pa komada (− N +) i Štampaj.
- PNG sa providnom pozadinom ostaje providan (nema belog kvadrata).
- **Štampa samo na Epson L8050** (Podešavanja → Šolja → Štampač za šolje; podrazumevano prvi štampač sa „L8050“ u imenu), i to sa **zapamćenim podešavanjima drajvera**: „Zapamti podešavanja drajvera…“ otvara Epsonov prozor, Mirko izabere preset „Šolja A4“ (ogledalo, High, bez korekcije boja), app pamti ceo DEVMODE. Ogledalo radi drajver, ne app. **Ramić, Printer i Prelom ne štampaju na L8050.**
- „Sačuvaj pripremu“ → fascikla u biblioteci Šolje (`Documents\Košnica Šolje`) sa `solja.json`, slikama i pregledom; klik na nju u Biblioteci otvara šolju. Šolja iz 1.7.0 se otvara i prebaci u nove elemente.
- **Kalibracija** (Podešavanja → Šolja): „Odštampaj kontrolni list“ šalje tri prazne šolje sa linijama za sečenje; izmeri se razmak između linija (treba 100 mm) i upiše.
- Šolja ima svoju biblioteku, kao Printer.
- **Video za pregled** (ikonica za preuzimanje na 3D šolji): prvo Windowsov prozor „Sačuvaj kao“ sa predloženim imenom „<ime pripreme> - pregled.mp4“ (ime se može promeniti; otvara se poslednja fascikla videa, prvi put Desktop), pa se pravi video, uz procenat dole levo. 10 s, 1080 × 1080, MP4 (oko 3–6 MB) — kamera priđe šolji, pa je mirno obiđe dva puta, sve brže, usput se blago penje (vidi se unutrašnjost) i spušta, i završi spreda; pokret ima **zamućenje kao na kameri** (motion blur); šolja baca meku senku. Pozadina je milimetarski papir (kao i iza 3D šolje u app), dole desno potpis po brend buku: srce sa ožiljkom (CIM crvena) i „PROIZVEDENO U / RADIONICI OŽILJAK“ (Saira Stencil One, Grafit). Ako prozor za čuvanje nije dostupan, video ide u fasciklu izlaz i pokrene se preuzimanje.

## 7. Prelom (od 1.8.0)
Letak, lifleta, vizitka, razglednica, plakat: komad sa **napustom**, raspoređen na **tabak**. Tab je između Printera i Šolje.
- **Strana** (kartica): format A6, A5, DL, A4, Vizitka 85×55, Razglednica 148×105, Kvadrat 148×148 ili svoj (š × v mm), uspravno/položeno; boja pozadine (prvo polje „bez boje“ vraća čist papir); **sigurna zona** (4 mm); **napust** (podrazumevano 3 mm) je od 1.27.0 u kartici **Tabak**, uz marginu, razmak i **Zajednički rez** (komadi se dodiruju i dele liniju reza, napust ostaje samo oko celog bloka, pa razmaka nema — za pozadine koje se nastavljaju ili jednobojne); prikaz tabaka ima **Lice / Poleđina** (1.30.1; od 1.30.2 obe strane iz PDF-a, bez obzira koja je strana otvorena u editoru; poleđina se crta, tačno kako ide u štampač — preslikana za okretanje po dužoj ivici); **Uklopi u list** (1.28.0) srazmerno umanji ceo komad na tabaku (dizajn, napust i sigurnu zonu zajedno) taman toliko da stane koliko bi stalo bez napusta i margina (A6 na A4 → 4, oko 85 %; prevelik komad → 1), pa poruka traži da se dizajn još jednom proveri; u kartici piše „Umanjeno na N %“ i „Vrati 100 %“. Dizajn u editoru ostaje u pravoj meri, umanjuje se samo na tabaku i u PDF-u; vodice (rez crveno, sigurna zona isprekidano, napust posvetljen). Format se bira u svojoj orijentaciji (vizitka i razglednica položeno, letak uspravno), pa se po želji okrene. Promena formata ne pomera elemente (ostaju od gornjeg levog ugla); promena napusta pomera sve elemente obe strane zajedno.
- **Nova** (levo u traci iznad platna) → prazna priprema istog formata, komada 1. Pre nego što se tekuća zameni (Nova, klik na pripremu u Biblioteci), ako ima nesačuvanih izmena, app pita: Sačuvaj / Ne čuvaj / Odustani.
- **Komada** je deo pripreme (čuva se i otvara sa njom); nova priprema počinje sa 1.
- Slika iz Biblioteke **prevučena na sliku** na strani je menja (isto mesto, veličina i ugao); prevučena na prazno ide kao nova.
- **Lice / Poleđina** iznad platna; svaka strana ima svoje elemente i svoje Poništi/Ponovi (Ctrl+Z / Ctrl+Y). Poleđina bez elemenata = jednostrano.
- **Obostrana štampa (1.30.2):** poleđina je uvek za okretanje lista po dužoj ivici (kao stranica knjige), i za položen tabak (ranije je položen išao po kraćoj). Pre poleđine prozor sa slikom kako se okreće. Podešavanja → Obostrana štampa: **Probni list za okretanje** (lice „1“, poleđina „2“ — treba da bude uspravna i tačno iza jedinice) i „Poleđina izlazi naopako — okreni je za 180°“ ako štampač/ulaz okreće list drugačije.
- **Korekcija sive za šolje (1.34.0):** pri štampi šolje sive i skoro sive dobiju plavu po tonu (izmereno na šoljama: L8050, sublimaciono mastilo, preset Šolja A4 — bez toga siva izlazi žuto-maslinasta); od 30 % zasićenosti naviše boja se ne dira. Isključuje se u Podešavanja → Šolja.
- **Unutrašnje marke (1.33.0):** uz marke za sečenje, na svakom uglu komada koji gleda u razmak između komada ide kratko L (1,5 mm, ne dalje od polovine razmaka) — nastavak linija reza, ostaje na odsečku. Kartica Tabak: „Uglovi i između komada“ (podrazumevano uključeno). Kod zajedničkog reza ih nema (pale bi u dizajn suseda).
- **Tabovi (1.32.0):** iznad trake sa alatima su tabovi otvorenih priprema, u svakom delu app svoji (Ramić: slika; Printer: list sa mestima; Prelom/Šolja: priprema). Najviše 8 po delu. „Nova“ i „+“ otvaraju novi prazan tab; priprema ili slika iz biblioteke ide u novi tab, a ako je već otvorena, prelazi se na njen tab. X ili srednji klik zatvara tab (nesačuvana priprema pita za čuvanje). Tačka • = nesačuvane izmene. Tabovi ostaju posle gašenja app. Dok se menja stavka iz korpe, prelazak na drugi tab vraća izmenu u korpu.
- **Šta je otvoreno (1.31.6):** iznad platna uvek piše ime pripreme (tačka • = ima nesačuvanih izmena), „Iz korpe: <stavka>“ ili „Nova priprema · nije sačuvana“.
- **Štancanje serije (1.31.2):** „Dodaj u korpu“ radi i kad je otvorena stavka iz korpe — izmena postaje nova stavka, otvorena stavka ostaje kakva je bila. Ime stavke dobija tekst po kome se razlikuje od prethodne stavke iste pripreme (npr. „Zbor · 17“); isto ime dobija (2), (3). Desni klik → Preimenuj i dalje radi.
- **Izbacivanje otvorene stavke (1.31.1):** stavka korpe koja je otvorena u editoru može da se izbaci (X, desni klik ili Isprazni); editor tada ostaje prazan.
- **Korpa → biblioteka (1.31.0):** u Šolji i Prelomu desni klik na stavku korpe nudi „Sačuvaj u biblioteku…“: bira se projekat i naziv, stavka se čuva kao priprema u finalima, a ostaje i u korpi.
- **Bojice (1.30.6):** pored bojica uvek dva dugmeta — pipeta (kursor postane krstić; klik na dizajn, bojicu ili sliku u aplikaciji uzme boju; Esc odustaje) i paleta (Windows izbor boje).
- **Posle probnog lista za okretanje (1.30.4):** jedno pitanje sa dve slike — „Tačno iza jedinice, uspravna“ ili „Na drugom kraju lista ili naopako“; drugi izbor sam uključi/isključi „Poleđina izlazi naopako“ i traži da se probni list pusti još jednom. „Kasnije“ ne menja ništa.
- **Probni otisak sa poleđinom (1.30.3):** u Prelomu, kad priprema ima poleđinu, prozor probnog otiska pokazuje lice i poleđinu jedno pored drugog; „Odštampaj“ štampa lice, pa prozor za okretanje lista, pa poleđinu (po dužoj ivici, poštuje „poleđina naopako“).
- **Zum editora (1.30.2)** se ne menja kad se pojavi ili nestane traka za tekst; menja se samo kad ga pomeriš ili kad se promeni veličina prozora.
- **Traka za tekst (1.29.0, pravilo UI32):** čim je izabran tekst, ispod gornje trake editora pojavi se red kao u Wordu/Canvi: font (spisak sa izgledom, + dodaj font), veličina u pt (− broj +), boja teksta (A sa crtom u boji, otvara paletu), **B**, *I*, U (podvučeno), S (precrtano), četiri poravnanja (levo, sredina, desno, obostrano), prored i razmak slova. Prečice: Ctrl+B / Ctrl+I / Ctrl+U, Ctrl+L / E / R / J. Stil ide na obeleženi deo teksta, a bez obeleženog na ceo okvir. Podvučeno i precrtano idu i u PDF (i preko razmaka između reči). U kartici Element za tekst ostaje samo Brojač.
- **Alati:** tekst, pravougaonik, krug, linija; klik na sliku u Biblioteci je stavlja na stranu (uklopljenu u sigurnu zonu). Element se vuče, menja veličinu i rotira mišem; strelice pomeraju 1 mm (Shift 10 mm), Ctrl+D duplira, Delete briše, Ctrl+točkić i Ctrl+0 zumiraju.
- Desna kolona ima isti raspored u Prelomu i Šolji: kartice, pa „Sačuvaj pripremu“ i „Dodaj u korpu“, pa komada (− N +) i Štampaj.
- **Element** (kartica, siva dok ništa nije izabrano; bez izbora je otvorena Strana): položaj, veličina i ugao samo mišem (strelice 1 mm, Shift 10 mm); poravnanje na komad (levo/sredina/desno, gore/sredina/dole); providnost; napred/nazad, dupliraj, obriši. Tekst: font, veličina u pt, prored, razmak slova, B / I, poravnanje, boja (paleta Ožiljka + bilo koja). Slika: „Popuni stranu“ (preko napusta), „U sigurnu zonu“. Oblik: ispuna, ivica, debljina, zaobljenje. **Senka** (svaki element; 1.19.0): uključi/isključi, boja, pomak levo-desno i gore-dole (mm), zamućenje (mm), jačina (%); pomak ide po strani, ne okreće se sa elementom. U PDF-u i štampi je ista senka (Python je iscrta kao sliku 150 dpi ispod elementa).
- **Slika** (prva kartica, ranije Boja; siva dok slika na strani nije izabrana): isti preseti, „Automatski sredi sliku“, „Ukloni pozadinu“ i klizači kao u Ramiću, za izabranu sliku; obradu radi Python, pa su ekran, PDF i štampa isti. Nova slika u Prelomu i Šolji počinje bez promene boje.
- **Prazan radni sto ostaje prazan** (Nova, Zatvori sliku) i posle ponovnog pokretanja; ranije je app sama vraćala poslednju sliku (1.25.0).
- **Fontovi:** Ožiljak (Special Elite, Saira Stencil One, IBM Plex Sans, Courier Prime, Ruslan Display, Inter) idu uz app; dodati (+ pored fonta, TTF) idu u `podaci/fontovi`; zatim Windows fontovi. Ispod fonta piše ako nema ČĆĐŠŽ ili ćirilicu. Pregled i PDF koriste isti TTF fajl.
- **Tabak** (kartica): A4, A3 ili SRA3; komada, razmak, margina, marke za sečenje; app sama okreće tabak i komad da stane najviše i piše „Po tabaku“ i „Tabaka“. Ispod je provera: tekst van sigurne zone, slika ispod 200 dpi. SRA3 ide samo u PDF (za štampariju).
- **Štampaj** → potvrda (broj tabaka, upozorenja) → lice na svim tabacima; ako ima poleđina, app kaže da se tabaci okrenu po dužoj ivici i vrate, pa štampa poleđinu (preslikanu levo-desno). Štampa na štampač i papir Printera, sa kalibracijom; ne štampa na L8050. A3 se traži od drajvera.
- **Sačuvaj kao PDF** (prozor Pre štampe) → ceo tabak (lice, poleđina naizmenično) u `izlaz/prelom_YYYYMMDD_HHMMSS.pdf`, fontovi ugrađeni, slike iz originala (najviše 400 dpi za svoju meru).
- **Sačuvaj pripremu** → fascikla u biblioteci Preloma (`Documents\Košnica Prelom`) sa `prelom.json`, slikama i pregledom lica; klik u Biblioteci je otvara. Prelom ima svoju biblioteku.

## Isto u svim delovima app (1.8.2)
- **Nulti list:** platno uvek pokazuje prazan list ili komad u pravoj razmeri (Ramić: prazan ram sa linijom reza i prozora; Printer: A4 sa marginama i mestima; Prelom i Šolja: prazna strana sa vodicama). Nema poruke „Prevuci sliku ovde“; prevlačenje fajla radi na platnu svakog dela, u Prelomu i Šolji slika ide i na stranu (isto i Uvezi).
- **Traka alata** je iznad platna u svim delovima (Ramić i Printer: rotacija i ogledalo; Prelom i Šolja: alati, Poništi/Ponovi, zum), dugmad su siva dok nema čega da se menja.
- **Kartice:** Slika je uvek prva, Tabak uvek poslednji; između je ono što je posebno za taj deo (Ramić i Printer: Preklop; Prelom i Šolja: Element i Strana).
- **Položaj, veličina i ugao** se nameštaju mišem u svim delovima (u Ramiću točkić menja veličinu u prozoru); nema polja za to.
- **Lenjiri** u mm levo i gore u svim delovima; 0 je na ivici reza, traka je komad, naglašen deo je prozor rama, površina unutar margina ili sigurna zona.
- **Sačuvaj pripremu** i **Štampaj** su sivi dok nema sadržaja.
- **Svaki deo ima svoj radni sto:** prelazak u drugi deo app pokazuje ono što je u tom delu bilo poslednji put; slika ni dizajn se ne prenose iz jednog dela u drugi.
- **Ploča dole na radnoj površini** (svi delovi, isto mesto): levo **Linije ▾** (spisak pomoćnih linija tog dela), dugme glavne linije (Prelom i Šolja: Sigurna zona; Ramić: Prozor rama; Printer: Margine lista) i **Mreža** (korak 2,5 / 5 / 10 mm); desno zum kao u PDFactory: Uklopi · procenat sa spiskom · − · klizač · +. Linije po delu: Prelom — linija reza, napust, sigurna zona, sredina, lenjiri; Šolja — ivica papira, sigurna zona, sredina, lenjiri; Ramić — napust, linija reza, prozor rama, sredina prozora, lenjiri (i na praznom ramu); Printer — margine lista, mesta za slike (isprekidan okvir svakog mesta, i kad je jedna slika), sredina mesta, lenjiri. Napust je šrafiran pojas između spoljne ivice i linije reza; u Prelomu i Šolji oko strane je još 4 mm svetlog papira (samo na ekranu), da se linija reza ne poklapa sa ivicom; na liniji reza stoje male providne makaze (gore levo). Prazno mesto na Printeru je belo, bez sive podloge. Ništa se ne štampa; izbor se pamti za svaki deo. **Boje (1.26.1):** crvena je samo linija reza, tamnoplava isprekidana sigurna zona, cijan sredina i magnet, ljubičasta okvir izabranog elementa (kao u Canvi) — nijedna se ne ponavlja. Deo okvira i ručki izabranog elementa koji je van strane vidi se i preko stola (ručke se hvataju samo na strani). U editoru magnet lepi i na mrežu (leva i gornja ivica elementa) kad je mreža uključena. Gornja traka nema zum.
- **Traka iznad platna** počinje sa Poništi i Ponovi u svim delovima (u editoru odmah iza njih **Iseci**), pa ostali alati.
- **Napred / Nazad** pomeraju element preko (ispod) prvog elementa sa kojim se preklapa, kao u Canvi; Na vrh / Na dno idu do kraja.
- **Iseci sliku** (Prelom, Šolja; dugme sa makazama-ugaonikom, C ili desni klik): slika se pokaže cela, poluprovidna, sa okvirom onoga što ostaje; okvir se pomera i menja uglovima, ne izlazi iz slike. Enter ili klik pored primeni, Esc odustane; Poništi vraća. U PDF ide isečen deo originala, ne sličica.
- **Rotacija elementa** (editor): dok se okreće, pored miša piše ugao u stepenima (+ udesno, − ulevo); na 0°, ±90° i 180° se lagano zalepi (±3°), tada je oznaka roze.
- **Tekst sa više stilova:** u jednom okviru teksta obeleži se deo (reč, slova) pa se menja font, veličina, B, I i boja samo za taj deo; bez obeleženog dela menja se ceo okvir. Poravnanje: Levo, Sredina, Desno, Obostrano. PDF crta reči tačno gde ih je postavio editor.
- **Izbor fonta** je spisak u kome je svaki font napisan svojim slovima, sa poljem za traženje; grupe Ožiljak / Dodati / Windows. U Ožiljak fontovima je i **Caveat** (rukopis, Regular i Bold).
- **Magnet na sredinu** (svi delovi, kao u Canvi): dok se element (Prelom, Šolja) ili slika u prozoru/mestu (Ramić, Printer) vuče mišem, blizu sredine strane/prozora/mesta (6 px na ekranu) zalepi se na sredinu i pojavi se tanka roze crta; crta nestane kad se pusti miš. Strelice na tastaturi ne lepe.
- **Poravnanje sa drugim elementima** (Prelom, Šolja, kao u Canvi): dok se element vuče, lepi se i na levu ivicu, sredinu i desnu ivicu (i gornju, sredinu, donju) drugih elemenata; roze crta ide od jednog do drugog elementa. Redosled: sredina strane, drugi elementi, mreža.
- **Desni klik** (svi delovi, kao u Canvi): sopstveni meni sa prečicama.
  - Prelom/Šolja na elementu: Kopiraj, Nalepi, Dupliraj, Obriši · Uredi tekst (tekst) · Popuni stranu, Uklopi u sigurnu zonu, Slika (boja, pozadina) · Na vrh, Napred, Nazad, Na dno · Okreni levo-desno, gore-dole, Na sredinu strane · Zaključaj/Otključaj (zaključan element se bira, ali ne pomera i ne menja). Na praznom: Nalepi, Izaberi sve, Poništi, Ponovi, Dodaj tekst, Uvezi sliku. Prečice: Ctrl+C/X/V/A/D, Del, Ctrl+] / Ctrl+[ (sa Shift: vrh/dno), Ctrl+L, Enter (uredi tekst).
  - Ramić/Printer na platnu: Poništi, Ponovi · Zarotiraj, Okreni · Automatski sredi, Slika (boja, pozadina) · (Printer, više slika: Ista slika na sva mesta, Skini sliku sa mesta) · Stvarna veličina pogleda · Dodaj u korpu, Sačuvaj pripremu, Zatvori sliku.
  - Biblioteka: Otvori (u editoru: Stavi na stranu), Skloni iz biblioteke. Korpa: Otvori, Dupliraj stavku, komad više/manje, Na početak/kraj, Izbaci.
- **Pre štampe:** isti prozor za sve (pregled, štampač, papir, šta se štampa, broj otisaka i listova, upozorenja). Prelom bira lice/poleđinu; Šolja pokazuje štampač za šolje, a papir ide iz zapamćenog preseta.
- **Biblioteka:** sačuvana priprema svakog dela je jedna stavka sa sličicom; klik je otvara (ranije je Ramićeva bila fascikla koja se otvara strelicom).

## Korpa i štampa (1.9.0, isto u svim delovima)
- **Dole desno:** „Sačuvaj pripremu“ i „Dodaj u korpu“, ispod komada (− N +, do 999) i Štampaj. Nema posebnog dugmeta za PDF.
- **Korpa** je na dnu leve kolone, ispod Biblioteke: spisak (redni broj · broj sa brojača, ako ga ima · ime · × N kad je više od 1; u Prelomu i Šolji ime je ime pripreme iz biblioteke, a desni klik → Preimenuj daje svoje), prevlačenjem se menja redosled, × na redu ga briše, kanta (bleda dok miš nije na njoj) prazni korpu posle pitanja „Da li sigurno želiš da isprazniš korpu?“. Ukupan broj komada se ne ispisuje. Klik na red otvara tu pripremu za izmenu (traka „Vrati u korpu“ / „Odustani“). Korpa je posebna za svaki deo app i ostaje posle gašenja.
- **Dodaj u korpu** ubacuje tekuću pripremu sa brojem komada. U Prelomu i Šolji tekst označen kao **Brojač** (kartica Element) dobija redom brojeve: N komada = N različitih stavki (037, 038, 039…), a brojač na strani ide dalje.
- **Pre štampe → Šta se štampa:** uvek počinje sa „Ova priprema“; natpis kaže i dopunu („2 kom + 7 do punog tabaka“), jer se tabak popunjava do kraja; Cela korpa (stavke redom, pakovane na tabake), Deo korpe (od–do). Prozor piše komada i listova; „Sačuvaj kao PDF“ pravi isti posao u PDF.
- **Nova slika je netaknuta** u svim delovima (preset Original, bez auto nivoa); „Automatski sredi sliku“ je dugme.
- **Traka iznad radnog stola** je ista u svim delovima: levo servisna dugmad **Nova · Sačuvaj (Ctrl+S) · Poništi · Ponovi**, pa crta, pa alati tog dela (Ramić/Printer: rotacija i ogledalo; Prelom/Šolja: Lice/Poleđina, tekst, oblici, isecanje). Nova u Ramiću i Printeru prazni radni sto (slike ostaju zapamćene sa podešavanjima), u editoru pravi novu pripremu. Isto je na vrhu menija na desni klik. Ramić i Printer primaju i sliku iz međuspremnika (Ctrl+V ili desni klik → Nalepi sliku); „Zatvori sliku“ ostavlja radni sto prazan.
- **Oblačići** (ime dugmeta kad se miš zadrži) uvek su ceo u prozoru: iznad dugmeta, ili ispod kad gore nema mesta, pomereni od ivice prozora; nikad ih ne seče okvir.
- **Polja za broj** su svuda „− broj +“ (Tabler minus i plus, kao komada pored Štampaj); držanje dugmeta menja broj sve brže, kucanje i strelice na tastaturi rade i dalje. Strelica pregledača nema (1.22.2). Klik na broj otvara padajući spisak celih brojeva (u granicama polja; tekući je označen); kucanje ga zatvara.
- **Probni otisak** (ikonica štampača u traci posle Sačuvaj, i desni klik) u svim delovima: tekući dizajn na **običan A4 papir** na Epsonu L18050, u pravoj veličini, sa kalibracijom tog štampača. Prozor pokazuje list i nudi „Popuni ceo list“ (najviše komada, uspravno ili okrenuto; izbor se pamti po delu). Nije štampa dela app: bez korpe, maraka i tipa papira iz pripreme. Komad širok kao list (šolja 210 × 100) ide do ivica, bez razmaka, 3 na list kao na tabaku Šolje (treća prelazi list 3 mm, u sigurnoj zoni). Uvek 1 : 1, bez ikakvog podešavanja, i bez ispisa koliko staje. Prelom i Šolja se štampaju kao gotov komad, bez napusta (A4 letak staje na A4). Šire od lista se okrene da stane. Veće od A4 i kad je okrenuto (A3 i više): u prozoru piše „Veće od A4: štampa se umanjeno.“, a dugme je „Odštampaj umanjeno na A4“. Printer šalje ceo list kakav je.
- **Napravi duplikat** (desni klik, Ramić i Printer): ista slika sa istim podešavanjima kao nova, za varijante (druga boja, kadar); u Printeru ide na prvo prazno mesto.
- **Paleta** je ista svuda (Bela, Papir, Kraft, Mesing, CIM crvena, Nacrt plava, Grafit) + bilo koja boja.
- **Miš:** točkić u Ramiću menja veličinu slike u prozoru, u Printeru (jedna slika) veličinu slike; Ctrl + točkić zumira pogled u svim delovima, Ctrl+0 vraća. Ramić i Printer imaju Poništi/Ponovi za podešavanja slike (Ctrl+Z / Ctrl+Y) i zum u traci. Editor ima i ogledalo za izabrani element.
- Ramić uvek štampa marke za rez; Printer sa više slika nema marke.

## Leva kolona i Biblioteka
- **Leva kolona (1.21.0):** Uvezi, pa **Biblioteka**, pa **Korpa** na dnu (oko trećine visine kolone). „+“ (uvezi fasciklu) i kanta (isprazni korpu) su u donjem desnom uglu svog okvira, ispod spiska, pa ih sadržaj ne prekriva. Spiska Nedavno nema: klik na sliku u Biblioteci je odmah stavlja na radni sto (Ramić: tekuća slika; Printer: izabrano mesto; Prelom i Šolja: na stranu), a slika se može i prevući na radni sto.
- **Osveži Biblioteku (1.30.0):** ikonica sa strelicama pored „+“ (ili F5) ponovo čita disk — posle premeštanja ili preimenovanja u Exploreru — a otvorene fascikle ostaju otvorene. Isto se radi samo od sebe kad se vratiš u app iz drugog prozora (najviše jednom u 5 s).
- **Drvo od 1.26.0 (menja opis ispod gde se razlikuje):** na vrhu je **Brendovi** — jedna fascikla, ista za sve delove app (putanja u Podešavanja → Biblioteka → „Fascikla sa brendovima“, podrazumevano `Documents\Košnica Brendovi`); u njoj je svaki brend svoja fascikla (Ožiljak, CIM, Svratište…). Pri prvom pokretanju app napravi **Ožiljak** sa **Pozadine** (Papir, Kraft, Grafit, Nacrt, Mm papir, Saće) i **Paterni** (Mm mreža, Saće, Tačke, Pruge, Kvadrati) po brend buku; ništa postojeće ne prepisuje. U Prelomu i Šolji slika iz fascikle čije ime sadrži **„pozadin“** (npr. „3 - Pozadine“, „1 - CIM Pozadine“) pokriva celu stranu sa napustom i ide na dno; slika iz fascikle čije ime sadrži **„patern“** se ponavlja preko cele strane u svojoj pravoj veličini (pločica nosi dpi; ugrađene su 10 px = 1 mm) i isto ide na dno; ostale slike su obične. Ispod Brendova fascikla sa finalima, pa omiljene (sa punom zvezdicom, klik je skida), pa crta, pa **Ovaj računar** (diskovi), **Desktop** i **My Drive** (Google Drive za računar, ako postoji) — ta tri imaju providnu zvezdicu jer su stalno tu. Fascikla koja je u omiljenima ispod crte nema zvezdicu (vidi se gore); ostale dobijaju praznu zvezdicu kad je miš na njima. Prazna fascikla posle klika ima strelicu okrenutu nadole kao otvorena.
- **Biblioteka je kao Windows Explorer:** na vrhu je **fascikla sa finalima** tog dela app (npr. „Šolje Finali“; svaki deo svoju, putanja u Podešavanja → Biblioteka; tu „Sačuvaj pripremu“ čuva i tu „+“ uvozi fasciklu), pa crta, pa **Desktop** sa svim fasciklama i slikama. Otvorenost obe grane se pamti. **Drvo (1.25.0):** gore fascikla sa finalima, ispod nje omiljene fascikle (bilo gde na računaru), crta, pa **Desktop** (i prečice do fascikli, npr. Google Drive) i **ceo računar** (diskovi). Drvo pokazuje samo fascikle i slike koje app čita; skrivene i sistemske fascikle se ne vide; prazna fascikla nema strelicu. **Zvezdica** (vidi se kad je miš na fascikli) ili **+** dole (izbor fascikle) dodaje fasciklu u omiljene — ništa se ne kopira; ponovni klik na zvezdicu je sklanja. **Na disku se menja samo fascikla sa finalima:** tu ima Nova fascikla, Preimenuj (fascikla, priprema, slika; nastavak slike ostaje) i prevlačenje (premeštanje unutar finala). Van finala drvo samo prikazuje i otvara. **Brisanja u app nema** (briše se u Exploreru). **Sačuvaj pripremu** traži projekat (fascikla u finalima: izbor ili „Nov projekat…“) i čuva u njega; „Sačuvaj“ u otvorenu pripremu je menja tamo gde je.
- **Uvezi** (i prevlačenje fajla u app) stavlja sliku samo na radni sto; u biblioteku ulazi tek kad se sačuva priprema.
- Traka iznad platna je ista u svim delovima: levo ime pripreme ili slike (prazno kad je nema), desno mera (Printer: list i slika; Prelom: format i napust; Šolja: 210 × 100 mm).
- Interfejs se ne obeležava mišem ni sa Ctrl+A (UI27); obeležava se samo tekst u poljima, dnevniku i porukama.
- **Ctrl + točkić** iznad Biblioteke menja veličinu sličica (24–160 px, pamti se); od 70 px ime ide ispod sličice.

## Tipični zadaci (za korisnički pregled, R20)
Stvarni poslovi u radionici, od početka do štampe ili PDF-a:
1. **Ramić:** uvezi fotografiju sa telefona (HEIC), izaberi ram, namesti kadar mišem, crno-belo, odštampaj 2 komada.
2. **Ramić, porudžbina:** 4 različite slike u isti ram, svaka po 1 — sve na jednom tabaku, jedno slanje na štampu.
3. **Printer:** jedna slika preko celog A4 bez ivica, 3 kopije.
4. **Printer:** 6 različitih slika 10×15 na A4, pa ponovi štampu sutra iz biblioteke.
5. **Prelom:** vizitka obostrano (lice sa logom i tekstom, poleđina sa kontaktom), 100 komada na A4, PDF za štampariju.
6. **Prelom:** letak A5 sa fotografijom preko napusta, popravi boju fotografije, odštampaj 10.
7. **Šolja:** serija 20 šolja sa brojevima 037–056, na svakoj petoj drugi crtež; štampa cele serije.
8. **Šolja:** šolja sa imenom za poklon, provera u 3D, štampa jednog lista.
9. **Bilo koji deo:** otvori pripremu od juče iz biblioteke, promeni jednu stvar, sačuvaj pod novim imenom i odštampaj.
10. **Bilo koji deo:** pogrešno dodato u korpu — izbaci stavku, promeni redosled, odštampaj samo deo korpe.
11. **Podešavanja:** kalibracija štampača (kontrolni list, upis mere) i promena teme.

## Namerno ne radi
- Nema `alert/confirm/prompt` ni sistemskih oblačića; sve u dizajnu app.
- Ne menja Mirkova podešavanja radi probe (probe sa `probno=1`).
- Štampa samo na Windows-u.

## Nije urađeno / nije provereno
- Štampa korpe (Ramić, Printer, Prelom, Šolja) i kalibracija Šolje na Windows-u.
- Prelom na Windows-u: štampa lica i poleđine, A3 iz drajvera, Windows fontovi u PDF-u.
- Printer na Windows-u: štampa, položen list, bez ivica (traženje A4 bez ivica u Epsonovom drajveru).
- Pristup spolja preko Cloudflare Tunnel-a + Access — dogovoren pravac, nije počet.
