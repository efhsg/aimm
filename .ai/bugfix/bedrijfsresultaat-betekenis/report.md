# Bedrijfsresultaat van de groep bij herhaalde XBRL-presentatie

## Symptoom

Op 18 december 2026 na **Opnieuw ophalen** in Verdienkracht op `main`
(`7850045`, 10 jaar) toont GPC voor 2016 een marge van 8,01%. AIMM gebruikt
1.229,336 miljoen USD aan [segmentwinst vóór concernkosten](https://www.sec.gov/Archives/edgar/data/40987/000004098718000002/gpc-12312017x10k.htm).
Dat overschat de vergelijkbare groepsmarge met 1,18 procentpunt. Voor 2017
ontbreken bedrijfsresultaat en marge ondanks een sluitende resultatenrekening.

## Oorzaak

- [Normalisatie](../../../backend/aimm/jaarcijfers/ondernemingen.py#L225) kiest
  al bij aanwezigheid van `OperatingIncomeLoss` de directe route. Voor 2016
  staat het begrip in de segmenttoelichting. De [SEC-indiening](https://www.sec.gov/Archives/edgar/data/40987/000004098719000015/0000040987-19-000015-index.htm)
  bevat een losse instantie (`EX-101.INS`) die [ophalen](../../../backend/aimm/koppelingen/sec.py#L48)
  mist door de eis `_htm.xml`.
- De [XBRL-lezer](../../../backend/aimm/jaarcijfers/sec_xbrl.py#L93) verwerpt
  de hele presentatie als dezelfde ouder en post op twee posities staan.
  In beide indieningen volgt nettowinst na winst vóór belasting op posities
  8 en 14 met verschillende labels. In een geïsoleerde bronproef leverde de
  bestaande afleiding met de originele feiten en zonder de tweede vermelding
  beide onderstaande bedragen op.

## Gewenst gedrag

1. Behoud voorrang voor een economisch passend [bedrijfsresultaat](../../../docs/theorie/ondernemingen/doel-en-gegevens.md#benodigde-gegevens)
   van de groep. Toets bij tegenbewijs de betekenis in de resultatenrekening.
   Een aantoonbaar ander subtotaal telt ook bij de publicatiekeuze niet als
   melding van het groepsresultaat. Tegenstrijdige groepsopgaven blijven meetellen.
   Gebruik bij gebrek aan een passend groepsfeit de bestaande afleiding alleen
   als presentatie en rekenrelaties binnen dezelfde publicatie, groep, periode,
   dimensies, valuta en bronprecisie beide berekeningen bevestigen.
2. Behoud afzonderlijke presentatierelaties met hun rol, volgorde en
   `preferredLabel` volgens [XBRL 2.1 §5.2.4](https://www.xbrl.org/Specification/XBRL-2.1/REC-2003-12-31%2Bcorrected-errata-2013-02-20.html).
   Een herhaling buiten de benodigde uitsplitsing mag deze niet blokkeren.
   Tel een feit nooit dubbel. Bij ontbrekend bewijs of een onopgelost conflict
   blijft de betrokken maat open met uitleg. Behoud zelfstandig bruikbare cijfers.

## Onafhankelijke modules

Ophalen levert ook de door de SEC geïdentificeerde losse instantie uit dezelfde
indiening. Alleen normalisatie kiest en onderbouwt het bedrag. Opslag bewaart
beide via de [bestaande interfaces](../../../CLAUDE.md#architectuur). Analyse rekent met de
herlezen cijfers. Rapportage toont de opgeslagen uitkomst. Geen bedrijfsregels
per aandeel, nieuwe strategie, wijziging van balansselectie, aannames of projecties.

## Acceptatie

Controleer de volgende uitkomsten in miljoenen USD voor de genoemde vaste
indieningen en boekjaren, ongeacht het actuele tienjaarsvenster.

- [GPC 2016](https://www.sec.gov/Archives/edgar/data/40987/000004098719000015/gpc-12312018x10k.htm), indiening 25-02-2019.
  Afgeleid 4.599,607 − 3.550,973 = 1.074,340 − 25,706 = **1.048,634**. Marge **6,84%**.
- [GPC 2017](https://www.sec.gov/Archives/edgar/data/40987/000004098720000010/gpc-12312019x10k.htm), indiening 21-02-2020.
  Afgeleid 4.906,398 − 3.907,856 = 1.009,268 − 10,726 = **998,542**. Marge **6,12%**.
- Gebruik de indieningen uit de [proef voor 2025](../../features/.archive/bedrijfsresultaat-xbrl/spec.md#acceptatietest-eigenaar).
  GPC blijft op 960,651, marge 3,95%, ROCE 8,83% en omloop 223,29.
  Bij Shell blijven resultaat, marge en ROCE met uitleg open en de omloop 91,95.

Controleer ook de voorrang van het rechtstreeks gerapporteerde groepsresultaat.
Als hetzelfde begrip in een toelichting terugkomt, blijft het passende groepsfeit
**gerapporteerd**. Herhaalt een latere publicatie alleen segmentwinst, dan blijven
het eerdere groepsresultaat en de marge staan. Bij een onopgelost conflict tussen
groepsopgaven blijven beide met uitleg open, ook als een afleiding sluit.

Controleer na **Opnieuw ophalen → 10 jaar → Bekijk bedragen** en na heropenen
voor GPC en Shell dezelfde beschikbare boekjaren, bedragen en marges. Controleer
per boekjaar de gekozen publicatie, bronposten en status of de uitleg bij een
open resultaat.
