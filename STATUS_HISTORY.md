# STATUS_HISTORY: starije stanje, premešteno iz STATUS.md 25.12.2026

Ne čita se na početku rada. Pretraži (`grep`) po verziji, datumu ili reči kad treba detalj. Tekst ispod je ceo raniji `STATUS.md`, bez izmena.

# Košnica Print — stanje (07.12.2026)

Verzija **1.41.0** (grana `ui33-37`, nije spojena). Računar u radionici `desktop-fk7e7jt`, `C:\Users\zzroz\Desktop\VAJB\kosnica-print`, port 8733, git klon ovog repoa, ažuriranje iz Podešavanja → Verzija.
Nastavak u novom četu: pročitaj `AGENTS.md`, `SPECIFICATION.md`, ovaj fajl; pravila `vajb-osnova/RULES.md`. Ramovi (3D model) ne pripadaju ovde — `vajb-osnova/RULES_3D_PRINTING.md`.

## Poslednje urađeno
- 18.12 (1.41.0): Šolja — komada na tabaku i marke važe za ceo deo, i za korpu (14 šolja po 3 = 5 tabaka).
- 17.12 (1.40.4): RULES_UI UI33–UI37 — pill.js (delovi app u zaglavlju), hold.js (brisanje dnevnika), sloj `--uzdignuto` za dijaloge, menije i poruke u sve tri teme, krive `ease-out`, bez pokreta uz smanjeno kretanje. Moduli se ulepljuju kroz `sastavi.py`. Testovi prolaze, proba u Chrome-u (Linux); Windows nije proveren.
- 16.12 (1.40.3): klik van strane u editoru skida izbor.
- 16.12 (1.40.2): korpa se pomera do dodate stavke; u radionici su 4 taba Šolje nosila isto ime („Šolja v1 - Branko“, sadržaj Dženi/Mersida/David) i Ctrl+S ih je prepisivao preko v1 (dnevnik 15:56–16:06). Kako su tabovi dobili isto ime nije nađeno (ponovljeni koraci iz dnevnika rade ispravno); zaštita: Ctrl+S pita kad ime deli drugi tab, duplikati pri startu gube ime.
- 16.12 (1.40.1): drvo ostaje otvoreno posle svake akcije (bilo je kolapsiranje posle Dupliraj).
- 16.12 (1.40.0): Sačuvaj kao… u svim delovima (dugme, meni, Ctrl+Shift+S); Dupliraj na desni klik u finalima.
- 15.12 (1.39.0): „Podesi drajver za ovaj papir…“ u Pre štampe (pamti Epsonov prozor po štampaču i papiru) — NIJE probano na Windowsu; Printer — marke za sečenje kod više slika.
- 15.12 (1.38.0): Ramić — prekidač za marke za sečenje; korpa — broj komada klikom na „× n“. Ram Barokni na radionici: rez 74,7 × 53,3 (rupa 76,11 × 54,65).
- 15.12 (1.37.5): Pre štampe u Ramiću pokazuje ceo tabak.
- 15.12 (1.37.4): štampa Ramića beleži vreme u dnevnik (kao Prelom). Izmereno na radionici: Ramić probni 0,7 s, Prelom probni 0,4 s, Prelom tabak 0,8 s.
- 15.12 (1.37.3): probni otisak sa sivim linijama za sečenje kao na šolji.
- 15.12 (1.37.2): probni otisak Ramića bez napusta (ivica = rez).
- 15.12 (1.37.1): Ramić — ručke na uglovima slike za veličinu.
- 15.12 (1.37.0): Omiljeno na vrhu biblioteke — zvezdica na slici kopira je tamo (My Drive\Košnica Omiljeno), fascikle i grupisanje unutra.
- 15.12 (1.36.3): omiljene u biblioteci iste za sve delove (prepisane iz Šolje).
- 15.12 (1.36.2): srednje dugme vuče pogled u editoru.
- 15.12 (1.36.1): vodilje važe za ceo deo, ne za tab.
- 15.12 (1.36.0): zelene vodilje iz lenjira u editoru (više njih, brišu se vraćanjem na lenjir).
- 15.12 (1.35.4): ručke elementa van strane mogu da se uhvate.
- 15.12 (1.35.3): drvo biblioteke se više ne crta dvaput posle uvoza fascikle.
- 14.12 (1.35.2): Instalacija git kopije po P14: `Install Kosnica Print.vbs` + `install.pyw` (modul `moduli/install/`); `PripremaMagneta.vbs` bez `.venv` pokreće nju; `pokreni.bat` ostaje samo za gledanje grešaka. Nije pokretano na Windows-u (ne znam da li radi dok Mirko ne proba).
- 14.12 (1.35.1): Ctrl+S čuva sačuvanu pripremu bez pitanja, Sačuvaj kao…, Dupliraj pripremu (tab), lepljenje u drugu pripremu na isto mesto.
- 14.12 (1.35.0): editor — razmaci u mm do suseda/linije reza dok se element vuče, lepljenje na jednak razmak (kao Canva).
- 14.12 (1.34.0): korekcija sive za sublimaciju na L8050 (Test 3: predložena kriva dala neutralnu sivu na šolji) — samo sive i skoro sive, zasićene boje ne; Podešavanja → Šolja → „Korekcija sive za sublimaciju“ (uključeno).
- 14.12 (1.33.4): Epsonov prozor za šolju se otvara sa već zapamćenim podešavanjima (ne sa Letter/Plain); pored „zapamćeno“ piše A4 ili upozorenje.
- 14.12 (1.33.3): Epsonov prozor za preset šolje se drži iznad svih prozora (ostajao je skriven iza app, pa je posle 10 min stigla poruka sa komandom); posle 5 min ljudska poruka. Test boja na šolji: svetle sive žuto-maslinaste, tamne smeđe, crvene narandžaste — drajver (Epson Matte) pretvara boje za Epson mastilo; čeka se ICC profil sublimacionog mastila.
- 14.12 (1.33.2): izbačen opis ispod podešavanja štampača Šolje (UI9).
- 14.12 (1.33.1): preimenovanje pripreme u biblioteci menja ime i u otvorenom tabu.
- 14.12 (1.33.0): unutrašnje marke na tabaku — kratko L (1,5 mm) na svakom uglu komada prema razmaku; uključeno uz marke, isključuje se u Tabak („Uglovi i između komada“); nema ih kod zajedničkog reza.
- 14.12 (1.32.3): štampa Preloma brža — slike se umanjuju jednom (keš) i neprovidne idu u PDF kao JPEG (poleđina sa Kraft pozadinom preko celog lista: 4,3 s pripreme kod Mirka); bez poruke „deo slike pada u rub“ posle štampe Preloma.
- 14.12 (1.32.2): font u štampi kao u editoru — tekst sa fontom iz stila (ceo tekst Special Elite, osnovni IBM Plex Sans) izlazio je osnovnim fontom jer Fabric još nije izmerio slova pa red nije imao delove.
- 14.12 (1.32.1): nova slika za poleđinu (3 koraka za zadnji ulaz L18050, označena ivica prema „Poleđina izlazi naopako“); dnevnik štampe Preloma i probnog otiska beleži sekunde pripreme i slanja — Mirko javlja da je štampa spora, čeka se merenje.
- 14.12 (1.32.0): tabovi u svim delovima (Ramić, Printer, Prelom, Šolja), najviše 8 po delu; Nova = novi tab, otvaranje iz biblioteke ide u novi tab (ili u tab gde je već otvoreno); čuvaju se u `podaci/tabovi.json`.
- 14.12 (1.31.6): iznad platna Preloma/Šolje uvek piše šta je otvoreno: ime pripreme (• = nesačuvane izmene), „Iz korpe: …“ ili „Nova priprema · nije sačuvana“. Tabovi za više otvorenih pripremi — predlog, čeka Mirka.
- 11.12 (1.31.5): Epsonov prozor za preset šolje se otvara u zasebnom procesu — iz Flask niti sa prozorom app kao vlasnikom zamrznuo je app na računaru u radionici.
- 11.12 (1.31.4): u prozoru Pre štampe (Šolja) dugme „Podesi drajver šolje…“ kad drajver nije zapamćen.
- 11.12 (1.31.3): Štampaj radi i dok je otvorena stavka iz korpe; traka „Menjaš stavku“ prati novu stavku posle Dodaj u korpu.
- 11.12 (1.31.2): „Dodaj u korpu“ radi i dok je otvorena stavka iz korpe (izmena ide kao nova stavka, stara ostaje); ime stavke dobija tekst po kome se razlikuje od prethodne iste pripreme („Šolja · 17“).
- 11.12 (1.31.1): stavka korpe koja je otvorena u editoru može da se izbaci (i „Isprazni“ radi tada); editor ostaje prazan.
- 11.12 (1.31.0): desni klik na stavku korpe Šolje/Preloma → „Sačuvaj u biblioteku…“ (projekat i naziv), tekući dizajn se ne dira.
- 10.12 (1.30.9): Podešavanja se pri otvaranju čitaju sa servera. Na računaru u radionici uključeno „Poleđina izlazi naopako“ (L18050, flajer LimuNada izašao naopako).
- 10.12 (1.30.8): red trake za tekst uvek zauzima mesto (prazan kad nije izabran tekst), pa se platno više ne pomera.
- 10.12 (1.30.7): pipeta bez EyeDropper-a (u WebView2 nije radila): krstić, klik na platno, bojicu ili sliku u app; Esc ili ponovni klik odustaje.
- 10.12 (1.30.6): pored bojica pipeta (uzima boju sa ekrana kroz EyeDropper, inače klikom na platno; Esc prekida) i paleta (Windows izbor boje). Pipeta u Windowsovom izboru boje ne radi u WebView2.
- 10.12 (1.30.5): birač druge boje (pipeta) stoji pored bojica, ne kao sićušna bojica u mreži; prozorčić boje teksta ima stalnu širinu (bojice su bile 10 px).
- 10.12 (1.30.4): posle probnog lista za okretanje pitanje sa dve slike; „naopako“ samo podesi 180°. Na L18050 (zadnji ulaz) Mirkov probni list je ispao naopako → treba 180°.
- 10.12 (1.30.3): probni otisak Preloma sa poleđinom (pregled obe strane, štampa lice → okretanje → poleđina).
- 10.12 (1.30.2): Tabak prikazuje lice i poleđinu iz PDF-a (ne zavisi od otvorene strane; `<img>` nosi `modul=`); poleđina položenog tabaka sada po dužoj ivici; prozor sa slikom okretanja, probni list za okretanje, „poleđina naopako 180°“; zum se ne menja kad se pojavi traka za tekst. Nije probano na štampaču.
- 10.12 (1.30.1): Prelom → Tabak: prikaz Lice / Poleđina (poleđina iz `/api/prelom/pregled?strana=ledja`).
- 10.12 (1.30.0): Biblioteka — Osveži (ikonica pored +, F5, i sama pri povratku u prozor), otvorene fascikle ostaju otvorene.
- 10.12 (1.29.0): traka za tekst iznad platna (Prelom i Šolja): font, veličina, boja, B I U S, poravnanja, prored, razmak slova, prečice; podvučeno/precrtano u PDF-u. Pravilo UI32 u vajb-osnova.
- 10.12 (1.28.1): pozadina/patern iz Brendova se prepoznaje po delu imena fascikle („2 - Paterni“, „1 - CIM Pozadine“). Provereno na računaru u radionici (1.28.0): My Drive nađen (`G:\My Drive`), Brendovi = `G:\My Drive\0 - BRAND`, Desktop se čita, H.264 u pregledaču postoji. Fascikle paterna su još prazne.
- 10.12 (1.28.0): Prelom → Tabak → „Uklopi u list“: srazmerno umanjenje komada na tabaku (A6 na A4 → 4 na 84,6 %), poruka da se proveri dizajn, „Vrati 100 %“.
- 10.12 (1.27.0): Prelom — napust prešao u karticu Tabak; „Zajednički rez“ (komadi dele liniju reza, napust samo oko bloka; PDF seče unutrašnji napust). A6 na A4 i dalje staje 2 sa bilo kojim napustom (2 × 105 = 210 je cela širina A4); 4 samo sa napustom 0.
- 10.12 (1.26.1): okvir izabranog elementa vidi se i van strane; boje linija bez ponavljanja (rez crvena, sredina/magnet cijan, izbor ljubičasta).
- 10.12 (1.26.0): Brendovi na vrhu Biblioteke (zajednička fascikla, Podešavanja → Biblioteka; Ožiljak sa pozadinama i paternima po brend buku iz simulacije Preloma; u editoru pozadina pokriva stranu, patern se popločava u pravoj veličini); drvo: Ovaj računar / Desktop / My Drive sa providnom zvezdicom, omiljena se ispod crte ne ponavlja, prazna fascikla ima strelicu nadole. Nije probano na Windows-u: My Drive (traži `X:\My Drive`), prvo pravljenje fascikle u Documents.
- 10.12 (1.25.3): makaze u Prelomu i Šolji stoje na liniji reza (crtaju se u sloju lenjira, i kad je linija na ivici platna).
- 10.12 (1.25.2): Prelom i Šolja — 4 mm papira oko strane na ekranu (linija reza više nije na ivici).
- 10.12 (1.25.1): linije — napust šrafiran (Prelom, Ramić), makaze na liniji reza (Prelom, Šolja, Ramić), Printer „Mesta za slike“ radi i za jednu sliku, prazno mesto bez sive, jače margine lista.
- 10.12 (1.25.0): Biblioteka po Mirkovoj odluci: omiljene iznad crte (+ dodaje, ne kopira), ispod crte Desktop (i prečice) i ceo računar; disk se menja samo u finalima (Nova fascikla, Preimenuj, prevlačenje), brisanja nema; Sačuvaj traži projekat. Printer: Nova i Zatvori sliku ostavljaju prazan sto (i posle restarta). Na Windows-u nije probano: prečice .lnk i oznake diskova.
- 10.12 (1.24.2): Obriši u Biblioteci (desni klik, potvrda, u Korpu za otpatke; novi paket Send2Trash — ažuriranje ga instalira). Na Windows-u nije probano.
- 10.12 (1.24.1): prevlačenje u Biblioteci — fascikla, priprema ili slika se premešta na disku u drugu fasciklu.
- 10.12 (1.24.0): Biblioteka — zvezdica za omiljene fascikle (ispod finala, po delu app), „Nova fascikla“ na desni klik (pravi se na disku), priprema premeštena u podfasciklu se i dalje menja sa „Sačuvaj“; Tabak — polja Margina/Razmak više ne guraju dugmad van panela (od 1.22.2).
- 10.12 (1.25.1): prazan radni sto → sličice preseta i popune na ugrađenom uzorku (pas u šumi); ranije su uzimale poslednju sliku iz pamćenja.
- 10.12 (1.23.5): Ramić — linije se pale/gase i na praznom ramu, dodata linija Napust; prelaz Prelom ↔ Šolja prazni platno i ne snima dok se drugi dokument ne učita (zakasnelo snimanje nije moglo više da upiše dizajn jednog dela u drugi).
- 09.12 (1.23.4): oblačići uvek ceo u prozoru (ranije ih je sekao okvir 3D šolje i ivica prozora).
- 09.12 (1.23.3): probni otisak bez ispisa broja komada, Prelom/Šolja bez napusta, veće od A4 samo „Odštampaj umanjeno na A4“; tekst u dijalozima i menijima se više ne obeležava (UI27, dijalozi nisu nasleđivali od body); kocka pogleda se vuče mišem.
- 09.12 (1.23.2): probni otisak uvek 1 : 1 (veće od lista se više ne umanjuje, ivice ostaju van).
- 09.12 (1.23.1): probni otisak šolje: 3 na list, do ivica, kao tabak Šolje.
- 09.12 (1.23.0): probni otisak na običnom papiru (L18050) u svim delovima, sa „Popuni ceo list“; Napravi duplikat (Ramić/Printer); polja za broj bez bele ivice i sa padajućim spiskom celih brojeva. Na Windows-u nije probano: sama štampa probnog otiska.
- 09.12 (1.22.4): traka u svim delovima: levo Nova · Sačuvaj · Poništi · Ponovi, crta, pa alati; Nova i Nalepi sliku (Ctrl+V) u Ramiću i Printeru; desni klik počinje sa Nova i Sačuvaj; „Zatvori sliku“ ne otvara sledeću zapamćenu sliku.
- 09.12 (1.22.3): ikonica Sačuvaj u traci i Ctrl+S u svim delovima; korpa bez ukupnog broja komada, kanta bleda dok miš nije na njoj, pitanje pre pražnjenja.
- 09.12 (1.22.2): sva polja za broj „− broj +“ sa Tabler ikonicama (Mirko izabrao predlog A); − i + kod komada i „Dodaj font“ više nisu znakovi nego ikonice (UI7).
- 09.12 (1.22.1): uvećana 3D šolja u plutajućem prozoru (30 mm od ivica) sa kockom pogleda kao u slajseru; dugmad Spreda/Sleva/Zdesna izbačena; dugmad na papiru čitljiva; Poravnaj na stranu sa Tabler ikonicama (bile su Unicode strelice, protiv UI7); bez objašnjenja ispod sigurne zone (UI9); korpa niža.
- 09.12 (1.22.0): video šolje sa zamućenjem pokreta (WebCodecs + mp4-muxer, ~4,5 MB za 10 s), ikonica za preuzimanje, „Sačuvaj kao“ sa imenom pripreme. Na Windows-u nije probano: tkinter prozor za čuvanje i H.264 u WebView2.
- 09.12 (1.21.0): Biblioteka: na vrhu fascikla sa finalima dela (njegova biblioteka), crta, pa Desktop kao Explorer; korpa viša, + i kanta u donjem desnom uglu okvira. Video šolje 10 s, mirniji; milimetarski papir iza 3D šolje i u videu; potpis „PROIZVEDENO U RADIONICI OŽILJAK“ dole desno po brend buku.
- 09.12 (1.20.1): video šolje u tri ose (kamera se penje i spušta, blag nagib, senka na podlozi).
- 09.12 (1.20.0): leva kolona bez Nedavno (Biblioteka gore do korpe, korpa na dnu; klik ili prevlačenje iz Biblioteke ide pravo na radni sto; Uvezi samo na radni sto), Biblioteka kao Explorer sa zakucanom fasciklom **Finali** (putanja u Podešavanja → Biblioteka), sklanjanje i slika; video šolje za pregled (6 s, 1080², MP4). Na Windows-u nije probano: MP4 u WebView2 (ako ne može, pravi WebM).
- 09.12 (1.19.2): stavke korpe u Prelomu i Šolji nose ime pripreme (ne ime prve slike); Preimenuj na desni klik; dugme „Vrati pozadinu“ ostaje posle ponovnog učitavanja.
- 09.12 (1.19.1): isečena slika ostaje isečena posle „Automatski sredi“/boje/pozadine; Poništi više ne vraća staru boju na ekranu (PDF je uvek imao tekuću).
- 09.12 (1.19.0): Senka u kartici Element (Prelom i Šolja): boja, pomak, zamućenje, jačina; ista u PDF-u i štampi.
- 09.12 (1.18.0): kartica Boja → **Slika**, u njoj „Ukloni pozadinu“ (rembg, lokalno, besplatno; model ~170 MB se skida pri prvom kliku u `podaci/modeli`). Na Windows-u nije probano: pip instalacija rembg kroz ažuriranje i prvo preuzimanje modela.
- 09.12 (1.17.0): 3D šolja preko celog prozora (dugme gore desno ili dupli klik, točkić za zum, Esc vraća); oštrija tekstura.
- 09.12 (1.16.0): „Skloni iz biblioteke“ (desni klik na fasciklu u drvetu) — sklanja iz prikaza, na disku ostaje; vraćanje u Podešavanja → Biblioteka.
- 09.12 (1.15.1): Napred/Nazad preskaču elemente koji se ne preklapaju (ranije se činilo da ne rade).
- 09.12 (1.15.0): Iseci sliku u editoru (okvir, Enter/Esc, PDF iz originala); Poništi/Ponovi na početku trake u svim delovima.
- 09.12 (1.14.3): tekst u koji se kucalo više ne ostaje zaključan (ne može da se pomeri) posle ponovnog otvaranja.
- 09.12 (1.14.2): kursor više ne nestaje dok se kuca tekst (svoj I-kursor umesto Windowsovog).
- 09.12 (1.14.1): poravnanje sa drugim elementima pri vučenju (ivice i sredine), kao u Canvi.
- 09.12 (1.14.0): rotacija sa stepenima i magnetom 0/±90/180; više stilova u jednom tekstu (font, veličina, B, I, boja na obeleženi deo), Obostrano; bez natpisa „bez ćirilice“.
- 09.12 (1.13.0): ploča dole na radnoj površini u svim delovima (Linije ▾, glavna linija, Mreža; zum kao PDFactory), magnet na mrežu u editoru, sigurna zona Šolje u kartici Strana (10 mm), izbor fonta sa slovima samog fonta i pretragom, Caveat u Ožiljak fontovima.
- 09.12 (1.12.0): magnet na sredinu sa tankom roze crtom pri vučenju, u svim delovima.
- 09.12 (1.11.0): desni klik svuda (kao Canva): editor (kopiraj/nalepi/dupliraj/obriši, redosled, okreni, sredina, zaključaj, uredi tekst, slika: popuni/uklopi/boja), Ramić/Printer platno, Nedavno, korpa; prečice Ctrl+C/X/V/A/L, Ctrl+[ ]. appwindow.js 1.1.
- 08.12 (1.10.0): svih 12 predloga iz korisničkog pregleda (Mirko „sve može“): pitanje pre zamene nesačuvanog, Nova u editoru, Sačuvaj menja otvorenu + Sačuvaj kao novu, Printer čuva ceo list, slika na mesto prevlačenjem, Pre štampe uvek „Ova priprema“ sa dopunom, Podešavanja bez dugmeta Sačuvaj, izbor rama u Tabaku, format u svojoj orijentaciji, komada u pripremi, zamena slike prevlačenjem, kontrolni list Šolje. Testovi 70/70, QA i nove.py u pregledaču bez grešaka; štampa (kontrolni list Šolje) na Windows-u nije probana.
- 08.12 (1.9.1): prvi korisnički pregled smislenosti (R20, `QUALITY_USABILITY.md`): ispravljene sitnice (poruka posle PDF-a, kalibracija ne zatvara Podešavanja, tekst odmah za kucanje, oznaka formata, redni broj u korpi, isti nazivi Odustani/Tabaka/kom, 3D Sleva/Zdesna, bez duplikata u Nedavno, lenjir prati temu, niži 3D). 12 predloga toka rada čeka Mirka (spisak u `QUALITY_USABILITY.md`).
- 07.12 (1.9.0): **korpa u svim delovima** (leva kolona, umesto „Sve iz reda“; simulacija https://claude.ai/artifact/EqzuEem7Fu7QQcmV3dTvka), brojač teksta za serije šolja, komada uz Štampaj svuda, PDF samo u prozoru Pre štampe, nova slika netaknuta svuda, jedna paleta, kalibracija Šolje, zum pogleda i Poništi/Ponovi u Ramiću i Printeru, točkić za veličinu, ogledalo u editoru, sive kartice Boja/Element bez izbora. QA u pregledaču (sva 4 dela, korpa, PDF, teme, uzak prozor): bez grešaka; testovi 69/69. Štampa korpe na Windows-u nije probana.
- 07.12 (1.8.5): kartica Boja i u Prelomu i Šolji (ista sekcija kao Ramić, obrada u Pythonu `_obojena`; filteri iz pregledača izbačeni); Ramić bez klizača „Veličina u prozoru“ (točkić); Printer „Orijentacija lista“.
- 07.12 (1.8.4): Element bez polja za položaj (mišem); kartica „List“ u Printeru je sada „Tabak“, kao svuda.
- 07.12 (1.8.3): Strana u Prelomu i Šolji ima „bez boje“ za pozadinu (vraća čist papir). Simulacija korpe i serije za Šolju: https://claude.ai/artifact/EqzuEem7Fu7QQcmV3dTvka — čeka potvrdu.
- 07.12 (1.8.2): usaglašen interfejs svih delova (SPEC „Isto u svim delovima app“): nulti list umesto „Prevuci sliku ovde“, traka alata iznad platna svuda, lenjiri i u Prelomu/Šolji, isti prozor „Pre štampe“ za Prelom i Šolju, sačuvana priprema Ramića/Printera kao stavka sa sličicom, Sačuvaj/Štampaj sivi bez sadržaja. Popravljeno: klik na sliku u Nedavno u Šolji (1.8.1 pucalo), tekst Ramića u traci Preloma, 3D šolja se nije osvežavala. QA u pregledaču (svi delovi, čuvanje/otvaranje, prozor pre štampe, teme, uzak prozor, Ctrl+A): bez grešaka; testovi 69/69.
- 07.12 (1.8.1): **Šolja u editoru Preloma** (isti alati, kartice, desna kolona; 3D šolja iznad „Sačuvaj pripremu“; šolje iz 1.7.0 se prevode); „Sačuvaj pripremu“ isto u svim delovima, PDF Preloma u kartici Tabak; traka iznad platna ista svuda (bez „—“); UI27 — interfejs se ne obeležava (novo pravilo, `base.css` 1.6). Proveren na Linux-u (testovi, pregledač); štampa na L8050 i dalje nije probana.
- 07.12 (1.8.0): modul **Prelom** po simulaciji https://claude.ai/artifact/R3GnRBifTo8HnpBkKQZ7af (SPEC §7), tab između Printera i Šolje: Fabric.js 5.3.0 (`static/fabric.min.js`) crta, `prelom.py` pravi PDF (reportlab, ugrađeni fontovi, slike iz originala) i štampu (isti PDF kroz pymupdf, 300 dpi); lice/poleđina, napust, sigurna zona, tabak A4/A3/SRA3 sa markama, fontovi Ožiljka u `fontovi/`, dodavanje TTF-a, biblioteka preloma. Proveren na Linux-u (testovi, pregledač, PDF upoređen sa platnom); štampa na Windows-u nije probana. Iz simulacije nije preneto: režim „Deo tabaka“, biblioteka Klijenti/Pozadine/Paterni, panel slojeva i meni na desni klik.
- 07.12 (1.7.0): modul **Šolja** po simulaciji https://claude.ai/artifact/PxzrUnG9XjVFLasbzbXW1F (SPEC §6): editor 210 × 100 mm, 3D šolja, Tabak 1–3, štampa samo na L8050 sa zapamćenim drajverom, biblioteka šolja; Ramić/Printer ne štampaju na L8050. Ctrl + točkić za veličinu sličica u Nedavno i Biblioteci. Proveren na Linux-u (testovi, pregledač); štampa na L8050 nije probana.
- 07.12 (1.6.9): redosled Printer · Šolja · Magnet · Ramić; Podešavanja sa tabovima delova app (posebno po modulu, zajedničko svuda), beli rub prebačen u Ramić → Slike, Dnevnik izlistan u Podešavanjima (bez posebnog prozora). Na laptopu instalirano 07.12 (Python 3.14, `D:\VAJB\kosnica-print`).
- 07.12 (1.6.8): bez broja pored „Nedavno“ (novo pravilo UI26).
- 07.12 (1.6.7): Printer šalje svaki list jednom, kopije pravi drajver (DEVMODE Copies + Collate; ako ne prihvati, strane se ponove); u dnevniku `sekundi_ukupno`, `sekundi_slanje`, `kopije_drajver`.
- 07.12 (1.6.6): Ramić i Printer imaju odvojen Nedavno i biblioteku (`biblioteka_printer`, podrazumevano Documents\Košnica Printer).
- 07.12 (1.6.5): Printer ima svoj papir, podrazumevano običan (šifra 1), odvojen od Ramićevog.
- 07.12 (1.6.4): upozorenje o rubu štampača ide u prozor pre štampe (samo za marginu 0 kad drajver nema A4 bez ivica), ne u poruku posle slanja; kad nema A4 bez ivica, u dnevnik se upiše spisak formata iz drajvera.
- 07.12 (1.6.3): Printer ne seče sliku ni kad je uključeno „Skini beli rub“ (ni PDF rub) — `_mala(sid, cela=True)`, `/api/izvor?cela=1`.
- 07.12 (1.6.2): beli rub više ne seče bojanke ispod linije okvira (prag 50 % → 2 %); V5 za git klon — samoažuriranje na startu + dugme „Nova verzija X“ u zaglavlju (`update.py` 1.5, `version.js` 1.4).
- 07.12 (1.6.1): + u Biblioteci uvozi fasciklu (kopija slika u biblioteku).
- 07.12 (1.6.0): modul **Printer** (SPEC §5) po simulaciji https://claude.ai/artifact/DmowUZowRoYyuufUqk9dwU — jedna ili više slika na A4, margine po stranama, kopije pored Štampaj, PDF; zaglavlje Ramić · Printer · Magneti · Šolja, Podešavanja i Ugasi gore desno. `printer.py`, `tests/test_printer.py`. Proveren na Linux-u (testovi, pregledač); štampa na Windows-u nije probana.
- 01.12 (1.5.0, pun QA, `QUALITY_REPORT.md`): F9 localguard; kalibracija više ne vraća faktor na 100 % pri ponovnoj proveri; profili.json atomski + brava + rezerva; red slika preživljava restart; PDF najviše 7000 px (A1 je obarao app); beli rub skena; raspored sa lenjirom; jasnoća 30; Raster/Plakat isti u pregledu i otisku; biblioteka (putanje, pregled.jpg, duga imena); sličice preseta na izabranoj slici; uzak prozor; appwindow.js (desni klik); update.py 1.4; prvi testovi (`tests/`); PROCITAJ.md osvežen.
- 01.12 (1.4.2–1.4.3): update — ponovni pull kad ga prekine istovremena provera.
- 01.12 (1.4.1): favicon strane sa ikonicom app (P3).

- 01.12 (1.4.0): Podešavanja u dve kolone (UI12, settingsnav.js 1.0); version.js 1.3 sa svojim dugmetom (bilo sistemsko); appwindow 1.3 (ikonica u traci zadataka, restart posle ažuriranja ne zapinje).
- 30.11 (1.3.0): sopstveni prozor (WebView2, P3) umesto Edge --app; X gasi app (P4). `zahtevi.txt` → `requirements.txt` (update pokreće pip i instalira pywebview).
- 24.11: repo i ažuriranje iz app (V2/V3), Edge `--app` + ikonica pored sata (P3/P4), folder premešten u `Desktop\VAJB`.
- 19.11: Tabler ikonice, dnevnik `applog` po danu, oblačići `data-savet`, verzija i `/health`, ime Košnica Print, `sastavi.py`.

## Odluke
- Odvojena od Košnice 3D: svoj folder, port, dnevnik.
- Zaglavlje: tabovi Ramić / Magneti / Šolja; DTF, UV i nalepnice ne idu ovde.
- Spolja samo preko Cloudflare Tunnel-a sa Access-om; Workers/Pages ne dolaze u obzir (PIL, pymupdf, win32print).

## Otvoreno
- Sadržaj tabova Magneti i Šolja nije definisan.
- Tunnel: pre otvaranja spolja — Ugasi samo sa 127.0.0.1, sakriti „Izaberi fasciklu…“.
- Stari `podaci/dnevnik.log` može da se obriše.

## Otvoreno — Šolja
- Mera šolje privremeno Ø 8,2 × 9,6 cm (`solja.SOLJA`; Mirko meri u radionici).

## Nije provereno
- 1.8.0 Prelom na Windows-u: štampa lica pa poleđine (okretanje po dužoj ivici), A3 iz drajvera, Windows fontovi u PDF-u (TTC i OTF/CFF se ne vide).
- 1.7.0 Šolja na Windows-u: Epsonov prozor iz „Zapamti podešavanja drajvera…“, da li vraćen DEVMODE nosi ogledalo, štampa na L8050, fontovi.
- 1.6.7: da li Epson drajver prihvata kopije iz DEVMODE (dnevnik `kopije_drajver`), i koliko traje slanje.
- 1.6.0 Printer na Windows-u: štampa jedne slike (uspravno i položeno), više slika, A4 bez ivica u Epsonovom drajveru (`papir_bez_ivica` traži ime sa „bez ivica“/„borderless“), mera posle kalibracije.
- Na računaru u radionici: sopstveni prozor (1.3.0), pip pri promeni requirements, restart posle ažuriranja, Edge rezerva.
- 1.5.0 na Windows-u: štampa posle izmene rasporeda (lenjir), kalibracija novom formulom (sledeća provera kontrolnim listom treba da izađe 150,0 mm).
