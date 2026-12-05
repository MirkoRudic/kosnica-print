# Košnica Print — specifikacija

Šta app radi iz ugla korisnika. Svaka izmena ponašanja prvo se upiše ovde, pa u kod.
Oblik: **kad uradim X → desi se Y**. Tehnika i zamke su u `AGENTS.md`, gde smo stali u `STATUS.md`.

## Svrha
Priprema fotografija za ramiće i magnete i štampa na Epson L18050 u radionici Ožiljak. Obrada i izvoz rade u Python procesu, pa se između slike i štampača ništa ne skalira — mere na papiru su tačne.
Ranije „Foto Ramići“. Radi potpuno odvojeno od Košnice 3D.

## 1. Pokretanje
- Prečica „Košnica Print“ na Desktopu → app u sopstvenom prozoru (WebView2; bez njega Edge bez adresne trake), ikonica pored sata. Bez crnog prozora.
- Drugi klik → otvori se postojeći prozor, ne druga app.
- Ugasi (dole levo, pored Podešavanja) → gasi server. X na prozoru → isto (P4). Prozor je sopstveni prozor app (WebView2); bez WebView2 Edge bez adresne trake, kao ranije.

## 2. Slike
- Uvezi ili prevuci sliku (JPEG, PNG, HEIC, TIFF, WebP, BMP, PDF — prva strana 400 dpi, najviše 7000 px po dužoj strani) → slika postaje tekuća i ide na vrh liste. Beli rub PDF skena se skida uvek; kod slika uz Podešavanja → Biblioteka → „Skini beli rub i kod skeniranih slika“.
- Red slika (Nedavno) i podešavanja svake slike ostaju posle gašenja, restarta i ažuriranja; radne kopije koje nisu u redu brišu se pri startu.
- App **nikad ne kadrira umesto mene**: slika se postavi od ivice do ivice; kadriranje mišem kao u Canvi.
- Rotacija i ogledalo vide se odmah i u pregledu i u izvozu.
- Kartice: **Boja** (auto nivoi, preseti sa klizačem jačine 0–100; sličice preseta na izabranoj slici; pregled preseta i otisak izgledaju isto i kod Rastera i Plakata; jasnoća (podrazumevano 30) se primenjuje uvek — do 1.5.0 baš 30 nije imala dejstvo, pa ranije sačuvane pripreme sada izlaze malo kontrastnije), **Preklop** (puna boja ili zamućena kopija, paleta + pipeta), **Tabak**.
- Zatamnjenje pokazuje deo slike koji ispada iz prozora rama (bez natpisa „odsečeno“).

## 3. Tabak i štampa
- Tabak: raspored na A4 po profilu rama, crtice za rez, broj kopija; Margina i Razmak vidljivi; margina (ili lenjir) pri kojoj ne staje nijedan magnet se ne upisuje — poruka, polje vraća staru vrednost.
- Štampaj (uvek dole desno) → dijalog pre štampe: obim (podrazumevano **tekuća slika**), štampač, papir (tri imena; ceo spisak drajvera samo uz `svi_papiri`), kopije, pregled sa pravom slikom.
- Posle štampe → zasebna poruka o uspehu (nije isti prozor kao potvrda).
- Kalibracija se primenjuje pri izradi tabaka, nikad u dijalogu štampe. Kontrolni list se štampa sa trenutnim faktorom, pa se upisana mera računa od faktora kojim je list odštampan (ponovna provera samo dotera; isti upis dvaput daje isti faktor); mera dalja od ±10 % od 150 mm i ukupni faktor van 85–115 % se odbijaju sa porukom.
- Raspored bira orijentaciju sa već oduzetim mestom za lenjir. Ram koji sa napustom ne staje na list se ne prihvata — ni pri čuvanju, izboru ili brisanju rama, ni posle kalibracije; poruka kaže koji ram i koja margina. Ako ipak ne staje nijedan (profil starije verzije), Štampaj pokazuje 0 otisaka i 0 listova, a PDF kaže zašto nije napravljen. Podešavanje štampača važi samo za ovu app, nikad za sistem.
- PDF tabaka ide u `izlaz/` (`magneti_YYYYMMDD_HHMMSS.pdf`).

## 4. Biblioteka i podešavanja
- Sačuvana priprema = obična fascikla (`priprema.json` + izvor + pregled), vidljiva i bez app; drvo fascikli levo. U fascikli pripreme drvo nudi samo izvor (pregled.jpg je sličica); otvara se pod imenom pripreme.
- Podešavanja (zupčanik): Izgled (tema svetla/tamna/sepija), Ramovi (i „Izmeri iz STL-a“), Štampač (i „Prikaži sve tipove papira“), Kalibracija (kontrolni list → šubler → upis mere; „Lenjir i na listovima sa slikama“), Biblioteka (fascikla, beli rub), Dnevnik, Verzija i ažuriranje.
- Uzak prozor (< 860 px): kolone jedna ispod druge, editor gore, bez bočnog skrola.

## Namerno ne radi
- Nema `alert/confirm/prompt` ni sistemskih oblačića; sve u dizajnu app.
- Ne menja Mirkova podešavanja radi probe (probe sa `probno=1`).
- Štampa samo na Windows-u.

## Nije urađeno / nije provereno
- Zaglavlje sa vrstama štampe (Ramić / Magneti / Šolja) — simulacija čeka potvrdu.
- Pristup spolja preko Cloudflare Tunnel-a + Access — dogovoren pravac, nije počet.
