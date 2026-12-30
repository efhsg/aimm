# Uitkering, groei en prijshistorie op het cijfercontract · verslag

## Resultaat

De kaarten **Uitkering en kas**, **Vereiste groei** en **Prijs door de jaren** lezen elk cijfer met naam, formule, status, reden, toets,
voorbehoud en bron uit de analyse-uitkomst. Kaart, grafiek, cijferpakket, cijferlijst en openingsvraag gebruiken datzelfde cijfer. De kaarten
tonen dezelfde bedragen, grenzen en redenen als op de startversie (`6ea63ef`), ook op 375 pixels. Eén ding is nieuw: de grafiek van Uitkering en
kas zet een bedrag dat niet van de kas afgaat tussen haakjes, met een regel uitleg in de legenda. Dat gebeurt bij ASML 2021–2023, Alphabet 2021, 2024
en 2025, en Netflix 2021–2025. De beschrijving voor een schermlezer, die ook in de pakkettekst staat, zegt daar "telt niet mee".

In de cijferlijst staat bij een open cijfer de reden nu vooraan. Bij Micron over 2025 is dat bij het uitgekeerde deel van de kas de eerste regel.
De lijst noemt ook de periodecijfers en de open groeiregels die eerst alleen op de kaart stonden; zie [Toevoegingen](#toevoegingen).

## Hoe het werkt

- [uitkeringskaart.py](../../../../backend/aimm/analyse/uitkeringskaart.py), [groeikaart.py](../../../../backend/aimm/analyse/groeikaart.py) en
  [historiekaart.py](../../../../backend/aimm/analyse/historiekaart.py) zetten elk cijfer in de vorm van
  [cijfer.py](../../../../backend/aimm/analyse/cijfer.py). [kasvoorbehoud.py](../../../../backend/aimm/analyse/kasvoorbehoud.py) schrijft wat een kas begrenst.
- Welke uitkeringsbedragen meetellen, beslist [uitkering.py](../../../../backend/aimm/analyse/uitkering.py) eenmaal. De invoer van "kas min uitkering"
  noemt ze met hun teken. Teken 0 betekent, zoals al bij de bronposten: telt niet mee. De grafiek, de controle en de cijferlijst lezen alleen die invoer.
- [cijferregel.ts](../../../../frontend/app/cijferregel.ts) beschrijft een regel met een bedrag eenmaal, voor de kaart en de cijferlijst.
- **De vorm heeft twee nieuwe velden.** `eis` is de rendementseis waarbij een groei geldt. `toets` zegt wat vaststaat als de groei naast de
  rente ligt, met de uitleg erbij.
- Analyseversie 50 en prijsversie 42: uitkomsten worden opnieuw berekend en eerdere gesprekken krijgen de bestaande melding.

## Aannames die niet klopten

| Aanname | Waar zij besliste | Nu |
|---|---|---|
| De weergave mag naam, reden, toets en voorbehoud zelf samenstellen, en de cijferlijst leest dat uit de weergave terug | De drie kaarten en hun lezers | Elk komt uit de uitkomst |
| Kas min uitkering volgt altijd uit de totale uitkering | De invoer in de cijferlijst; de grafiek koos zelf dividend en inkoop zodra de som niet telde | Beide volgen de invoer van het verschil. Wat niet meetelt, staat in de cijferlijst als "Telt niet mee", met bedrag of "open" en de reden (R1-F1) |
| Met dezelfde bedragen laat de grafiek ook dezelfde keuze zien | De grafiek en haar beschrijving namen uit de invoer alleen de bedragen en niet het teken; controle en cijferlijst wel | Alle vier lezen het teken. Teken 0 staat tussen haakjes en in de beschrijving als "telt niet mee" (R3-F1) |
| Een uitleg mag naast het cijfer nog eens als losse tekst in de uitkomst staan | De uitleg van de rentetoets; ook de aanname, de terugval van de wisselkoers en "niet getoetst" bij Vereiste groei, de uitgesloten jaren bij Uitkering en kas en het onbevestigde begin bij Prijs door de jaren | Elke uitleg staat eenmaal in de uitkomst. Die van de toets staat bij het cijfer; wat voor alle cijfers geldt, staat bij de kaart of de periode (R1-F2) |
| Alleen de uitkering en haar verhouding hebben uitgesloten jaren | De cijferlijst bij de periodekas | De uitleg hoort bij de periode en geldt voor alle drie de cijfers (R1-F3) |
| Een bron heeft altijd een naam, regels en een ophaaltijd | Bekijk bedragen en de bronregel van Vereiste groei; de gedeelde bronvermelding in [bronnen.tsx](../../../../frontend/app/bronnen.tsx) | Alleen wat er is, komt in beeld; het percentage blijft staan (R1-F4) |
| Verdienkracht en Prijs worden samen onleesbaar zodra de analyseversie stijgt | `leesbaar` in [analyse](../../../../backend/aimm/analyse/__init__.py), en via `_bewaarde_analyse` ook `_prijsbasis` in [app.py](../../../../backend/aimm/app.py): zonder leesbare Verdienkracht gaf zij Prijs geen jaarreeks | Analyse kent per uitkomst een eigen grens: Verdienkracht vanaf 49, Prijs vanaf 50. Deze stap wijzigt alleen de vorm van Prijs (R5-F1) |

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

Ook nieuw: "(telt niet mee)" achter het dividend in de beschrijving van de grafiek, bij ASML 2021–2023, GOOGL 2021, 2024 en 2025 en NFLX 2021–2025.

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

Waar jaren buiten de som blijven, staat de reden bij alle drie de cijfers: ASML 2021–2023, Netflix 2021 en Disney 2022.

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

Bij "Kas min uitkering" noemt de toelichting de bedragen die echt meetellen, in plaats van de totale uitkering. De waarden zijn gelijk.

| Aandeel en jaar | Was "Uit Uitgekeerd" | Nu "Uit Betaalde inkoop" | Nu "Telt niet mee: Betaald dividend" |
|---|---|---|---|
| ASML 2021 | hoogstens 9.928,6 miljoen EUR | 8.560,3 | hoogstens 1.368,3 |
| ASML 2022 en 2023 | hoogstens 7.199,5 en 3.348,3 miljoen EUR | 4.639,7 en 1.000 | hoogstens 2.559,8 en 2.348,3 |
| GOOGL 2024 en 2025 | hoogstens 69.585 en 55.758 miljoen USD | 62.222 en 45.709 | hoogstens 7.363 en 10.049 |
| GOOGL 2021, NFLX 2021–2025 | minstens, gelijk aan de inkoop | gelijk bedrag | open, met de reden |

Bij Sligro 2020–2024 is dit verschil open. Daar noemt de toelichting dividend en inkoop rechtstreeks, elk met de eigen reden.

De reden bij de open eigen groei van de groepswinst van Disney en Micron (2022–2026) stond er als voorbehoud en staat nu vooraan als reden.
Laagste, middelste en hoogste hebben in de cijferlijst dezelfde tekst; het gesprek kan nu elk van de drie bedragen apart herkennen.

## Samenvoeging met main (`086e7d0`)

`main` legt nu per jaarbedrag vast waarom een boekjaar beperkt vergelijkbaar is, zoals een jaar van 53 weken, en toont dat op alle kaarten. Dat voorbehoud
staat voor dividend, inkoop en koers / winst aan een jaareinde in het cijfer zelf. De drie kaarten lezen het daar, net als hun andere kenmerken.

- De cijferlijst geeft elke voorbehoudzin een eigen regel, zoals `main` dat doet. Eerder stonden zij met puntkomma's in één regel.
- Beide kanten hadden de analyseversie verhoogd (48 en 49). De samengevoegde uitkomst heeft versie 50.
- Vergeleken met `086e7d0`, op dezelfde opgeslagen jaarcijfers en koersgegevens van 30 december 2026, voor twaalf aandelen over 5 en 10 jaar:
  - de tekst van elke kaart is gelijk, in schermvorm op één breedte; van de pakkettekst is geen regel weg;
  - geen cijfer weg, elk bestaand cijfer heeft dezelfde tekst en hetzelfde schattingsmerk, en geen grens op de vergelijkbaarheid ontbreekt;
  - verdwenen toelichting staat alleen bij "Kas min uitkering" en bij de open eigen groei van Disney en Micron. Beide staan onder [Toevoegingen](#toevoegingen).
- Disney over 2026: betaald dividend 2.634 miljoen USD draagt in de cijferlijst "Beperkt vergelijkbaar: 2026 telt 53 weken, een gangbaar boekjaar 52."

De openingsvraag en de proef in twee richtingen zijn na de samenvoeging niet opnieuw gedaan. Hun bewijs hieronder is van daarvoor. De opnamen op 375
pixels zijn wel opnieuw gemaakt; zie de keuzeproef.

## Bewijs

Beide versies zijn berekend uit dezelfde kopie van de opgeslagen gegevens van 29 december 2026, voor alle twaalf aandelen van de bronproef.

| Vergelijking met de startversie | Uitkomst |
|---|---|
| Kaarten, ook Prijsmaatstaven, op drie breedtes | tekst en opbouw gelijk, op onzichtbare aanwijzers na; van vóór de haakjes in de grafiek |
| Opname op 375 pixels, AD.AS en SLIGR.AS, alle uitklapdelen open | even hoog. Sligro pixelgelijk; bij Ahold wijkt de letterranding van één tekstregel af, tekst en regelafbreking zijn gelijk |
| Cijferlijst over 5 en 10 jaar | geen cijfer weg; elk bestaand cijfer heeft dezelfde tekst en hetzelfde schattingsmerk |
| Openingsvraag, over 5 en 10 jaar | gelijk bij de elf ondernemingen. BAC.US toont deze kaarten niet |
| Analyse-uitkomst | Verdienkracht gelijk; bij Prijs wijzigen alleen de drie kaarten en de versie |
| Acceptatiewaarden van proef 1 t/m 6 | gelijk aan de spec |

**Proef in twee richtingen**, op alle drie de kaarten van AD.AS (56 cijfers), MU.US (53), SHELL.AS (56) en SLIGR.AS (46):

- *Weg*: 211 cijfers getoetst, geen enkel toont nog een weggehaald kenmerk.
- *Erbij*: 211 cijfers getoetst, elk toont de gewijzigde tekst.
- *Elk kenmerk afzonderlijk*, zoals alleen de toets, alleen het voorbehoud of alleen de bronnen: 295 proeven over kaart, pakkettekst, cijferlijst en
  openingsvraag. Van reden, toets, uitleg, voorbehoud, status en bron blijft geen oude tekst staan.
- Wat overblijft: namen die ook in een andere naam voorkomen, en bij Shell "afgeleid uit toelichting". Dat is het eigen voorbehoud van de
  groei, naast de opbouw van de kas zelf. Buiten de telling blijven de vaste woorden "zoals gerapporteerd" en de actuele koers / winst in Prijs
  door de jaren, die buiten deze stap valt.
- Zonder peildatum valt de kaart Vereiste groei uit. Analyse levert die dag altijd bij een koers of rente; er is niets voor gebouwd.

**Herstel, elk met de oorspronkelijke fout**

- *ASML en Alphabet*: 9.966,9 − 8.560,3 = 1.406,6 miljoen EUR (2021) en 71.278 − 45.709 = 25.569 miljoen USD (2025), allebei hoogstens. De
  invoer in de cijferlijst telt nu op tot het getoonde verschil.
- *Periodekas ASML*: bij 20.826 miljoen EUR over 2024–2025 staat waarom 2021, 2022 en 2023 apart staan. Netflix en Disney volgen dezelfde regel.
- *Toets bij Ahold*, 10% op de gemiddelde kas: verwijderd bij alleen dat cijfer verdwijnen woorden en uitleg uit kaart, pakkettekst en cijferlijst.
  Gewijzigd tonen ze alle drie alleen de nieuwe tekst.
- *Rentebron bij Ahold* verwijderd: "Rente · 3,26% op 21 december 2026" blijft staan, zonder bronvermelding. Zonder ophaaltijd vervalt alleen die.

**Keuzeproef** (R3-F1), gegevens van 30 december 2026, in de browser op 375 pixels. Alleen de tekens in de invoer van "kas min uitkering" zijn
gewijzigd; bedragen, grenzen en het berekende verschil blijven gelijk. Vóór dit herstel toonde de grafiek bij ASML in beide gevallen hetzelfde.

| Geval | Grafiek | Beschrijving | Controle | Cijferlijst |
|---|---|---|---|---|
| ASML 2021, zoals Analyse levert | (dividend ≤ 1.368) · inkoop 8.560 | dividend ≤ 1.368 (telt niet mee), inkoop 8.560 | alleen 1 miljoen EUR afronding | "Telt niet mee": dividend |
| ASML 2021–2023, dividend telt mee | dividend ≤ 1.368 · inkoop 8.560 | dividend ≤ 1.368, inkoop 8.560 | sluit niet, tot 2.560 miljoen EUR | "Uit": dividend en inkoop |
| Micron 2026, zoals Analyse levert | uitgekeerd 1.260 | uitgekeerd 1.260 | sluit | "Uit": uitgekeerd |
| Micron 2026, alleen dividend telt | dividend 610 · (inkoop 650) | dividend 610, inkoop 650 (telt niet mee) | sluit niet, 650 miljoen USD | "Uit": dividend; "Telt niet mee": inkoop |

ASML 2022 en 2023 volgen 2021: (dividend ≤ 2.560) en (dividend ≤ 2.348). Alle tekst blijft binnen de grafiek. De drie kaarten van Ahold en Sligro
zijn pixelgelijk aan de versie vóór dit herstel. Vergeleken met de startversie staat er alleen de regel over 53 weken bij, die met `main` meekwam.
De opnamen tonen de uitgevoerde HTML met de stijlbladen van het project, niet een draaiende app.

**Versieovergang** (R5-F1), in een losse database met de opgeslagen jaarcijfers en koersgegevens van Ahold en Micron. Versie 49 berekende en bewaarde
beide uitkomsten met publicatiekeuze 163. Daarna opende versie 50 het aandeel terwijl elk bronbestand een leesfout gaf.

| Geval | Vóór dit herstel | Nu |
|---|---|---|
| Ongewijzigde jaarreeks | drie kaarten zonder cijfers, geen Verdienkracht | Verdienkracht 49 blijft staan met de melding; Prijs is opnieuw berekend |
| Vier oudere velden ontbreken (`bevestiging`, `uitleg`, `mogelijk`, `weken`) | idem | dezelfde gecontroleerde cijfers als in de regel hierboven |
| Jaarreeks heeft een andere ophaaltijd dan Verdienkracht | geblokkeerd | Verdienkracht 49 blijft staan; de drie kaarten blijven geblokkeerd |

- *Ahold*: uitgekeerd 2.078 van 2.378 miljoen EUR kas over 2025 (87,4%), groei 0,4% bij een eis van 8%, historie 10,6 / 13,8 / 16,6 keer.
- *Micron*: uitgekeerd 522 miljoen USD over 2025, kas hoogstens 1.668, het percentage open zoals eerder.
- *Grens*: bij een afwijkende jaarreeks blijft ook de oude Prijs van versie 49 niet staan, omdat de kaarten die vorm niet meer lezen.

**Oudere jaarcijfers**: bij AD.AS, MU.US en SLIGR.AS is elk veld dat deze kaarten gebruiken een keer overal weggelaten (55, 50 en 55 proeven). Geen
veld breekt Prijs af waar de startversie wel doorrekende. Deze proef is van vóór het herstel, dat geen velden van de jaarcijfers raakt.

**Controles**: alle 501 backendtests slagen, ook die met een testdatabase, en de architectuurcontrole vindt geen schendingen. De typecontrole van de
frontend slaagde vóór het herstel van R5-F1, dat geen frontend raakt. Drie bestaande tests van de historie lezen de nieuwe vorm; hun verwachte waarden
zijn gelijk. Er is geen test bij gekomen. De bestaande test op de opslagfout toetst nu ook dat Verdienkracht leesbaar blijft als alleen de vorm van Prijs
wijzigt.

**Niet getoetst**: klikken in een draaiende app. De opnamen tonen de uitgevoerde HTML met de stijlbladen van het project.
