# Bouwverslag: Groeit de winst mee met de omzet?

## Resultaat

**Verdienkracht** heeft bij een reguliere onderneming een nieuwe kaart, direct onder de kerncijfers. Zij toont de groei
van omzet, bedrijfsresultaat, groepswinst en verwaterde winst per aandeel over dezelfde jaren, het verloop per jaar,
**Wat vaststaat**, de grenzen, **Bekijk bedragen** en **Herkomst**. Het cijferpakket en de opdracht voor een specialist
bevatten dezelfde uitkomsten als tekst.

- **Winst per aandeel** (`normalisatie/winstreeks.py`): uit maximaal elf jaarverslagen, los van koers en notering. De
  aandelenbasis volgt uit de verslagen: alle gedeelde jaren bewijzen samen dat zij gelijk bleef, of dat een splitsing die
  het latere verslag met een XBRL-standaardbegrip meldt haar veranderde. Anders blijft alleen die vergelijking open, met de
  reden. **Prijs** houdt zijn eigen zes verslagen.
- **Groei** (`analyse/groei.py`): één vergelijking met het beginjaar levert de groei én elk punt van het verloop. Zij
  beslist over percentage, woorden bij verlies, status, `≈`, "beperkt vergelijkbaar" en open. Rapportage toont dat.
- **Boekjaar van 53 weken**: het voorbehoud met beide lengtes staat ook bij de omzetgroei per jaar en over de periode en
  bij de tegel **Kas na leases en rente**.

## Herstel: één verslag of één gelijk bedrag bewijst niet genoeg

De eerste versie nam aan dat het eigen verslag, of één gelijk afgerond bedrag, de winst per aandeel en haar aandelenbasis
afdoende bewijst. Die aanname besliste op vier plaatsen:

| Plaats | Wat er misging | Nu |
|---|---|---|
| `Winsten.stap` in `historie.py` | Elk gelijk bedrag bewees dezelfde basis, ook 0,01 naast een ander jaar dat halveerde | `Winsten.bewezen`: elke andere verklaring moet met een passend bedrag in strijd zijn |
| `_splitsingen` in `winstreeks.py` | Een gemelde splitsing telde alleen na een geconstateerd verschil | Zij wordt bij elke overgang getoetst. Bevestigen noch uitsluiten de bedragen haar, dan blijft de basis onzeker |
| Keuze van het verslag in `winstreeks.py` | Een eigen verslag zonder bruikbaar bedrag hield latere opgaven tegen | `Winsten.bruikbaar`: het eerste latere verslag met een bruikbaar bedrag telt, met zijn eigen herkomst. Een mogelijke schaalfout tussen twee verslagen blijft open |
| `groei.py` en `groei.tsx` | De onzekere basis verviel bij het bewaren, en de uitleg gold zonder voorbehoud | Analyse bewaart haar per bedrag. Het scherm en het cijferpakket tonen "aandelenbasis onzeker", met de reden bij **Bekijk bedragen** |

- **Splitsingsproef uit de review**: 1,00 USD over 2021 wordt 0,50 USD. Naar 0,75 USD in 2025 is dat +50%, niet −25%.
- **Alphabet, tien jaar**: 27,85 en 18 USD uit de 10-K over 2018 worden 1,3925 en 0,90 USD. De winst per aandeel groeit van
  2016 naar 2025 met +676,3%, de omzet met +346,2%. **Herkomst** noemt het verslag over 2018 en de splitsing van 20 voor 1.
- **Air Liquide**: 5,42 EUR over 2021 draagt "aandelenbasis onzeker" met de reden dat het verslag over 2022 4,92 EUR noemt.
- **Geen verlies**: over de 33 ondernemingen in de broncache verandert de reeks alleen bij Alphabet (2016 en 2017) en Sampo (2022, een
  verzekeraar zonder deze kaart). Herziene jaren, zoals Ford 2017, blijven vergelijkbaar.
- **Prijs** deelt `Winsten.stap`. De uitkomst van die regel en de gekozen bedragen zijn voor al deze ondernemingen gelijk gebleven,
  met en zonder de gemelde splitsingen. De koersen zelf staan niet in de broncache.

## Besluit van Erwin: groepswinst Disney

De spec sprak zichzelf tegen. De tabel in de bronproef noemde +199,7%, de regel onder "Vergelijkbaar" laat een wissel
tussen voortgezette activiteiten en de hele groep open. Erwin koos de regel. De kaart toont 3.553 (2022) en 10.648 (2026)
miljoen USD, "open" en de reden. De code kent hiervoor geen uitzondering.

## Bewijs

Schermproef in de eigen testomgeving, op leveringen uit de broncache, vijf jaar:

| Onderneming | Periode | Omzet | Bedrijfsresultaat | Groepswinst | Winst per aandeel |
|---|---|---:|---:|---:|---:|
| Ahold Delhaize | 2021 → 2025 | +22,2% | +6,7% | +0,8% | +15,2% |
| Shell | 2021 → 2025 | +2,1% | +23,8% | −12,2% | +16,7% |
| Alphabet | 2021 → 2025 | +56,4% | +63,9% | +73,8% | +92,7% |
| Netflix | 2021 → 2025 | +52,1% | +115,1% | +114,6% | +125,1% |
| Disney | 2022 → 2026 | +23,7% | +130,2% | open | +227,3% |
| ASML | 2021 → 2025 | +75,5% | +71,1% | +66,5% | +75,7% |
| Sligro | 2021 → 2024 | +52,3% | ≈ +72,0% | ≈ +20,0% | ≈ +20,0% |
| Micron | 2022 → 2026 | +333,0% | +923,9% | open | +859,1% |

- Dit zijn de uitkomsten uit de bronproef.
- **Ahold, tien jaar**: alle reeksen beginnen in 2020. Dat jaar telt 53 weken, dus de groei is beperkt vergelijkbaar.
- **Netflix, tien jaar**: 0,43 wordt 0,043 USD; de groei is ≈ +5.783,7%. **Herkomst** toont het gemelde bedrag en de
  splitsing van 10 voor 1 uit de 10-K over 2025.
- **Disney**: "beperkt vergelijkbaar" staat bij +23,7%, bij +8,4% en in de kastegel, met 52 en 53 weken.
- **Verlies in het beginjaar**: Airbus toont over tien jaar "van verlies naar winst" met beide bedragen, zonder percentage.
- **Smal scherm** (360 px): de pagina loopt niet over; het verloop schuift binnen zijn eigen kader.
- **Bank of America** krijgt de kaart niet.
- **Bestaande cijfers**: `sh scripts/vergelijk.sh 45b8200` toonde bij de eerste versie voor de twintig ondernemingen van de
  standaardlijst, naast de versienummers, alleen toevoegingen. Het herstel wijzigt daarna, volgens `vergelijk.sh d8b3eb4`,
  alleen de nieuwe reeks en de nieuwe kaart. Dat script vergelijkt jaarcijfers en Verdienkracht, niet de uitkomst van Prijs.
  Voor Prijs zijn de gebruikte verslagen gelijk en slagen de bestaande tests.
- `check.sh` (282 tests en de types), `architectuur.sh` (geen schendingen) en `opslagcontrole.sh` (35 van 35 leveringen)
  zijn groen op de herstelde versie.

`backend/tests/test_groei.py` bewaakt de aandelenbasis uit de jaarverslagen, ook bij een afgerond gelijk bedrag, en verlies, valuta en winstbasis in het
begin- of eindjaar.

## Wat onzeker blijft

- **Bonusaandelen onder IFRS.** AIMM kent daar geen standaardbegrip voor de verhouding. Bij Air Liquide en Iberdrola
  blijft de groei van de winst per aandeel open, met de afwijkende bedragen in de reden.
- **Kleine bedragen zonder ander signaal.** Is het enige gedeelde bedrag gelijk maar grof afgerond, en meldt het verslag geen
  splitsing, dan geldt de basis als gelijk. Een niet gemeld bonusaandeel kan dan onopgemerkt blijven.
- **NextEra.** In geen van de tien jaren staat de netto-omzet vast; de kaart toont alleen die reden.
- **Afronding.** De eenheid voor `≈` volgt uit de nullen waarop de bedragen van een jaar eindigen. Het XBRL-kenmerk
  `decimals` is preciezer, maar staat niet in de jaarcijfers.
- **Twee valuta's.** In de doorgerekende ondernemingen kwam geen periode met twee valuta's voor. Die regel rust op de test.

De bouw gaf geen conflict met de architectuur.

<!-- promptmanager-loop-run-trace run=755 -->
## Runspoor AIMM #160

Dit runspoor vat het opgeslagen bewijs van AIMM #160 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #160
- Keten: `Implementation`
- Branch: `delivery/run-755-groei-van-omzet-tot-winst` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `85b92bf7fc81`, spec `bfa50170ec6e`

### Release

- Releasecommit: `7f982bc1ea38`
- Mergecommit: `7497892ddd97`
- Gedeployde commit: `7497892ddd97`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `85b92bf7fc81`, spec `bfa50170ec6e`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `85b92bf7fc81`, spec `bfa50170ec6e`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `85b92bf7fc81`, spec `bfa50170ec6e`
- Eerdere controlerondes: 2

### Hoofdbranch

- Hoofdbranch `5fb47f4bc7cd` samengevoegd vóór de review: merge `c772ec1025d8`
- Controles op het samengevoegde resultaat (item #12951): uitkomst green

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `f3e5572931f7`, spec `bfa50170ec6e`, bevindingen: 3
  - hoog: Eén gelijk afgerond vergelijkingsbedrag verhindert onderzoek naar een gemelde splitsing, waardoor een vijfjaarsproef met een bijna winstloos 2023 (voor en na splitsing afgerond 0,01 USD), een in 2025 gemelde splitsing van twee voor één en een herzien bedrag over 2024 van 1,00 naar 0,50 USD bij 1,00…
  - hoog: De nieuwe tienjaarsreeks geeft een eigen verslag zonder bruikbaar bedrag voorrang boven latere XBRL-opgaven, waardoor Alphabet over 2016 en 2017 open blijft terwijl de opgeslagen 10-K over 2018 (0001652044-19-000004) respectievelijk 27,85 en 18 USD meldt en een tegenproef met die opgaven via de bev…
  - middel: Bekijk bedragen verklaart zonder voorbehoud dat de winst per aandeel op de basis van het laatste jaarverslag staat, terwijl bij Air Liquide het getoonde bedrag van 5,42 EUR over 2021 al in het verslag over 2022 als 4,92 EUR terugkomt en de analyse de onverklaarde basiswissel wel gebruikt om de verg…
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `85b92bf7fc81`, spec `bfa50170ec6e`, bevindingen: geen bevindingen

### Acceptatieproeven

- Versie `7f982bc1ea38`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-24 03:24:06: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
