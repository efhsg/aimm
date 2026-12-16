# Stap 2 — Verdienkracht

**Status:** accepted

## Resultaat

**Welk deel van de omzet blijft over als bedrijfsresultaat?** Erwin opent vanuit
**Mijn aandelen** voor elk geregistreerd aandeel [Verdienkracht](design.md#scherm).
Een lijn toont hoe de operationele marge zich over de laatste vijf boekjaren ontwikkelt.
In de tabel eronder ziet hij per jaar de omzet, het bedrijfsresultaat en de marge.

Bij een ontbrekend of dubbel jaar, ontbrekende bedragen of rapportagevaluta
of niet-positieve omzet ziet Erwin de reden en een gat in de lijn.
Jaarregels zonder geldige einddatum of met een toekomstige einddatum vallen af.
Voor banken en verzekeraars geldt het [model](../../../../docs/theorie/ondernemingen/doel-en-gegevens.md)
niet. Als de bedrijfsgroep onbekend is, vermeldt AIMM dat de toepasbaarheid onzeker is.
In beide gevallen blijft de berekening achterwege.

## Bronkeuze

AIMM toont de jaarcijfers van EODHD met het ophaalmoment. Een berekenbare marge
blijft ook bij een opvallende waarde zichtbaar. Bij de grafiek staat dat AIMM
vermenging van jaar- en kwartaalbedragen en wisselende omzetdefinities niet
controleert. Zelfs een volledige reeks kan daardoor de omgekeerde trend tonen.
Ook eenmalige posten kunnen de vergelijking vertekenen. Dit is een eerste
verkenning van de [verdienkracht](../../../../docs/theorie/kwaliteitskader.md).
Het [bronnenonderzoek](bronnenonderzoek.md) onderbouwt die beperking.
Deze stap geeft geen kwaliteits- of prijsoordeel.

## Berekening

**Operationele marge = bedrijfsresultaat / omzet × 100%**

Gebruik de ongeronde bedragen uit dezelfde jaarregel. De [historische marge](../../../../docs/theorie/ondernemingen/rekenkader.md)
ontbreekt bij ontbrekende invoer of niet-positieve omzet. Bij positieve omzet geeft
een nulresultaat 0,0% en een verlies een negatieve marge.

## Gebruik

Bij openen toont AIMM alleen de bewaarde uitkomst voor dit aandeel en de gekozen
notering. Ontbreekt die, dan haalt AIMM de cijfers op. Ook tijdens het ophalen en
bij een fout blijven cijfers van een andere notering buiten beeld.

Alleen **Opnieuw ophalen** ververst een bewaarde uitkomst. Bij een fout of als na
normalisatie geen enkel eenduidig gedateerd jaar overblijft, ziet Erwin een melding
en behoudt hij de vorige bedragen en het oorspronkelijke ophaalmoment.
Hij kan het opnieuw proberen. Een eenduidig jaar kan ook zonder marge geldig zijn.
Een vastgestelde uitsluiting van een bank of verzekeraar geldt ook zonder jaarregels
als uitkomst met reden.

## Rekenproef

Eén automatische rekenproef gebruikt de jaarregels uit de
[vaste bronuitsnede](../../../../backend/tests/AD.AS-2026-12-14.json).
Controleer de bronbedragen en de afgeronde marges over 2021–2025 van **4,4%, 4,3%, 3,2%, 3,1% en 3,8%**.
Onderscheid in dezelfde proef een nulresultaat van een ontbrekend resultaat.

## Acceptatietest eigenaar

1. Open een bedrijf vanuit **Mijn aandelen**. Zie je wanneer de marge volgens EODHD
   steeg of daalde en waarom zelfs een volledige reeks de omgekeerde trend kan tonen?
2. Kun je voor één jaar de bedragen, rapportagevaluta en bron achter de marge terugvinden?
3. Open een ander aandeel en keer terug. Zijn de cijfers en het ophaalmoment behouden?
   Kies **Opnieuw ophalen**. Zie je bij succes het nieuwe ophaalmoment en bij een
   fout de melding met behoud van de oorspronkelijke bedragen en ophaaltijd?
4. Kies **Beursnotering wijzigen** bij hetzelfde aandeel en open een notering
   zonder bewaarde uitkomst. Start het ophalen vanzelf en blijven de oude cijfers
   en ophaaltijd weg, ook tijdens het ophalen en bij een fout?
