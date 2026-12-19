# Stap 09e — Herkomst per bedrag

**Status:** draft

**Voorwaarde.** [09d](../.archive/09d-naamregels/spec.md) staat op `main`. Elk bedrag loopt via een
standaardbegrip, de verankering of de rekenrelaties, en blijft anders open met de reden.

## Resultaat

**Kan de belegger bij elk bedrag in Verdienkracht zien waar het vandaan komt, en het feit in het
jaarverslag openen?**

In Verdienkracht klapt elk bedrag in *Bekijk bedragen* uit tot zijn herkomst. Dat geldt voor
reguliere ondernemingen, banken en verzekeraars, voor elk boekjaar en voor elke maat. De herkomst
toont van boven naar beneden:

1. **Het AIMM-begrip** met zijn betekenis en eenheid, zoals de analyse ze nu al meegeeft.
2. **Hoe AIMM het bedrag vaststelt.** Bij een rechtstreeks gerapporteerd bedrag is dat de tabelregel:
   koppeltabel, modelgroep en AIMM-begrip, bijvoorbeeld `ifrs.json · ondernemingen.omzet`. Bij een
   afgeleid bedrag zijn dat de strategie en de berekening met haar termen. Bij een open bedrag is
   dat de reden. Een open bedrag heeft geen feit en geen link.
3. **Elk gebruikt XBRL-feit**, ook elke term van een afleiding. Bij elk feit staan:
   - het begrip als `prefix:Begrip`;
   - de leesbare naam uit de publicatie;
   - periode, valuta en het bedrag zoals gerapporteerd;
   - de publicatie;
   - een link.
4. **De link.**
   - **ESEF:** de link opent de iXBRL-viewer van filings.xbrl.org met dat feit geselecteerd: het
     `viewer_url` uit het register plus `#f-` en het id van het feit. Zonder `viewer_url` in het
     register toont AIMM geen link en zegt waarom.
   - **SEC:** de link opent het hoofddocument van de indiening in de Inline XBRL Viewer van de SEC.
     Begrip, periode en bedrag staan ernaast, zodat de belegger het feit in het document vindt.
     Is het hoofddocument onbekend, dan wijst de link naar de indexpagina van de indiening.

**De leesbare naam** komt uit de publicatie zelf:
- **ESEF:** het standaardlabel uit het labelbestand in het rapportpakket. Is er een Nederlands label,
  dan heeft dat voorrang. Anders kiest AIMM het Engelse label, en anders het eerste label dat er is.
- **SEC:** het label uit Companyfacts.
- Zonder label toont AIMM het begrip zelf. AIMM haalt geen taxonomie op.

**Wie wat doet.** Dit volgt de modulegrenzen in CLAUDE.md:
- **Ophalen** haalt per CIK de lijst met indieningen van de SEC op (`submissions`). Daarin staat per
  dossiernummer het hoofddocument.
- **Normalisatie** legt per bedrag de herkomst vast bij de jaarcijfers: tabelregel of strategie,
  en per feit begrip, id, naam, periode, valuta, bedrag, publicatie en link. Het id is alleen bij
  ESEF bekend. De lezers halen labels, ids en documenten uit de opgeslagen bronbestanden.
- **Analyse** geeft de herkomst ongewijzigd door bij de uitkomst.
- **Rapportage** toont haar in de gedeelde tabel.

Geen bedrag, maat of open plek verandert. Alleen de versie van de normalisatie gaat omhoog, zodat
opgeslagen reeksen opnieuw worden doorgerekend.

**Vóór de bouw.** Open voor elke bronproef de ESEF-link met de hand en noteer of de viewer het
feit selecteert. Controleer voor de proefset of elk gebruikt ESEF-feit een id heeft. Een feit zonder
id krijgt een link naar de viewer zonder selectie, met de reden.

**Bouwverslag.** De bouwer legt het bewijs vast in `.ai/features/09e-herkomst/implementation/report.md`:
- Per bronproef de getoonde herkomst en de uitkomst van de link.
- De uitvoer van `scripts/vergelijk.py` voor dezelfde leveringen van startcommit en nieuwe versie.
  Die toont geen verschil in bedragen, maten of open plekken.
- Het aantal bedragen zonder label, zonder id of zonder link, per onderneming.

**Bronproeven.**

| Onderneming | Boekjaar | Bedrag | Vereiste herkomst |
|---|---|---|---|
| Shell | 2025 | Omzet **266.886** | `ifrs-full:Revenue`, `ifrs.json · ondernemingen.omzet`. De link `…/reports/ixbrlviewer.html#f-f-1` selecteert het feit met US $ 266.886 miljoen. |
| Shell | 2025 | Bedrijfsresultaat **open** | De reden over `shel:InterestAndOtherIncome`, geen feit en geen link. |
| Ahold Delhaize | 2025 | Bedrijfsresultaat **3.542** | `ifrs-full:ProfitLossFromOperatingActivities`, `ifrs.json · ondernemingen.bedrijfsresultaat`, link naar het feit. |
| Apple | 2025 | Bedrijfsresultaat **133.050** | `us-gaap:OperatingIncomeLoss` met het label uit Companyfacts. De link opent `aapl-20250927.htm` in de SEC-viewer. |
| GPC | 2025 | Bedrijfsresultaat **960,651** afgeleid | De strategie en de berekening. Elke term heeft zijn begrip, naam, bedrag en een link naar het 10-K. |
| ING | 2025 | Kostenratio **54,63%** | Kosten **12.583** en inkomsten **23.035**, elk met tabelregel en feiten met links. |
| NN Group | 2025 | Opbrengsten **11.517** | Tabelregel en feiten met links. |

**Wat niet verandert.** De bedragen, de koppeltabellen, de strategieën en de architectuurcontrole.

**Niet in deze stap.**
- Een overzicht van de koppeltabellen zelf.
- Een link naar één feit bij SEC (keuze van Erwin, 20 december 2026). De SEC-viewer heeft daarvoor
  geen stabiele link, en Companyfacts geeft geen id per feit.
- Nederlandse taxonomienamen voor IFRS-begrippen die de publicatie niet zelf benoemt.

## Bewezen oplossing

- **iXBRL-viewer van Arelle.** Een fragment `#f-<id>` selecteert het feit met dat id
  ([inspector.js](https://github.com/Arelle/ixbrl-viewer/blob/master/iXBRLViewerPlugin/viewer/src/js/inspector.js),
  `handleFactDeepLink`). filings.xbrl.org geeft per indiening `viewer_url`. De id's in de xBRL-JSON zijn de
  id's van de inline-feiten (OIM). Met de hand bewezen op 20 december 2026 voor Shell 2025, feit `f-1`.
- **edgartools** bewaart bij een gestandaardiseerde post het oorspronkelijke begrip en het id van het
  feit ([models.py](https://github.com/dgunning/edgartools/blob/main/edgar/xbrl/models.py)). AIMM volgt
  dat patroon: de herkomst hoort bij het bedrag, niet bij de weergave.
- **Fiscal.ai** koppelt een gestandaardiseerde maat aan haar gerapporteerde posten met teken en soort
  koppeling: direct, samengesteld of totaal ([API](https://docs.fiscal.ai/docs/api-reference)). AIMM
  toont hetzelfde met tabelregel, strategie en termen.
- **SEC `submissions`** geeft per dossiernummer het hoofddocument (`primaryDocument`) en of het inline
  XBRL is ([EDGAR API](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)).

## Acceptatietest eigenaar

1. **Herkomst.** Open in Verdienkracht *Bekijk bedragen* bij Shell, Apple, GPC, ING en NN Group.
   Klap de bedragen uit de tabel van de bronproeven uit. Elk toont de vereiste herkomst. Het
   AIMM-begrip, de tabelregel of strategie, en het feit met naam, periode en bedrag staan onder elkaar.
2. **ESEF-link.** Klik bij Shell op de omzet en bij Ahold Delhaize op het bedrijfsresultaat. De
   viewer opent met het feit geselecteerd. Begrip, periode en bedrag zijn gelijk aan wat AIMM toont.
3. **SEC-link.** Klik bij Apple op het bedrijfsresultaat. Het 10-K opent in de SEC-viewer. Zoek
   133.050 op en controleer dat de post klopt met het getoonde begrip.
4. **Open bedrag.** Shell 2025 toont het bedrijfsresultaat open met de reden, zonder feit en
   zonder link.
5. **Gelijke cijfers.** Het bouwverslag toont met `scripts/vergelijk.py` geen verschil in bedragen,
   maten of open plekken.
