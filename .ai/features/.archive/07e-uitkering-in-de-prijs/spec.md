# Stap 07e — Uitkering in de prijs

**Status:** accepted

## Resultaat

**Hoeveel van wat ik betaal keert het bedrijf per jaar uit, en draagt de kas dat?**

Op **Prijs** staat het kasrendement van [stap 07b](../07b-prijs-in-perspectief/spec.md):
de kas die het bedrijf overhield tegenover de beurswaarde. Wat de aandeelhouder daarvan kreeg,
staat er niet. De koersgrafiek meldt een verandering "zonder dividend". Na deze stap zie ik drie dingen.

1. **Uitkeringsrendement.** Ik zie hoeveel procent van de beurswaarde het bedrijf in het
   laatste boekjaar uitkeerde, gesplitst in dividend en inkoop van eigen aandelen. Daarnaast
   staat hoeveel procent van de kas na leases en rente dat was.
2. **Kas en uitkering per jaar.** Ik zie per boekjaar of de kas na leases en rente de
   uitkering droeg en hoe groot het verschil was.
3. **Koersverloop met dividend.** Bij de verandering van de koers staat ook de verandering
   met het dividend dat ik in die periode per aandeel ontving.

Bij Shell Amsterdam is de uitkering over 2025 ≈ 8,4% van de beurswaarde: 3,2% dividend en
5,2% inkoop. Dat is ≈ 135% van de kas na leases en rente. Shell keerde in 2025 dus meer uit
dan die kas. Over 2021–2025 was het ≈ 83%. In 2023 lag de groepskas slechts ≈ 131 miljoen USD
boven de uitkering aan aandeelhouders van de moeder, vóór dividend aan minderheidsaandeelhouders.
Over het jaar tot 22 december 2026 steeg de koers 47,3%. Met 1,35 EUR dividend is dat 51,6%.

AIMM meldt dat de uitkering groter is dan de kas, niet waar het verschil vandaan kwam.
Er komt geen oordeel bij. De bouwer beslist welke bewerking de software nodig heeft.

## Uitgangspunt

De bedragen zijn [dividend en inkoop](../../../../docs/theorie/ondernemingen/doel-en-gegevens.md)
uit de lijst met gegevens, nummers 12 en 13. De beurswaarde, de rekendatum en de kas na leases
en rente komen uit 07, 07a en 07b. De tegels van 07 en 07b blijven gelijk.

[Stap 11](../../../../docs/roadmap.md#hoe-houdbaar-is-de-verdienkracht) beoordeelt later het
dividend per aandeel door de jaren en het effect van inkoop op het aantal aandelen.
Deze stap zet de uitkering van het laatste jaar naast de prijs en de uitkering per jaar naast de kas.

## Weergave

Het [ontwerp voor Prijs na 07c–07g](../../../../docs/ontwerp/prijs-07c-07g/design.md) toont deze stap
in de [schets voor Shell](../../../../docs/ontwerp/prijs-07c-07g/shell.html), samen met de andere stappen.
Erwin koos daarin op 23 december 2026 de variant met de brede tegel. Daarbij horen de balk met
dividend en inkoop in deze tegel en het lichte vlak om de verandering met dividend.

Volg het [ontwerp van AIMM](../../../../docs/ontwerp/design.md), vooral de
[opbouw van een tegel](../../../../docs/ontwerp/design.md#opbouw-van-een-tegel) en
[onzekerheid](../../../../docs/ontwerp/design.md#6-onzekerheid). De bouwer werkt dat ontwerp bij.

**Tegel Uitkeringsrendement**, met Shell Amsterdam als voorbeeld.

| Regel van de tegel | Inhoud |
|---|---|
| Periode | uitkering 2025 |
| Getal | **≈ 8,4%** |
| Vergelijking | 3,2% dividend en 5,2% inkoop · ≈ 135% van de kas na leases en rente |
| Status | De rekendatum bij terugval, zoals bij het kasrendement, en de relevante voorbehouden |

Een schatting van de kas raakt alleen de vergelijking met de kas, bij Shell `≈`.
Bij de verhouding in de tegel en op de kaart staat dat de kas van de hele groep is.
Dividend aan minderheidsaandeelhouders is er niet van afgetrokken.

In de tegel staat onder het getal een balk in twee delen, dividend donker en inkoop licht.
Twee streeplijnen op dezelfde schaal tonen het kasrendement van het jaar en dat met de
gemiddelde kas van 07b: bij Shell ≈ 6,2% en ≈ 9,2%.

**Kaart "Draagt de kas de uitkering?"** Per boekjaar één staaf: kas na leases en rente min
dividend en inkoop. Een overschot loopt vanaf de nullijn omhoog. Een tekort loopt gearceerd
omlaag, zodat het ook zonder kleur opvalt. Bij elke staaf staat het verschil, onder elk jaar
staan kas en uitkering. Onder de grafiek staat één zin, zoals:

> Over 2021–2025 keerde Shell ≈ 83% van de kas uit: 102.911 van ≈ 123.617. In 2025 was de uitkering groter dan de kas.

Daaronder staat het voorbehoud van de kas en dat AIMM het verschil meldt, niet de herkomst.

**Kaart "Hoe verliep de koers?"** De regel onder de periodekeuze noemt beide veranderingen:

> +47,3% zonder dividend · +51,6% met 1,35 EUR dividend · van 31,01 EUR op 22 december 2025 tot 45,68 EUR op 22 december 2026

De lijn zelf blijft de slotkoers. **Bekijk bedragen** toont elk dividend met ex-datum en bedrag.
Voor de tegel staan er dividend, inkoop, kas, beurswaarde, rekendatum en wisselkoers.

## Methode

**Dividend en inkoop.** Gebruik de betaalde bedragen uit het kasstroomoverzicht van het
laatste boekjaar. De volgorde is die van de [architectuur](../../../../CLAUDE.md#architectuur):

1. Het rechtstreeks gerapporteerde standaardbedrag voor dividend aan de aandeelhouders van
   de moedermaatschappij, en voor betaalde inkoop van eigen aandelen.
2. Ontbreekt dat, een afleiding die de publicatie eenduidig onderbouwt. Voorbeeld: totaal
   betaald dividend min het gemelde dividend aan minderheidsaandeelhouders.
3. Anders blijft het bedrag open.

Meldt de publicatie alleen een totaal dat ook dividend aan minderheidsaandeelhouders kan
bevatten, dan heet het bedrag "hoogstens". Inkoop is het bruto betaalde bedrag, vóór
verrekening van uitgifte. Een eigen begrip telt alleen via de verankering of de rekenrelaties.

**Een ontbrekende post is alleen nul** als de financieringskasstroom volgens de
rekenrelaties sluit én de XBRL-begrippen en relaties de betaling in alle andere posten
uitsluiten. Kan een eigen, gecombineerde of overige post de betaling bevatten, dan blijft
het bedrag open.

**Uitkeringsrendement.** Deel dividend, inkoop en hun som door de beurswaarde waarmee 07b
het kasrendement berekent, met dezelfde rekendatum en wisselkoers.

**Verhouding tot de kas.** Deel de som door **Kas na leases en rente** van hetzelfde boekjaar.
Behoud de reden voor elk voorbehoud, zoals "vóór aflossing van financiële leases".

**Kas en uitkering per jaar.** Neem de boekjaren die Verdienkracht voor de kas toont, standaard
vijf. Bepaal dividend en inkoop per boekjaar volgens de volgorde hierboven, uit het jaarverslag
over dat jaar en anders uit het vergelijkende cijfer van het volgende verslag. Het verschil is
kas min dividend min inkoop, in de valuta van het jaarverslag. De verhouding over de periode is
de som van de uitkeringen gedeeld door de som van de kas over dezelfde jaren. Tel jaren mee
met een bedrag of bruikbare grens voor beide. Hebben minstens twee van die jaren een
kasbedrag, houd dan net als bij Verdienkracht jaren met alleen een bovengrens voor de kas
apart. Hun staven blijven staan. Noem onder de grafiek welke jaren meetellen en welke apart staan.
Deze kaart heeft geen beurswaarde nodig.

**Grenzen.** Reken per jaar en over de periode alleen percentages bij een positieve noemer.
Een grens op de uitkering geldt in dezelfde richting voor het rendement en het aandeel
van de kas, en omgekeerd voor kas min uitkering. Bij kas "hoogstens" is het aandeel
"minstens" als de kas positief is, en het verschil "hoogstens". Zo bewijst een positieve
bovengrens geen overschot. Werken grenzen elkaar tegen of staat een positieve noemer
niet vast, laat dan alleen de betrokken uitkomst open met de reden.

**Koersverloop met dividend.** Tel de dividenden per aandeel van de gekozen notering op waarvan
de ex-datum na de begindag en uiterlijk op de einddag van de lijn valt. Reken met
(eindkoers + dividend) / beginkoers − 1. Er is geen herbelegging. Gebruik de dividendreeks
van EODHD voor dezelfde notering, in de valuta van de koers en op de aandelenbasis van de lijn.
Dividend per notering hoort net als de koers bij de beursnotering.

**Plaats.** Volg de [architectuur](../../../../CLAUDE.md#architectuur). Normalisatie bepaalt
dividend en inkoop per publicatie en periode, Analyse rekent en bewaart de uitkomst bij Prijs,
Rapportage toont. Het ophalen van de dividendreeks loopt via de applicatie en eerst via Opslag.

## Wanneer een uitkomst open blijft

| Situatie | Wat ik zie |
|---|---|
| Dividend of inkoop ontbreekt | Dat deel open met de reden. Het andere deel blijft staan. Een bekend bedrag geeft een minimum ("minstens"). Een bovengrens alleen volstaat daarvoor niet |
| Beurswaarde is open | Rendement open met de reden uit 07. Bedragen en verhouding tot de kas blijven staan |
| Kas van het boekjaar ontbreekt | Rendement blijft staan, zonder verhouding tot de kas |
| Kas is nul of negatief | De bedragen naast elkaar, zonder percentage van de kas |
| Dividend, inkoop of kas van een jaar ontbreekt | De staaf toont de grens voor het verschil met "hoogstens" of "minstens". Alleen zonder bruikbare grens blijft het verschil open met de reden. De andere jaren blijven staan |
| Minder dan twee jaren tellen mee | De staven blijven staan, zonder verhouding over de periode |
| Dividend in een andere valuta dan de koers | Verandering met dividend open met de reden |
| Dividendreeks ontbreekt of dekt niet de hele gekozen periode tot en met de einddag | Verandering met dividend open met de reden. De koersverandering blijft staan |
| De levering dekt de hele periode en bevat daarin geen ex-datum na de begindag | "geen dividend in deze periode" |
| Banken en verzekeraars | Geen tegel Uitkeringsrendement en geen kaart "Draagt de kas de uitkering?". De drie tegels van [07g](../07g-koers-tegenover-boekwaarde/spec.md) blijven gelijk. De koersgrafiek toont wel het dividend |

## Bronproef

Gedaan op 22 december 2026 met de XBRL-bestanden bij filings.xbrl.org en de SEC en de
dividendreeksen van EODHD.

**De tegel**

| Onderneming | Dividend | Inkoop | Kas na leases en rente | Uitkering / kas |
|---|---:|---:|---:|---:|
| Shell 2025, miljoen USD | 8.472 | 13.879 | ≈ 16.507 | ≈ 135% |
| Ahold Delhaize 2025, miljoen EUR | 1.070 | 1.008 | 2.378 | 87% |
| Netflix 2025, miljoen USD | open | 9.127 | 9.461 | minstens 96% |
| Sligro 2024, miljoen EUR | hoogstens 13 | open (gecombineerde post) | open | open |

- **Shell.** [Jaarverslag 2025](https://filings.xbrl.org/21380068P1DRHMJ8KU70/2025-12-31/ESEF/GB/0/21380068P1DRHMJ8KU70-2025-12-31-T01.json):
  `DividendsPaidToEquityHoldersOfParentClassifiedAsFinancingActivities` 8.472 en
  `PaymentsToAcquireOrRedeemEntitysShares` 13.879. Het totaal `DividendsPaid` is 8.619 en
  bevat 147 aan minderheidsaandeelhouders. De beurswaarde van 07b is
  249.969,509 miljoen EUR × 1,07044 = 267.577 miljoen USD. Dat geeft 3,2%, 5,2% en samen 8,4%.
- **Ahold Delhaize.** [Jaarverslag 2025](https://filings.xbrl.org/724500C9GNBV20UYRX36/2025-12-28/ESEF/NL/0/aholddelhaize-2025-12-28-en.json):
  `DividendsPaidClassifiedAsFinancingActivities` en `PaymentsToAcquireOrRedeemEntitysShares`
  geven respectievelijk 1.070 en 1.008 in 2025 en 1.037 en 1.000 in de vergelijkende kolom 2024.
  In beide jaren bevestigt `DividendsPaid` op `ComponentsOfEquityAxis` met
  `EquityAttributableToOwnersOfParentMember` het volledige dividend voor de aandeelhouders
  van de moeder. In 2025 is de uitkering dus 2.078, afgerond 87% van de kas.
  De beurswaarde is open, dus het rendement ook.
- **Netflix.** De SEC kent voor Netflix geen dividendpost en wel
  [`PaymentsForRepurchaseOfCommonStock`](https://data.sec.gov/api/xbrl/companyconcept/CIK0001065280/us-gaap/PaymentsForRepurchaseOfCommonStock.json)
  van 9.127 miljoen USD. Bij 63,07 USD en 4.106.325.903 aandelen is dat 3,5% van de beurswaarde.
  De [financieringskasstroom](https://www.sec.gov/Archives/edgar/data/1065280/000106528026000034/nflx-20251231.htm)
  sluit inclusief 5.806 duizend USD aan uitgaven onder `Other financing activities`.
  Die post sluit dividend niet uit. De inkoop alleen geeft dus een minimum van 3,5%
  van de beurswaarde en 96% van de kas. De afzonderlijke dividendreeks bij de koers
  bewijst geen nul in het jaarverslag.
- **Sligro.** Het [jaarverslag 2024](https://filings.xbrl.org/724500YLB8OA6WK5CH48/2024-12-31/ESEF/NL/0/724500YLB8OA6WK5CH48-2024-12-31-0-nl.json)
  meldt 13 onder `DividendsPaidClassifiedAsFinancingActivities`. Ook `DividendsPaid`
  met `RetainedEarningsMember` is 13. Dat geeft de vermogenspost aan, maar benoemt
  de ontvangers niet afzonderlijk. Aan aandeelhouders van de moeder is dus hoogstens
  13 miljoen EUR betaald. De inkoop staat in een eigen begrip
  samen met de verkoop van eigen aandelen. Zelfs bij een sluitend totaal bewijst het saldo
  noch de bruto inkoop noch dat die nul was. De inkoop blijft open.

**Kas en uitkering per jaar, Shell, miljoenen USD**

| | 2021 | 2022 | 2023 | 2024 | 2025 | 2021–2025 |
|---|---:|---:|---:|---:|---:|---:|
| Dividend | 6.253 | 7.405 | 8.393 | 8.668 | 8.472 | 39.191 |
| Inkoop | 2.889 | 18.437 | 14.617 | 13.898 | 13.879 | 63.720 |
| Uitkering | 9.142 | 25.842 | 23.010 | 22.566 | 22.351 | 102.911 |
| Kas na leases en rente | ≈ 17.723 | ≈ 38.487 | ≈ 23.141 | ≈ 27.759 | ≈ 16.507 | ≈ 123.617 |
| Kas min uitkering | ≈ +8.581 | ≈ +12.645 | ≈ +131 | ≈ +5.193 | ≈ −5.844 | ≈ +20.706 |

De ESEF-verslagen over
[2021](https://filings.xbrl.org/21380068P1DRHMJ8KU70/2021-12-31/ESEF/GB/0/21380068P1DRHMJ8KU70-2021-12-31-T01.json),
[2022](https://filings.xbrl.org/21380068P1DRHMJ8KU70/2022-12-31/ESEF/GB/0/21380068P1DRHMJ8KU70-2022-12-31.json),
[2023](https://filings.xbrl.org/21380068P1DRHMJ8KU70/2023-12-31/ESEF/GB/0/21380068P1DRHMJ8KU70-2023-12-31.json),
[2024](https://filings.xbrl.org/21380068P1DRHMJ8KU70/2024-12-31/ESEF/GB/0/21380068P1DRHMJ8KU70-2024-12-31-T01.json)
en 2025 melden de twee bedragen per jaar rechtstreeks onder dezelfde twee IFRS-begrippen
als bij de tegel van Shell. De kas is die van Verdienkracht.
102.911 / 123.617 = 83%. Over 2023–2025 alleen is het 67.927 / 67.407 = 101%.

Shell meldt over 2023 onder `DividendsPaidToNoncontrollingInterestsClassifiedAsFinancingActivities`
764 miljoen USD dividend aan minderheidsaandeelhouders.
Dat is meer dan ≈ +131. Het verschil op de kaart is dus geen vrij restant na alle dividenden.

Bij Ahold Delhaize is het verschil in 2024 +133 miljoen EUR (2.170 − 2.037)
en in 2025 +300 (2.378 − 2.078). De eerdere jaren zijn in deze proef niet nagegaan.

Bij Netflix sluit de [financieringskasstroom van 2022](https://www.sec.gov/Archives/edgar/data/1065280/000106528023000035/nflx-20221231.htm)
met alleen schuldaflossing en aandelenuitgifte (−700.000 + 35.746 = −664.254 duizend USD).
Bij bevestiging door de XBRL-rekenrelaties zijn dividend en inkoop nul. De inkoop over
[2023 en 2024](https://www.sec.gov/Archives/edgar/data/1065280/000106528025000044/nflx-20241231.htm)
en 2025 bedraagt afgerond 6.045 + 6.264 + 9.127 = 21.436 miljoen USD. Met de kas uit de
[schets voor Netflix](../../../../docs/ontwerp/prijs-07c-07g/netflix.html) is dat over
2022–2025 minstens 86% van 24.928 miljoen USD.

**De koersgrafiek, één jaar tot 22 december 2026**

| Aandeel | Zonder dividend | Dividend per aandeel | Met dividend |
|---|---:|---|---:|
| Shell · Amsterdam | +47,3% | 0,31879 + 0,33756 + 0,33834 + 0,35296 = 1,34765 EUR | +51,6% |
| Ahold Delhaize · Amsterdam | +3,7% | 0,73 + 0,51 = 1,24 EUR | +7,2% |
| Sligro · Amsterdam | −5,7% | 0,10 + 0,30 = 0,40 EUR | −1,6% |
| Netflix · VS | −32,2% | geen | −32,2% |

Het slotdividend van Ahold Delhaize van 0,73 EUR staat ook in het jaarverslag over 2025.
De overige bedragen zijn niet onafhankelijk bevestigd. Shell stelt het dividend in USD vast;
EODHD levert voor Amsterdam het bedrag in EUR.

## Acceptatietest eigenaar

Open in **Mijn aandelen** de vier aandelen uit 07 en kies **Prijs**. De tegel geldt bij de
slotkoersen van 21 december 2026, de koersgrafiek bij één jaar tot 22 december 2026.

| Aandeel | Uitkeringsrendement | Dividend · inkoop | Van de kas | Koers zonder · met dividend |
|---|---:|---|---:|---|
| Shell · Amsterdam | ≈ 8,4% | 3,2% · 5,2% | ≈ 135% | +47,3% · +51,6% |
| Ahold Delhaize · Amsterdam | Open met de reden uit 07 | hoogstens 1.070 · 1.008 miljoen EUR | hoogstens 87% | +3,7% · +7,2% |
| Sligro · Amsterdam | Open | hoogstens 13 miljoen EUR · bruto inkoop open (2024) | open | −5,7% · −1,6% |
| Netflix · VS | 3,5% of minstens 3,5% | dividend nul of open · 3,5% | 96% bij nul, anders minstens 96% | −32,2% · geen dividend |

1. **Shell.** Reken na: (8.472 + 13.879) / 267.577 = 8,4% en 22.351 / 16.507 = 135%.
   In **Bekijk bedragen** van de koersgrafiek staan vier dividenden met hun ex-datum.
   (45,675 + 1,34765) / 31,01 − 1 = 51,6%.
2. **Ahold Delhaize.** Met de bevestiging uit de bronproef zijn de grenzen in de tabel
   bereikt (1.070 miljoen EUR en afgerond 87%). De kaart toont +133 miljoen EUR in 2024 en +300 miljoen EUR in 2025.
   Ontbreekt afzonderlijk XBRL-bewijs voor dividend aan aandeelhouders van de moeder,
   dan volstaan hoogstens 1.070 miljoen EUR dividend en hoogstens 87% in 2025 en
   overschotten van minstens 133 miljoen EUR in 2024 en minstens 300 miljoen EUR in 2025.
3. **Netflix.** Ik zie waarom dividend nul is, of dat het open is en de som "minstens" heet.
   Bij open dividend toont de staaf voor 2025 hoogstens +334 miljoen USD (9.461 − 9.127).
   Dat bewijst geen overschot. Het jaar telt mee met minstens 9.127 miljoen USD aan uitkering.
   Bij bevestigde nul in 2022 lees ik minstens 86% over 2022–2025. Ontbreekt voor 2022
   ook een bruikbare grens, dan lees ik minstens 92% over 2023–2025 (21.436 / 23.309).
   De kaart noemt 2021
   apart met hoogstens −132 miljoen USD kas en 600 miljoen USD inkoop. De staaf blijft staan.
   Het voorbehoud "vóór aflossing van financiële leases" staat bij de verhouding tot de kas.
4. Kies **5 jaar**. De verandering met dividend telt alle dividenden van die periode.
   Reikt de levering niet tot de einddag, dan zie ik alleen de koersverandering en de reden.
5. **Shell, kaart "Draagt de kas de uitkering?".** Ik zie vijf staven: ≈ +8.581 · ≈ +12.645 ·
   ≈ +131 · ≈ +5.193 · ≈ −5.844 miljoen USD. Alleen die van 2025 ligt gearceerd onder de nullijn.
   De kaart en de tegel vermelden de groepskas vóór dividend aan minderheidsaandeelhouders.
   De zin noemt ≈ 83% over 2021–2025. In de tegel staan de streeplijnen op ≈ 6,2% en ≈ 9,2%.
6. Bekijk Prijs op een telefoon. De tegel houdt beide delen en de verhouding tot de kas.
   In de kaart blijven per jaar de staaf, het verschil en beide bedragen of hun voorbehoud zichtbaar.

Controleer dat Verdienkracht en de bestaande tegels gelijk blijven.

## Buiten deze stap

- Dividend per aandeel door de jaren en het effect van inkoop en uitgifte op het aantal
  aandelen. Dat is stap 11.
- Uitgifte en aandelenbeloning verrekenen tot een netto uitkering.
- Herbelegd dividend en een koerslijn inclusief dividend.
- Schuld in de prijs. De ondernemingswaarde volgt na stap 10, die de bruto schuld vaststelt.
- Dividendbelasting en keuzedividend in aandelen.
- De uitkering van banken en verzekeraars tegenover hun kapitaal.
