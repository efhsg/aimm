# Bouwverslag 09e · Herkomst per bedrag

Startcommit `9abeda2` (spec SHA-256 `ad9e4c0f…`). Werkmap `delivery/run-654-09e-herkomst`,
Compose-project `pm36-wt572-8d2421`. Dit verslag beschrijft alleen wat deze bouwstap deed en mat.

## Uitkomst in het kort

- In Verdienkracht klapt elk bedrag onder *Bekijk bedragen* uit via **Herkomst**: in de vraagkaart
  (`rapport.tsx`, ook de bankkaart), de rendementskaart (`rendement.tsx`: posten, begin- en eindstand,
  elke balanspost per publicatie, gemiddelde en maten) en *Van winst naar kas* (`winstkwaliteit.tsx`:
  elke tabelcel en elke kasbron).
- Volgorde per bedrag: AIMM-begrip met eenheid; tabelregel (`ifrs.json · ondernemingen.omzet`) of
  strategie met berekening; per feit `prefix:Begrip`, naam, periode, valuta, gerapporteerd bedrag,
  publicatie en link. Een eigen begrip toont zijn ankers en rekenrelaties. Een open bedrag toont alleen
  de reden. Een analyse-uitkomst toont de formule; elke invoer klapt uit tot de jaarcijfers.
- `normalisatie.PUBLICATIEKEUZE` 65 → 66. `ANALYSEVERSIE` blijft 11.
- `scripts/vergelijk.sh 9abeda2` op dezelfde 20 opgeslagen leveringen: **0 overige verschillen** na
  uitsluiting van de verhoogde `publicatiekeuze` en nieuw toegevoegde `herkomst` (zie *Gelijke cijfers*).
- `sh scripts/architectuur.sh`: A1–A5 elk 0, "geen schendingen". Backendtests 52 geslaagd,
  frontend-typecontrole geslaagd.
- Apple 2025 linkt naar `aapl-20260926.htm`, het hoofddocument van de gebruikte indiening, zoals de
  bronproeftabel nu vraagt. Zie *Apple: welke indiening*.

## Herstel van R3-F1 tot en met R3-F4

| Bevinding | Oorzaak | Herstel |
|---|---|---|
| R3-F1 · één aankoop onder twee namen | Beide begrippen hadden teken `None`. De weergave telde elk feit zonder teken als `+`. | `kasstroom.py` geeft het begrip uit de gekozen opgave teken 1 en de andere naam teken `None`. `herkomst.tsx` rekent alleen met termen met teken ±1. Een feit zonder teken naast zo'n term toont "Bevestigt hetzelfde bedrag · telt niet mee". De berekening wordt dus `ext:Achats` = 30, niet 30 + 30. |
| R3-F2 · ontbrekende kasopgave of stand | Zonder kasbedragen keerde de analyse terug zonder herkomst, en de tabel sloeg de uitklap over. Een ontbrekende stand gaf alleen "—". | Zonder kasopgave geeft `analyse/kasstroom.py` elke kasregel van dat jaar de reden. `winstkwaliteit.tsx` toont de uitklap bij elk jaar met een kasdeel. `rendement.tsx` toont bij een ontbrekende stand "—" met de reden uit de kapitaalherkomst. |
| R3-F3 · meerdere registervermeldingen | `viewer_url` kwam van de versie met het opgeslagen bestand, de referentie en de datum van de vroegste (gedateerde) vermelding. | `xbrl.py` neemt `viewer_url` van dezelfde vermelding als de referentie en de datum. Het pakket is hetzelfde, dus de feit-id's blijven geldig. Zonder `viewer_url` noemt AIMM de reden. |
| R3-F4 · tegenproef bedrijfsresultaat | De controletermen stonden alleen als tekst in de bronregel. | `bedrijfsresultaat.py` legt bij elke afleiding de termen van de controle vast: vóór belasting min overige baten en lasten, met het teken uit de rekenstaat; of vóór belasting + rente − deelnemingen − overige baten; of de tegenproef van de uitsplitsing. Dit gebeurt onder `herkomst`, zodat de onderbouwing ongewijzigd blijft. `herkomst.py` maakt er feiten van, met publicatie en link. `herkomst.tsx` toont "Controle vanuit de gerapporteerde winst" met de berekening, de uitkomst en elk feit. |

**Proeven na het herstel** (werkmapdatabase opnieuw genormaliseerd en geanalyseerd):

- **R3-F4, GPC 2025.** Het bedrijfsresultaat toont de berekening 8.940,698 − 7.980,047 en "Controle vanuit de
  gerapporteerde winst": `…BeforeIncomeTaxes…NoncontrollingInterest` − `us-gaap:NonoperatingIncomeExpense`,
  52,168 − (−908,483) = 960,651. Beide feiten komen uit `0000040987-26-000003` en hebben een link naar
  `gpc-20251231.htm`. Over de proefset hebben alle 45 afgeleide resultaten met een controle een tegenproef
  (GPC 16, Nike 17, TotalEnergies 6, Airbus 6). Elk feit heeft een link en de som van de termen is gelijk aan de
  getoonde uitkomst.
- **R3-F3.** Van 3.057 ESEF-links over 12 ondernemingen begint elke link met het pad van de vermelde indiening
  (`/LEI/datum/ESEF/land/nummer/`). Nordea heeft vijf pakketten met meerdere registervermeldingen (FI en NO).
  Daar horen referentie, datum en viewerlink nu bij dezelfde vermelding. In deze opgeslagen leveringen viel de
  vermelde indiening al samen met de opgehaalde. De wijziging is daar dus niet zichtbaar; ze sluit het verschil
  wel uit.
- **R3-F2.**
  - Nordea 2022 mist begin- en eindstand. In de browser toont de rendementstabel "—" met de uitklap
    "Open · geen vergelijkbaar eigen vermogen".
  - Een onderneming zonder kasopgave in een jaar komt in de proefset niet voor.
    `test_uitgesloten_tussenjaar_noemt_het_jaarverslag` toetst nu dat elke kasregel van zo'n jaar de reden
    draagt, zonder feit.
- **R3-F1.** Dit geval komt in de proefset niet voor. `test_twee_namen_een_gecombineerde_aankoop` toetst nu
  de termen `[ext:Achats, 1]` en `[ext:Purchases, None]`: de investering telt eenmaal. De losse proef van
  `herkomst._kas` uit de vorige ronde bevestigt de publicatie per feit. Deze weergave is niet in de browser
  gezien.
- **Vergelijking.** `sh scripts/vergelijk.sh 9abeda2` over alle 20 ondernemingen geeft opnieuw "Overige
  verschillen na uitsluiting van publicatiekeuze en nieuwe herkomst: 0". `sh scripts/check.sh` slaagt
  (52 tests, typegen, tsc). De architectuurcontrole meldt geen schendingen.

## Herstel van R2-F1 tot en met R2-F5

| Bevinding | Oorzaak | Herstel |
|---|---|---|
| R2-F1 · voortgezet, kwartaal, segment | De afgeleide standen hadden geen vastgelegde herkomst. De analyse sloeg de kapitaalstand van voortgezette activiteiten daarom over. | `voortgezet.py` legt bij de keuze de termen vast: groepsbedrag min afgestoten deel (`groep_min_afgestoten`), via het segmentlid `us-gaap:SegmentDiscontinuedOperationsMember` (`groep_min_afgestoten_segment`) of de kwartaalposten. `herkomst.py` neemt het groepsfeit over uit de opgave van dezelfde publicatie en voegt het feit van het afgestoten deel toe, met het lid erbij. De analyse verwijst bij een stand met `voortgezet` naar die afgeleide stand (`_kapitaal.deel`). |
| R2-F2 · kas | Samengestelde investeringen en de nul voor rente hadden geen strategie. | `kasposten.py` legt `som_van_posten`, `al_in_operationele_kasstroom` (het feit telt met teken 0 niet mee) en `rente_in_operationele_kasstroom` (US GAAP, zonder feit) vast. De toelichting uit `uitleg` staat in de herkomst. |
| R2-F3 · twee extensiebegrippen | `_aankoopbronnen` gaf geen publicatie per begrip mee. | Het geeft nu per begrip de publicatie terug; de herkomst (`zelfde_aankoop_andere_naam`) koppelt elk feit aan zijn eigen publicatie en link, en telt de begrippen niet op. |
| R2-F4 · open bedragen | Open kasposten, kasuitkomsten, standen en maten hadden geen herkomst met reden; een open investeringstotaal toonde toch zijn feiten. | Een open kasbedrag houdt alleen de reden. De analyse geeft elke open kasregel, stand, gemiddelde en maat een reden. De tabel toont de uitklap ook bij "—". |
| R2-F5 · geheugen | `functools.cache` op een methode hield elke ESEF-bron voor de hele proces vast. | De labels staan in een woordenboek op de bron, dat verdwijnt met de levering. |

**Proeven na het herstel** (werkmapdatabase opnieuw genormaliseerd en geanalyseerd):

- **GPC 2019, beginstand.** Aangewend kapitaal is 6.020,171. Het klapt uit tot activa 12.683,04 − 970,261 en
  kortlopend 5.900,733 − 208,125, met `us-gaap:Assets`, `…AssetsOfDisposalGroupIncludingDiscontinuedOperation`,
  `us-gaap:LiabilitiesCurrent` en `…LiabilitiesOfDisposalGroupIncludingDiscontinuedOperationCurrent`, alle uit
  `0000040987-20-000048`, met link. De kwartaalposten 953,553 en 262,229 klappen uit tot `0000040987-19-000023`
  (`gpc0331201910q.htm`). Het open rendement toont zijn reden.
- **GPC 2017, eindstand.** De segmentactiva 12.412,381 − 976,793 tonen `us-gaap:Assets` en
  `us-gaap:Assets · lid us-gaap:SegmentDiscontinuedOperationsMember`. Het open kapitaal toont zijn reden.
- **Telling over de proefset.**
  - Alle 5 voortgezette standen, 2 segmentstanden en 1 kwartaalstand hebben herkomst.
  - Elke kasregel, stand en maat heeft herkomst.
  - Geen open bedrag toont feiten.
- **Heineken 2025, rente.** De herkomst toont `al_in_operationele_kasstroom`, "Berekening · 0", de toelichting en
  `ifrs-full:InterestPaidClassifiedAsOperatingActivities` 621 miljoen als "Telt niet mee", met link `#f-f-201`.
- **Apple, rente.** De herkomst toont `rente_in_operationele_kasstroom`, "Berekening · 0" en de toelichting.
- **Ahold Delhaize 2025.** Bruto investeringen en vrije kasstroom tonen alleen de reden, zonder feit of link.
- **R2-F3.** Dit geval komt in de proefset niet voor.
  - `test_twee_namen_een_gecombineerde_aankoop` legt nu de publicatie per begrip en teken `None` vast.
  - Een losse proef van `herkomst._kas` geeft beide feiten elk hun eigen publicatie, datum en viewerlink.
- **Vergelijking.** `sh scripts/vergelijk.sh 9abeda2` over alle 20 ondernemingen geeft opnieuw "Overige verschillen
  na uitsluiting van publicatiekeuze en nieuwe herkomst: 0".

## Wie wat doet

| Module | Wijziging |
|---|---|
| Ophalen (`ophalen/sec.py`) | Een nieuwe SEC-levering bewaart naast Companyfacts het bestand `SEC-indieningen` (SEC `submissions`, recente indieningen): per dossiernummer `primaryDocument` en `isInlineXBRL`. Mislukt dat verzoek, dan blijft de levering bruikbaar zonder dit bestand. |
| Normalisatie, lezers | `lezers/esef.py`: `labels()` leest het standaardlabel uit de labelbestanden van het rapportpakket (nl, anders en, anders het eerste) en `viewer()` maakt `viewer_url#f-<id>`. `lezers/sec.py`: `labels()` uit Companyfacts, `hoofddocumenten()` uit `submissions`, `link()` naar SEC-viewer, archief of indexpagina. |
| Normalisatie, ESEF-feiten (`xbrl.py`) | `esef(…, vindplaatsen=)` bewaart per publicatie `viewer_url`, het pakket en per feit (periode, valuta, begrip) het eerste id en bedrag. |
| Normalisatie, koppeltabellen (`koppeltabellen.py`) | `regel(bestand, groep, begrip)` geeft de plaats van een standaardbegrip in de tabel, eerst in de modelgroep, dan in `gedeeld`. De tabellen zelf zijn ongewijzigd. |
| Normalisatie, modelcode | Waar de keuze al viel, legt de code alleen vast wat ze besliste: de publicatie per bedrag (`jaarreeks`, `_kosten`, `kasopgave`), de termen van een afleiding (`_berekening` in `bedrijfsresultaat.py`, `banken.py`) en de begrippen achter activa, kortlopende verplichtingen en eigen vermogen (`balans.py`, `gedeeld.eigen_vermogen`). |
| Normalisatie, `herkomst.py` | Zet dat om in de herkomst per bedrag: tabelregel of bewijs, en per feit naam, id, periode, bedrag, publicatie en link. Opgaven per publicatie houden geen herkomst; die noemen alleen bevestigende publicaties. |
| Analyse (`analyse/herkomst.py` e.a.) | Geeft de herkomst van de jaarcijfers ongewijzigd door en voegt per eigen uitkomst `{formule, invoer}` toe: marge, kostenratio, aangewend kapitaal begin/eind/gemiddeld, rendement, omloop, marge op verzekeringsdiensten, na belasting (US-verzekeraar) en de kasverschillen. Een invoer is een pad naar de herkomst in dezelfde jaarrij. |
| Rapportage (`verdienkracht/herkomst.tsx`) | Eén gedeelde uitklapcomponent, gebruikt in de drie kaarten. Periode, eenheid en status staan in tekst. |

Alles wat nieuw is staat onder een sleutel `herkomst`. Geen bedrag, maat, open plek, koppeltabel,
strategie of architectuurregel is gewijzigd.

## Bronproeven

Gemeten op de leveringen van deze werkmap, met de browser (Playwright, `scripts/compose.sh run e2e`)
in de draaiende app van de werkmap. Links bij ESEF zijn geopend in de iXBRL-viewer van filings.xbrl.org;
de tekst in de tabel is wat het inspectievenster bij het geselecteerde feit toont.

| Onderneming | Boekjaar | Bedrag | Getoonde herkomst | Linkcontrole |
|---|---|---|---|---|
| Shell | 2025 | Omzet 266.886 | `ifrs.json · ondernemingen.omzet`; `ifrs-full:Revenue`, 2025-01-01 t/m 2025-12-31, USD 266.886.000.000, uit `…-ESEF-GB-0`, ook bevestigd in `…-ESEF-NL-0`. Link `…/reports/ixbrlviewer.html#f-f-1` | Viewer selecteert *(ifrs-full) Revenue*, 1 Jan 2025 to 31 Dec 2025, US $ 266,886,000,000. Juist feit. |
| Shell | 2025 | Bedrijfsresultaat open | "Open · De post shel:InterestAndOtherIncome omvat volgens de ESEF-verankering baten binnen én buiten de bedrijfsvoering. De operationele grens is daardoor onzeker." Geen feit, geen link. | n.v.t. |
| Ahold Delhaize | 2025 | Bedrijfsresultaat 3.542 | `ifrs.json · ondernemingen.bedrijfsresultaat`; `ifrs-full:ProfitLossFromOperatingActivities`, 2024-12-30 t/m 2025-12-28, EUR 3.542.000.000. Link `#f-f-13` | Viewer selecteert *(ifrs-full) Profit (loss) from operating activities*, 30 Dec 2024 to 28 Dec 2025, € 3,542,000,000. Juist feit. |
| Apple | 2025 | Bedrijfsresultaat 133.050 | `us-gaap.json · ondernemingen.bedrijfsresultaat`; `us-gaap:OperatingIncomeLoss · Operating Income (Loss)`, 2024-09-29 t/m 2025-09-27, USD 133.050.000.000, uit `0000320193-26-000026`, ook bevestigd in `0000320193-25-000079`. Link `https://www.sec.gov/ix?doc=/Archives/edgar/data/320193/000032019326000026/aapl-20260926.htm` | Zie *Apple: welke indiening*. |
| Apple | 2025 | Totale activa 359.241 | Eindstand: formule *Totale activa − kortlopende verplichtingen*, invoer *Totale activa*: `us-gaap.json · gedeeld.activa`; `us-gaap:Assets · Assets`, per 2025-09-27, USD 359.241.000.000, uit `0000320193-26-000026`, ook bevestigd in `0000320193-25-000079`. | Hoofddocument bevat 359,241 als `us-gaap:Assets`. |
| Apple | 2025 | Operationele kasstroom 111.482 | `us-gaap.json · gedeeld.operationele_kasstroom`; `us-gaap:NetCashProvidedByUsedInOperatingActivities`, 2024-09-29 t/m 2025-09-27, USD 111.482.000.000, uit `0000320193-26-000026`. | Hoofddocument bevat 111,482 als `us-gaap:NetCashProvidedByUsedInOperatingActivities`. |
| GPC | 2025 | Bedrijfsresultaat 960,651 afgeleid | Strategie `brutowinst_min_bedrijfslasten`, berekening `us-gaap:GrossProfit − us-gaap:OperatingExpenses`, in miljoenen 8.940,698 − 7.980,047. Elke term met tabelregel, naam (*Gross Profit*, *Operating Expenses*), bedrag en link naar `gpc-20251231.htm` (10-K `0000040987-26-000003`) in de SEC-viewer. | Hoofddocument: `us-gaap:GrossProfit` 8,940,698 en `us-gaap:OperatingExpenses` 7,980,047 (context `c-1`, duizenden). |
| ING | 2025 | Kostenratio 54,63% | Formule *Bedrijfskosten / totale inkomsten × 100%*. Bedrijfskosten: strategie `kosten_volgens_verankering`, `ifrs-full:OperatingExpense − ing:AdditionToLoanLossProvision` = 13.887 − 1.304; tabelregel `ifrs.json · banken.kosten`; de extensie toont ankers (`ifrs-full:OperatingExpense → ing:AdditionToLoanLossProvision` en twee IFRS 9-ankers) en de rekenrelatie naar `ifrs-full:OperatingExpense`. Totale inkomsten: `ifrs.json · banken.inkomsten`, `ifrs-full:Revenue` 23.035. | Viewer: `#f-f-97` *(ifrs-full) Operating expense* € 13,887,000,000; `#f-f-82` *(ing) Addition To Loan Loss Provision* € 1,304,000,000; `#f-f-160` *(ifrs-full) Revenue* € 23,035,000,000. Alle drie juist. |
| NN Group | 2025 | Opbrengsten 11.517 | `ifrs.json · verzekeraars.diensten.verzekeringsopbrengsten`; `ifrs-full:InsuranceRevenue`, EUR 11.517.000.000. Link `#f-insurance-income-2025-e59-i5466` | Viewer selecteert *(ifrs-full) Insurance revenue*, 1 Jan 2025 to 31 Dec 2025, € 11,517,000,000. Juist feit. |

Aanvullend is per ESEF-link in het iXBRL-document uit het opgeslagen rapportpakket nagegaan dat het id
bij het juiste `ix:nonFraction` hoort (Shell `f-1`, `f-140`, `f-405`; Ahold `f-13`; ING `f-97`, `f-82`,
`f-160`; NN `insurance-income-2025-e59-i5466`).

**SEC-viewer.** De SEC weigert een browser zonder gedeclareerde client (HTTP 403, ook via `web-fetch`).
De SEC-viewer zelf is daarom niet in de browser geopend. Wel opgehaald met AIMM's eigen client
(met contactadres): `aapl-20260926.htm` bevat 133,050 als `us-gaap:OperatingIncomeLoss`, 359,241 als
`us-gaap:Assets` en 111,482 als `us-gaap:NetCashProvidedByUsedInOperatingActivities`; `aapl-20250927.htm`
bevat 133,050 als `us-gaap:OperatingIncomeLoss`; `gpc-20251231.htm` zie hierboven. De link volgt het
vaste patroon `https://www.sec.gov/ix?doc=/Archives/edgar/data/<cik>/<dossier>/<hoofddocument>`.
Het openen in de SEC-viewer blijft voor acceptatietest 3.

### Apple: welke indiening

De bronproeftabel verwacht dat de link `aapl-20250927.htm` opent (10-K `0000320193-25-000079`). De
levering van 20 december 2026 bevat ook het 10-K over boekjaar 2026 (`0000320193-26-000026`, ingediend
2026-11-03, hoofddocument `aapl-20260926.htm`). Dat verslag herhaalt de cijfers van 2025 ongewijzigd.
De normalisatie neemt een bedrag uit de laatste publicatie die het meldt (`jaarreeks.jaarbedragen`,
`actuele_opgaven`); dat was al zo op de startcommit (`referentie` van Apple 2025 is daar ook
`0000320193-26-000026`). De herkomst volgt de spec: de link wijst naar de publicatie waaruit AIMM het
feit nam, en noemt `0000320193-25-000079` als bevestigende publicatie. Het bedrag 133.050 staat in beide
documenten. Wil Erwin juist de oorspronkelijke publicatie van het boekjaar als vindplaats, dan is dat een
keuze over de regel "publicatie waaruit AIMM het feit heeft genomen".

## Gelijke cijfers

`sh scripts/vergelijk.sh 9abeda2` speelt per onderneming van de proefset beide versies na op dezelfde
opgeslagen leveringen. `vergelijk.py` telt nu na de bestaande uitvoer de overige verschillen: alles behalve
de verhoging van `publicatiekeuze` en nieuw toegevoegde paden met een deel `herkomst` (afwezig → aanwezig).
De toegevoegde paden staan per soort samengevat als `toegevoegd · …`.

Uitkomst op alle 20 ondernemingen van de proefset (Tryg zonder jaren):

- `model` en `identificatie` overal gelijk.
- `jaarcijfers` en `analyse` verschillen in de hash alleen door toevoegingen: `herkomst` op de jaarrij, op
  begin- en eindstand en hun opgaven, en bij `kas` (jaarcijfers); `herkomst` bij `kapitaal`, `kas`, de maten
  en het rendement (analyse).
- Laatste regel: "Overige verschillen na uitsluiting van publicatiekeuze en nieuwe herkomst: 0".
  "Resultaat: niet alles gelijk" volgt uit de toegevoegde herkomst.

## Bedragen zonder label, link of id

Feiten in de herkomst van de actuele levering, uniek per publicatie, periode, valuta en begrip.
"Indexpagina": de SEC-link opent de indexpagina omdat `submissions` (recente indieningen) het hoofddocument
van die oudere indiening niet noemt.

| Onderneming | Feiten | Zonder naam | Zonder link | Zonder id | Indexpagina | Bedragen open |
|---|---:|---:|---:|---:|---:|---:|
| Apple (SEC) | 230 | 0 | 0 | – | 73 | 27 |
| Shell | 75 | 72 | 0 | 0 | – | 21 |
| Ahold Delhaize | 80 | 80 | 0 | 0 | – | 0 |
| ING | 42 | 37 | 0 | 0 | – | 2 |
| NN Group | 28 | 28 | 0 | 0 | – | 1 |
| GPC (SEC) | 235 | 0 | 0 | – | 99 | 30 |
| Heineken | 68 | 62 | 0 | 0 | – | 6 |
| TotalEnergies | 108 | 84 | 0 | 0 | – | 18 |
| ASML | 90 | 83 | 0 | 0 | – | 7 |
| Airbus | 102 | 96 | 0 | 0 | – | 12 |
| ABN AMRO | 33 | 33 | 0 | 0 | – | 0 |
| Nordea | 30 | 17 | 0 | 0 | – | 10 |
| Santander | 68 | 68 | 0 | 0 | – | 8 |
| Sampo | 47 | 47 | 0 | 0 | – | 2 |
| Alphabet (SEC) | 128 | 0 | 0 | – | 82 | 11 |
| Nike (SEC) | 194 | 0 | 0 | – | 51 | 24 |
| Bank of America (SEC) | 254 | 0 | 0 | – | 232 | 0 |
| Travelers (SEC) | 170 | 0 | 0 | – | 78 | 0 |
| Progressive (SEC) | 186 | 0 | 0 | – | 142 | 0 |
| Tryg | 0 | – | – | – | – | – |

"Bedragen open": posten op de jaarrij en bij `kas` waarvan de herkomst een reden toont in plaats van feiten.
Tryg heeft geen jaren: de publicaties bevatten geen geconsolideerde cijfers.

- **Zonder naam (ESEF).** De labelbestanden in de pakketten van deze ondernemingen bevatten alleen labels
  voor eigen begrippen (Shell: 21 labels, Ahold: 5). Voor IFRS-begrippen toont AIMM daarom het begrip zelf.
  AIMM haalt geen taxonomie op (spec, *Niet in deze stap*).
- **Zonder link of id:** nergens.
- **Indexpagina (SEC).** `submissions` noemt de recentste 1.000 indieningen (Apple vanaf 2015-10-27,
  GPC vanaf 2018-04-12, Bank of America vanaf 2025-12-19). Oudere boekjaren openen de indexpagina, zoals
  de spec toestaat. De oudere pagina's ophalen kost bij Bank of America 22 extra bestanden (circa 7 MB) per
  levering; dat is niet gedaan.

## Wat open blijft

- De SEC-viewer is niet in de browser geopend (zie hierboven).
- De ESEF-viewer opent het feit via het fragment alleen bij het laden van de pagina. Een tweede link naar
  dezelfde viewer in hetzelfde tabblad wisselt het feit niet; de links openen daarom in een nieuw tabblad.

## Controles

- `sh scripts/architectuur.sh` op de werkmap: A1–A5 elk 0, "geen schendingen".
- `sh scripts/check.sh` op de laatste stand: 52 backendtests geslaagd, `next typegen` en `tsc --noEmit` geslaagd.
- Browserproef op 1400 en 390 pixels breed: de herkomst staat onder het bedrag en duwt op een smal scherm
  het bedrag niet uit beeld.
- Een publicatie zonder publicatiedatum in het register toont de datum waarop ze bekend was, als "bekend op".
  Een voorbeeld is Shell 2025 `…-ESEF-GB-0`: "bekend op 2026-03-18". `…-ESEF-NL-0` heeft wel een publicatiedatum (2026-03-12).
  Dit is na herberekening van de werkmapdatabase in de browser nagezien.

<!-- promptmanager-loop-run-trace run=654 -->
## Runspoor AIMM #59

Dit runspoor vat het opgeslagen bewijs van AIMM #59 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #59
- Keten: `Implementation`
- Branch: `delivery/run-654-09e-herkomst` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `e1402bdbd5fc`, spec `ad9e4c0f5fe6`

### Release

- Releasecommit: `a5ec45cf3a64`
- Mergecommit: `5ef13f4de95a`
- Gedeployde commit: `5ef13f4de95a`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `e1402bdbd5fc`, spec `ad9e4c0f5fe6`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `e1402bdbd5fc`, spec `ad9e4c0f5fe6`
- Eerdere controlerondes: 3

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 5, gecontroleerde versie inhoud `3d44f8ca1abf`, spec `c6e65cefe1cb`, bevindingen: 7
  - hoog: Bij voortgezette activiteiten slaat de analyse de herkomst van de kapitaalstand expliciet over en ontbreken ook uitklapbare kwartaal- en segmentbedragen, waardoor de belegger bij de in het bouwverslag vastgestelde GPC-gevallen het rendement niet tot de gebruikte balansfeiten kan herleiden.
  - hoog: De kasherkomst neemt uitsluitend bronposten over zonder de vaststellingsstrategie, waardoor bij samengestelde investeringen de optelling ontbreekt, bij reeds operationeel betaalde IFRS-rente een positief feit de resterende nul niet verklaart en bij US GAAP die nul helemaal geen herkomst krijgt, zod…
  - hoog: Wanneer verschillende publicaties dezelfde investering onder verschillende extensiebegrippen melden, voegt de code de bronposten samen maar koppelt zij alle feiten aan de eerste publicatie, waardoor een belegger voor een post uit de tweede publicatie een verkeerde vindplaats en mogelijk een onterec…
  - hoog: Open kasbedragen en rendementsmaten worden in de tabel als een streepje weergegeven zonder uitklapbare reden, terwijl de kasbron bij een onzeker totaal met resterende bronposten juist feiten en links onder datzelfde open totaal kan tonen doordat '\_kas' de reden met 'setdefault' toevoegt.
  - hoog: De onbegrensde '@cache' op de instantiemethode '\_namen' houdt iedere nieuw aangemaakte ESEF-bron met alle rapportpakketten, feit-id’s en rekenrelaties vast zolang het proces draait, waardoor opeenvolgende verversingen steeds meer geheugen gebruiken en uiteindelijk de verwerking kunnen laten uitvall…
  - middel: Bij meerdere registervermeldingen van hetzelfde rapportpakket komen de getoonde publicatiereferentie en datum uit 'p' en de viewerlink uit de onafhankelijk gekozen 'bron', zodat de link een andere indiening kan openen dan de belegger als gebruikte publicatie ziet.
  - middel: De nieuwe herkomst bewaart alleen de termen van de primaire berekening van het afgeleide bedrijfsresultaat, waardoor de eveneens getoonde bedragen van de tegenproef bij onder meer GPC geen eigen feit en link krijgen en de belegger de aansluiting op de gerapporteerde winst niet volledig kan narekene…
  - Tegelijk met de controles (item #11106): controles green in 17 s, review in 56 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 5, gecontroleerde versie inhoud `34a15d2c8e40`, spec `ad9e4c0f5fe6`, bevindingen: 7
  - hoog: Bij voortgezette activiteiten ontbreekt de herkomst van de kapitaalstand en blijven kwartaal- en segmentbedragen zonder uitklapbare feiten, waardoor de belegger het rendement in de vastgestelde GPC-gevallen niet volledig kan narekenen.
  - hoog: De kasherkomst mist de berekening van samengestelde investeringen en de verklaring van de resterende nul voor reeds operationeel betaalde rente, waardoor de belegger de aftrekken voor de vrije kasstroom niet kan controleren.
  - hoog: Bij dezelfde investering onder verschillende extensiebegrippen uit meerdere publicaties krijgen alle feiten de eerste publicatiereferentie, waardoor de belegger voor een feit uit de andere publicatie een verkeerde vindplaats krijgt.
  - hoog: Open kasbedragen en rendementsmaten missen een uitklapbare reden in de tabel en een onzeker investeringstotaal kan bij de kasbronnen alsnog feiten en links tonen, waardoor de belegger de onzekerheid verkeerd kan beoordelen.
  - hoog: De onbegrensde cache op '\_namen' houdt iedere ESEF-bron inclusief rapportpakketten, feit-id’s en rekenrelaties vast gedurende de proceslevensduur, waardoor opeenvolgende verversingen het beschikbare geheugen kunnen uitputten.
  - middel: Bij meerdere registervermeldingen van hetzelfde rapportpakket worden publicatiereferentie en viewerlink onafhankelijk gekozen, waardoor de belegger een andere indiening kan openen dan de vermelde publicatie.
  - middel: De herkomst van het afgeleide bedrijfsresultaat mist de afzonderlijke feiten en links van de getoonde tegenproef, waardoor de belegger bij onder meer GPC de aansluiting op de gerapporteerde winst niet volledig kan controleren.
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `a4c79cb0e46e`, spec `ad9e4c0f5fe6`, bevindingen: 4
  - hoog: Bij dezelfde investering onder twee extensiebegrippen toont de nieuwe berekening beide bedragen met een plusteken, waardoor de belegger bijvoorbeeld 30 + 30 ziet voor een investering van 30 ondanks de toelichting dat zij eenmaal meetelt.
  - hoog: Bij een volledig ontbrekende kasopgave of balansstand blijft de tabel een streepje zonder uitklapbare reden tonen doordat de analyse vroeg terugkeert of de weergave de herkomst overslaat, waardoor de belegger het ontbrekende bedrag niet ter plaatse kan beoordelen.
  - middel: Bij meerdere registervermeldingen van hetzelfde rapportpakket worden publicatiereferentie en viewerlink nog steeds onafhankelijk gekozen, waardoor de belegger een andere indiening kan openen dan de vermelde publicatie.
  - middel: De herkomst van het afgeleide bedrijfsresultaat mist nog steeds de afzonderlijke feiten en links van de getoonde tegenproef, waardoor de belegger bij onder meer GPC de aansluiting op de gerapporteerde winst niet volledig kan narekenen.
  - Tegelijk met de controles (item #11120): controles green in 17 s, review in 34 s
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `e1402bdbd5fc`, spec `ad9e4c0f5fe6`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #11127): controles green in 16 s, review in 25 s

### Acceptatieproeven

- Versie `a5ec45cf3a64`: ONVOLLEDIG

### Eigenaarsbesluiten

- 2026-12-20 03:14:34: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
