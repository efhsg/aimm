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
tot 11,3 over vijf jaareinden. Alle waarden van de spectabellen komen terug. Drie dingen wijken af:

- **Dag van de winst over 2024 en 2025.** De spec noemt 15 april 2025 en 7 april 2026, de registratie. Het register geeft voor de Franse
  pakketten ook een publicatiedatum: 31 maart 2025 en 27 maart 2026. Die gaat volgens de spec voor. Koers / winst verspringt daarom van
  13,6 op 26 maart naar 15,6 op 27 maart 2026. Op 2 en 7 april 2026 is zij 15,8 en 15,9.
- **April 2025.** Daardoor zakt koers / winst toen niet onder de grijze strook, zoals acceptatiestap 3 noemt: de laagste waarde
  is 7,9, op 9 april. Eind 2024 zakt zij er wel onder, op tien dagen van 16 december 2024 tot en met 2 januari 2025.
- **Leeftijd.** Het laatste vak zegt 11 maanden, de schets 12. De kaart telt hele maanden, zoals de tegel: 31 december tot 24 december is er elf.

Voor 5 en 10 jaar beginnen de winststrook en koers / winst op 28 maart 2023. Eerder kent deze levering geen verslag: het oudste pakket gaat over 2022 en
staat sinds die dag in het register. De leeszin en beide veranderingen zijn open met die reden. De koerslijn en haar verandering blijven staan.

Via Opslag bevestigd: beide versies over 2022 hebben `date_added` 28 maart 2023, de Britse (7,85 USD) om 11:22 en de Franse (0,0785 USD) om 11:26,
zonder publicatiedatum. Het verslag over 2023 bevestigt 7,85 USD.

### Andere gevallen

| Geval | Uitkomst |
|---|---|
| Netflix, 3 jaar, splitsing 10 voor 1 op 17 november 2025 | 49,12 → 65,59 USD (+33,5%); winst 0,995 → 2,53 USD; koers / winst 49,4 → 25,9. Het vak 2024 toont 1,98 aan beide zijden van de splitsing; koers / winst gaat van 56,1 op 14 naar 55,6 op 17 november. Bekijk bedragen toont 19,83 USD ÷ 10 = 1,983 |
| Ahold Delhaize, zelfde valuta, 1 jaar | Koers +5,6%, winst +32,3%, koers / winst −20,1%. “De stijging kwam geheel uit meer winst. Koers / winst daalde.” |
| Walmart, SEC met gebroken boekjaar, 3 jaar | Koers +139,2%, winst 1,42 → 2,73 USD (+91,8%), koers / winst 36,6 → 45,7 (+24,7%). Winst over het boekjaar tot januari 2026 telt vanaf 13 maart 2026 |
| Micron, verlies aan het begin van 3 jaar | “van verlies naar winst”, −5,34 → 74,33 USD. Koers / winst is onderbroken zolang 2023 telt; de leeszin is open |
| Ford, verlies aan begin en einde van 3 jaar | “verlies werd groter”, −0,49 → −2,06 USD. Koers / winst loopt alleen door over 2023 en 2024 |
| UnitedHealth, verzekeraar, 10 jaar | Koers +115,4%, winst +120,1%, koers / winst −2,1% |
| Bank of America, 1 jaar | Koers −15,6%. De leeszin is open: het verslag over 2025 noemt voor 2024 3,19 in plaats van 3,21 USD, zonder splitsing die dat verklaart. De bestaande regel uit 07b verklaart dan de aandelenbasis van elk ouder verslag onzeker. Koers / winst loopt vanaf 25 februari 2026 |

Winstfactor × factor koers / winst geeft de koersfactor: nagerekend op elke berekenbare periode van TotalEnergies, Ahold Delhaize, Netflix, Shell en Sligro.

## Controles

- 431 backendtests, de architectuurcontrole en TypeScript slagen.
- Bij zeven ondernemingen zijn alle bestaande velden van Prijs gelijk aan die van de startcommit, op de versienummers na.
- Schermproef op 1200, 820 en 390 px, licht en donker, met aanwijzen, aanraken en pijltjes. Geen overloop en geen scriptfouten.
- Gesprek met de openingsvraag klaargezet, niet verstuurd. Een gesprek van vóór deze stap toont alleen de koers.

## Keuzes

- Eén nieuwe test: hij bewaakt de dag waarop een winst begint te tellen, de splitsing, de wisselkoers, de onderbreking bij verlies en de leeszin.
  Een fout daarin geeft een aannemelijk maar verkeerd getal.
- Normalisatie bewaart nu alle jaarverslagen uit de levering in plaats van zes. Zonder dat begint 10 jaar te laat.
- Bekijk bedragen noemt elke jaarwinst in de periode, niet alleen begin en einde. Anders ontbreekt bij Netflix de splitsing van 2024.
- De kaart heet in een gesprek “Koers en jaarwinst”.

## Grenzen

- Wisselt een onderneming van verslagvaluta, dan is alleen het wisselkoerspaar van de laatste valuta opgehaald. Koers / winst is dan open over de
  eerdere jaren, met het ontbrekende paar als reden. Dit geval zat niet in de proef.
- Een vak smaller dan 14 px heeft geen tekst in de strook. Het bedrag staat in Bekijk bedragen.
