# ATTEMPTS — šta je probano (R21)

Pre svakog predloga rešenja pročitaj ovo. Ono što je palo ne predlaže se ponovo bez novog razloga.
Format: datum / verzija — šta je probano → **radi / ne radi / delimično** — zašto.

- Nametanje kvaliteta štampe iz koda (`PrintQuality`) → **ne radi** (uvek 720); tip papira kroz `DocumentProperties` merge radi.
- Jedna kalibracija za sve štampače → **ne radi** (Epson L18050 ne štampa 1:1); kalibracija po štampaču.

- 11.12.2026 — Epsonov prozor (DocumentProperties, DM_IN_PROMPT) iz Flask niti sa `GetForegroundWindow()` (WebView2 prozor druge niti) kao vlasnikom: app se zamrzla pri izboru preseta. Rešenje 1.31.5: zaseban proces.
- 14.12.2026 — `o.initDimensions()` ne puni `__charBounds` kod Textbox-a (prelom računa `_measureWord`); treba `o.measureLine(i)`.
- 14.12.2026 — Epsonov prozor u zasebnom procesu bez vlasnika (1.31.5) otvorio se iza prozora app; Mirko ga nije video, posle 10 min timeout. Rešenje 1.33.3: nit koja ga drži TOPMOST.
