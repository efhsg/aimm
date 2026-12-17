# Stap 4 — Rendement op kapitaal

**Status:** concept, ter beoordeling door Erwin

## Resultaat

**Wat verdient elke 100 euro kapitaal?** In **Verdienkracht** ziet de belegger onder de
bestaande kaart per jaar het rendement, met de twee oorzaken eronder. Voor ondernemingen zijn dat
de marge en de omzet per 100 kapitaal. Voor banken geldt een [eigen maat](#banken). Dit is de ontbrekende helft van
[verdienkracht en kapitaalrendement](../../../docs/theorie/kwaliteitskader.md#van-klantwaarde-naar-aandeelhouderswaarde).

| 2025 | Marge | Omzet per 100 kapitaal | Rendement |
|---|---:|---:|---:|
| Ahold Delhaize (`AD.AS`) | 3,8% | 317 | **12,2%** |
| Shell (`SHELL.AS`) | 10,3% | 122 | **12,6%** |

**Ondernemingen.** Alleen de marge wekt de indruk dat Shell bijna drie keer zo goed verdient. Op het gebruikte
kapitaal is het verschil klein. Dat kan de belegger nu niet zien.

**Banken.** De kostenratio vertelt ook maar de helft.

| 2025 | Kostenratio | Rendement op eigen vermogen |
|---|---:|---:|
| Wells Fargo | 65,5% | **14,0%** |
| Citigroup | 64,7% | **9,4%** |

Citigroup lijkt iets efficiënter, maar verdient veel minder op het geld van de aandeelhouders.
Bij Bank of America daalde de kostenratio van 67,0% in 2021 naar 61,7% in 2025. Het rendement was 12,5% en 12,6%.

De kaart zegt niet of 12% goed is. Daarvoor zijn kapitaalkosten nodig, en die vallen buiten deze stap.

## Scherm

Het uitgewerkte ontwerp volgt de vorm van de bestaande kaart.

```text
Wat verdient elke 100 EUR kapitaal?          Rendement op kapitaal 2025  12,2%

Rendement                12,9%   13,1%    9,7%    9,5%   12,2%    grote staven vanaf nul
Marge                     4,4%    4,3%    3,2%    3,1%    3,8%    kleine staven
Omzet per 100 kapitaal     293     303     302     305     317    kleine staven
                          2021    2022    2023    2024    2025

▸ Bekijk bedragen
Vóór belasting. Kapitaal = eigen vermogen + leningen + leases − kas, gemiddeld over het jaar.
```

**Bekijk bedragen** toont per jaar het bedrijfsresultaat, het eigen vermogen, de leningen,
de leases, de kas, het kapitaal aan het jaareinde, het gemiddelde kapitaal en het rendement.
Bron, ophaalmoment en **Opnieuw ophalen** gelden voor beide kaarten en staan er één keer.

## Berekening voor ondernemingen

```text
Kapitaal   = eigen vermogen + leningen + leases − kas en kortlopende beleggingen
Rendement  = bedrijfsresultaat / gemiddelde van kapitaal aan begin en einde van het jaar × 100
           = marge × omzet / gemiddeld kapitaal
```

| Begrip | EODHD-veld in `Financials.Balance_Sheet.yearly` |
|---|---|
| Eigen vermogen | `totalStockholderEquity` |
| Leningen | `shortLongTermDebt` + `longTermDebt` |
| Leases | `capitalLeaseObligations` |
| Kas en kortlopende beleggingen | `cashAndShortTermInvestments` |

Gebruik `shortLongTermDebtTotal` niet. Dat totaal telt bij Shell in 2025 de leases van
28,9 miljard USD dubbel en mist bij ASML een deel van de schuld.

**Ontbrekend is geen nul:**

- Zonder eigen vermogen, `longTermDebt`, kas, de balans van het vorige jaar of een positief
  gemiddeld kapitaal is er geen rendement. De reden staat bij het jaar.
- Ontbreekt alleen `shortLongTermDebt` of `capitalLeaseObligations`, dan blijft het rendement staan
  met de melding **Leases ontbreken bij EODHD; het rendement kan te hoog zijn**, of hetzelfde voor kortlopende leningen.
- De balans en het resultaat horen bij hetzelfde boekjaar en dezelfde valuta.

## Banken

Voor een bank zijn leningen en spaargeld grondstof, geen gewone financiering. Kapitaal inclusief schuld zegt dan weinig.
Gebruik daarom het rendement op eigen vermogen, ook vóór belasting. De kredietverliezen zijn er al af.

```text
Wat verdient elke 100 USD eigen vermogen?    Rendement op eigen vermogen 2025  12,6%

Rendement                       12,5%   11,4%   11,5%   11,4%   12,6%    grote staven vanaf nul
Blijft over per 100 inkomsten    38,1    32,6    31,7    31,4    33,3    kleine staven
Inkomsten per 100 vermogen       32,8    35,0    36,5    36,2    37,9    kleine staven
                                 2021    2022    2023    2024    2025
```

```text
Rendement = resultaat vóór belasting / gemiddeld eigen vermogen × 100
          = resultaat vóór belasting / inkomsten × inkomsten / gemiddeld eigen vermogen × 100
```

| Begrip | US GAAP-post in de bewaarde SEC-levering |
|---|---|
| Resultaat vóór belasting | `IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest` |
| Eigen vermogen | `StockholdersEquity`, inclusief preferente aandelen |
| Inkomsten | Bestaat al voor de kostenratio |

- Neem het resultaat uit dezelfde 10-K als de inkomsten van dat jaar. Neem elke balansstand uit de laatste 10-K die haar vermeldt.
- Ontbreekt het resultaat, een van beide balansstanden of een positief gemiddeld vermogen, dan is er geen rendement. De reden staat bij het jaar.
- Banken zonder bruikbare SEC-cijfers houden de bestaande melding en krijgen deze kaart niet.
- Vermeld bij de kaart: **Een hoog rendement kan ook komen door weinig eigen vermogen. Dat vergroot het risico.**
- Vergelijk dit percentage niet met het rendement op kapitaal van een onderneming. De titels verschillen daarom.

### Beoordeling van de bestaande bankkaart

De kaart is betrouwbaar opgezet: officiële jaarcijfers, herziene bedragen en een narekenbare ratio.
Pas in deze stap drie dingen aan, zodat beide bankkaarten één verhaal vertellen.

| Wat de belegger nu ziet | Aanpassing |
|---|---|
| De hoogste staaf vult de grafiek. 62% van de inkomsten oogt daardoor als bijna alles | Teken elke staaf op een schaal tot 100, of hoger als de ratio hoger is |
| Twee keer dezelfde waarschuwing van twee regels, met "publicaties of valuta" terwijl de valuta gelijk is | Toon één melding: **2021, 2022 en 2023 komen uit verschillende jaarverslagen. Verschillen tussen die jaren kunnen door nieuwe rekenregels komen.** Noem valuta alleen als die verschilt |
| Percentages met twee decimalen, terwijl ondernemingen er één tonen | Eén decimaal in kop en grafiek, twee in de tabel |

De verdeling in bedrijfskosten, kredietverliezen en resultaat blijft een latere stap. Het resultaat vóór belasting in de
nieuwe kaart laat het gezamenlijke effect al zien.

## Onderbouwing

### Ondernemingen

Proef van 16 december 2026 met achttien ondernemingen in Europa en de VS, nieuwste boekjaar.

| Bevinding | Gevolg voor het voorstel |
|---|---|
| Zonder leases stijgt het rendement van Ahold van 12,2% naar 20,8% en van McDonald's van 25,0% naar 34,9% | Leases horen erbij. Ontbreken ze, dan is een melding nodig |
| Leases ontbreken in het nieuwste jaar bij ASML, Apple, Intel, Altria en Siemens | De melding komt vaak voor |
| Bij Siemens ontbreken in 2026 alle leningen. Zonder regel springt het rendement van 9% naar 15% | Zonder langlopende leningen geen rendement |
| Minderheidsbelangen veranderen de uitkomst met hooguit 1,3 procentpunt | Niet meetellen in deze stap |
| ASML en Apple komen boven de 100%, doordat ze weinig kapitaal en veel kas hebben | Tonen. Zo'n waarde is geen rekenfout, maar ook geen maat voor nieuwe investeringen |

De bedragen zijn niet getoetst aan jaarverslagen. Eenmalige posten in het bedrijfsresultaat werken door.
Zo bevatten de jaren 2023 en 2024 van Ahold bijzondere posten.

### Banken

Proef van 16 december 2026 met de SEC-cijfers van zes Amerikaanse banken, rendement op eigen vermogen vóór belasting.

| | 2021 | 2022 | 2023 | 2024 | 2025 | Kostenratio 2025 |
|---|---:|---:|---:|---:|---:|---:|
| JPMorgan Chase | 20,8% | 15,7% | 19,9% | 22,3% | 20,5% | 52,4% |
| U.S. Bancorp | 18,8% | 13,8% | 12,9% | 13,9% | 15,4% | 59,0% |
| PNC | 12,7% | 14,7% | 13,9% | 13,7% | 14,8% | 59,9% |
| Wells Fargo | 15,9% | 8,5% | 11,8% | 12,8% | 14,0% | 65,5% |
| Bank of America | 12,5% | 11,4% | 11,5% | 11,4% | 12,6% | 61,7% |
| Citigroup | 13,7% | 9,3% | 6,3% | 8,2% | 9,4% | 64,7% |

- Beide posten waren bij alle zes banken voor alle jaren beschikbaar. Nettowinst ontbrak bij PNC en
  preferente aandelen bij drie van de zes. Daarom rekent deze stap met het resultaat vóór belasting en het totale eigen vermogen.
- In 2021 vielen bij alle zes voorzieningen voor kredietverliezen vrij. Dat jaar oogt daardoor te gunstig als vergelijkingspunt.
- De proef dekt geen Europese banken. ING en Deutsche Bank hebben nog geen bruikbare automatische jaarcijfers.

## Keuzes ter beoordeling

1. **Vóór belasting, voor beide modellen.** Dit houdt de som met twee getallen controleerbaar. Na belasting sluit beter aan op
   latere kapitaalkosten, maar het belastingtarief schommelt per jaar sterk, vooral bij Shell.
2. **Alle kas eraf.** Dit is gangbaar en eenvoudig. Bedrijven hebben wel wat kas nodig, dus het
   rendement valt iets te hoog uit.
3. **Eigen vermogen bij banken.** Een andere maat dan bij ondernemingen is nodig. Beide percentages zijn niet onderling vergelijkbaar.
4. **Op dezelfde pagina.** De belegger ziet marge en rendement samen, zonder extra navigatie.

## Grenzen

- Ondernemingen via EODHD, voor de beursnotering die Erwin kiest. Banken via de SEC. Verzekeraars krijgen deze kaart niet.
- Geen oordeel, kapitaalkosten, sectorvergelijking of rendement op nieuwe investeringen.

## Van bron naar uitkomst

Gebruik de [bestaande architectuur](../../../CLAUDE.md#architectuur). De balansgegevens zitten al in de bewaarde
EODHD- en SEC-leveringen, dus er is geen nieuwe bron of ophaalactie nodig. Elk model voegt zijn eigen posten en berekening
toe in zijn eigen bestand voor normalisatie en analyse. Rapportage toont de opgeslagen uitkomst in dezelfde vorm.

Leg de formules bij de bouw vast in het rekenkader voor [ondernemingen](../../../docs/theorie/ondernemingen/rekenkader.md)
en voor [banken](../../../docs/theorie/banken/rekenkader.md). Vul de [bankgegevens](../../../docs/theorie/banken/doel-en-gegevens.md) aan met eigen vermogen.

## Rekenproef

Eén kleine proef, met vaste bedragen van Ahold in miljoenen EUR.

| | 2023 | 2024 | 2025 |
|---|---:|---:|---:|
| Bedrijfsresultaat | 2.846 | 2.784 | 3.542 |
| Eigen vermogen | 14.755 | 15.454 | 14.195 |
| Leningen | 5.940 | 8.062 | 6.429 |
| Leases | 11.826 | 12.253 | 11.974 |
| Kas en kortlopende beleggingen | 3.533 | 6.209 | 3.931 |
| Kapitaal einde jaar | 28.988 | 29.560 | 28.667 |
| **Rendement** | — | **9,5%** | **12,2%** |

De proef controleert ook dat 2023 zonder eerdere balans geen rendement geeft, en dat ontbrekende langlopende
leningen geen hoger rendement opleveren.

Voor Bank of America geeft 2025 in miljoenen USD: 37.695 / gemiddelde van 293.963 en 303.243 = **12,6%**.
Zonder de balans van 2024 is er geen rendement.

## Acceptatietest eigenaar

1. Open Ahold en daarna Shell. Zie je dat de marge sterk verschilt en het rendement op kapitaal nauwelijks?
2. Zie je bij Ahold of de dip in 2023 en 2024 uit de marge kwam of uit de omzet per 100 kapitaal?
3. Open Bank of America. Zie je dat de kosten daalden, terwijl het rendement in 2025 bijna gelijk was aan 2021?
4. Open bij beide soorten **Bekijk bedragen**. Kun je het rendement van 2025 zelf narekenen?
5. Open ASML. Zie je dat leases ontbreken en wat dat voor de uitkomst betekent?
6. Open ING. Zie je waarom er geen uitkomst is, zonder lege grafiek?
