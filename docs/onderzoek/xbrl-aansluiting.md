# Aansluiting van herziene winst en kasstromen

Bronproef van 19 december 2026. De bedragen hieronder zijn miljoenen USD.

## Welke aanpak werkt?

De [SEC Companyfacts API](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) beperkt zich tot standaardbegrippen voor de hele onderneming. De [SEC-datasets](https://www.sec.gov/files/financial-statement-data-sets.pdf) koppelen ook eigen begrippen aan de indiening. AIMM gebruikt hiervoor de oorspronkelijke XBRL met rekenrelaties. Zo kan een eigen post de kasstroom verklaren zonder een woordenlijst per onderneming.

[EdgarTools](https://edgartools.readthedocs.io/en/stable/getting-xbrl/) combineert overlappende publicaties. Voor rendement is aanvullend bewijs nodig dat de herziene winst bij het historische kapitaal past. In lijn met [Arelle](https://arelle.readthedocs.io/en/2.38.14/apidocs/arelle/arelle.ValidateXbrlCalcs.html) en [XBRL Calculations 1.1](https://www.xbrl.org/Specification/calculation-1.1/REC-2023-02-22/calculation-1.1-REC-2023-02-22.html) controleert AIMM context, eenheid, rekengewichten en afronding. Een sluitende optelling alleen verklaart een herziening onvoldoende.

Voor een verplaatste last moeten de groepsstaten sluiten. Omzet, winst vóór belasting, belasting en nettowinst blijven gelijk. Eén gewijzigde bedrijfslast moet precies terugkomen als afzonderlijke last buiten het bedrijfsresultaat. Ook de overige posten moeten aansluiten, zo nodig via een tussenliggende publicatie met hetzelfde slot. Een strijdige latere opgave blijft reden om bewijs af te wijzen.

## Bronproef Alphabet

Vergelijk in de [10-K over 2019](https://www.sec.gov/Archives/edgar/data/1652044/000165204420000008/goog10-k2019.htm) de vergelijkende cijfers met de oorspronkelijke jaarrekeningen. De herindeling van prestatievergoedingen verhoogt het bedrijfsresultaat zonder extra nettowinst.

| Boekjaar | Oorspronkelijk | Herzien | Gemiddeld aangewend kapitaal | ROCE |
|---|---:|---:|---:|---:|
| 2017 | 26.146 | 26.178 | 161.926,5 | 16,17% |
| 2018 | 26.321 | 27.524 | 185.642 | 14,83% |

De [leaseovergang](https://storage.fasb.org/ASU_2018-11.pdf) laat oude vergelijkende cijfers toe. De [XBRL van het eerste kwartaal](https://www.sec.gov/Archives/edgar/data/1652044/000165204419000015/goog10-qq12019_htm.xml) geeft enkele mutaties per 1 januari 2019. Totale activa en kortlopende verplichtingen op de nieuwe grondslag zijn daaruit onvoldoende te reconstrueren. ROCE blijft open.

De [10-K over 2025](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm) geeft 164.713 operationele kasstroom en 91.447 materiële aankopen. Het verschil van 73.266 sluit aan bij [Stock Analysis](https://stockanalysis.com/stocks/googl/financials/cash-flow-statement/), uitsluitend gebruikt als externe vergelijking. Overnames en aankopen van immateriële en andere activa staan samen in één post van 1.592. AIMM toont daarom de tussenstand apart. De volledige vrije kasstroom blijft onbekend.

## Herhalen

Vergelijk publicatiekeuze 62 en 63 op dezelfde XBRL-bestanden voor Alphabet, Disney, Johnson & Johnson, Genuine Parts, Microsoft, Apple, Airbus en Ahold Delhaize. Vergelijk per boekjaar elk bestaand kasbedrag en ROCE vóór afronding. Controleer bij Alphabet ook de bronverwijzingen, de ontbrekende opening en de afzonderlijke kasreeks in de browser. Zie [de gerichte tegenproeven](../../backend/tests/test_sec_aansluiting.py).
