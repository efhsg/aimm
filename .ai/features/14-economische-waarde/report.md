# Bouwverslag 14 · Economische waarde en prijsoordeel

## Resultaat

Op **Prijs** staat bij een reguliere onderneming de kaart "Is de koers verdedigbaar?". De belegger ziet welke operationele marge de koers vraagt naast
de eigen boekjaren, de waarde per aandeel in vier paden, de financiering per pad, het effect van minder concurrentievoordeel en van een andere schuld.
Eronder legt de belegger een eigen prijsoordeel vast. Koers, aandelen, omzet, kas en rente staan al ingevuld; schuld en aannames vult de belegger zelf in.
Elke wijziging rekent door. **Bewaar** voegt een berekening toe die met haar grondslag te heropenen is.

## Waar de beslissingen staan

| Beslissing | Plaats |
|---|---|
| Waarde, financiering, eindfase, vereiste marge, geldigheid van het oordeel | `analyse/waardering.py` |
| Momentopname van koers, aandelen en jaarcijfers | `analyse/waarderingsbasis.py` |
| Bewaarde berekeningen per ISIN en notering, alleen toevoegen | `Waarderingen` in `opslag.py` |
| Controle van invoer en grondslag, routes | `app.py` |
| Invoer lezen, tonen en bewaren | `frontend/app/waardering/` |
| Vorm voor aanname naast feit | `docs/ontwerp/design.md` |

## Bewijs

Gerekend in de app met de vaste invoer uit de spec, koersen van 24 december 2026.

| Proef | Uitkomst |
|---|---|
| Vier paden | €19,87, €26,91, €31,87 en €40,05 |
| Vereiste marge, interval 0–10% | 4,2152884%, boven 3,84% (2025) en onder 4,39% (2021) |
| Jaar 1 en eindfase van de basis | omzet 94.199,04, winst 2.084,67, uitkering 1.707,88; duurzame winst 2.305,98, eindwaarde 30.926,619 |
| Positief pad, jaar 1 | herinvestering 960,46, uitkering 1.609,06; aandeel 36,2% in jaar 5, daarna 16,7% |
| Andere schuld 18.403 en 57,72% | 8,55% kapitaalkosten, €29,53 en 4,44% marge, boven 2021 |
| Alleen de koers naar €30 of €500 | marge 3,63% of "Geen oplossing"; de vier waarden blijven |
| Nieuw rendement gelijk aan de kapitaalkosten | €29,79 |
| Eenmalige uitgave 5.500 in jaar 1 | kas −187,12, basis open, positief blijft €40,05 |
| Eenmalige uitgave 2.000 in jaar 1 | kas 3.312,88 onder de buffer, €29,78 voorwaardelijk |
| Duurzame groei gelijk aan de kapitaalkosten | geen eindwaarde, met reden; andere paden blijven |
| Bewaren, herladen, koers wijzigen | uitkomst, oordeel en onderbouwing terug; daarna "Nog te bevestigen" |
| Berekening op een koers van €35,10 van 17 december | blijft staan met oud → nieuw; de knop rekent met €36,52. De oude grondslag is hiervoor nagemaakt |
| Shell Amsterdam | begint leeg; zonder wisselkoers alleen USD-waarden met reden, met 1,07054 USD per EUR ook in EUR |
| ING | geen kaart |
| 375 px | geen schuivende pagina |

Een losse narekening buiten de rekenkern gaf dezelfde spec-uitkomsten. De hele backendtest met database (380), de typecontrole en de
architectuurcontrole slagen. `test_waardering.py` heeft zeven tests: de proef, tekorten, de dekking van de eindbuffer, geld uit aandelen, de geldigheid van een oordeel,
ontbrekende invoer en de dag van de wisselkoers.

## Hersteld na een bericht tijdens de bouw

Beide fouten lieten geld in de jaarbrug los van zijn tegenpost.

| Fout | Nu |
|---|---|
| Een buffertekort in het laatste jaar verdween bij de eindfase: uitgaven van 3.000 en 5.000 gaven beide €30,41 | Het tekort gaat van de eerste uitkering erna af: €29,63 bij 3.000. Bij 5.000 dekt die uitkering het niet; de waarde blijft open. Met zeven jaren rekent dit door. Geldt ook voor de vereiste marge |
| Emissie of teruggetelde aandelenbeloning zonder aandelen verhoogde de waarde | Een emissie vraagt een emissieprijs, waaruit de aandelen volgen. Beloning vraagt uitgegeven aandelen in hetzelfde jaar. Anders blijft het pad open met de reden. Uitgeven en inkopen tegen dezelfde prijs geeft weer €31,87 |

## Hersteld na de review

**De aanname die niet klopte:** een getal zou zonder zijn betekenis verder kunnen. Herkomst, dag, vaststelling en de uitkomst waarvoor een veld nodig is,
werden daarna geraden, weggelaten of voor alles tegelijk beslist. Zij besliste op deze plekken:

| Bevinding | Waar | Nu |
|---|---|---|
| R1-F1 | `opNieuweBasis` in `waardering/model.ts` vergeleek de rente als tekst met veldvolgorde | Vergelijkt per veld. Waarde, bron en datum van de rente volgen samen de bron, de motivering apart. Koers, wisselkoers en hun dagen gaan ook samen: een eigen koers krijgt nooit een nieuwe wisselkoers |
| R1-F2 | `waarderingsbasis.py` en de historische tabel lieten markeringen weg | `≈`, "afgeleid uit toelichting · geschat" en de betekenis staan bij elk leasebedrag en bij het invulveld. Ook de grenzen van rentelast en rentedekking staan er nu, in dezelfde woorden als op Verdienkracht. De kop zegt niet meer dat alles gerapporteerd is |
| R1-F3 | `_koers` in `waardering.py` | De wisselkoers heeft een eigen datum. Zonder koersdatum, of bij een andere dag, blijven koersvergelijking, vereiste marge en oordeel open met de reden. De waarden in de rekenvaluta blijven staan |
| R1-F4 | Kaart en formulier rekenden zelf | Analyse levert boven, onder of gelijk, de paden die het oordeel kunnen keren, de contante uitkeringen, de winst van anderen en de geldende aannames per pad. Gelijk betekent onafgerond gelijk |
| R1-F5 | `_pad` stopte bij elk ontbrekend veld | Elk gebrek noemt vanaf welk jaar het telt. Het jaarpad loopt tot dat jaar; een veld van de eindfase raakt geen jaar |
| R1-F6 | De omgekeerde toets hield het gebrek van een marge die zij zelf invult | Wat de zoekfunctie invult, vervalt als gebrek. Dat geldt ook voor de toets met rendement gelijk aan de kapitaalkosten |

| Proef in de app | Uitkomst |
|---|---|
| Ahold bewaard, heropend, bronrente van 3,25584% naar 4% | basis €27,31, marge 4,71%; eigen premie, schuld en 873 miljoen aandelen blijven |
| Hetzelfde met een eigen rente van 3,5% | blijft 3,5% |
| Shell 2025 | ≈ 5.261 miljoen USD, "Geschatte aflossing: de rente op leases is er al af" |
| Shell met koersdatum 24 december 2024 en de wisselkoers van 2026, of zonder koersdatum | vergelijking open; met een wisselkoers van dezelfde dag weer beschikbaar |
| Ahold bij een toetskoers van €31,88 | waarden en oordeel zeggen beide "minder dan 0,1% onder de koers"; Positief kan het keren |
| Duurzaam rendement leeg, kasbehoefte 3.800 in elk jaar | tekort van 195,00 miljoen in jaar 1, met de bedragen van dat jaar |
| Basismarge leeg | vereiste marge 4,2152884%; alleen het basispad blijft open |

De hogere rente is nagebootst door de app een door de server ondertekende grondslag met 4% te geven. De vaste proefuitkomsten zijn daarna gelijk gebleven.
Bij het herstel bleek ook dat **Nieuwe berekening** kort de vorige uitkomst liet staan en de invoer dicht hield; ook dat is verholpen.

## Hersteld na de tweede review

**De aanname die niet klopte:** één eindpunt, het laatste volledige jaar van het pad, zou bepalen welke conclusies er zijn. Elke toets heeft nu
haar eigen bereik, en Analyse zegt per toets wat vaststaat en waar zij eindigt.

| Bevinding | Waar de aanname besliste | Nu |
|---|---|---|
| R2-F1 | `_pad`, `_jaren` en `_financiering` toetsten alleen volledige jaren en noemden dat "Buffer gehaald" | De kas aan het begin van het eerste onvolledige jaar wordt ook getoetst, vanaf jaar 1. "Buffer gehaald" vraagt elk jaareinde; anders staat er "Nog open" met het laatste getoetste jaar. Zonder buffer telt een bewezen tekort nog steeds |
| R2-F2 | `_eindfase` gaf niets door; Rapportage las een ontbrekend bedrag als "niet gedekt" | Analyse geeft `dekking`: gedekt, tekort of open. Zij hangt alleen af van winst, groei en rendement, niet van de kapitaalkosten |
| R2-F3 | `Jaarpaden`, `Concurrentievoordeel` en het oordeel vroegen eerst een voorwaarts pad | De terugrekening, de toets zonder extra rendement en het oordeel tonen wat zij zelf hebben |
| R2-F4 | `_velden` bewaarde het eerst gevonden gebrek per veld | Per veld telt de vroegste blokkade, met het jaar erbij. Een ongeldige waarde telt als leeg, zodat geen berekening haar gebruikt |

| Ahold in de app | Uitkomst |
|---|---|
| Kasbehoefte 0;0;0;0;3800, investeringen van jaar 5 leeg | "Binnen jaar 5", kas −195,00, "Ongedekt tekort"; de andere paden blijven |
| Hetzelfde zonder kasbehoefte | "Nog open", jaareinde getoetst tot en met jaar 4 van 5 |
| Uitgave 3.000 in jaar 5, duurzaam rendement leeg | buffertekort 1.101,88; of de uitkering erna dat dekt, "staat nog niet vast". Met 12% gedekt en €29,63 |
| Alle eigen marges leeg | terugrekening van 4,2152884% met vijf jaren en het zoekinterval 0–10% |
| Emissie 1.000 met prijzen ;30;30;30;-1 | "nog nodig: emissieprijs per aandeel in jaar 1"; de andere paden blijven €19,87, €26,91 en €40,05 |

Beloning in aandelen met alleen het laatste jaar uitgegeven aandelen leeg blijft in de rekenkern ook open. De vaste proefuitkomsten zijn gelijk gebleven.

## Keuzes

- Ontbreekt de prijs bij een emissie of inkoop, dan stopt het hele pad bij dat jaar, ook de toets van dat jaareinde: zonder prijs staat de emissie zelf niet vast. De kas aan het begin van dat jaar is wel getoetst.
- Een leeg pad volgt de kolom "Alle paden", niet de basis. Een schok in de basis raakt de andere paden dus niet.
- Een duurzame groei boven de risicovrije rente geeft geen eindwaarde, dezelfde grens als in 13.
- Zijn er andere aanspraken op de winst, of is dat niet vastgesteld, dan blijft de waarde open.
- Een rekenproef draagt geen oordeel goedkoop, fair of duur. "Onzeker" mag altijd, met een reden.
- De vereiste marge is alleen gezocht in het gekozen interval, in honderd stappen. Twee oplossingen binnen één stap vallen niet op.

## Wat open blijft

- De kaart zit niet in het cijferpakket en is niet met **Bespreek deze kaart** te gebruiken. De spec vraagt dit niet.
- Een andere schuld past de bèta aan via de ingevulde verhouding. AIMM toont schuld ÷ beurswaarde ter controle, maar kiest de verhouding niet zelf.
- Kredietvoorwaarden zijn niet getoetst; de kaart zegt dat.
- Een rechtstreeks gemelde leasebetaling, zoals bij Ahold, kan rente bevatten. XBRL zegt dat niet; de kaart waarschuwt ervoor en splitst niets.
- Een zelf ingevulde wisselkoers met datum wordt niet tegen een bron gecontroleerd.
