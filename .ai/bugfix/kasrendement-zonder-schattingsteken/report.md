# Het kasrendement toont niet dat de beurswaarde een schatting is

## Symptoom en bronproef

Op **Prijs** delen het uitkeringsrendement en het kasrendement door dezelfde beurswaarde: koers maal
aantal aandelen. Heeft dat aantal geen peildatum, dan is de beurswaarde een schatting. Alleen het
uitkeringsrendement zegt dat, met `≈` en de reden "het aantal aandelen heeft geen peildatum".

Opgeslagen uitkomsten van Prijs op `main`, 29 december 2026:

| Aandeel | Aantal van | Peildatum | Uitkeringsrendement | Kasrendement |
|---|---|---|---|---|
| ASML (`ASML.AS`) | EODHD | nee | 1,70%, met reden | 2,29%, zonder reden |
| Ahold Delhaize (`AD.AS`) | EODHD | nee | 6,52%, met reden | 7,46%, zonder reden |
| Shell (`SHELL.AS`) | EODHD | nee | 8,14%, met reden | 6,01%, zonder reden |
| TotalEnergies (`TTE.PA`) | EODHD | nee | 8,60%, met reden | 5,64%, zonder reden |
| Netflix (`NFLX.US`) | SEC | ja | 3,44%, zonder reden | 3,57%, zonder reden |

**Oorzaak.** [prijs.py](../../../backend/aimm/analyse/prijs.py) bepaalt de reden eenmaal en geeft haar
alleen door aan de uitkering. Het kasrendement krijgt dezelfde beurswaarde zonder die reden.
Rapportage toont wat de analyse levert.

**Gevolg.** Twee getallen op dezelfde kaart rusten op dezelfde schatting en maar één zegt dat. Het
effect op het getal is klein: het aantal van EODHD week in de bronproef van
[stap 07](../../features/.archive/07-huidige-prijs/spec.md) hoogstens enkele procenten af van het
controlecijfer.

## Gewenst gedrag

Het kasrendement, over het laatste boekjaar en gemiddeld, draagt dezelfde markering en dezelfde
reden als het uitkeringsrendement wanneer het aantal aandelen geen peildatum heeft. Analyse beslist
dit; Rapportage toont het bij het getal en in het cijferpakket. Geen percentage wijzigt.

Heeft het aantal een peildatum, dan blijft het kasrendement zonder markering. Opgeslagen uitkomsten
krijgen de markering zonder nieuwe bronvraag.

Noem in het verslag welke andere uitkomsten op dezelfde beurswaarde rusten en of zij de schatting
al laten zien.

**Buiten dit rapport.** Het aantal aandelen uit XBRL met een peildatum is
[spec 07m](../../features/07m-aantal-aandelen-xbrl-eerst/spec.md).

## Acceptatie

1. Open Ahold Delhaize (`AD.AS`) op **Prijs**. Bij het kasrendement van het laatste boekjaar en bij
   het gemiddelde staat `≈`, met de reden dat het aantal aandelen geen peildatum heeft. Dezelfde reden
   staat bij het uitkeringsrendement.
2. Vergelijk de percentages met de startversie op dezelfde opgeslagen gegevens. Ze zijn gelijk.
3. Open Netflix (`NFLX.US`). Bij beide rendementen staat geen `≈`.
4. Kopieer de kaart met het kasrendement van Ahold Delhaize. Het cijferpakket noemt de schatting ook.
