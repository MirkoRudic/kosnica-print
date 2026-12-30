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
| `printer.py` | modul Printer (SPEC §5): raspored jedne ili više slika na A4 (`raspored`, `ids_mesta`), slika u mestu (`u_mesto`), kalibracija oko sredine lista, okret položenog lista za štampač; podešavanja u `profili.json` → `printer` |
| `solja.py` | modul Šolja (SPEC §6): dokument Preloma sa stalnim formatom 210 × 100 (`sredi`, prevodi i dizajn iz 1.7.0 u `stari`), A4 sa 1–3 šolje (`list_pdf`); crta `prelom.crtaj_stranu`; dokument u `podaci/solja.json` |
| `static/deo_solja.js` | Šolja u editoru Preloma: kartice Strana i Tabak, 3D šolja, štampa na L8050, podešavanja štampača; ulepljuje se na `// __SOLJA__`. Id-jevi podešavanja počinju sa `so-` |
| `prelom.py` | modul Prelom (SPEC §7): dokument (`sredi`), raspored na tabaku (`raspored`), PDF tabaka sa napustom, markama i poleđinom (`pdf`), fontovi (`fontovi/` Ožiljak, `podaci/fontovi` dodati, Windows), provera; dokument u `podaci/prelom.json` |
| `static/deo_prelom.js` | editor Preloma i Šolje (Fabric.js, `PL.mod`); `sastavi.py` ga ulepljuje na `// __PRELOM__`. Id-jevi počinju sa `pl-` |
| `static/fabric.min.js` | Fabric.js 5.3.0 (MIT, `fabric.LICENSE.txt`); učitava se tek kad se otvori Prelom |
| `static/three.min.js` | three.js r128 (MIT, `three.LICENSE.txt`) za 3D šolju; učitava se tek kad se otvori Šolja |
| `static/mp4-muxer.js` | mp4-muxer 5.2.2 (MIT, `mp4-muxer.LICENSE.txt`) za MP4 video šolje; učitava se tek pri pravljenju videa |
| `probni.py` | probni otisak (1.23.0): raspored komada prave mere na uspravan A4 (`raspored`: uvek 1 : 1; 7 mm margina, 4 mm razmak, okretanje; komad širi od 196 mm do ivica bez razmaka uz 3 mm preko lista; veći od lista na sredinu, `vece`), `pregled` za prozor. Server `_probni_stavke` daje komad po delu (Ramić `pripremi` 300 dpi, Prelom/Šolja `pdf_komada`, Printer ceo list), `/api/probni/pregled`, `/api/probni` → `odstampaj_listove(medij=1)` na `_cilj` (L18050) |
| — | 1.30.3: `_probni_stavke(..., strana)` za Prelom daje i poleđinu (`prelom.pdf_komada(d, fn, 'ledja')` + `probni.poledjina`), `/api/probni/pregled` vraća `X-Ledja`, `/api/probni {strana}`; pregledač `PROBNI_LEDJA`, posle lica `pitajOkretanje`. |
| `stampa_win.py` | Windows štampa: win32print, DEVMODE, crtanje u milimetrima |
| `profili.py` | ramovi, štampači, kalibracija — `podaci/profili.json` |
| `biblioteka.py` | drvo fascikli i pripreme |
| `dnevnik.py` | tanak sloj nad `applog.py` (kopija iz `moduli/`) |
| `version.py` | kopija iz `moduli/`; `APP_NAME` i `VERSION` se podižu pri slanju na git |
| `stl_mere.py` | merenje prozora rama iz STL fajla |
| `sastavi.py` | sastavlja `static/index.html` iz delova (i VAJB moduli `pill.js`, `hold.js`, kopije iz `vajb-osnova/moduli/static`) |
| `prozor.py` | P3/P4: sopstveni prozor (`appwindow.py`, VAJB modul, WebView2, localStorage u `podaci/webview`; server tada ide u svoju nit, prozor na glavnu), Edge `--app` (profil `podaci/edge`) ako WebView2 nije dostupan ili uz `--edge`; ikonica pored sata (pystray), X i Ugasi gase app |
| `localguard.py` | F9 (VAJB 1.2): `before_request` u `server.py` odbija tuđ Host i svaki zahtev sa tuđe stranice, i GET; `_posle` zabranjuje uramljivanje (X-Frame-Options, CSP) |
| `tests/` | `python -m unittest discover tests` — mere, kalibracija, profili, putanje, red slika, F9, prekinuto čuvanje, ram koji ne staje; UI testovi (`test_uzak`, `test_ram_staje`, `test_tabak_ivica`) traže Playwright, bez njega se preskaču (svoj `podaci/tmp/tests`; dva pokretanja u istom folderu odjednom smetaju jedno drugom) |
| `requirements.txt` | paketi (do 1.3.0 se zvao `zahtevi.txt`; preimenovan da `update.py` pokrene pip kad se promeni) |
| `Install Kosnica Print.vbs`, `install.pyw` | prva instalacija git kopije (P14, modul `moduli/install/`); `pokreni.bat` ostaje samo za gledanje grešaka |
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

## Ažuriranje (V2/V3)

Folder na računaru je git klon MirkoRudic/kosnica-print (od 24.11.2026). `update.py` (kopija iz Nadzora), `/api/update`, `server.py --restart`. Verzija u `version.py`.

## Izuzeci od RULES.md

| Šifra | Izuzetak i zašto |
|---|---|
| **F1** | folderi se zovu `podaci/` i `izlaz/`, ne `data/`. Iz foldera aplikacije izlazi samo biblioteka (podrazumevano `Documents\Foto Ramići`, Mirko je bira). Radne kopije uvezenih slika su u `podaci/slike/`; one koje nisu u redu (`podaci/red.json`) brišu se pri startu. Preimenovanje bi tražilo migraciju profila i biblioteke, pa se ne dira. Dnevnik je u `podaci/logs/`. |
| **P2** | port **8733**, van opsega 8800–8899. Upisan takav u `APPLICATIONS.md`; menjanje bi tražilo i prečicu, `.vbs` i bukmarke. |
| **UI1** | ne koristi `moduli/static/base.css` — aplikacija ima svoju paletu sa tri teme (svetla/tamna/sepija). Pravila UI1 i UI8 su rešena u `deo_glava.html`. |
| **UI4** | ne koristi `moduli/static/dialog.js` — dijalozi su sopstveni `<dialog>` elementi u stilu aplikacije (`poruka`, `potvrdi`, `pitajNaziv`). Nema `alert/confirm/prompt` ni `title=`; oblačići idu kroz `data-savet`. |
| **UI11** | nema otiska u adresi jer CSS i JS nisu zasebni fajlovi — ulepljeni su u `index.html`. |
| **F2** | `profili.py` nije `moduli/settings.py` jer nosi i profile ramova i štampača sa kalibracijom, ne samo podešavanja. Isto ponašanje kao modul: atomski upis, `.rezerva`, pokvaren fajl → `.pokvaren.json` + rezerva; rute koje menjaju profile drže `profili.BRAVA` (`@profili.menja`). |
| — | `tempdir.py` i `runlock.py` se ne koriste: radne kopije su u `podaci/slike/` (čiste se pri startu), STL za merenje privremeno u `izlaz/`, a drugi klik se rešava proverom porta pre pokretanja. |
| **V5** | (07.12.2026, nova dopuna V5 za git klonove) nema installera: na startu `update.on_start()` povuče novu verziju i pokrene nju; dok je prozor otvoren dugme „Nova verzija X“ u zaglavlju (`vv.notice`), klik = „Ažuriraj odmah“. |
| **P1** | (01.12.2026) radi kao `pythonw.exe` iz git klona; prečicu pravi `PripremaMagneta.vbs`; sopstveni .exe tek uz P8. |
| **P4/UI18** | (07.12.2026, simulacija Printer) zaglavlje ima logo i ime levo (UI18 kaže bez), delove app u sredini, Podešavanja i Ugasi desno. Ugasi iz ikonice pored sata gasi bez pitanja (red se ionako čuva). |
| **UI12/P9** | (01.12.2026) u Podešavanjima nema „O programu“ ni „Deinstaliraj“ — app se ne deli van radionice (dodaje se uz P8). |
| **UI17** | (01.12.2026) Ramić i Printer imaju Poništi/Ponovi samo za podešavanja slike, u memoriji dok je slika otvorena (1.9.0); Prelom i Šolja po strani (1.8.0). |
| **P11** | (01.12.2026) gašenje preko `os._exit` (WebView2 nit); posle svake izmene stanja se odmah čuva (red, profili), pa atexit nije potreban. |
| **UI27** | (07.12.2026) primenjeno u `deo_glava.html` (body i, od 1.23.3, `dialog`/`.aw-menu`/`.broj-pop`/`.font-pop` `user-select:none` — `<dialog>` je u gornjem sloju i ne nasleđuje od body, izuzeci polja, dnevnik, poruke u dijalozima) i Ctrl+A van polja ne radi ništa. |
| **UI4** | dopuna: izvorni `<select>` i `input type=color` ostaju (Windows izbor boje); `title=` samo na bojicama palete i putanji biblioteke. |

## Usaglašenost delova app (1.8.2)

- Svaki deo ima isti kostur: `.scena-ed` = traka `.alati` + `.povrs` sa platnom; Ramić/Printer crtaju u `#platno` (`crtajPlatno`, i bez slike: nulti list), Prelom/Šolja u Fabric platnu. `crtajLenjire(..., g, mmpx)` crta lenjir i za editor (`plLenjir`, overlay `#pl-lenjir`).
- Prozor „Pre štampe“ (`#dij-stampa`) je jedan: `osveziSazetak` i potvrda pozivaju `plSazetak` / `plPotvrdiStampu` za Prelom i Šolju. Novi deo app ide kroz isti prozor.
- Kartica Boja je jedna sekcija (`data-panel="boja"`); editor je pozajmljuje (`plBoja`, `plVratiBoju`) i posle izmene osvežava sliku (`plOsveziSliku`). Slike Preloma/Šolje u PDF-u idu kroz `_obojena` (boja iz `pod`); nove počinju sa `NEUTRALNO`.
- Polja za broj (1.22.2): `korak(i)` u `deo_skripta.html` umota svaki `input[type=number]` u `.kopije.korak` (− / + Tabler, držanje ponavlja, šalje `input` pa `change` kad se pusti); `MutationObserver` to radi i za polja koja paneli kasnije nacrtaju. Strelice pregledača su ugašene u CSS-u. Novo polje za broj ne treba ništa posebno.
- Traka (1.22.4): `.alati` = `.alati-servis` (Nova `#r-nova`/`#pl-nova`, Sačuvaj `#r-sacuvaj-ik`/`#pl-sacuvaj-ik`, Poništi, Ponovi) + `.alati-alati` (alati dela). `novaRamic` prazni radni sto (Printer i mesta), `nalepiSliku` / `paste` (samo Ramić i Printer, editor ima svoj Ctrl+V za elemente) šalju sliku kroz `posaljiFajlove`; `ukloni` više ne bira sledeću sliku iz reda.
- Polja za broj: klik otvara `spisakBrojeva` (`.broj-pop`, korak 1/2/5/10… da bude ≤ 40 stavki, bez min/max ±10 oko vrednosti). Duplikat slike: `/api/slika/<sid>/duplikat` kopira radne kopije (i `original`), da brisanje jedne ne obriše drugu.
- Oblačići (1.23.4): `data-savet` crta jedan JS element `#savet` (position:fixed, u otvorenom `<dialog>` ako ga ima), iznad ili ispod dugmeta i stegnut u prozor. CSS `::after` oblačić je izbačen jer ga je sekao `overflow:hidden` (3D šolja) i izlazio je iz prozora.
- Nova promena izgleda u jednom delu = proveriti i ostale (SPEC „Isto u svim delovima app“).

## Tabovi (1.32.0)

- `deo_skripta.html` blok „Tabovi“: `TABOVI[modul] = {lista, akt}` (Ramić `{id, sid}`, Printer `{id, sid, pod}` — `pod` = `PR.podesavanja` + `mesta: PR.ids`, Prelom/Šolja `{id, dok, izm}`), `TAB_MEM[id]` = Poništi/Ponovi samo u memoriji. Server `/api/tabovi` GET/POST → `podaci/tabovi.json` (najviše 8 po delu, `TABOVA_NAJVISE`); `_potkresi_red` čita i taj fajl da slike iz tabova ne nestanu.
- Aktivni tab = radni prostor (TEKUCA / PR / `PL.dok` i tekuća priprema na serveru). `tabUhvati(m)` radni prostor → tab, `tabOtvori(m, x)` tab → radni prostor, `tabIdi`, `tabNovi`, `tabNovaPriprema` (`#r-nova`, `#pl-nova`, „+“), `tabZatvori` (editor: `plPreZamene`). `TAB_RADI` brani preklapanje.
- Ramić: `tabPratiSto` u `crtajRed` — nova slika na stolu dok tab već ima drugu = novi tab (ili postojeći tab te slike). Editor: `plOtvori` otvara u novom tabu ako tekući nije prazan, a ako je priprema istog imena već u tabu, prelazi na njega. `postaviModul` pre promene dela `tabZavrsiKorpu` + `tabUhvati`, posle `ucitajEditor` `tabUhvati(m)`.
- 1.35.1: `tabDupliraj(i)` (klon `dok` bez `ime`, `izm:true`, ubacuje se iza izvora), meni na desni klik taba; `plSacuvaj(kao)` — sa `PL.dok.ime` i bez `kao`/`menja` šalje `{prepisi: ime}` bez dijaloga. `plNalepi`: `PL.klipIz` (`plGdeKlip` = deo|tab|strana) — pomak 5 mm samo na istu stranu.
- `#ime-fajla` je sakriven kad ima tabova (`#dok-tabovi` u `.traka-ed`).

## Desni klik (1.11.0)

- Meni je `appwin.menu` iz `appwindow.js` 1.1 (VAJB modul: `"-"` razdvaja, `key` je prečica desno, prazna stavka se preskače); izgled `.aw-menu` u `deo_glava.html` (paleta app). Editor: `#pl-povrs` contextmenu, `plKopiraj`/`plNalepi` (`PL.klip`), `plRed`, `plZakljucaj` (čuva se samo `zakljucan`; lock* postavlja `plPrimeniZakljucano` posle svakog `loadFromJSON` — lock* se ne čuvaju jer ih Fabric uključi dok se kuca, pa je tekst ostajao zaključan, 1.14.3). Ramić/Printer: contextmenu na `#platno` poziva postojeća dugmad (`klikni`), da ponašanje ostane jedno.

## Magnet (1.12.0)

- Editor: `plMagnet` na `object:moving` (prag `6/PL.zum`; kandidati: sredina strane, ivice i sredine drugih elemenata, pa mreža; `PL.vod.crte`), crta `plCrteSredine` u `after:render` samo na glavnom kontekstu (ne u sličici i 3D teksturi), `PL.vod` se briše na `mouse:up`. Ramić/Printer: `magnet(pomak, slob)` u vučenju, crta `crtajVodiceSredine` posle `crtajPlatno`; `krajVuce` crta platno ponovo da crta nestane.

- Razmaci (1.35.0): `plRazmaci(o, ja, slobX, slobY, prag)` iz `plMagnet` → `PL.vod.razmaci` (susedi koji se preklapaju po drugoj osi, inače linija reza `plN()`; jednak razmak lepi samo kad magnet nije zalepio tu osu), crta `plCrteRazmaka` u `plCrteSredine` posle crte magneta; boja `BOJA_RAZMAKA` (`#E0218A`).

## Ploča dole: linije i zum (1.13.0)

- `.ploca-dno` u obe scene (`#scena`, `#scena-prelom`); `LINIJE_DELA` (ključ, naziv, uzorak, isprekidano, glavna), `lin(k)` čita izbor tekućeg dela (`localStorage` `kp-linije`, podrazumevano sve osim sredine i mreže), `postaviLin`, `osveziLinije`, `popLinije`. Crtanje: `crtajMrezu`; Ramić/Printer u `crtajPlatno`/`crtajPrinter`, editor u `plVodice` i `plLenjir`. `PL.dok.vodice` se više ne koristi.
- Zum: `zumSad()` (Ramić/Printer 100 % = uklopljeno, editor 100 % = prava veličina), `prikaziZum()` posle `zumPogleda` i `plZumiraj`; dugmad `#r-…`/`#pl-uklopi`, `-zum` (spisak), `-zum-manje/-vise`, `-zum-kl`.
- Font: `plBirajFont` (lista, `IntersectionObserver` učitava `FontFace` tek kad se red vidi). Caveat u `fontovi/` je statički Regular/Bold izveden iz promenljivog fonta (reportlab ne čita promenljive ose).
- Ramić: sve linije crta `linijeRamica` (i nulti list, 1.23.5). Zajedničko (1.25.1): `srafuraPojasa` (napust), `crtajMakaze` (Tabler scissors na liniji reza; u editoru se crta u `plLenjir` na `#pl-lenjir`, jer je linija reza Šolje na ivici platna).
- Okvir oko strane (1.25.2): samo CSS — `--okv` (4 mm u px, postavlja `plZumiraj`) daje `margin` i `box-shadow` na `.canvas-container`; platno, izvoz i koordinate se ne menjaju.
- Van strane (1.35.4): `plVanStrane(e)` — mousedown (capture) na `#pl-povrs` van platna koji pogađa ručku (`_findTargetCorner`) ili telo izabranog elementa prosleđuje se kao sintetički `mousedown` na `upperCanvasEl` sa istim clientX/Y (Fabric posle prati miš na dokumentu); mousemove postavlja kursor ručke.
- Pomeranje pogleda (1.36.2): mousedown `button===1` (capture) na `#pl-povrs` menja `scrollLeft/Top`, `body.pan-mod` daje kursor; `auxclick` se poništava da Windows ne uključi auto-skrol.
- Vodilje (1.36.0, 1.36.1 za ceo deo): `VODILJE[PL.mod] = {v:[mm], h:[mm]}` od linije reza, `localStorage` `kp-vodilje-<deo>` (`plPomocne`, `plSacuvajPomocne`) — iste u svim tabovima, ne idu u dokument; `plVodiljaNa` (lenjir = nova, ±4 px = postojeća) u capture mousedown na `#pl-povrs` (registrovan pre `plVanStrane`), vučenje `PL.vuceVod`, crta `plCrtajPomocne` u `plLenjir` pre lenjira, boja `BOJA_POMOCNE` zelena; kandidati u `plMagnet`. Nisu deo Poništi.
- Boje (1.26.1): `BOJA_VODICE` cijan, `BOJA_IZBORA` ljubičasta (u `deo_skripta.html`, Fabric `borderColor`); okvir izabranog van strane crta `plLenjir` (klip: povrs minus platno, `oCoords`), poziva se iz `after:render` kroz `requestAnimationFrame` (`PL.tOkvir`).
- Šolja: `sigurno` je u dokumentu (podrazumevano 10 mm, `solja.sredi`).

## Korpa i posao štampe (1.9.0)

- Korpa: `podaci/korpa.json`, ključ po delu app; stavka `{id, kom, naziv, sid}` (Ramić/Printer) ili `{..., dok}` (snimak dokumenta Preloma/Šolje). GET/POST `/api/korpa`; pregledač `KORPA`, `povuciKorpu`, `sacuvajKorpu`, `crtajKorpu`.
- Posao: `izvor = ova | korpa | deo` (+ `od`, `do`, `kom`); server `_posao(t, modul)` → (stavke, popuni). `ova` popunjava tabake (`popuni=True`), korpa se pakuje redom (`prelom.tabaci`, `solja.tabaci`, `_printer_listovi(redom=True)`).
- Jedan prozor `#dij-stampa`: `posao()`, `idsPosla()`, `osveziSazetak()`; „Sačuvaj kao PDF“ (`#stampa-pdf`) šalje isti posao na `/pdf` rute. Editor štampa kroz `plStampajPosao`.
- Iz korpe u biblioteku (1.31.0): `meniKorpe` → `sacuvajIzKorpe(x)` (samo stavke sa `dok`) šalje `dok` na `/api/solja|prelom/sacuvaj`; ruta bez `dok` čuva tekući dokument kao pre.
- Izbacivanje stavke koja je u editoru (1.31.1): `plIzbaciOtvorenu` (splice, `PL.menja=-1`, `PL.pre=null`) → `plPrazanEditor` (isto što Nova, bez pitanja).
- Ime stavke (1.31.2): `plDodajUKorpu(osnova, dok)` — `osnova` = `plNazivStavke()`, razlika tekstova (`plTekstovi`, `plRazlika`) prema poslednjoj stavci iste osnove; prvoj se ime dopuni kad stigne druga (ako nije preimenovana). Dok je `PL.menja≥0`, Dodaj u korpu pravi novu stavku i `PL.menja` prelazi na nju.
- Brojač: tekst sa `brojac:true`; „Dodaj u korpu“ sa N pravi N snimaka sa brojevima redom.
- Nova slika dobija `NEUTRALNO` u `_upisi` (svi delovi).

## Ramić — ručke (1.37.1)

- `crtajPlatno` crta okvir i 4 ugla (`ramicUglovi(geom)`); `ramicUgaoNa(e)` u `pointerdown` pravi `vuce={ugao, fix, g0}`, `pointermove` računa `zum` (0,25–3) i `pomak_x/y` tako da `fix` stoji (isto `geom`/`obrada.smesti`); bez `vuce` postavlja kursor. Kraj ide kroz postojeći `krajVuce` → `posalji`.

- Probni Ramića (1.37.2): `_probni_stavke` seče napust iz `pripremi` i šalje `probni.komadi` meru reza (`puna - 2·napust`).

- Linije na probnom (1.37.3): `probni.sa_linijama(stavke)` sklapa ceo A4 na 300 dpi (`_linije` siva 153 pa komadi preko) i `/api/probni` šalje jednu stavku `[0,0,210,297]` (kalibracija oko sredine je ista); `pregled` crta iste linije. Ne za Printer.

- Marke Ramića (1.38.0): `tabak.marke` (podrazumevano True, `/api/app` ga prima) — `stampa_win.odstampaj_tabake`, `tabak.slozi_pdf` i `tabak_pregled` crtaju `_marke` samo kad je uključeno; `#t-marke` u kartici Tabak.
- Korpa (1.38.0): `brojKomada(x)` (klik na `.kom` ili meni) kroz `pitajNaziv`.

- Drajver po papiru (1.39.0): `profili.json` → `drajveri["<štampač>|<medij>"]` (isti oblik kao `solja.drajver`); server pri uvozu postavi `stampa_win.ZAPAMCENO = _zapamceno_drajver`, pa `_devmode_za` za taj papir kreće od `devmode_iz(zapamćeno)` i tek onda nameće A4/uspravno/kopije/papir. `/api/stampac/drajver {stampac, medij, stanje|zaboravi}`; bez zapamćenog prozor polazi od `stampa_win.pocetno(ime, medij)`. `/api/stampaci` daje `drajveri`. Pregledač: `#s-drajver-red`, `stanjeDrajveraPapira`. Nije probano na Windowsu.
- Printer marke (1.39.0): `printer.linije_reza(mesta, W, H)`, `pp.marke` (samo više slika, `_printer_marke`); `odstampaj_listove(..., linije=[po strani])` crta sivo pre slika (`List.linija(..., boja)`), PDF i `_printer_slika_lista` isto.

## Printer — zamke

- Raspored računa samo `printer.raspored` na serveru; pregledač dobija mesta u mm (`/api/printer`) i po njima crta. Ne prepisivati raspored u JS.
- `u_mesto` i `geomMesta` (JS) moraju da ostanu isti: popuni = max skala, cela = min skala, pa `pomak_x/y`.
- `pomak_x/y` i boja su polja slike, zajednička sa Ramićem; `pozadina_lista` i `boja_lista` su samo za Printer (`popuna` ostaje Ramićeva).
- Red i biblioteka su po delu app: pregledač šalje `X-Modul` uz svaki `/api/` poziv (omot oko `fetch`), `<img>` šalje `?modul=`; server `_modul()`, `_red()`, `_koren()`. Slika ima polje `modul` (bez njega = Ramić).
- Štampač uvek dobija uspravan A4 (`_devmode_za`); položen list se okreće u `server.printer_stampaj` (`printer.na_uspravan` + `rotate(90)`).
- Sačuvana priprema Printera je ceo list: `list.json` (podešavanja bez `mesta`/`medij`, slike sa bojom, `mesta` kao putanje fajlova), `/api/printer/sacuvaj` i `/api/printer/otvori`; stare pripreme sa `priprema.json` se i dalje otvaraju kao jedna slika.

## Šolja — zamke

- `zapamti_podesavanja` (1.31.5) pokreće `pythonw stampa_win.py --zapamti <štampač> <izlaz.json>` (`_zapamti_u_procesu`, `DocumentProperties` bez vlasnika, `AllowSetForegroundWindow(-1)` pre toga; 1.33.3 nit `_napred` drži vidljive prozore svog procesa HWND_TOPMOST i jednom ih dovede u fokus — bez toga je prozor ostajao iza app). 1.33.4: dobija i zapamćeno (`--zapamti <štampač> <izlaz.json> [ulaz.json]`, `devmode_iz`) pa se prozor otvara sa njim; `/api/solja` daje `drajver_opis` (`_opis_drajvera`). Ne zvati Epsonov prozor iz Flask niti sa `GetForegroundWindow()` kao vlasnikom — zamrzne/sruši app.
- Ogledalo i boje za sublimaciju su u **privatnom delu DEVMODE-a** Epsona i ne mogu se nametnuti iz koda: `stampa_win.zapamti_podesavanja` (DocumentProperties sa DM_IN_PROMPT) pamti javna polja + `DriverData` (base64) u `profili.json` → `solja.drajver`; `devmode_iz` ih vraća. Druga verzija drajvera (druga dužina `DriverData`) → samo javni deo; tada ponovo zapamtiti.
- Korekcija sive (1.34.0): `solja.korekcija_sive` (numpy; plava po tonu `58·sin(π·t/0.95)^0.8`, G −3, težina `1 − hroma/0.30`) u `server._za_solju` pre `kalibrisi`, za štampu i kontrolni list; `profili.json` → `solja.korekcija_sive`, `/api/solja/korekcija`. Kriva je iz Testova 2 i 3 na šolji (14.12.2026) — menja se samo novim testom.
- Tabak Šolje (1.41.0): `profili.json` → `solja.tabak {kom, linije}`, `/api/solja/tabak`, `_solja_tabak()`; `_solja_stranice` njime zameni `tek["sol"]` (plan, PDF, štampa, pregled). `/api/solja` daje `tabak`; pregledač `PL.sol.tabak`, `plSolTabak`. `dok.sol` ostaje u dokumentu samo kao staro.
- `_je_solja_stampac`: Ramić, Printer i kontrolni list odbijaju štampač za šolje. Prepoznavanje po imenu je „L8050“, ne „8050“ (L18050 je Ramićev).
- Od 1.8.1 Šolja nema svoj crtač: isti editor, scena i `prelom.crtaj_stranu` kao Prelom. Rute `/api/solja*` nose `dok` (ne `dizajn`).
- Kursor pri kucanju (1.14.2): Fabric tada stavlja `text` na celo platno, a Windowsov I-kursor (obrnute boje) zna da nestane preko platna u WebView2; `plKursorTeksta` menja ga svojim SVG kursorom (crn, bela ivica).
- 3D uvećano (1.17.0; od 1.22.1 plutajući prozor `inset:30mm` sa zatamnjenjem kroz `box-shadow`, kocka pogleda `#kocka` prati `rotY/rotX` u petlji, klik → `cilj`/`ciljX` najkraćim putem; dugmad na papiru su uvek svetla): klasa `.ceo` na `#solja3d`, `S3.ceo`, Esc u capture fazi samo dok je otvoren; točkić menja `dalj` kamere. Tekstura `PXC` = 80 px/cm.
- 3D tekstura je `plCv.toCanvasElement`; Fabricov `toDataURL`/`toCanvasElement` otkaže zakazano crtanje platna — zato `plSlicica` i provera `isRendering` (inače platno ostane prazno).

## Prelom — zamke

- Pregledač šalje uz Fabric JSON i **scenu u mm** (`plIzvoz`): centar, ugao, razmera (mm po Fabric px) i lokalni oblik. Server crta samo scenu; Fabric JSON služi samo editoru. Nova vrsta elementa = i `plIzvoz` i `prelom._crtaj_objekat`.
- Isecanje (1.15.0): `plKrop` raširi sliku na ceo element (`cropX/Y=0`, `width/height` = `naturalWidth/Height` učitanog elementa, ≤1600 px) i doda `PL.krop.okvir`; `plKropKraj` preračuna okvir u koordinate elementa (`getCoords(true,true)` — bez `true` daje ekranske tačke sa zumom!). Izvoz šalje `krop` kao deo 0..1, server seče original (`prelom._isecena`) pre umanjenja. `plZabelezi` ne beleži dok traje krop. Zamena slike (`plZameniSrc`, posle boje ili pozadine) čuva isečen deo i veličinu — Fabricov `setSrc` ih vraća na celu sliku (1.19.1). Boja slike nije deo Poništi: posle `loadFromJSON` `plUskladiSlike` vraća sliku na tekuću boju, kao u PDF-u.
- Tekst sa više stilova (1.14.0): `plDeloviReda` deli red na reči i promene stila sa x iz Fabricovog `__charBounds` + `_getLineLeftOffset`; server za red sa `delovi` crta svaki deo na tom x svojim fontom (bez merenja), stari redovi bez `delovi` idu starim putem. Stil na obeleženo: `plTekstStil` (`setSelectionStyles` na `PL.selTekst`, jer klik na polje skine fokus sa teksta), bez obeleženog `removeStyle`. Fontovi iz `styles` se učitavaju (`plFontoviIz`).
- `plDeloviReda` (1.32.2): ako `__charBounds[i]` ne postoji (Textbox ih računa tek pri crtanju), poziva `o.measureLine(i)`; inače red dobije prazne `delovi` i server crta osnovnim fontom objekta umesto fonta iz `styles`.
- Tekst: redove (prelom reda) i baseline računa Fabric (`_textLines`, `getHeightOfLine`, `_fontSizeFraction`); server meri širinu svojim fontom za poravnanje. Font u pregledaču je `FontFace` iz `/api/prelom/font` — isti TTF kao u PDF-u.
- reportlab čita samo TrueType (`.ttf`); OTF/CFF i `.ttc` se ne nude (Windows fontovi u `.ttc` se ne vide).
- Slike koristi isti keš i rutu kao Šolja (`_solja_slika`, `/api/solja/slika/<sid>`); posle otvaranja iz biblioteke `_zameni_sid` menja sid i `src` u Fabric JSON-u.
- Poleđina: mesta se ogledaju levo-desno, okrenut komad ide -90° umesto 90° (okretanje po dužoj ivici).
- Prelaz Prelom ↔ Šolja (1.23.5): `ucitajEditor` postavi `PL.prelaz` (+ `PL.zeton` za brze klikove), isprazni platno; `plSnimi`/`plZabelezi` ne rade dok traje, `plZameniSrc` odbaci zakasnelu sliku ako se `PL.dok` promenio.
- Biblioteka: `_sacuvaj_dok` / `_otvori_dok` su zajednički za Prelom i Šolju. Dokument nosi `ime` (fascikla iz koje je otvoren / u koju je sačuvan); `prepisi` menja tu fasciklu. Pre zamene dokumenta (`plPreZamene`) `clearTimeout(tPrelom)`, inače zakazano slanje vrati stari dokument na server. Otvaranje ne duplira slike koje su već u Nedavno (`_ista_u_redu`: isto ime, sadržaj i boja).
- Zajednički rez (1.27.0): `tabak.zajednicki` → `raspored` računa sa razmakom `-2·napust` (R `g`, `zaj`, `nap`), `pdf_tabaka` seče svaki komad na liniju reza osim spoljnih ivica bloka (`clipPath`), `_marke` uzima `R['g']`; isto `plRaspored` u pregledaču (samo prikaz).
- Unutrašnje marke (1.33.0): `prelom._marke_unutra(c, R, n, g)` iz `_marke` kad `tabak.marke_unutra` i nije `R['zaj']`; krak `UGAO` = 1,5 mm, najviše `n + g/2 - 0.2`; spoljne ivice bloka preskače (tu su obične marke). Ključ rasporeda nosi `marke_unutra`.
- Uklopi u list (1.28.0): `tabak.skala` (0,3–1) — `raspored` množi komad sa napustom i napust (`R['sk']`, `R['nap']`), `pdf_tabaka` posle translate/rotate radi `c.scale(sk)`; `uklopi_skala(d)` = najveća skala pri kojoj staje broj komada kao bez napusta i margina (`pw//w × ph//h`); isto `plUklopiSkala` u pregledaču.
- Traka za tekst (1.29.0, UI32): `#pl-tekst` (red `.alati.tekst-traka` u `#scena-prelom`), `plTekstTraka` (gradi se jednom po objektu `PL.trakaZa`, posle samo stanja — inače polje za veličinu gubi fokus), `plTekstAkcija` (b/i/u/s kroz `plTekstStil`), `plBojaTekstaPop` (`.boja-pop` 290 px), `plBojice` = `.bojice-red` (mreža + `.birac-boje.pipeta` → `plPipeta` (1.30.7, bez `EyeDropper` — u WebView2 nije radio): `body.pipeta-mod` krstić, capture na `document` uzme `.bojica[data-h]`, piksel `plCv.lowerCanvasEl` ili `<img>`/`<canvas>`; + `.birac-boje` paleta sa providnim `input type=color`; boja ide kroz `input`/`change` na tom polju, 1.30.6), prečice Ctrl+B/I/U/L/E/R/J (keydown capture). `mousedown` na dugmadima `preventDefault` da obeleženi tekst ostane. Izvoz: deo i tekst nose `u`/`s`; `prelom._crte` crta podvučeno/precrtano, a između delova istog reda i preko razmaka.
- Poleđina (1.30.2): `pdf_tabaka` okreće po dužoj ivici — uspravan list ogledalo x, položen (`pw>ph`) ogledalo y; komad dobija +180° kad osa okretanja ide poprečno na njegovu visinu (`lezi != rot`). `app.ledja_180` → server rotira celu stranu poleđine za 180 (i u `/api/prelom/okretanje`, probni list 1/2). `pitajOkretanje` = `#dij-okreni`, slika `okretanjeSlika()` (1.32.1: 3 koraka, zadnji ulaz L18050; označena ivica = dno stranice kad je `#p-ledja-180`, inače vrh); posle probnog lista `pitajRezultatOkretanja` (`#dij-rezultat`, 1.30.4) menja `#p-ledja-180` i `sacuvajApp()`. Zum: `PL.bezUklapanja` — ResizeObserver ne uklapa ponovo kad se samo pojavi/nestane `#pl-tekst`; od 1.30.8 `#pl-tekst[hidden]` je samo `visibility:hidden` (red uvek zauzima mesto), pa se platno ni ne pomera.
- Slike u PDF-u (1.32.3): `_slika_za` kešira umanjenu sliku (`_KES_SLIKA`, ključ id slike + krop + mera + filteri), `_za_pdf` daje neprovidnu kao JPEG q93 (mali PDF), providnu kao PNG sa maskom; ImageReader se pamti na slici (`_kp_pdf`).
- Štampa: PDF jednog tabaka → pymupdf 300 dpi → `odstampaj_listove` (kopije = broj tabaka, drajver); A3 kroz `format_papira=8`.

## Biblioteka — sklanjanje (1.16.0)

- „Skloni iz biblioteke“ (desni klik u drvetu, `meniFascikle`) upisuje punu putanju u `profili.json` → `app.sklonjene`; `/api/pregledaj` je preskače (`_sklonjene`, `_kljuc_puta` = normcase). Na disku se ništa ne dira. Vraćanje: Podešavanja → Biblioteka (`crtajSklonjene`, `/api/biblioteka/sklonjene` daje samo one ispod tekuće biblioteke, `/vrati`).

## Biblioteka — omiljene i nova fascikla (1.24.0)

- Omiljene: `profili.json` → `app.omiljene["*"]` = pune putanje, iste za sve delove (1.36.3, `SVI`, `_om_lista`: prvi put se prepiše Šoljin spisak, pa ostali bez duplikata; stari ključevi po delu ostaju neiskorišćeni). U drvetu putanja `@om-<ključ>/...` (ključ = sha1 normcase putanje, 10 znakova); `_unutar` je preusmeri kao `@desktop`, pa sve rute rade bez izmena. `/api/biblioteka/omiljene`, `/omiljena {put, dodaj}`; `/api/pregledaj` daje `omiljena` po fascikli. Pregledač: `granaZa(ime, put, nivo, omiljena)` (zvezdica `.zvezda`, `g.osvezi`), `postaviOmiljenu`, `novaFascikla` → `/api/biblioteka/nova_fascikla` (ne prepisuje postojeću, ime kroz `_bezbedno`).
- Prevlačenje (1.24.1): `vuciIzBiblioteke` stavlja `text/kosnica-bib` (slika nosi i `text/kosnica-put` za radni sto), `.grana` je cilj (`.cilj`), `/api/biblioteka/premesti {od, u}` = `shutil.move`, bez prepisivanja i bez premeštanja u samu sebe; `omiljene` i `sklonjene` se prepišu na novu putanju.
- 1.25.0: **brisanja nema** (1.24.2 izbačeno po Mirkovoj odluci; test je tada slučajno poslao ceo folder app u korpu jer je `@abs:` bez putanje bio `os.path.abspath("")`). Izmene diska samo u finalima: `_u_finalima` u `nova_fascikla`, `premesti`, `preimenuj`; pregledač `uFinalima(put)` (putanja bez `@`). `@abs:<puna putanja>` = bilo gde (prazno → ValueError, „C:“ → „C:/“); `/api/biblioteka/diskovi`, `.lnk` na Desktopu → `_lnk_cilj` (WScript.Shell). `_sistemska` krije skrivene/sistemske. „+“ (`/api/biblioteka/uvezi_fasciklu`) dodaje u omiljene. Čuvanje: `_cilj_cuvanja` traži `projekat` za novu pripremu, `/api/biblioteka/projekti`; `pitajNaziv(..., 'priprema')`. Preimenovanje upiše novo ime u `priprema.json`/`solja.json`/`prelom.json`.
- Prazan sto (1.25.0): `TEKUCA` počinje kao `undefined` → vraća se iz `localStorage` `kp-sto-<modul>`; `povuci` više ne bira prvu sliku iz reda; `/api/printer` koristi `_na_stolu()`.
- `biblioteka._postojeca`: priprema koje nema u korenu traži se po imenu u podfasciklama (jedinstveno), da „Sačuvaj“ radi i posle premeštanja u podfasciklu.
- Polja za broj u dve kolone (`.dvoje`): `minmax(0,1fr)` i `width:0` na `input` u `.kopije.korak` — inače `input` drži ~150 px najmanje širine i dugmad izlaze iz panela (1.24.0).

## Brendovi i drvo (1.26.0)

- `brendovi.py`: `pripremi(koren)` napravi `Ožiljak/Pozadine` (JPG A4 300 dpi) i `Ožiljak/Paterni` (PNG pločice 254 dpi = 10 px/mm) samo ako fascikla ne postoji; `poplocaj(izvor, w, h, RADNA)` pravi PNG strane 300 dpi (pločica u pravoj veličini po svom dpi), svaki put nov fajl (`<uuid>_patern_<ime>.png`) da brisanje jedne slike ne obriše drugu.
- `profili.json` → `app.brendovi` (zajedničko za sve delove); server `BREND = "@brend"` u `_unutar`, `_brendovi()` (poziva `pripremi`), `_moj_disk()` (`<disk>/My Drive`), `/api/biblioteka/diskovi` vraća i `moj_disk` i `brendovi`, `/api/biblioteka/patern {put, w, h}` → `_upisi`. Testovi: `helpers.fresh` postavlja `brendovi` u test fasciklu (inače bi se pravila u Documents).
- Pregledač: `crtajDrvo` (Brendovi → finali → omiljene → crta → `@pc` Ovaj računar, Desktop, My Drive), `napuniGranu('@pc')` crta `DISKOVI`; `granaZa(..., omiljena)`: `true` puna, `false` prazna na prelaz, `null` bez zvezdice (već u omiljenima), `'sistem'` providna. `naStoIzBiblioteke`: u editoru putanja čija fascikla sadrži „patern“ (1.28.1, ranije tačno ime) → `/api/biblioteka/patern` + `plDodajPozadinu`, sadrži „pozadin“ → `plDodajPozadinu` (pokrije `plW×plH`, `sendToBack`).

- Omiljeno (1.37.0): `OMILJENO = "@omiljeno"` u `_unutar` → `_omiljeno()` (`app.omiljeno`, prvi put `<My Drive>/Košnica Omiljeno` ili Documents, upiše se u profil); `/api/biblioteka/omiljena_slika` kopira u koren (`shutil.copy2`, „ (2)“ za isto ime drugog sadržaja); `/api/pregledaj` daje slici `omiljena` (ime+veličina u `_u_omiljenom()`; `None` unutar Omiljenog). Izmene diska: `_oblast()` = 'fin' | 'om', `_u_finalima` je true za obe, `premesti` samo unutar iste oblasti. Pregledač: `uFinalima` uključuje `@omiljeno/…`, `mozeNova`, `slikaUOmiljeno`, `.list .zvezda`; grana na vrhu `crtajDrvo` (`.omiljeno-f`). Testovi: `helpers.fresh` postavlja `omiljeno` u test fasciklu.
- 1.35.3: `crtajDrvo` gradi u odvojenom `div`-u i menja `#drvo` tek na kraju, samo ako je poslednji poziv (`DRVO_Z`); vraća false kad ga je pretekao noviji — inače dva istovremena poziva (uvoz fascikle + `focus`) nadovežu drvo dvaput.
- Osveži (1.30.0): `osveziDrvo` pamti `.grana.otvorena` po `data-put`, zove `crtajDrvo` (koji sad čeka `await g.onclick()` za otvorene grane) i redom ih otvara; `#osvezi-drvo`, F5, `window` focus (najviše na 5 s).

## Ukloni pozadinu (1.18.0)

- Kartica Boja se na ekranu zove **Slika** (iznutra i dalje `data-tab/data-pt="boja"`, `plBoja`).
- `/api/slika/<sid>/pozadina` `{ukloni}`: `ukloni_pozadinu` (rembg, model `isnet-general-use`, `U2NET_HOME` = `podaci/modeli`, uvoz tek pri prvom kliku, jedna sesija pod bravom) pravi novu radnu kopiju `<sid>_bez_pozadine_*.png`; slika dobija `original` (stara putanja), `putanja` pokazuje na PNG. Ostatak app već zna PNG sa providnošću (Ramić/Printer na belo kroz `_pozadina`, editor providno). Vrati = briše PNG, vraća `original`. Čišćenje pri startu i brisanje slike čuvaju/brišu i `original`. `_zaboravi_kes` čisti sve keševe slike.
- pythonw nema `sys.stderr`, a preuzimanje modela piše napredak → `ukloni_pozadinu` podmetne `os.devnull`.
- `/api/solja/slika` više nema `max-age`: ETag iz putanje i boje (`no-cache` + 304), jer se putanja menja bez promene adrese.

## Senka (1.19.0)

- Editor: `o.senka` = {boja, prov, x, y, zam} u mm (u `PL_PROPS`); `plPrimeniSenku` pravi `fabric.Shadow` sa `nonScaling` i `affectStroke` (pomak po platnu, ne okreće se sa elementom; blur = zam·PL_K). Posle `loadFromJSON` se ponovo primeni (`plPrimeniZakljucano`). `plIzvoz` šalje `senka`.
- Server: `prelom._senka` iscrta sam element (reportlab → pymupdf 150 dpi, providno), alfa → GaussianBlur(σ = zam/2) → boja·jačina·providnost elementa, spusti ispod elementa pomereno za x/y. Greška u senci ne kvari stranu.

## Leva kolona bez Nedavno (1.20.0)

- Nema spiska Nedavno: `RED`/`REDOSLED` ostaju kao pamćenje slika radnog stola (podešavanja, korpa i mesta Printera ih koriste po sid-u). `#red` ne postoji; `crtajRed` i dalje osvežava radni sto.
- Biblioteka → radni sto: `naStoIzBiblioteke(put, e?)` (klik ili prevlačenje `text/kosnica-put`) → `slikaIzBiblioteke` (`/api/otvori_iz_biblioteke`, ista putanja = isti sid sa svojim podešavanjima) → Ramić TEKUCA, Printer izabrano mesto (`SEL`), editor `plDodajSliku` / `spustiIzNedavno`.
- Red se pri startu potkresuje (`_potkresi_red`, `CUVAJ_U_REDU` = 80 po delu): najstarije slike koje se ne pominju u korpi, `solja.json`, `prelom.json` ni `profili.json`.
- Drvo (1.21.0): gore biblioteka dela (`_koren()`, na ekranu „fascikla sa finalima“), `hr.crta-drveta`, pa Desktop: putanja `@desktop/...` — `_unutar` je preusmeri na `_desktop()` (Windows: registar User Shell Folders, može biti OneDrive), pa sve rute biblioteke rade bez izmena. Sklanjanje radi i za slike. Okviri leve kolone: `.kutija` = `.spisak` + `.kutija-dno` (dugmad ispod spiska).

## Video šolje (1.20.0)

- 1.22.0: pre pravljenja `/api/solja/video/odrediste` otvara tkinter „Sačuvaj kao“ (`_izbor_fajla`, predlog `<dok.ime> - pregled.mp4`, `app.video_fascikla`), vraća ključ; `/api/solja/video?k=` piše na to mesto (bez ključa → `izlaz/`). Video se pravi kadar po kadar kroz **WebCodecs** (`sKodek`: avc1 High/Main/Baseline, 5 Mb/s) + `static/mp4-muxer.js` (5.2.2, MIT, `Mp4Muxer`), sa zamućenjem pokreta: 6 podkadrova u pola kadra (zatvarač 180°), prosek kroz `globalAlpha=1/(k+1)`. Bez H.264 u WebCodecs: rezerva `MediaRecorder` uživo, bez zamućenja. U Playwright-u sa swiftshaderom traje ~2 min (softverski GL); sa pravom grafikom mnogo brže.

- `S3.video` u `sSolja3d` (1.21.0: 10 s): šolja se crta u providan `WebGLRenderer` 1080×1080, pa se svaki kadar sklapa u platno `sklop` sa `sMmPapir` (milimetarski papir, boja mreže iz brend buka) i `sPotpis` (srce `#i-srce-oziljak` + Saira Stencil One preko `plUcitajFont`); snima se `sklop.captureStream(30)` + `MediaRecorder` (MP4 avc1, inače WebM), 6 s: kamera ide po sferi (azimut 2 kruga sa ubrzanjem, elevacija 4° → 30° → nazad, blag nagib i pomeranje cilja), prilaz 0–30 %; šolja stoji (`grupa.rotation` = π, 0); senka ispod šolje se doda samo za snimanje (1.20.1). Glavna petlja ne crta dok `S3.snima`. Server `/api/solja/video` čuva u `izlaz/`, pregledač otvara `/api/preuzmi`.

## Još nije urađeno

- Sadržaj dela **Magnet**.
- Šolja: prava mera šolje (Mirko meri), provera štampe i zapamćenog preseta na L8050.
- 1.41.1: pripreme se čuvaju kroz `biblioteka.upisi_json` (`.cuva` + fsync + `os.replace`, prethodna verzija `.rezerva`) i čitaju kroz `procitaj_json`. Prelom, Šolja i list Printera: `slike_u_pripremu` → `upisi_json` → `ocisti_slike` (briše samo ono što ne pominju ni zapis ni rezerva). Taj redosled ne menjati. Putanja iz zapisa ide kroz `u_pripremi`.
- 1.41.1: `_ne_staje(d)` je jedina provera da li magnet staje na list; svaka nova ruta koja menja ram, tabak ili kalibraciju zove nju pre `profili.sacuvaj`.
- 1.41.1: ruta ne vraća `str(e)` za nepoznat izuzetak nego `_greska(...)`. Korisnik vidi tekst samo ako je `ValueError` ili `RuntimeError` podignut u kodu app.
- `_unutar` ne zabranjuje simboličke linkove koji vode van biblioteke (QA 08.12, B-04 nije prenet): biblioteka namerno pregleda ceo disk (`@aps:`), a zabrana bi prekinula postojeće linkove.
