# Stap 07f — Koers tegenover gemiddelde winst: verslag

## Resultaat

Op **Prijs** staat in de tegel koers / winst een licht gevuld punt: de koers gedeeld door de gemiddelde winst per aandeel over de
vergelijkbare jaren van de laatste vijf. De tegel verwaterde winst per aandeel toont een staaf per boekjaar en het gemiddelde als
streeplijn. **Bekijk bedragen** toont per jaar het gemelde bedrag met **Herkomst**, elke omrekening, het gemiddelde en de uitkomst.
Er is geen nieuwe bron of opvraag.

| Beslissing | Plaats |
|---|---|
| Op welke aandelenbasis een jaarwinst staat en of die vaststaat | `backend/aimm/normalisatie/historie.py`, veld `nu` per bedrag |
| Welk gemeld bedrag voor een soort aandelen geldt | `voor_soort` in `backend/aimm/aandelensoort.py`, gedeeld door Normalisatie en Analyse |
| Welke jaren meetellen, het gemiddelde, `≈` en de verhouding | `_gemiddelde_winst` in `backend/aimm/analyse/prijs.py` |
| Punt, staven en teksten | `frontend/app/gemiddeldewinst.tsx`, `winststaven.tsx` en `winstschaal.tsx` |

README, [ontwerp](../../../../../docs/ontwerp/design.md), roadmap en Netflix-schets zijn bijgewerkt; de laatste twee naar 40,2 zonder `≈`.

## Bewijs

**Vastgelegde koersen van 21 december 2026**, met de jaarcijfers uit de broncache en zonder netwerk:

| Aandeel | Gemiddeld | Koers / gemiddelde winst | Koers / winst van 07 |
|---|---:|---:|---:|
| Shell · Amsterdam | 3,332 USD | 14,3 | 15,9 |
| Ahold Delhaize | 2,208 EUR | 16,2 | 14,3 |
| Netflix | 1,567 USD | 40,2 | 24,9 |
| Disney | 3,642 USD | 35,9 | 23,2 |
| Sligro | ≈ 0,084 EUR | ≈ 109 | 16,9 |

| Geval | Uitkomst |
|---|---|
| Ahold Delhaize met alleen het laatste verslag | Open, met 2024 en 2025 |
| Sligro zonder 2022 | −0,1125 EUR, "Niet zinvol"; het venster begint in 2020, dus een ouder jaar vult niet aan |
| Air Liquide 2020–2024 zonder bonusuitgiften in de splitsingslijst | 2020–2023 vallen af met de reden, alleen 2024 telt; open |
| Air Liquide zonder de uitgifte van 2024 in de lijst en met een uitsplitsing naar gewone aandelen vanaf het verslag over 2024 | Open: 5,87 tegenover 5,33 EUR over 2023 blijft onverklaard. Met de volledige lijst 41,2 |
| Netflix met een nagebootste correctie van 2,53 naar 2,40 USD | Koers / winst 26,3. **Bekijk bedragen** toont 2,40 USD met de Herkomst van de correctie en de reden waarom 2025 niet meetelt in het gemiddelde |
| ING en NN | De melding van 07 |
| Ford, verlies in 2025 | 14,6 op het gemiddelde; koers / winst op de jaarwinst niet zinvol |

- **Onverklaarde verschillen.** In 21 reguliere ondernemingen uit de broncache wijken alleen bij Air Liquide en Iberdrola alle
  vergelijkende cijfers af zonder splitsing. Beide geven aandelen uit als bonus of dividend. Bij geen andere onderneming valt een jaar daardoor af.
- **Echte app.** Alle acht aandelen zijn geopend met live koersen van 22 december 2026, op 1280, 900 en 390 px. Netflix toont
  40,3 (63,22 USD), Sligro ≈ 110 (9,28 EUR). De pagina loopt nergens over.
- **Air Liquide live.** EODHD noemt de uitgiften van 2022, 2024 en 2026 nu wel, elk elf voor tien. Alle vijf jaren tellen dan mee: 4,47 EUR en 41,2.
- **Nagebootst op het scherm:** afgevallen jaren, "Niet zinvol", en Shell met drie punten (10,6 · 14,3 · 15,9).
- **Verder gelijk.** Op dezelfde invoer (13 noteringen) geven de startversie en deze versie dezelfde analyse van
  Verdienkracht en dezelfde overige uitkomsten van Prijs. Alleen de vervallen vorige jaarwinst, het nieuwe gemiddelde en het versienummer zijn buiten de vergelijking gehouden.
- **Controles.** `test_prijs.py` 115 geslaagd, typecheck zonder fouten en `architectuur.sh` zonder schendingen op deze versie. De volledige `check.sh`
  en `opslagcontrole.sh` (33 van 33 leveringen) waren groen vóór de laatste wijziging van de soortregel en de tabelrij.

Eén nieuwe test met zes gevallen bewaakt de aandelenbasis: een fout daarin geeft een aannemelijk maar verkeerd getal.

## Keuzes

- **Eén gelijk vergelijkend cijfer volstaat als bewijs.** Een bonusuitgifte verandert elk vergelijkend cijfer. Wijkt alleen het laatste
  jaar af en is een ouder jaar gelijk, dan is de winst herzien en niet de aandelenbasis.
- **Verslagen met en zonder uitsplitsing zijn vergelijkbaar voor het gewone aandeel**, niet voor een preferent aandeel. De regel geldt ook voor
  de bevestiging en de schaalfout van 07b.
- **Koers / winst van 07 houdt haar eigen jaarwinst.** Wijkt het bedrag voor het gemiddelde af of blijft het open, dan staat de gebruikte jaarwinst
  in een eigen rij.
- **Een ontbrekend verslag maakt eerdere jaren niet onzeker**, tenzij het jaarverslag of de koersreeks wijst op een vervanging van aandelen.
- **Vanaf 100 vervalt bij `≈` de decimaal**, zoals de spec bij Sligro toont.
- `≈ 18,2` in de statusregel noemt nu de waarde, omdat er twee geschatte punten kunnen staan.

## Resterende risico's

- ESEF geeft één gedeeld jaar per verslag. Een gewone herziening van dat jaar laat dan ook alle eerdere jaren afvallen, met de reden.
- Een bonusuitgifte na het laatste jaarverslag die niet in de splitsingslijst staat, ziet AIMM niet. Dat geldt ook voor koers / winst van 07.
- Mist bij Shell, Ahold Delhaize of Sligro de zoekopdracht bij de SEC, dan ontbreekt het punt over twaalf maanden tot **Opnieuw ophalen**.
- Er is geen architectuurconflict gevonden.

<!-- promptmanager-loop-run-trace run=722 -->
## Runspoor AIMM #127

Dit runspoor vat het opgeslagen bewijs van AIMM #127 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #127
- Keten: `Implementation`
- Branch: `delivery/run-722-07f-koers-tegenover-gemiddelde-winst` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `df33027e4d4d`, spec `71bca9f598a0`

### Release

- Releasecommit: `91c20ac07e18`
- Mergecommit: `f98b1dd9a130`
- Gedeployde commit: `f98b1dd9a130`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `df33027e4d4d`, spec `71bca9f598a0`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `df33027e4d4d`, spec `71bca9f598a0`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `df33027e4d4d`, spec `71bca9f598a0`
- Eerdere controlerondes: 1

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `ad19a4fbc3d2`, spec `71bca9f598a0`, bevindingen: 2
  - hoog: De controle op een gewijzigde aandelenbasis vergelijkt uitsluitend identieke soortcodes, terwijl de analyse zowel ‘alle’ als ‘gewoon’ voor een gewoon aandeel accepteert: bij de opgeslagen Air Liquide-cijfers met de bonusuitgifte van 2024 verwijderd en vanaf dat verslag expliciete uitsplitsing naar …
  - middel: Bekijk bedragen vervangt de bron van de actuele jaarwinst volledig door de historische selectie, waardoor bij een gecorrigeerde SEC-indiening met afwijkende bedragen de belegger de nog getoonde jaarverhouding niet meer kan herleiden: een nagebootste Netflix-correctie van 2,53 naar 2,40 USD leverde …
  - Tegelijk met de controles (item #12462): controles green in 30 s, review in 102 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `df33027e4d4d`, spec `71bca9f598a0`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #12469): controles green in 31 s, review in 34 s

### Acceptatieproeven

- Versie `91c20ac07e18`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-23 03:49:35: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
