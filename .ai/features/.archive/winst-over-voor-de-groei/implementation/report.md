# Bouwverslag: Bleef er winst over voor die groei?

## Resultaat

Op **Prijs** staat direct onder “Welke groei vraagt de koers?” de kaart **Bleef er winst over voor die groei?**
Zij toont per boekjaar wat van de moederwinst overbleef na dividend en inkoop, naast het extra kapitaal dat de
vereiste groei vraagt. De belegger wisselt tussen vier rendementen en twee kasbedragen. Bank- en
verzekeringsaandelen krijgen de kaart niet.

- Regel: [winstover.py](../../../../../backend/aimm/analyse/winstover.py). Zinnen en cijfers:
  [winstoverkaart.py](../../../../../backend/aimm/analyse/winstoverkaart.py). Beide zonder database of netwerk.
- Het kapitaal komt uit `eindkapitaal` in [zonderkas.py](../../../../../backend/aimm/analyse/zonderkas.py), de eigenaar van
  Rendement zonder kas.
- Scherm, cijferpakket en gesprek: [winstover.tsx](../../../../../frontend/app/winstover.tsx).
- `PRIJSVERSIE` ging van 43 naar 45. De prijsuitkomst wordt daardoor opnieuw berekend.
- Rekenkader, design.md, README en roadmap zijn aangevuld.

## Bewijs

**Invoer.** De opgeslagen jaarcijfers en prijsgegevens van de 17 aandelen met een prijsuitkomst in de app, alleen
gelezen, met de slotkoersen van eind december 2026. **Route.** `analyse.prijs(reeks, gegevens)` met de nieuwe code.

| Punt | Uitkomst (8%, kas laatste jaar, mln) |
|---|---|
| 1 Ahold Delhaize | 396 · 570 · −169 · −273 · 186, gemiddeld 142; vraagt ≈ 138,5; ≈ 3,5 over; genoeg in 2021, 2022 en 2025. 9%: ≈ 405, 263 te kort, alleen 2022. Gemiddelde kas: ≈ 471, 329 te kort, alleen 2022. Per 100 omzet 38, 35, 32, 32, 31 |
| 2 Genuine Parts | 2022 464–580, 2023 528–655, gemiddeld 159–283; vraagt minstens 552; 2022 en 2023 open, de rest te weinig; minstens 269 te kort |
| 3 Microsoft | vraagt minstens 30.792; 2022 en 2023 te weinig; 2024–2026, gemiddelde en verschil open |
| 4 Sligro | 2020 open, daarna hoogstens 20, 26, −18, 11; gemiddeld hoogstens 9,8; vraagt ≈ 42,6; 0 van 5, 1 open; minstens 32,9 te kort |
| 5 Shell | 2025: 17.837 − 8.472 − 13.879 = −4.514; ≈ 2.445 te kort; voorbehoud 2.625 staat erbij. 7% op de gemiddelde kas: bedrag 0, 2.558 over, 2021 en 2022 genoeg |
| 6 Samsung | wat overbleef met grenzen, de reden, geen lijn, oordeel of verschil |
| 7 Bank of America, ASR, NN | geen kaart |
| 9 Andere kaarten | elk bestaand veld van de prijsuitkomst is bij alle 17 aandelen gelijk aan de opgeslagen uitkomst, op `basis` met het versienummer na |

Ook ASML, Micron, Nike en Disney volgen de bedragen uit de spec.

**Scherm (punt 8).** In de eigen testomgeving, in de browser op 375 en 1280 pixels. Ahold Delhaize en Genuine Parts
met klaargezette jaarcijfers en echt opgehaalde koersen; Microsoft, Sligro, Shell, Samsung en Alphabet met hun
berekende uitkomst in het antwoord van de prijsroute van een ander aandeel, dus alleen als proef van de weergave. Geen van deze
pagina's schuift zijwaarts. Bij Ahold Delhaize staan alle acht uitkomsten in het cijferpakket, de openingsvraag en de
keuzelijst voor cijfers.

**Controles.** Typecontrole zonder fouten, architectuurcontrole zonder schendingen, backendtests: alle 572 geslaagd.
[test_winstover.py](../../../../../backend/tests/test_winstover.py) bewaakt met vereenvoudigde bedragen het oordeel bij een
ondergrens voor de groei (punt 3) en de grenzen door de dividendschuld (punt 2).

## Herstel na review 1

**Gedeelde aanname:** wat Analyse niet uitdrukkelijk meegeeft, volgt vanzelf uit de getallen of uit een ontbrekend veld. Zij besliste op deze plekken:

- **R1-F1, teken en betekenis uit de getallen:** de afrondingsmelding telde de delen zelf op, en de legenda las uit de staven dat meer was uitgekeerd dan
  de winst en dat alleen grenzen bekend waren.
- **R1-F2, elk jaarbedrag staat in de valuta van het laatste jaar:** de schaal, de staaf, het bedrag eronder en de beschrijving van de grafiek, de reden bij
  een open jaaroordeel, de bedragen bij “Dividendschuld” en de kop “per 100 EUR omzet”.
- **R1-F3, geen waarschuwing betekent niets te melden:** de status tegenover de rente onder de grafiek, ook als de rente zonder reden ontbreekt.

**Herstel.**

- **R1-F1:** Analyse levert bij elk vaststaand verschil de `optelling`, met het getekende totaal en zijn delen, en een `legenda` met alleen wat geldt.
  Rapportage toont beide. Het getoonde verschil en de afrondingsmelding komen uit hetzelfde saldo.
- **R1-F2:** Analyse merkt zo'n jaar eenmaal als andere valuta. Het gemiddelde, het jaaroordeel, de legenda en de grafiek volgen dat merk. Het bedrag blijft
  staan met zijn eigen valuta, zonder staaf. De dividendschuld noemt de valuta per jaar, en “per 100 EUR omzet” noemt alleen een valuta als elk jaar die heeft.
- **R1-F3:** `rentestatus` in [groeikaart.py](../../../../../backend/aimm/analyse/groeikaart.py) geeft bij elke berekende groei de status. Nieuw zijn “Niet meer dan
  de rente” met rente en datum, en “Niet getoetst” als de rente zonder reden ontbreekt. De kaart erboven blijft gelijk.

`PRIJSVERSIE` is nu 45, zodat een uitkomst van de vorige bouwversie niet blijft staan.

**Bewijs van het herstel.** Zelfde invoer en route als hierboven, met de vorige en de nieuwe code naast elkaar.

| Proef | Uitkomst |
|---|---|
| Ahold, 8% en 9% | saldo +3,515 en −263,415 mln EUR, gelijk aan het getoonde “over” en “te kort”; “Niet meer dan de rente”, 3,26% op 21 december 2026 |
| Ahold met moederwinst en uitkering van 2021 in USD (nagebootst) | 2021 toont 396 miljoen USD op een grijs vlak zonder staaf; het oordeel is open omdat “wat overbleef in USD staat en wat de groei vraagt in EUR”; gemiddelde 78,5 over 2022–2025 |
| Ahold zonder rente (nagebootst) | “Niet getoetst”, met de reden als die bekend is |
| Alle 14 kaarten | bedragen, verschillen, oordelen en tellingen gelijk aan de vorige versie |
| Alle 17 aandelen | elk ander veld van de prijsuitkomst gelijk aan de opgeslagen uitkomst |

De eerste drie proeven en Genuine Parts zijn ook in de browser bekeken op 375 en 1280 pixels, zonder zijwaarts schuiven.

## Keuzes en resterende punten

- **Canvas niet gelezen.** De pagina gaf hier alleen haar titel. De vorm volgt de spec en design.md.
- **Schatting.** `≈` staat alleen waar de bestaande analyse iets als schatting aanmerkt: Ahold Delhaize, Sligro en Shell.
  Bij ASML, Microsoft, Genuine Parts en Nike was `≈` in de spec afronding; daar staat het niet.
- **Bedrag nul.** Is de groei niet positief en de beurswaarde geschat, dan staat er “≈ 0”, omdat ook dat op de schatting rust.
- **Disney 2022** telt mee, al gaat de kas van dat jaar over voortgezette activiteiten: moederwinst, dividend en inkoop
  gaan elk jaar over de hele groep. Dat volgt de bronproef van de spec.
- **Grote bedragen op een telefoon.** Passen zij niet onder de staaf, dan staat de grafiek in miljarden of biljoenen. De
  legenda zegt dat; tegels en tabel blijven in miljoenen.
- **Niet beproefd:** een echte beurt met Codex of Claude. De testomgeving heeft geen aanmelding.
- Er was geen conflict met de architectuur.

<!-- promptmanager-loop-run-trace run=970 -->
## Runspoor AIMM #375

Dit runspoor vat het opgeslagen bewijs van AIMM #375 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #375
- Keten: `Implementation`
- Branch: `delivery/run-970-winst-over-voor-de-groei` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `c5b719fb06b3`, spec `7c3ce18373b3`

### Release

- Automatisch geaccepteerd op 2027-01-01 23:39:05 na een positieve acceptatieproef (item #16949) en het oordeel van de Supervisor (item #16957).
- Releasecommit: `05fff183d2d5`
- Mergecommit: `9a7bc8ddb048`
- Gedeployde commit: `9a7bc8ddb048`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `c5b719fb06b3`, spec `7c3ce18373b3`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `c5b719fb06b3`, spec `7c3ce18373b3`
- Opdracht `sh scripts/opslagcontrole.sh --bij-wijziging`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `c5b719fb06b3`, spec `7c3ce18373b3`
- Eerdere controlerondes: 1

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `3aa432c88ba1`, spec `7c3ce18373b3`, bevindingen: 3
  - hoog: Rapportage berekent voor de afrondingsmelding opnieuw het getekende verschil uit de delen en leidt uit de staafwaarden af dat meer is uitgekeerd dan de winst, terwijl CLAUDE.md deze berekening en betekenis aan Analyse toewijst en de dubbele berekening bovendien een afwijking tussen het opgeslagen v…
  - hoog: Bij een wisseling van verslagvaluta, nagebootst met de opgeslagen Ahold-cijfers door moederwinst en uitkering van 2021 beide in USD te zetten, sluit Analyse dat jaar terecht uit van het gemiddelde maar toont de grafiek vervolgens 396 miljoen USD als 396 miljoen EUR naast de groeikosten in EUR en ve…
  - middel: Bij Ahold Delhaize op 31 december 2026 ligt de standaardgroei van 0,48% onder de beschikbare tienjaarsrente van 3,26%, maar doordat \_voorbehoud alleen een aanwezige waarschuwing doorgeeft ontbreekt onder de grafiek de gevraagde status tegenover de rente en kan de belegger daar een geslaagde toets n…
  - Tegelijk met de controles (item #16925): controles green in 233 s, review in 99 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `c5b719fb06b3`, spec `7c3ce18373b3`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #16942): controles green in 192 s, review in 31 s

### Acceptatieproeven

- Versie `05fff183d2d5`: AKKOORD

### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
