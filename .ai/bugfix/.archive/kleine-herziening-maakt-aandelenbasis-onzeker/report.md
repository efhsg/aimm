# Kleine herziening van de winst per aandeel maakt de aandelenbasis onzeker

## Symptoom

Bij Bank of America (`BAC.US`) is op de kaart “Volgde de koers de winst?” uit
[07j](../../../features/.archive/07j-volgde-de-koers-de-winst/spec.md) de leeszin
over 1 jaar open. De koers daalde 15,6%, maar de kaart zegt niet of dat uit
winst of uit koers / winst kwam. Koers / winst loopt pas vanaf 25 februari 2026.

De reden staat in het
[bouwverslag](../../../features/.archive/07j-volgde-de-koers-de-winst/report.md):
het verslag over 2025 noemt voor 2024 een winst per aandeel van 3,19 USD, het
verslag over 2024 zelf 3,21 USD. Geen splitsing verklaart dat verschil. De
regel uit [07b](../../../features/.archive/07b-prijs-in-perspectief/spec.md)
noemt de aandelenbasis van elk ouder verslag dan onzeker. Bij Ford gebeurt
hetzelfde over de oudere jaren.

Het verschil is 0,6%. Een splitsing of samenvoeging geeft een veel groter
verschil. De regel beschermt tegen een andere aandelenbasis, maar sluit hier
een gewone herziening van de winst uit. De belegger verliest daardoor een
vergelijking die wel te maken is.

## Reproductie en mogelijke oorzaak

Open Bank of America → Prijs en kies 1 jaar. De leeszin en de veranderingen
van winst en koers / winst zijn open met de reden over de aandelenbasis.
Vergelijk de winst per aandeel over 2024 in het verslag over 2024 en in dat
over 2025 via Herkomst.

De regel in `backend/aimm/normalisatie/historie.py` vergelijkt het bedrag van
een jaar in twee opeenvolgende verslagen. Elk verschil zonder verklarende
splitsing telt als onzekere basis. De precieze plek en een passende grens
zijn nog niet vastgesteld. Onderzoek eerst welke verschillen een splitsing
minstens geeft en of de afrondingsmarge uit
[afronding-winst-uit-eigen-verslag](../afronding-winst-uit-eigen-verslag/report.md)
hier al bij hoort. Maak geen uitzondering per onderneming.

## Acceptatietest eigenaar

Open Bank of America → Prijs, 1 jaar. De kaart toont de winst per aandeel van
2024 naar 2025 met haar verandering, koers / winst met begin en einde en een
leeszin. Bekijk bedragen noemt beide gemelde bedragen over 2024, 3,21 en
3,19 USD, en welk bedrag telt. Controleer bij Netflix dat de splitsing van
17 november 2025 nog steeds wordt omgerekend, en dat een verschil dat op een
splitsing kan wijzen de vergelijking open laat met de reden.

## Reparatie

**Besluit.** Een ander bedrag over hetzelfde jaar is een kleine herziening tot 1% verschil. Een kleinste splitsing of bonusuitgifte
bestaat niet. Wordt er onder deze grens toch een gemist, dan verschuiven winst en koers / winst minder dan 1%.

**Oorzaak.** `Winsten.bewezen` in `historie.py` eiste minstens één exact gelijk bedrag tussen twee opeenvolgende verslagen. Bij Bank of
America zijn beide gedeelde jaren herzien (2024: 3,21 naar 3,19; 2023: 3,08 naar 3,05 USD). Daardoor was elk verslag tot en met 2024
onzeker. De marge uit [afronding-winst-uit-eigen-verslag](../afronding-winst-uit-eigen-verslag/report.md) hoort bij de winst in
miljoenen en speelt hier niet mee.

**Herstel.**

- Een splitsing raakt alle jaren in dezelfde verhouding. De basis geldt nu ook als gelijk wanneer elk gedeeld jaar hooguit klein herzien kan
  zijn en de bedragen samen, met hun afronding, een wijziging van 1% of meer uitsluiten. Dit geldt boven op bekende splitsingen.
- Het bedrag uit het eigen verslag blijft tellen, zoals 07b bepaalt. Normalisatie geeft het latere bedrag mee als `herzien`.
  **Bekijk bedragen** toont het bij de jaarwinst als die telt; anders noemt de reden het al.
- `PUBLICATIEKEUZE` is 147 en `PRIJSVERSIE` 29, zodat opgeslagen uitkomsten opnieuw worden berekend.

### Bronproef

Startversie `e039747` tegenover het herstel, op alle 36 leveringen uit `loop-65` en het register. Voor Prijs zijn de bewaarde koersbronnen
van de app op `main` alleen gelezen. De koersen lopen bij Bank of America tot 22 december 2026, bij Shell en Netflix tot 24 december.

| Kaart | Winst per aandeel (boekjaar) | Koers / winst | Vóór | Na |
|---|---|---|---|---|
| Bank of America, 1 jaar | 3,21 (2024) → 3,81 USD (2025), +18,7% | 17,4 → 12,2, −29,8% | Open: 3,19 in plaats van 3,21 over 2024 | “De daling kwam geheel uit een lagere koers / winst. De winst steeg.” |
| Bank of America, 3 jaar | 3,19 (2022) → 3,81 USD (2025), +19,4% | 10,5 → 12,2, +16,5% | Open, zelfde reden | “De stijging kwam uit meer winst en uit een hogere koers / winst.” |
| Shell (`SHELL.AS`), 1 jaar | 2,53 (2024) → 3,00 USD (2025), +18,6%; +30,5% in EUR | 14,4 → 16,3, +13,1% | “De stijging kwam uit meer winst in EUR en uit een hogere koers / winst. De winst steeg 18,6% in USD en 30,5% in EUR door de wisselkoers.” | Gelijk |
| Shell (`SHELL.AS`), 3 jaar | 5,71 (2022) → 3,00 USD (2025), −47,5%; −45,5% in EUR | 5,8 → 16,3, +181,9% | “De stijging kwam geheel uit een hogere koers / winst. De winst daalde.” | Gelijk |
| Netflix, 1 jaar | 19,83 ÷ 10 = 1,983 (2024) → 2,53 USD (2025), +27,6% | 47,2 → 25,9, −45,1% | “De daling kwam geheel uit een lagere koers / winst. De winst steeg.” | Gelijk |
| Netflix, 3 jaar | 9,95 ÷ 10 = 0,995 (2022) → 2,53 USD (2025), +154,3% | 49,4 → 25,9, −47,5% | “De stijging kwam geheel uit meer winst. Koers / winst daalde.” | Gelijk |

**Shell had deze fout niet.** Tussen de opeenvolgende verslagen over 2021 tot en met 2025 verschilt geen enkel gemeld bedrag: 2020 −2,78,
2021 2,57, 2022 5,71, 2023 2,85 en 2024 2,53 USD.

**Bank of America op het scherm.** Bij het openen in de eigen testomgeving haalde de app koersen tot en met 24 december op. Over 1 jaar toont
de kaart 56,25 naar 47,45 USD (−15,6%), winst 3,21 naar 3,81 USD (+18,7%) en koers / winst 17,5 naar 12,5. Dat is gelijk aan de onafhankelijke
narekening van de monitor. **Bekijk bedragen** zegt bij 2024: “het jaarverslag over 2025 noemt 3,19 USD; 3,21 USD telt”.

**Ford** meldde deze verschillen; alle andere gedeelde jaren zijn gelijk:

| Verslagen | Verschil in USD | Uitkomst |
|---|---|---|
| 2013 → 2014 | 2012: 1,42 naar 1,41; 2013: 1,76 naar 1,77 | Nu een kleine herziening |
| 2014 → 2015 | 2013: 1,77 naar 2,94; 2014: 0,80 naar 0,31 | Blijft onzeker, dus ook elk jaar tot en met 2014 |
| 2017 → 2018 | 2017: 1,90 naar 1,93 | Was al bewezen door een gelijk bedrag over 2016 |

Voor Ford zijn geen koersen bewaard; alleen de aandelenbasis per jaar is vergeleken, niet de kaart.

### Routes

| Route | Uitkomst |
|---|---|
| Koerslijn, historie en gemiddelde winst op Prijs | Eén regel via `breuk`. Alleen Bank of America verandert; de andere noteringen met koersen niet |
| Groei en Kapitaalallocatie (`winstreeks.py`) | Zelfde regel. Alleen Groei van NextEra over 2016 en 2017 verandert: 11,38 naar 11,39 en 6,25 naar 6,24 USD is geen breuk meer |
| Aandelen vervangen tussen twee jaareinden | Ook een klein herzien bedrag bevestigt nu dezelfde basis. Komt in de cache niet voor en is niet apart beproefd |
| ESEF-verslag met een splitsing na het boekjaareinde | Een klein herzien bedrag kan nu tonen of de splitsing erin zit. Alleen met een geconstrueerde proef aangetoond |

Open blijven onder meer Iberdrola (rond 3% per jaar tussen 2020 en 2023), Air Liquide (10%), NN (5,09 naar 5,33 EUR) en Nordea (0,95 naar
0,94 EUR). Bij Nordea laat de afronding ook een verschil van 2% toe, dus daar is een andere aandelenbasis niet uitgesloten.

### Grenzen

- Een grote herziening van elk gedeeld jaar, zoals bij Ford in 2015, blijft open. De bedragen sluiten een splitsing daarnaast niet uit.
- Valt een kleine herziening toevallig samen met een niet-gemelde bonusuitgifte die haar opheft, dan ziet de regel dat niet. Dat gold al bij
  een gelijk bedrag.

### Controles

`check.sh`: 437 tests geslaagd en de typecontrole schoon. `architectuur.sh`: geen schendingen. `opslagcontrole.sh`: 36 van 36 leveringen groen.
Vier gevallen in een bestaande test bewaken Bank of America, dezelfde herziening naast een splitsing bij ESEF, Iberdrola en Nordea.

<!-- promptmanager-loop-run-trace run=823 -->
### Runspoor AIMM #228

Dit runspoor vat het opgeslagen bewijs van AIMM #228 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #228
- Keten: `Bugfix`
- Branch: `delivery/run-823-kleine-herziening-maakt-aandelenbasis-onzeker` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `55d1b937422b`, spec `145a58430dd5`

#### Release

- Releasecommit: `ec6d61114e5f`
- Mergecommit: `d8d1d4797115`
- Gedeployde commit: `d8d1d4797115`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `55d1b937422b`, spec `145a58430dd5`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `55d1b937422b`, spec `145a58430dd5`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `55d1b937422b`, spec `145a58430dd5`
- Eerdere controlerondes: 0

#### Hoofdbranch

- Hoofdbranch `6a0a43fbe105` samengevoegd na de acceptatie: merge `ec6d61114e5f`
- Controles op het samengevoegde resultaat (item #14206): overgenomen van item #14199, de hoofdbranch bracht alleen Markdown

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `55d1b937422b`, spec `145a58430dd5`, bevindingen: 2
  - middel: Bij een geconstrueerd ESEF-verslag met een splitsing van 3 voor 1 tussen jaareinde en publicatie en een vergelijkend bedrag van 1,50 naar 1,48 EUR kiest de nieuwe regel de basis vóór de splitsing, hoewel dezelfde bedragen volgens '\_klein\_herzien' een grotere wijziging niet uitsluiten, waardoor de b…
  - middel: Voor ieder bruikbaar bedrag zoeken '\_bevestigd' en '\_herzien' afzonderlijk hetzelfde volgende verslag, kiezen ze opnieuw recursief het bedrag en vergelijken ze dezelfde opgaven, ook bij Shell waar alle gedeelde bedragen gelijk zijn en bij analyses die 'herzien' weggooien, zodat één gezamenlijke ver…
  - Tegelijk met de controles (item #14199): controles green in 71 s, review in 131 s

#### Acceptatieproeven

- Versie `048ddeeab7f5`: geen gevraagde controles

#### Eigenaarsbesluiten

- 2026-12-26 16:31:27: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
