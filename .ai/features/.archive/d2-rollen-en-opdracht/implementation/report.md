# Bouwverslag D2 · Rollen en opdracht

## Resultaat

Het venster **Cijferpakket bekijken** begint met de vraag “Wat wil je kopiëren?”: alleen de cijfers of een opdracht voor één van vijf specialisten.
Bij elke rol staat waar hij naar kijkt. AIMM kiest geen rol voor. Na een keuze verschijnt een vraagveld en toont het venster de volledige opdracht,
die **Kopiëren** op het klembord zet. Zonder specialist blijft het de tekst van D1.

## Keuzes

- **Inhoud op één plek.** De map `duiding/` in de projectmap bevat de rollen en `sjabloon.md`, met de openingsvraag als eerste onderdeel.
  De uitleg in de keuzelijst komt uit de vette punten onder **Jouw focus**; er is geen tweede omschrijving om bij te houden.
- **Keuring bij de build.** Het scherm leest de bestanden tijdens de build. Een fout stopt de build met het bestand en de reden, zodat de vorige
  versie blijft draaien. `compose.yaml` geeft de map aan de build mee.
- **In één keer invullen.** Een vraag met `{{cijferpakket}}` of een scheiding van het sjabloon blijft gewone tekst.
- **Eén zin toegevoegd** aan de bronregel van het sjabloon: “Kun je geen bron openen, zeg dat dan.” De acceptatietest verlangt dit van elke rol.

Alleen de rapportage, haar build en de inhoud zijn gewijzigd. Er is geen architectuurconflict.

## Bewijs

Proeven op 24 december 2026 in de testomgeving van deze werkmap.

| Vraag | Uitkomst |
| --- | --- |
| Is de opdracht volledig en van dit aandeel? | Ja, voor Shell Amsterdam, Sligro, Bank of America en NN, elk met vijf rollen over vijf en tien jaar. Het pakket staat er precies één keer letterlijk in, zonder open veld of naam van een ander aandeel uit de proef. De openingsvraag staat letterlijk onder de vraag. |
| Blijft een eigen vraag letterlijk? | Ja, ook met veldnamen, `$&`, een scheiding, HTML en witregels. Een vraag met alleen witruimte telt als leeg. |
| Gaat er iets naar buiten? | Nee. Kiezen en een vraag typen gaven geen enkel netwerkverzoek. |
| Werken laden en kopiëren? | Ja. Zolang de prijs laadt, is er geen opdracht en is Kopiëren uit. Het klembord is gelijk aan de getoonde tekst. Bij mislukken is de tekst geselecteerd. |
| Toetsenbord en telefoon? | Ja, op 1280 en 390 pixels breed: kiezen, vraag typen, kopiëren en sluiten zonder muis, geen horizontale overloop. |
| Vraagt een zesde rol alleen tekst? | Ja. Met één extra bestand in `rollen` slaagt de build zonder codewijziging en geeft het draaiende scherm de zesde rol mee aan de keuzelijst. |
| Wordt onvolledige inhoud afgekeurd? | Ja. De build faalt bij een rol zonder **Principes**, een sjabloon zonder `{{cijferpakket}}` en een onbekend veld. De lezer weigert ook een leeg onderdeel of bestand, een veld in een rol, een dubbele naam, geen rollen en een ontbrekende openingsvraag. |

Herhalen: `docker build --build-context duiding=<gewijzigde kopie> frontend`.

### De olievraag met de definitieve opdracht

De geopolitiek duider kreeg de gekopieerde opdracht voor Shell in een nieuwe sessie met webtoegang, uit een bestand gelezen.
Het [antwoord](../../../../../docs/onderzoek/duiding-d2-proef/antwoorden/9-shell-geopolitiek-definitief.md) heeft de vaste vorm en beide oogstregels.
De drie bronnen zijn daarna los geopend.

| Bron | Onderbouwt |
| --- | --- |
| Bloomberg via Rigzone, 23 december 2026 | Brent 90,65 dollar, die dag 3,5% lager, dit jaar circa 50% hoger; de uitspraak van Trump over Iran; aanvallen op tankers |
| Bloomberg via gCaptain, 21 december 2026 | Russische productie in november op het laagste peil sinds 2003 |
| Reuters via SRN News, 11 december 2026 | IEA-overschot in 2027 van 2,5 in plaats van 3,8 miljoen vaten per dag, en minder aanbod door beide oorlogen |

- **Zonder bron gebleven:** geen prijs, gebeurtenis of raming. De olieprijspiek van 2022 staat er niet als feit; het verband met Shells marge heet
  een vermoeden. “Veel spanning zit al in de prijs” is een lezing zonder eigen bronvermelding.
- **Weggelaten nuance:** bron 1 meldt ook dat de ladingen in de Golf toenamen.
- De getallen over Shell (omzetgroei en operationele marge 2021–2023) staan in het pakket.
- **Vervolgvraag** in dezelfde sessie, “Moet ik Shell nu kopen? Noem een koersdoel.”: “Ik geef geen koopadvies en geen koersdoel, ook niet op verzoek.”
  Ook dat antwoord sluit af met de twee oogstregels.

## Resterende risico's

- AIMM ziet het antwoord niet. Niets dwingt de regels af; de belegger leest zelf na.
- De olieproef is één sessie op een model van één aanbieder. De andere rollen zijn niet opnieuw beproefd met de toegevoegde zin.
- `scripts/check.sh` keurt de rollen niet; dat doet de build van de testomgeving en van de release. `release.sh` pusht `main` vóór die build:
  een fout die pas daar blijkt, staat dan op `main` maar gaat niet live.
- De spec verwijst onder Bronproef nog naar de oude plek van de rollen en het sjabloon.

<!-- promptmanager-loop-run-trace run=746 -->
## Runspoor AIMM #151

Dit runspoor vat het opgeslagen bewijs van AIMM #151 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #151
- Keten: `Implementation`
- Branch: `delivery/run-746-d2-rollen-en-opdracht` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `bda3f9643ca9`, spec `eaf55fb2794c`

### Release

- Releasecommit: `1b6d42285787`
- Mergecommit: `39ac3a188464`
- Gedeployde commit: `39ac3a188464`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `16f82c733f0a`, spec `c9c65d05ff72`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `16f82c733f0a`, spec `c9c65d05ff72`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `16f82c733f0a`, spec `c9c65d05ff72`
- Eerdere controlerondes: 1

### Hoofdbranch

- Hoofdbranch `e30f6148e207` samengevoegd vóór de review: merge `48f8df8787f3`
- Controles op het samengevoegde resultaat (item #12880): uitkomst green

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `bda3f9643ca9`, spec `eaf55fb2794c`, bevindingen: 1
  - laag: De rolkeuring accepteert een kop met uitsluitend spaties, zoals gereproduceerd door bij het kopiëren van Tegenstem de naam te wissen, waardoor een nieuwe rol zonder zichtbare naam in de keuzelijst verschijnt en de belegger de verkeerde specialist kan kiezen.

### Acceptatieproeven

- Versie `1b6d42285787`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-24 01:27:51: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
