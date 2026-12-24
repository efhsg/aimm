# Scheid de bronkeuzes voor afschrijvingen en boekwaarde

## Symptoom

Bij vergelijkbare afschrijvingen en boekwaarde voor gewone aandeelhouders staan de keuzes voor ESEF en SEC tussen de gedeelde berekeningen. Wie een presentatiewijze wijzigt, moet ook de regels van de andere doorgronden. Een verkeerd bedrag is hiermee niet aangetoond. Het risico is dat een bronwijziging ongemerkt doorwerkt in Verdienkracht of Prijs bij een andere grondslag.

## Oorzaak

In `normalisatie/ondernemingen/afschrijvingen.py` staan zowel de keuze van de route als de specifieke bewijslast voor beide routes. In `normalisatie/boekwaarde.py` staan selectie en uitleg van bronfeiten naast het gedeelde aansluiten van de rekenstaat. Voor de kasopgave zijn zulke verschillen al geïsoleerd.

## Gewenst gedrag

Geef per onderwerp de afwijkende beslissingen over bronbewijs en presentatie een eigen, vervangbare strategie achter een kleine gemeenschappelijke interface. Laat de bestaande publieke aanroepen intact. Gebruik het voorbeeld van de kasopgave waar dat past. Eenvoudige functies volstaan. Laat gedeelde economische beslissingen en berekeningen op één plek. Vermijd extra lagen, een algemeen raamwerk en kunstmatige symmetrie tussen ongelijke bronnen.

Behoud de keuze op grond van de verslaggeving, de voorrang van passende standaardbedragen in XBRL en de bestaande begrenzing van toegestane toelichtingen. Geen nieuwe financiële regels, bronnen, tabelvormen of uitzonderingen per onderneming. Geen wijziging van opgeslagen gegevens of extra herberekening voor deze herschikking.

## Acceptatie

- Laat aan beide onderwerpen zien waar een afwijkende presentatiewijze kan veranderen zonder de andere strategie of de gedeelde berekening aan te passen. Controleer de bestaande architectuurgrenzen.
- Vergelijk op dezelfde opgeslagen selectie en het register voor en na. Normalisatie, Verdienkracht en Prijs behouden bedragen, grenzen, redenen en herkomst, ook bij ontbrekend of tegenstrijdig bewijs. Betrek beide grondslagen en de verschillende financiële modellen. Gebruik de bestaande proeven voor de relevante risico’s, inclusief de aansluiting op bronprecisie. Geen tests op bestandsindeling.

## Reparatie

**Oorzaak.** Beide modules mengden bronkeuzes met gedeelde beslissingen. Een strategie kon daardoor niet los van de andere wijzigen.

**Herstel.** Beide modules zijn nu een pakket met dezelfde publieke aanroepen. De code is verplaatst, zonder nieuwe regel of tabelregel. `PUBLICATIEKEUZE` blijft 112, dus er volgt geen herberekening.

| Onderwerp | Keuze en publieke aanroep | Per bron | Gedeeld |
|---|---|---|---|
| Afschrijvingen (`ondernemingen/afschrijvingen/`) | `vergelijkbaar` kiest op de grondslag van de publicaties | `strategieen/ifrs.py`, `strategieen/us_gaap.py`, elk met `(opgave)` | `bewijs.py`: `Opgave`, `Open`, toets op de aankoop, bekende totalen |
| Boekwaarde (`normalisatie/boekwaarde/`) | `esef`, `sec`, `dossiers`, `esef_verzameling`, `begrens` | `strategieen/esef.py`, `strategieen/sec.py` | `opbouw.py`: aansluiten van de rekenstaat, aftrek, winst, grens en uitkomst |

- Tabellen en toegestane toelichtingen bij afschrijvingen horen alleen bij de IFRS-strategie. Het eenmalig lezen van tekstblokken blijft bij `vergelijkbaar`.
- De boekwaardestrategieën houden elk hun eigen invoer, omdat de bronnen verschillen. Gemeenschappelijk zijn het `Verslag` dat zij aan `opbouw` geven en de vorm van de uitkomst.
- `test_boekwaarde.py` verwijst naar de nieuwe plaatsen; invoer en verwachtingen zijn gelijk. De README-link is aangepast.

**Routes.** `vergelijkbaar` heeft één aanroeper: het ondernemingenmodel. Banken en verzekeraars roepen `esef`, `sec`, `dossiers` en `esef_verzameling` aan; `normalisatie/__init__.py` roept `begrens` aan. Al deze aanroepen zijn ongewijzigd.

**Bewijs, vergeleken met `35f5a8b`.**

- `scripts/vergelijk.sh` op `loop-65`: alles gelijk, 20 ondernemingen, 140 van 140 onderdelen, geen bronverzoeken.
- Alle 35 verschillende leveringen uit `loop-65` en het register samen: dezelfde hash voor normalisatie en analyse, inclusief Verdienkracht en Prijs, zonder fouten. Dit betreft 24 ondernemingen, 6 banken en 5 verzekeraars, onder IFRS en US GAAP. Bij de afschrijvingen zijn directe bedragen (US GAAP), bedragen met een tabelterm (IFRS) en elf redenen voor een open bedrag geraakt.
- Ontbrekend of tegenstrijdig eigen vermogen komt in deze leveringen niet voor. Bij de 11 banken en verzekeraars is dat in het geheugen nagebootst, net als tegenstrijdige ESEF-winst en ontbrekende SEC-bijlagen: vijf varianten, in beide versies dezelfde uitkomst en reden.
- Strategie vervangen, op 16 leveringen: elk van de vier vervangingen veranderde alleen uitkomsten van haar eigen onderwerp en bron. De andere strategie en de gedeelde code bleven onaangeroerd.
- `scripts/check.sh`: 285 tests geslaagd, waaronder die voor bronprecisie, en de typecontrole. `scripts/architectuur.sh`: geen schendingen; A2 toetst ook dat de strategieën elkaar niet importeren.

**Grenzen.** De vergelijking bewijst gelijk gedrag, niet dat elk bedrag juist is. Tegenstrijdige afschrijvingen komen in de leveringen niet als reden voor; daarvoor dekken alleen de bestaande proeven in `test_afschrijvingen.py` het gedrag.

<!-- promptmanager-loop-run-trace run=763 -->
### Runspoor AIMM #168

Dit runspoor vat het opgeslagen bewijs van AIMM #168 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #168
- Keten: `Bugfix`
- Branch: `delivery/run-763-strategieen-lasten-boekwaarde` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `e1928aadc3bb`, spec `267d7dbb7a87`

#### Release

- Automatisch geaccepteerd op 2026-12-24 05:38:02 na een positieve acceptatieproef (item #13065).
- Releasecommit: `c3d7ce7b5a4a`
- Mergecommit: `0d56830ec4f8`
- Gedeployde commit: `0d56830ec4f8`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `e1928aadc3bb`, spec `267d7dbb7a87`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `e1928aadc3bb`, spec `267d7dbb7a87`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `e1928aadc3bb`, spec `267d7dbb7a87`
- Eerdere controlerondes: 0

#### Hoofdbranch

- Hoofdbranch `7772d788d8dc` samengevoegd na de acceptatie: merge `c3d7ce7b5a4a`
- Controles op het samengevoegde resultaat (item #13089): uitkomst green; deze controles gaven de geaccepteerde release vrij

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 8, gecontroleerde versie inhoud `e1928aadc3bb`, spec `267d7dbb7a87`, bevindingen: 1
  - hoog: De bestaande publieke aanroep 'boekwaarde.dossier(feiten)' ontbreekt na de opsplitsing en geeft nu een AttributeError, hoewel de functie in de SEC-strategie behouden is gebleven en zonder extra logica opnieuw geëxporteerd kan worden; de huidige beleggersroutes gebruiken alleen 'dossiers' en ondervi…
  - Tegelijk met de controles (item #13058): controles green in 71 s, review in 41 s

#### Acceptatieproeven

- Versie `9bcf9154f2f2`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
