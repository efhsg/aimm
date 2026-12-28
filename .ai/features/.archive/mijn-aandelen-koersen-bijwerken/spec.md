# Mijn aandelen: koersen bijwerken vanuit het overzicht

**Status:** accepted · op de [roadmap](../../../../docs/roadmap.md) · vervolg op
[Mijn aandelen: zoeken en lijst](../mijn-aandelen-lijst/spec.md)

## Resultaat

**Van wanneer zijn de koersen in mijn overzicht?** Open ik Mijn aandelen, dan werkt AIMM de
koersen automatisch bij volgens de ophaalregel van Prijs. Wijzig ik een beursnotering in het
overzicht, dan past AIMM die regel direct toe op de gekozen notering. Ik hoef daarvoor het
tabblad Prijs niet te openen. Onder de aandelen lees ik van welke dagen de slotkoersen
zijn en wanneer AIMM ze voor het laatst ophaalde.

```
Slotkoersen van 24 tot en met 28 december 2026, bijgewerkt vandaag om 18:04.
```

Ontbreekt de opgeslagen uitkomst van Prijs of loopt die achter op het bewaarde koersbestand,
dan werkt AIMM die uitkomst bij met dat bestand. Zo zie ik ook een koers die Verdienkracht
al heeft opgehaald. Dit hergebruik telt niet als koersopvraag en het ophaalmoment blijft gelden.

Mijn aandelen toont nu alleen de opgeslagen uitkomst van Prijs en werkt die zelf niet bij.
Op 28 december 2026 hadden drie van de twaalf aandelen in het overzicht geen koers en vier
een koers van 22 december.

Dit berust op dezelfde prijsbronnen, normalisatie en berekening als het tabblad Prijs. Mijn
aandelen toont de opgeslagen uitkomst daarvan. Er komt geen nieuwe bron, berekening of maat
bij. Volg het [ontwerp](../../../../docs/ontwerp/design.md) en werk daarin de paragraaf Mijn
aandelen bij.

## Schermontwerp

De voorbeelden staan op het [canvas](https://claude.ai/artifact/QyetMmqTnmB3TsM6xo13ZV#artboard-KoersBijgewerkt)
en in de repository. Alle koersen zijn die van AIMM op 28 december 2026, vóór en na het
bijwerken van 18:04.

- [Bijgewerkt](../../../../docs/ontwerp/mijn-aandelen-koersen-bijwerken/bijgewerkt.html): alle
  twaalf met een koers en de koersregel onder de lijst.
- [Bezig](../../../../docs/ontwerp/mijn-aandelen-koersen-bijwerken/bezig.html): de eerste vijf zijn
  bijgewerkt, de rest toont wat was opgeslagen.
- [Niet bijgewerkt](../../../../docs/ontwerp/mijn-aandelen-koersen-bijwerken/niet-bijgewerkt.html):
  de mislukte koers bij Walt Disney is verzonnen.

## Afspraken

- **Ophaalregel van Prijs.** AIMM vraagt een koers op als het koersbestand ontbreekt of
  op een eerdere dag is opgehaald. Een bestand van vandaag vraagt AIMM alleen opnieuw op
  als het minstens een uur geleden is opgehaald en volgens Prijs onvolledig is. Er is geen knop.
- **Alle weergaven.** Dit geldt in Lijst, in Per sector en in de telefoonweergave.
- **Eerst wat er is.** De opgeslagen koersen staan er meteen, zoals nu. Elke koers verandert
  zodra de nieuwe is opgeslagen. De telling en nieuwe koersen laten de indeling ongemoeid.
  Alleen als een foutmelding verschijnt of verdwijnt, mag de betrokken rij of het betrokken
  vlak van hoogte veranderen. Zoeken, sorteren, kiezen en openen blijven intussen werken.
- **Koersregel.** Onder de lijst of de blokken staat de stand van de koersen op een eigen
  regel, boven de voetregel en in dezelfde stijl. De zin over slotkoersen verhuist van de
  voetregel naar deze regel. Zonder enige koers en zonder bijwerken ontbreekt de regel.
  - Tijdens het bijwerken: “Slotkoersen van 22 tot en met 24 december 2026. Koersen bijwerken:
    5 van 12.” Alleen benodigde koersopvragen tellen mee. Zonder opvragen vervalt de telling.
  - Daarna: “Slotkoersen van 24 tot en met 28 december 2026, bijgewerkt vandaag om 18:04.”
  - Is dat niet vandaag: “… bijgewerkt op 27 december 2026 om 18:04.”
  - De dagen staan zoals nu: één dag, of de eerste tot en met de laatste.
  - Het tijdstip is het oudste van de laatste geslaagde ophaalmomenten van de getoonde
    koersen. Een hergebruikte koers behoudt haar ophaalmoment. Een koers die deze keer
    niet lukte, telt daarin niet mee.
- **Niet gelukt.** Lukt het bijwerken van een koers niet, dan blijft de laatst opgeslagen koers
  staan. Onder de naam staat “Koers van 22 december niet bijgewerkt.”, in de stijl van de
  andere signalen. Had de notering nog geen koers, dan staat er “Koers ophalen mislukt.” De
  koersregel eindigt dan met “1 koers niet bijgewerkt.” of “2 koersen niet bijgewerkt.”, ook
  zonder kleur herkenbaar. Het volgende openen probeert het opnieuw.
- **Alleen de koers telt hier.** AIMM werkt ook de andere benodigde kleine bronnen van de
  notering bij volgens de ophaalregel van Prijs en vult daarmee de opgeslagen uitkomst aan.
  Zo blijft koers / winst in de vergelijking beschikbaar als de bijgewerkte
  splitsingshistorie dezelfde aandelenbasis bevestigt en de overige gegevens volstaan.
  Mijn aandelen toont de koers zonder te wachten op bronnen die alleen andere onderdelen
  van Prijs voeden. Hapert zo'n bron, dan meldt alleen Prijs dat, zoals nu.
- **Venster achter ⋮.** Onder Koers staat “Slotkoers van 24 december 2026, bijgewerkt vandaag
  om 18:04.” De aanwijzing om Prijs te openen vervalt. Na een mislukte poging staat daar ook de
  reden die de bron gaf.
- **Zelfde uitkomst als Prijs.** Open ik na het bijwerken Prijs van een aandeel, dan zie ik daar
  dezelfde koers met dezelfde datum. Prijs zelf blijft werken zoals nu.
- **Wat blijft.** De kolommen, de vlakken, de voetregel over het rendement, het sorteren, het
  zoeken en de standen per veld. Een leesfout van de opgeslagen koers houdt haar eigen melding.

## Grenzen

- Rapportage toont opgeslagen uitkomsten en haalt zelf niets op. De applicatie beslist welke
  koers aan bijwerken toe is en voert dat uit met wat Prijs al gebruikt.
- Het bijwerken haalt alleen de kleine bronnen bij de notering op, nooit jaarverslagen. Het
  maakt geen nieuwe levering van jaarcijfers.
- Een bron die niet bereikbaar is, verstoort de opgeslagen koers en uitkomst niet.
- De bouwer kiest of AIMM de koersen na elkaar of tegelijk bijwerkt, binnen wat de bronnen
  toestaan.

## Bronproef

Op 28 december 2026 om 18:04 heb ik in de live app Prijs van alle twaalf aandelen na elkaar
laten bijwerken, met de bestaande route van het tabblad. Dat duurde samen 26 seconden, per
aandeel 1,5 tot 2,7 seconden. Alle twaalf lukten.

| Aandeel | Vóór | Na |
|---|---|---|
| Alphabet | 289,92 USD, 22 december | 292,91 USD, 24 december |
| ASML | geen koers | 1.271,80 EUR, 24 december |
| Bank of America | 46,53 USD, 22 december | 47,45 USD, 24 december |
| Genuine Parts | geen koers | 119,51 USD, 24 december |
| Ahold Delhaize | 36,52 EUR, 24 december | gelijk |
| Micron | 760,19 USD, 24 december | gelijk |
| Netflix | 65,59 USD, 24 december | gelijk |
| Nike | geen koers | 33,29 USD, 24 december |
| Shell | 45,81 EUR, 24 december | gelijk |
| Sligro | 9,28 EUR, 22 december | 9,50 EUR, 24 december |
| TotalEnergies | 78,89 EUR, 24 december | 79,59 EUR, 28 december |
| Walt Disney | 132,15 USD, 22 december | 136,27 USD, 24 december |

De drie aandelen zonder koers kregen er een zodra Prijs voor hen werd bijgewerkt.

## Acceptatietest eigenaar

1. Open Mijn aandelen op 1280 × 800 in Lijst wanneer alle koersen aan de beurt zijn,
   bijvoorbeeld vóór de eerste opvraag van de dag. Onder de lijst lees ik eerst “Koersen
   bijwerken:” met een oplopende telling voor alle aandelen. Binnen een minuut heeft elk
   aandeel een koers en staat er “Slotkoersen van …, bijgewerkt vandaag om …” met het
   eerste geslaagde ophaalmoment van deze ronde. Tijdens het bijwerken verspringt geen rij.
2. Laad de pagina direct opnieuw op dezelfde dag. De koersregel noemt hetzelfde tijdstip
   en “Koersen bijwerken” verschijnt niet.
3. Open ⋮ bij Alphabet. Onder Koers lees ik de dag van de slotkoers en het ophaalmoment
   van Alphabet. Open Prijs van Alphabet en vergelijk de koers en koersdatum met de lijst.
   Beide zijn gelijk.
4. Voeg een aandeel toe dat nog niet in de lijst staat. Zonder zijn Prijs te openen staat er
   binnen een minuut na terugkeer in Mijn aandelen een koers bij.
5. Kies Per sector en open daarna de lijst op 390 px breed. In beide lees ik dezelfde
   koersregel onder de aandelen en heeft elk aandeel een koers.
6. Een mislukte koers kan ik niet zelf oproepen. Als bewijs volstaat een browserproef van de
   bouwer met een nagebootste bronfout bij één aandeel met een oudere koers. Die toont de oude
   koers, het signaal onder de naam, “1 koers niet bijgewerkt.” in de koersregel en de reden in
   het venster achter ⋮. Alleen de rij of het vlak met de melding mag bij het verschijnen
   of verdwijnen ervan van hoogte veranderen. Een tweede proef toont “Koers ophalen mislukt.”
   bij een notering zonder koers.
7. Open het overzicht als slechts een deel van de koersen aan de beurt is. Alleen die
   koersen tellen mee voor de voortgang. Is de oudste ophaaltijd die van een hergebruikte
   koers, dan blijft die tijd onder de lijst staan.
8. Kies bij een aandeel met een zojuist opgehaalde koers via ‘Beursnotering wijzigen’ een
   notering zonder opgeslagen koers. Zonder de pagina te herladen zie ik de koers van de
   gekozen notering in de bijbehorende valuta. Kies ik direct de oorspronkelijke notering
   terug, dan zie ik haar eerdere koers en ophaalmoment zonder nieuwe koersopvraag.
