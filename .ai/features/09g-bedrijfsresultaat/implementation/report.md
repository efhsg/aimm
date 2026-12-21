# Bouwverslag 09g · Bedrijfsresultaat afleiden als de lasten ook rente bevatten

Startcommit `77638e5` (spec SHA-256 `2b4d9307…`). Werkmap `delivery/run-666-09g-bedrijfsresultaat`.
Dit verslag beschrijft alleen wat deze bouwstap deed en mat.

## Uitkomst in het kort

| Acceptatiepunt (2025) | Uitkomst van de bouw |
|---|---|
| 1 · Shell | 27.582 afgeleid, marge 10,33%, ROCE 9,50%, omloop 91,95 per 100, kas na investeringen 23.916 (ongewijzigd). Bij ROCE staat de beperking door deelnemingen. |
| 2 · Chevron | 16.674 afgeleid, marge 9,04% op 184.432 omzet |
| 3 · ExxonMobil | 2020–2025 open voor netto-omzet, bedrijfsresultaat, marge, ROCE en omloop. 332.238 verschijnt niet als omzet, ook niet zonder `_cal.xml`, zonder `_pre.xml` of zonder één rekenboog. Herkomst: "us-gaap:Revenues is in de groepsstaat het totaal van alle baten vóór de lasten. De uitsplitsing wijst daarin geen netto-omzet aan." |
| 4 · Ahold Delhaize | 3.542 gerapporteerd (ongewijzigd) |
| 5 · vergelijking | zie *Oude en nieuwe omzet en ROCE* |

Ook de bronproeftabel klopt: Shell 2024 29.992, Chevron 2023 26.229 en Chevron 2024 18.917.
`sh scripts/check.sh` (R9): 63 backendtests geslaagd, frontend-typecontrole geslaagd. `sh scripts/architectuur.sh`: geen schendingen.
`normalisatie.PUBLICATIEKEUZE` gaat van 70 naar 71.

## Eén beslissing over de bewijskracht van de omzet (R3–R9)

Bij R1, R2 en R3 lag dezelfde aanname onder de fouten: dat een rekenkundige uitsplitsing, of het ontbreken ervan, bepaalt wat een totaal betekent. Zonder uitsplitsing gold het brede `Revenues` als netto-omzet. Ontbraken de relaties helemaal, dan viel de keuze terug op `Revenues` (R3-F1, en Chevron zonder de drie rekenbogen onder `Revenues`: 189.031 en 21.273). Met een uitsplitsing gold juist een smalle contractomzet als batentotaal (R3-F2).

Nu beslist de betekenis van het begrip, samen met het positieve bronbewijs:

- **`batenstaat()`** (`resultatenrekening.py`) herkent de vorm winst vóór belasting = batentotaal (+1) − lastentotaal (−1), los van de kostensoorten.
  - Het batentotaal is zelf geen netto-omzet, ook niet zonder uitsplitsing.
  - Een smal omzetbegrip als totaal (contractomzet, goederen, netto-omzet) is omzet, ongeacht zijn delen.
  - Een uitsplitsing in uitsluitend omzetposten bewijst het brede totaal alleen als ze het totaal binnen de bronprecisie verklaart (bestaande `controleer_bedragen`, R4-F1).
  - Daarna, vóór iedere terugval, geldt het tegenbewijs uit dezelfde groepsstaat één keer (R5-F1). Toont de presentatie onder de baten meer dan één post met een bedrag die omzet kan zijn (`_kan_omzet_zijn`), dan blijft de omzet open met reden. Dat geldt ook als een rekenboog naar een van die posten ontbreekt. Een niet-sluitende uitsplitsing laat dit tegenbewijs dus staan. Alleen onafhankelijke posten tellen (R6-F1). Een post zit aantoonbaar in een andere omzetpost als hij onder die post valt in een sluitende uitsplitsing volgens de bestaande rekenrelaties; dan is hij geen extra omzet. Dat geldt ook als de bogen vanaf het brede batentotaal ontbreken.
  - **`omzetposten()`** (R8-F1, R9-F1) bepaalt eenmaal per groepsrol de bewezen omzetposten en hun onderdelen.
    - Bewezen is een smal omzetbegrip, of een getoonde post die omzet kan zijn en volgens de rekenrelaties binnen de bronprecisie optelt uit delen met ten minste één omzetbegrip.
    - Zo'n sluitende optelling maakt haar directe delen ondergeschikt, ook eigen posten zoals `ext:Diensten`.
    - Winst vóór belasting, andere winsttotalen en het brede totaal zijn geen omzetpost.
    - Een onderdeel is zelf nooit een bewezen totaal.
  - **`extra_omzet()`** toetst één regel. Als mogelijke extra omzet tellen alleen de getoonde regels vóór het batentotaal, of zonder Batenstaat vóór het getoonde brede totaal, voor zover ze omzet kunnen zijn. Bewezen onderdelen tellen niet mee. Staan er meer dan één, dan blijft de omzet open met reden. Ontbreekt zo'n totaal, dan geldt de gewone route. Een eerdere tussenversie zocht onder dezelfde presentatiekop. Die raakte bij Ahold de winstregels, en daarom is ze teruggebracht tot de regels vóór het totaal.
  - Blijft in de Batenstaat precies één onafhankelijke, bewezen post over, dan is die de omzet. Dat geldt voor een smal begrip of een bewezen totaal zoals `SalesRevenueServicesNet`, ook als de uitsplitsing van het batentotaal ontbreekt of een onderdeel aanwijst. De omzet doorloopt dezelfde belasting- en brutowinstcontroles. De afleiding blijft dan open.
  - **`_onbewezen()`** (`bedrijfsresultaat.py`) noemt de totalen die het bewijs niet bevestigt:
  - het batentotaal van die staat;
  - het brede `Revenues` (`omzet_totaal` in de koppeltabel), tenzij de rekenrelaties van de groepsstaat het met gewicht +1 in de brutowinst of het bedrijfsresultaat opnemen.

  Wat ontbreekt telt niet, alleen wat bevestigt.
- **`_omzetuitkomst()`** is de ene keuze voor marge, omloop en de toets: eerst de omzet die de Batenstaat bewijst, met de bestaande belasting- en brutowinstcontroles (`_omzetkeuze`). Anders kiest de gewone begripskeuze, zonder de onbewezen totalen.
  - Een rechtstreeks gerapporteerde smalle omzet blijft zo staan.
  - Blijft alleen een onbewezen totaal over, dan blijft de omzet open met de reden.
- **`lasten_met_rente`** leidt alleen af met de omzet die de Batenstaat bewijst.
  - Ontbreekt de uitsplitsing van de lasten, of staat er geen rente in, dan geldt de strategie niet (`NietVanToepassing`, R3-F3). Er is dan geen `KeyError` meer, en levering, omzet en kas blijven.
  - De bedragcontrole van de afleiding dekt altijd de rekenrelaties van winst vóór belasting, het batentotaal en het lastentotaal, ook als het batentotaal zelf de omzet is. De afleiding slaat dat bewijs dus niet over.
- **Vervallen.** De productasregel en de koppelregel `productassen`. ExxonMobil valt nu onder de algemene regel voor het batentotaal.

## Proeven

Bedragen in miljoenen USD, 2025. De varianten zijn bewerkte kopieën van de opgehaalde SEC-leveringen: de instantie, de reken- en presentatierelaties en Companyfacts.

| Proef | Omzet | Resultaat | Omloop |
|---|---:|---:|---:|
| ExxonMobil, volledige levering | open | open | open |
| ExxonMobil zonder `_cal.xml` / zonder `_pre.xml` | open | open | open |
| ExxonMobil zonder de rekenboog winst vóór belasting → `Revenues` / → `CostsAndExpenses` | open | open | open |
| Echte Chevron | 184.432 | 16.674 (9,04%) | 72,47 |
| Chevron, contractomzet → `SalesRevenueGoodsNet` | 184.432 | 16.674 | 72,47 |
| Chevron, alle 8 deelverzamelingen van de drie batenbogen onder `Revenues` (contractomzet, f-84, f-87) | 184.432 | alleen met alle drie 16.674, anders open | 72,47 |
| Stuurbericht 31 (f-87 → `RevenueNotFromContract…`), alle 8 deelverzamelingen van de batenbogen | open | open | open |
| f-84 (3.000) → `SalesRevenueGoodsNet`, met en zonder de boog naar f-87 (1.599) | open | open | open |
| Contractomzet 184.432 sluitend = `SalesRevenueGoodsNet` 150.000 + `SalesRevenueServicesNet` 34.432 (R6-F1) | 184.432 | open (presentatietoets: de onderregels staan tussen de baten) | 72,47 |
| Idem, zonder de drie bogen vanaf `Revenues` | 184.432 | open | 72,47 |
| Idem, met f-87 als `RevenueNotFromContract…`, met en zonder de bogen vanaf `Revenues` | open | open | open |
| Chevron zonder de rekenbogen onder `CostsAndExpenses` | 184.432 | open | 72,47 (kas ongewijzigd) |
| Stuurbericht 31: f-87 → `RevenueNotFromContract…`, ook met eigen batentotaal | open | open | open |
| `ExplorationExpense`, f-111, of f-111 en f-114 → onbekend eigen begrip | 184.432 | open | 72,47 |

Bij de ExxonMobil-varianten zonder relaties luidt de omzetreden: "De rekenrelaties van de groepsstaat bevestigen us-gaap:Revenues niet als netto-omzet in de brutowinst of het bedrijfsresultaat. Het begrip kan ook overige baten omvatten."

Geconstrueerde staten (test of kladscript buiten Git):

| Proef | Omzet | Resultaat |
|---|---|---|
| Contractomzet 100 = goederen 70 + `ext:Diensten` 30 of `SalesRevenueServicesNet` 30 (R3-F2) | 100 | — |
| `Revenues` 103 met alleen de contractomzet 100 als deel (R4-F1) | 100 | open |
| Idem, met daarnaast `RevenueNotFromContract…` als getoonde batenregel zonder rekenboog (R5-F1) | open | open |
| Idem, met contractomzet = goederen 70 + diensten 30 als getoonde, sluitende onderregels (R6-F1) | 100 | — |
| Contractomzet 100 = goederen 70 + diensten 30, als standaardbegrip of eigen begrip (R9-F1) | 100 | — |
| Goederen- of dienstenomzet 100 = contractomzet 90 + overige omzet 10 (standaard of eigen), zonder bogen vanaf het batentotaal (R7–R9) | 100 | — |
| Idem, ook zonder rekenrelatie van winst vóór belasting (geen Batenstaat) | nooit 90; open met reden als geen omzetbegrip overblijft | — |
| Contractomzet 100 = goederen 90 + overige 10, met apart `SalesRevenueServicesNet` 5 vóór `Revenues` 105, zonder bogen vanaf het totaal en vanaf winst vóór belasting | open | — |
| Idem zonder de aparte 5 | 100 | — |
| Onbekend rentebegrip en onbekende kostenpost | 100 | open |
| Daarnaast `…IncludingAssessedTax` 100 | open (verkoopbelasting) | open, dus ook ROCE |
| Overige batenpost 8 met daaronder 7 `RevenueNotFromContract…` | open, met die post | open |
| `Revenues` als batentotaal zonder uitsplitsing, ook zonder lastenuitsplitsing | open | open, zonder fout |

`test_operationele_posten.py` volgt dezelfde route als de bouw (`_invoer` → `_omzetuitkomst` en de strategie). In `test_verdienkracht.py::test_roce_uit_xbrl_zonder_schuld_of_kas` gebruikt het testgeval nu contractomzet in plaats van `Revenues`. Dat geval had geen rekenrelaties, en het brede begrip vraagt nu bevestiging. De toets zelf (ROCE, correcties) is ongewijzigd.

## Weergave (R1-F4)

- **Voorbehoud bij ROCE.** Leidt AIMM het resultaat af met weglating van baten, dan staat bij de ROCE-kaart: "In 2021–2025 laat het afgeleide bedrijfsresultaat alle baten buiten de netto-omzet weg, ook een resultaat uit deelnemingen. Het aangewende kapitaal kan die deelnemingen wel bevatten. De ROCE is daardoor beperkt vergelijkbaar met die van een bedrijf dat dezelfde activiteiten zelf uitvoert." Dit staat in `analyse.kapitaal.voorbehoud` en wordt getoond in `rendement.tsx`.
- **Overgang gerapporteerd ↔ afgeleid.** Die markeert AIMM nu ook als breuk bij `kapitaal.rendement` en `kapitaal.marge`, naast de margekaart. Dat raakt de ROCE-grafiek, de breukuitleg per maat en het voorbehoud in de kerncijfers. Geen echte levering heeft zo'n overgang. In geheugen is daarom bij Shell 2023 op "gerapporteerd" gezet: 2023 en 2024 krijgen dan de uitleg bij marge en ROCE.
- **Bronverantwoording.** Bij de cijfers staat "afgeleid volgens AIMM". Daarbij staan de weggelaten baten met hun bedrag, de berekening vanuit de netto-omzet en de tegenproef vanuit de winst vóór belasting.

## Oude en nieuwe omzet en ROCE

**Gedeelde broncache, `sh scripts/vergelijk.sh 77638e5`** (selectie `loop-65`, SHA-256 `6ff48256…`). 20 van de 20 leveringen zijn verwerkt, met 0 bronverzoeken. Alle ondernemingen verschillen in hash door de verhoogde `publicatiekeuze`. Daarnaast verandert inhoudelijk alleen Shell. De omzet van Shell blijft gelijk en geen eerder getoond bedrag valt weg.

| Shell | Bedrijfsresultaat | Marge | ROCE |
|---|---:|---:|---:|
| 2019 | open → 22.946 | open → 6,65% | open (beginbalans ontbreekt) |
| 2020 | open → −25.530 | open → −14,14% | open (beginbalans niet bevestigd) |
| 2021 | open → 22.283 | open → 8,52% | open → 7,25% |
| 2022 | open → 63.109 | open → 16,55% | open → 20,02% |
| 2023 | open → 30.737 | open → 9,71% | open → 9,72% |
| 2024 | open → 29.992 | open → 10,55% | open → 9,94% |
| 2025 | open → 27.582 | open → 10,33% | open → 9,50% |

Bij ASML (2023–2025) en GPC (2010–2014) staat alleen een reden `onderbouwing.omzet` in opgaven waarvan de omzet al open was. Er veranderen daar geen bedragen.

**Chevron en ExxonMobil staan niet in de gedeelde cache.** Daarom is de vergelijking gedraaid op SEC-leveringen die op 21 december 2026 via `ophalen.Sec` zijn opgehaald: Companyfacts, de indieningen en de bijlagen van alle 10-K's. Die bestanden staan buiten Git en buiten de cache. Bedragen in miljoenen USD.

| Onderneming | Jaar | Omzet | Bedrijfsresultaat | ROCE | Omloop |
|---|---|---:|---:|---:|---:|
| Chevron | 2020 | open → 94.471 | open → −6.097 | open → −2,85% | open → 44,09 |
| Chevron | 2021 | open → 155.606 | open → 16.180 | open → 7,52% | open → 72,32 |
| Chevron | 2022 | open → 235.717 | open → 39.950 | open → 18,32% | open → 108,07 |
| Chevron | 2023 | open → 196.913 | open → 26.229 | open → 11,58% | open → 86,96 |
| Chevron | 2024 | open → 193.414 | open → 18.917 | open → 8,45% | open → 86,39 |
| Chevron | 2025 | open → 184.432 | open → 16.674 | open → 6,55% | open → 72,47 |
| ExxonMobil | 2020 | **181.502 → open** | open | open | open |
| ExxonMobil | 2021 | **285.640 → open** | open | open | open |
| ExxonMobil | 2022 | **413.680 → open** | open | open | **142,08 → open** |
| ExxonMobil | 2023 | **344.582 → open** | open | open | **112,79 → open** |
| ExxonMobil | 2024 | **349.585 → open** | open | open | **100,72 → open** |
| ExxonMobil | 2025 | **332.238 → open** | open | open | **87,45 → open** |

De vetgedrukte bedragen bij ExxonMobil vallen weg. Dat waren de totale baten, inclusief het deelnemingsresultaat en de overige baten, getoond als omzet.

**Na R3–R9.** R4 tot en met R9 veranderen niets op de gedeelde cache. Op de gedeelde cache verschilt ten opzichte van R2 alleen Alphabet (2013–2015). De publicatie `0001652044-16-000012` heeft geen bijlagen in de levering. Ze bevestigt `Revenues` daarom niet meer en telt niet meer mee als bevestigende opgave. De getoonde omzet en de analyse blijven gelijk. Chevron 2018–2025 en ExxonMobil 2017–2025 zijn gelijk aan R2.

Buiten de tabel hierboven:
- **Chevron 2018 en 2019** krijgen een afgeleid resultaat: 14.446 en 100 met tegenproef, uit de 10-K's over 2020 en 2021.
- **ExxonMobil 2017–2019** krijgen omzet uit `RevenueFromContractWithCustomerExcludingAssessedTax`: 237.162, 279.332 en 255.583. Het resultaat blijft open.
- **ExxonMobil 2016: 200.628 → open.** In `0000034088-19-000010` toont de groepsstaat de omzetregel als eigen begrip `xom:SalesAndOtherOperatingRevenueIncludingSalesBasedTaxes` (200.628) binnen `xom:TotalRevenuesAndOtherIncome` (208.114). `us-gaap:Revenues` 200.628 staat alleen in de geografische toelichting (`…ScheduleOfGeographicSalesAndOtherOperatingRevenueDetails`), zonder rekenrelatie. Er is dus geen XBRL-bewijs dat `Revenues` netto-omzet is; alleen het bedrag is gelijk. R2.htm kon ik niet openen: SEC weigerde de opvraag (403). Een extra download valt buiten de opdracht. De eigenaar stelt dat 200.628 werkelijk omzet was. Dat behouden kan alleen met een gelijk-bedrag-regel of door de eigen omzetregel te erkennen. Beide strijden met eerdere stuurberichten, dus dit ligt bij de Supervisor.

## Wat onzeker blijft

- **R1-F2, eigen baten naast de netto-omzet.** Een eigen post naast de standaard-netto-omzet in de totale baten van een SEC-indiening telt als overige baten. SEC-indieningen hebben geen verankering. Bij de echte Chevron zijn f-84 en f-87 zulke posten.

  De eigenaar heeft bepaald dat het bewijs voor de omzet zelf de vraag is, niet de aard van elke uitgesloten post. Een eigen post die in werkelijkheid omzet is, valt dus nog steeds stil weg. Strikter kan alleen met een regel die de echte Chevron open laat, of met een zoektocht naar gelijke bedragen elders. Bij Chevron is `cvx:EquityMethodInvestmentIncome` 3.000 gelijk aan `us-gaap:IncomeLossFromEquityMethodInvestments`, maar een gelijk bedrag bewijst de betekenis niet.

  Dit conflict tussen R1-F2 en het stuurbericht ligt bij de Supervisor.
- **Breed `Revenues` zonder bevestiging.** Een onderneming die het brede begrip als enige omzet rapporteert, zonder brutowinst of bedrijfsresultaat in de rekenrelaties van de groepsstaat, krijgt geen omzet uit dat begrip. Dat geldt ook als het werkelijk netto-omzet is. In `loop-65` raakt dit alleen de Alphabet-opgave zonder bijlagen.
- **Afgeleid resultaat bij getoonde onderregels van de omzet.** Toont de groepsstaat de sluitende onderverdeling van de contractomzet tussen de baten, dan blijven omzet en omloop staan, maar weigert de presentatietoets van de afleiding die extra regels. Het resultaat blijft dan open. De eenvoudigste verruiming is dat de presentatietoets onderdelen van de omzet overslaat; dat valt buiten deze herstelronde.
- **Batentotaal dat volledig omzet is.** Een batentotaal zonder uitsplitsing onder het brede begrip blijft open, ook als er geen overige baten zijn.
- **Uitgesloten US-GAAP-lasten.** De lijst bevat alleen wat met bronbewijs is gezien. Andere rente- of pensioenbegrippen laten het resultaat open; de omzet blijft dan staan.
- **Namen in de Shell-zin.** Voor standaardbegrippen levert de lezer geen naam. De zin noemt dan het begrip zelf.
- **Geen browserproef.** In deze stap is de weergave niet in de browser gecontroleerd. De TypeScript-typecontrole is wel geslaagd.
