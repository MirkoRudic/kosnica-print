# Košnica Print: stanje (30.12.2026, 1.41.1)

Starije verzije i detalji: `STATUS_HISTORY.md`. Ne čita se na početku, samo se pretraži kad treba. Novi unos ide u „Poslednje“; kad ih je više od pet, najstariji se seli na vrh istorije.

## Gde smo
- 1.41.0 je u `main`; 1.41.1 je na grani `popravke-qa` i čeka Mirkovo odobrenje. Računar u radionici: `desktop-fk7e7jt`, `C:\Users\zzroz\Desktop\VAJB\kosnica-print`, port 8733, ažuriranje iz Podešavanja → Verzija.
- Delovi app: Printer, Šolja, Magnet, Ramić i Prelom. Ramovi (3D model) ne pripadaju ovde nego u `vajb-osnova/RULES_3D_PRINTING.md`.

## Poslednje
- 1.41.1 (30.12): popravke iz QA 05.12. i 08.12: čuvanje bez gubitka pripreme, ram koji ne staje na list, poruke o greškama, uzak prozor, drugi start, zaštita od tuđih stranica. Fokus prozora i restart posle ažuriranja nisu probani na pravom računaru.
- 1.41.0 (18.12): Šolja, komada na tabaku i marke važe za ceo deo i za korpu.
- 1.40.4 (17.12): UI33–UI37 (`pill.js`, `hold.js`, sloj `--uzdignuto`). Windows nije proveren.
- 1.40.2 (16.12): Ctrl+S pita kad ime deli drugi tab. Zašto su tabovi dobili isto ime nije nađeno.
- 1.40.0 (16.12): Sačuvaj kao… i Dupliraj u svim delovima.

## Odluke
- Odvojena od Košnice 3D: svoj folder, port i dnevnik. DTF, UV i nalepnice ne idu ovde.
- Spolja samo preko Cloudflare Tunnel-a sa Access-om; Workers i Pages ne dolaze u obzir (PIL, pymupdf, win32print).
- Biblioteka: disk se menja samo u finalima, omiljene su iznad crte.

## Otvoreno
- Sadržaj dela Magnet nije definisan.
- Boje na šolji (L8050): čeka se ICC profil sublimacionog mastila; do tada važi korekcija sive (1.34.0).
- Mera šolje je privremeno Ø 8,2 × 9,6 cm (`solja.SOLJA`), Mirko meri u radionici.
- Tunnel, pre otvaranja spolja: Ugasi samo sa 127.0.0.1, sakriti „Izaberi fasciklu…“.

## Nije provereno na Windows-u
- Instalacija `Install Kosnica Print.vbs` (1.35.2).
- Prelom: štampa lica pa poleđine, A3 iz drajvera, Windows fontovi u PDF-u.
- Printer: više slika, A4 bez ivica, mera posle kalibracije; kopije iz DEVMODE (`kopije_drajver` u dnevniku).
- Ostale stare stavke: „Nije provereno“ u `STATUS_HISTORY.md`.
