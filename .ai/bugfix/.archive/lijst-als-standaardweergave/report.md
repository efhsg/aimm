# Mijn aandelen opent in Per sector in plaats van in de lijst

## Symptoom en bronproef

Mijn aandelen opent zonder bewaarde keuze in de weergave Per sector. Erwin koos op
28 december 2026 de lijst als standaard: een aandeel snel vinden gaat in de lijst beter dan
via de sector. Dit wijzigt de keuze uit
[Mijn aandelen: zoeken en lijst](../../../features/.archive/mijn-aandelen-lijst/spec.md).

Gelezen in `frontend/app/overzicht.ts` op `main` (commit `5880114`): de beginwaarde van de
weergave is Per sector. Het scherm bewaart weergave en sortering bovendien meteen bij het
openen, ook als ik niets koos. Een browser die het scherm al opende, heeft daardoor Per sector
bewaard zonder dat ik die koos. Alleen de beginwaarde wijzigen verandert in zo'n browser niets.

## Gewenst gedrag

Zonder eigen keuze opent Mijn aandelen in de lijst, op naam oplopend. Dat geldt ook in een
browser die het scherm al opende maar waarin ik nooit een weergave koos. Een keuze die ik vóór
deze wijziging maakte, mag daarbij eenmalig vervallen, samen met de bewaarde sortering.

Kies ik daarna zelf een weergave of sortering, dan blijft die staan, ook na het sluiten van de
browser, zoals nu. Onder 1000 px breed geldt dezelfde standaard, in de telefoonweergave van de
lijst. Zoeken, de keuzelijst en alles in de twee weergaven zelf blijven gelijk. Werk de
paragraaf Mijn aandelen in het ontwerp bij.

## Acceptatie

1. Open Mijn aandelen op 1280 × 800 in een browser zonder bewaarde gegevens van AIMM. De
   lijst staat er, op naam oplopend, en de knop Lijst is gekozen.
2. Kies Per sector en herlaad: Per sector blijft staan. Kies Lijst, sorteer op gemiddeld
   rendement en herlaad: de lijst en die sortering blijven staan.
3. Zet de browser in de toestand van vóór deze wijziging: het scherm is geopend met de code
   van commit `5880114` en er is geen weergave gekozen. Open het scherm met de nieuwe code:
   de lijst staat er.
4. Herhaal stap 1 op 390 px breed: de aandelen staan als één lijst op naam, zonder
   sectorkoppen.

## Reparatie

**Oorzaak.** De beginwaarde was Per sector. Daarnaast bewaarde `useBewaard` in
`frontend/app/overzicht.ts` de stand al bij het openen van het scherm, dus ook een beginwaarde
die niemand koos. Een bewaarde standaard was daardoor niet te onderscheiden van een keuze.

**Herstel**, alles in `frontend/app/overzicht.ts`:

- De beginwaarde is de lijst, op naam oplopend.
- De browser bewaart een stand pas als de belegger iets kiest. Dat geldt ook voor de zoekterm en
  de keuzelijst, die dezelfde functie gebruiken; hun gedrag blijft gelijk.
- Weergave en sortering staan onder een nieuwe sleutel, `aimm-mijn-aandelen`. Wat onder
  `aimm-aandelen` in `localStorage` staat, telt niet meer. Een eerdere eigen keuze vervalt dus
  eenmalig, zoals het rapport toestaat. De oude waarde blijft ongebruikt in de browser staan.

De paragraaf Mijn aandelen in `docs/ontwerp/design.md` noemt de standaard en het bewaren.

**Bewijs.** Browserproef met Playwright in de eigen testomgeving, met Ahold Delhaize, Shell en
Nike uit de gedeelde broncache. Voor de oude toestand draaide de webversie van commit `5880114`
op hetzelfde adres, met hetzelfde browserprofiel.

| Route | Uitkomst |
|---|---|
| Schoon profiel, 1280 × 800 | Lijst gekozen, op naam oplopend, niets bewaard |
| Per sector kiezen en herladen | Per sector blijft |
| Lijst, sorteren op gemiddeld rendement, herladen, daarna browser sluiten en openen | Lijst en sortering blijven |
| Geopend met `5880114` zonder keuze (bewaarde Per sector), daarna nieuwe code | Lijst, op naam oplopend |
| Lijst gekozen met `5880114`, daarna nieuwe code | Lijst, op naam oplopend |
| Schoon profiel, 390 px breed | Eén lijst op naam, zonder sectorkoppen |
| 390 px: sorteren op naam Z–A via Filter en sorteer, herladen | Sortering blijft |
| Zoekterm typen, herladen, wissen met Escape | Zoekterm blijft na herladen; na wissen staan alle aandelen er |

De productiebouw van de webversie slaagde. Er is geen automatische test toegevoegd: het gedrag
is zichtbaar in de acceptatieproef.

**Grens.** De proef draaide alleen in Chromium. De keuzelijst is niet apart beproefd; zij bewaart
via dezelfde functie als de zoekterm.

<!-- promptmanager-loop-run-trace run=864 -->
### Runspoor AIMM #269

Dit runspoor vat het opgeslagen bewijs van AIMM #269 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #269
- Keten: `Bugfix`
- Branch: `delivery/run-864-lijst-als-standaardweergave` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `c70e04a71733`, spec `ee4a87b9a610`

#### Release

- Automatisch geaccepteerd op 2026-12-28 17:40:00 na een positieve acceptatieproef (item #14793).
- Releasecommit: `b15566c9dc42`
- Mergecommit: `64b24a743fad`
- Gedeployde commit: `64b24a743fad`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `c70e04a71733`, spec `ee4a87b9a610`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `c70e04a71733`, spec `ee4a87b9a610`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `c70e04a71733`, spec `ee4a87b9a610`
- Eerdere controlerondes: 0

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `c70e04a71733`, spec `ee4a87b9a610`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #14788): controles green in 154 s, review in 33 s

#### Acceptatieproeven

- Versie `b15566c9dc42`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
