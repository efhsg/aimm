# Verdienkracht van banken bij verschillende opbouwen van de resultatenrekening

## Symptoom

Bij Nordea en Santander ontbreken alle kostenratio’s over 2021–2025. De belegger kan
de ontwikkeling van de bedrijfskosten per 100 aan inkomsten niet volgen. Ook de
ontleding van het rendement die inkomsten gebruikt valt weg. De [proef van 03c](../../../features/.archive/03c-afgeleide-bankcijfers/implementation/report.md)
gaf voor 2025 nog 46,03% en 42,12%.

Bronproef op 23 december 2026 op main (32164dd). Via Opslag de opgeslagen leveringen
van NL0011540547, NL0011821202, FI4000297767 en ES0113900J37 genormaliseerd en
geanalyseerd. De kostenratio staat vast voor 9 van 20 bankjaren, het rendement vóór
belasting op gemiddeld eigen vermogen voor 17. ABN AMRO heeft vijf kostenratio’s,
ING vier (2022 open). Deze aantallen beschrijven de proef, geen dekkingsnorm.

## Oorzaak

[09d](../../../features/.archive/09d-naamregels/implementation/report.md) schrapte terecht
de beslissingen op basis van namen van eigen begrippen. De resterende
[bankregels](../../../../backend/aimm/normalisatie/banken.py) verlangen soms ook voor
posten buiten een totaal een specifieke verankering. Bij de brutobatenroute blokkeert
onzekerheid over de baten ook de afzonderlijke toets van de kosten.

- **Nordea 2025**, ESEF FI/0. Het gerapporteerde totaal van 11.743 miljoen EUR
  (`RevenueAndOperatingIncome`) omvat de nettorente. Daar gaat 5.405
  (`OperatingExpense`) af. Van 6.338 naar 6.316 vóór belasting volgen nog
  −1 op financiële activa en −21 aan kredietverliezen. De eerste post heeft in de
  optelling gewicht +1 en is verankerd aan een waarderesultaat. De huidige toets
  verlangt daar een kredietverliesanker. De [jaarresultaten](https://www.nordea.com/en/press/2026-01-29/fourth-quarter-and-full-year-results-2025)
  bevestigen 5.405 / 11.743.
- **Santander 2025**, ESEF ES/0 en GB/0. Onder de winst vóór belasting staan
  `GrossProfit` 58.670, `AdministrativeExpense` 21.533 en
  `DepreciationAndAmortisationExpense` 3.178 miljoen EUR. De beheerskosten omvatten
  13.633 personeel en 7.900 overige beheerskosten. Twee andere resultaatposten
  hebben alleen een breed winstanker. Dat bewijst geen verkoopresultaat.
  De [groepsrekening](https://www.santander.com/content/dam/santander-com/en/documentos/informacion-sobre-resultados-semestrales-y-anuales-suministrada-a-la-sec/2026/sec-2025-annual-20-f-2025-en.pdf#page=633)
  geeft 24.711 / 58.670 op gerapporteerde basis. De aangepaste ratio van de bank
  heeft een andere grondslag.

## Gewenst gedrag

Herstel de generieke normalisatie van inkomsten en bedrijfskosten voor banken
volgens [de economische definities](../../../../docs/theorie/banken/doel-en-gegevens.md).
Onderzoek per presentatiewijze wat de rechtstreeks gerapporteerde standaardtotalen,
de samenstelling en de plaats in de rekenrelaties van dezelfde publicatie bewijzen.
Beoordeel inkomsten en kosten afzonderlijk. Een onbekende post buiten een totaal
hoeft alleen te blokkeren wat daardoor werkelijk onzeker wordt. Bewaak ook de
omgekeerde fout, zoals een onvolledige batenpost of kredietverliezen in kosten.
Een sluitende som op zichzelf volstaat niet.

Behoud bron, periode, valuta, herzieningen en de bestaande publicatiekeuze.
Gebruik geen namen van extensies, tekstbedragen of uitzonderingen per bank.
Behoud betrouwbaar resultaat vóór belasting, rendement en Prijs. Laat opgeslagen
leveringen zonder nieuwe opvraag profiteren. Aandelenklassen, boekwaarde en nieuwe
maatstaven vallen buiten deze reparatie.

## Acceptatie

1. Open Verdienkracht voor Nordea en Santander over vijf jaar. Controleer in
   Bekijk bedragen de bron en de optelling van 2025. Verwacht bij bewezen
   grondslag 46,03% en 42,12%. Blijft een bedrag open, toon in de Loop aan welke
   economische onzekerheid het oordeel nog verhindert. Behoud zelfstandig bewezen
   bedragen. De referentiecijfers zijn geen bewijs voor een softwarebeslissing.
2. Vergelijk op dezelfde opgeslagen invoer 2021–2025 voor alle vier banken en meld
   de gewonnen, behouden en open uitkomsten. Let bij Nordea 2022 en Santander
   2023 en 2024 op herzieningen. Santander rapporteert voor 2024 oorspronkelijk
   26.034 / 61.876 en in het verslag van 2025 25.149 / 58.380. Meng die niet.
3. ABN AMRO en ING behouden voor 2025 respectievelijk 64,36% en 54,63%.
   Controleer bij de andere beschikbare bankpublicaties, ook Amerikaanse, dat de
   bestaande vergelijkingen standhouden. Gebruik een tegenproef als die een
   aannemelijke fout in het beleggersoordeel blootlegt. Stop als verdere
   uitzonderingen dat oordeel niet wezenlijk verbeteren.

## Reparatie

### Oorzaak

Twee beslissingen in [banken.py](../../../../backend/aimm/normalisatie/banken.py) blokkeerden meer dan
onzeker was. Een post naast het batentotaal mocht alleen een kredietverlies (Nordea) of een
verkoopresultaat (Santander) zijn. De kosten van Santander golden bovendien pas als de baten
volledig bewezen waren, terwijl beheerskosten en afschrijvingen hun eigen bewijs hebben.

### Herstel

- **Eén toets voor posten naast de baten** (`_buiten_baten`), voor beide presentatiewijzen.
  Een eigen post laat het totaal volledig als dat totaal zelf de restpost overige baten bevat en
  de publicatie de post uitsluitend onder een waarderesultaat, een verkoopresultaat of de winst
  verankert. Een anker aan bijvoorbeeld handels- of provisiebaten, een standaardbatenpost
  of een ontbrekende restpost houdt de inkomsten open. Kredietposten en badwill zijn geen baten.
- **Zelfstandige kostentoets.** Beheerskosten en afschrijvingen volgen uit hun eigen opbouw, een
  aparte kredietlast en de verankering van de overige lasten. Een kostenpost elders in de staat of een
  gesaldeerde post naast de baten houdt de kosten open.
- De koppeltabel kreeg voor banken `waarderesultaten` en `overige_baten`, alleen standaardbegrippen.
  `PUBLICATIEKEUZE` is 104, zodat opgeslagen leveringen zonder opvraag opnieuw worden berekend.
  De [economische definitie](../../../../docs/theorie/banken/doel-en-gegevens.md) noemt de regel.

### Waarom de totalen van 2025 volstaan

- **Nordea.** `RevenueAndOperatingIncome` telt nettorente, provisies, verzekering, waarderesultaten,
  deelnemingen en `OtherIncome` op. De post van −1 staat na de kosten, naast de kredietlast, en is
  verankerd aan een waarderesultaat.
- **Santander.** `GrossProfit` bevat nettorente, provisies, handelsresultaat, dividend, deelnemingen en
  overige bedrijfsbaten en -lasten. De publicatie verankert meerdere posten daarbinnen aan
  `GrossProfit`, maar de twee posten eronder (0 en 226) alleen aan de winst.

### Uitkomst op dezelfde opgeslagen invoer

Selectie `proef-09k`, startversie b4e0c90 tegenover de werkmap, kostenratio in %.

| Bank | 2021 | 2022 | 2023 | 2024 | 2025 | |
|---|---:|---:|---:|---:|---:|---|
| ABN AMRO | 76,42 | 69,19 | 60,72 | 61,70 | 64,36 | behouden |
| ING | 60,53 | open | 51,22 | 53,60 | 54,63 | behouden |
| Nordea | open | open | 44,61 | 44,11 | 46,03 | drie gewonnen |
| Santander | 46,15 | 45,86 | 45,40 | 43,08 | 42,12 | vijf gewonnen |

- Van 9 naar 17 van de 20 bankjaren. Geen bedrag, ratio of rendement ging verloren of veranderde.
  De uitkomsten van ABN AMRO, ING en Bank of America (2016–2025) zijn volledig gelijk.
- Santander 2024 gebruikt teller en noemer uit het verslag van 2025 (25.149 / 58.380). Bij 2023 meldt
  de analyse de herziening van 44,28% naar 45,40%.
- De ontleding van het rendement is terug voor Nordea 2024–2025 en Santander 2021–2025. Bij
  Nordea 2023 staat alleen de marge vast; het rendement was en blijft daar open.
- De herkomst van Nordea 2025 bevat beide bedragen met begrip, periode en een link naar het bronfeit.

### Wat open blijft

- **Nordea 2021.** De verslagen over 2021 en 2022 koppelen in de rekenrelaties alleen
  `RevenueAndOperatingIncome` − `OperatingExpense`. Of de nettorente in de inkomsten zit en de
  kredietlast buiten de kosten blijft, staat daar niet. De volgorde in de presentatie en een
  sluitende som bewijzen dat niet. Het resultaat vóór belasting (4.936) en het rendement (14,68%) blijven staan.
- **Nordea 2022.** Het verslag over 2023 onderbouwt nu 4.834 / 9.721. Het verslag over 2022 meldt
  een ander resultaat (4.768 tegenover 4.762) en mist dezelfde opbouw als 2021. Het verslag over 2023 heeft in het
  register geen publicatiedatum, zodat niet vaststaat welk verslag het laatste is.

### Controle en grens

De twee bestaande tests van de banktotalen dekken nu ook een waarderesultaat, een handelsbaat, een ontbrekende
restpost, een breed winstanker en een gesaldeerde post naast de baten. `scripts/check.sh` slaagt
(262 tests en typecontrole) en `scripts/architectuur.sh` meldt geen schendingen. De schermen zijn
in deze stap niet in de browser geopend.

Een breed winstanker bewijst niet wat een post wél is. Verankert een bank een gewone bate alleen aan de
winst, terwijl haar totaal al een restpost heeft, dan herkent de software dat niet. Bij Santander 2025
zou meetellen van beide posten de ratio van 42,12% naar 41,96% brengen.

### Vervolg R1-F1: bedrijfskosten die al in de baten zijn afgetrokken

**Wat er misging.** Een last met een anker aan `OperatingExpense` binnen `GrossProfit` hield de kosten open,
maar liet de inkomsten staan. De belegger zag dan een winstmarge op te lage inkomsten.

**Oorzaak.** Of een post bedrijfskosten zijn, werd op twee plaatsen beslist. De kosten volgden de
verankering, de baten alleen vier standaardnamen en alleen bij `GrossProfit`. Bij `Revenue` en
`RevenueAndOperatingIncome` ontbrak de toets. Daar bleven beide bedragen staan, met ook een onjuiste kostenratio.

**Herstel.** `_baten_met_kosten` beslist dit nu eenmaal voor elk batentotaal, op elke diepte, via het standaardbegrip
of de verankering. Trekken de baten al bedrijfskosten af, dan zijn inkomsten en kosten allebei onvolledig en
blijven ze open. De toets op vier namen vervalt. De koppeltabel herkent nu ook
`GeneralAndAdministrativeExpense` als bedrijfskosten.

**Bewijs.** Op de rekenrelaties van de verslagen over 2025 van alle vier banken is één last (−1) in het batentotaal gezet.

| Anker van de toegevoegde last | Vóór dit herstel | Erna |
|---|---|---|
| `OperatingExpense`, personeel of afschrijving | Santander: alleen kosten open. Andere drie: niets open | Inkomsten en kosten open bij alle vier |
| `GeneralAndAdministrativeExpense` | Niets open | Inkomsten en kosten open bij alle vier |
| `OtherOperatingIncomeExpense` of geen toevoeging | Beide bedragen staan | Beide bedragen staan |

De ongewijzigde leveringen van de vier banken en Bank of America geven precies dezelfde jaarcijfers en analyse
als vóór dit vervolg. De tabel met kostenratio's hierboven geldt dus nog. De twee bestaande tests dekken de fout nu
voor `GrossProfit` en `RevenueAndOperatingIncome`. `scripts/check.sh` slaagt (262 tests en typecontrole) en
`scripts/architectuur.sh` meldt geen schendingen.

**Grens.** Een last die de publicatie alleen als saldo van overige bedrijfsbaten en -lasten verankert, zoals
2.070 bij Santander 2025, blijft deel van de gerapporteerde baten. Het anker wijst daar geen kostensoort aan.

<!-- promptmanager-loop-run-trace run=730 -->
### Runspoor AIMM #135

Dit runspoor vat het opgeslagen bewijs van AIMM #135 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #135
- Keten: `Bugfix`
- Branch: `delivery/run-730-bankresultaten-esef` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `4bdd13a41a5e`, spec `91c17154deb9`

#### Release

- Releasecommit: `8bab0fc73df3`
- Mergecommit: `bd7b52b6df54`
- Gedeployde commit: `bd7b52b6df54`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `4bdd13a41a5e`, spec `91c17154deb9`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `4bdd13a41a5e`, spec `91c17154deb9`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `4bdd13a41a5e`, spec `91c17154deb9`
- Eerdere controlerondes: 1

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `fb1f2fcfc353`, spec `91c17154deb9`, bevindingen: 2
  - hoog: Een aan OperatingExpense verankerde bedrijfslast binnen GrossProfit blokkeert wel de kosten maar laat de inkomsten ten onrechte vaststaan, waardoor de belegger een te hoge winstmarge krijgt op basis van inkomsten waar al bedrijfskosten van zijn afgetrokken.
  - middel: De kostentoets verwerpt iedere uitgesplitste positieve post naast de brutobaten, waardoor een DividendIncome met twee uitsluitend positief meegetelde dividendcomponenten de zelfstandig bewezen bedrijfskosten laat verdwijnen terwijl dezelfde dividendpost zonder uitsplitsing die kosten intact laat.
  - Tegelijk met de controles (item #12596): controles green in 64 s, review in 100 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `4bdd13a41a5e`, spec `91c17154deb9`, bevindingen: 1
  - laag: Bij Santander 2025 doorlopen '\_passend' en '\_afleiding' voor dezelfde rekenstaat tweemaal de volledige toets '\_baten\_met\_kosten', terwijl één gezamenlijke toets vóór beide beslissingen dezelfde bescherming en beleggersuitkomst geeft.
  - Tegelijk met de controles (item #12603): controles green in 61 s, review in 110 s

#### Acceptatieproeven

- Versie `8bab0fc73df3`: AKKOORD

#### Eigenaarsbesluiten

- 2026-12-23 14:40:27: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
