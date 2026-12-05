Važe pravila iz `RULES.md` u repou MirkoRudic/vajb-osnova (za modele i štampu i `RULES_3D_PRINTING.md`). Ovde su arhitektura, zamke i izuzeci. Šta app radi iz ugla korisnika je u `SPECIFICATION.md` — svaka izmena ponašanja prvo tamo. Dokle smo stigli: `STATUS.md`. Šta je već probano i nije radilo: `ATTEMPTS.md` — pročitati pre predloga rešenja.

# Košnica Print

Lokalna aplikacija za pripremu fotografija i štampu u radionici Ožiljak.
Folder: `C:\Users\zzroz\Desktop\VAJB\kosnica-print` (do 20.11.2026 `Documents\PripremaMagneta`).
Pregledač samo crta interfejs; obrada slike i izvoz rade u Python procesu,
pa između slike i štampača nema ničega što bi je skaliralo. To je ceo razlog
za aplikaciju i zato se ništa od obrade ne sme preseliti u pregledač.

Radi nezavisno od **Košnice 3D** — zaseban folder, zaseban port, zaseban
dnevnik. Ništa se ne deli između te dve aplikacije.

## Arhitektura

| Fajl | Šta radi |
|---|---|
| `server.py` | Flask na 127.0.0.1:8733, sve API rute, orkestracija štampe |
| `obrada.py` | obrada slike bez zavisnosti od platforme (`smesti`, `napust`, `auto_nivoi`, preseti); PDF kroz pymupdf 400 dpi, HEIC kroz pillow-heif |
| `tabak.py` | raspored na A4, crtice za rez, PDF kroz reportlab |
| `stampa_win.py` | Windows štampa: win32print, DEVMODE, crtanje u milimetrima |
| `profili.py` | ramovi, štampači, kalibracija — `podaci/profili.json` |
| `biblioteka.py` | drvo fascikli i pripreme |
| `dnevnik.py` | tanak sloj nad `applog.py` (kopija iz `moduli/`) |
| `version.py` | kopija iz `moduli/`; `APP_NAME` i `VERSION` se podižu pri slanju na git |
| `stl_mere.py` | merenje prozora rama iz STL fajla |
| `sastavi.py` | sastavlja `static/index.html` iz delova |
| `prozor.py` | P3/P4: sopstveni prozor (`appwindow.py`, VAJB modul, WebView2, localStorage u `podaci/webview`; server tada ide u svoju nit, prozor na glavnu), Edge `--app` (profil `podaci/edge`) ako WebView2 nije dostupan ili uz `--edge`; ikonica pored sata (pystray), X i Ugasi gase app |
| `localguard.py` | F9 (VAJB 1.2): `before_request` u `server.py` odbija tuđ Host i svaki zahtev sa tuđe stranice, i GET (link sa tuđe stranice takođe, bez `pages`) |
| `tests/` | `python -m unittest discover tests` — mere, kalibracija, profili, putanje, red slika, F9, biblioteka (F8), greške ruta, restart (svoj `podaci/tmp/tests`). UI testovi (Playwright, preskaču se bez njega) dižu server na test podacima u niti: `helpers.serve(9118)`. |
| `requirements.txt` | paketi (do 1.3.0 se zvao `zahtevi.txt`; preimenovan da `update.py` pokrene pip kad se promeni) |
| `PripremaMagneta.vbs` | pokretanje bez konzole; prečicu „Košnica Print“ na Desktopu pravi/osvežava pri svakom pokretanju |

### Interfejs

`static/index.html` se **ne menja ručno** — sastavlja se iz
`deo_glava.html` (CSS) + `deo_telo.html` (markup, `__SPRAJT__`) +
`appwindow.js` (VAJB modul, P3) + `deo_skripta.html` (JS), sa `ikone.svg` ulepljenim umesto `__SPRAJT__`.
Posle svake izmene dela: `python sastavi.py`.

Ikonice su **Tabler Icons 3.31.0** (MIT), kao inline sprajt. `i-znak` nije
ikonica nego znak aplikacije, pa je svoj.

## Poznate zamke

- **Štampa radi samo na Windows-u.** Na drugim sistemima `stampa_win.py`
  prijavljuje da štampa nije dostupna; ostatak aplikacije radi.
- **Kalibracija po štampaču**, ne globalno — Epson L18050 ne štampa 1:1.
- **Kvalitet štampe se ne može nametnuti** iz koda: `PrintQuality` uvek
  vraća 720. Tip papira se menja kroz `DocumentProperties` merge.
- **Pauza za magnet** u 3D štampi nije stvar ove aplikacije — to je ram.
- Stari dnevnik `podaci/dnevnik.log` je ostao od pre prelaska na `applog`;
  može da se obriše ručno.

## „Staje bar jedan magnet“ (S1)

Svaka ruta koja menja ram, izabrani ram, tabak ili kalibraciju pre `profili.sacuvaj` zove `_ne_staje(d)` (server.py) i vraća 400 sa njenom porukom. Nova ruta te vrste — isto, i test u `tests/test_ram_staje.py`.

## Ažuriranje (V2/V3)

Folder na računaru je git klon MirkoRudic/kosnica-print (od 24.11.2026). `update.py` (kopija iz Nadzora), `/api/update`, `server.py --restart`. Verzija u `version.py`. `--restart` gasi stari server kroz `ugasi_stari` (bind proba do 15 s, pa `taskkill` pid-a iz `/health`); ako port ostane zauzet, novi server se ne diže (red u dnevniku). Drugi start: `prikazi_postojeci` (`allow_foreground(pid)` pa `/api/prikazi`).

## Greške ruta (L4/L5)

Neuhvaćena greška ide kroz `@app.errorhandler(Exception)` u dnevnik (`ruta`, sa putanjom); pod `pythonw` nema stderr, pa bez toga ne ostaje trag. Rute vraćaju `_greska(radnja, e, poruka)` — kratka srpska poruka, nikad `str(e)`. `provera.py` (koren app) samo čita: `PORT=<port> python provera.py`.

## Izuzeci od RULES.md

| Šifra | Izuzetak i zašto |
|---|---|
| **F1** | folderi se zovu `podaci/` i `izlaz/`, ne `data/`. Iz foldera aplikacije izlazi samo biblioteka (podrazumevano `Documents\Foto Ramići`, Mirko je bira). Radne kopije uvezenih slika su u `podaci/slike/`; one koje nisu u redu (`podaci/red.json`) brišu se pri startu. Preimenovanje bi tražilo migraciju profila i biblioteke, pa se ne dira. Dnevnik je u `podaci/logs/`. |
| **P2** | port **8733**, van opsega 8800–8899. Upisan takav u `APPLICATIONS.md`; menjanje bi tražilo i prečicu, `.vbs` i bukmarke. |
| **UI1** | ne koristi `moduli/static/base.css` — aplikacija ima svoju paletu sa tri teme (svetla/tamna/sepija). UI8 je rešen u `deo_glava.html`; UI1 `overflow-y:scroll;scrollbar-gutter:stable` samo u uskom `@media` (≤860 px, strana skroluje) — širok raspored namerno nema skrol strane (skroluju kolone). Skraćivanje sa „…“ (PR6) još nije uklonjeno. |
| **UI4** | ne koristi `moduli/static/dialog.js` — dijalozi su sopstveni `<dialog>` elementi u stilu aplikacije (`poruka`, `potvrdi`, `pitajNaziv`). Nema `alert/confirm/prompt` ni `title=`; oblačići idu kroz `data-savet`. |
| **UI11** | nema otiska u adresi jer CSS i JS nisu zasebni fajlovi — ulepljeni su u `index.html`. |
| **F2** | `profili.py` nije `moduli/settings.py` jer nosi i profile ramova i štampača sa kalibracijom, ne samo podešavanja. Isto ponašanje kao modul: atomski upis, `.rezerva`, pokvaren fajl → `.pokvaren.json` + rezerva; rute koje menjaju profile drže `profili.BRAVA` (`@profili.menja`). |
| **F8** | (05.12.2026, QA) `priprema.json` u biblioteci: upis preko `.cuva` + `os.replace`, prethodna verzija kao jedna `priprema.json.rezerva` pored fajla (ne `podaci/rezerva`, poslednjih 20 — biblioteka je van foldera app i kopira se ručno); čitanje pokvarenog ide na rezervu (`biblioteka.procitaj_pripremu`). Novi izvor se kopira pod privremenim imenom, stari se briše tek posle upisa. |
| — | `tempdir.py` i `runlock.py` se ne koriste: radne kopije su u `podaci/slike/` (čiste se pri startu), STL za merenje privremeno u `izlaz/`, a drugi klik se rešava proverom porta pre pokretanja. |
| **V5** | (odluka 01.12.2026, QA) nema samoinstalacije: provera i „Ažuriraj odmah“ u Podešavanja → Verzija (V3), ili `/api/update` posle pusha. Isto kao Nadzor. |
| **P1** | (01.12.2026) radi kao `pythonw.exe` iz git klona; prečicu pravi `PripremaMagneta.vbs`; sopstveni .exe tek uz P8. |
| **P4/UI18** | (01.12.2026) nema zaglavlja: logo levo gore, Podešavanja i Ugasi dole levo (SPEC §1); Ugasi iz ikonice pored sata gasi bez pitanja (red se ionako čuva). |
| **UI12/P9** | (01.12.2026) u Podešavanjima nema „O programu“ ni „Deinstaliraj“ — app se ne deli van radionice (dodaje se uz P8). |
| **UI17** | (01.12.2026) nema Poništi/Ponovi; podešavanja slike se menjaju klizačima i čuvaju se. |
| **P11** | (01.12.2026) gašenje preko `os._exit` (WebView2 nit); posle svake izmene stanja se odmah čuva (red, profili), pa atexit nije potreban. |
| **UI4** | dopuna: izvorni `<select>` i `input type=color` ostaju (Windows izbor boje); `title=` samo na bojicama palete i putanji biblioteke. |

## Još nije urađeno

- **Zaglavlje sa vrstama štampe** (Ramić / Magneti / Šolja) — simulacija je
  napravljena, čeka se potvrda pre produkcije.
