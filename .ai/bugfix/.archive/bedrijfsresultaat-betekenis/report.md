# Bedrijfsresultaat van de groep per verslaggevingsstructuur

## Symptoom

Op 18 december 2026 na **Opnieuw ophalen** in Verdienkracht op `main`
(`7850045`, 10 jaar) toont GPC voor 2016 een marge van 8,01%. AIMM gebruikt
1.229,336 miljoen USD aan [segmentwinst vóór concernkosten](https://www.sec.gov/Archives/edgar/data/40987/000004098718000002/gpc-12312017x10k.htm).
Dat overschat de vergelijkbare groepsmarge met 1,18 procentpunt. Voor 2017
ontbreken bedrijfsresultaat en marge ondanks een sluitende resultatenrekening.

## Oorzaak

- [Normalisatie](../../../../backend/aimm/jaarcijfers/ondernemingen.py#L225) kiest
  op aanwezigheid van een standaardtag. De regels voor verschillende
  verslagstructuren zitten samen in `_afgeleid`. Bij GPC 2016 staat
  `OperatingIncomeLoss` alleen in de segmenttoelichting. De [SEC-indiening](https://www.sec.gov/Archives/edgar/data/40987/000004098719000015/0000040987-19-000015-index.htm)
  bevat een losse instantie (`EX-101.INS`) die [ophalen](../../../../backend/aimm/koppelingen/sec.py#L48)
  mist door de eis `_htm.xml`.
- De [XBRL-lezer](../../../../backend/aimm/jaarcijfers/sec_xbrl.py#L93) verwerpt
  de hele presentatie als dezelfde ouder en post op twee posities staan.
  In beide indieningen volgt nettowinst na winst vóór belasting op posities
  8 en 14 met verschillende labels.

## Gewenst gedrag

Pas het **Strategy pattern per verslaggevingsstructuur** toe. Normalisatie
herkent per publicatie en boekjaar uit de XBRL-relaties hoe de groep
bedrijfsvoering en financiering presenteert. Geef elke ondersteunde structuur
een zelfstandige functie met dezelfde invoer en uitvoer. Begin met twee.

- **Gescheiden posten.** Brutowinst en operationele lasten staan los van
  het niet-operationele resultaat. Zonder passend groepsfeit mag AIMM de
  lasten van de brutowinst aftrekken. Controleer met winst vóór belasting
  minus netto niet-operationeel resultaat, met de tekens uit de rekenstaat.
- **Vermengde posten.** De indeling van rente bij lasten of overige baten
  laat de operationele grens onzeker. Zonder passend groepsfeit blijft
  het resultaat open met de concrete reden.

Deel één regel voor de voorrang van een passend [bedrijfsresultaat](../../../../docs/theorie/ondernemingen/doel-en-gegevens.md#benodigde-gegevens)
van de groep, ook als geen structuur herkenbaar is. Voor een rechtstreeks
gerapporteerd bedrag volstaat een passende XBRL-context met een eenduidige
plaats in de geconsolideerde resultatenrekening via presentatie of rekenrelaties.
Een uniek bedrag voor `OperatingIncomeLoss` in Companyfacts alleen onderscheidt
een segmenttotaal niet van het groepsresultaat. Een bewezen ander subtotaal
telt bij de publicatiekeuze niet als groepsopgave.
Bij strijdige groepsopgaven of onzekere betekenis blijven resultaat, marge
en ROCE met uitleg open. Zelfstandig onderbouwde maten blijven beschikbaar.
**Gerapporteerd, afgeleid en onbekend zijn uitkomsten.**

Gebruik voor de marge de bestaande bronverwijzingen per bedrag. Minstens één
publicatie moet de actuele omzet en het actuele groepsresultaat samen onderbouwen
voor dezelfde periode, valuta en verslaggevingsgrondslag. Ontbreekt die bevestiging,
behoud dan beide zelfstandig onderbouwde bedragen en laat de marge met uitleg open.

Behoud rol, volgorde en `preferredLabel` per presentatierelatie volgens
[XBRL 2.1 §5.2.4](https://www.xbrl.org/Specification/XBRL-2.1/REC-2003-12-31%2Bcorrected-errata-2013-02-20.html).
Een herhaling buiten de uitsplitsing mag deze niet blokkeren. Tel elk feit
hoogstens eenmaal. Leid alleen af als presentatie en rekenrelaties beide
berekeningen bevestigen binnen dezelfde publicatie, groep, periode, dimensies,
valuta en bronprecisie.

## Onafhankelijke modules

Ophalen levert ook de door de SEC geïdentificeerde losse instantie uit dezelfde
indiening. Alleen normalisatie kiest de strategie en onderbouwt het bedrag.
Opslag bewaart cijfers en onderbouwing via de [bestaande interfaces](../../../../CLAUDE.md#architectuur).
Analyse gebruikt de herlezen cijfers. Rapportage toont de opgeslagen uitkomst.
Balansselectie, aannames en projecties blijven buiten deze wijziging.

## Acceptatie

**Verplichte architectuurproef.** Wijs de selectie en beide functies aan.
Elke structuur moet te wijzigen zijn zonder de andere functie of de
volgende modules aan te passen. Toon bij GPC en Shell 2025, beide
zonder rechtstreeks groepsresultaat, welke XBRL-relaties respectievelijk
de gescheiden en de vermengde structuur selecteren. GPC 2016 kiest ondanks
de segmenttag dezelfde strategie als GPC 2025. De proef faalt bij selectie
op onderneming, alleen op taxonomie of tagaanwezigheid, of als één gedeelde
afleidingsfunctie alsnog beide structuren afhandelt.

Controleer de volgende uitkomsten in miljoenen USD voor de genoemde vaste
indieningen en boekjaren, ongeacht het actuele tienjaarsvenster.

- [GPC 2016](https://www.sec.gov/Archives/edgar/data/40987/000004098719000015/gpc-12312018x10k.htm), indiening 25-02-2019.
  Afgeleid 4.599,607 − 3.550,973 = 1.074,340 − 25,706 = **1.048,634**. Marge **6,84%**.
- [GPC 2017](https://www.sec.gov/Archives/edgar/data/40987/000004098720000010/gpc-12312019x10k.htm), indiening 21-02-2020.
  Afgeleid 4.906,398 − 3.907,856 = 1.009,268 − 10,726 = **998,542**. Marge **6,12%**.
- Gebruik de indieningen uit de [proef voor 2025](../../../features/.archive/bedrijfsresultaat-xbrl/spec.md#acceptatietest-eigenaar).
  GPC blijft op 960,651, marge 3,95%, ROCE 8,83% en omloop 223,29.
  Bij Shell blijven resultaat, marge en ROCE met uitleg open en de omloop 91,95.

Controleer ook de voorrang van het rechtstreeks gerapporteerde groepsresultaat.
Als hetzelfde begrip in een toelichting terugkomt, blijft het passende groepsfeit
**gerapporteerd**, ook zonder rekenstaat als de presentatie uitsluitsel geeft.
Bij een onopgelost conflict tussen groepsopgaven blijven resultaat, marge en
ROCE met uitleg open, ook als een afleiding sluit.

- Controleer GPC 2016 ook na gedeeltelijk ophalen met alleen het Companyfacts-bedrag
  1.229,336 en zonder bewijs van de betekenis of een onderbouwde afleiding.
  Resultaat, marge en ROCE blijven met uitleg open. Behoud omzet en omloop
  voor zover zelfstandig onderbouwd.
- Bevestigt één publicatie groepsresultaat 12 en omzet 150 en meldt een latere
  alleen bewezen segmentwinst, dan blijven 12 en de marge van 8% staan.
  Herziet die latere publicatie ook de omzet naar 180, dan blijven 12 en 180
  zichtbaar en blijft de marge open met uitleg dat geen publicatie beide
  bedragen samen bevestigt. Laat na de omzetcorrectie een derde publicatie
  zonder omzet het groepsresultaat van 12 met passend XBRL-bewijs en beide
  balansstanden opnieuw bevestigen. Het aangewend kapitaal bedraagt bij
  opening 140 − 50 = 90 en bij sluiting 170 − 60 = 110. Daarmee is de ROCE
  12 / 100 × 100 = **12%** en blijft de marge open.

Controleer na **Opnieuw ophalen → 10 jaar → Bekijk bedragen** en na heropenen
voor GPC en Shell dezelfde beschikbare boekjaren, bedragen en marges. Controleer
per boekjaar de publicatie en bronposten per bedrag, de status en de uitleg
bij open uitkomsten.

## Reparatie

De keuze op tagaanwezigheid liet segmentwinst voorgaan. Ophalen miste de losse
instantie en de lezer verloor zowel herhaalde presentatieregels als rollen zonder
rekenstaat. De marge kon bovendien twee afzonderlijk herziene bedragen combineren.

- `Sec.bijlagen` herkent ook een unieke XML-link in de EX-101.INS-rij van dezelfde
  indiening. De XBRL-lezers bewaren per rol de presentatie met positie en
  `preferredLabel` naast de rekenrelaties.
- In `jaarcijfers/ondernemingen.py` toetst `_bedrijfsresultaat` per periode eerst
  de plaats van het groepsfeit. Een conflict blokkeert afleiding. Een afzonderlijk
  segmenttotaal vervangt geen groepsopgave. De selectie roept twee zelfstandige
  functies aan met posten, feiten en bijbehorende staten.
  - Bij GPC verbindt de rekenstaat winst vóór belasting met brutowinst,
    operationele lasten en netto overige baten. `_gescheiden` controleert de
    gewichten (+1, −1, +1), presentatievolgorde en gelijktijdige aansluiting
    binnen de bronprecisie. De segmenttag in 2016 verandert deze route niet.
  - Bij Shell valt `InterestExpense` onder `OperatingExpense` en is
    `InterestAndOtherIncome` één post. `_vermengd` licht beide onzekerheden toe.
- De verhoogde versie van de publicatiekeuze laat oudere reeksen opnieuw
  normaliseren. De margecontrole in `verdienkracht/ondernemingen.py` gebruikt
  de doorsnede van de bestaande bronnen per bedrag. Balansselectie en opslag
  bleven ongewijzigd.

**Lokale proef.** Ik gebruikte de SEC Companyconcept-bedragen uit de drie
GPC-indieningen en de eerste 209 feiten uit Shells Nederlandse ESEF-JSON voor
2025. De SEC-archiefindexen van 2019 en 2020 gaven HTTP 403 via web-fetch.
Het Shell-bestand werd afgekapt op 1 MB. Ik bootste de index, instanties en
relaties voor GPC en het relatiepakket voor Shell na. Ik controleerde beide
nettowinstposities (8 en 14) met verschillende labels en las de genormaliseerde
cijfers via JSON terug voor analyse.

| Boekjaar en bron | Bedrijfsresultaat in miljoen USD | Marge | ROCE | Omloop |
|---|---:|---:|---:|---:|
| GPC 2016 · 0000040987-19-000015 | afgeleid 1.048,634 | 6,84% | — | — |
| GPC 2017 · 0000040987-20-000010 | afgeleid 998,542 | 6,12% | — | — |
| GPC 2025 · 0000040987-26-000003 | afgeleid 960,651 | 3,95% | 8,83% | 223,29 |
| Shell 2025 · ESEF NL | onbekend wegens rente-indeling | open | open | 91,95 |

De beperkte selectie miste een complete balans voor eind 2016. Zonder bijlagen
bleef de omzet beschikbaar en bleef het resultaat open, ook bij 1.229,336
segmentwinst. Een rechtstreekse opgave van 12 bleef gerapporteerd met alleen
presentatie en een herhaling in de toelichting, en ook met alleen rekenrelaties.
Bij strijdige opgaven van 12 en 15 bleef een sluitende afleiding buiten gebruik.

Alle zeven functies in `tests/test_verdienkracht.py` slaagden bij directe uitvoering
met Python 3.15. De aangepaste proef behield 12 en 8% na een segmentopgave.
Na omzetcorrectie naar 180 bleven beide bedragen zichtbaar en de marge open,
ook na afzonderlijke bevestiging van winst en balansen met ROCE 12%.

De volledige oorspronkelijke linkbases, de tienjaarsreeksen in de browser en
heropening vanuit de database zijn in deze proef niet gecontroleerd.

### Afbakening van de groepsrekening en de uitsplitsing

Ik reproduceerde drie fouten. Omzet en nettowinst in een IFRS-toelichting
gaven een bedrijfsresultaat van 12 ten onrechte de status gerapporteerd.
Een rentepost in een segmenttoelichting en een herhaalde kostenpost na
winst vóór belasting blokkeerden elk afzonderlijk een sluitende afleiding van 40.

In `ondernemingen.py` begrenst `_groepsstaat` nu zowel de directe opgave
als de strategiekeuze. Voor de resultatenrekening zoekt de functie bewijs
in de rolnaam, de IFRS-presentatiekop of de rekenrelaties van nettowinst
via winst vóór belasting naar de operationele posten. `_bedrijfsresultaat`
bepaalt per groepsstaat eenmaal waar rente is opgenomen. `_vermengd` gebruikt
die uitkomst voor de uitleg. `_indeling` stopt bij winst vóór belasting.
Versie 26 van de publicatiekeuze maakt eerder opgeslagen reeksen opnieuw
te normaliseren.

Ik voerde de acht proeven in `tests/test_verdienkracht.py` rechtstreeks uit
met Python 3.15. Ze slaagden alle acht. Met alleen `NotesOnBusinessCombinations`
bleef het resultaat open. Dezelfde posten in de groepspresentatie bevestigden
12 als gerapporteerd. De afleiding bleef 40 met `InterestAndOtherIncome` in
de segmenttoelichting en met de herhaalde kostenpost na winst vóór belasting.
Bij herhaling binnen de uitsplitsing bleef het resultaat open.

Met de eerder lokaal bewaarde bronbedragen en nagebootste relaties controleerde
ik opnieuw de afgeleide bedragen en marges van GPC voor 2016, 2017 en 2025.
Ze kwamen overeen met de tabel hierboven. Bij Shell 2025 herkende de selectie
een numerieke ESEF-rol via de presentatiekop en afzonderlijk via de rekenstaat.
De rekenstaat gaf beide redenen voor de open uitkomst. Deze proef betrof
normalisatie en gebruikte geen volledige originele linkbases of browser.

### Volledige rolnaam en unieke posten per subtotaal

Ik reproduceerde dat `SummaryOfProFormaIncomeStatements` en
`ConsolidatedStatementsOfIncomeProForma` elk voldoende waren om 12 als
groepsresultaat te gebruiken. De herkenning zocht een deel van de titel.
`_groepsstaat` toetst nu de volledige naam van de staat. Alleen bij een
numerieke rol kan de IFRS-kop of de rekenstructuur de ontbrekende titel
onderbouwen. Onbekende beschrijvende titels blijven buiten de selectie.

Ik reproduceerde ook dat een extra vermelding van dezelfde kostenpost vóór
brutowinst de afleiding van 40 blokkeerde. `_indeling` controleert nu per
subtotaal waar de bijbehorende posten precies eenmaal moeten voorkomen.
Vóór brutowinst telt alleen de onderbouwing van brutowinst. Versie 27 van
de publicatiekeuze laat oudere reeksen opnieuw normaliseren.

Alle acht functies in `tests/test_verdienkracht.py` slaagden bij directe
uitvoering met Python 3.15. Beide pro-formarollen lieten het resultaat open.
Een groepspresentatie zonder rekenstaat bevestigde 12. De afleiding bleef
40 bij een herhaling vóór brutowinst of na winst vóór belasting. Een ontbrekende
of dubbele kostenpost binnen de uitsplitsing en een dubbele omzetpost in de
onderbouwing van brutowinst hielden het resultaat open.

Met de lokaal bewaarde bedragen en nagebootste relaties controleerde ik de
drie GPC-bedragen en bijbehorende marges uit de tabel opnieuw. Bij Shell 2025
bleef het resultaat open met uitleg over rente bij een numerieke ESEF-rol.
Deze proef gebruikte geen volledige originele linkbases of browser.

### Rolnummer naast de titel van de groepsrekening

Met dezelfde IFRS-presentatie en sluitende rekenstaat gaf
`ConsolidatedStatementOfProfitOrLoss` een gerapporteerd resultaat van 12.
Bij `210000-ConsolidatedStatementOfProfitOrLoss` bleef het resultaat open.
De titelcontrole behandelde het rolnummer als deel van de titel.

In `_groepsstaat` scheid ik voor de titelcontrole een nummer aan het begin
of einde van de naam. De volledige resterende titel moet de staat benoemen.
De onderbouwing bewaart de oorspronkelijke rol. Ik verhoogde de versie van
de publicatiekeuze naar 28 en controleerde dat versie 27 als verouderd geldt.

Alle acht functies in `tests/test_verdienkracht.py` slaagden bij directe
uitvoering met Python 3.15. De uitgebreide proef bevestigde 150 − 138 = 12
met en zonder nummer en behield de status gerapporteerd bij alleen presentatie.
In een aanvullende lokale proef met nagebootste IFRS-relaties bleef 12 ook
beschikbaar bij alleen rekenrelaties en bij een nummer achter de titel.
Genummerde samenvattingen, pro-formastaten en segmenttoelichtingen leverden
geen groepsresultaat op. Ik heb de browser en originele indieningen in deze
stap niet opnieuw gecontroleerd.

### Groepsrekening en segmenttoelichting binnen dezelfde rol

Ik reproduceerde bij `210000` en `210000-ConsolidatedStatementOfProfitOrLoss`
dat 30 als groepsresultaat doorging terwijl het bedrag alleen onder
`DisclosureOfOperatingSegmentsAbstract` stond. De selectie verzamelde alle
posten van een rol zodra ergens in die rol een groepsrekening herkenbaar was.

In `ondernemingen.py` scheidt `_groepstitel` de beoordeling van de titel van
de plaats van de post. `_groepsrelaties` volgt de presentatie en rekenrelaties
van ouder naar kind vanaf de groepskop of de bijbehorende totalen.
Een losse toelichting levert zo geen bewijs voor een groepsbedrag of
rente-indeling. Een eigen pad naar dezelfde post in de groepsrekening
blijft bruikbaar. De afleiding controleert nog steeds de volledige rekentak
vanaf winst vóór belasting. Ik verhoogde de publicatiekeuze naar versie 29.

Ik controleerde beide rollen met lokaal gemaakte ESEF-bestanden en las de
genormaliseerde cijfers via JSON terug voor analyse. Bij omzet 150 en alleen
segmentwinst 30 bleven resultaat, marge en ROCE met uitleg open. De omloop
bleef 150. Na een eerdere groepsopgave van 12 bleven 12, 8% marge en 12% ROCE
staan toen de volgende publicatie alleen de segmentwinst als resultaat gaf.

Ook een geneste segmentkop en een losse rekentak bevestigden geen groepswinst.
Een groepspresentatie of een rekenpad via winst vóór belasting volstond wel.
Een rentepost in de segmenttak van dezelfde rol liet de afleiding van 40
intact. Alle acht functies in `tests/test_verdienkracht.py` slaagden bij
directe uitvoering met Python 3.15. De originele indieningen en de browser
heb ik in deze stap niet opnieuw gecontroleerd.

### Zelfstandige rekentotalen in één groepsrekening

Ik reproduceerde dat 150 − 138 = 12 zonder presentatie verdween zodra de
rekenstaat ook financieringskosten van 3 + 2 = 5 uitsplitste. De selectie
eiste dat het bedrijfsresultaat het enige zelfstandige totaal was.

In `_groepsrelaties` beoordeel ik een zelfstandig gerapporteerd bedrijfsresultaat
in een herkenbare groepsrekening onafhankelijk van de andere totalen.
De controle op segmentwinst en de aansluiting binnen de bronprecisie blijven
gelden. Ik verhoogde de publicatiekeuze naar 30 en controleerde dat versie 29
als verouderd geldt.

Beide volgordes van de rekentotalen gaven 12. Met een lokaal gemaakt
ESEF-pakket zonder presentatie en via JSON herlezen cijfers kreeg ik 8% marge,
12% ROCE en een omloop van 150. Bij een segmentrol bleven resultaat, marge
en ROCE open. Dat gold ook voor een opgave van 13 bij twee decimalen
bronprecisie. Bij afronding van alle drie bedragen op hele eenheden viel
het verschil van 1 binnen de gezamenlijke afrondingsmarge. De omloop bleef
steeds 150.

Alle acht functies in `tests/test_verdienkracht.py` slaagden bij directe
uitvoering met Python 3.15. De originele indieningen en de browser heb ik
in deze stap niet opnieuw gecontroleerd.

### Groepsberekening met een herhaling in de segmenttoelichting

Ik reproduceerde dat 150 − 138 = 12 de status gerapporteerd verloor zodra
dezelfde rol het begrip ook onder de segmentkop toonde. De segmentvermelding
blokkeerde de zelfstandige berekening voor de hele rol.

In `_groepsrelaties` heb ik die blokkade verwijderd. Bij een herkenbare
groepstitel of groepskop telt de eigen uitsplitsing van het bedrijfsresultaat
mee. De segmentvermelding blijft afzonderlijk herkenbaar. Ik verhoogde de
publicatiekeuze naar 31 en controleerde dat versie 30 als verouderd geldt.

Met nagebootste IFRS-relaties en via JSON herlezen jaarcijfers bleef 12
gerapporteerd, met 8% marge en 12% ROCE. Bij alleen de segmentvermelding
en bij een strijdig bedrag van 15 bleven resultaat, marge en ROCE met uitleg
open. De omloop bleef steeds 150. Alle acht functies in
`tests/test_verdienkracht.py` slaagden bij directe uitvoering met Python 3.15.
De originele indieningen en de browser heb ik deze stap niet opnieuw gecontroleerd.

### Onderscheid tussen een groepsberekening en een som van segmentwinsten

Ik reproduceerde bij `210000` en `210000-ConsolidatedStatementOfProfitOrLoss`
dat de som van twee segmentwinsten van 20 en 10 als groepsresultaat doorging.
De selectie vertrouwde bij een zelfstandig rekentotaal op de tag en de rol.

In `_groepsrelaties` telt een los rekentotaal nu zelfstandig als bewijs als
omzet of brutowinst met gewicht +1 meetelt en de berekening een post aftrekt.
De bestaande controle op aansluiting van de bedragen blijft gelden. Een
rechtstreekse plaats in de groepspresentatie of onder een groepswinsttotaal
blijft bruikbaar. Ik verhoogde de publicatiekeuze naar 32.

Met nagebootste IFRS-relaties en via JSON herlezen jaarcijfers bleven bij
20 + 10 het groepsresultaat, de marge en ROCE met uitleg open. De omloop
bleef 150. De berekening 150 − 138 bevestigde 12 als gerapporteerd. Ook na
een latere segmentopgave van 30 bleven 12, 8% marge en 12% ROCE staan.
Alle acht functies in `tests/test_verdienkracht.py` slaagden bij directe
uitvoering met Python 3.15. De originele indieningen en de browser heb ik
deze stap niet opnieuw gecontroleerd.

### Herkomst van de aftrekpost

Ik reproduceerde bij beide rolvarianten dat 150 omzet min 120 segmentkosten
als groepsresultaat van 30 doorging. De rekenrelatie gaf het teken van de
aftrekpost, maar de selectie controleerde niet waar die post thuishoorde.

In `_groepsrelaties` controleer ik nu alle onderdelen van een los rekentotaal.
Posten uit de groepspresentatie tellen mee. Standaardposten voor omzet,
brutowinst en operationele lasten kunnen ook zonder presentatie meetellen,
tenzij ze uitsluitend in de toelichting staan. Ik verhoogde de publicatiekeuze
naar 33 en controleerde dat versie 32 als verouderd geldt.

Bij nagebootste IFRS-relaties bleef 150 − 120 open, ook met een neutrale
postnaam en met een standaardlast die alleen in de segmenttak stond.
Na herlezen via JSON bleven marge en ROCE met uitleg open en de omloop 150.
Bij een eerdere groepsopgave van 150 − 138 bleven 12, 8% marge en 12% ROCE
behouden na de segmentopgave. Alle acht functies in `tests/test_verdienkracht.py`
slaagden bij directe uitvoering met Python 3.15. De originele indieningen en
de browser heb ik deze stap niet opnieuw gecontroleerd.

### Herkomst van winsttotalen en uitgesplitste lasten

Ik reproduceerde twee fouten in `_groepsrelaties`. Bij beide IFRS-rollen
bevestigde 30 − 5 = 25 onterecht een groepsresultaat van 30 doordat de
selectie de plaats van winst vóór belasting oversloeg. Zonder presentatie
viel de US-GAAP-opgave van 12 juist weg doordat de vaste lijst met lasten
geen kostprijs en verkoop- en beheerskosten bevatte.

Ik sluit rekentakken van winsttotalen die uitsluitend in de toelichting
staan uit voordat de selectie de onderliggende posten volgt. Bij een los
bedrijfsresultaat kunnen standaardposten uit de rekenstaat nu ook afzonderlijk
de lasten onderbouwen. De controle op posten die alleen in de toelichting
staan blijft gelden. Ik verhoogde de publicatiekeuze naar 34 en controleerde
dat versie 33 als verouderd geldt.

Met nagebootste XBRL-relaties en via JSON herlezen jaarcijfers bleven bij
`210000` en `210000-ConsolidatedStatementOfProfitOrLoss` resultaat, marge
en ROCE open met uitleg over segmentwinst. Dat bleef zo bij een extra
rekenrelatie van nettowinst naar de segmentwinst vóór belasting. De omloop
bleef 150. De zelfstandige groepsberekening 150 − 138 bleef bruikbaar.

Zonder presentatie gaf 150 − 100 − 38 een gerapporteerd resultaat van 12,
8% marge en 12% ROCE. Bij een strijdige opgave van 15 bleven deze uitkomsten
open en bleef de omloop 150. Alle negen functies in `tests/test_verdienkracht.py`
slaagden bij directe uitvoering met Python 3.15. De originele indieningen en
de browser heb ik in deze stap niet opnieuw gecontroleerd.

### Afronding op de bewaarde werkbranch · 18 december 2026

Een los totaal dat alleen in de toelichting staat, vereist zelfstandig bewijs
uit de groepsrekening. De controle volgt ook onderliggende lasten. De proef
met 150 omzet, 115 lasten en 5 rente laat het segmentresultaat van 30 buiten
de groep, ook als rente in 120 lasten zit. Beide geldige groepsberekeningen
van 12 blijven staan. Bij een onbekende roltitel kan de standaardkop van de
resultatenrekening de XBRL-structuur aanwijzen.

Met de oorspronkelijke SEC- en ESEF-bestanden bevestigde de geïsoleerde
proef de bedragen en marges uit de tabel hierboven. Zonder de bijlagen van
de indiening uit 2019 blijft het GPC-resultaat voor 2016 open. Bij Shell
bevestigen beide publicaties voor 2025 de vermengde rente. De omloop is 91,95.

Na opnieuw ophalen en heropenen bleven alle tabelrijen in de browser gelijk
voor GPC (2016–2025) en Shell (2019–2025). Na de correctie voor rente in
onderliggende lasten leverde herberekening uit dezelfde bronbestanden voor
alle 17 boekjaren exact de opgeslagen jaaruitkomsten op.
