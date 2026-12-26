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

**“Wat de winst levert, bewijst ook dat er een verslag is.”** De bekenddag hangt aan het boekjaar: vanaf de eerste aantoonbare dag van een verslag over
dat jaar telt geen ouder jaar meer, ook als de winst ontbreekt. De aanname besliste op zeven plaatsen:

- `jaarwinsten` in Normalisatie: een later onbereikbaar ESEF-pakket overschreef het eerdere.
- de begindag daar: een gemist eerste pakket telde niet mee naast een gelezen tweede.
- `met_winst` in `per_aandeel.py`: een SEC-indiening zonder winst viel weg zodra een aanvulling wel winst meldde.
- de rest van de SEC-tak daar: alleen jaarfeiten uit Companyfacts telden. De lijst met SEC-indieningen in dezelfde levering, die een 10-K eerder kan
  noemen, en indieningen met een strijdige grondslag telden niet.
- `prijsreeks` in Normalisatie: mist een verversing een jaarrapport, dan blijft de vorige levering gekozen. Die kent het nieuwe verslag niet, ook al
  noemt de verversing het wel.
- `_herkomst` van Prijs in Analyse: een bewaarde uitkomst gold na zo'n verversing nog als actueel.
- `koerswinst.py` in Analyse: die verwachtte dat de soort van de dag altijd bekend was.

**“Wat andere kaarten tonen, is wat de levering bevat.”** De grens van tien getoonde boekjaren en één ervoor besliste in de SEC-tak van `per_aandeel.py`
ook hoever Prijs terugkeek. Analyse noemde het oudste overgebleven verslag daarna “het eerste”.

**“Uit het bedrag volgt of het geldig is en waar het vandaan komt.”** Deze aanname besliste in `koerswinst.tsx`: Rapportage bepaalde daar “niet
zinvol”, de drie factoren en de status van de winst.

**“Aan de kant met de meeste ruimte past de tekst altijd.”** Deze aanname besliste in `wijzer` van `koerswinst.tsx`, die de aanwijzer van alle drie de
grafiekdelen plaatst. Op een smalle grafiek is de tekst breder dan die ruimte en liep zij buiten beeld.

| Module | Herstel |
|---|---|
| Normalisatie | Neemt per boekjaar de eerste aantoonbare dag over alle indieningen en pakketten: met winst, zonder winst, onbereikbaar, alleen genoemd in de indieningenlijst van de SEC of alleen bekend uit een nieuwere levering. Het bedrag telt vanaf zijn eigen versie. Levert Prijs elk SEC-jaarverslag uit Companyfacts; Groei en Kapitaalallocatie houden hun elf |
| Analyse | Houdt koers en dividend beschikbaar bij jaarcijfers zonder datumsoort. Beslist over niet zinvol, factoren, berekend of gerapporteerd, en de reden. Zegt “het eerste in deze levering” |
| Rapportage | Toont die velden in kaart en gesprek. Zet de tekst van een smal vak rechtop en toont het prijsvoorbehoud altijd. Toont een winst onder 0,005 niet als 0,00. Schuift de aanwijzer tot de rand van de grafiek als de tekst naast de lijn niet past |

| Storing nagespeeld | Uitkomst |
|---|---|
| TotalEnergies, beide verslagen over 2024 onbereikbaar, twee registervolgordes | 7,4 op 28 maart 2025, open vanaf 31 maart |
| TotalEnergies, alleen het Franse verslag over 2024 onbereikbaar, twee volgordes | Open van 31 maart tot en met 14 april 2025, daarna 8,5 vanaf 15 april |
| TotalEnergies en Netflix met jaarcijfers van versie 143, zonder datumsoort | Koers- en dividendverandering in elke periode; TotalEnergies 1 jaar +41,9% en +48,1%. 1 en 3 jaar hebben een leeszin, langere perioden zijn open met reden |
| Netflix, 10-K van 29 januari 2018 zonder verwaterde winst en een nagebootste aanvulling van 5 februari met 1,25 USD | 638,6 op 26 januari, open van 29 januari tot en met 2 februari, 203,4 vanaf 5 februari. Vóór het herstel stond er 661,8 op 29 januari |
| Netflix, de 10-K van 23 januari 2026 staat in de indieningenlijst en nog niet in Companyfacts | 42,1 op 22 januari 2026, open vanaf 23 januari met de reden. Vóór het herstel liep de oude winst door (43,4) en zei de kaart “De winst bleef gelijk” |
| TotalEnergies, een verversing noemt het verslag over 2025 maar haalt het niet op; de vorige levering blijft gekozen | 13,6 op 26 maart 2026, open vanaf 27 maart met de reden. Vóór het herstel liep de winst over 2024 door (13,5) |
| Netflix bij Alles | 17 jaarwinsten vanaf 22 februari 2010 in plaats van 11 vanaf 28 januari 2016. De winst over 2014 telt vanaf 29 januari 2015: 4,32 USD ÷ 7 ÷ 10 = 0,062 |
| UnitedHealth bij Alles | 17 jaarwinsten vanaf 10 februari 2010 (3,24 USD over 2009) in plaats van 11 vanaf 9 februari 2016 |
| Micron, verlies over 2023 | “Koers / winst niet zinvol” bij aanwijzen, met de reden in Bekijk bedragen |
| Walmart, 5 en 10 jaar, schermen van 320 tot 560 px | Elk vak van 20 tot 51 px toont jaar en bedrag. Alleen vakken van 7 tot 11 px zijn leeg |
| Eén slotkoers, nagebootst in de browser | Koers, de melding uit 07a en “Deze kaart geeft geen oordeel over de hoogte van de prijs.” |

Bij elf ondernemingen (TotalEnergies, Ahold Delhaize, Sligro, Netflix, UnitedHealth, Walmart, Micron, Ford, Bank of America, Disney, Alphabet) is
elke eerder getoonde dagwaarde, de grijze strook en elke periodeverandering gelijk aan die van vóór de langere historie. Ook de overige velden van
Prijs en de reeksen voor Groei en Kapitaalallocatie zijn gelijk. Na het laatste herstel zijn voor zeven van hen (TotalEnergies, Ahold Delhaize, Netflix,
UnitedHealth, Walmart, Micron, Bank of America) de hele uitkomst van Prijs en de jaarcijfers opnieuw gelijk bevonden. Alleen de tekst over het eerste verslag en de dagen ervoor zijn nieuw.

## Controles

- 433 backendtests, de architectuurcontrole en TypeScript slagen.
- Bij zeven ondernemingen zijn alle bestaande velden van Prijs gelijk aan die van de startcommit, op de versienummers na.
- Aanraakproef bij TotalEnergies, 1 en 3 jaar, op 360, 390 en 430 px: 26 posities over de breedte van elk van de drie grafiekdelen, samen 468 metingen.
  Datum, koers met valuta en koers / winst staan overal volledig binnen de grafiek en het scherm. Vóór het herstel liep de tekst bij 123 metingen
  buiten haar grafiek, tot 55 px. Pijltjestoetsen werken; de plaats bij muisaanwijzing op 1200 px is gelijk gebleven.
- Schermproef op 1200, 820 en 390 px, licht en donker, met aanwijzen, aanraken en pijltjes. Geen overloop en geen scriptfouten.
- Gesprek met de openingsvraag klaargezet, niet verstuurd. Een gesprek van vóór deze stap toont alleen de koers.

## Keuzes

- Twee nieuwe tests. De eerste bewaakt de dag waarop een winst begint te tellen, de splitsing, de wisselkoers, de onderbreking bij verlies en de
  leeszin. De tweede bewaakt dat een verslag zonder bruikbare winst de oude winst op zijn eerste dag beëindigt, bij ESEF en SEC, in elke volgorde en ook als alleen de indieningenlijst
  of een nieuwere levering het verslag kent. Een fout daarin geeft een
  aannemelijk maar verkeerd getal.
- Was een verslag eerder bekend dan het bedrag dat te lezen is, dan staat er een open vak tussen. De oude winst loopt niet door en de nieuwe
  telt niet met terugwerkende kracht.
- Normalisatie bewaart nu alle jaarverslagen uit de levering in plaats van zes. Zonder dat begint 10 jaar te laat.
- Bekijk bedragen noemt elke jaarwinst in de periode, niet alleen begin en einde. Anders ontbreekt bij Netflix de splitsing van 2024.
- De kaart heet in een gesprek “Koers en jaarwinst”.

## Grenzen

- Wisselt een onderneming van verslagvaluta, dan is alleen het wisselkoerspaar van de laatste valuta opgehaald. Koers / winst is dan open over de
  eerdere jaren, met het ontbrekende paar als reden. Dit geval zat niet in de proef.
- De SEC-levering bewijst een indiening met jaarcijfers in Companyfacts of met een vermelding in de meegeleverde lijst. Die lijst bevat alleen recente
  indieningen (bij Netflix vanaf januari 2024) en ontbreekt soms, zoals bij Alphabet. Een oudere 10-K zonder XBRL blijft daardoor onbekend. In de
  opgeslagen leveringen noemt de lijst geen 10-K die Companyfacts mist.
- Een verslag dat alleen een oudere levering bewijst, blijft niet bekend. Noemde de SEC-lijst een nieuwe 10-K, ontbreekt die lijst bij de volgende
  verversing en loopt Companyfacts nog achter, dan telt de oude winst weer door en kan de leeszin de koersverandering ten onrechte aan winst
  toeschrijven (R4-F1). Dit is alleen nagebootst; een volgende verversing waarin de SEC het verslag wel noemt, herstelt het. De oorzaak zit op twee
  plekken in de code: `prijsreeks` weegt alleen nieuwere leveringen mee, en `beoordeel` in Opruimen bewaart op `main` een oudere levering niet om dit
  bewijs. Het herstel volgt apart in het bugfixrapport `.ai/bugfix/.archive/oude-winst-bij-haperende-sec-bron/report.md` op `main`.
- De tegel koers / winst volgt de regels van 07 en rekent met het laatste gelezen jaarverslag. In beide nagespeelde verversingen kan zij dus nog een
  uitkomst op de vorige jaarwinst tonen, terwijl de kaart open is.
- Bij Bank of America en Ford blijft koers / winst over de toegevoegde oudere jaren open, omdat een later verslag een ander bedrag noemt (regel 07b).
- Jaarcijfers van versie 143 bevatten hoogstens zes verslagen. Langere perioden blijven open tot de cijfers opnieuw zijn genormaliseerd.
- Een vak smaller dan 14 px heeft geen tekst in de strook. Het bedrag staat in Bekijk bedragen.
