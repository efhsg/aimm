# Prijs valt uit bij een ISIN-wissel zonder vergelijkbare winst

## Symptoom

Open punt uit AIMM #359. Op 6eb4e3b8 in de eigen testomgeving met
`sh scripts/klaarzetten.sh SAMPO.HE` (loop-65 nr. 12, Sampo Oyj A).
De stappen van Mijn aandelen via _werk_prijskern_bij voor achtereenvolgens
de koers, de overige bronnen buiten FIRDS en ten slotte alleen FIRDS
geven eerst de slotkoers van 30 december 2026 (10,57 EUR) en bewaren
ook dividend en splitsingen. Bij FIRDS mislukt de aanvulling. De
achtergrondtaak logt een TypeError. Ook rechtstreeks openen via
_werk_prijs_bij reproduceert die fout. De aanvulling wordt niet bewaard.

## Oorzaak

FIRDS toont op 2 oktober 2023 de overgang van FI0009003305 naar
FI4000552500. Normalisatie begrenst de reeks op die dag. In wissel._weeg
staat geen_verslag zowel voor een ontbrekend bruikbaar verslag vóór de
wissel als voor het ontbreken van een bruikbaar vergelijkingspaar.
De wissel bevat dan geen voor, na of winst. Analyse behandelt in
koersverantwoording._wisselreden de resterende redenen als een bewezen
vergelijkbare winst zonder bevestiging van één-op-één-omruil.
Bij deze invoer leest gelijk() het boekjaar uit None. Daardoor breekt
de hele berekening af bij het opstellen van de uitleg in koerskaart.
De bestaande proeven in test_prijs.py voor geen_verslag controleren
de keuze van Normalisatie, maar lieten deze uitval in Analyse door.

## Gewenst gedrag

Analyse verklaart de grens bij een ISIN-wissel met het bewijs dat
Normalisatie levert. Zonder bruikbare vergelijking van de winst per
aandeel blijft duidelijk waarom de oudere koersen niet meetellen.
De uitleg veronderstelt geen gelijke winst of omruilverhouding.
De koersaanvulling en Prijs blijven bruikbaar, ook als het bewijs
onvolledig is. De bestaande selectie van vergelijkbare koersen en
de onderbouwde uitleg bij een bewezen overgang blijven intact.

## Acceptatie

Herhaal in de testomgeving de genoemde route voor Sampo met de
FIRDS-gegevens. Controleer dat de aanvulling bewaard blijft en Prijs
ook bij heropenen de laatst geleverde koers toont. Bij de volledige
historie begint de lijn op 2 oktober 2023 met de reden voor de grens.
Controleer ook de andere kant van de keuze bij Shell Amsterdam uit
de broncache. De bewezen overgang op 31 januari 2022 laat de lijn
met de bestaande onderbouwing doorlopen over die datum.

## Reparatie

**Oorzaak.** `_wisselreden` in `analyse/koersverantwoording.py` gebruikte de zin voor `onbevestigd`
ook voor elke reden die zij niet kende. Die zin noemt twee verslagen en hun gelijke winst;
bij `geen_verslag` levert Normalisatie die niet.

**Herstel.** De zin over vergelijkbare winst hoort nu alleen bij `onbevestigd`. `geen_verslag`
krijgt een eigen uitleg zonder winst of omruilverhouding: AIMM vindt geen bruikbare
jaarverslagen van vóór en na die dag waarvan de verwaterde winst per aandeel te vergelijken is.
Die zin klopt zowel zonder bruikbaar verslag vóór de wissel als zonder vergelijkingspaar.
De tak voor een wissel zonder reden is weg, want Normalisatie geeft bij elke begrensde wissel
een reden. Normalisatie en de selectie van koersen zijn niet gewijzigd.

**Bereik.** Elke berekening van Prijs stelt deze uitleg op via `koerskaart`. Het herstel geldt
dus voor het bijwerken vanuit Mijn aandelen, het openen van Prijs en alles wat de opgeslagen
uitkomst leest. De uitleg geldt ook als de wissel na een eerdere bewezen wissel komt (`voorganger`).
`PRIJSVERSIE` blijft gelijk: de mislukte berekening is nooit bewaard en de andere teksten
zijn ongewijzigd. De volgende opening haalt FIRDS opnieuw op.

**Bewijs**, op 1 januari 2027 in de eigen testomgeving, met echte koersen en FIRDS:

| Invoer | Vóór | Na |
|---|---|---|
| `SAMPO.HE`, `loop-65` nr. 12: koers, overige bronnen, FIRDS, daarna twee keer openen | TypeError bij FIRDS en bij openen; FIRDS niet bewaard | Alle stappen slagen, FIRDS bewaard, 10,57 EUR van 30 december 2026; lijn vanaf 2 oktober 2023 met de reden |
| `SHELL.AS`, leveringen uit het register, zelfde stappen | Niet gemeten | 47,06 EUR van 31 december 2026; lijn loopt door over 31 januari 2022 met −2,78 USD over 2020 in beide verslagen en de omruil van A en B |
| Shell Amsterdam met alleen de levering uit `loop-65` (zonder SEC-verslagen van vóór ESEF) | Niet gemeten | `geen_verslag`: lijn vanaf 31 januari 2022 met de nieuwe uitleg |

Bij Sampo bevatten de verslagen van vóór de wissel (2020–2022) geen bruikbare winst per aandeel.
De bestaande proef over de ISIN-wissel in `test_prijs.py` laat Analyse nu ook elke reden
uitleggen. `test_prijs.py` (174 proeven) en de architectuurcontrole slagen.

**Grenzen.** De stappen zijn rechtstreeks in de API-container aangeroepen, niet via de browser.
Voor Shell Amsterdam is in de testdatabase de notering van de klaargezette Londense regel
omgezet naar `SHELL.AS`. Wie de proef herhaalt, heeft de levering uit het register nodig:
`klaarzetten.sh` kent alleen `SHEL.LSE` uit `loop-65`, en die mist het bewijs voor de overgang.

<!-- promptmanager-loop-run-trace run=955 -->
### Runspoor AIMM #360

Dit runspoor vat het opgeslagen bewijs van AIMM #360 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #360
- Keten: `Bugfix`
- Branch: `delivery/run-955-prijs-zonder-vergelijkbare-verslagen` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `bc4816e0df6b`, spec `2516a84b7546`

#### Release

- Automatisch geaccepteerd op 2027-01-01 16:03:51 na een positieve acceptatieproef (item #16668).
- Releasecommit: `5bf9f437ecd0`
- Mergecommit: `9da737ca7aae`
- Gedeployde commit: `9da737ca7aae`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `bc4816e0df6b`, spec `2516a84b7546`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `bc4816e0df6b`, spec `2516a84b7546`
- Opdracht `sh scripts/opslagcontrole.sh --bij-wijziging`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `bc4816e0df6b`, spec `2516a84b7546`
- Eerdere controlerondes: 0

#### Hoofdbranch

- Hoofdbranch `4efef60f87aa` samengevoegd vóór de review: merge `5bf9f437ecd0`
- Controles op het samengevoegde resultaat (item #16663): uitkomst green

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `bc4816e0df6b`, spec `2516a84b7546`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #16663): controles green in 160 s, review in 23 s

#### Acceptatieproeven

- Versie `5bf9f437ecd0`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
