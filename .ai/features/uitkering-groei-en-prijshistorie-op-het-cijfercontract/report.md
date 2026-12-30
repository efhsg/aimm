# Uitkering, groei en prijshistorie op het cijfercontract · verslag

## Resultaat

De kaarten **Uitkering en kas**, **Vereiste groei** en **Prijs door de jaren** lezen elk cijfer met naam, formule, status, reden, toets,
voorbehoud en bron uit de analyse-uitkomst. Kaart, grafiek, cijferpakket, cijferlijst en openingsvraag gebruiken datzelfde cijfer. De kaarten
tonen dezelfde tekst en cijfers als op de startversie (`6ea63ef`), ook op 375 pixels.

In de cijferlijst staat bij een open cijfer de reden nu vooraan. Bij Micron over 2025 is dat bij het uitgekeerde deel van de kas de eerste regel.
De lijst noemt ook de periodecijfers en de open groeiregels die eerst alleen op de kaart stonden; zie [Toevoegingen](#toevoegingen).

## Hoe het werkt

- [uitkeringskaart.py](../../../backend/aimm/analyse/uitkeringskaart.py), [groeikaart.py](../../../backend/aimm/analyse/groeikaart.py) en
  [historiekaart.py](../../../backend/aimm/analyse/historiekaart.py) zetten elk cijfer in de vorm van
  [cijfer.py](../../../backend/aimm/analyse/cijfer.py). [kasvoorbehoud.py](../../../backend/aimm/analyse/kasvoorbehoud.py) schrijft wat een kas begrenst.
- Welke uitkeringsbedragen meetellen, beslist [uitkering.py](../../../backend/aimm/analyse/uitkering.py) eenmaal. De invoer van "kas min uitkering"
  noemt ze; de grafiek en de controle op dat verschil volgen die.
- [cijferregel.ts](../../../frontend/app/cijferregel.ts) beschrijft een regel met een bedrag eenmaal, voor de kaart en de cijferlijst.
- **De vorm heeft twee nieuwe velden.** `eis` is de rendementseis waarbij een groei geldt. `toets` zegt wat vaststaat als de groei naast de
  rente ligt, met de uitleg erbij.
- Analyseversie 48 en prijsversie 42: uitkomsten worden opnieuw berekend en eerdere gesprekken krijgen de bestaande melding.

**Aanname die nu nergens meer beslist:** de weergave mag naam, reden, toets, voorbehoud en de meetellende bedragen zelf samenstellen, en de
cijferlijst leest dat uit de weergave terug.

## Te beslissen door Erwin

**Schattingsmerk bij Ahold Delhaize over 2025.** Het kasrendement staat er als ≈ 7,52%, omdat het aantal aandelen geen peildatum heeft. De vereiste
groei die erop rust, staat er zonder `≈`: 0,4% bij een eis van 8%. Analyse merkt die groei alleen als schatting als de kas er een is, niet als de
beurswaarde er een is. Bij Shell heeft de beurswaarde hetzelfde voorbehoud. De startversie deed dit ook; volgens de spec is hier niets gewijzigd.
De cijferlijst noemt de reden nu wel bij elke groei.

## Ingevulde vorm

Micron 2025, uitgekeerd deel van de kas bij een bovengrens (de kas zelf: `waarde` 1668000000, `grens` hoogstens):

```json
{"periode": {"jaar": 2025, "eind": "2025-08-28"}, "eenheid": "%",
 "reden": "Van de kas staat alleen een bovengrens vast. Dat zij positief is, is niet bewezen; een percentage blijft daarom open.",
 "herkomst": {"formule": "uitgekeerd ÷ kas na leases en rente × 100%",
  "invoer": [{"naam": "uitgekeerd", "pad": ["som"]}, {"naam": "kas na leases en rente", "pad": ["kas"]}]}}
```

Ahold Delhaize, vereiste groei bij een eis van 10% met toets:

```json
{"begrip": "Vereiste groei per jaar", "voluit": "Vereiste groei per jaar bij een eis van 10%", "periode": {"jaren": [2021, 2022, 2023, 2024, 2025]},
 "basis": "op de gemiddelde kas", "waarde": "3.496690249657530458435829075", "eenheid": "%", "per": "jaar", "status": "berekend", "eis": 10,
 "voorbehoud": ["598 miljoen EUR aan niet in te delen ontvangsten over 2021–2025"],
 "toets": {"woorden": "Overschrijding onzeker",
  "uitleg": "Tellen de mogelijke extra ontvangsten bij de kas, dan kan de vereiste groei op of onder de rente liggen."}}
```

Ahold Delhaize, laagste, middelste en hoogste over 2021–2025. Elke waarde is een eigen cijfer; hier het eerste volledig:

```json
{"begrip": "Laagste", "voluit": "Laagste waarde aan het eind van de boekjaren", "periode": {"jaren": [2021, 2022, 2023, 2024, 2025]},
 "basis": "op de winst van het jaar zelf", "waarde": "10.56692913385826771653543307", "eenheid": "keer", "status": "berekend"}
```

| `basis` | Laagste | Middelste | Hoogste |
|---|---|---|---|
| op de winst van het jaar zelf | 10.5669… | 13.828 | 16.6031… |
| op de winst van het jaar ervoor | 10.2421… | 16.1752… | 23.1807… |

## Toevoegingen

Er is geen regel of cijfer weg. Over 5 en 10 jaar zijn de toevoegingen in de pakkettekst gelijk.

### Pakkettekst

| Aandeel | Periode en tekst |
|---|---|
| AD.AS | kas 2021, 2022, 2023, 2024 en 2025: 103, 115, 117, 125 en 138 miljoen EUR aan ontvangsten niet in te delen · "≈ van de beurswaarde: het aantal aandelen heeft geen peildatum." |
| ASML.AS | 2021–2023 "verschil hoogstens: bovengrens van de kas min alleen het deel van de uitkering dat vaststaat" · 2021–2023 "uitgekeerd deel van de kas open: van de kas staat alleen een bovengrens vast. Dat zij positief is, is niet bewezen; een percentage blijft daarom open" |
| DIS.US | kas 2025 en 2026: 75 en 73 miljoen USD aan ontvangsten niet in te delen |
| GOOGL.US | 2021–2025 "kas hoogstens: een andere investeringskasstroom kan aankopen van bedrijfsmiddelen bevatten" · kas 2021 "vóór aflossing van financiële leases" · kas 2021 en 2022: 541 en 1.589 miljoen USD aan ontvangsten niet in te delen · 2024–2025 "verschil hoogstens", tekst als bij ASML · 2021–2025 "uitgekeerd deel van de kas open", tekst als bij ASML |
| GPC.US | kas 2022 en 2025: 8,5 en 23,3 miljoen USD aan ontvangsten niet in te delen |
| MU.US | 2022–2026 "kas hoogstens", tekst als bij GOOGL · kas 2024–2026 "vóór aflossing van financiële leases" · 2022 en 2024–2026 "uitgekeerd deel van de kas open", tekst als bij ASML · 2023 "uitgekeerd deel van de kas open: de kas is nul of negatief. Een percentage is dan niet zinvol" |
| NFLX.US | 2021 "uitgekeerd deel van de kas open", tekst als bij MU 2023 |
| NKE.US | kas 2023 en 2025: 52 en 8 miljoen USD aan ontvangsten niet in te delen |
| SHELL.AS | kas 2021, 2022, 2023, 2024 en 2025: 2.928, 2.060, 4.269, 4.576 en 2.625 miljoen USD aan ontvangsten niet in te delen · "≈ van de beurswaarde", tekst als bij AD · 2020–2025 "winst per aandeel uit voortgezette activiteiten" |
| SLIGR.AS, TTE.PA, BAC.US | geen |

### Nieuwe cijfers in de cijferlijst

| Aandeel | Periode | Uitgekeerd deel van de kas | Uitgekeerd (miljoen) | Kas na leases en rente (miljoen) |
|---|---|---|---|---|
| AD.AS | 2021–2025 | 100% | 9.984 EUR | 9.940 EUR |
| ASML.AS | 2024–2025 | hoogstens 55% | hoogstens 11.453 EUR | 20.826 EUR |
| DIS.US | 2023–2026 | 63% | 21.295 USD | 33.942 USD |
| GOOGL.US | 2021–2025 | open: "In sommige jaren staat alleen een ondergrens van de uitkering vast en in andere alleen een bovengrens." | geen som op de kaart | geen som op de kaart |
| GPC.US | 2021–2025 | hoogstens 86% | hoogstens 3.575 USD | 4.147 USD |
| MU.US | 2022–2026 | open: alleen een bovengrens van de kas staat vast | 6.417 USD | hoogstens 57.537 USD |
| NFLX.US | 2022–2025 | minstens 86% | minstens 21.436 USD | 24.927 USD |
| NKE.US | 2022–2026 | 129% | 27.600 USD | 21.371 USD |
| SHELL.AS | 2021–2025 | ≈ 83% | 102.911 USD | ≈ 123.617 USD |
| TTE.PA | 2021–2025 | 77% | 75.979 USD | 99.036 USD |

Waar jaren buiten de som blijven, staat de reden bij het cijfer: ASML 2021–2023, Netflix 2021 en Disney 2022.

Open regels van Vereiste groei, met de reden vooraan:

- GOOGL.US en NKE.US: "Er is meer dan één soort aandelen. Het voorblad van het laatste 10-K meldt het aantal per soort aandelen."
- SLIGR.AS: "Kas na leases en rente 2024: Een niet ingedeelde investeringskasstroom kan ook ontvangen rente bevatten (in het jaarverslag over 2024)."
- MU.US, op de gemiddelde kas: "Er zijn geen 3 boekjaren met kas die vergelijkbaar is met 2026."

### Nieuwe toelichting bij bestaande cijfers in de cijferlijst

| Aandeel | Cijfer en periode | Tekst |
|---|---|---|
| AD, SHELL | vereiste groei, elke eis, laatste jaar en 2021–2025 | "≈ van de beurswaarde: het aantal aandelen heeft geen peildatum" |
| AD, ASML, DIS, GPC, MU, NFLX, SHELL, TTE | vereiste groei, elke eis met een bedrag, laatste jaar en gemiddelde kas (MU alleen 2026) | "De groei houdt voor altijd aan en de uitkering volgt de kas. Kortere, snellere groei vraagt een hoger percentage." |
| AD | vereiste groei bij 10%, 2021–2025 | "Tellen de mogelijke extra ontvangsten bij de kas, dan kan de vereiste groei op of onder de rente liggen." |
| ASML (8 cijfers), DIS (3), GPC (3), NFLX (5) | vereiste groei boven de rente | "Hier vraagt de koers meer dan blijvende groei kan leveren. Deze eenvoudige berekening volstaat dan niet." |
| SHELL, TTE | vereiste groei, elke eis | "Berekend op 28 december 2026; voor 29 december 2026 ontbreekt nog de wisselkoers." |
| SHELL | deel van de koers zonder groei, 2025 | "Dit is de winst uit voortgezette activiteiten." |
| SLIGR | eigen groei, 2021–2024, beide regels | "2020 ontbreekt in de jaarcijfers." |
| DIS, GOOGL, GPC, MU, NFLX, NKE | Prijs door de jaren, elk cijfer met een bedrag | "Het begin van deze notering is niet bevestigd; oudere koersen kunnen bij een voorganger horen." |

De reden bij de open eigen groei van de groepswinst van Disney en Micron (2022–2026) stond er als voorbehoud en staat nu vooraan als reden.
Laagste, middelste en hoogste hebben in de cijferlijst dezelfde tekst; het gesprek kan nu elk van de drie bedragen apart herkennen.

## Bewijs

Beide versies zijn berekend uit dezelfde kopie van de opgeslagen gegevens van 29 december 2026, voor alle twaalf aandelen van de bronproef.

| Vergelijking met de startversie | Uitkomst |
|---|---|
| Kaarten, ook Prijsmaatstaven, op drie breedtes | tekst en opbouw gelijk, op onzichtbare aanwijzers na |
| Opname op 375 pixels, AD.AS en SLIGR.AS, alle uitklapdelen open | even hoog. Sligro pixelgelijk; bij Ahold wijkt de letterranding van één tekstregel af, tekst en regelafbreking zijn gelijk |
| Cijferlijst over 5 en 10 jaar | geen cijfer weg; elk bestaand cijfer heeft dezelfde tekst en hetzelfde schattingsmerk |
| Openingsvraag, over 5 en 10 jaar | gelijk bij de elf ondernemingen. BAC.US toont deze kaarten niet |
| Analyse-uitkomst | Verdienkracht gelijk; bij Prijs wijzigen alleen de drie kaarten en de versie |
| Acceptatiewaarden van proef 1 t/m 6 | gelijk aan de spec |

**Proef in twee richtingen**, op alle drie de kaarten van AD.AS (56 cijfers), MU.US (53), SHELL.AS (56) en SLIGR.AS (46):

- *Weg*: 211 cijfers getoetst, geen enkel toont nog een weggehaald kenmerk.
- *Erbij*: 211 cijfers getoetst, elk toont de gewijzigde tekst.
- Buiten de telling blijven de vaste woorden "zoals gerapporteerd" bij een bronpost, en de actuele koers / winst in Prijs door de jaren, die buiten
  deze stap valt.

**Keuzeproef**, Micron 2026 met een bovengrens van de kas: alleen de meetellende bedragen gewijzigd in dividend. De grafiek toont dan "dividend 610 ·
inkoop 650" in plaats van "uitgekeerd 1.260", en de controle meldt dat de getallen niet aansluiten. De grens blijft gelijk.

**Oudere jaarcijfers**: bij AD.AS, MU.US en SLIGR.AS is elk veld dat deze kaarten gebruiken een keer overal weggelaten (55, 50 en 55 proeven). Geen
veld breekt Prijs af waar de startversie wel doorrekende.

**Controles**: de typecontrole van de frontend slaagt en de architectuurcontrole vindt geen schendingen. Van de drie backendtestbestanden rond Analyse en Prijs
slagen 198 tests. Eén kon hier niet draaien omdat zij een testdatabase nodig heeft
(`test_alleen_een_splitsingshistorie_van_na_de_koers_bevestigt_haar`). De overige backendtests zijn niet gedraaid. Drie bestaande tests van de
historie lezen de nieuwe vorm; hun verwachte waarden zijn gelijk. Er is geen test bij gekomen.

**Niet getoetst**: klikken in een draaiende app. De opnamen tonen de uitgevoerde HTML met de stijlbladen van het project.
