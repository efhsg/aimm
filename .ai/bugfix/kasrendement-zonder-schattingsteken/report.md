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

## Reparatie

**Oorzaak.** `prijs.py` bepaalde de reden naast de beurswaarde en gaf haar als los argument alleen aan de uitkering.

**Herstel.** De beurswaarde op de rekendag (`_op_rekendag`) draagt nu zelf de reden (`geschat`). Kasrendement en
uitkeringsrendement nemen haar daaruit over; het losse argument is vervallen. De prijsversie ging van 33 naar 34,
zodat een opgeslagen uitkomst opnieuw wordt berekend uit de opgeslagen gegevens, zonder bronvraag. Rapportage zet `≈`
bij het kasrendement via één functie (`rendementteken` in `kasmaat.ts`).

**Waar het kasrendement staat.** Alle plekken zijn op het scherm bekeken:

| Plek | Ahold Delhaize |
|---|---|
| Tegel Kasrendement | `≈ 7,5%` en `≈ 6,2%` gemiddeld, met de reden |
| Lijnen in de tegel Uitkeringsrendement | beide met `≈`; de reden staat in de tegel |
| Tabel met bedragen op Prijs | `≈ 7,46%` en `≈ 6,24%`, met de reden |
| Bedragen onder de kaart Vereiste groei | beide met `≈` en de reden |
| Vergelijking met Netflix | `≈` en reden bij Ahold Delhaize, niet bij Netflix |
| Cijferpakket | `≈ 7,5%` met de reden |
| Openingsvraag in de dialoog | `≈ 7,5%` met de reden |

De tabelrij van het uitkeringsrendement miste het teken en de reden ook en heeft ze nu. Is ook de kas geschat, zoals bij
Shell, dan staat dat er apart bij.

**Bewijs.** De twaalf opgeslagen aandelen van `main` (29 december 2026) zijn alleen-lezen gekopieerd naar de testomgeving en
daar opnieuw berekend met de gewone rekenroute. Elk veld is vergeleken met de opgeslagen uitkomst van versie 33:

- Ahold Delhaize, ASML, Shell en TotalEnergies: alleen de reden bij het kasrendement kwam erbij.
- Netflix, Disney, Genuine Parts, Micron, Alphabet, Nike en Bank of America: geen verschil, behalve het versienummer.
- Sligro: beide rendementen blijven open. De uitkomst bewaart nu wel de reden bij de beurswaarde; het scherm toont geen `≈`.
- Geen percentage of ander bedrag wijzigde.

De schermproef liep over Ahold Delhaize, ASML, Shell, TotalEnergies, Sligro en Netflix. Het bijwerken van de koers was
daarbij geblokkeerd. `scripts/check.sh` slaagt: 486 tests en de typecontrole. Er is geen test toegevoegd: beide
rendementen lezen de reden nu uit dezelfde beurswaarde.

**Andere uitkomsten op deze beurswaarde of dit aantal.**

| Uitkomst | Toont zij de schatting? |
|---|---|
| Tegel Beurswaarde | Ja, in woorden: "Aantal zonder peildatum", met de afwijking van het kwartaalcijfer |
| Vereiste groei (percentages) | Nee. `≈` staat er alleen als de kas is geschat |
| Beurswaarde voor het kas- en uitkeringsrendement (tabel, cijferpakket) | Nee, niet bij het bedrag zelf |
| Koers / boekwaarde (bank, verzekeraar) | Ja, in woorden |
| Rendement op de koers (bank, verzekeraar) | Niet bij het getal; de tegel Koers / boekwaarde noemt het wel |
| Waardering: schuld ÷ beurswaarde | Niet bij het getal; de grondslag noemt het aantal "zonder peildatum" |

De laatste drie rijen berusten op de code. Deze uitkomsten vallen buiten het gewenste gedrag en zijn niet gewijzigd.
Gesprekken met eerder vastgelegde cijfers houden de weergave zonder markering bij het kasrendement.
