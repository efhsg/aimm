# Stap 07g — Koers tegenover boekwaarde bij banken en verzekeraars

**Status:** accepted

## Resultaat

**Hoeveel keer het eigen vermogen betaal ik voor deze bank of verzekeraar, en wat verdient zij daarop?**

Bij een bank of verzekeraar toont **Prijs** nu alleen de koersgrafiek en de melding
"Nog niet voor deze onderneming". Bij deze bedrijven is het eigen vermogen de grondstof
van de winst. De prijs lees ik daarom af aan drie getallen die bij elkaar horen.

1. **Koers / boekwaarde.** De beurswaarde gedeeld door het eigen vermogen van de gewone
   aandeelhouders, en ook zonder goodwill en andere immateriële activa.
2. **Rendement op boekwaarde.** De winst voor gewone aandeelhouders als percentage van
   datzelfde eigen vermogen, na belasting.
3. **Koers / winst.** Zoals [stap 07](../07-huidige-prijs/spec.md) die voor
   reguliere ondernemingen toont.

Bij Bank of America betaal ik op 21 december 2026 1,2 keer de boekwaarde en 1,6 keer de
tastbare boekwaarde. De bank verdiende over 2025 10,5% op die boekwaarde. Op wat ik betaal
is dat 9,0%. Koers / winst is 12,3.

Een hoge koers / boekwaarde is niet vanzelf duur. Progressive kost 4,3 keer de boekwaarde en
verdient er 37,3% op: 8,7% op de koers. NN Group kost 1,1 keer de boekwaarde en verdient
5,8%: 5,2% op de koers. Er komt geen oordeel en geen kleur bij.
De voorbeelden veronderstellen dat de bronbedragen en de beurswaarde vaststaan.

Ontbreken in een oudere levering de XBRL-bijlagen van het laatste 10-K, dan zie ik bij
de getroffen uitkomsten dat ik op **Verdienkracht** kan kiezen voor **Opnieuw ophalen**.
Bij ophalen horen ook voor banken en verzekeraars het voorblad en de benodigde
XBRL-relaties van dat verslag bij de levering. De bouwer beslist welke bewerking nodig is.

## Uitgangspunt

De koers, de rekendatum, het aantal aandelen, de aandelensoort en de keuze van het begrip
winst per aandeel volgen 07 en [07a](../07a-koersverloop/spec.md). De koersgrafiek
blijft gelijk. Verdienkracht verandert niet.

Verdienkracht toont bij [banken](../../../../docs/theorie/banken/rekenkader.md#rendement-op-eigen-vermogen)
en [verzekeraars](../../../../docs/theorie/verzekeraars/rekenkader.md) al een rendement op eigen
vermogen: vóór belasting, op het gemiddelde eigen vermogen van de hele groep. Het rendement
in deze stap is een ander getal: na belasting, voor gewone aandeelhouders, op de eindstand.
Het hoort bij de prijs die de gewone aandeelhouder betaalt. Beide namen maken het verschil zichtbaar.

## Weergave

Het [ontwerp voor Prijs na 07c–07g](../../../../docs/ontwerp/prijs-07c-07g/design.md) toont deze stap
in de [schets voor Bank of America](../../../../docs/ontwerp/prijs-07c-07g/bank-of-america.html), samen met de andere stappen.
Erwin koos daarin op 23 december 2026 voor alleen de drie tegels, zonder extra kaart.

Volg het [ontwerp van AIMM](../../../../docs/ontwerp/design.md), vooral
[Prijs](../../../../docs/ontwerp/design.md#prijs), de
[opbouw van een tegel](../../../../docs/ontwerp/design.md#opbouw-van-een-tegel) en
[onzekerheid](../../../../docs/ontwerp/design.md#6-onzekerheid). De bouwer werkt dat ontwerp bij.

De melding "Nog niet voor deze onderneming" vervalt. Er komen drie tegels, met Bank of America
als voorbeeld.

| Tegel | Periode | Getal | Vergelijking | Status |
|---|---|---|---|---|
| Koers / boekwaarde | balans 31 december 2025 | **1,2** | 1,6 zonder goodwill en immateriële activa | Preferente aandelen van 25.992 miljoen USD tellen niet mee · het aantal aandelen is van 29 oktober 2026 |
| Rendement op boekwaarde | winst 2025 | **10,5%** | 9,0% op de koers van 21 december 2026 | Na belasting, voor gewone aandeelhouders, op de eindstand |
| Koers / winst | winst 2025 | **12,3** | Koers 46,90 USD tegenover 3,81 USD winst per aandeel | Zoals 07 |

**Bekijk bedragen** toont in de volgorde van de berekening: koers, aantal aandelen, beurswaarde
van de gewone aandelen, eigen vermogen van de aandeelhouders, wat daarvan niet aan gewone
aandeelhouders toekomt, de boekwaarde, goodwill en immateriële activa, de winst en de drie
uitkomsten, elk met **Herkomst**. Hier zie ik waarom het rendement op de koers kan afwijken
van het omgekeerde van koers / winst. Het eerste deelt de hele jaarwinst voor gewone
aandeelhouders door de beurswaarde met het aantal aandelen van 07. De verwaterde winst per
aandeel gebruikt het gewogen gemiddelde aantal aandelen na verwatering over het boekjaar.

## Methode

**Boekwaarde.** Het eigen vermogen dat aan de gewone aandeelhouders toekomt op de laatste
jaarbalans. De volgorde is die van de [architectuur](../../../../CLAUDE.md#architectuur):

1. Het rechtstreeks gerapporteerde eigen vermogen van de aandeelhouders van de moedermaatschappij.
2. Trek daarvan af wat erin zit en niet aan gewone aandeelhouders toekomt: preferente aandelen
   en andere eigenvermogensinstrumenten, zoals eeuwigdurende achtergestelde leningen.
   Trek alleen gemelde bedragen af waarvan de XBRL-feiten en relaties opname in het totaal bewijzen.
3. De boekwaarde staat vast als het restant aantoonbaar aan gewone aandeelhouders toekomt.
   Zo volstaat een volledige uitsplitsing in XBRL die aansluit op het totaal en na aftrek alleen
   gewoon aandelenkapitaal, agio en bijbehorende reserves en resultaten bevat. Een ontbrekende
   post of de plaats van een post op de balans bewijst dat niet. Bij twijfel geldt "hoogstens".

Minderheidsbelangen tellen niet mee.

**Tastbare boekwaarde.** De boekwaarde min de rechtstreeks gerapporteerde goodwill en andere
immateriële activa. Ontbreekt die post, dan vervalt alleen deze vergelijking.

**Beurswaarde van de gewone aandelen.** De koers maal het aantal gewone aandelen van 07.
Preferente aandelen zonder eigen notering onder deze ISIN breken het bewijs van één soort
gewone aandelen niet, mits hun boekwaarde volgens regel 2 is afgetrokken. Zijn er meer
soorten gewone aandelen, dan geldt de regel van 07.

**Koers / boekwaarde.** Beurswaarde gedeeld door boekwaarde, na omrekening met de wisselkoers
en rekendatum van 07a als de valuta verschillen.

**Winst voor gewone aandeelhouders.** Het rechtstreeks gerapporteerde bedrag. Ontbreekt dat,
dan de winst van de aandeelhouders van de moedermaatschappij min de gemelde vergoeding op de
andere eigenvermogensinstrumenten, ook als die al buiten het bedrag van regel 1 staan.
Er hoeft geen vergoeding af als bijvoorbeeld uit de XBRL-uitsplitsing volgens regel 3
en het verloop van het totale eigen vermogen blijkt dat er gedurende het boekjaar alleen
gewoon eigen vermogen en eventuele minderheidsbelangen waren. Een ontbrekende post
bewijst geen nul. Staat de vergoeding niet vast, dan heet de afgeleide winst "hoogstens".

**Rendement op boekwaarde.** Winst voor gewone aandeelhouders gedeeld door de boekwaarde van
dezelfde balansdatum. **Op de koers** is dezelfde winst gedeeld door de beurswaarde.
Bij verlies is het rendement negatief.

**Koers / winst.** Koers gedeeld door de verwaterde winst per aandeel, volgens 07.

**Plaats.** Volg de [architectuur](../../../../CLAUDE.md#architectuur). Normalisatie bepaalt de
bedragen per publicatie en periode binnen het model van banken en dat van verzekeraars.
Analyse rekent en bewaart de uitkomst bij Prijs, Rapportage toont. Deel alleen wat dezelfde
betekenis heeft. Openen haalt geen jaarstukken op.

## Wanneer een uitkomst open blijft

De grenzen gelden alleen bij een positieve noemer en met vermelding van de reden.
Ze gelden ook voor de tastbare vergelijking.

| Situatie | Wat ik zie |
|---|---|
| Aantal aandelen of soort onzeker volgens 07 | Koers / boekwaarde en rendement op de koers open met de reden uit 07. Rendement op boekwaarde en koers / winst blijven staan |
| Alleen boekwaarde "hoogstens" | Koers / boekwaarde "minstens". Rendement op boekwaarde bij winst "minstens", bij verlies "hoogstens", bij nulresultaat 0% |
| Alleen winst "hoogstens" | Rendement op boekwaarde en op de koers beide "hoogstens" |
| Boekwaarde en winst beide "hoogstens" | Rendement op boekwaarde open omdat beide bedragen onzeker zijn. Koers / boekwaarde "minstens" en rendement op de koers "hoogstens" |
| Goodwill en immateriële activa niet gemeld | Geen tastbare vergelijking, met de reden |
| Boekwaarde nul of negatief | "Niet zinvol", met het bedrag |
| Verlies | Negatief rendement. Koers / winst toont het verlies, zoals 07 |
| Wisselkoers van de nieuwste dag ontbreekt | De laatst berekenbare dag, zoals 07a |
| Reguliere onderneming | Deze tegels ontbreken. De tegels van 07 blijven |

## Bronproef

Gedaan op 22 december 2026 met de jaarverslagen over 2025 en de slotkoersen van 21 december 2026.
Bedragen in miljoenen van de valuta van het jaarverslag. De tabel geeft rekenvoorbeelden.
Voor ING en NN Group is de volledige opbouw van het gewone eigen vermogen in XBRL niet
geverifieerd, evenmin als de grondslag van de 6.327 winst bij ING. De pdf's dienen
alleen ter vergelijking.

| | Bank of America (USD) | ING (EUR) | NN Group (EUR) | Progressive (USD) |
|---|---:|---:|---:|---:|
| Eigen vermogen aandeelhouders | 303.243 | 49.698 | 19.078 | 30.323 |
| Niet voor gewone aandeelhouders | 25.992 | — | — | — |
| **Boekwaarde** | 277.251 | 49.698 | 19.078 | 30.323 |
| Goodwill en immateriële activa | 70.821 | 1.510 | 1.189 | niet nagegaan |
| Winst voor gewone aandeelhouders | 29.055 | 6.327 | 1.102 | 11.308 |
| Koers | 46,90 | 26,79 | 81,42 | 224,52 |
| Aantal aandelen | 6.900.209.006 | 2.824.860.687 | 257.936.648 | 579.362.175 |
| Beurswaarde | 323.620 | 75.678 | 21.001 | 130.078 |
| **Koers / boekwaarde** | 1,2 | 1,5 | 1,1 | 4,3 |
| Zonder goodwill en immateriële activa | 1,6 | 1,6 | 1,2 | — |
| **Rendement op boekwaarde** | 10,5% | 12,7% | 5,8% | 37,3% |
| Op de koers | 9,0% | 8,4% | 5,2% | 8,7% |
| Winst per aandeel, verwaterd | 3,81 | 2,12 | 4,17 | 19,23 |
| **Koers / winst** | 12,3 | 12,6 | 19,5 | 11,7 |

- **Bank of America.** De [SEC](https://data.sec.gov/api/xbrl/companyfacts/CIK0000070858.json)
  meldt `StockholdersEquity` 303.243, `PreferredStockIncludingAdditionalPaidInCapital` 25.992,
  `Goodwill` 69.021, `IntangibleAssetsNetExcludingGoodwill` 1.800 en
  `NetIncomeLossAvailableToCommonStockholdersBasic` 29.055. Het aantal aandelen staat op het
  voorblad van het 10-Q van 30 oktober 2026. Er staan 3.991.164 preferente aandelen uit.
  De [eigen vergelijking van de bank, bijlage A](https://www.sec.gov/Archives/edgar/data/70858/000119312526118929/d43888ddef14a1.pdf#page=94)
  geeft op 31 december 2025 dezelfde 38,44 USD per aandeel (277.251 / 7.212 miljoen aandelen).
  Tastbaar meldt de bank 28,73 USD tegen 28,62 bij AIMM (206.430 / 7.212). De bank trekt
  1.841 in plaats van 1.800 aan overige immateriële activa af en telt 825 aan latente
  belastingverplichtingen terug. Dat geeft 207.214 in plaats van 206.430. Beide geven 1,6
  bij de beurswaarde uit de proef. De bank rapporteert 10,59% op het gemiddelde gewone
  eigen vermogen, AIMM 10,5% op de eindstand.
- **ING.** [Jaarverslag 2025](https://filings.xbrl.org/549300NYKK9MWM7GGW15/2025-12-31/ESEF/NL/0/ing-2025-12-31-en.json):
  `EquityAttributableToOwnersOfParent` 49.698. De [uitsplitsing van ING](https://ing.com/binaries/content/assets/documents/fixed-income-group/2026-03-11---ing-group-registration-document.pdf#page=55)
  sluit aan met aandelenkapitaal 30 + agio 17.116 + herwaardering 413 − pensioenherwaardering 345
  − valutaomrekening 2.774 + overige reserves 35.258 = 49.698. ING meldt
  [17,12 EUR per aandeel eind 2025](https://ing.com/binaries/content/assets/documents/results/4qfy2025/4qfy2025-ing-press-release.pdf#page=6).
  Met het aantal van EODHD is dat 17,59 EUR. Dat aantal heeft geen bevestigde balansdatum.
- **HSBC Holdings.** De [IFRS-jaarrekening 2025](https://www.hsbc.com/-/files/hsbc/investors/hsbc-results/2025/annual/pdfs/hsbc-holdings-plc/260225-annual-report-and-accounts-2025.pdf)
  bevat in 198.225 miljoen USD aandeelhoudersvermogen 20.716 aan andere eigenvermogensinstrumenten
  (eeuwigdurende achtergestelde converteerbare effecten). De aansluiting bij *Net asset value
  and tangible net asset value per ordinary share* bevestigt 177.509 voor gewone aandeelhouders.
  Dit is een vergelijking met de pdf. Of AIMM de 198.225 en 20.716 via het ESEF-register
  als XBRL-feiten kan krijgen, is niet vastgesteld.
- **NN Group.** [Jaarverslag 2025](https://filings.xbrl.org/724500OHYNDT9OY6Q215/2025-12-31/ESEF/NL/0/724500OHYNDT9OY6Q215-2025-12-31-1-en.json):
  het totale eigen vermogen van 21.155 bestaat uit 19.078 voor de aandeelhouders, 1.984 aan
  eeuwigdurende achtergestelde leningen en 93 aan minderheidsbelangen. De leningen staan dus
  al buiten de 19.078. De winst van 1.188 min de vergoeding van 86 op die leningen is 1.102.
  De vergoeding staat in een eigen begrip en telt alleen via de verankering of de rekenrelaties.
- **Progressive.** De [SEC](https://data.sec.gov/api/xbrl/companyfacts/CIK0000080661.json)
  meldt 30.323 eigen vermogen, 11.308 winst voor gewone aandeelhouders en nul dividend op
  preferente aandelen. Dat dividend bewijst niet dat er nul preferente aandelen uitstaan.

**Het aantal aandelen komt niet uit de jaarbalans.** ING en NN Group melden in XBRL geen
aantal uitstaande aandelen. Een boekwaarde per aandeel op de balansdatum kan daardoor niet
voor elk bedrijf. Daarom deelt deze stap de beurswaarde van 07 door het eigen vermogen.
Het aantal is dan van een latere datum dan de balans. Bij Bank of America daalde het van
7.212 miljoen op 31 december 2025 naar 6.900 miljoen eind oktober 2026. De statusregel noemt de datum.

**EODHD levert het aantal voor ING en NN Group**, zonder peildatum. Of 07 daarbij één soort
aandelen bewijst, is in deze proef niet nagegaan.

## Acceptatietest eigenaar

Open **Prijs** bij Bank of America. Ontbreken de 10-K-bijlagen, controleer dan de melding,
kies op **Verdienkracht** eenmaal **Opnieuw ophalen** en open **Prijs** opnieuw.
Controleer via **Herkomst** het voorblad voor de aandelensoort en de opname van de
preferente aandelen in het eigen vermogen. De waarden gelden bij de slotkoers van 21 december 2026.

1. De melding "Nog niet voor deze onderneming" is weg. Er staan drie tegels: 1,2 · 10,5% · 12,3.
2. Reken na in **Bekijk bedragen**: 303.243 − 25.992 = 277.251 miljoen USD.
   46,90 × 6.900.209.006 = 323.620 miljoen USD. 323.620 / 277.251 = 1,2.
3. Zonder goodwill en immateriële activa: 277.251 − 70.821 = 206.430, en 323.620 / 206.430 = 1,6.
4. 29.055 / 277.251 = 10,5% en 29.055 / 323.620 = 9,0%. 46,90 / 3,81 = 12,3.
   **Bekijk bedragen** verklaart het verschil tussen 9,0% en 3,81 / 46,90 = 8,1% met het
   aantal van 29 oktober 2026 tegenover het verwaterde jaargemiddelde over 2025.
5. De statusregel noemt de preferente aandelen en de datum van het aantal aandelen.
6. Op Verdienkracht staat nog steeds 12,6% rendement vóór belasting over 2025. De naam op
   Prijs maakt duidelijk waarom daar 10,5% staat.
7. Open Prijs bij Shell. De tegels zijn gelijk gebleven en deze drie ontbreken.
8. Bekijk Prijs op een telefoon. Elke tegel houdt getal, vergelijking en statusregel.

**Proef in de Loop.** Leg vooraf ontbrekende leveringen vast en ververs
zo nodig die van Bank of America en Progressive voor de 10-K-bijlagen. Reken daarna
uitsluitend met vastgelegde leveringen en koersen, zonder iets op te halen.

Bij ING, NN Group en Progressive gelden de verhoudingen met de beurswaarde alleen als
07 die vaststelt. Anders blijven ze open met de reden uit 07. Dat geldt bij Progressive
ook zonder gemeld aantal van nul preferente aandelen op of na het verslageinde.

Pas bij onvolledig XBRL-bewijs de tabel onder **Wanneer een uitkomst open blijft** toe.
Blijft volgens regel 3 onzeker wat aan gewone aandeelhouders toekomt, dan is de boekwaarde
bij ING hoogstens 49.698 en bij NN Group hoogstens 19.078. Bij bewezen beurswaarde is
koers / boekwaarde dan respectievelijk minstens 1,5 en minstens 1,1.
Is bij ING 6.327 alleen bewezen als winst van de aandeelhouders van de moedermaatschappij
en staat de vergoeding niet vast, dan is de winst hoogstens 6.327. Bij vaste boekwaarde
is het rendement dan hoogstens 12,7%. Zijn beide bedragen onzeker, dan blijft dat rendement open.

| Onderneming | Verwacht |
|---|---|
| ING | 1,5 · 12,7% · 12,6 |
| NN Group | 1,1 · 5,8% · 19,5. De eeuwigdurende leningen zijn niet afgetrokken van 19.078. Zonder bewezen vergoeding geldt winst hoogstens 1.188 en bij vaststaande boekwaarde rendement hoogstens 6,2% |
| Progressive | 4,3 · 37,3% · 11,7 |
| HSBC Holdings 2025 (alleen bij een XBRL-totaal van 198.225 miljoen USD) | 198.225 − 20.716 = 177.509 miljoen USD. Zonder bewijs van opname van de 20.716 hoogstens 198.225 met de reden |

Controleer met een echte ESEF-levering dat de eeuwigdurende instrumenten binnen het
aandeelhoudersvermogen precies één keer zijn afgetrokken. Bewijst de levering van HSBC
dat niet of ontbreekt ze, gebruik dan een andere bank en vermeld de publicatie, de
XBRL-feiten en de aansluiting op de boekwaarde. Zonder zo'n voorbeeld blijft dit deel
van de proef open. Meld welk bewijs ontbreekt.

## Buiten deze stap

- Verwerking van IFRS-jaarverslagen op formulier 20-F.
- De historie van koers / boekwaarde en de vergelijkingen van 07b tot en met 07f.
- Kapitaalratio's, solvabiliteit en de kwaliteit van de kredietportefeuille.
- Een waarde uit het rendement boven de kapitaalkosten. Dat vraagt de kapitaalkosten van stap 13.
- Koers / boekwaarde voor reguliere ondernemingen.
- Het uitkeringsrendement van [07e](../../07e-uitkering-in-de-prijs/spec.md) voor banken en verzekeraars.
