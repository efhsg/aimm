# Bronproef: jaarcijfers uit een 20-F en een 40-F

Uitgevoerd op 2 januari 2027 met de code van `main` en 46 jaarverslagen van tien ondernemingen, opgehaald bij de SEC met de
eigen `Sec`-klasse van AIMM. De app, database en gedeelde broncache zijn niet gewijzigd.

## Opzet

- **IFRS.** De XBRL-instantie (`_htm.xml`) is omgezet naar de JSON-vorm van een ESEF-verslag. De linkbases (`_pre.xml` en
  `_cal.xml`, of het `.xsd` als die ontbreken) gingen in een rapportpakket. Daarna liep `ondernemingen.normaliseer` ongewijzigd.
- **US GAAP.** In Companyfacts heet de vorm 20-F tijdelijk 10-K. Daarna liep de bestaande SEC-route ongewijzigd.
- **Valuta.** De nieuwe valutaregel is alleen in de proef nagebootst. Bij Alibaba zijn daarvoor de USD-bedragen verwijderd.

De omzetting is een proefmiddel en geen voorgeschreven ontwerp.

## Wat de bestaande regels geven

Van de ondernemingen met een ster zijn drie verslagen gelezen, van de andere acht of negen.

| Onderneming | Verslag | Nieuwste jaar | Omzet | Bedrijfsresultaat | ROCE |
|---|---|---|---:|---:|---:|
| Pan American Silver | 40-F, IFRS | 2025 | 3.619 mln USD | 1.233 | 16,0% |
| Barrick | 40-F, IFRS | 2025 | 16.956 mln USD | open | open |
| Alibaba | 20-F, US GAAP | maart 2026 | 1.023.670 mln CNY | 50.150 | 3,6% |
| TSMC* | 20-F, IFRS | 2025 | 3.809.054 mln TWD | 1.936.092 | 32,8% |
| Toyota* | 20-F, IFRS | maart 2026 | 50.684.952 mln JPY | 3.766.216 | 5,5% |
| Rio Tinto* | 20-F, IFRS | 2025 | 57.638 mln USD | 14.936 | 14,6% |
| Novartis* | 20-F, IFRS | 2025 | open | 17.644 mln USD | 22,4% |
| Canadian Natural* | 40-F, IFRS | 2025 | 38.762 mln CAD | open | open |
| Agnico Eagle* | 40-F, IFRS | 2025 | 11.908 mln USD | open | open |
| Sea* | 20-F, US GAAP | 2025 | open | 1.985 mln USD | 15,3% |

TSMC en Alibaba staan hier met de nieuwe valutaregel. Zonder die regel blijft hun nieuwste jaar open. De operationele kasstroom en de
verwaterde winst per aandeel kwamen bij alle tien binnen. De reeks van Pan American loopt van 2016 tot en met 2025, die van
Barrick van 2017 tot en met 2025. Alibaba heeft bruikbare omzet en bedrijfsresultaat vanaf boekjaar 2018.

## Vondsten die de spec bepalen

**Companyfacts loopt achter.** De lijst met indieningen noemt het 20-F van TSMC van 16 april 2026 (`0001628280-26-025362`) en
dat van Toyota van 10 juni 2026 (`0001193125-26-264811`). Companyfacts heeft op 2 januari 2027 geen enkel IFRS-feit uit beide;
de instanties bevatten er 2.774 en 2.109. Zonder deze verslagen eindigt TSMC bij 2024 en Toyota bij maart 2025, zonder melding.

**Omrekening voor het gemak.** TSMC en Alibaba melden de vergelijkende jaren alleen in TWD en CNY, en het nieuwste jaar ook in
USD. De twee bestaande soorten bewijs helpen niet: het verslag noemt de valuta niet in XBRL en er is nog geen later verslag.

| Verslag | Omzet in eigen valuta | Omzet in USD |
|---|---|---|
| TSMC over 2024 | 2022, 2023, 2024 | 2024 |
| Alibaba over boekjaar 2026 | 2024, 2025, 2026 | 2026 |

**Het voorblad kan fout zijn.** Alibaba meldt per 31 maart 2026 op het voorblad 1.858.037.427 aandelen, op de balans
18.580.374.278 en gewogen verwaterd 19.235 miljoen. Een jaar eerder waren voorblad en balans gelijk (18.474.235.708).

**Aantal tegenover gewogen verwaterd aantal over 2025.**

| | Voorblad | Gewogen verwaterd | Verschil |
|---|---:|---:|---:|
| Barrick | 1.675.360.395 | 1.707.000.000 | −1,9% |
| Pan American Silver | 421.847.046 | 381.577.000 | +10,6% |

In de ESEF-route vroeg AIMM voor Pan American het AFM-register om een aantal. Dat is hier de verkeerde bron.

**Geen gemeld bedrijfsresultaat.** De drie ondernemingen zonder deze post rekenen elk anders naar de winst vóór belasting:

- Barrick telt alles op tot een eigen subtotaal vóór financiering en belasting. Daar zit ook het resultaat uit deelnemingen in.
- Canadian Natural trekt één totaal van alle kosten af, waarin ook financiering en beleggingsresultaten zitten.
- Agnico Eagle trekt elke post rechtstreeks af, met financieringskosten ertussen.

Eén afleiding past dus niet op alle drie. De bestaande regels laten het bedrag terecht open.

**Certificaten.** TSMC meldt de winst per aandeel ook per certificaat: 327,34 tegenover 65,47 TWD, een verhouding van 5,0. Bij
Alibaba staat de verhouding alleen als tekst op het voorblad ("each representing eight Ordinary Shares").

ESMA FIRDS, op 2 januari 2027 rechtstreeks bevraagd op ISIN, noemt de soort die AIMM gebruikt. Elke regel met een code geeft
dezelfde code. `ED` is een certificaat, `ES` een gewoon aandeel.

| Notering | ISIN | CFI-code |
|---|---|---|
| Alibaba | US01609W1027 | EDSXFR |
| TSMC | US8740391003 | EDSXFR |
| Novartis | US66987V1098 | EDSXFR |
| Toyota | US8923313071 | EDSXFR |
| Sea | US81141R1005 | EDSXFR |
| Rio Tinto | US7672041008 | EDSXFR |
| Barrick | CA06849F1080 | ESVUFR |
| Pan American Silver | CA6979001089 | ESVUFR |

**Open jaren die uit de bron komen.** Agnico meldt zijn omzet over 2022 en 2023 tweemaal met verschillende bedragen
(6.626.900.000 en 6.626.909.000 USD over 2023). Novartis en Sea splitsen hun omzet over een standaardpost en een andere batenpost.

## Waar de vorm van het verslag nu vastligt

Onder `backend/aimm/normalisatie`:

- `grondslag._VERWERKT`: welke verslagen AIMM verwerkt.
- `gedeeld._JAAR`, `per_aandeel._JAARVERSLAG` en `ondernemingen/tussentijds._JAARVERSLAG`: alleen 10-K en 10-K/A.
- `boekwaarde/strategieen/sec.py` en `verslagtekst.py`: teksten en keuze op het 10-K.
- `lezers/sec.py`: leest uit een instantie alleen us-gaap en srt.
- `bijlagen` in `__init__.py`: vraagt bijlagen alleen op voor verslagen uit Companyfacts.

In `analyse` noemen `prijs.py`, `prijskaart.py` en `vaststelling.py` het 10-K in hun teksten. Ophalen hoefde voor deze proef
niet te veranderen.

## Niet bewezen

- De volledige historie van de zes ondernemingen met drie verslagen en TSMC, en de overgang van US GAAP naar IFRS bij Toyota en
  Agnico Eagle.
- De schermen van Verdienkracht en Prijs met deze leveringen. Koers / winst en beurswaarde in de spec zijn met de hand berekend uit
  de koers en de gemelde bedragen.
- De verwerkingstijd in de app. Het grootste XBRL-bestand in de proef is 15 MB.
