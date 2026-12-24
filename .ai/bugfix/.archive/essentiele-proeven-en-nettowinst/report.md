# Eén eigenaar voor de nettowinstproef en alleen essentiële regressietests

## Symptoom

Bij de controle van de [kasstroomstrategieën](../kasstroomstrategieen/report.md)
is één regel verdeeld gebleven. Daarnaast leggen automatische tests details vast
die geen afzonderlijk risico voor de belegger afdekken. Op f16ddd6:

- [De US-GAAP-strategie](../../../../backend/aimm/normalisatie/ondernemingen/kas/strategieen/us_gaap.py)
  controleert de aansluiting van nettowinst ook als rechtstreeks gemelde
  groepswinst voorgaat. De review telde bij GPC.US 36 van 69 controles
  met direct beschikbare groepswinst. De gedeelde
  [kasstroomverwerking](../../../../backend/aimm/normalisatie/ondernemingen/kasstroom.py)
  kent zelf het nulvereiste voor minderheidsbelang, tegenbewijs en de uitleg.
- [test_gegevensbasis.py](../../../../backend/tests/test_gegevensbasis.py) legt
  zinsbouw, leestekens en volgorde in meldingen vast. Een andere juiste
  formulering kan de bouw blokkeren. Bij
  [test_prijs.py](../../../../backend/tests/test_prijs.py) leveren vier varianten
  van de noteringsgeschiedenis maal drie winstvergelijkingen twaalf proeven
  op. Onderzoek welke combinaties werkelijk apart bewijs leveren.

## Gewenst gedrag

1. De hele specifieke beslissing over vervanging door nettowinst hoort bij
   de US-GAAP-strategie. Pas haar alleen toe als de vervanger aan de orde is.
   Deel de gewone opgaveselectie waar ze dezelfde betekenis heeft. Behoud
   voorrang van rechtstreeks bewijs, het effect van latere deelopgaven,
   beide aansluitingen, de eis aan minderheidsbelang en alle bestaande
   bedragen, grenzen, redenen en herkomst. Geen nieuwe financiële regels.
2. Pas [Automatische tests](../../../../CLAUDE.md#automatische-tests) gericht toe
   op de bestaande suite. Bekijk de suite per risico en verwijder overbodige
   proeven, dubbele varianten en eisen aan toevallige formuleringen waar dat
   aantoonbaar kan. De voorbeelden zijn vertrekpunten. Een essentiële test
   onderscheidt een wezenlijk verkeerde uitkomst van een goede, bijvoorbeeld
   dubbeltelling na een splitsing, het kwijtraken van broncontext of een
   onterecht aanvaarde nettowinst. Behoud die bescherming, ook voor toegang,
   opslag en gegevensverlies. Een gelijk eindbedrag alleen bewijst geen
   overlap. Laat twijfelgevallen staan. Geen streefgetal, nieuwe testlaag,
   wijzigingen aan de testrunner of aan beschermde controles.

## Acceptatie

- Laat op de opgeslagen GPC.US-invoer zien dat de overbodige nettowinstcontrole
  vervalt waar direct bewijs voorgaat. Toon behoud van de uitkomsten met
  de bestaande vergelijking en de gerichte nettowinstproef in
  [test_verdienkracht.py](../../../../backend/tests/test_verdienkracht.py).
- Benoem kort welke tests of varianten verdwijnen, welk risico het behouden
  bewijs afdekt en wat bewust blijft. Laat bij de opgeschoonde meldingsproef
  zien dat verlies van de bevestiging of van een van twee publicaties nog
  wordt opgemerkt. Een wijziging van uitsluitend zinsbouw mag geen fout geven.
  Gebruik een tijdelijke tegenproef waar nuttig. Geen permanent extra script.
- Rapporteer aantallen vóór en na en de al beschikbare controle-uitkomsten
  van de aangeboden versie. Een aparte herhaling bij acceptatie is alleen
  zinvol voor een concreet onbeantwoord risico.

## Reparatie

### Oorzaak

De US-GAAP-strategie toetste de aansluiting van de nettowinst per publicatie, voordat bekend was of een
vervanger nodig was. De gedeelde verwerking besliste daarna zelf over minderheidsbelang, tegenbewijs en uitleg.

### Nettowinst

| Beslissing | Eén plek |
|---|---|
| Of en waarom nettowinst de groepswinst vervangt: beide aansluitingen, minderheidsbelang, tegenbewijs, hele groep, reden en uitleg | `_nettowinst_als_groepswinst` in [us_gaap.py](../../../../backend/aimm/normalisatie/ondernemingen/kas/strategieen/us_gaap.py) |
| Welke actuele opgaven het eens zijn over een winst | `eenduidige_winst` in [kasposten.py](../../../../backend/aimm/normalisatie/ondernemingen/kasposten.py), voor directe winst en vervanger |
| Voorrang van rechtstreeks bewijs | `_groepswinst` in [kasstroom.py](../../../../backend/aimm/normalisatie/ondernemingen/kasstroom.py) |

De strategie geeft haar functie mee met de opgave. De verwerking roept die pas aan als geen enkele opgave de
groepswinst rechtstreeks meldt. Een tegenstrijdig direct bedrag blijft dus open en krijgt geen vervanger.

Alle vergelijkingen zetten `bcb3137` naast de werkmap, op dezelfde invoer uit de broncache, zonder netwerk.

| Proef | Uitkomst |
|---|---|
| GPC.US, aantal aansluitingscontroles | Van 69 naar 15; bij direct bewijs van 36 naar 0 |
| GPC.US, volledige jaarcijfers | Gelijk. 19 kasopgaven: 8 met directe groepswinst, 6 via nettowinst |
| `vergelijk.sh bcb3137` met `loop-65` | 20 ondernemingen, 140 van 140 onderdelen gelijk |
| 12.040 kasopgaven uit `loop-65` en het register, oorspronkelijk en verstoord | Alle gelijk, 2.357 via nettowinst. Elke reden voor open groepswinst kwam voor |
| Tijdelijk vier fouten in de nieuwe regel | Elk opgemerkt door de nettowinstproeven in `test_verdienkracht.py` en `test_sec_aansluiting.py` |

De enige productieroute naar deze regel is `kasopgaven` voor de jaarcijfers. IFRS-opgaven krijgen geen vervanger.
De verstoringen raakten onder meer ontbrekende, tegenstrijdige en latere bedragen, andere perioden en
voortgezette activiteiten.

### Tests

Van 279 naar 270 proeven. Het aantal testfuncties blijft gelijk.

| Wijziging | Wat het behouden bewijs afdekt |
|---|---|
| Vervanging van aandelen in `test_prijs.py`: van 12 naar 4 varianten | Zonder FIRDS, een notering die al jaren liep en alleen een begindatum; bevestigd, afwijkend en ontbrekend vergelijkend cijfer |
| Moment van het jaarverslag in `test_verwachting.py`: van 9 naar 8 varianten | Einde in de eerste week blijft getoetst met de zwaardere variant over de jaargrens |
| Melding in `test_gegevensbasis.py`: gegevens in plaats van zinnen | Soort fout, bronnaam, bestand, verzoek en beide publicaties |
| Eén melding in elk van `test_bronlevering.py`, `test_prijs.py` en `test_operationele_posten.py` | Bestand en soort fout, datum van de splitsing, onderwerp van de reden |

De noteringsgeschiedenis en het vergelijkende cijfer zijn twee losse beslissingen, dus hun volledige kruising
voegt niets toe. Een tijdelijke tegenproef bracht 904 kleine fouten aan in `historie.py`, `koersreeks.py` en
`prijs.py` van Normalisatie. De proeven in `test_prijs.py` merkten er 563 op, geen enkele alleen door een van de
twaalf varianten. De vier behouden varianten merken samen met de andere proeven dezelfde 563 op.

Tegenproef op de melding, met tijdelijke wijzigingen in de code:

| Verandering | Oude proef | Nieuwe proef |
|---|---|---|
| Alleen zinsbouw, leestekens en volgorde | Fout | Goed |
| Hele bevestiging weg, of alleen haar GLEIF-bestand | Fout | Fout |
| Bronnaam EODHD weg, of GLEIF alleen in de bevestiging | Fout | Fout |
| Verzoek bij de bevestiging weg | Fout | Fout |
| Geen toegang gemeld als gewone leesfout | Fout | Fout |
| Eerste of tweede publicatie over hetzelfde boekjaar weg | Fout | Fout |

Bewust gebleven:

- De bescherming van toegang, opslag, opruimen, migratie en gegevensverlies.
- Beide nettowinstproeven: de ene toetst directe voorrang, de andere latere deelopgaven en de rol van de staat.
- Varianten die een andere publicatievorm of schrijfwijze beschrijven, ook waar de tegenproef geen eigen fout vond.
  Zij wijzigde geen zoekpatronen en is daar dus geen bewijs van overlap.
- Korte trefwoorden in andere meldingen, waar zij de reden van een open uitkomst onderscheiden.

### Controles op deze versie

- `check.sh`: 270 proeven geslaagd, inclusief de databaseproeven, en de frontend-types zijn in orde.
- `architectuur.sh`: geen schendingen.
- `opslagcontrole.sh`: 35 van 35 leveringen verwerkt.

### Grenzen

- De tegenproef op varianten dekte een deel van de modules, niet de hele suite. De overige tests zijn alleen gelezen.
- Schermen zijn niet geopend. De jaarcijfers en analyse waarop zij rusten, bleven in de vergelijking gelijk.

<!-- promptmanager-loop-run-trace run=753 -->
### Runspoor AIMM #158

Dit runspoor vat het opgeslagen bewijs van AIMM #158 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #158
- Keten: `Bugfix`
- Branch: `delivery/run-753-essentiele-proeven-en-nettowinst` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `4fc679e95ae4`, spec `eb12935649b3`

#### Release

- Releasecommit: `d56e00fa0d1b`
- Mergecommit: `72ff1bc73f6c`
- Gedeployde commit: `72ff1bc73f6c`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `4fc679e95ae4`, spec `eb12935649b3`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `4fc679e95ae4`, spec `eb12935649b3`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `4fc679e95ae4`, spec `eb12935649b3`
- Eerdere controlerondes: 0

#### Hoofdbranch

- Hoofdbranch `45b820087541` samengevoegd vóór de review: merge `d56e00fa0d1b`
- Controles op het samengevoegde resultaat (item #12942): uitkomst green

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 7, gecontroleerde versie inhoud `4fc679e95ae4`, spec `eb12935649b3`, bevindingen: 2
  - middel: De versoepelde meldingsproeven accepteren bij beschadiging zelfs ‘rapport.zip beschadigd’ zonder levering of bestandskenmerk en blijven groen wanneer de aanduiding van de bevestiging verdwijnt, waardoor verlies van de herstelplek ongemerkt kan blijven en de belegger de getroffen bron moeilijker kan…
  - middel: Door het oktobergeval te verwijderen verwachten alle resterende gedateerde varianten april als uiterste maand, waardoor een tijdelijke berekening die ieder boekjaar in december laat eindigen alle acht proeven doorstaat en voor het boekjaar tot 3 oktober 2026 ten onrechte april 2028 in plaats van ja…
  - Tegelijk met de controles (item #12942): controles green in 66 s, review in 94 s

#### Acceptatieproeven

- Versie `d56e00fa0d1b`: AFKEUREN

#### Eigenaarsbesluiten

- 2026-12-24 02:33:15: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
