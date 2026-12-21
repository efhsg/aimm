# Stap 09g — Bedrijfsresultaat afleiden als de lasten ook rente bevatten

**Status:** accepted

## Resultaat

**Hoeveel houdt de onderneming van haar omzet over en wat verdient ze op het
aangewende kapitaal als ze zelf geen bedrijfsresultaat vermeldt?**

In **Verdienkracht** zie ik ook dan de operationele marge en het
[rendement op aangewend kapitaal vóór belasting](../../../../docs/theorie/ondernemingen/rekenkader.md#rendement-op-kapitaal)
als de groepsrekening de berekening draagt. Ik kan nagaan welke omzet
AIMM voor zowel de marge als de omloop gebruikt. Is zoals bij ExxonMobil
de groepsdekking onzeker, dan zie ik per jaar waarom de netto-omzet en
de daarvan afhankelijke cijfers open blijven.
Bij de cijfers staat **afgeleid volgens AIMM**. Via **Bekijk bedragen → Herkomst**
zie ik per jaar de berekening, de weggelaten posten, de bron en de valuta.

Bij Shell lees ik bijvoorbeeld “Shell vermeldt geen afzonderlijk bedrijfsresultaat.
AIMM laat in 2025 de deelnemingswinst van 1.618 miljoen USD en de volledige post
rente en overige baten van 5.227 miljoen USD buiten de berekening.”
Deelnemingen kunnen wel in het aangewende kapitaal zitten. Dat beperkt de
vergelijkbaarheid met een bedrijf dat dezelfde activiteiten zelf uitvoert.

## Herziening van 09d

[09d](../09d-naamregels/spec.md#acceptatietest-eigenaar) liet Shell open
omdat de overige baten ook operationele bestanddelen kunnen bevatten. Dat bezwaar
blijft gelden voor een reconstructie van wat Shell zelf als operationeel zou
presenteren. Voor de [afleiding van AIMM](../../../../docs/theorie/ondernemingen/doel-en-gegevens.md#benodigde-gegevens)
volstaat het om de omzet en de bijbehorende lasten te kunnen afbakenen. De
samenstelling van een volledig uitgesloten batenpost hoeft dan niet bekend te zijn.
Dit vervangt de eerdere verwachting dat Shell open blijft. Het verbod op
naamregels en de [architectuur](../../../../CLAUDE.md#architectuur) blijven gelden.

Een passend gerapporteerd bedrijfsresultaat gaat voor, ook bij nul of verlies.
De bestaande afleiding uit brutowinst en bedrijfslasten blijft geldig. Ontbreekt
een passend subtotaal en bevat het lastentotaal ook rente, dan gebruikt AIMM
bij reguliere ondernemingen de volgende afleiding.

- **Bedrijfsresultaat = netto-omzet − (totale lasten vóór winstbelasting −
  uitgesloten lasten).** Sluit de daarin begrepen rentelasten uit. Doe dit ook
  voor afzonderlijke posten die de verslaggevingsstandaard uitdrukkelijk buiten
  het bedrijfsresultaat plaatst. Verwerk elke post eenmaal met het eigen teken.
  Afschrijvingen, afwaarderingen en aandelenbeloning blijven in de lasten.
- **Tegenproef** vanuit de winst vóór belasting. Tel dezelfde uitgesloten lasten
  terug en verwijder alle baten buiten de netto-omzet, inclusief het resultaat
  uit deelnemingen. Een negatief resultaat verwijder je met zijn eigen teken.
- **Aansluiting.** Beide routes moeten binnen de bronprecisie hetzelfde bedrag
  geven voor dezelfde groep, periode, activiteiten en valuta. Gebruik één
  ESEF- of SEC/XBRL-publicatie. Controleer of de omzet volledig is en de
  resterende lasten bedrijfskosten zijn. Beide sommen kunnen immers sluiten
  met dezelfde gemiste omzet of een verborgen financieringslast. Blijft de
  afbakening onzeker, laat het bedrijfsresultaat dan open met de reden.
  Behoud zelfstandig onderbouwde omzet, omloop en kas.

### Welke omzet telt mee?

Gebruik de netto-omzet uit de groepsstaat als die eenduidig vaststaat.
Anders volstaat een rechtstreeks gerapporteerd XBRL-totaal zonder dimensies
voor de omzet aan externe klanten van dezelfde groep, periode en valuta.
Zijn omzet en overige baten onder hetzelfde begrip alleen via leden op de
productas te onderscheiden, dan blijven de netto-omzet en de daarvan
afhankelijke cijfers open met reden.

Gebruik dezelfde netto-omzet voor de afleiding, de marge en de omloop.
Gebruik de bredere baten nooit als vervanging voor netto-omzet.
De bestaande bijlagen volstaan. Een optelsom van segmenten
of een algemene zoekfunctie over dimensies valt buiten deze stap.

Maak een overgang tussen afgeleid en gerapporteerd zichtbaar als die de
vergelijking beperkt.
Werk bij uitvoering de definitie in de theorie en de [roadmap](../../../../docs/roadmap.md)
bij. De historische bronproeven blijven terugvindbaar.

## Onderbouwing en bronproef

[Morningstar 20109, p. 25](https://morningstardirect.morningstar.com/clientcomm/DataDefinitions-EquityandExecutive.pdf#page=25)
sluit beleggingsinkomsten uit. De keuze om bij deze presentatie alle baten
buiten de omzet weg te laten is van AIMM. [S&P Global via Stock Analysis](https://stockanalysis.com/stocks/shel/financials/income-statement/)
plaatst bij Shell de onderdelen van die 5.227 ook buiten het bedrijfsresultaat.
S&P laat daarnaast 161 en 2.091 aan afwaarderingen weg en komt op 29.834.
AIMM houdt die kosten zichtbaar in het rendement op eerder geïnvesteerd kapitaal.

**Wanneer is het genoeg?** Voor een vergelijking van historische marges en
kapitaalrendementen volstaat deze vaste grondslag. Splits uitgesloten baten
niet verder op om het cijfer van een dataleverancier te reproduceren. Verdiep
alleen als dat de beoordeling van de verdienkracht of de aannames voor de
waardering wezenlijk kan veranderen. De historische marge is op zichzelf
geen prognose.

**Gecontroleerd op 20 december 2026.** Bedragen in miljoenen USD, behalve Ahold.
Voor Shell en Chevron sluiten in de publicatie over 2025 de baten, de lasten
en het resultaat vóór belasting aan met de XBRL-rekenrelaties. Beide routes
geven per boekjaar hetzelfde bedrag.

| Groep en boekjaar | Vanuit netto-omzet | Vanuit winst vóór belasting | Afgeleid | Marge |
|---|---:|---:|---:|---:|
| Shell 2024 | 284.312 − 259.107 + 4.787 | 29.922 + 4.787 − 2.993 − 1.724 | 29.992 | 10,55% |
| Shell 2025 | 266.886 − 243.975 + 4.671 | 29.756 + 4.671 − 1.618 − 5.227 | 27.582 | 10,33% |
| Chevron 2023 | 196.913 − 171.365 + 469 + 212 | 29.584 + 469 + 212 − 5.131 − (−1.095) | 26.229 | 13,32% |
| Chevron 2024 | 193.414 − 175.286 + 594 + 195 | 27.506 + 594 + 195 − 4.596 − 4.782 | 18.917 | 9,78% |
| Chevron 2025 | 184.432 − 169.288 + 1.217 + 313 | 19.743 + 1.217 + 313 − 3.000 − 1.599 | 16.674 | 9,04% |
| ExxonMobil 2025 (alleen rekenvoorbeeld) | 323.905 − 290.970 + 603 + 400 | 41.268 + 603 + 400 − 5.064 − 3.269 | 33.938 | 10,48% |

- **[Shell, ESEF](https://filings.xbrl.org/21380068P1DRHMJ8KU70/2025-12-31/ESEF/NL/0/21380068P1DRHMJ8KU70-2025-12-31.zip)**.
  In de groepsstaat zijn f-1, f-4 en f-7 samen f-10. Rente f-31 zit in de
  lasten f-34. Het verschil tussen f-10 en f-34 is f-37. De balans
  (f-140/141 en f-170/171) geeft gemiddeld aangewend kapitaal
  ((387.609 − 95.034) + (370.350 − 82.415)) / 2 = 290.255.
- **[Chevron, SEC](https://www.sec.gov/Archives/edgar/data/93410/000009341026000078/R3.htm)**.
  De [rekenrelaties](https://www.sec.gov/Archives/edgar/data/93410/000009341026000078/cvx-20251231_cal.xml)
  verbinden in de [XBRL-indiening](https://www.sec.gov/Archives/edgar/data/93410/000009341026000078/cvx-20251231_htm.xml)
  het batentotaal f-90 (189.031) met omzet f-81 (184.432) en de twee overige
  posten f-84 en f-87. In de lasten f-117 zitten rente f-111 en overige
  pensioen- en uitkeringskosten f-114. [FASB ASC 715-20-45-3A](https://storage.fasb.org/ASU%202017-07.pdf#page=12)
  plaatst de componenten buiten het operationele subtotaal voor zover ze geen
  vergoeding voor werk in het boekjaar zijn. Alleen de rente terugtellen zou
  16.361 opleveren. De diensttijdkosten blijven staan.
- **[ExxonMobil, SEC](https://www.sec.gov/Archives/edgar/data/34088/000003408826000045/xom-20251231.htm)**.
  De groepsstaat gebruikt `Revenues` voor alle drie de batenposten en hun
  totaal. In noot 3 geven de uitsplitsing naar contractsoort (226.909 + 96.996)
  en de geografische opgave (137.639 + 186.266) beide **323.905**.
  Volgens de bronproef hebben f-68 en f-1050 hetzelfde lid op
  `srt:ProductOrServiceAxis`. Voor de VS (f-1054), de overige landen
  (f-1057) en het totaal (f-1060) vermeldt de proef niet alle
  [begrippen, assen en leden](https://www.sec.gov/Archives/edgar/data/34088/000003408826000045/xom-20251231_htm.xml)
  of hun [domein-lidrelaties](https://www.sec.gov/Archives/edgar/data/34088/000003408826000045/xom-20251231_def.xml).
  Uit f-1053 volgt de reikwijdte van die feiten niet. De berekening
  hierboven is voor ExxonMobil daarom alleen een rekenvoorbeeld.
  Canada zit al in de omzet buiten de VS. Deelnemingsresultaat en
  overige baten verklaren de
  resterende 8.333. Bij 379.909 gemiddeld aangewend kapitaal daalt de
  berekende omloop daardoor van 87,45 naar 85,26 per 100.
  De [bronproef over 2021–2025](../../../../docs/onderzoek/bedrijfsresultaat-exxonmobil.md)
  toont de rekensommen in drie jaarverslagen en de vergelijking met andere
  dataleveranciers. 09g volgt het omzetadvies uit die proef niet. Ook één
  productgroep kan wereldwijd verkopen, dus de geografische optelsom
  bewijst geen groepsdekking. Sommige heffingen staan in zowel omzet als lasten.
  Dat beperkt de vergelijkbaarheid van de marge en laat de ROCE intact.
- **[Ahold Delhaize, ESEF](https://filings.xbrl.org/724500C9GNBV20UYRX36/2025-12-28/ESEF/NL/0/aholddelhaize-2025-12-28-en.json)**.
  Het gerapporteerde bedrijfsresultaat van 3.542 miljoen EUR (f-13) gaat voor.
  Een afleiding uit alleen de omzet zou hier [460 aan overige bedrijfsbaten](../../../../docs/onderzoek/bedrijfsresultaat-xbrl.md#ahold-delhaize-2025--eur--het-subtotaal-langs-twee-kanten-controleren)
  kunnen missen.

## Samenhang met 06a

De stappen zijn onafhankelijk. 09g gebruikt **rentelasten** om de verdienkracht
vóór financiering te bepalen. [06a](../../06a-kas-na-leases/spec.md) vergelijkt
kas na investeringen, leases en **betaalde rente** met de **groepswinst**.
Die bedragen en de selectie van de kasjaren veranderen door 09g niet.
Bij Shell blijft in 2025 42.863 − 18.947 = **23.916** vóór de betalingen onder
financiering tegenover **18.119** groepswinst (f-405, f-411 en f-43).
De rentelast van 4.671 vult geen ontbrekende kasbetaling in. Het rendement
kan dus bekend zijn terwijl de kas na leases en rente open blijft.

## Acceptatietest eigenaar

Open **Verdienkracht → 5 jaar** voor de getoetste jaarverslagen. Controleer
de volgende uitkomsten voor 2025 en volg de bedragen via **Herkomst**.

1. **Shell** toont 27.582 afgeleid, marge **10,3%**, ROCE **9,5%** en omloop
   **91,9** per 100. Ik zie welke baten buiten de berekening bleven. De
   kas na investeringen blijft **23.916**.
2. **Chevron** toont 16.674 afgeleid en **9,0%** marge op 184.432 omzet.
3. **ExxonMobil** blijft met het huidige bewijs voor 2025 en 2022 open
   voor netto-omzet, afgeleid bedrijfsresultaat, marge, ROCE en omloop.
   Via **Herkomst** zie ik waarom de groepsdekking onzeker is. De totale
   baten van 332.238 verschijnen in 2025 niet als netto-omzet.
4. **Ahold Delhaize** behoudt 3.542 gerapporteerd.
5. In het bouwverslag zie ik voor de [bestaande vergelijking](../../../../scripts/vergelijk.py)
   op dezelfde leveringen per onderneming en boekjaar de oude en nieuwe
   omzet en ROCE waar die door 09g veranderen of open blijven, met de
   bronreden. Controleer vooral waar een eerder getoond bedrag wegvalt.
