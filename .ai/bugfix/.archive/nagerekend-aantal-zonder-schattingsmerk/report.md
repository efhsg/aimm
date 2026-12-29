# Het nagerekende aantal aandelen staat zonder schattingsmerk naast hetzelfde aantal met merk

## Symptoom

Op **Prijs** van Ahold Delhaize (`AD.AS`) staat onder het aantal aandelen de controle over het boekjaar:

> Over boekjaar 2025: −0,1%; Winst voor aandeelhouders ÷ verwaterde winst per aandeel · 905.600.000;
> EODHD commonStockSharesOutstanding per 31 december 2025 · 905.000.000

Hetzelfde aantal heeft elders het merk voor een schatting:

| Plek | Tekst |
|---|---|
| Prijs, gemiddeld aantal aandelen 2025 | ≈ 905.600.000 · ≈ 2.264 miljoen EUR ÷ 2,50 EUR · … · berekend · geschat |
| Verdienkracht, Aandelen en winst per aandeel 2025 | ≈ 905,6 miljoen aandelen · afgeleid · geschat |

Bij Sligro (`SLIGR.AS`) is het hetzelfde: de controle noemt 44.444.444 zonder merk, de andere twee plekken
"≈ 44.444.444" en "≈ 44,4 miljoen aandelen".

Vastgesteld op 29 december 2026 op de live versie `c0eb0fc`, in het cijferpakket van beide aandelen over 5 jaar.
De tekst van de controle is gelijk aan die van vóór stap 2a (`a25f006`); het is een bestaand verschil.
Review 6 van AIMM #297 vond het als R6-F1.

## Oorzaak

[`_nagerekend`](../../../../backend/aimm/analyse/prijs.py) neemt het aantal uit winst en winst per aandeel over
voor de controle op het jaarcijfer van EODHD. Zij geeft alleen de waarde door. Wat Analyse verder over dat aantal
weet, dat het een schatting is, gaat daarbij verloren. De herkomst op het scherm en de toelichting in het
cijferpakket tonen daarna wat zij krijgen: een aantal zonder merk.

Sinds stap 2a kiest één module in Analyse of een bedrag geschat is
([vaststelling.py](../../../../backend/aimm/analyse/vaststelling.py)). Deze controle valt daar nog buiten.

## Gevolg

De belegger en het model lezen bij dezelfde 905.600.000 op de ene plek een schatting en op de andere een vast
getal. Het getal zelf klopt en de controle slaagt of faalt er niet anders door.

## Gewenst gedrag

Geen getal wijzigt en de uitkomst van de controle blijft gelijk.

- Waar Analyse een aantal als schatting merkt, draagt elke weergave van dat aantal het merk, ook in de controle
  over het boekjaar en in de toelichting van het cijferpakket.
- Analyse beslist dat op de plek die er sinds stap 2a over gaat. Het scherm toont wat de uitkomst zegt.
- Bij Disney (`DIS.US`), ASML (`ASML.AS`) en Micron (`MU.US`) noemt dezelfde controle ook een aantal uit winst
  en winst per aandeel, terwijl de andere plekken daar het gerapporteerde aantal tonen. Of dat nagerekende
  aantal daar een schatting is, volgt uit wat Analyse erover zegt; het rapport schrijft het niet voor.
- Zichtbaar anders wordt alleen het merk bij het nagerekende aantal in de controle. Dat is de bedoeling.

## Acceptatie

- [ ] Ahold Delhaize, Prijs, controle over boekjaar 2025: het aantal uit winst en winst per aandeel draagt
      hetzelfde merk als "≈ 905.600.000" bij het gemiddeld aantal aandelen. Het jaarcijfer van EODHD,
      905.000.000, houdt zijn tekst.
- [ ] Sligro, controle over boekjaar 2024: hetzelfde voor 44.444.444.
- [ ] Het geval dat het eerst misgaat, een onderneming met een gerapporteerd aantal: bij Disney toont de controle
      het nagerekende aantal met of zonder merk zoals Analyse het zegt, en "1.759.000.000 · gewogen gemiddelde,
      verwaterd · gerapporteerd" blijft ongewijzigd.
- [ ] De proef mislukt als alleen de tekst van de controle is aangepast: haal het merk van dit aantal uit de
      uitkomst en het verdwijnt ook uit de controle; zet het erin en het staat er.
- [ ] Alle twaalf aandelen over 5 en 10 jaar: geen getal in het cijferpakket wijzigt, en buiten deze controle
      wijzigt geen tekst.

## Reparatie

**Oorzaak.** `_nagerekend` in `prijs.py` nam van het aantal uit winst en winst per aandeel alleen de waarde over. Dat het op een
aanname rust (`onzeker`), door afronding meer dan 1% kan afwijken (`ruim`) of een bovengrens is (`grens`), viel daar weg.
De regel in `vaststelling.py` had dus niets om op te beslissen.

**Herstel.**

| Plek | Wijziging |
|---|---|
| `analyse/prijs.py`, `_nagerekend` | geeft `onzeker`, `grens` en `ruim` mee met het aantal; de controle zelf rekent als voorheen |
| `analyse/vaststelling.py`, regels van Prijs | het nagerekende aantal volgt `_gemiddeld_aantal`, dezelfde regel als het gemiddeld aantal aandelen |
| `prijstabel.tsx`, controle over het boekjaar | toont het aantal met `metStatus`, zoals het gemiddeld aantal aandelen |
| `analyse/prijs.py`, `PRIJSVERSIE` 40 | opgeslagen prijzen worden opnieuw berekend; een vastgelegd gesprek houdt zijn tekst |

**Disney, ASML en Micron.** Analyse merkt het nagerekende aantal daar als schatting: niet vast staat dat de gebruikte winst geheel
voor de gewone aandeelhouders is. Het gerapporteerde aantal ernaast blijft zonder merk.

**Routes naar dit aantal.** Alleen `prijs()` roept `_nagerekend` aan. Eén component toont de controle: op Prijs, en via
dezelfde weergave in de toelichting bij "Aantal aandelen" in het pakket van een gesprek. De gekopieerde tekst van het cijferpakket
bevat de controle niet. Een bank of verzekeraar heeft haar niet.

**Bewijs, twaalf aandelen in de app, 5 en 10 jaar.** Invoer: de opgeslagen jaarcijfers en prijsgegevens van de live app, alleen
gelezen. De startversie `12f8b8e` geeft daarop voor alle twaalf exact de opgeslagen prijsuitkomst.

| Aandeel | Aantal in de controle vóór | Na |
|---|---|---|
| Ahold Delhaize, 2025 | 905.600.000 | ≈ 905.600.000 |
| Sligro, 2024 | 44.444.444 | ≈ 44.444.444 |
| Disney, 2026 | 1.758.259.325 | ≈ 1.758.259.325 |
| ASML, 2025 | 388.918.507 | ≈ 388.918.507 |
| Micron, 2026 | 1.143.131.979 | ≈ 1.143.131.979 |

- In de uitkomst van Prijs wijzigen verder alleen de versie en de nieuwe kenmerken bij dit aantal. Geen getal wijzigt en geen controle
  slaagt of faalt anders.
- Van de 17.165 cijfers verschilt alleen deze regel, bij deze vijf aandelen. De tekst van het cijferpakket is gelijk en de kaarten zijn op dit teken na gelijk.
- "1.759.000.000 · gewogen gemiddelde, verwaterd · gerapporteerd" bij Disney en "905.000.000" van EODHD zijn ongewijzigd.
- `geschat` uit de uitkomst gehaald: het merk verdwijnt uit de controle, bij alle vijf. Erin gezet: het staat er.

**Bewijs, gedeelde broncache.** 42 leveringen uit `loop-65` en het register zijn zonder fout gelezen; 15 hebben deze controle, van 13 aandelen.

| Uitkomst | Aandelen |
|---|---|
| Schatting, met merk | Ahold Delhaize, Air Liquide, Airbus, ASML, Disney, Heineken, LVMH, Micron, NextEra, Sligro |
| Geen schatting, zonder merk | Apple, Philip Morris |
| Geen aantal, alleen de reden | Iberdrola |

Waar Verdienkracht het aantal over hetzelfde jaar ook afleidt en toont (Ahold Delhaize, Air Liquide, Airbus en Sligro), is het merk gelijk.

**Controles.** `scripts/check.sh`: 499 tests en de typecontrole groen. `scripts/architectuur.sh`: geen schendingen.
`scripts/opslagcontrole.sh`: 37 van 37 leveringen. Er is geen test toegevoegd: de bestaande regel beslist en het merk is zichtbaar.

**Grens.** De proeven draaien op de rekencode en de weergavecode, niet in een browser. Een bovengrens komt bij deze controle in de
broncache niet voor; de weergave "hoogstens" is daarom niet op echte cijfers gezien. De koersgrafiek viel buiten de vergelijking van
de kaarten; haar cijfers telden wel mee.

<!-- promptmanager-loop-run-trace run=900 -->
### Runspoor AIMM #305

Dit runspoor vat het opgeslagen bewijs van AIMM #305 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #305
- Keten: `Bugfix`
- Branch: `delivery/run-900-nagerekend-aantal-zonder-schattingsmerk` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `a92a353d9b16`, spec `08308f86bcef`

#### Release

- Automatisch geaccepteerd op 2026-12-29 19:22:11 na een positieve acceptatieproef (item #15487).
- Releasecommit: `15f39f8399aa`
- Mergecommit: `e87f9f1b015d`
- Gedeployde commit: `e87f9f1b015d`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `a92a353d9b16`, spec `08308f86bcef`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `a92a353d9b16`, spec `08308f86bcef`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `a92a353d9b16`, spec `08308f86bcef`
- Eerdere controlerondes: 0

#### Hoofdbranch

- Hoofdbranch `c7aa568164d6` samengevoegd vóór de review: merge `15f39f8399aa`
- Controles op het samengevoegde resultaat (item #15478): uitkomst green

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `a92a353d9b16`, spec `08308f86bcef`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #15478): controles green in 235 s, review in 57 s

#### Acceptatieproeven

- Versie `15f39f8399aa`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
