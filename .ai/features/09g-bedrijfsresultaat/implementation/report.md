# Bouwverslag 09g · Bedrijfsresultaat afleiden als de lasten ook rente bevatten

Startcommit `77638e5` (spec SHA-256 `2b4d9307…`). Werkmap `delivery/run-666-09g-bedrijfsresultaat`.
Dit verslag beschrijft alleen wat deze bouwstap deed en mat.

## Uitkomst in het kort

| Acceptatiepunt (2025) | Uitkomst van de bouw |
|---|---|
| 1 · Shell | 27.582 afgeleid, marge 10,33%, ROCE 9,50%, omloop 91,95 per 100, kas na investeringen 23.916 (ongewijzigd) |
| 2 · Chevron | 16.674 afgeleid, marge 9,04% op 184.432 omzet |
| 3 · ExxonMobil | 2020–2025 (ook 2022 en 2025) open voor netto-omzet, bedrijfsresultaat, marge, ROCE en omloop. 332.238 verschijnt niet meer als omzet. Herkomst: "De groepsstaat onderscheidt omzet en overige baten onder us-gaap:Revenues alleen via eigen leden op de productas. De groepsdekking van de netto-omzet is onzeker." |
| 4 · Ahold Delhaize | 3.542 gerapporteerd (ongewijzigd) |
| 5 · vergelijking | zie *Oude en nieuwe omzet en ROCE* |

Ook de bronproeftabel klopt: Shell 2024 29.992, Chevron 2023 26.229 (met −(−1.095)) en Chevron 2024 18.917.
`sh scripts/check.sh`: 63 backendtests geslaagd, frontend-typecontrole geslaagd. `sh scripts/architectuur.sh`: A1–A5 elk 0.
`normalisatie.PUBLICATIEKEUZE` gaat van 70 naar 71.

## Wat er veranderde, per beslissing

- **Koppeltabellen** (`ifrs.json`, `us-gaap.json`). Per grondslag één groep `lasten_met_rente` met
  - de winst vóór belasting;
  - het lastentotaal (`ifrs-full:OperatingExpense`, `us-gaap:CostsAndExpenses`);
  - de uitgesloten lasten. Dat zijn de rente en, onder US GAAP, de pensioen- en uitkeringskosten buiten de diensttijd (ASC 715-20-45-3A);
  - de erkende bedrijfskosten.

  US GAAP krijgt daarnaast `productassen`. De begrippen die al elders in de tabel stonden (`InterestExpenseDebt`, `DepreciationDepletionAndAmortization`), staan er nu onder een naam en worden daarmee hergebruikt. Hun betekenis in de bestaande groepen blijft gelijk.
- **Strategie `lasten_met_rente`.** Deze is nu één tabelgestuurde strategie voor IFRS en US GAAP. Ze vervangt de oude IFRS-route, die de overige baten via de verankering wilde indelen (09d). De strategie:
  - laat alle baten naast de netto-omzet volledig buiten de berekening, met hun eigen teken;
  - rekent beide routes uit en vraagt dat ze binnen de som van de bronmarges gelijk zijn;
  - laat het bedrag open met reden als het lastentotaal een post bevat die geen erkende bedrijfskost is;
  - doet hetzelfde als een batenpost volgens de ESEF-verankering bij de omzet hoort;
  - doet hetzelfde bij een tweede standaardpost die omzet kan zijn (zie *Tegenproef van de monitor*).
- **Omzetkeuze** (`bedrijfsresultaat._omzet`). Het omzetbegrip dat de afleiding als volledige netto-omzet bevestigt, gaat voor op bredere baten. Bij Chevron is dat `RevenueFromContractWithCustomerExcludingAssessedTax` en niet `Revenues` 189.031. Daardoor gebruiken afleiding, marge en omloop dezelfde netto-omzet.
- **Hulpregel `omzet_via_eigen_leden`.** Deze regel staat in `resultatenrekening.py` en wordt gedeeld door de omzetkeuze en de strategie. De regel geldt als de groepsstaat een omzetbegrip alleen via eigen (niet-standaard) leden op de productas uitsplitst. Netto-omzet en bedrijfsresultaat blijven dan open. Met alleen standaardleden, zoals Apple met `ProductMember` en `ServiceMember`, blijft het totaal gewoon de netto-omzet.
- **Reden van een open omzet.** Die staat in `onderbouwing.omzet`. Zo toont de jaarrij via Herkomst de inhoudelijke reden in plaats van "Bedrag, periode of valuta … onzeker".
- **Analyse** (`analyse/ondernemingen.py`). Een overgang tussen gerapporteerd en afgeleid bedrijfsresultaat in opeenvolgende jaren komt als breuk bij de marge.
- **Rapportage** (`bronverantwoording.tsx`). Bij de cijfers staat "afgeleid volgens AIMM". De vaste zes-posities-formule voor Shell is vervangen door een algemene weergave met drie regels:
  - "Geen afzonderlijk bedrijfsresultaat gerapporteerd. AIMM laat in ‹jaar› ‹post› van ‹bedrag› miljoen ‹valuta› … buiten de berekening.";
  - de berekening vanuit de netto-omzet;
  - de tegenproef vanuit de winst vóór belasting.
- **Documentatie.** De definitie in `docs/theorie/ondernemingen/doel-en-gegevens.md` en de roadmap zijn bijgewerkt. De verouderde regelverwijzing in de roadmap (L99) wijst nu naar L80.
- **Test.** `test_operationele_posten.py` volgt nu de herziening van 09d: zonder verankering wordt de batenpost weggelaten. Het bestand bevat drie kleine gevallen:
  - een US-GAAP-staat van het type Chevron;
  - de tegenproef van de monitor;
  - het type ExxonMobil met eigen leden op de productas, plus de tegenhanger met standaardleden.

## Oude en nieuwe omzet en ROCE

**Gedeelde broncache, `sh scripts/vergelijk.sh 77638e5`** (selectie `loop-65`, SHA-256 `6ff48256…`).
- 20 van de 20 leveringen verwerkt, 0 bronverzoeken.
- 135 van 140 onderdelen zijn gelijk.

Alleen Shell verandert in bedragen. De omzet van Shell blijft gelijk en geen eerder getoond bedrag valt weg.

| Shell | Bedrijfsresultaat | Marge | ROCE |
|---|---:|---:|---:|
| 2019 | open → 22.946 | open → 6,65% | open (beginbalans ontbreekt) |
| 2020 | open → −25.530 | open → −14,14% | open (beginbalans niet bevestigd) |
| 2021 | open → 22.283 | open → 8,52% | open → 7,25% |
| 2022 | open → 63.109 | open → 16,55% | open → 20,02% |
| 2023 | open → 30.737 | open → 9,71% | open → 9,72% |
| 2024 | open → 29.992 | open → 10,55% | open → 9,94% |
| 2025 | open → 27.582 | open → 10,33% | open → 9,50% |

Bij ASML (2023–2025) en GPC (2010–2014) ziet de vergelijking alleen de nieuwe reden `onderbouwing.omzet` in opgaven waarvan de omzet al open was. Er veranderen daar geen bedragen.

**Chevron en ExxonMobil staan niet in de gedeelde cache.** Daarom is dezelfde vergelijking (oude code `77638e5` tegenover de werkmap) gedraaid op SEC-leveringen die op 21 december 2026 via `ophalen.Sec` zijn opgehaald. Het gaat om Companyfacts, de indieningen en de bijlagen van alle 10-K's. Die bestanden staan alleen in `/tmp`, buiten Git en buiten de cache. Bedragen in miljoenen USD.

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

Bij Chevron was de omzet eerder open omdat `Revenues` (189.031) en de contractomzet (184.432) elkaar tegenspraken. De vetgedrukte bedragen bij ExxonMobil vallen weg. Dat waren de totale baten, inclusief het deelnemingsresultaat en de overige baten, getoond als omzet. Reden in Herkomst: "De groepsstaat onderscheidt omzet en overige baten onder us-gaap:Revenues alleen via eigen leden op de productas. De groepsdekking van de netto-omzet is onzeker." ExxonMobil 2018–2019 bleef open, nu ook met de reden dat de lasten eigen kostenbegrippen bevatten.

## Tegenproef van de monitor

De monitor bewerkte een kopie van Chevron 2025. De batenpost `cvx:NonoperatingIncome` (1.599) werd in de instantie, de reken- en presentatierelaties en Companyfacts vervangen door `us-gaap:RevenueNotFromContractWithCustomerExcludingInterestIncome`.

De eerste bouw toonde daarbij 184.432 omzet en 16.674 resultaat. Die trok de omzet buiten ASC 606 dus af als overige baten. De oorzaak: de controle wees alleen posten af die zelf een omzetbegrip zijn of daaraan verankerd zijn.

Het herstel zit in dezelfde controle (`buiten_omzet`). Naast de netto-omzet mag een standaardbegrip alleen wegvallen als de koppeltabel het indeelt en het geen omzet is. Een eigen begrip blijft, zoals bij Chevron en Shell, alleen via rekenrelaties of verankering herkenbaar.

Op dezelfde bewerkte kopie blijven 2023–2025 nu open:
- resultaat: "De baten bevatten naast …RevenueFromContractWithCustomerExcludingAssessedTax ook …RevenueNotFromContractWithCustomerExcludingInterestIncome. Of … de volledige bedrijfsomzet dekt, is onzeker.";
- omzet: "Geconsolideerde netto-omzet ontbreekt of is tegenstrijdig."

De echte Chevron-cijfers blijven gelijk (tabel hierboven). De kleinste versie van dit geval staat in de unittest.

## Wat onzeker blijft

- **De grens met eigen leden op de productas.** Een uitgever die zijn echte productomzet alleen met eigen leden op de productas uitsplitst, verliest de netto-omzet. In `loop-65` toont alleen Apple de productas in de winststaat, met standaardleden. Daar verandert niets. Bredere uitgevers zijn niet getoetst.
- **Eigen batenposten in SEC-indieningen.** Die hebben geen verankering, zoals bij Chevron. Een eigen post die in werkelijkheid omzet is, telt dan als overige baten. De rekenrelaties sluiten in dat geval ook.
- **Lijst van uitgesloten US-GAAP-lasten.** Die bevat alleen wat met bronbewijs is gezien: `InterestExpense`, `InterestExpenseNonoperating`, `InterestExpenseDebt` en `NetPeriodicDefinedBenefitsExpenseReversalOfExpenseExcludingServiceCostComponent`. Andere rente- of pensioenbegrippen laten het resultaat open met de reden dat het geen erkende bedrijfskost is.
- **Namen in de Shell-zin.** Voor standaardbegrippen levert de lezer geen naam. De zin noemt dan het begrip, bijvoorbeeld `ifrs-full:ShareOfProfitLoss…`. Eigen begrippen krijgen hun naam uit de publicatie ("Interest And Other Income").
- **Geen browserproef.** In deze stap is de weergave niet in de browser gecontroleerd. De TypeScript-typecontrole is wel geslaagd.
