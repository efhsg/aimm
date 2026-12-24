# Een rol zonder zichtbare naam of focuspunt wordt niet afgekeurd

## Symptoom

Een rolbestand waarvan de kop alleen spaties bevat, komt zonder naam in de keuzelijst
van [D2](../../../features/.archive/d2-rollen-en-opdracht/spec.md). De belegger ziet dan
een keuze zonder naam en kan de verkeerde specialist kiezen. Een vet focuspunt van
alleen spaties geeft een leeg punt achter “Kijkt naar”.

De vijf geleverde rollen hebben dit niet. Het risico zit in een latere tekstwijziging.
D2 belooft dat zo'n wijziging geen code vraagt en dat een onvolledige rol de belegger
niet bereikt.

## Oorzaak en bronproef

[leesRol](../../../../frontend/app/duidingsbestanden.ts) toetst of de naam en de focuspunten
bestaan, niet of ze zichtbare tekens bevatten. Proef op `b09d97f` met de echte
`leesDuiding` op een kopie van `duiding/`, telkens met één wijziging in `rollen/tegenstem.md`:

| Wijziging | Uitkomst nu | Gewenst |
|---|---|---|
| Kop is `#` met alleen spaties erachter | Geslaagd, met een rol zonder naam | Afgekeurd |
| Eerste focuspunt is `**  **` | Geslaagd, met een focuspunt van twee spaties | Afgekeurd |
| Kop is alleen `#` | Afgekeurd met bestand en reden | Afgekeurd |
| Geen wijziging | Geslaagd, vijf rollen | Geslaagd |

De review van AIMM #151 meldde het eerste geval als R1-F1. Het tweede heeft dezelfde oorzaak.

## Gewenst gedrag

De belegger ziet in de keuzelijst alleen rollen met een leesbare naam en leesbare focuspunten.

- Elke tekst die de keuzelijst uit een rol toont, bevat zichtbare tekens. Anders houdt
  de bestaande keuring de build tegen met het bestand en de reden, zoals bij de andere gebreken.
- Los dit op in de bestaande keuring. Geen nieuw mechanisme en geen wijziging van de
  rollen, het sjabloon of het scherm.
- De vijf rollen blijven slagen. De keuzelijst en elke opdracht blijven gelijk.

## Acceptatie

1. Herhaal de vier proeven uit de tabel. De eerste twee worden afgekeurd met het
   bestand en de reden. De laatste twee houden hun uitkomst.
2. Open Shell Amsterdam met de ongewijzigde `duiding/`. De keuzelijst toont dezelfde
   vijf rollen met dezelfde focuspunten. De opdracht voor de forensisch accountant
   is gelijk aan die van vóór het herstel.

De build is de controle. Een nieuwe automatische test is niet nodig volgens [CLAUDE.md](../../../../CLAUDE.md#automatische-tests).

## Reparatie

**Oorzaak.** `leesRol` toetste de naam alleen op aanwezigheid en trimde pas daarna. Van de
focuspunten toetste zij alleen het aantal. Een tekst van alleen spaties kwam er zo door.

**Herstel.** In [duidingsbestanden.ts](../../../../frontend/app/duidingsbestanden.ts) eist de bestaande
keuring nu dat de naam en elk vet focuspunt een letter of cijfer bevatten. Alleen spaties weren
is te weinig: `trim` laat bijvoorbeeld een spatie zonder breedte (U+200B) staan. Een naam of punt van
alleen leestekens wordt daardoor ook afgekeurd. Rollen, sjabloon en scherm zijn niet gewijzigd.

**Routes.** `leesDuiding` heeft één aanroeper, `layout.tsx`. De keuzelijst in `cijferpakket.tsx` toont
uit een rol alleen de naam en de focuspunten; beide gaan door deze keuring.

**Bewijs.** `leesDuiding` van vóór en na het herstel, op kopieën van `duiding/` met telkens één
wijziging in `rollen/tegenstem.md`:

| Wijziging | Vóór | Na |
|---|---|---|
| Kop is `#` met alleen spaties | Geslaagd | Afgekeurd: `duiding/rollen/tegenstem.md heeft een naam zonder letter of cijfer` |
| Eerste focuspunt is `**  **` | Geslaagd | Afgekeurd: `duiding/rollen/tegenstem.md heeft onder Jouw focus een vetgedrukt punt zonder letter of cijfer` |
| Kop is alleen `#` | Afgekeurd | Afgekeurd met dezelfde reden |
| Geen wijziging | Geslaagd, vijf rollen | Geslaagd, uitvoer gelijk |

Ook afgekeurd: een kop met tab en spaties, met Windows-regeleinden of met U+200B, een focuspunt met
een harde spatie of U+200B, en een leeg laatste focuspunt. De kop `# É1` blijft slagen.

De echte `next build` slaagt met de ongewijzigde `duiding/` en stopt bij de eerste twee
wijzigingen met de genoemde melding. `scripts/check.sh` slaagt (279 backendtests en de typecontrole).

**Grenzen.** Acceptatiepunt 2 is niet in de browser met Shell uitgevoerd. De gelezen rollen en het
sjabloon zijn gelijk aan die van vóór het herstel en de code die de keuzelijst en de opdracht maakt is
ongewijzigd. Een punt zonder vette tekst, ook `- ****`, telt net als voorheen niet als focuspunt en
komt niet in de keuzelijst.

<!-- promptmanager-loop-run-trace run=749 -->
### Runspoor AIMM #154

Dit runspoor vat het opgeslagen bewijs van AIMM #154 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #154
- Keten: `Bugfix`
- Branch: `delivery/run-749-rol-zonder-zichtbare-naam` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `4344997f01c9`, spec `d278613624a0`

#### Release

- Releasecommit: `e1785e8a1abc`
- Mergecommit: `3c4c865fa367`
- Gedeployde commit: `3c4c865fa367`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `4344997f01c9`, spec `d278613624a0`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `4344997f01c9`, spec `d278613624a0`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `4344997f01c9`, spec `d278613624a0`
- Eerdere controlerondes: 0

#### Hoofdbranch

- Hoofdbranch `e42808c11f40` samengevoegd vóór de review: merge `695c55ea53b6`
- Controles op het samengevoegde resultaat (item #12909): uitkomst green
- Hoofdbranch `ef4f2ceafb2d` samengevoegd na de acceptatie: merge `e1785e8a1abc`
- Controles op het samengevoegde resultaat (item #12918): overgenomen van item #12909, de hoofdbranch bracht alleen Markdown

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `4344997f01c9`, spec `d278613624a0`, bevindingen: 1
  - laag: De vier bronproeven slagen en de vijf geleverde rollen blijven identiek, maar de letter-of-cijfertoets accepteert ook het onzichtbare Hangul-vulteken U+3164 als volledige naam of focuspunt, waardoor bij een uitzonderlijke tekstwijziging alsnog een lege keuze kan verschijnen.
  - Tegelijk met de controles (item #12909): controles green in 67 s, review in 25 s

#### Acceptatieproeven

- Versie `695c55ea53b6`: AKKOORD

#### Eigenaarsbesluiten

- 2026-12-24 01:44:30: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
