# Eén ophaaltijd en herkenbare herstelplekken bij bronmeldingen

## Symptoom

Bij openen kan de belegger een achterhaalde mislukking zien. De beheerder
mist bij twee toegangsproblemen soms de afzonderlijke bevestiging. Beide
restpunten uit [#149](../bronmeldingen-en-toegang/report.md)
zijn op ca905ca gereproduceerd met fouten in het geheugen.

## Oorzaak en proef

1. [De applicatie](../../../../backend/aimm/app.py) beoordeelt actualiteit en
   geldigheid van een opvraagfout met verschillende tijden. De gekozen reeks
   is van 2 december. Een opvraag mislukt op 4 december. Levering 3 van
   5 december heeft door een leesfout nog geen reeks. Opslag kent haar tijd.
   Toch toont `melding` naast de nieuwe leesfout de oude opvraagfout.
2. Geef bij `Broncache.gebreken` de GLEIF-post uit registerlevering
   7012c9d6e20c en als nagebootste bevestiging het identificatiebewijs uit
   ABN.AS van loop-65. Weiger in de proef toegang tot beide. `bronmeldingen`
   groepeert op hoofdlevering en oorzaak. Het eigen verzoek en de bron
   van de bevestiging verdwijnen achter een aantal andere bestanden.
   [Opslag](../../../../backend/aimm/opslag.py) herkent herhaling bovendien
   door in een oude foutzin te zoeken.

## Gewenst gedrag

- Eén afweging van de beschikbare ophaaltijd per levering voor beide vragen.
  Een aantoonbaar latere levering laat de oude opvraagfout vervallen, ook
  zonder reeks. Een gelijke, eerdere of onbekende tijd bewijst dat niet.
  De actuele leesfout blijft zichtbaar. De gegevensbasis verandert niet.
- Houd hoofdlevering en bevestiging herkenbaar, ook met dezelfde oorzaak
  of in andere volgorde. Ontbreken bestanden op beide plekken of is de
  toegang tot beide geweigerd, toon dan beide plekken meteen bij openen,
  ook als de onleesbare levering niet is gekozen.
  Behoud bron, betrokken levering en bij bevestiging
  het eigen verzoek. Vat alleen werkelijk gelijke informatie samen.
  De betekenis van een fout volgt uit de beschikbare gegevens en niet uit
  de formulering van een zin. Behandel al opgeslagen vrije tekst als historie.
  Houd tijd, herkomst en presentatie bij hun eigenaar. Vereenvoudig wat kan,
  zonder nieuw meldingssysteem, extra bronvraag of nieuwe financiële regel.
- Behoud de bruikbare cijfers en het onderscheid uit #149 tussen opmerking,
  voorbehoud en fout. Dezelfde informatie blijft via beide tabbladen en
  het cijferpakket beschikbaar. Laat de specialistkeuze van D2 ongemoeid.

## Acceptatie

Herhaal beide proeven. Varieer bij de eerste de tijd aan weerszijden van
de opvraag. Voer de tweede uit voor de gekozen levering en voor levering 3
zonder reeks uit proef 1. Bij openen zijn beide plekken herkenbaar.
Herstel afwisselend één van beide. Bij opnieuw openen blijft alleen de
melding voor de nog geweigerde plek over. Een losse oude
leesfout maakt volledige actuele cijfers niet mislukt. De melding bij een
gewijzigde oorzaak blijft juist. Toon het resultaat via de bestaande route.
Gebruik bewijs van dezelfde versie en versober de bestaande meldingstest
tot de informatie die bij een regressie ongemerkt verloren kan gaan.
De precieze zinsbouw is vrij.

## Reparatie

**Oorzaak.** De applicatie woog de ophaaltijd voor het vervallen van een opvraagfout alleen uit reeksen, en voor de
actualiteit ook uit Opslag. Een levering zonder reeks telde daardoor bij de eerste vraag niet mee. Bij een onleesbare
levering stopte het lezen bij het eerste bestand, zodat de bevestiging nooit in beeld kwam. Bij de gekozen levering
verdween zij achter een aantal, omdat de herstelplek alleen in een zin stond.

**Herstel bij de bestaande eigenaren.**

- [De applicatie](../../../../backend/aimm/app.py) stelt beide tijdvragen met één functie, op de ophaaltijd die Opslag per
  levering kent. Zonder opvraagfout of begintijd valt er niets te laten vervallen en volgt daarvoor geen databasevraag.
  De eigen tijdafweging in [Normalisatie](../../../../backend/aimm/normalisatie/__init__.py) is weg. De keuze van de
  gegevensbasis is niet gewijzigd.
- [Opslag](../../../../backend/aimm/opslag.py) geeft bij een leesfout de plek (levering, of bevestiging met haar verzoek),
  het bestand en de oorzaak apart door. Het zoeken in een oude foutzin is weg. `gebreken` opent elk bestand, zodat ook
  gesloten rechten van het bestand zelf meteen opvallen. Eerder bleek dat pas bij bijwerken of verversen.
- De applicatie controleert ook bij een onleesbare levering elk bestand en toont één zin per plek en oorzaak.
  De eerste drie bestanden staan er met naam, daarna volgt een aantal. Een bevestiging heeft er hooguit drie.
- Een opgeslagen opvraagfout is historie. Zij staat er met haar tijdstip; wat nu geldt, volgt volledig na ‘Op dit
  moment’. Bij een gelijke oorzaak staat die er dus tweemaal, eenmaal als historie en eenmaal als huidige stand.

**Bewijs.** Invoer: Shell `7012c9d6e20c` met zeven boekjaren, gekozen reeks van 2 december, opvraagfout van 4 december.
Als nagebootste bevestiging het identificatiebewijs van ABN.AS uit loop-65. De bestanden kregen in de eigen testopslag
echt gesloten leesrechten; de gedeelde cache bleef alleen-lezen. Oude en nieuwe code draaiden op dezelfde invoer.

| Proef | Vóór | Na |
|---|---|---|
| Onleesbare levering zonder reeks van 3 of 4 december | Oude opvraagfout blijft | Gelijk |
| Dezelfde levering van 5 december | Oude opvraagfout blijft | Vervalt; de actuele leesfout blijft |
| Beide plekken geweigerd, levering zonder reeks | Alleen GLEIF van de hoofdlevering | Ook `Bevestiging NL0011540547 ABN.AS van levering … · EODHD` |
| Beide plekken geweigerd, gekozen levering | Geen melding | Beide plekken als opmerking, status ‘gereed’ |
| Afwisselend één plek hersteld, bij beide leveringen | – | Alleen de nog geweigerde plek |
| Alles hersteld bij de gekozen levering | – | Geen melding |
| Bestanden ontbreken op beide plekken, ook in omgekeerde volgorde | – | Beide plekken |
| Opvraagfout noemt ontbreken, nu geen toegang | Alleen de oude oorzaak | Oude oorzaak met tijdstip, daarna de huidige |
| Tijdvragen bij gewoon openen met drie leveringen (tellende stub) | – | 3 zonder de besparing, 0 ermee; met een gedateerde fout 3 |

In de browser tonen Verdienkracht, Prijs en het cijferpakket dezelfde melding met beide plekken, zonder de oude
opvraagfout. `check.sh` (279 tests), `architectuur.sh` en `opslagcontrole.sh` (35 van 35) slagen.
De bestaande meldingstest is teruggebracht tot de tijdgrenzen, het behoud van voorbehoud, opvraagfout en leesfout,
de losse oude leesfout, beide herstelplekken en twee verslagen over één boekjaar. Er kwam geen test bij.

**Grenzen.**

- De bevestiging en de tijden zijn nagebootst; er is geen jaarstuk opgehaald.
- Na herstel van alleen de hoofdlevering is een levering zonder reeks nog niet bijgewerkt. Het bijwerken na volledig
  herstel is met deze vreemde bevestiging niet beproefd.
- Openen controleert toegang en aanwezigheid, niet de inhoud. Een beschadigd bestand valt pas op bij het lezen.
- Mankeren bij een hoofdlevering meer dan drie bestanden om dezelfde reden, dan staan niet alle namen er.

<!-- promptmanager-loop-run-trace run=748 -->
### Runspoor AIMM #153

Dit runspoor vat het opgeslagen bewijs van AIMM #153 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #153
- Keten: `Bugfix`
- Branch: `delivery/run-748-bronmeldingen-bij-herstel` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `3f86318e5505`, spec `5ace993374dd`

#### Release

- Releasecommit: `8896ee0b0c29`
- Mergecommit: `b09d97f4d8fb`
- Gedeployde commit: `b09d97f4d8fb`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `3f86318e5505`, spec `5ace993374dd`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `3f86318e5505`, spec `5ace993374dd`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `3f86318e5505`, spec `5ace993374dd`
- Eerdere controlerondes: 0

#### Hoofdbranch

- Hoofdbranch `7b83b79b5e98` samengevoegd na de acceptatie: merge `8896ee0b0c29`
- Controles op het samengevoegde resultaat (item #12900): uitkomst green; deze controles gaven de geaccepteerde release vrij

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `3f86318e5505`, spec `5ace993374dd`, bevindingen: 3
  - middel: Bij nagebootste toegangsweigering voor de volledige Shell-levering 7012c9d6e20c verdwijnen onder meer GLEIF, EODHD en het ESEF-register achter ‘20 andere’, waardoor de belegger de getroffen bronnen niet kan onderscheiden en het herstel afhankelijk blijft van de bestandsvolgorde.
  - laag: Bij de proef met een vervallen opvraagfout en een nieuwere onleesbare levering vraagt melding de ophaaltijden van levering 1 en 3 elk tweemaal op, waardoor vijf SQL-vragen nodig zijn voor drie leveringen terwijl dezelfde tijden voor beide beslissingen volstaan.
  - laag: Bij gewoon openen bepaalt gebreken het bronpad eerst via heeft en vervolgens opnieuw voor open, wat bij de leesbare Shell-proef met bevestiging 50 padbepalingen voor 25 bestandsverwijzingen opleverde en met behoud van de toegangscontrole kan worden gehalveerd.
  - Tegelijk met de controles (item #12890): controles green in 71 s, review in 65 s

#### Acceptatieproeven

- Versie `5f515c062265`: AKKOORD

#### Eigenaarsbesluiten

- 2026-12-24 01:32:41: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
