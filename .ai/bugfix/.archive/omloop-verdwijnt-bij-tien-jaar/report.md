# Bij 10 jaar verdwijnen bekende reeksen uit de rendementskaart

## Symptoom

Open **Verdienkracht** voor Shell en wissel van **5 jaar** naar **10 jaar**.
Sinds [stap 09g](../../../features/.archive/09g-bedrijfsresultaat/implementation/report.md)
toont de vijfjaarsgrafiek rendement, operationele marge en omloop. Bij tien jaar
blijft alleen de marge over. De legenda noemt nog alle drie. De belegger kan
daardoor moeilijker zien hoe marge en omloop samen het rendement bepalen.

Na Loop #71 op `main` (`a0ea38c`) zijn de analyse-uitkomsten van tien reguliere
ondernemingen uit de bronselectie `loop-65` opnieuw berekend en is de weergavecode
gecontroleerd. Bij **5 jaar** hebben alle tien drie lijnen. De tabel toont wat
bij **10 jaar** overblijft.

| Ondernemingen | Zichtbare lijnen |
|---|---|
| Shell, Ahold Delhaize, Heineken, ASML | Alleen marge |
| TotalEnergies, Airbus | Geen |
| Apple, Alphabet, Nike, Genuine Parts | Alle drie |

## Oorzaak

[Analyse](../../../../backend/aimm/analyse/kerncijfers.py#L139) maakt alleen een
index als de waarde in het eerste getoonde jaar positief is.
[Rapportage](../../../../frontend/app/verdienkracht/rendement.tsx#L173) tekent
alleen geïndexeerde reeksen, terwijl de legenda alle maten noemt.
Bij Shell ontbreekt het gemiddeld aangewend kapitaal in 2019 en 2020.
Bij Airbus en TotalEnergies is bovendien de marge in het eerste jaar negatief.

## Gewenst gedrag

- Houd alle bekende waarden zichtbaar, ook nul en verlies. Laat ontbrekende
  jaren leeg en onderbreek de lijn. Toon de waarden zelf of vermeld voor
  onderling vergeleken indexlijnen één gemeenschappelijk basisjaar.
- Laat kaartkop, formule en legenda aansluiten bij de getoonde gegevens.
  Beperk de legenda tot de getekende reeksen met hun werkelijke begin- en
  eindjaar. Leg dezelfde beperking één keer uit. Gebruik bij één lijn met
  vaststaande waarden een doorgetrokken lijnstijl.
- Behoud de jaarcijfers en de bestaande voorwaarden voor de bijdrage van marge
  en omloop. Een ander basisjaar voor de grafiek verschuift het begin van de
  gekozen periode niet.

De eerdere Shell-proef met alleen omzet op de kaart **Jaarcijfers** is na 09g
vervallen. Die kaart blijft buiten deze reparatie.

## Acceptatie

Wissel in **Verdienkracht** van **5 jaar** naar **10 jaar** en terug.
Bij **5 jaar** blijven de bestaande lijnen en waarden behouden. Bij **10 jaar**
kan de belegger het volgende aflezen.

1. **Shell** — De marge blijft zichtbaar vanaf 2019, inclusief −14,1% in 2020.
   Alleen rendement en omloop ontbreken in 2019–2020. Over 2021–2025 zijn
   beide reeksen afleesbaar, met rendement van 7,3% naar 9,5% en netto-omzet
   per 100 aangewend kapitaal van 85,1 naar 91,9. Er staat geen verdeling van
   de rendementsverandering over 2019–2025.
2. **Ahold Delhaize** — De marge begint in 2020, rendement en omloop in 2021.
3. **Airbus** — De marge loopt van −1,3% in 2020 tot 7,8% in 2025.
   Rendement en omloop zijn alleen zichtbaar voor 2021 en 2022. De legenda
   noemt die jaren in plaats van twee lege eindpunten.

## Reparatie

**Oorzaak.** Analyse koos het eerste jaar van de periode vast als basisjaar van de index.
Ontbrak een maat daar of was die niet positief, dan kreeg ze geen index en tekende
Rapportage haar niet, terwijl de legenda haar met lege eindpunten bleef noemen.

**Herstel.**
- Analyse (`backend/aimm/analyse/kerncijfers.py`, `_ontleding`) kiest één gemeenschappelijk
  basisjaar: het vroegste jaar met de meeste positieve maten. Elke maat die daar positief is,
  krijgt een index over alle bekende jaren, ook vóór het basisjaar en bij nul of verlies.
  Ontbrekende jaren blijven leeg. Nieuw zijn `eerste_jaar` (begin van de periode) en per maat
  `waarden`. `begin`, `eind` en de bijdrage blijven op het eerste en laatste jaar van de periode;
  hun voorwaarden zijn ongewijzigd. Een maat met bekende waarden die in het basisjaar niet
  positief is, krijgt een `index_reden`. `ANALYSEVERSIE` gaat naar 14, zodat opgeslagen
  uitkomsten opnieuw worden berekend.
- Rapportage (`frontend/app/verdienkracht/rendement.tsx`) houdt de x-as op de gekozen periode,
  noemt het basisjaar in kop en aria-label, beperkt de legenda tot getekende lijnen met hun eerste
  en laatste jaar met een waarde, tekent één enkele lijn doorgetrokken en noemt elke beperking
  die voor meer maten in dezelfde jaren geldt één keer.

**Bewijs.** `sh scripts/vergelijk.sh a0379bf` met `AIMM_REKENUITVOER=1` op `loop-65`
(SHA-256 `6ff48256…cdcd`), uitkomsten voor en na vergeleken:
- Alle overige kerncijfers, `begin`/`eind`, ontbrekende jaren, waarschuwingen en de bijdrage
  zijn bij alle ondernemingen en beide perioden gelijk. Bij 5 jaar blijven basisjaar en index gelijk.
  Nieuw zijn alleen `eerste_jaar` en `waarden`.
- Bij 10 jaar gaan Shell, Ahold Delhaize, Heineken, ASML, TotalEnergies en Airbus van één of
  geen naar drie lijnen, met basisjaar 2021. Apple, Alphabet, Nike en Genuine Parts blijven gelijk.
- Shell 2019–2025: marge 6,7% (2019), −14,1% (2020, index −166) tot 10,3% (2025); rendement
  2021 7,3% → 2025 9,5%; omloop 85,1 → 91,9; 2019–2020 leeg. De bijdrage blijft open met de
  bestaande reden over 2019 en 2025.
- Ahold Delhaize: marge vanaf 2020, rendement en omloop vanaf 2021.
- Airbus: marge 2020 −1,3% tot 2025 7,8%; rendement en omloop alleen 2021 en 2022
  (8,7% → 8,4%; 87,0 → 95,9), zodat de legenda die jaren noemt.

`sh scripts/check.sh` slaagt (63 backendtests, TypeScript). Een regressietest in
`backend/tests/test_verdienkracht.py` bewaakt het latere basisjaar, de zichtbare verliesmarge
en de open bijdrage.

**Grenzen.** De grafiek is niet in de browser bekeken. Het precieze verliescijfer van 2020 is
in de grafiek alleen als indexpunt te zien; het bedrag zelf staat in de jaartabel van dezelfde kaart.

### Geen gezamenlijk positief basisjaar

**Oorzaak.** De keuze "vroegste jaar met de meeste positieve maten" liet een maat vallen zodra
die in dat jaar ontbrak of niet positief was. Voorbeeld: marge 6% alleen in 2023, daarna verlies
en een nulresultaat in 2024–2025. Basisjaar werd 2023 met alleen de marge; de bekende omloop
(200 → 180) en het rendement (−20% → 0%) verdwenen. Een index vraagt een positieve basis voor
elke lijn. Dat kan niet bij elke reeks, dus de grafiek moet ook zonder index werken.

**Herstel.**
- Analyse kiest als basisjaar het vroegste jaar waarin elke maat met een bekende waarde positief
  is. Dan krijgen al die maten een index. Bestaat zo'n jaar niet, dan is `basisjaar` leeg en heeft
  geen enkele maat een index. `index_reden` is vervallen: geen bekende maat valt nog los weg.
  `ANALYSEVERSIE` gaat naar 15.
- Rapportage toont zonder index per maat de waarden zelf met de bestaande `Staven` over de
  gekozen periode, inclusief nul en verlies; ontbrekende jaren krijgen een streepje. De kop meldt
  dat er geen jaar is waarin elke bekende maat positief is en dat daarom de waarden zelf staan.

**Bewijs.**
- Regressietest in `backend/tests/test_verdienkracht.py` met het voorbeeld hierboven: geen
  basisjaar en geen index; omloop 2024 200 en 2025 180, rendement −20 en 0 blijven in `waarden`.
- `loop-65` opnieuw met `AIMM_REKENUITVOER=1`: de ontleding is bij alle ondernemingen en beide
  perioden gelijk aan die van de vorige herstelstap. Daar bestaat steeds een gezamenlijk positief
  basisjaar, dus de acceptatiegevallen Shell, Ahold Delhaize en Airbus blijven ongewijzigd.
- `sh scripts/check.sh` slaagt (63 backendtests, TypeScript).

**Grenzen.** De staafweergave zonder index is niet in de browser bekeken en komt in `loop-65`
niet voor.

<!-- promptmanager-loop-run-trace run=667 -->
### Runspoor AIMM #72

Dit runspoor vat het opgeslagen bewijs van AIMM #72 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #72
- Keten: `Bugfix`
- Branch: `delivery/run-667-omloop-verdwijnt-bij-tien-jaar` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `a51e9c51c255`, spec `6c37a5f590b3`

#### Release

- Releasecommit: `b56f0db29bcf`
- Mergecommit: `acb4ac56cded`
- Gedeployde commit: `acb4ac56cded`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `a51e9c51c255`, spec `6c37a5f590b3`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `a51e9c51c255`, spec `6c37a5f590b3`
- Eerdere controlerondes: 1

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `f03769d6d3e8`, spec `6c37a5f590b3`, bevindingen: 2
  - hoog: De grafiek verliest nog steeds bekende reeksen wanneer geen gezamenlijk positief basisjaar bestaat, zoals in de gereproduceerde reeks met alleen 6% marge in 2023 en daarna verlies en nulresultaat in 2024–2025, waarin zelfs de bekende positieve omloop van 200 naar 180 verdwijnt en de belegger het he…
  - middel: Bij een overgang van gerapporteerd naar afgeleid bedrijfsresultaat verschijnt dezelfde vergelijkbaarheidsbeperking driemaal op de kaart, eenmaal in de bijdragezin en opnieuw per getroffen maat, terwijl Analyse de waarschuwing al bundelt in beperkte\_overgangen en de herhaling de belegger meerdere af…
  - Tegelijk met de controles (item #11638): controles green in 16 s, review in 47 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `a51e9c51c255`, spec `6c37a5f590b3`, bevindingen: 2
  - middel: Wanneer vijf jaar alleen staven oplevert en tien jaar wel een gezamenlijke index heeft, wordt de ResizeObserver bij het wisselen niet aangesloten op de nieuwe SVG, waardoor de grafiek op een smal scherm met de standaardbreedte van 640 blijft rekenen en de jaarlabels voor de belegger moeilijk leesba…
  - laag: Analyse bepaalt dezelfde waarde en ontbreekreden voor iedere maat en ieder jaar opnieuw bij het vullen van 'ontbreekt' en nogmaals voor de eindpunten, terwijl één verzameling van de uitkomsten van '\_waarde' alle benodigde informatie bevat.
  - Tegelijk met de controles (item #11645): controles green in 14 s, review in 62 s

#### Acceptatieproeven

- Versie `b56f0db29bcf`: AKKOORD

#### Eigenaarsbesluiten

- 2026-12-21 14:17:29: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
