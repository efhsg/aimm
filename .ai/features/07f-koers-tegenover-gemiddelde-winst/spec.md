# Stap 07f — Koers tegenover gemiddelde winst

**Status:** draft · Na [07d](../.archive/07d-winst-sinds-het-jaarverslag/spec.md).

## Resultaat

**Hoeveel keer de gemiddelde winst van de laatste jaren betaal ik?**

Koers / winst van [stap 07](../.archive/07-huidige-prijs/spec.md) rust op één jaarwinst.
Bij een bedrijf waarvan de winst sterk wisselt, zegt één jaar weinig. Na deze stap zie ik op
**Prijs** in de tegel koers / winst een punt erbij: de koers gedeeld door de gemiddelde winst
per aandeel over de laatste vijf boekjaren. Ik zie de jaren, het gemiddelde en de laagste en
hoogste jaarwinst.

Bij Shell Amsterdam betaal ik op 21 december 2026 15,9 keer de winst over 2025. Tegenover de
gemiddelde winst over 2021–2025 van 3,33 USD is dat 14,3. De jaarwinst lag tussen 2,53 en 5,71 USD.
Ik zie dat de winst over 2025 iets onder het gemiddelde ligt, vooral door het topjaar 2022,
en dat beide getallen dicht bij elkaar liggen.

Het gemiddelde zegt niet wat het bedrijf gaat verdienen. Bij een groeiend bedrijf ligt het
onder de laatste winst en is het getal hoger: bij Netflix ≈ 40,2 tegenover 24,9. Dat is groei,
geen dure koers. Er komt geen oordeel en geen kleur bij.
De bouwer beslist welke bewerking de software nodig heeft.

## Uitgangspunt

Deze stap gebruikt alleen wat 07, 07a en 07b al bewaren: de koers met rekendatum en
wisselkoers, de winst per aandeel per boekjaar en de aandelenbasis. Er komt geen bron en
geen opvraag bij. De andere tegels, de punten van 07b en 07c en de twaalfmaandswinst van
[07d](../.archive/07d-winst-sinds-het-jaarverslag/spec.md) blijven gelijk.

De methode is een vereenvoudiging van de bekende koers-winstverhouding over tien jaar met
inflatiecorrectie. AIMM heeft bij Europese ondernemingen zelden tien jaar XBRL-cijfers.
Vijf jaar zonder correctie is voor elk aandeel in AIMM dezelfde, herleidbare maat.

## Weergave

Het [ontwerp voor Prijs na 07c–07g](../../../docs/ontwerp/prijs-07c-07g/design.md) toont deze stap
in de [schets voor Shell](../../../docs/ontwerp/prijs-07c-07g/shell.html), samen met de andere stappen.
Erwin koos daarin op 23 december 2026 de brede tegel voor koers / winst. De tekst hieronder volgt die keuze.

Volg het [ontwerp van AIMM](../../../docs/ontwerp/design.md), vooral de
[opbouw van een tegel](../../../docs/ontwerp/design.md#opbouw-van-een-tegel) en
[onzekerheid](../../../docs/ontwerp/design.md#6-onzekerheid). De bouwer werkt dat ontwerp bij.

Er komt geen eigen tegel. Met Shell Amsterdam als voorbeeld:

| Plaats | Inhoud |
|---|---|
| Schaal in de tegel koers / winst | Een licht gevuld punt met **14,3** erboven en "gemiddeld 2021–2025" eronder |
| Tegel "Verwaterde winst per aandeel" | Eén staaf per boekjaar met zijn waarde, en een streeplijn voor het gemiddelde over de jaren die meetellen. Boven de grafiek staat "gemiddeld 3,33 over 2021–2025" |

De staven vervangen in die tegel het grote getal van het laatste boekjaar en de regel over het jaar ervoor.
Het vlak met de tussentijdse winst van 07d blijft ernaast staan. De naam van de tegel koers / winst telt
de punten die er staan: bij Shell "Koers / winst, op drie winsten".

**Teken `≈`.** Een uitkomst krijgt `≈` als een meetellend jaar voor een splitsing is omgerekend, zoals bij Netflix,
of als de afronding van de gemelde winst haar meer dan 1% kan veranderen, zoals bij Sligro. De statusregel
legt per punt uit waarom, naast de uitleg bij de twaalfmaandswinst.

Ontbreekt een jaar, dan noemt het punt de jaren die meetellen, zoals "2021–2023 en 2025".
Een verliesjaar telt mee en staat in de statusregel van de tegel winst per aandeel:
"met het verlies van 2020". Is de uitkomst open of "Niet zinvol", dan ontbreekt het punt en
noemt de statusregel van de tegel koers / winst de reden.

**Bekijk bedragen** toont per jaar de winst per aandeel met haar **Herkomst**, een omrekening
naar de aandelenbasis van vandaag, het gemiddelde, de koers, de wisselkoers en de uitkomst.

## Methode

**Jaren.** Neem de laatste vijf boekjaren waarvan AIMM de winst per aandeel kent, tot en met
het boekjaar van de tegel koers / winst. Bij minder dan drie jaren blijft de uitkomst open.

**Winst per jaar.** Gebruik per boekjaar de verwaterde winst per aandeel volgens 07b: het
bedrag uit het jaarverslag over dat jaar en anders het vergelijkende cijfer uit het volgende
verslag. Een verlies telt mee met zijn teken.

**Eén aandelenbasis.** Zet elk jaar om naar de aandelenbasis van de koers van vandaag, met de
splitsingen die 07b kent. Is de basis van een jaar onzeker, dan valt dat jaar af met de reden.

**Gemiddelde.** Het rekenkundig gemiddelde van de jaren die meetellen. Hier past het
gemiddelde wel: het doel is juist om goede en slechte jaren samen te nemen.

**Koers / gemiddelde winst.** Deel de koers van 07 door het gemiddelde, met dezelfde
rekendatum en wisselkoers als koers / winst. Is het gemiddelde nul of negatief, dan is de
uitkomst "Niet zinvol", met het gemiddelde erbij.

**Plaats.** Volg de [architectuur](../../../CLAUDE.md#architectuur). Analyse rekent en bewaart
de uitkomst bij Prijs, Rapportage toont. Openen haalt niets op en verandert Verdienkracht niet.

## Wanneer een uitkomst open blijft

| Situatie | Wat ik zie |
|---|---|
| Minder dan drie jaren met winst per aandeel | Open, met de jaren die er wel zijn |
| Aandelenbasis van een jaar onzeker | Dat jaar telt niet mee, met de reden. De rest blijft staan vanaf drie jaren |
| Gemiddelde winst nul of negatief | "Niet zinvol", met het gemiddelde verlies per aandeel |
| Wisselkoers van de nieuwste dag ontbreekt | De laatst berekenbare dag, zoals 07a |
| Koers / winst van 07 is open door koers of eenheid | Ook dit punt ontbreekt, met dezelfde reden |
| Verlies in het laatste boekjaar | Dit punt blijft staan. Het punt van de jaarwinst ontbreekt en de tegel meldt het verlies, zoals 07 |
| Banken en verzekeraars | De melding van 07 |

## Bronproef

Gedaan op 22 december 2026 met de winst per aandeel die **Prijs** per boekjaar toont onder
**Bekijk bedragen**, en de slotkoersen van 21 december 2026 bij EODHD.

| Aandeel | Winst per aandeel per jaar | Gemiddeld | Koers | Uitkomst |
|---|---|---:|---|---:|
| Shell · Amsterdam | 2021–2025: 2,57 · 5,71 · 2,85 · 2,53 · 3,00 USD | 3,332 | 44,62 EUR × 1,07044 | 14,3 |
| Ahold Delhaize · Amsterdam | 2021–2025: 2,17 · 2,54 · 1,94 · 1,89 · 2,50 EUR | 2,208 | 35,70 EUR | 16,2 |
| Netflix · VS | 2021–2025: 1,124 · 0,995 · 1,203 · 1,983 · 2,53 USD | 1,567 | 63,07 USD | ≈ 40,2 |
| Disney · VS | 2022–2026: 1,72 · 1,29 · 2,72 · 6,85 · 5,63 USD | 3,642 | 130,73 USD | 35,9 |
| Sligro · Amsterdam | 2020–2024: −1,58 · 0,45 · 0,87 · 0,14 · 0,54 EUR | 0,084 | 9,13 EUR | ≈ 109 |

- **Shell.** Het jaar 2021 telt mee, ook al begon de huidige notering in 2022. De winst is van
  de onderneming, alleen de koers hoort bij de notering.
- **Netflix.** De winst over 2021–2024 is gemeld vóór de splitsing van tien voor één:
  11,24 · 9,95 · 12,03 · 19,83 USD. Zonder omrekening zou het gemiddelde 11,1 zijn en de
  uitkomst 5,7 in plaats van ≈ 40.
- **Sligro.** Het verlies van 2020 drukt het gemiddelde tot 0,08 EUR. De uitkomst van ≈ 109
  is rekenkundig juist en zegt vooral dat vijf jaar hier weinig winst opleverden. De winst
  is op twee decimalen gemeld; de laatste cijfers van de uitkomst zijn daardoor onzeker.
- **Disney.** Koers / winst op 2026 alleen is 23,2. Het gemiddelde bevat de magere jaren 2022 en 2023.

## Acceptatietest eigenaar

Open in **Mijn aandelen** de vijf aandelen hieronder en kies **Prijs**. De waarden gelden bij
de slotkoersen van 21 december 2026. Toont het scherm een latere datum, dan wijken de uitkomsten af;
de gemiddelde winst per aandeel niet.

| Aandeel | Koers / gemiddelde winst | Periode | Koers / winst van 07 |
|---|---:|---|---:|
| Shell · Amsterdam | 14,3 | 2021–2025 | 15,9 |
| Ahold Delhaize · Amsterdam | 16,2 | 2021–2025 | 14,3 |
| Netflix · VS | ≈ 40,2 | 2021–2025 | 24,9 |
| Disney · VS | 35,9 | 2022–2026 | 23,2 |
| Sligro · Amsterdam | ≈ 109 | 2020–2024, met het verlies van 2020 | 16,9 |

1. **Shell.** Reken na: (2,57 + 5,71 + 2,85 + 2,53 + 3,00) / 5 = 3,332 en
   44,62 × 1,07044 / 3,332 = 14,3. Het punt staat tussen ≈ 10,6 en 15,9.
   Ontbreekt ≈ 10,6 met "nog niet bij de SEC gezocht", dan heb ik de jaarcijfers nog niet opnieuw opgehaald.
   De tegel winst per aandeel toont vijf staven van 2,53 tot 5,71 USD en de streeplijn op 3,33. Het vlak met 1,39 en 2,91 USD staat ernaast.
2. **Netflix.** In **Bekijk bedragen** zie ik per jaar de gemelde winst en de omrekening
   voor de splitsing. De statusregel legt `≈` bij ≈ 40,2 en bij de twaalfmaandswinst apart uit.
3. **Sligro.** In de tegel winst per aandeel ligt de staaf van 2020 gearceerd onder de nullijn. De schaal loopt door tot ≈ 109
   en beide punten houden hun waarde en naam.
4. Bekijk Prijs op een telefoon. Elk punt op de schaal houdt waarde en naam, en elke staaf zijn jaar en waarde.

**Proef in de Loop.** Reken met vastgelegde koersen en wisselkoersen, zonder ze op te halen.

| Geval | Verwacht |
|---|---|
| Een onderneming met twee jaren winst per aandeel | Open, met de twee jaren |
| Een onderneming met een negatief gemiddelde | "Niet zinvol", met het gemiddelde |
| ING en NN | De melding van 07 |

Controleer dat Verdienkracht en de andere tegels gelijk blijven.

## Buiten deze stap

- Tien jaar en correctie voor inflatie.
- De historie van deze verhouding per boekjaareinde.
- Een gemiddelde van kas, marge of rendement. Het kasrendement van 07b gebruikt al de gemiddelde kas.
- Verwachte winst.
- Banken en verzekeraars.
