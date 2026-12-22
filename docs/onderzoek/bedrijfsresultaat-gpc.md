# Een bedrijfsresultaat zonder gerapporteerd subtotaal

Bronproef van 18 december 2026 op AIMM `ff1cf08`. Genuine Parts Company,
[10-K van 20 februari 2026](https://www.sec.gov/Archives/edgar/data/40987/000004098726000003/0000040987-26-000003-index.htm),
US GAAP, geconsolideerd. Bedragen in duizenden USD.

## Resultaat

De [winst-en-verliesrekening](https://www.sec.gov/Archives/edgar/data/40987/000004098726000003/R5.htm)
toont afzonderlijke totalen voor operationele en niet-operationele lasten.
Een regel voor het bedrijfsresultaat ontbreekt. Ook de
[SEC Companyfacts](https://data.sec.gov/api/xbrl/companyfacts/CIK0000040987.json)
bevatten voor deze indiening geen `us-gaap:OperatingIncomeLoss`.

| Jaar | Brutowinst − operationele lasten | Winst vóór belasting − netto niet-operationeel resultaat | Afgeleid bedrijfsresultaat |
|---|---:|---:|---:|
| 2025 | 8.940.698 − 7.980.047 | 52.168 − (−908.483) | **960.651** |
| 2024 | 8.523.615 − 7.294.399 | 1.175.968 − (−53.248) | 1.229.216 |
| 2023 | 8.290.672 − 6.543.619 | 1.742.348 − (−4.705) | 1.747.053 |

De drie jaren staan in dezelfde indiening. De twee berekeningen toetsen
dezelfde identiteit. De indeling van de posten door de onderneming is het
doorslaggevende bewijs voor hun betekenis.

**Eerdere jaren.** Tot en met 2018 meldt GPC wel `us-gaap:OperatingIncomeLoss`.
Dat bedrag ligt steeds boven de winst vóór belasting plus rente: in 2017 is het
1.260 miljoen tegen 1.009 + 41 = 1.051 miljoen. Het past dus niet als
bedrijfsresultaat van de groep. AIMM behandelt het als segmentwinst en gebruikt 910 miljoen.

## Controle

Gebruik de [XBRL-bestanden van de uitgever](https://www.genpt.com/sec-filings?filer=Ticker%3AGPC&item=995017&action=download&pagetemplate=popup).
In `gpc-20251231_pre.xml` en `gpc-20251231_cal.xml` is de rol
`http://www.genpt.com/role/ConsolidatedStatementsofIncome`. De winst vóór
belasting volgens de rekenrelaties is exact
`GrossProfit − OperatingExpenses + NonoperatingIncomeExpense`.
De SEC toont de netto niet-operationele last positief. Het XBRL-feit
heeft hier een negatief teken.

In 2025 tellen de operationele lasten op tot
7.151.043 + 538.023 + 37.020 + 253.961 = 7.980.047. Afschrijvingen en
herstructurering blijven dus in het resultaat. De onderneming plaatst
de pensioenafwikkeling buiten de bedrijfsvoering. Samen met netto rente
en overige lasten is dat 741.967 + 163.506 + 3.010 = 908.483.
De pensioenpost is een eigen begrip. Het detailbedrag is gecontroleerd
in de SEC-weergave en is geen extra invoer voor de afleiding.

## Effect in AIMM

Voor de geïsoleerde proef is het model voor reguliere ondernemingen gekozen.
Alle financiële invoer komt uit indiening `0000040987-26-000003`.
Zonder afleiding bleven marge en ROCE over 2025 open. Met alleen de
afgeleide teller in de genormaliseerde opgave gaf de bestaande analyse na
teruglezen uit JSON het volgende resultaat.

- Operationele marge = 960.651 / 24.300.141 × 100 = **3,95%**.
- [Gemiddeld aangewend kapitaal](https://www.sec.gov/Archives/edgar/data/40987/000004098726000003/R3.htm)
  = ((19.282.705 − 8.525.380) + (20.795.540 − 9.787.705)) / 2 = 10.882.580.
- ROCE vóór belasting volgens [AIMM](../theorie/ondernemingen/rekenkader.md#historische-verdienkracht)
  = 960.651 / 10.882.580 × 100 = **8,83%**. Omloop blijft **223,29**.

## Grens van de proef

Alleen toepassen als de geconsolideerde staat deze indeling expliciet
onderbouwt, de context gelijk is en de berekening sluit. Een passend
gerapporteerd resultaat gaat voor. Bij twijfel blijft het bedrag open.
De keuze volgt de verslagstructuur, onafhankelijk van de beursnotering.
De proef bewijst extra dekking bij één onderneming. Automatische herkenning
van de juiste staat en brede dekking zijn hiermee nog niet aangetoond.
