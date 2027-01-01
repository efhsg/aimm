# Bouwverslag: dividend aan de eigen aandeelhouders

## Resultaat

Meldt de kasstroom alleen het totale dividend, dan rekent AIMM het zonder grens aan de eigen aandeelhouders toe als het
vermogensverloop het volledig bij de moeder verdeelt (A) of als de betaling exact aansluit op toegekend en te betalen dividend (B).
Geen dividendbedrag wijzigt; alleen de grens vervalt.

| | Dividend | Kas min uitkering | Deel van de kas |
|---|---|---|---|
| Genuine Parts 2021–2025 (B) | 465,6 · 495,9 · 526,7 · 554,9 · 563,8 mln USD | 2024 −21, 2025 −143 mln USD | 86% |
| ASML 2021–2025 (A) | 1.368,3 · 2.559,8 · 2.348,3 · 2.452,9 · 2.550,3 mln EUR | 2021–2023 hoogstens 38, 23, 264 mln EUR | 31% in 2024, 74% in 2025, samen 55% |
| Sligro 2022–2024 (A) | 13 · 24 · 13 mln EUR | 2022 en 2024 hoogstens −8 en −4 mln EUR | inkoop open |

Onder de conclusie op de kaart, zonder openklappen:

> **2024** · Het tekort van 21 miljoen USD gaat ervan uit dat de dividendschuld aan het begin van het jaar, 133 miljoen USD, volledig
> aan de eigen aandeelhouders toekwam. Klopt dat niet, dan kan het tekort wegvallen.
>
> **2025** · Het tekort van 143 miljoen USD gaat ervan uit dat de dividendschuld aan het begin van het jaar, 134 miljoen USD, volledig
> aan de eigen aandeelhouders toekwam. Klopt dat niet, dan kan het tekort alleen kleiner worden: ook dan blijft minstens 8,6 miljoen USD over.

De tegel en de tabelregel Uitkeringsrendement noemen de aanname in één korte regel. Herkomst toont bij Genuine Parts 2025
134.355, 572.778 en 143.291 duizend USD en bij ASML 2025 de 2.550,3 mln EUR bij de ingehouden winst.

## Herstel R1-F1 en R1-F2: de gedeelde aanname

**Aanname die niet klopte:** wat AIMM niet onder een bekend begrip vindt, staat niet in het verslag, en één los feit bij een kolom
bewijst dat het hele verloop er is. Zij besliste op vier plaatsen in `ondernemingen/uitkering.py`:

1. De lezer liet eigen begrippen weg, dus ook de 488 mln USD in de minderheidskolom van Walmart 2019.
2. De uitleg bij A en B ontkende daardoor elk minderheidsdividend.
3. A nam elk minderheidslid in het verslag als kolom, ook uit een toelichting.
4. B nam elk jaarfeit bij de moeder als bewijs van het verloop van het vorige jaar.

**Nu geldt:**

- Een kolom telt pas als het verloop haar eigen vermogen aan het begin en aan het einde van dat jaar toont (`_in_verloop`). Een feit over de
  minderheid op een andere of tweede as is geen kolom; als tegenbewijs telt het wel (zie R2-F1).
- A vraagt de minderheidskolom van het jaar zelf, zonder dividend en zonder eigen post van het verslag. Wat zo'n post betekent, staat
  niet vast; AIMM leest de naam niet. Dan blijft het dividend een bovengrens.
- B vraagt in beide jaren de kolom en het dividend van de moeder en, als het verslag een minderheid kent, ook haar kolom.
- De uitleg zegt alleen wat de regel bewijst. Bij Genuine Parts staat er dat AIMM onder de onderzochte standaardbegrippen geen
  afzonderlijk minderheidsdividend vindt, en dat de minderheidskolom wel een eigen post bevat waarvan niet vaststaat of er dividend in zit.
  De spec aanvaardt B daar uitdrukkelijk, met de aanname over de beginschuld.

**Walmart 2019** (SEC 0000104169-19-000016): 6.102 mln USD is weer "hoogstens", met de reden dat er dividend aan
minderheidsaandeelhouders in kan zitten. Herkomst ontkent het afzonderlijke minderheidsdividend dus niet. Dat geldt voor 2012–2019.

## Herstel R2-F1: eerst tegenbewijs, dan kolommen

**Aanname die niet klopte:** tegenbewijs staat in de kolommen die AIMM voor het bewijs kiest. Het is de rest van de aanname achter R1-F1.
Zij besliste bij SEC in `verloop_sec` (alleen de vermogensas, of het minderheidslid), bij ESEF in `xbrl._feiten` (hooguit één as, in de
gekozen valuta) en in `_aan_minderheid` (alleen perioden die geheel binnen de jaren vallen).

**Eén regel voor de hele soort:** bewijs vóór de toerekening komt alleen uit het vermogensverloop van de vereiste jaren; tegenbewijs telt
overal. `_tegenbewijs` leest bij SEC en ESEF alle feiten van het verslag vóór elke keuze op as, kolom of valuta. Dividend aan de minderheid onder een
standaardbegrip, betaald, toegekend of nog te betalen, laat A en B falen als het dit of het voorgaande boekjaar raakt (voor A hersteld
bij R3-F1). Nul telt niet, een tegenstrijdige opgave wel. De aparte sleutel voor feiten op een andere as is vervallen. De uitleg bij B zegt alleen dat
AIMM onder de onderzochte standaardbegrippen geen afzonderlijk minderheidsdividend vindt.

| Proef op de echte leveringen | Uitkomst |
|---|---|
| Genuine Parts, instantie over 2025 plus 2 mln USD uitkering aan de minderheid over 2024, per dochter (`srt:OwnershipAxis`) | 2025 weer een bovengrens, 2012–2024 vast |
| ASML, verslag over 2025 plus 2 mln minderheidsdividend op twee andere assen en in USD | 2025 weer een bovengrens, 2019–2024 vast |
| Ongewijzigd: Genuine Parts, ASML, Sligro | vast volgens de spec |
| Ongewijzigd: Walmart 2012–2019, Samsung, Alphabet | bovengrens |

De blijvende test leest een kleine SEC-instantie met een uitkering per dochter. De volledige lijst is bij dit herstel niet opnieuw vergeleken.

## Herstel R3-F1: één controle vóór A en B

**Aanname die niet klopte:** elk bewijs kiest zelf over welke jaren tegenbewijs telt. Zij besliste in `_verdeling` (A, alleen dit boekjaar)
en in `_aansluiting` (B, beide boekjaren). Een sluitende verdeling van dit jaar zegt echter niet of de betaling ook een schuld van vorig
jaar aan de minderheid bevat.

**Nu geldt:** `_dividend` toetst het tegenbewijs één keer, na de bestaande voorrangsregels en vóór A en B, over dit en het voorgaande boekjaar.
A en B bevatten alleen nog hun eigen eisen aan positief bewijs. Het begin van het voorgaande boekjaar komt uit het verslag; toont het
dat jaar niet, dan tellen de 52 weken ervoor.

| Proef, zelfde versie | Uitkomst |
|---|---|
| 13 mln betaald en in het verloop verdeeld, 12 mln vrije kas, 2 mln vorig jaar aan de minderheid toegekend | hoogstens 13; verschil minstens −1, geen vast tekort |
| Hetzelfde zonder die 2 mln, of met 2 mln van twee jaar terug | 13 vast; tekort van 1 |
| ASML 2025 plus 2 mln minderheidsdividend over alleen 2024, per dochter en in USD | 2025 bovengrens, 2019–2024 vast |
| Punt 5: ASML 2025 plus 2 mln in de minderheidskolom over 2025 | 2025 bovengrens, 2019–2024 vast |
| Punt 5: Genuine Parts, te betalen dividend eind 2024 plus 1 duizend USD | 2024 en 2025 bovengrens, 2012–2023 vast |
| Punt 5: 10 + 50 − 8 = 52, waarvan 2 vorig jaar aan de minderheid | hoogstens 52 (blijvende test) |
| Genuine Parts 2025 plus 2 mln per dochter over 2024 op een andere as | 2025 bovengrens, 2012–2024 vast |
| Ongewijzigd: Genuine Parts 2012–2025, ASML 2019–2025, Sligro 2022–2024 | vast, zelfde bedragen |
| Ongewijzigd: Walmart 2008–2019, Samsung 2020–2025, Alphabet 2015, 2024 en 2025 | bovengrens |

De blijvende test voor A heeft er één geval bij: dividend in de minderheidskolom van het vorige jaar.

## Waar de keuzes vallen

- **Normalisatie**, `ondernemingen/uitkering.py`: `_verdeling` (A) en `_aansluiting` (B), na de bestaande regels. B legt de twee
  boekjaren en de beginschuld vast als `aanname`. De begrippen staan in beide koppeltabellen onder `dividend_verloop`.
- **Analyse**: `uitkering.py` rekent bij een tekort uit wat overblijft als de hele beginschuld naar de minderheid ging.
  `uitkeringskaart.py` maakt daar het voorbehoud van. De bestaande rekenregels zijn gelijk gebleven.
- **Rapportage** toont dat voorbehoud ook bij het verschil in de tabel en in de cijferlijst van het gesprek.
- `PUBLICATIEKEUZE` en `ANALYSEVERSIE` zijn verhoogd, zodat opgeslagen cijfers opnieuw worden verwerkt.

Strenger uitgelegd dan de spec letterlijk zegt, telkens ten gunste van de bovengrens:

- Meldt de kasstroom apart een minderheidsdividend dat de bestaande regels niet konden plaatsen, dan gelden A en B niet.
- Ook een uitkering aan de minderheid onder een eigen standaardbegrip telt als minderheidsdividend.
- Bij B mag het totaal in het verloop in geen van beide jaren afwijken van het bedrag van de moeder.
- Zonder minderheidskolom in het verloop van dat jaar faalt A zodra het verslag ergens een standaardbegrip voor een minderheidsbelang uit de koppeltabel gebruikt.

## Bewijs

Invoer: alle 41 leveringen van de standaardlijst en het register in de gedeelde broncache. Route: `normalisatie.normaliseer`, en voor de
kaart `analyse.analyseer` en `uitkeringskaart`, vóór en na de wijziging.

- **Uitkomst na het herstel.** Vast: Genuine Parts 2012–2025 (B), ASML 2019–2025 en Sligro 2022–2024 (A). Bovengrens, zoals vóór deze
  stap: Walmart, Samsung, Alphabet, Nike 2008–2011, Heineken, LVMH, Philip Morris, NextEra, Apple en UnitedHealth. Shell en Ahold Delhaize houden hun
  dividend zonder grens via de bestaande regels.
- **Omvang van de herhaling.** De vergelijking van alle 41 leveringen, met gelijke bedragen en inkoop, is van vóór het herstel. Daarna zijn
  twee van de drie delen herhaald, plus Walmart, Genuine Parts, ASML, Sligro en Shell apart. Het derde deel brak af op de geheugengrens van het proefscript.
- **Eerste misser, op de echte leveringen.** Te betalen dividend van Genuine Parts eind 2024 plus 1 duizend USD: 2024 en 2025 zijn weer
  een bovengrens, 2021–2023 blijven vast. ASML met een bedrag bij het minderheidsbelang in 2025: alleen 2025 is weer een bovengrens.
- **Blijvende test** in `backend/tests/test_uitkering.py`: deze gevallen, 10 + 50 − 8 = 52 met 2 voor de minderheid in het vorige
  jaar, een vorig jaar met alleen de moederwinst of zonder minderheidskolom, een minderheid alleen in een toelichting, en een eigen post in de kolom.
- `architectuur.sh` en de typecontrole van de frontend vonden niets; de eerste is na het herstel herhaald, met de 45 tests in `test_uitkering.py`. Vóór het herstel slaagden van de tests voor uitkering, prijs en kapitaalallocatie er
  226; één test in `test_prijs.py` vraagt een database die deze losse proef niet had.

## Grenzen

- Walmart blijft een bovengrens, ook al is 6.102 mln USD waarschijnlijk geheel van de moeder. Alleen de naam van een eigen begrip wijst daarop.
- Het uitkeringsrendement is niet met de koersen van 30 december 2026 nagerekend, en de kaart is niet in de browser bekeken.
  De tekst van tegel en tabelregel is met een aangenomen beurswaarde gecontroleerd.
- Een minderheid die het verslag alleen onder een eigen begrip meldt, herkent AIMM niet altijd. Bij B noemt de aanname dat risico voor de beginschuld.
