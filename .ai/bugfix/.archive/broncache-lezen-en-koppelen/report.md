# Broncache lezen en koppelen via dezelfde regels

## Symptoom

Bij een beschadigd bestand kan de beheerder niet altijd zien welke bron herstel
nodig heeft. Een geldige overgang van een voorlopige naar een bevestigde sleutel
kan de opslagcontrole stilleggen. De twee restpunten uit [#144](../rapportage-beslist-zelf/report.md)
en [#145](../regels-bij-hun-eigenaar/report.md) zijn gereproduceerd op
`8fe3a4f`. Er is geen fout in de financiële uitkomsten aangetoond.

## Oorzaak en reproductie

Twee aanroepers van dezelfde opslag kunnen nu onbedoeld verschillend gedrag
krijgen. De volgende proeven gebruiken het echte register met alleen in het
geheugen een afwijking. De gedeelde cache blijft alleen-lezen.

1. Laat bij Shell Amsterdam (levering `7012c9d6e20c`) het lezen van GLEIF
   een leesfout geven. [Broncache.levering en controleer](../../../../backend/aimm/opslag.py)
   lopen ieder zelf over de bestanden. Bij een ValueError met ‘beschadigd’ noemt
   levering zowel de levering als GLEIF. Controleer noemt alleen de levering.
   Bij een bevestiging ontbreekt een eigen id in `bewijs` en kan de melding
   naar de hoofdlevering wijzen. Een OSError uit `Broncache.levering` kan bij
   [verzamel](../../../../backend/aimm/app.py) als interne fout verschijnen.
   Ook `Jaarcijfers.levering` leest via de database rechtstreeks met `cache.lees`.
   Bij een beschadigd identificatiebestand noemt `Jaarcijfers.identificatie`
   daardoor wel het leveringsnummer maar niet de bron.
2. Geef naast de registervermelding met LEI in de lijsten een voorlopige vermelding
   voor hetzelfde ISIN mee, zonder expliciete opvolger. Laat de
   [opslagcontrole](../../../../scripts/opslagcontrole.py) het register beoordelen.
   Zij maakt een Broncache zonder de functie van Normalisatie die een voorlopige
   sleutel herkent. Bij één sleutel blijft dit onzichtbaar. Bij twee volgt
   TypeError met ‘geef voorlopig mee’. Alleen die functie meegeven volstaat
   niet. Waar `beschikbaar` per ISIN kiest, groepeert `geregistreerd` per
   registersleutel. Zo kan een voorlopige registervermelding apart meetellen
   of bij twee opvolgers de alfabetisch eerste winnen.

## Gewenst gedrag

- Opslag controleert de bestanden en hun bevestiging op één manier, zowel bij
  controle als bij het samenstellen van een levering uit cache of database.
  Een ontbrekend, onleesbaar of beschadigd bestand stopt de betrokken opvraag
  met de oorzaak, de levering en de bron. Bij een bevestiging noemt de melding
  ook haar eigen verzoek en de hoofdlevering waarvoor zij is gelezen.
  `werk_bij` laat de opgeslagen cijfers en uitkomsten van die levering staan.
  Bij openen ziet de belegger in de bestaande melding welke levering niet
  kon worden bijgewerkt, met de bron en de oorzaak.
  Geen uitwijk naar een externe opvraag, geen onvolledige levering en geen
  verlies van bestaande context.
  Controle hoeft geen hele levering tegelijk in het geheugen te houden.
- Elke ingang die sleutels moet afwegen kan de keuze van Normalisatie gebruiken,
  ook bij meer dan één sleutel. Maak het moeilijk om die keuze bij een nieuwe
  aanroeper stilzwijgend te vergeten. Controleer verwante ingangen. Houd eenvoudige
  lezers die geen keuze maken eenvoudig. Voor de registerkeuze volgt de
  opslagcontrole dezelfde koppeling per ISIN als `Broncache.beschikbaar`.
  Ze mag een voorlopige levering apart toetsen, maar telt die naast een LEI
  zonder expliciete opvolging niet als tweede onderneming of gekozen levering.
  Bij strijdige bevestigde koppelingen meldt ze het ISIN en de betrokken
  sleutels zonder te kiezen. Voorrang, opvolging en de bewaarregels van
  opruimen blijven intact.
- Normalisatie kent de betekenis van sleutels. De applicatie en beheeropdrachten
  geven die kennis door. Opslag blijft onafhankelijk van Normalisatie. Geen eigen
  interpretatie van voorvoegsels, nieuw controlekader of uitzonderingen per bedrijf.
  Geen wijzigingen aan brongegevens, financiële regels of de bestaande selectie.

## Acceptatie

1. Herhaal de leesproef bij controle en hergebruik, ook met een OSError.
   Toon bij toevoegen of verversen één leesfout in een identificatiebestand
   via de database. Open ook Verdienkracht met een verouderde reeks en
   één beschadigd bronbestand. De opgeslagen cijfers en uitkomsten blijven
   staan en de belegger ziet waarom het bijwerken is mislukt.
   Belegger en beheerder zien oorzaak, levering en bron. Laat vervolgens
   alleen in de bevestiging een bestand ontbreken. Heeft Shell geen
   bevestiging, gebruik dan levering A met de bevestiging van B uit
   [de overgangsproef](../../../../README.md#een-overgang-naspelen) bij `ververs-a`.
   Ook de aanwezigheidscontrole wijst de bevestiging aan als plek van de fout
   aan de hand van haar eigen ISIN en noteringscode, de hoofdlevering,
   de bron en de oorzaak.
   Gebruik bestaande proeven waar die volstaan.
2. Herhaal de sleutelproef via de echte opslagcontrole. Ook met de voorlopige
   vermelding in het register naast de LEI kiest zij voor hetzelfde ISIN
   alleen de LEI-levering, zoals `Broncache.beschikbaar`. Bij twee strijdige
   bevestigde sleutels stopt hergebruik en meldt de opslagcontrole het ISIN
   en beide sleutels zonder een levering te kiezen. De controle eindigt
   dan rood met een afsluitstatus ongelijk aan nul.
3. De bestaande opslagcontrole op de ongewijzigde cache en de architectuurcontrole
   slagen. Dezelfde bruikbare leveringen geven dezelfde uitkomsten. Benoem de
   geraakte aanroepers en het bewijs kort in dit rapport.

## Reparatie

**Oorzaak.** `levering`, `controleer` en `Jaarcijfers` lazen bestanden elk op hun eigen manier, met eigen
meldingen. De sleutelkeuze faalde pas bij twee sleutels, waardoor een vergeten `voorlopig` onzichtbaar bleef.
De opslagcontrole groepeerde per registersleutel, het hergebruik per ISIN.

**Herstel in [Opslag](../../../../backend/aimm/opslag.py).**

- `Broncache._gelezen` leest en controleert elk bestand van een levering of bevestiging, één tegelijk. `levering`,
  `identificatie`, `controleer`, `neem_over` en alle leesroutes van `Jaarcijfers` gebruiken haar. Elke leesfout is
  een ValueError met levering, bron en oorzaak; een bevestiging noemt haar ISIN, noteringscode en hoofdlevering.
  De aanwezigheidscontrole gebruikt dezelfde plek en ziet nu ook bij openen de bevestiging.
- Wie sleutels weegt zonder `voorlopig`, krijgt altijd een TypeError, ook bij één sleutel. Alleen lezen kan zonder.
- `registerkeuze` geeft de opslagcontrole per ISIN de keuze van `beschikbaar` en noemt elk ISIN met een strijdige
  koppeling. `geregistreerd` groepeert als voorheen en dient alleen nog de bewaarregels van opruimen.

**Geraakte aanroepers.** `werk_bij` geeft per onleesbare levering de reden terug. `melding` toont die bij openen,
ook naast een eerdere fout, en het log noemt haar na een start. Verder `opruimen.py`, `bronlevering.py`,
`opslagcontrole.py` (rood bij een strijdig ISIN) en de README. `broncache.py`, `vergelijk.py` en `herstelproef.py`
volgen vanzelf. `proef_overgang.py` werkte niet meer: het nagebootste antwoord miste `headers`, dat het ophalen
sinds de gzip-ondersteuning leest. Dat is hersteld.

**Bewijs.** De gedeelde cache bleef alleen-lezen; afwijkingen stonden in het geheugen of in de eigen testomgeving.

| Proef | Uitkomst |
|---|---|
| Shell `7012c9d6e20c`, GLEIF beschadigd, OSError, geen toegang of ontbrekend | Hergebruik en controle: `Levering 7012c9d6e20c · GLEIF is onleesbaar of beschadigd:` met de oorzaak |
| Verversen van Apple, identificatiebestand van levering 4 via de database beschadigd of met OSError | `Levering 4 · EODHD is onleesbaar of beschadigd: …`, geen interne fout |
| Overgangsproef, bestand ontbreekt alleen in de bevestiging van A, dan `ververs-a` | Geen bronvraag; `Bevestiging NLPROEF09HB1 PROEFB.AS van levering 5 · EODHD …`. De aanwezigheidscontrole van database en register noemt dezelfde plek |
| Verdienkracht openen met verouderde reeks en beschadigd bestand | Reeksen en uitkomsten ongewijzigd; het scherm toont levering, bron en oorzaak |
| Opslagcontrole, voorlopige sleutel naast de LEI van Sligro, in het register of in een lijst | Kiest alleen de LEI-levering, zoals `beschikbaar`; 16 ondernemingen, status 0 |
| Opslagcontrole, tweede LEI bij het ISIN van Sligro | Hergebruik stopt; ISIN en beide sleutels gemeld, geen keuze, status 1 |
| Opslagcontrole op de ongewijzigde cache | 35 van 35 groen; uitvoer gelijk aan de startversie, op de rekentijden na |
| `architectuur.sh` en `check.sh` | Geen schendingen; 279 tests geslaagd |

**Grenzen.** De bronantwoorden in de overgangsproef zijn nagebootst; er is niets live opgehaald. Shell heeft geen
bevestiging, daarom dient de overgangsproef daarvoor. Er kwam geen test bij: de bestaande test van de
opvraagroute verlangt nu ook levering en bron in de melding.

<!-- promptmanager-loop-run-trace run=742 -->
### Runspoor AIMM #147

Dit runspoor vat het opgeslagen bewijs van AIMM #147 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #147
- Keten: `Bugfix`
- Branch: `delivery/run-742-broncache-lezen-en-koppelen` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `cced2116c132`, spec `e621a452c105`

#### Release

- Releasecommit: `0edc9557d0a7`
- Mergecommit: `629a14b0e0a0`
- Gedeployde commit: `629a14b0e0a0`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `cced2116c132`, spec `e621a452c105`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `cced2116c132`, spec `e621a452c105`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `cced2116c132`, spec `e621a452c105`
- Eerdere controlerondes: 0

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 7, gecontroleerde versie inhoud `cced2116c132`, spec `e621a452c105`, bevindingen: 2
  - middel: Een leesfout bij een oudere levering verdringt door de korte sluiting in 'melding' het bestaande voorbehoud bij de gekozen levering, waardoor de belegger bijvoorbeeld niet meer ziet dat het jaarverslag 2025 onbereikbaar is en welke uitkomsten daardoor openblijven.
  - middel: De aanwezigheidscontrole gebruikt 'Path.is\_file()', waardoor een nagebootste PermissionError bij de bestandscontrole van Shell GLEIF als ontbrekend bestand wordt gemeld en de beheerder de werkelijke oorzaak van de leesfout verliest.
  - Tegelijk met de controles (item #12830): controles green in 67 s, review in 90 s

#### Acceptatieproeven

- Versie `0edc9557d0a7`: AKKOORD

#### Eigenaarsbesluiten

- 2026-12-24 00:13:25: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
