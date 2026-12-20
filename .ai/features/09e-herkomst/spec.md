# Stap 09e — Herkomst per bedrag

**Status:** accepted

**Voorwaarde.** [09d](../.archive/09d-naamregels/spec.md) staat op `main`. Elk bedrag loopt via een
standaardbegrip, de verankering of de rekenrelaties, en blijft anders open met de reden.

## Resultaat

**Kan de belegger bij elk bedrag in Verdienkracht zien waar het vandaan komt, en het feit in het
jaarverslag openen?**

In Verdienkracht klapt elk bedrag in *Bekijk bedragen* uit tot zijn herkomst. Dat geldt voor
reguliere ondernemingen, banken en verzekeraars, voor elk boekjaar en voor elke maat. Het gaat om
elke getalcel in de tabellen onder *Bekijk bedragen* van drie kaarten: de kaart met de vraag van
het model (`rapport.tsx`), het rendement (`rendement.tsx`) en *Van winst naar kas*
(`winstkwaliteit.tsx`), inclusief de kasbronnen en balansstanden daarin. Dit omvat
posten uit de resultatenrekening, begin- en eindstanden van de balans, kasposten en uitkomsten
van de analyse. De uitklapbare herkomst vult de bestaande bronregels aan. Bronposten, opgaven
en onderbouwing blijven op één plek zichtbaar.

Bij een berekende analyse-uitkomst ziet de belegger de bestaande formule en kan hij elke invoer
uitklappen tot de gebruikte jaarcijfers. Elk open bedrag toont de reden zonder feit of link.
Per beschikbaar jaarcijfer ziet de belegger van boven naar beneden:

1. **Het AIMM-begrip** met zijn betekenis en eenheid, zoals de analyse ze nu al meegeeft.
2. **Hoe AIMM het bedrag vaststelt.** Bij een rechtstreeks gerapporteerd bedrag is dat de tabelregel:
   koppeltabel, modelgroep en AIMM-begrip, bijvoorbeeld `ifrs.json · ondernemingen.omzet`. Bij een
   afgeleid bedrag zijn dat de strategie en de berekening met haar termen. Telt een extensiebegrip
   mee via de verankering of de rekenrelaties (09d), dan is dat het bewijs: het anker
   (extensie → standaardbegrip) of de rekenrelatie (post → totaal) uit de publicatie.
3. **Elk gebruikt XBRL-feit**, ook elke term van een afleiding. Bij elk feit staan:
   - het begrip als `prefix:Begrip`;
   - de leesbare naam;
   - periode, valuta en het bedrag zoals gerapporteerd;
   - de publicatie waaruit AIMM het feit heeft genomen en de link naar diezelfde publicatie.
     Andere publicaties die het bedrag bevestigen noemt AIMM alleen.
4. **De link.**
   - **ESEF:** de link opent de iXBRL-viewer van filings.xbrl.org met dat feit geselecteerd: het
     `viewer_url` uit het register plus `#f-` en het id van het feit. Ontbreekt het id, dan opent de
     viewer zonder selectie en vermeldt AIMM waarom. Zonder `viewer_url` toont AIMM geen link en zegt waarom.
   - **SEC:** bij inline XBRL opent het hoofddocument in de Inline XBRL Viewer van de SEC.
     Anders opent het hoofddocument rechtstreeks in het EDGAR-archief.
     Begrip, periode en bedrag staan ernaast, zodat de belegger het feit in het document vindt.
     Is uit de opgeslagen levering niet af te leiden welk document het hoofddocument is, dan
     opent de indexpagina van de indiening. Dit geldt ook voor oudere boekjaren.

**De leesbare naam** komt uit de opgeslagen bronbestanden.
- **ESEF:** het standaardlabel uit het labelbestand in het rapportpakket. Is er een Nederlands label,
  dan heeft dat voorrang. Anders kiest AIMM het Engelse label, en anders het eerste label dat er is.
- **SEC:** het taxonomielabel uit Companyfacts.
- Zonder label toont AIMM het begrip zelf. AIMM haalt geen taxonomie op.

**Wie wat doet.** Dit volgt de modulegrenzen in CLAUDE.md:
- **Ophalen** bewaart bij nieuwe SEC-leveringen per indiening de beschikbare gegevens over
  het hoofddocument en de inline-status.
- **Normalisatie** legt per bedrag de herkomst vast bij de jaarcijfers: tabelregel of strategie,
  en per feit begrip, id, naam, periode, valuta, bedrag, publicatie en link. Het id is alleen bij
  ESEF beschikbaar en kan ontbreken. De lezers halen labels, ids en documenten uit de opgeslagen bronbestanden.
- **Analyse** geeft de herkomst van de jaarcijfers ongewijzigd door en koppelt haar eigen
  uitkomsten aan de gebruikte formule en invoer. Alle nieuwe gegevens over herkomst staan,
  in jaarcijfers en analyse, onder een sleutel `herkomst`.
- **Rapportage** toont haar in de gedeelde tabel.

Geen bedrag, maat of open plek verandert. Alleen de versie van de normalisatie gaat omhoog, zodat
opgeslagen reeksen opnieuw worden doorgerekend.

**Bouwverslag.** De bouwer legt het bewijs vast in `.ai/features/09e-herkomst/implementation/report.md`:
- Per bronproef de getoonde herkomst en de uitkomst van de handmatige linkcontrole.
  Noteer bij ESEF of de viewer het juiste feit selecteert.
- Vergelijk startcommit en nieuwe versie met `scripts/vergelijk.py` op dezelfde opgeslagen
  leveringen. Toon welke paden verschillen en hoeveel verschillen overblijven na uitsluiting
  van uitsluitend de verhoging van `publicatiekeuze` en nieuw toegevoegde velden `herkomst`
  met hun inhoud (afwezig → aanwezig). Er moeten nul verschillen overblijven.
- Per onderneming het aantal bedragen zonder label of zonder link en bij ESEF ook zonder id.

**Bronproeven.**

| Onderneming | Boekjaar | Bedrag | Vereiste herkomst |
|---|---|---|---|
| Shell | 2025 | Omzet **266.886** | `ifrs-full:Revenue`, `ifrs.json · ondernemingen.omzet`. De link `…/reports/ixbrlviewer.html#f-f-1` selecteert het feit met US $ 266.886 miljoen. |
| Shell | 2025 | Bedrijfsresultaat **open** | De reden over `shel:InterestAndOtherIncome`, geen feit en geen link. |
| Ahold Delhaize | 2025 | Bedrijfsresultaat **3.542** | `ifrs-full:ProfitLossFromOperatingActivities`, `ifrs.json · ondernemingen.bedrijfsresultaat`, link naar het feit. |
| Apple | 2025 | Bedrijfsresultaat **133.050** | `us-gaap:OperatingIncomeLoss` met het label uit Companyfacts. De link opent het hoofddocument van de gebruikte indiening in de SEC-viewer. Bij de levering van 20 december 2026 is dat `aapl-20260926.htm` met het vergelijkende cijfer voor het boekjaar tot en met 27 september 2025. |
| Apple | 2025 | Totale activa **359.241** bij einde boekjaar | `us-gaap:Assets`, balansdatum 27 september 2025 en link naar de gebruikte indiening. |
| Apple | 2025 | Operationele kasstroom **111.482** | `us-gaap:NetCashProvidedByUsedInOperatingActivities`, boekjaar tot en met 27 september 2025 en link naar de gebruikte indiening. |
| GPC | 2025 | Bedrijfsresultaat **960,651** afgeleid | De strategie en de berekening. Elke term heeft zijn begrip, naam, bedrag en een link naar het 10-K. |
| ING | 2025 | Kostenratio **54,63%** | Kosten **12.583** gedeeld door inkomsten **23.035**, beide uitklapbaar tot tabelregel en feiten met links. |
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

1. **Herkomst.** Klap in Verdienkracht onder *Bekijk bedragen* alle bedragen uit de bronproeven uit.
   Controleer bij Apple ook de balansdatum en de kasstroomperiode. Volg bij ING de formule tot de
   feiten voor kosten en inkomsten. Controleer per feit naam, periode, bedrag en publicatie.
   De bronregels staan er één keer en eventuele bevestigende publicaties blijven vermeld.
2. **ESEF-link.** Klik bij Shell op de omzet en bij Ahold Delhaize op het bedrijfsresultaat. De
   viewer opent met het feit geselecteerd. Begrip, periode en bedrag zijn gelijk aan wat AIMM toont.
3. **SEC-link.** Gebruik een vernieuwde levering van Apple als de oude het hoofddocument niet
   vermeldt. Klik op het bedrijfsresultaat van 2025. Het 10-K opent in de SEC-viewer. Zoek
   133.050 op en controleer dat de post klopt met het getoonde begrip.
4. **Open bedrag.** Shell 2025 toont het bedrijfsresultaat open met de reden, zonder feit en
   zonder link.
5. **Gelijke cijfers.** Controleer in het bouwverslag dat alleen de versie `publicatiekeuze`
   en nieuw toegevoegde herkomst verschillen. Het aantal overige verschillen is nul.
