# ATTEMPTS — šta je probano (R21)

Pre svakog predloga rešenja pročitaj ovo. Ono što je palo ne predlaže se ponovo bez novog razloga.
Format: datum / verzija — šta je probano → **radi / ne radi / delimično** — zašto.

- Nametanje kvaliteta štampe iz koda (`PrintQuality`) → **ne radi** (uvek 720); tip papira kroz `DocumentProperties` merge radi.
- Jedna kalibracija za sve štampače → **ne radi** (Epson L18050 ne štampa 1:1); kalibracija po štampaču.
- 05.12.2026 / 1.5.0 — restart posle ažuriranja čekao da `/health` ućuti (connect_ex, do 30 s) → **ne radi**: stari server koji ne pusti port ostaje živ, novi pada na „port zauzet“ (QA PR5); zamenjeno bind probom do 15 s + gašenje starog pid-a (1.5.1).
- 05.12.2026 / 1.5.0 — `priprema.json` upisan direktno, stari `izvor.*` brisan pre kopiranja novog → **ne radi**: prekid upisa ostavi pola fajla, priprema nestane iz spiska (QA PR2/L9); 1.5.1 `.cuva` + `os.replace` + `.rezerva`.
