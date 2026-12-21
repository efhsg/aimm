# Bouwverslag 09g · Bedrijfsresultaat afleiden als de lasten ook rente bevatten

Startcommit `77638e5` (spec SHA-256 `2b4d9307…`). Werkmap `delivery/run-666-09g-bedrijfsresultaat`.
Dit verslag beschrijft alleen wat deze bouwstap deed en mat.

## Uitkomst in het kort

| Acceptatiepunt (2025) | Uitkomst van de bouw |
|---|---|
| 1 · Shell | 27.582 afgeleid, marge 10,33%, ROCE 9,50%, omloop 91,95 per 100, kas na investeringen 23.916 (ongewijzigd). Bij ROCE staat de beperking door deelnemingen. |
| 2 · Chevron | 16.674 afgeleid, marge 9,04% op 184.432 omzet |
| 3 · ExxonMobil | 2020–2025 open voor netto-omzet, bedrijfsresultaat, marge, ROCE en omloop. 332.238 verschijnt niet als omzet. Herkomst: "De groepsstaat onderscheidt omzet en overige baten onder us-gaap:Revenues alleen via eigen leden op de productas. De groepsdekking van de netto-omzet is onzeker." |
| 4 · Ahold Delhaize | 3.542 gerapporteerd (ongewijzigd) |
| 5 · vergelijking | zie *Oude en nieuwe omzet en ROCE* |

Ook de bronproeftabel klopt: Shell 2024 29.992, Chevron 2023 26.229 en Chevron 2024 18.917.
`sh scripts/check.sh`: 63 backendtests geslaagd, frontend-typecontrole geslaagd. `sh scripts/architectuur.sh`: geen schendingen.
`normalisatie.PUBLICATIEKEUZE` gaat van 70 naar 71.

## Eén beslissing over de netto-omzet

De vorige versie had twee beslissers over de omzet: de strategie en de omzetkeuze. Ze konden elkaar tegenspreken (R1-F1). Ook mochten sluitende sommen en de vorm van de staat de omzet bewijzen (R1-F1 tot en met R1-F3). Nu valt de beslissing één keer, vóór de toets van de lasten.

- **`batenstaat()`** in `resultatenrekening.py` leest de groepsstaat met winst vóór belasting = totale baten − totale lasten (met rente in de lasten). Het levert een `Batenstaat` met de netto-omzet, de overige baten, of de reden waarom de omzet open blijft. `_invoer` legt die uitkomst vast op `Invoer.baten`.
- **`_omzet`** (marge en omloop) en de strategie **`lasten_met_rente`** gebruiken allebei die ene uitkomst. De strategie toetst daarna alleen nog de lasten, de presentatie en de twee routes. Een onzekere kostenpost laat dus alleen het bedrijfsresultaat open; de zelfstandig bewezen omzet blijft.
- **Bewijs voor de omzet.** Naast de netto-omzet mag in de totale baten geen post staan die omzet kan zijn: een omzetbegrip, een eigen post die de ESEF-verankering aan omzet koppelt, of een standaardbegrip dat de koppeltabel niet buiten de omzet plaatst. Volgens het stuurbericht van de eigenaar hoeft de aard van een uitgesloten eigen post niet bekend te zijn (zie *Wat onzeker blijft*).
- **Productas (R1-F3).** De regel geldt alleen als omzet en overige baten onder één begrip staan, zonder afzonderlijke uitsplitsing van de baten, zoals bij ExxonMobil. Rapporteert de staat de netto-omzet afzonderlijk, dan maakt een eigen productlid haar niet onzeker. De presentatietoets leest de regels vanaf de netto-omzet, zodat koppen, assen en leden van de tabel de uitsplitsing niet verstoren.

## Varianten op de echte Chevron 2025

Bewerkte kopieën van de SEC-levering van Chevron. Het gaat om de instantie, de reken- en presentatierelaties en Companyfacts van `0000093410-26-000078`.

| Variant | Omzet | Bedrijfsresultaat | Marge | Omloop |
|---|---:|---:|---:|---:|
| Echte Chevron | 184.432 | 16.674 | 9,04% | 72,47 |
| Contractomzet → `SalesRevenueGoodsNet` | 184.432 | 16.674 | 9,04% | 72,47 |
| Stuurbericht 31: `cvx:NonoperatingIncome` → `RevenueNotFromContractWithCustomerExcludingInterestIncome` | open | open | open | open |
| Idem, met daarnaast een eigen batentotaal in plaats van `us-gaap:Revenues` | open | open | open | open |
| `ExplorationExpense` → onbekende eigen kostenpost | 184.432 | open | open | 72,47 |

De reden bij de twee open varianten luidt: "De baten bevatten naast …RevenueFromContractWithCustomerExcludingAssessedTax ook …RevenueNotFromContractWithCustomerExcludingInterestIncome, dat omzet kan zijn. Of … de volledige bedrijfsomzet dekt, is onzeker."

Het geval met een productlid naast een afzonderlijk gerapporteerde omzet staat als geconstrueerde staat in de test. Omzet 100 en resultaat 20 blijven daar staan; ExxonMobil blijft open.

`test_operationele_posten.py` bevat de kleinste versie van deze gevallen via dezelfde route als de bouw (`_invoer` → `Batenstaat` → `_omzet` en de strategie):
- Chevron-type;
- onbekende kostenpost;
- tweede omzetpost;
- ExxonMobil-type;
- productlid naast afzonderlijke omzet.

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

## Wat onzeker blijft

- **R1-F2, eigen baten naast de netto-omzet.** Een eigen post naast de standaard-netto-omzet in de totale baten van een SEC-indiening telt als overige baten. SEC-indieningen hebben geen verankering. Bij de echte Chevron zijn f-84 en f-87 zulke posten.

  De eigenaar heeft bepaald dat het bewijs voor de omzet zelf de vraag is, niet de aard van elke uitgesloten post. Een eigen post die in werkelijkheid omzet is, valt dus nog steeds stil weg. Strikter kan alleen met een regel die de echte Chevron open laat, of met een zoektocht naar gelijke bedragen elders. Bij Chevron is `cvx:EquityMethodInvestmentIncome` 3.000 gelijk aan `us-gaap:IncomeLossFromEquityMethodInvestments`, maar een gelijk bedrag bewijst de betekenis niet.

  Dit conflict tussen R1-F2 en het stuurbericht ligt bij de Supervisor.
- **Eigen leden op de productas.** Een uitgever die omzet en overige baten onder één begrip zet en alleen met eigen productleden uitsplitst, krijgt geen netto-omzet. Dat geldt ook als al die leden in werkelijkheid omzet zijn. In `loop-65` toont alleen Apple de productas in de winststaat, met standaardleden.
- **Uitgesloten US-GAAP-lasten.** De lijst bevat alleen wat met bronbewijs is gezien. Andere rente- of pensioenbegrippen laten het resultaat open; de omzet blijft dan staan.
- **Namen in de Shell-zin.** Voor standaardbegrippen levert de lezer geen naam. De zin noemt dan het begrip zelf.
- **Geen browserproef.** In deze stap is de weergave niet in de browser gecontroleerd. De TypeScript-typecontrole is wel geslaagd.
