# De winststroom telt door afronding niet zichtbaar op en verbergt een post van nul

## Symptoom en bronproef

Twee bevindingen uit de review van [De winst als stroom](../../../features/.archive/winststroom/spec.md),
AIMM #277 op 28 december 2026 (R1-F1 en R1-F2). Beide zijn door de reviewer gemeld op de
leveringen uit de gedeelde broncache; ze zijn niet opnieuw nagerekend.

1. **Afronding.** Bij ASML 2025 toont de stroom in miljoenen EUR 12.054 + 440 − 2.162 − 118.
   Dat is 10.214, terwijl de getoonde groepswinst 10.213 is. Elk bedrag is apart afgerond. De
   tabel onder *Bekijk bedragen* rekent met volledige precisie en sluit wel.
2. **Een post van nul.** Sligro meldt over 2023 een winstbelasting van nul. De stroom toont
   alleen positieve en negatieve bijdragen, dus de post verdwijnt zonder uitleg. Pas de tabel
   laat zien dat het bedrag vaststaat.

De belegger kan de stroom daardoor niet in het beeld narekenen, en leest een ontbrekende
stroom als een ontbrekend gegeven.

## Gewenst gedrag

De bedragen bij de stroom tellen zichtbaar op tot de getoonde groepswinst, of de kaart zegt
dat het verschil afronding is. Een gerapporteerde post van nul blijft zichtbaar als bedrag,
zonder band, zodat duidelijk is dat zij vaststaat en niet ontbreekt.

## Acceptatie

1. Open ASML op **Verdienkracht**, 5 jaar, kies 2025. De bedragen bij de stroom tellen op tot
   de getoonde groepswinst, of de kaart noemt het afrondingsverschil.
2. Open Sligro, kies 2023. De winstbelasting staat erbij met het bedrag nul.
3. Shell 2021–2025 blijft gelijk aan de bronproef van de spec.

## Reparatie

**Oorzaken.** Beide zaten alleen in de weergave, in [winstbrug.tsx](../../../../frontend/app/verdienkracht/winstbrug.tsx).
De opgeslagen bedragen sluiten in elk bevestigd jaar.

1. De kaart rondt elk bedrag apart af. Een som van afgeronde bedragen is niet altijd het afgeronde totaal,
   en de kaart zweeg daarover.
2. De stroom koos posten op groter of kleiner dan nul. Nul viel daardoor samen met *ontbreekt*.

**Herstel.**

- Sluiten de getoonde bedragen niet aan, dan staat het verschil onder de stroom, of in een verliesjaar onder de
  bedragen als tekst. Het is de bestaande regel en zin van *Hoeveel droeg elke factor bij?*, met dezelfde
  functie `afrondingsverschil`. Geen bedrag is aangepast en er zijn geen extra decimalen.
- De som gebruikt precies de getoonde waarden. De afrondregel staat daarvoor op één plek: `kort` in
  [notatie.ts](../../../../frontend/app/verdienkracht/notatie.ts), die ook `afgerond` gebruikt.
- Elke post met een vastgesteld bedrag staat in de stroom. Bij nul is er geen band. Winstbelasting en rente staan
  dan rechts, deelnemingen en Overig links. Een post zonder bedrag heeft geen regel, zoals eerst.
- [design.md](../../../../docs/ontwerp/design.md) noemt beide regels bij deze vorm.

**Bevestiging op de broncache.** Doorgerekend met de code van de werkmap: 153 bevestigde jaren van 20 ondernemingen,
uit het register en `loop-65`.

| | Aantal | Waar |
|---|---:|---|
| Afgeronde bedragen tellen niet op | 20 jaren | ASML 2019–2022, 2024 en 2025; Genuine Parts 2016 en 2021–2025; Netflix 2017, 2018, 2020 en 2023; Air Liquide 2021–2024 |
| Gemelde post van nul | 1 jaar | Sligro 2023, winstbelasting |
| Berekend Overig van nul | 8 jaren | UnitedHealth 2016–2023 |

Het verschil is 0,1 tot 1 miljoen. Bij ASML 2025 is het 1 miljoen EUR: 10.214 tegenover 10.213. Overig van nul
staat er nu ook, net als al in een verliesjaar: de uitleg onder de stroom noemt Overig altijd.

**Schermproef.** In de eigen testomgeving, 10 jaar, elk bevestigd jaar van 15 ondernemingen gekozen: 115 jaren. De proef telde de
getoonde bedragen op en vergeleek de uitkomst met de melding.

- In 16 jaren staat het juiste verschil, in de andere 99 sluit de som en staat er geen melding. Geen afwijkingen.
- ASML 2025: "Door afronding sluiten de getallen niet precies aan: het verschil is 1 miljoen EUR."
- Sligro 2023: *Winstbelasting 0* zonder band, ook bekeken op 390 pixels breed.
- Shell 2021–2025: alle bedragen en 93, 68, 64, 55 en 66 zijn gelijk aan de bronproef, zonder melding.
- De typecontrole slaagt en de architectuurcontrole vindt geen schendingen.

**Andere routes.** De tabel, de tekstvorm en het cijferpakket tonen volledige bedragen en een nul al als bedrag;
zij zijn niet gewijzigd.

**Grenzen.**

- Air Liquide is wel doorgerekend, maar niet op het scherm bekeken.
- Geen verliesjaar in de broncache heeft een afrondingsverschil. De melding staat daar op dezelfde plek in de code,
  maar is er niet in het echt gezien.
- De kasbrug toont ook apart afgeronde bedragen naast hun verschil. Of die ergens niet aansluiten, is niet onderzocht;
  het valt buiten dit rapport.
- Op 390 pixels breekt *Financieringslasten* af vóór de laatste letter. De labelbreedte is niet gewijzigd.
- Er is geen automatische test toegevoegd: het gedrag is zichtbaar op de kaart.

<!-- promptmanager-loop-run-trace run=877 -->
### Runspoor AIMM #282

Dit runspoor vat het opgeslagen bewijs van AIMM #282 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #282
- Keten: `Bugfix`
- Branch: `delivery/run-877-winststroom-afronding-en-nulpost` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `d96fbb595756`, spec `13492a92f265`

#### Release

- Automatisch geaccepteerd op 2026-12-28 22:48:15 na een positieve acceptatieproef (item #14987).
- Releasecommit: `eddbb1a89cf6`
- Mergecommit: `23fe7e0a1a1c`
- Gedeployde commit: `23fe7e0a1a1c`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `d96fbb595756`, spec `13492a92f265`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `d96fbb595756`, spec `13492a92f265`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `d96fbb595756`, spec `13492a92f265`
- Eerdere controlerondes: 0

#### Hoofdbranch

- Hoofdbranch `f6f22dac83f8` samengevoegd vóór de review: merge `c0f81087e573`
- Controles op het samengevoegde resultaat (item #14981): uitkomst green
- Hoofdbranch `1d00a47bb3c3` samengevoegd na de acceptatie: merge `eddbb1a89cf6`
- Controles op het samengevoegde resultaat (item #14989): overgenomen van item #14981, de hoofdbranch bracht alleen Markdown

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `d96fbb595756`, spec `13492a92f265`, bevindingen: 1
  - middel: De winstbrug rondt dezelfde bedragen afzonderlijk af voor de labels en de som, waarna afrondingsverschil ze opnieuw formatteert en terugleest als getallen, terwijl ook andere grafieken via afgerond een extra conversie krijgen zonder zichtbaar voordeel of afwijkingen in de 115 gecontroleerde boekjar…
  - Tegelijk met de controles (item #14981): controles green in 244 s, review in 58 s

#### Acceptatieproeven

- Versie `c0f81087e573`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
