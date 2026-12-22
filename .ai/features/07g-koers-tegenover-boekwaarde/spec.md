# Stap 07g — Koers tegenover boekwaarde bij banken en verzekeraars

**Status:** draft

## Resultaat

**Hoeveel keer het eigen vermogen betaal ik voor deze bank of verzekeraar, en wat verdient zij daarop?**

Bij een bank of verzekeraar toont **Prijs** nu alleen de koersgrafiek en de melding
"Nog niet voor deze onderneming". Bij deze bedrijven is het eigen vermogen de grondstof
van de winst. De prijs lees ik daarom af aan drie getallen die bij elkaar horen.

1. **Koers / boekwaarde.** De beurswaarde gedeeld door het eigen vermogen van de gewone
   aandeelhouders, en ook zonder goodwill en andere immateriële activa.
2. **Rendement op boekwaarde.** De winst voor gewone aandeelhouders als percentage van
   datzelfde eigen vermogen, na belasting.
3. **Koers / winst.** Zoals [stap 07](../.archive/07-huidige-prijs/spec.md) die voor
   reguliere ondernemingen toont.

Bij Bank of America betaal ik op 21 december 2026 1,2 keer de boekwaarde en 1,6 keer de
tastbare boekwaarde. De bank verdiende over 2025 10,5% op die boekwaarde. Op wat ik betaal
is dat 9,0%. Koers / winst is 12,3.

Een hoge koers / boekwaarde is niet vanzelf duur. Progressive kost 4,3 keer de boekwaarde en
verdient er 37,3% op: 8,7% op de koers. NN Group kost 1,1 keer de boekwaarde en verdient
5,8%: 5,2% op de koers. Er komt geen oordeel en geen kleur bij.
De bouwer beslist welke bewerking de software nodig heeft.

## Uitgangspunt

De koers, de rekendatum, het aantal aandelen, de aandelensoort en de keuze van het begrip
winst per aandeel volgen 07 en [07a](../.archive/07a-koersverloop/spec.md). De koersgrafiek
blijft gelijk. Verdienkracht verandert niet.

Verdienkracht toont bij [banken](../../../docs/theorie/banken/rekenkader.md#rendement-op-eigen-vermogen)
en [verzekeraars](../../../docs/theorie/verzekeraars/rekenkader.md) al een rendement op eigen
vermogen: vóór belasting, op het gemiddelde eigen vermogen van de hele groep. Het rendement
in deze stap is een ander getal: na belasting, voor gewone aandeelhouders, op de eindstand.
Het hoort bij de prijs die de gewone aandeelhouder betaalt. Beide namen maken het verschil zichtbaar.

## Weergave

Het [ontwerp voor Prijs na 07c–07g](../../../docs/ontwerp/prijs-07c-07g/design.md) toont deze stap
in de [schets voor Bank of America](../../../docs/ontwerp/prijs-07c-07g/bank-of-america.html), samen met de andere stappen.
Het is een voorstel met open keuzes voor Erwin. Tot hij kiest, geldt de tekst hieronder.

Volg het [ontwerp van AIMM](../../../docs/ontwerp/design.md), vooral
[Prijs](../../../docs/ontwerp/design.md#prijs), de
[opbouw van een tegel](../../../docs/ontwerp/design.md#opbouw-van-een-tegel) en
[onzekerheid](../../../docs/ontwerp/design.md#6-onzekerheid). De bouwer werkt dat ontwerp bij.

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
uitkomsten, elk met **Herkomst**.

## Methode

**Boekwaarde.** Het eigen vermogen dat aan de gewone aandeelhouders toekomt op de laatste
jaarbalans. De volgorde is die van de [architectuur](../../../CLAUDE.md#architectuur):

1. Het rechtstreeks gerapporteerde eigen vermogen van de aandeelhouders van de moedermaatschappij.
2. Trek daarvan af wat erin zit en niet aan gewone aandeelhouders toekomt: preferente aandelen
   en andere eigenvermogensinstrumenten, zoals eeuwigdurende achtergestelde leningen.
   Dat mag alleen met een gemeld bedrag dat volgens de balans of haar rekenrelaties in het
   totaal zit.
3. Staat niet vast of zulke instrumenten in het totaal zitten, dan heet de boekwaarde
   "hoogstens" en koers / boekwaarde "minstens", met de reden.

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
instrumenten van regel 2. Staat die vergoeding niet vast, dan heet de winst "hoogstens".

**Rendement op boekwaarde.** Winst voor gewone aandeelhouders gedeeld door de boekwaarde van
dezelfde balansdatum. **Op de koers** is dezelfde winst gedeeld door de beurswaarde.
Bij verlies is het rendement negatief.

**Koers / winst.** Koers gedeeld door de verwaterde winst per aandeel, volgens 07.

**Plaats.** Volg de [architectuur](../../../CLAUDE.md#architectuur). Normalisatie bepaalt de
bedragen per publicatie en periode binnen het model van banken en dat van verzekeraars.
Analyse rekent en bewaart de uitkomst bij Prijs, Rapportage toont. Deel alleen wat dezelfde
betekenis heeft. Openen haalt geen jaarstukken op.

## Wanneer een uitkomst open blijft

| Situatie | Wat ik zie |
|---|---|
| Aantal aandelen of soort onzeker volgens 07 | Koers / boekwaarde en rendement op de koers open met de reden uit 07. Rendement op boekwaarde en koers / winst blijven staan |
| Onzeker of het eigen vermogen andere instrumenten bevat | Boekwaarde "hoogstens", koers / boekwaarde "minstens", rendement "minstens" |
| Vergoeding op andere instrumenten onbekend | Winst "hoogstens" en rendement "hoogstens" |
| Goodwill en immateriële activa niet gemeld | Geen tastbare vergelijking, met de reden |
| Boekwaarde nul of negatief | "Niet zinvol", met het bedrag |
| Verlies | Negatief rendement. Koers / winst toont het verlies, zoals 07 |
| Wisselkoers van de nieuwste dag ontbreekt | De laatst berekenbare dag, zoals 07a |
| Reguliere onderneming | Deze tegels ontbreken. De tegels van 07 blijven |

## Bronproef

Gedaan op 22 december 2026 met de jaarverslagen over 2025 en de slotkoersen van 21 december 2026.
Bedragen in miljoenen van de valuta van het jaarverslag.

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
  Daarom zegt deze stap uitdrukkelijk dat zij het bewijs van één soort gewone aandelen niet breken.
- **ING.** [Jaarverslag 2025](https://filings.xbrl.org/549300NYKK9MWM7GGW15/2025-12-31/ESEF/NL/0/ing-2025-12-31-en.json):
  `EquityAttributableToOwnersOfParent` 49.698. De achtergestelde leningen van 18.100 staan
  bij de verplichtingen en dus niet in het eigen vermogen.
- **NN Group.** [Jaarverslag 2025](https://filings.xbrl.org/724500OHYNDT9OY6Q215/2025-12-31/ESEF/NL/0/724500OHYNDT9OY6Q215-2025-12-31-1-en.json):
  het totale eigen vermogen van 21.155 bestaat uit 19.078 voor de aandeelhouders, 1.984 aan
  eeuwigdurende achtergestelde leningen en 93 aan minderheidsbelangen. De leningen staan dus
  al buiten de 19.078. De winst van 1.188 min de vergoeding van 86 op die leningen is 1.102.
  De vergoeding staat in een eigen begrip en telt alleen via de verankering of de rekenrelaties.
- **Progressive.** De [SEC](https://data.sec.gov/api/xbrl/companyfacts/CIK0000080661.json)
  meldt 30.323 eigen vermogen, 11.308 winst voor gewone aandeelhouders en nul dividend op
  preferente aandelen.

**Het aantal aandelen komt niet uit de jaarbalans.** ING en NN Group melden in XBRL geen
aantal uitstaande aandelen. Een boekwaarde per aandeel op de balansdatum kan daardoor niet
voor elk bedrijf. Daarom deelt deze stap de beurswaarde van 07 door het eigen vermogen.
Het aantal is dan van een latere datum dan de balans. Bij Bank of America daalde het van
7.212 miljoen op 31 december 2025 naar 6.900 miljoen eind oktober 2026. De statusregel noemt de datum.

**EODHD levert het aantal voor ING en NN Group**, zonder peildatum. Of 07 daarbij één soort
aandelen bewijst, is in deze proef niet nagegaan.

## Acceptatietest eigenaar

Open **Prijs** bij Bank of America. De waarden gelden bij de slotkoers van 21 december 2026.

1. De melding "Nog niet voor deze onderneming" is weg. Er staan drie tegels: 1,2 · 10,5% · 12,3.
2. Reken na in **Bekijk bedragen**: 303.243 − 25.992 = 277.251 miljoen USD.
   46,90 × 6.900.209.006 = 323.620 miljoen USD. 323.620 / 277.251 = 1,2.
3. Zonder goodwill en immateriële activa: 277.251 − 70.821 = 206.430, en 323.620 / 206.430 = 1,6.
4. 29.055 / 277.251 = 10,5% en 29.055 / 323.620 = 9,0%. 46,90 / 3,81 = 12,3.
5. De statusregel noemt de preferente aandelen en de datum van het aantal aandelen.
6. Op Verdienkracht staat nog steeds 12,6% rendement vóór belasting over 2025. De naam op
   Prijs maakt duidelijk waarom daar 10,5% staat.
7. Open Prijs bij Shell. De tegels zijn gelijk gebleven en deze drie ontbreken.
8. Bekijk Prijs op een telefoon. Elke tegel houdt getal, vergelijking en statusregel.

**Proef in de Loop.** Reken met vastgelegde bronleveringen en koersen, zonder ze op te halen.

| Onderneming | Verwacht |
|---|---|
| ING | 1,5 · 12,7% · 12,6, of koers / boekwaarde open met de reden uit 07 |
| NN Group | 1,1 · 5,8% · 19,5. De eeuwigdurende leningen zijn niet afgetrokken van 19.078. De winst is 1.102, of "hoogstens 1.188" als de vergoeding niet vaststaat |
| Progressive | 4,3 · 37,3% · 11,7 |
| Een bank met eeuwigdurende leningen binnen het eigen vermogen van de aandeelhouders | De boekwaarde zonder die leningen, of "hoogstens" met de reden |

## Buiten deze stap

- De historie van koers / boekwaarde en de vergelijkingen van 07b tot en met 07f.
- Kapitaalratio's, solvabiliteit en de kwaliteit van de kredietportefeuille.
- Een waarde uit het rendement boven de kapitaalkosten. Dat vraagt de kapitaalkosten van stap 13.
- Koers / boekwaarde voor reguliere ondernemingen.
- Het uitkeringsrendement van [07e](../07e-uitkering-in-de-prijs/spec.md) voor banken en verzekeraars.
