# Voorbehoud bij rendement noemt jaren buiten de gekozen periode

## Bronproef en symptoom

AIMM #195, R1-F1. Lees via Opslag de opgeslagen levering van DIS.US, normaliseer en
analyseer. Kies bij Verdienkracht vijf jaar. Het rendement over 2022–2026 is gemiddeld
5,7%, met 9,0% in 2026. Het voorbehoud over het weggelaten deelnemingsresultaat in
kapitaal.voorbehoud noemt ook 2019 en 2021. De analyse maakt de melding over de hele
reeks. De belegger kan daardoor denken dat oudere jaren meetellen.

## Verwacht en te toetsen

Toon uitsluitend de geraakte jaren uit de gekozen periode, ook naast een tweede aandeel.
Bij Disney blijven alle vijf jaren 2022–2026 in het voorbehoud. Bij de volledige reeks
blijven 2019 en 2021 zichtbaar en blijft 2020 buiten de opsomming. Controleer ook een
periode zonder geraakt jaar en een met slechts enkele geraakte jaren. Behoud de cijfers,
de beperkingen bij Shell en TotalEnergies en de afwezigheid ervan bij Ahold en Walmart.
Leid de jaren af uit de onderbouwing zonder nieuwe bronvraag of regels per bedrijf.

## Reparatie

**Oorzaak.** `backend/aimm/analyse/ondernemingen.py` maakte het voorbehoud eenmaal over alle boekjaren en zette het op
`kapitaal.voorbehoud`. Rapportage kort alleen de jaarrijen in tot de gekozen periode, niet deze tekst.

**Herstel.** Analyse maakt het voorbehoud nu per periode, uit dezelfde jaren als het gemiddelde ernaast:
`kerncijfers.perioden[5 of 10].rendement.voorbehoud`, met de geraakte jaren en de tekst. De regel die een jaar als geraakt
aanwijst en de woorden zijn ongewijzigd. Alle schermen lezen het via één functie, `rendementsvoorbehoud` in
`frontend/app/verdienkracht/index.tsx`. `ANALYSEVERSIE` gaat van 37 naar 38, zodat opgeslagen uitkomsten zonder bronvraag
worden herrekend. De roadmap noemde deze fout nog als open; die regel is aangepast.

**Routes.** Nagelopen in de testomgeving met Disney en Shell uit `proef-09k-28`:

| Route | Uitkomst bij Disney |
|---|---|
| Kaart Rendement en kerncijfertegel, vijf jaar | 2022–2026; gemiddeld 5,7%, laatste jaar 9,0% |
| Dezelfde, tien jaar | 2019 en 2021 tot en met 2026, zonder 2020 |
| Vergelijking met Shell | 2022–2026; bij Shell 2021–2025 |
| Cijferpakket, ook voor een gesprek | Gelijk aan de kaart, bij vijf en tien jaar |
| Openingsvraag bij de kaart Rendement | "met voorbehoud" bij 2026 |

De openingsvraag noemt een cijfer nu alleen "met voorbehoud" als het getoonde jaar zelf is geraakt. Voorheen gebeurde dat
bij elk geraakt jaar in de reeks. Dit volgt uit de code; in de broncache heeft geen onderneming nu een recent rendement
zonder en een ouder rendement met dit voorbehoud.

**Bewijs over alle leveringen.** De 36 leveringen uit `loop-65` en het register zijn met de oude en de nieuwe code
genormaliseerd en geanalyseerd. Buiten dit voorbehoud en het versienummer is elke analyse-uitkomst gelijk. Shell (beide
noteringen) en TotalEnergies houden 2021–2025. Ahold Delhaize en Walmart houden geen voorbehoud.

| Randgeval | Vijf jaar | Tien jaar |
|---|---|---|
| Enkele geraakte jaren: Airbus, ongewijzigde levering | 2021–2022 | 2021–2022 |
| Enkele geraakte jaren: Disney, reeks afgekapt na 2021 | 2019, 2021 | 2019, 2021 |
| Geen geraakt jaar: Disney, reeks afgekapt na 2018 | geen | niet getoetst |
| Geen geraakt jaar in de korte periode: Disney, tegenproef vanaf 2022 weggehaald | geen | 2019, 2021 |

`scripts/check.sh` (417 tests en TypeScript), `scripts/architectuur.sh` en `scripts/opslagcontrole.sh` zijn groen. Er is geen
nieuwe test toegevoegd: de fout is zichtbaar op het scherm en de regel staat op één plek.

**Grens.** Cijfers die al bij een gesprek zijn vastgelegd, wijzigen niet. Zo'n oudere uitkomst heeft alleen de tekst over alle
boekjaren. Rapportage blijft die tonen, omdat de beperking anders zou verdwijnen. In de database van de app geldt dat op
26 december 2026 voor één vastlegging, van Shell. Daar vallen de genoemde jaren 2021–2025 samen met de periode van vijf jaar.
Wie vóór de nieuwe versie een gesprek over Disney vastlegt, houdt daarin de oude tekst tot die overstapt op de cijfers van nu.

### Vervolg: oudere uitkomsten en de omloop (A1-F1)

Dit vervangt de alinea **Grens** hierboven en de uitleg over de openingsvraag waar die ervan afwijkt.

**Oorzaak.** De terugval voor oudere uitkomsten behandelde een tekst over alle boekjaren alsof die over de gekozen periode
ging en merkte elk jaar daarvan als geraakt aan. De vergelijking leest alleen wat is opgeslagen en kan zo'n uitkomst dus
tonen tot zij is herrekend. Daarnaast gaf de openingsvraag het voorbehoud van het rendement door aan alle maten van de kaart.

**Herstel.** In `rendementsvoorbehoud` (`frontend/app/verdienkracht/index.tsx`), de ene functie die alle schermen gebruiken:

- Omvat de periode alle boekjaren van een oudere uitkomst, zoals bij tien jaar, dan klopt de oude tekst en blijft die staan.
- Anders staat er een neutrale tekst zonder jaartallen: het bedrijfsresultaat kan het deelnemingsresultaat weglaten, en
  voor welke jaren van deze periode dat geldt, is niet bekend. Dat geldt voor elke onderneming. Bij Shell zijn daardoor ook de
  jaren weg die toevallig wel klopten, tot de uitkomst is herrekend.
- De openingsvraag (`frontend/app/dialoog/kaartcijfers.ts`) noemt een ouder rendement "mogelijk met voorbehoud".

De openingsvraag geeft dit voorbehoud alleen nog aan het rendement. De omloop bevat het bedrijfsresultaat niet. Ook de marge
krijgt het niet meer: het voorbehoud gaat over een teller zonder en een noemer met deelnemingen, en de marge deelt door
netto-omzet. De kerncijfertegel van de marge toonde het al niet. "Afgeleid volgens AIMM" blijft bij de marge staan, net als
elk eigen voorbehoud van marge en omloop bij de omzet.

**Proef.** In de testomgeving zijn Disney en Shell met de code van `94cff2b` opnieuw geanalyseerd en als versie 37 bewaard.

| Route | Disney, oude uitkomst | Disney, nieuwe uitkomst |
|---|---|---|
| Vergelijking met Shell (vijf jaar) | Neutrale tekst, geen jaartal | 2022–2026 |
| Cijferpakket, vijf jaar | Neutrale tekst, geen jaartal | 2022–2026 |
| Cijferpakket, tien jaar | 2019 en 2021 tot en met 2026 | 2019 en 2021 tot en met 2026 |
| Openingsvraag, rendement 2026 | "mogelijk met voorbehoud" | "met voorbehoud" |
| Openingsvraag, marge en omloop 2026 | Geen voorbehoud | Geen voorbehoud |

Shell toont in de vergelijking met een oude uitkomst dezelfde neutrale tekst. De vergelijking is ook getoetst met Disney nieuw
en Shell oud: elke kolom volgt haar eigen uitkomst. Het gemiddelde (5,7%) en het laatste jaar (9,0%) van Disney blijven gelijk.
Voor de openingsvraag met een oude uitkomst is die uitkomst in de browser in de vastgelegde cijfers gezet, omdat het openen
van Verdienkracht haar anders eerst herrekent. `scripts/check.sh` (417 tests en TypeScript) en `scripts/architectuur.sh` zijn
groen. De analyse is in deze stap niet gewijzigd; het bewijs over de 36 leveringen hierboven is hergebruikt.

**Grens.** Vastgelegde cijfers, berichten en modelinvoer van eerdere gesprekken zijn niet gewijzigd. Wie de cijfers van zo'n
gesprek opent of er verder in vraagt, ziet bij een kortere periode wel de neutrale tekst, want Rapportage maakt die weergave
steeds opnieuw.

<!-- promptmanager-loop-run-trace run=810 -->
### Runspoor AIMM #215

Dit runspoor vat het opgeslagen bewijs van AIMM #215 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #215
- Keten: `Bugfix`
- Branch: `delivery/run-810-voorbehoud-binnen-gekozen-jaren` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `6eb2ad81bdea`, spec `cbcc1a7cacc2`

#### Release

- Releasecommit: `4e6ffc4ed8ef`
- Mergecommit: `976227a6703d`
- Gedeployde commit: `976227a6703d`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run:
  - 2026-12-26 05:10:24: eigenaar via MCP wees af de release: De afgesproken periodezuiverheid geldt ook naast een tweede aandeel met nog opgeslagen oudere analyse. R1-F1: rendementsvoorbehoud valt terug op alle jaren. Behoud de waarschuwing zonder jaren buiten de keuze te suggereren, bijvoorbeeld met een neutrale tekst dat de betrokken jaren voor deze period…

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `6eb2ad81bdea`, spec `cbcc1a7cacc2`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `6eb2ad81bdea`, spec `cbcc1a7cacc2`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `6eb2ad81bdea`, spec `cbcc1a7cacc2`
- Eerdere controlerondes: 1

#### Hoofdbranch

- Hoofdbranch `a17127260f44` samengevoegd vóór de review: merge `c64fe2ff2f29`
- Controles op het samengevoegde resultaat (item #13953): uitkomst green
- Hoofdbranch `7b5d21c1767a` samengevoegd vóór de review: merge `4e6ffc4ed8ef`
- Controles op het samengevoegde resultaat (item #13969): uitkomst green

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `3eb42ae56d38`, spec `cbcc1a7cacc2`, bevindingen: 2
  - hoog: Zolang de achtergrondherberekening na de start nog loopt of als die mislukt, leest de vergelijking de oude opgeslagen analyse en toont de terugval bij Disney voor vijf jaar opnieuw 2019 en 2021 naast het gemiddelde over 2022–2026, zonder duidelijk te maken dat die jaren buiten de berekening vallen.
  - middel: De openingsvraag past het rendementsvoorbehoud toe op alle drie de maten, waardoor bij Disney ook de kapitaalomloop van 61,2 in 2026 als beperkt verschijnt terwijl het weggelaten deelnemingsresultaat geen onderdeel is van die berekening.
  - Tegelijk met de controles (item #13953): controles green in 72 s, review in 133 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `6eb2ad81bdea`, spec `cbcc1a7cacc2`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #13969): controles green in 87 s, review in 73 s

#### Acceptatieproeven

- Versie `c64fe2ff2f29`: geen gevraagde controles
- Versie `4e6ffc4ed8ef`: geen gevraagde controles

#### Eigenaarsbesluiten

- 2026-12-26 05:10:24: release afgewezen via MCP
- 2026-12-26 05:14:44: release geaccepteerd via MCP

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
