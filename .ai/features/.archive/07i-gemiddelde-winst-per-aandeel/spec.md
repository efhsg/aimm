# Stap 07i — Gemiddelde winst per aandeel van het laatste boekjaar

**Status:** accepted · stap 07i op de [roadmap](../../../../docs/roadmap.md) · herziet de noemer van
[07f](../07f-koers-tegenover-gemiddelde-winst/spec.md)

## Resultaat

**Hoeveel keer de gemiddelde winst van het bedrijf betaal ik, per aandeel dat ik nu koop?**

Het punt "gemiddeld" in de tegel koers / winst middelt nu de winst per aandeel van vijf jaren.
Koopt het bedrijf aandelen in, dan is de winst van eerdere jaren over meer aandelen verdeeld
dan er nu zijn. Het gemiddelde valt dan te laag uit en het getal te hoog. Bij uitgifte is het
omgekeerd. Het verschil met koers / winst op de jaarwinst mengt zo twee dingen: het winstniveau
en het aantal aandelen.

Na deze stap deelt AIMM de winst van elk jaar door het aantal aandelen van het laatste boekjaar.
Eén zin zegt hoeveel de winst van het laatste boekjaar afwijkt van de gemiddelde winst.

Bij Shell Amsterdam betaal ik op 23 december 2026 16,3 keer de winst over 2025. Op de gemiddelde
winst over 2021–2025 is dat ≈ 12,5 in plaats van 14,6. Het aantal aandelen daalde met ≈ 24%.
De winst over 2025 ligt ≈ 22,9% onder het gemiddelde. Dat was in de oude 14,6 nauwelijks te zien.

Dit berust op dezelfde begrippen voor winst en aantal aandelen als
[kaart 11](../11-kapitaalallocatie/spec.md). Normalisatie vult de gedeelde jaarcijfers
alleen aan met ontbrekende winsten voor gewone aandeelhouders uit de vergelijkende cijfers van
het volgende opgeslagen jaarverslag. Zo telt bij Sligro het verlies over 2020 mee. Bestaande
bedragen en de uitkomsten van Verdienkracht blijven gelijk.

De vondst komt uit het [kengetallenonderzoek](../../../../docs/onderzoek/fundamentele-kengetallen.md#82-welke-winst-in-de-noemer).

## Wat ik zie

De vorm van 07f blijft: een licht gevuld punt op de schaal van koers / winst en staven in de tegel
met de winst per aandeel. Dit verandert, met Shell Amsterdam als voorbeeld:

| Plaats | Nu | Na deze stap |
|---|---|---|
| Punt op de schaal | **14,6**, "gemiddeld 2021–2025" | **≈ 12,5**, "gemiddeld 2021–2025" |
| Staven per boekjaar | De gemelde winst per aandeel: 2,57 · 5,71 · 2,85 · 2,53 · 3,00 USD | De winst van elk jaar per aandeel van 2025: ≈ 3,38 · ≈ 7,12 · ≈ 3,26 · ≈ 2,71 · 3,00 USD |
| Streeplijn en regel erboven | "gemiddeld 3,33 over 2021–2025" | "gemiddeld ≈ 3,89 over 2021–2025, per aandeel van 2025" |
| Eén zin bij het punt | — | "De winst over 2025 ligt ≈ 22,9% onder het gemiddelde over 2021–2025." |

- **De naam van de tegel met de staven** zegt dat het om de winst per aandeel van het laatste
  boekjaar gaat. Bij een afgeleid aantal geeft de laatste staaf de gemelde winst per aandeel terug.
  Bij een gemeld aantal kan de deling door afronding iets afwijken.
- **Bekijk bedragen** toont per jaar de gemelde winst per aandeel, de winst voor aandeelhouders,
  het aantal aandelen van het laatste boekjaar en de deling, elk met **Herkomst**.
- **Status.** De statusregel noemt een afgeleid aantal. Bij onzekerheid over een vergoeding in
  een gebruikte winst of in het aantal geldt het voorbehoud van kaart 11 ook bij een gemeld
  aantal. De statusregel zegt dan "Een vergoeding op andere instrumenten is niet uitgesloten." De schatting gaat ervan
  uit dat er geen vergoeding afgaat. Elke uitkomst die op een schatting rust krijgt `≈`.
  Voor het percentage tellen alleen de gebruikte winsten. Voor afronding alleen blijft de grens
  van 07f gelden (meer dan 1% op de verhouding).
- **Het cijferpakket en de opdracht voor een specialist** bevatten hetzelfde punt, dezelfde zin en
  dezelfde status.

AIMM noemt het aandeel niet goedkoop of duur. Er komt geen kleur en geen tweede punt bij: het oude
gemiddelde verdwijnt van het scherm. De gemelde winst per aandeel blijft per jaar te vinden.

## Afspraken

Het venster van vijf boekjaren, de koers, de wisselkoers en de rekendatum volgen 07f.

- **Winst van een jaar.** De winst voor gewone aandeelhouders volgens kaart 11, uit het jaarverslag
  over dat jaar en anders het vergelijkende cijfer uit het volgende verslag, zoals de winst per
  aandeel in 07b.
- **Aantal aandelen.** Het gewogen gemiddelde aantal verwaterde aandelen van het laatste boekjaar
  moet op de aandelenbasis van de koers staan. Gebruik het rechtstreeks gemelde totaal van dat
  jaar en leid het alleen bij ontbreken af zoals in kaart 11. Of het beginjaar een totaal meldt,
  speelt hier geen rol.
- **Zelfde begrip.** De winst van een jaar telt alleen mee als zij over dezelfde activiteiten en
  aandelen gaat als de winst per aandeel van de tegel, en in dezelfde valuta staat. Een onzekere
  aandelenbasis van een ouder jaar sluit de totale winst niet uit. Het voorbehoud blijft bij de
  gemelde winst per aandeel in **Bekijk bedragen**.
- **Grenzen.** Toon "minstens" of "hoogstens" alleen als de richting voor die uitkomst vaststaat.
  Weeg de winsten en het aantal samen. Bij een vast aantal geeft een bovengrens aan de gemiddelde
  winst ook een bovengrens per aandeel en bij positieve winst een ondergrens voor koers / winst.
  Bij een afgeleid aantal werkt de laatste winst ook door in de noemer. Is de richting onzeker,
  toon een schatting met de reden. Het percentage vergelijkt de winsten rechtstreeks, zodat het
  aantal wegvalt.

| Situatie | Wat ik zie |
|---|---|
| De winst voor aandeelhouders ontbreekt ook in het volgende verslag | Dat jaar telt niet mee, met de reden. De statusregel noemt de winst of het verlies per aandeel als dat wel is gemeld |
| Het aantal aandelen van het laatste boekjaar is open | Het punt blijft open met de reden van kaart 11. De staven tonen de gemelde winst per aandeel, zonder streeplijn |
| Verlies in het laatste boekjaar | Het punt blijft staan als het aantal rechtstreeks is gemeld. Een afgeleid aantal is bij verlies open, zoals in kaart 11 |
| Minder dan drie jaren, een gemiddelde van nul of lager, banken en verzekeraars | Zoals 07f |

## Uitgangspunt

Volg de [architectuur](../../../../CLAUDE.md#architectuur). Normalisatie levert de winst voor
aandeelhouders en het aantal aandelen eenmaal per publicatie en periode. Prijs en kaart 11 gebruiken
dezelfde opgeslagen jaarcijfers. Analyse rekent en bewaart de uitkomst bij Prijs, Rapportage toont
haar. Openen haalt niets op. Er zijn geen regels per onderneming.

Volg het [ontwerp van AIMM](../../../../docs/ontwerp/design.md); de bouwer werkt het bij, ook de
schetsen van [Shell](../../../../docs/ontwerp/prijs-07c-07g/shell.html) en
[Netflix](../../../../docs/ontwerp/prijs-07c-07g/netflix.html). De bouwer beslist welke bewerking de
software nodig heeft.

## Bronproef

Berekend op 25 december 2026 uit de opgeslagen uitkomsten van Prijs en kaart 11 in de app op `main`,
met de daar bewaarde slotkoersen. De verandering van het aantal volgt kaart 11 over de periode.
De methode ernaast geldt voor het laatste jaar bij Prijs. Bij Alphabet meldt 2025 rechtstreeks
12.230 miljoen aandelen, ook al leidt kaart 11 het verloop vanaf 2021 af.

| Aandeel, koersdatum | Jaren | Op de jaarwinst | 07f nu | Na deze stap | Aantal aandelen over de jaren | Laatste winst tegenover het gemiddelde |
|---|---|---:|---:|---:|---|---:|
| Shell · Amsterdam, 23 december | 2021–2025 | 16,3 | 14,6 | ≈ 12,5 | ≈ −24,0%, afgeleid | ≈ −22,9% |
| Ahold Delhaize · Amsterdam, 24 december | 2021–2025 | 14,6 | 16,5 | ≈ 15,5 | ≈ −12,5%, afgeleid | ≈ +5,9% |
| Alphabet A · VS, 22 december | 2021–2025 | 26,8 | 41,6 | ≈ 40,1 | ≈ −9,8%, gemeld | ≈ +49,5% |
| Netflix · VS, 23 december | 2021–2025 | 25,6 | 41,3 | ≈ 40,5 | −4,6%, gemeld | ≈ +58,2% |
| Disney · VS, 22 december | 2022–2026 | 23,5 | 36,3 | ≈ 35,5 | −3,7%, gemeld | ≈ +51,0% |
| Micron · VS, 23 december | 2022–2026 | 10,4 | 45,3 | ≈ 45,4 | +1,9%, gemeld | ≈ +337% |

| Winst per aandeel van het laatste boekjaar | Per jaar | Gemiddeld |
|---|---|---:|
| Shell, USD | ≈ 3,38 · ≈ 7,12 · ≈ 3,26 · ≈ 2,71 · 3,00 | ≈ 3,892 |
| Ahold Delhaize, EUR | ≈ 2,48 · ≈ 2,81 · ≈ 2,07 · ≈ 1,95 · 2,50 | ≈ 2,362 |
| Netflix, USD | ≈ 1,18 · ≈ 1,03 · ≈ 1,24 · ≈ 2,01 · ≈ 2,53 | ≈ 1,598 |
| Micron, USD | ≈ 7,60 · ≈ −5,10 · ≈ 0,68 · ≈ 7,47 · ≈ 74,34 | ≈ 16,997 |

- **Shell.** Winst voor aandeelhouders 20.101 · 42.309 · 19.359 · 16.094 · 17.837 miljoen USD, gemiddeld
  23.140. Gedeeld door ≈ 5.945,7 miljoen aandelen over 2025 is dat 3,892 USD.
  45,725 EUR × 1,06728 / 3,892 = 12,5. De afronding van de gemelde winst per aandeel laat 12,52 tot 12,56 toe.
- **Ahold Delhaize.** 2.246 · 2.546 · 1.874 · 1.764 · 2.264 miljoen EUR, gemiddeld 2.139, gedeeld door
  ≈ 905,6 miljoen aandelen: 2,362 EUR. 36,52 / 2,362 = 15,5, met 15,43 tot 15,50 door afronding.
  Het onderzoek kwam buiten AIMM om op hetzelfde getal.
- **De zin klopt met de punten.** Bij Shell is 16,3 × (1 − 0,229) = 12,5.
- **Netflix, Disney en Micron.** In elk van de vijf genoemde boekjaren is het aantal gemeld en
  geeft Normalisatie de winst voor gewone aandeelhouders de status `onzeker` (leveringen
  `2d69fe4829c8`, `585e1b861b9b` en `5b69e88c830f`, respectievelijk). Het voorbehoud geldt
  dus voor alle vijf staven, het gemiddelde, het punt en het percentage.
- **Micron** gaf aandelen uit. Het verschil is klein, en het loopt de andere kant op.
- **Sligro.** In 07f telt 2020 mee met een verlies van 1,58 EUR per aandeel: ≈ 110 over 2020–2024.
  Het opgeslagen ESEF-verslag over 2021 (levering `20f46251510c`) meldt over 29 december 2019
  t/m 31 december 2020 −70 miljoen EUR voor aandeelhouders van de moeder
  (`ifrs-full:ProfitLossAttributableToOwnersOfParent`, feit `f17174`) en −1,58 EUR verwaterd
  per aandeel (`f17220`). Dit jaar ontbreekt in de resultaatreeks van kaart 11.
  De vijf bedragen −70 · 20 · 39 · 6 · 24 geven gemiddeld 3,8 miljoen EUR. Met ≈ 44,44 miljoen
  aandelen (24 / 0,54) is dat ≈ 0,0855 EUR per aandeel van 2024. Bij de voorbeeldkoers van
  9,13 EUR uit 07f geeft de deling 106,8 op één decimaal. Door de afronding van de winsten toont
  het scherm vanaf 100 geen decimaal, dus ≈ 107. Zonder het verlies zou het gemiddelde te gunstig zijn.
- **Niet beproefd:** een onderneming met verlies in het laatste boekjaar, een winst per aandeel uit
  alleen voortgezette activiteiten, een splitsing na het laatste boekjaar, en ASML, Nike en
  Genuine Parts, die geen opgeslagen prijs hebben.
- **Meerjarige winst voorspelt niet beter.** Volgens de samenvatting van
  [Gray en Vogel (2012)](https://api.openalex.org/works/doi:10.3905/jpm.2012.39.1.112) voegen meerjarige
  winstmaten weinig toe aan eenjarige bij latere rendementen. Het punt dient het begrip van één
  bedrijf, niet de selectie van aandelen.

## Acceptatietest eigenaar

Open de aandelen in **Mijn aandelen** en kies **Prijs**. De gemiddelde winst per aandeel en de zin
liggen vast in de broncache. Het punt beweegt mee met de koers.

1. **Shell.** De regel boven de staven zegt "gemiddeld ≈ 3,89 over 2021–2025, per aandeel van 2025".
   Ik zie vijf staven van 2,71 tot 7,12 USD en de zin over ≈ 22,9% onder het gemiddelde. Ik reken het
   punt na: koers × wisselkoers / 3,892. Bij de koers van 23 december is dat ≈ 12,5. De statusregel
   noemt het afgeleide aantal en de mogelijke vergoeding op andere instrumenten.
2. **Ahold Delhaize.** Gemiddeld ≈ 2,36 EUR per aandeel van 2025, en de winst over 2025 ligt ≈ 5,9%
   boven het gemiddelde. Bij 36,52 EUR is het punt ≈ 15,5. De status is dezelfde als bij Shell.
3. **Micron.** Gemiddeld ≈ 17,00 USD, met het verlies van 2023 als staaf onder de nullijn.
   Ondanks het gemelde aantal zie ik het voorbehoud over de vergoeding, ≈ 337% boven het
   gemiddelde en bij de koers van 23 december een punt van ≈ 45,4.
4. **Sligro.** Over 2020–2024 tellen alle vijf jaren mee. In **Bekijk bedragen** zie ik voor 2020
   −70 miljoen EUR. **Herkomst** wijst naar het vergelijkende cijfer in het verslag over 2021
   (`f17174`). Het gemiddelde is ≈ 0,09 EUR per aandeel van 2024. Bij 9,13 EUR zie ik ≈ 107
   en reken ik 9,13 / 0,0855 ≈ 106,8 na.
5. **Bekijk bedragen** bij Shell toont per jaar de gemelde winst per aandeel, de winst voor
   aandeelhouders, het aantal van 2025 en de deling. **Herkomst** opent de bronposten.
6. Het cijferpakket van Shell noemt ≈ 12,5 met dezelfde zin en hetzelfde voorbehoud. Nergens staat nog 14,6 als gemiddelde.
7. **ING.** De melding van 07, zoals nu.
8. Bekijk Prijs van Shell op een telefoon. Het punt houdt waarde en naam, elke staaf jaar en waarde.

Controleer met `sh scripts/vergelijk.sh <startcommit>` dat de jaarcijfers alleen zijn aangevuld
met ontbrekende vergelijkende winstbedragen. Bestaande bedragen en Verdienkracht blijven gelijk.
Bij Prijs veranderen alleen de gemiddelde winst en wat ervan afhangt.

## Buiten deze stap

- Correctie voor inflatie. Die vraagt een prijsindex als nieuwe bron.
- De winst bij de gemiddelde marge als tweede punt. Bij Ahold Delhaize geeft die 14,5 naast 14,6.
- Het aantal aandelen op de koersdatum.
- Tien jaar, en de historie van deze verhouding per boekjaareinde.
- De andere punten op de schaal, het kasrendement en kaart 11 zelf.
