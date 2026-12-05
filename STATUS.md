# Košnica Print — stanje (05.12.2026)

Verzija **1.5.2**. Računar u radionici `desktop-fk7e7jt`, `C:\Users\zzroz\Desktop\VAJB\kosnica-print`, port 8733, git klon ovog repoa, ažuriranje iz Podešavanja → Verzija.
Nastavak u novom četu: pročitaj `AGENTS.md`, `SPECIFICATION.md`, ovaj fajl; pravila `vajb-osnova/RULES.md`. Ramovi (3D model) ne pripadaju ovde — `vajb-osnova/RULES_3D_PRINTING.md`.

## Poslednje urađeno
- 05.12 (1.5.2, QA 05.12 krug 2): S1 — „ne staje nijedan magnet“ jedna provera (`_ne_staje` u `server.py`) za izbor, čuvanje i brisanje rama, `/api/podaci`, `/api/app`, kalibraciju i „Iskoristi list do kraja“; PDF kaže zašto nije napravljen, Štampaj pokazuje 0 kad ništa ne staje; tema se čuva i na profilu starije verzije bez mesta (P2-3). Test `test_ram_staje`.
- 05.12 (1.5.1, QA 05.12, grana `qa-2026-12-05`): uzak prozor skroluje do Štampaj (K1/PR1); margina pri kojoj ništa ne staje se odbija sa porukom (K3); `provera.py` više ne menja tabak ni izabrani ram (L2); `priprema.json` atomski sa `.rezerva`, stari izvor ostaje dok novi nije upisan (PR2/L9); greške ruta u dnevnik sa tracebackom, korisniku kratka poruka (PR3); appwindow 1.4 + `allow_foreground` pri drugom startu (PR4); restart posle ažuriranja čeka slobodan port pa gasi stari pid (PR5). Novi testovi: `test_uzak`, `test_tabak_ivica`, `test_provera`, `test_biblioteka`, `test_greske`, `test_pokretanje`.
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
- QA 05.12 krug 2, P2 iz svežeg prolaza: `/api/pdf` sa `kopija:"a"` → 500 (P2-2), ostaci `.cuva` posle prekida (P2-4), `ugasi_stari` bez provere imena app (P2-5), „Naziv (2)“ bez pitanja (P2-6), poruka mere rama sa internim ključem (P2-7), `test_kalibracija` piše u pravi `izlaz/` (P2-8), traka tabova na 390 px (P2-9).
- QA 05.12 (nije u ovoj popravci): PR6 skraćivanje „…“ u imenima (P2), D1/PR15 ATTEMPTS bez datuma za stare stavke (P2); priprema bez ispravne rezerve se i dalje ne vidi u spisku (samo red u dnevniku, L8).
- Zaglavlje sa vrstama štampe: simulacija https://claude.ai/artifact/RkGhZyXcBS8hQoQKwLVXQv čeka potvrdu (pitanje: zupčanik dole levo ili u zaglavlju).
- Sadržaj tabova Magneti i Šolja nije definisan.
- **Prelom** (letci, lifleti, vizitke, plakati — 04.12.2026): simulacija https://claude.ai/artifact/R3GnRBifTo8HnpBkKQZ7af čeka potvrdu (R11). Dogovoreno: zaseban modul (editor ide i na sajt), naši fontovi izdvojeni + set Google fontova + uvoz svog fonta. Predlog tehnike: Fabric.js samo crta i čuva scenu (JSON u mm); PDF za štampu pravi Python (reportlab, fontovi ugrađeni, slike iz originala) — pravilo „ništa od obrade u pregledaču“ ostaje.
- Tunnel: pre otvaranja spolja — Ugasi samo sa 127.0.0.1, sakriti „Izaberi fasciklu…“.
- Stari `podaci/dnevnik.log` može da se obriše.

## Nije provereno
- 1.5.1 na Windows-u: drugi start dovodi prozor napred (appwindow 1.4, `allow_foreground`); restart posle ažuriranja kad stari server ne pusti port (`taskkill`). Na Linux-u provereno testom.
- Na računaru u radionici: sopstveni prozor (1.3.0), pip pri promeni requirements, restart posle ažuriranja, Edge rezerva.
- 1.5.0 na Windows-u: štampa posle izmene rasporeda (lenjir), kalibracija novom formulom (sledeća provera kontrolnim listom treba da izađe 150,0 mm).
