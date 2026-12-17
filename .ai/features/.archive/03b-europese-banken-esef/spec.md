# Stap 3b — Verdienkracht van Europese banken met gerapporteerde totalen

**Status:** accepted

## Resultaat

Hoeveel van elke 100 aan inkomsten kost de bedrijfsvoering van een Europese bank?
In **Verdienkracht** ziet de belegger de [kostenratio](../../../../docs/theorie/banken/rekenkader.md)
als beide benodigde totalen rechtstreeks uit standaardposten in ESEF/XBRL
blijken en de inkomsten positief zijn.
Per jaar kan hij de bedragen herleiden tot het vermelde verslag.
Bij onvolledige dekking blijven de bruikbare bedragen zichtbaar en staat
er waarom de ratio ontbreekt.

## Van bron naar jaarcijfers

**Eigenaarsbesluit.** Alleen ophalen en normaliseren wijzigen. De publieke
interfaces, applicatie, opslag, analyse en rapportage blijven intact.
Zo toetsen we de [vervangbaarheid van de modules](../../../../CLAUDE.md#architectuur).

**Ophalen** gebruikt de [ESEF-koppeling](../../../../backend/aimm/koppelingen/esef.py)
voor de onderneming achter de notering. Een Europese bank heeft geen
Amerikaanse SEC-identificatie nodig.

**Normaliseren** selecteert uit de lokaal bewaarde publicaties de totalen
volgens de [financiële definities](../../../../docs/theorie/banken/doel-en-gegevens.md).
De opbouw van de geconsolideerde resultatenrekening bepaalt of een totaal
past. Bewaar bij het ophalen zo nodig ook de onderbouwing uit het
ESEF-rapportpakket. Blijkt de samenstelling van een totaal lokaal
onvoldoende om de economische betekenis vast te stellen, laat die post open.
De twee totalen volstaan zonder uitsplitsing van de baten.
Een kostenpost die ook kredietverliezen bevat, is bijvoorbeeld ongeschikt.
Afleidingen, aangepaste bankratio’s en ongestructureerde tabellen vallen buiten 03b.

Beperk de reeks tot het laatste gerapporteerde boekjaar en maximaal vier direct
voorafgaande boekjaren. Ontbrekende tussenjaren tellen mee en blijven zichtbaar. Gebruik per
jaar de nieuwste geconsolideerde publicatie die dat jaar rapporteert, inclusief
herzieningen. Houd periode, valuta en schaal gelijk. Vul een onduidelijke of
ontbrekende post nooit aan uit een oudere publicatie.

**Verversen** mislukt als de benodigde publicaties niet betrouwbaar te bepalen
zijn of een noodzakelijk verslag onleesbaar of onbereikbaar is.
Verslagen die alleen jaren buiten de reeks bestrijken, blokkeren de verversing niet.
Een ontbrekende post in een geldig verslag is op zichzelf geen ophaalfout.
Behoud de [reekskeuze van 03a](../03a-gemeenschappelijke-jaarcijfers/spec.md#wat-verandert).
Alleen ratio’s en bruikbare bedragen binnen de getoonde periode van elke
reeks tellen mee. Een verversing zonder enig bruikbaar bedrag mislukt.

## Broncontrole door de bouwer

Vergelijk voor ABN AMRO, Nordea en ING de opgeslagen bronposten met de
oorspronkelijke geconsolideerde ESEF-publicaties van 2025. Controleer aan
de hand van de lokaal bewaarde onderbouwing of elk passend, rechtstreeks
gerapporteerd standaardtotaal is overgenomen en of de bedrijfskosten
kredietverliezen uitsluiten. Blijft een onvoldoende onderbouwde post open?

## Acceptatietest eigenaar

Open **Verdienkracht**. Kies bij een bewaarde uitkomst **Opnieuw ophalen**
om de bronselectie te controleren. Begin voor ING met een eerste analyse
zonder bewaarde uitkomst.

Controleer voor de drie banken in **Bekijk bedragen** het verslag, de periode
en de bedragen voor 2025. Bij een herziening geldt de nieuwste publicatie.
Blijft bij een ontbrekend totaal het andere bruikbare bedrag zichtbaar en
zie je waarom de ratio ontbreekt?

Gebruik voor de vaste rekenproef de volgende bedragen in miljoenen euro.
Deze proef bewijst op zichzelf geen ESEF-dekking.

1. **ABN AMRO** — geven 5.610 bedrijfskosten op 8.716 inkomsten **64,36%**?
2. **Nordea** — geven 5.405 bedrijfskosten op 11.743 inkomsten **46,03%**?
3. **ING** — zie je bij een eerste analyse 23.035 inkomsten en een reden
   voor de ontbrekende ratio? De totale lasten van 13.887 omvatten kredietlasten.
   Een ratio van **60,29%** zou de belegger misleiden.
4. Controleer een vergelijkingsjaar waarin de nieuwste publicatie alleen de
   inkomsten eenduidig vermeldt. Blijven de kosten open als een ouder verslag
   beide bedragen bevat?
5. Kies **Opnieuw ophalen** bij een reeks met een berekenbare ratio. Laat in de geïsoleerde
   omgeving eerst één noodzakelijk verslag uitvallen. Probeer daarna een
   herziening waarin alleen buiten de vijf jaar een ratio overblijft.
   Zie je beide keren de fout en na heropenen de eerdere cijfers en ophaaltijd?
   Ververs daarna een reeks met alleen inkomsten met vijf geldige verslagjaren
   zonder enig bruikbaar bedrag. Zie je de fout en na heropenen de eerdere
   inkomsten en ophaaltijd?
6. Blijven de SEC/XBRL-uitkomst van Bank of America en de melding bij
   ontbrekende XBRL-dekking uit 03a ongewijzigd?

Gebruik zo nodig gecontroleerde leveringen voor de rekenproef en de
verversings- en vergelijkingsgevallen. Leg het verschil tussen
bruikbare en ongeschikte kostentotalen vast in één kleine normalisatieproef.
