# Stap 2 — Verdienkracht

**Status:** draft

## Resultaat

**Welk deel van de omzet blijft over als bedrijfsresultaat?** Erwin opent vanuit
**Mijn aandelen** voor elk geregistreerd aandeel [Verdienkracht](design.md#scherm).
Een lijn toont hoe de operationele marge zich over de laatste vijf boekjaren ontwikkelt.
In de tabel eronder ziet hij per jaar de omzet, het bedrijfsresultaat en de marge.

Bij ontbrekende of onzekere cijfers ziet Erwin de reden en een gat in de lijn.
Voor banken en verzekeraars geldt het [model](../../../docs/theorie/doel-en-gegevens.md)
niet. Als de bedrijfsgroep onbekend is, vermeldt AIMM dat de toepasbaarheid onzeker is.
In beide gevallen blijft de berekening achterwege.

## Bronkeuze

AIMM toont de jaarcijfers van EODHD met het ophaalmoment. Verschillen in
omzetdefinitie en eenmalige posten kunnen de trend vertekenen. Dit is een eerste
verkenning van de [verdienkracht](../../../docs/theorie/kwaliteitskader.md).
Het [bronnenonderzoek](bronnenonderzoek.md) onderbouwt die beperking.
Deze stap geeft geen kwaliteits- of prijsoordeel.

## Berekening

**Operationele marge = bedrijfsresultaat / omzet × 100%**

Gebruik de ongeronde bedragen uit dezelfde jaarregel. De [historische marge](../../../docs/theorie/rekenkader.md)
ontbreekt bij ontbrekende invoer of niet-positieve omzet. Bij positieve omzet geeft
een nulresultaat 0,0% en een verlies een negatieve marge.

## Gebruik

Bij de eerste opening zonder lokaal resultaat haalt AIMM de cijfers van de gekozen
notering op. Daarna leest het scherm de bewaarde uitkomst. Alleen **Opnieuw ophalen**
ververst de cijfers. Bij een fout of lege levering blijven de vorige cijfers met hun
oorspronkelijke ophaalmoment zichtbaar. Erwin kan het opnieuw proberen.

## Rekenproef

Eén automatische rekenproef gebruikt de jaarregels uit de
[vaste bronuitsnede](../../../backend/tests/AD.AS-2026-12-14.json).
Controleer de bronbedragen en de afgeronde marges over 2021–2025 van **4,4%, 4,3%, 3,2%, 3,1% en 3,8%**.
Onderscheid in dezelfde proef een nulresultaat van een ontbrekend resultaat.

## Acceptatietest eigenaar

1. Open een bedrijf vanuit **Mijn aandelen**. Zie je wanneer de marge steeg of daalde?
2. Kun je voor één jaar de bedragen, rapportagevaluta en bron achter de marge terugvinden?
3. Open een ander aandeel en keer terug. Zijn de cijfers en het ophaalmoment behouden?
   Kies **Opnieuw ophalen** en bekijk het nieuwe ophaalmoment of de foutmelding.
