# Stap 09f — Bruto kasinvesteringen onderbouwen

**Status:** draft · Na [09e](../.archive/09e-herkomst/spec.md) en vóór [09](../09-groei-en-herinvestering/spec.md).

## Resultaat

**Hoeveel operationele kasstroom blijft na investeringen over en hoe verhoudt die zich tot de groepswinst?**

Bij Ahold Delhaize bedroeg de operationele kasstroom over 2021–2025 **292,3%**
van de groepswinst. Na investeringen, leases en rente resteerde een bedrag
ter grootte van **86,4%** van de groepswinst. Sinds
[09d](../.archive/09d-naamregels/implementation/report.md#veldverschillen-en-hun-reden)
ontbreekt die vergelijking, hoewel AIMM de betalingen al heeft ingelezen.

In **Verdienkracht → Van winst naar kas** zie ik de [historische vrije kasstroom](../../../docs/theorie/ondernemingen/doel-en-gegevens.md#historische-vrije-kasstroom)
en de kas na leases en rente naast de groepswinst over dezelfde jaren.
Ik zie welke jaren meetellen en waarom een jaar eventueel ontbreekt.
Via **Bekijk bedragen → Herkomst** kan ik de betaling, de oorspronkelijke
XBRL-tag en wat de betaling omvat terugvinden in de publicatie.

### Wanneer volstaat de bron?

Gebruik de gerapporteerde XBRL-betaling rechtstreeks als die de bruto aankopen
van materiële en immateriële bedrijfsmiddelen dekt voor dezelfde groep,
activiteiten en periode. Elke betaling telt één keer, vóór verkoopontvangsten.
Overnames, financiële beleggingen en toevoegingen zonder betaling vallen erbuiten.

Bij Ahold beschrijft de tag alleen materiële aankopen. Het [jaarverslag](https://media.aholddelhaize.com/media/k0pnhvk5/ad-annual-report-2025-interactive.pdf#page=57)
verbindt diezelfde aankoop expliciet met de totale bruto kasinvesteringen.
[Stock Analysis](https://stockanalysis.com/quote/ams/AD/financials/cash-flow-statement/)
gebruikt voor 2025 ook 2.564 miljoen euro en toont 4.425 miljoen vrije kasstroom.
Bij een te smalle tag kan de [cijfermatige aansluiting die ESMA beschrijft](https://www.esma.europa.eu/print/pdf/node/204270#page=2)
de betekenis van de betaling bevestigen. Bij Ahold sluiten aankoop en verkoop
aan op de gepubliceerde netto-investeringen. Daarmee volstaat de oorspronkelijke
XBRL-betaling voor de berekening.

De vraag die ertoe doet is of bijvoorbeeld software al meetelt. Ontbreekt
een betaling, dan overschatten we de vrije kasstroom. Staat het totaal vast,
dan voegt een uitsplitsing naar gebouwen en software niets toe. De
[bronproef](../../../docs/onderzoek/bruto-kasinvesteringen.md#bronproef-ahold-delhaize)
volstaat voor de zes referentiejaren. AIMM hoeft de mutatiestaten niet na te bouwen.

Dezelfde afweging geldt voor vergelijkbare Europese en Amerikaanse publicaties.
Een gelijk bedrag, een omschrijving of een kloppende som alleen zegt nog niet
wat de betaling omvat. Blijft dat onzeker, toon de bekende betaling en de
bruikbare tussenstand met de concrete beperking. Laat alleen de uitkomsten
open die van het ontbrekende gegeven afhangen. Behoud de onderbouwde uitkomsten
in de [bestaande voorbeelden](../../../docs/onderzoek/bruto-kasinvesteringen.md#tegenproeven).

## Acceptatietest eigenaar

1. Open **Ahold Delhaize → Verdienkracht → Van winst naar kas** met de bestaande
   levering. Over **2021–2025** zie ik in miljoenen euro **31.257** operationele
   kasstroom, **19.099** vrije kasstroom en **9.244** na leases en rente tegenover
   **10.694** groepswinst. De **292,3%** hoort bij de eerste vergelijking.
   Kies **10 jaar**. Alle zes beschikbare jaren tellen mee, met **22.783** vrij
   en **11.195** na leases en rente. Uitgaven staan hieronder positief.

   | Jaar | Operationeel | Bruto | Vrij volgens Morningstar | Leases | Rente | Na leases en rente |
   |---|---:|---:|---:|---:|---:|---:|
   | 2020 | 6.343 | 2.659 | 3.684 | 1.584 | 149 | 1.951 |
   | 2021 | 5.468 | 2.371 | 3.097 | 1.569 | 138 | 1.390 |
   | 2022 | 6.110 | 2.490 | 3.620 | 1.755 | 174 | 1.691 |
   | 2023 | 6.466 | 2.434 | 4.032 | 1.815 | 226 | 1.991 |
   | 2024 | 6.224 | 2.299 | 3.925 | 1.743 | 230 | 1.952 |
   | 2025 | 6.989 | 2.564 | 4.425 | 1.944 | 261 | 2.220 |

2. Volg bij **2025** in **Herkomst** de aankoop (f-317) naar de bruto
   kasinvesteringen. De verkoop (f-319) verklaart het nettobedrag
   **2.564 − 82 = 2.482**. Het overige saldo van 61 blijft apart. Het kerncijfer is
   **6.989 − 2.564 = 4.425**. Na leases en rente resteert **4.425 − 1.944 − 261 = 2.220**.
   [Aholds eigen vrije kasstroom](https://media.aholddelhaize.com/media/um1hqw4v/annual-report-2025.pdf#page=56)
   van 2.600 heeft een andere definitie.
3. Open in AIMM **Alphabet → Verdienkracht → Van winst naar kas** en vergelijk
   2025 met de [kasstroomstaat bij de SEC](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm).
   Ik zie 91.447 miljoen USD aan materiële aankopen. De post van 1.592 miljoen
   combineert overnames en immateriële aankopen. Ik zie waarom alleen een
   tussenstand mogelijk is en de volledige vrije kasstroom openblijft.

**Vervolg in [09](../09-groei-en-herinvestering/spec.md#acceptatietest-eigenaar).**
Na acceptatie gebruikt 09 voor Ahold de bruto bedragen van 2023–2025.
Het verschil met de afschrijvingen bedraagt gemiddeld 278 miljoen euro.
De schatting van de vervangingsbehoefte en de waardering vallen buiten 09f.
