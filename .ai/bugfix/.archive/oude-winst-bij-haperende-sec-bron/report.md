# Oude jaarwinst telt door als twee SEC-bronnen tegelijk haperen

## Symptoom

De kaart “Volgde de koers de winst?” uit
[07j](../../../features/.archive/07j-volgde-de-koers-de-winst/spec.md) laat de winst van
het vorige boekjaar doortellen in één nagebootst geval. De SEC-lijst met
indieningen noemde het nieuwe jaarverslag al, maar ontbreekt bij een volgende
verversing, terwijl de jaarfeiten in Companyfacts nog achterlopen. De kaart
rekent dan met de oude winst en schrijft een koersstijging aan winst toe.
Volgens de spec hoort het nieuwe boekjaar vanaf de indieningsdag een open vak
te krijgen.

Geen echte levering in de gedeelde broncache toont dit. De review van
[AIMM #227](../../../features/.archive/07j-volgde-de-koers-de-winst/report.md) vond het
met een nagebootste proef (R4-F1, eerder R3-F1). De tegel koers / winst toont
in dat geval dezelfde oude winst, dus de pagina spreekt zichzelf niet tegen.
Na een volgende geslaagde verversing herstelt het vanzelf.

## Reproductie en mogelijke oorzaak

Neem de levering van Netflix (`NFLX.US`). Bootst na dat de indiening van het
jaarverslag op 23 januari 2026 al in een eerdere levering stond. Laat bij de
volgende verversing de SEC-lijst ontbreken en Companyfacts de jaarfeiten over
2025 nog niet bevatten. Een koers van 80 naar 100 USD geeft dan 50,4 keer de
oude winst en een leeszin over winstgroei, in plaats van een open vergelijking.

Het bouwverslag van 07j noemt twee plekken. `prijsreeks` weegt alleen nieuwere
leveringen mee, waardoor een eerder bewezen indiening verdwijnt. En
`beoordeel` in Opruimen bewaart op `main` een oudere levering niet om dit
bewijs. De tegel koers / winst volgt de regels van 07 en kan in hetzelfde
geval nog de vorige jaarwinst tonen terwijl de kaart open is. Een oudere 10-K
zonder XBRL die de meegeleverde SEC-lijst niet meer noemt, blijft om dezelfde
reden onbekend.

## Gewenst gedrag

Een jaarverslag dat een eerdere levering aantoonbaar noemde, blijft bekend, ook
als de SEC-lijst bij een volgende verversing ontbreekt en Companyfacts nog
achterloopt. Vanaf de indieningsdag telt de winst van het vorige boekjaar niet
meer door. Staat de nieuwe winst nog niet vast, dan toont de strook een open vak
met de reden, is koers / winst onderbroken en is de leeszin open. De koerslijn
en haar verandering blijven staan.

## Acceptatie

- Herhaal de nagebootste proef met Netflix. Vanaf 23 januari 2026 toont de
  strook een open vak voor 2025 met de reden.
- Koers / winst is over die dagen onderbroken en de leeszin is open.
- De koerslijn en haar verandering blijven staan.
- Met de echte leveringen van Netflix en TotalEnergies zijn de uitkomsten uit
  het bouwverslag van 07j gelijk gebleven.

## Reparatie

**Besluit buiten de letter van het rapport:** de tegel koers / winst houdt volgens 07 de laatst gelezen jaarwinst, maar meldt nu
dat er al een nieuwer jaarverslag is. Zonder die regel zou zij de open kaart op dezelfde pagina onverklaard tegenspreken.

### Oorzaak

Dat een jaarverslag bestaat, telde alleen als de gekozen of een nieuwere levering het noemde. `prijsreeks` woog oudere leveringen
niet mee, en Opruimen verwijderde ze zonder naar dit bewijs te kijken.

### Herstel

| Module | Wijziging |
|---|---|
| Normalisatie | `verslagbewijs` beslist per boekjaar welke andere levering, ouder of nieuwer, een jaarverslag als enige of eerder aantoont. `prijsreeks` neemt dat over |
| Applicatie, Opruimen | `beoordeel` bewaart precies de leveringen die `verslagbewijs` noemt, voor de keuze van de database en die van het register. Kent de gekozen levering het verslag weer, dan verdwijnt de oude alsnog |
| Normalisatie, SEC-lijst | Een periode die niet vóór de indieningsdag eindigt, telt niet als boekjaar. Bij Genuine Parts noemt een aanvulling van 9 augustus 2019 over 2018 haar indieningsdag als periode. Daardoor gold 2019 een half jaar te vroeg als bekend. Met het nieuwe bewaren zou zo'n fout blijvend zijn |
| Analyse en Rapportage | `nieuwer_verslag` bij koers / winst geeft de reden uit het laatste vak. De tegel toont die, ook bij banken en verzekeraars |

De versies van de publicatiekeuze (148) en van Prijs (30) zijn verhoogd, zodat opgeslagen uitkomsten bij openen opnieuw worden berekend.

### Bewijs

Gerekend met de oude en de nieuwe code op echte leveringen uit de broncache en de opgeslagen koersen tot en met 22 tot 24 december 2026.
In elk geval kent een eerdere levering het jaarverslag en mist de gekozen, latere levering het. De koersverandering over 1 jaar is
overal gelijk gebleven en de leeszin is nu overal open met de reden.

| Nagebootst | Voor | Na |
|---|---|---|
| Netflix, eerder alleen in de SEC-lijst; daarna geen lijst en Companyfacts zonder 2025 | Winst 2024 telt door tot 24 december 2026, koers / winst 33,1 | Open vak 2025 vanaf 23 januari 2026; koers / winst loopt tot 22 januari (42,1) |
| Netflix, eerder ook met de winst in Companyfacts | Hetzelfde | Hetzelfde |
| Bank of America (bank) | Winst 2024 telt door | Open vak 2025 vanaf 25 februari 2026 |
| Micron (gebroken boekjaar) | Winst 2025 telt door | Open vak 2026 vanaf 9 oktober 2026 |
| Disney (gebroken boekjaar) | Winst 2025 telt door | Open vak 2026 vanaf 17 november 2026 |
| TotalEnergies, een later ESEF-register noemt het verslag over 2025 niet | Winst 2024 telt door | Open vak 2025 vanaf 27 maart 2026 |

De proef gebruikt de echte koersen in plaats van de koers van 80 naar 100 USD uit het rapport.

**Echte leveringen.** Voor de negen aandelen met opgeslagen koersen, waaronder Netflix en TotalEnergies, is de hele uitkomst van Prijs
gelijk, op de versienummers na. Van alle 41 leveringen in het register en de vaste lijsten verandert alleen de vermelding bij Genuine Parts.

**Controles.** 437 backendtests, TypeScript en de architectuurcontrole slagen. Twee bestaande tests zijn uitgebreid: bewijs uit een oudere
levering en de valse periode, en het bewaren en later verdwijnen van zo'n levering in een echte database. De nieuwe regel in de tegel is
niet in de browser bekeken.

### Grenzen

- Een oudere 10-K die uit de SEC-lijst verdwijnt, blijft via dezelfde regel bekend zolang een bewaarde levering haar noemt. Noemde geen
  bewaarde levering haar, of is die al eerder opgeruimd, dan blijft zij onbekend. Dat bewijs is er niet.
- Trekt een bron een vermelding terecht in, dan blijft het jaarverslag toch bekend zolang geen andere levering eerder bewijs geeft. AIMM
  kan een correctie niet onderscheiden van een haperende bron. In de broncache spreken leveringen van dezelfde onderneming elkaar hierin
  niet tegen.

<!-- promptmanager-loop-run-trace run=824 -->
### Runspoor AIMM #229

Dit runspoor vat het opgeslagen bewijs van AIMM #229 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #229
- Keten: `Bugfix`
- Branch: `delivery/run-824-oude-winst-bij-haperende-sec-bron` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `92fd28b8b5c7`, spec `b994e8cfadd9`

#### Release

- Automatisch geaccepteerd op 2026-12-26 16:53:05 na een positieve acceptatieproef (item #14218).
- Releasecommit: `073e6a88466b`
- Mergecommit: `50084b34b264`
- Gedeployde commit: `50084b34b264`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `92fd28b8b5c7`, spec `b994e8cfadd9`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `92fd28b8b5c7`, spec `b994e8cfadd9`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `92fd28b8b5c7`, spec `b994e8cfadd9`
- Eerdere controlerondes: 0

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `92fd28b8b5c7`, spec `b994e8cfadd9`, bevindingen: 2
  - hoog: Bij de overgang van publicatiekeuze 147 naar 148 sluit verslagbewijs een bevestigde oudere levering uit zodra haar bronbestand niet opnieuw leesbaar is, hoewel de indiening opgeslagen blijft, waardoor de nagebootste Netflix-proef op 23 januari 2026 opnieuw 50,4 keer de winst van 2024 toont in plaat…
  - middel: Prijsreeks selecteert en sorteert de bevestigde leveringen voor tussentijdse berichten en verslagbewijs herhaalt vrijwel dezelfde selectie en sortering voor jaarverslagen, ook wanneer er geen tussentijds bericht is, zodat bij elke prijsopvraag vermijdbaar werk overblijft.
  - Tegelijk met de controles (item #14211): controles green in 80 s, review in 135 s

#### Acceptatieproeven

- Versie `073e6a88466b`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
