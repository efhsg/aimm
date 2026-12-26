# Bouwverslag 07j · Volgde de koers de winst?

## Resultaat

De kaart “Volgde de koers de winst?” staat boven op Prijs, bij ondernemingen, banken en verzekeraars. Koers, jaarwinst per aandeel en
koers / winst staan onder elkaar op één tijdas, met de leeszin naast de periodekeuze. **Bekijk bedragen**, het cijferpakket en
“Bespreek deze kaart” dragen dezelfde getallen, leeszin en voorbehouden.

## Bronproef

Gerekend via Opslag, Normalisatie en Analyse op de leveringen in de gedeelde broncache, met koersen tot en met 24 december 2026.
Koers / winst aan het einde is bij TotalEnergies, Ahold Delhaize, Walmart en Netflix gelijk aan de tegel op de jaarwinst.

### TotalEnergies (`TTE.PA`)

| Periode | Koers in EUR | Winst per aandeel | In EUR | Koers / winst | Met dividend |
|---|---|---|---|---|---|
| 1 jaar, vanaf 24 december 2025 | 55,61 → 78,89 · +41,9% | 6,69 → 5,78 USD · −13,6% | −4,9% | 9,8 → 14,6 · +49,2% | 3,45 EUR · +48,1% |
| 3 jaar, vanaf 27 december 2023 | 62,47 → 78,89 · +26,3% | 7,85 → 5,78 USD · −26,4% | −23,6% | 8,8 → 14,6 · +65,4% | 9,79 EUR · +42,0% |

De leeszin is in beide gevallen “De stijging kwam geheel uit een hogere koers / winst. De winst daalde.” De grijze strook loopt van 6,4
tot 11,3 over vijf jaareinden. De bedragen en dagen volgen de spec: de winst over 2024 telt vanaf 31 maart 2025, die over 2025 vanaf 27 maart 2026.
De laagste koers / winst in april 2025 is 7,9, op 9 april. Eén ding wijkt af van de schets: het laatste vak zegt 11 maanden in plaats van 12. De kaart
telt hele maanden, zoals de tegel; van 31 december tot 24 december zijn dat er elf.

Voor 5 en 10 jaar beginnen de winststrook en koers / winst op 28 maart 2023. Eerder kent deze levering geen verslag: het oudste pakket gaat over 2022 en
staat sinds die dag in het register. De leeszin en beide veranderingen zijn open met die reden. De koerslijn en haar verandering blijven staan.

Via Opslag bevestigd: beide versies over 2022 hebben `date_added` 28 maart 2023, de Britse (7,85 USD) om 11:22 en de Franse (0,0785 USD) om 11:26,
zonder publicatiedatum. Het verslag over 2023 bevestigt 7,85 USD.

### Andere gevallen

| Geval | Uitkomst |
|---|---|
| Netflix, 3 jaar, splitsing 10 voor 1 op 17 november 2025 | 49,12 → 65,59 USD (+33,5%); winst 0,995 → 2,53 USD; koers / winst 49,4 → 25,9. Het vak 2024 toont 1,98 aan beide zijden van de splitsing; koers / winst gaat van 56,1 op 14 naar 55,6 op 17 november. Bekijk bedragen toont 19,83 USD ÷ 10 = 1,983. De beginwinst 0,995 USD staat er als berekend, met 9,95 USD volgens het jaarverslag ÷ 10; het gesprek toont hetzelfde |
| Ahold Delhaize, zelfde valuta, 1 jaar | Koers +5,6%, winst +32,3%, koers / winst −20,1%. “De stijging kwam geheel uit meer winst. Koers / winst daalde.” |
| Walmart, SEC met gebroken boekjaar, 3 jaar | Koers +139,2%, winst 1,42 → 2,73 USD (+91,8%), koers / winst 36,6 → 45,7 (+24,7%). Winst over het boekjaar tot januari 2026 telt vanaf 13 maart 2026 |
| Micron, verlies aan het begin van 3 jaar | “van verlies naar winst”, −5,34 → 74,33 USD. Koers / winst is onderbroken zolang 2023 telt; de leeszin is open |
| Ford, verlies aan begin en einde van 3 jaar | “verlies werd groter”, −0,49 → −2,06 USD. Koers / winst loopt alleen door over 2023 en 2024 |
| UnitedHealth, verzekeraar, 10 jaar | Koers +115,4%, winst +120,1%, koers / winst −2,1% |
| Bank of America, 1 jaar | Koers −15,6%. De leeszin is open: het verslag over 2025 noemt voor 2024 3,19 in plaats van 3,21 USD, zonder splitsing die dat verklaart. De bestaande regel uit 07b verklaart dan de aandelenbasis van elk ouder verslag onzeker. Koers / winst loopt vanaf 25 februari 2026 |

Winstfactor × factor koers / winst geeft de koersfactor: nagerekend op elke berekenbare periode van TotalEnergies, Ahold Delhaize, Netflix, Shell en Sligro.

## Herstel: aannames en waar zij beslisten

**“De bekendmaking van een boekjaar is de dag van het laatst gelezen pakket, en die dag en haar soort zijn altijd bekend.”** Deze aanname besliste op
drie plaatsen: in `jaarwinsten` van Normalisatie, waar een later onbereikbaar pakket het eerdere overschreef; in de keuze van de begindag, waar een
gemist eerste pakket niet meetelde naast een gelezen tweede; en in `koerswinst.py` van Analyse, dat de soort van de dag altijd verwachtte.

**“Uit het bedrag volgt of het geldig is en waar het vandaan komt.”** Deze aanname besliste in `koerswinst.tsx`: Rapportage bepaalde daar “niet
zinvol”, de drie factoren en de status van de winst.

| Module | Herstel |
|---|---|
| Normalisatie | Neemt per boekjaar de eerste aantoonbare bekendmaking over alle pakketten, gelezen en onbereikbaar |
| Analyse | Houdt koers en dividend beschikbaar bij jaarcijfers zonder datumsoort. Beslist over niet zinvol, factoren, berekend of gerapporteerd, en de reden |
| Rapportage | Toont die velden in kaart en gesprek. Zet de tekst van een smal vak rechtop en toont het prijsvoorbehoud altijd |

| Storing nagespeeld | Uitkomst |
|---|---|
| TotalEnergies, beide verslagen over 2024 onbereikbaar, twee registervolgordes | 7,4 op 28 maart 2025, open vanaf 31 maart |
| TotalEnergies, alleen het Franse verslag over 2024 onbereikbaar, twee volgordes | Open van 31 maart tot en met 14 april 2025, daarna 8,5 vanaf 15 april |
| TotalEnergies en Netflix met jaarcijfers van versie 143, zonder datumsoort | Koers- en dividendverandering in elke periode; TotalEnergies 1 jaar +41,9% en +48,1%. 1 en 3 jaar hebben een leeszin, langere perioden zijn open met reden |
| Micron, verlies over 2023 | “Koers / winst niet zinvol” bij aanwijzen, met de reden in Bekijk bedragen |
| Walmart, 5 en 10 jaar, schermen van 320 tot 560 px | Elk vak van 20 tot 51 px toont jaar en bedrag. Alleen vakken van 7 tot 11 px zijn leeg |
| Eén slotkoers, nagebootst in de browser | Koers, de melding uit 07a en “Deze kaart geeft geen oordeel over de hoogte van de prijs.” |

Dagwaarden, strook, veranderingen en leeszin van TotalEnergies, Ahold Delhaize, Netflix en Micron zijn gelijk aan die van vóór het herstel.

## Controles

- 433 backendtests, de architectuurcontrole en TypeScript slagen.
- Bij zeven ondernemingen zijn alle bestaande velden van Prijs gelijk aan die van de startcommit, op de versienummers na.
- Schermproef op 1200, 820 en 390 px, licht en donker, met aanwijzen, aanraken en pijltjes. Geen overloop en geen scriptfouten.
- Gesprek met de openingsvraag klaargezet, niet verstuurd. Een gesprek van vóór deze stap toont alleen de koers.

## Keuzes

- Twee nieuwe tests. De eerste bewaakt de dag waarop een winst begint te tellen, de splitsing, de wisselkoers, de onderbreking bij verlies en de
  leeszin. De tweede bewaakt dat een gemist verslag de oude winst op zijn eerste dag beëindigt, in elke registervolgorde. Een fout daarin geeft een
  aannemelijk maar verkeerd getal.
- Was een verslag eerder bekend dan het bedrag dat te lezen is, dan staat er een open vak tussen. De oude winst loopt niet door en de nieuwe
  telt niet met terugwerkende kracht.
- Normalisatie bewaart nu alle jaarverslagen uit de levering in plaats van zes. Zonder dat begint 10 jaar te laat.
- Bekijk bedragen noemt elke jaarwinst in de periode, niet alleen begin en einde. Anders ontbreekt bij Netflix de splitsing van 2024.
- De kaart heet in een gesprek “Koers en jaarwinst”.

## Grenzen

- Wisselt een onderneming van verslagvaluta, dan is alleen het wisselkoerspaar van de laatste valuta opgehaald. Koers / winst is dan open over de
  eerdere jaren, met het ontbrekende paar als reden. Dit geval zat niet in de proef.
- Jaarcijfers van versie 143 bevatten hoogstens zes verslagen. Langere perioden blijven open tot de cijfers opnieuw zijn genormaliseerd.
- Een vak smaller dan 14 px heeft geen tekst in de strook. Het bedrag staat in Bekijk bedragen.
