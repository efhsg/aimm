# De proef voor een volledige SEC-storing leest nog de oorspronkelijke bestanden

## Symptoom

De [review van 07l](../../../features/.archive/07l-winst-voor-esef/implementation/report.md)
vond R5-F1. De automatische proef kan slagen terwijl de derde levering zelf nog
de koppeling bewijst. De afzonderlijke proef met echte leveringen slaagde.
Dit betreft de betrouwbaarheid van de testhulp.

## Reproductie en oorzaak

Controleer in `backend/tests/test_prijs.py` de drie leveringen in `ververst`.
De derde krijgt een nieuw attribuut `storing.bestanden`. De functie `reeks`
leest nog de oude verzameling uit haar omgeving. Controleer welke bestanden
de normalisatie werkelijk ontvangt voordat zij eerder bewijs gebruikt.

## Gewenst gedrag

De bestaande proef oefent een volledige SEC-storing. De derde levering
heeft zelf geen SEC-bewijs meer. Alleen samen bewijzen de eerste twee
leveringen de indieningsdag. Gebruik dezelfde testhulp voor alle varianten.

## Acceptatie

1. Toon vóór en na herstel welke bestanden de derde levering werkelijk leest.
   Zij bevat bij de storing alleen het ESEF-register en de SEC-zoekfout.
2. Toon dat de derde levering alleen de dag niet bewijst. Met beide eerdere
   leveringen blijft 11 maart 2023 bekend, ook na opruimen.
3. Behoud de proef met een onleesbaar koppelverslag en de tegenproef met
   afwijkende bedragen. Verander geen productgedrag voor een fout in de test.

## Reparatie

**Oorzaak.** De testhulp `oudere_jaren` gaf de bestanden op twee plekken door: als attribuut van
de levering en als variabele die `reeks` rechtstreeks las. Aanpassen binnen de verzameling werkte
op beide, vervangen van de verzameling alleen op het attribuut.

**Herstel**, alleen in `backend/tests/test_prijs.py`:

- `reeks` leest de bestanden van de levering zelf (`levering.bestanden`). Aanpassen en vervangen werken nu allebei.
- De proef eist dat de storingslevering de SEC-onderneming zelf niet bewijst. Leest de hulp ooit weer
  de oude bestanden, dan faalt de proef.

Productcode is niet gewijzigd.

**Wat de derde levering leest**, gemeten bij de aanroep van `voor_esef.jaarverslagen`:

| | Bestanden | Bewijst zelf de SEC-onderneming |
|---|---|---|
| Vóór | `0000000001-22-000001_htm.xml`, `ESEF-register`, `SEC-indieningen 1` | ja |
| Na | `ESEF-register`, `SEC-zoekfout` | nee |

In de tegenproef met afwijkende bedragen las de derde levering vóór herstel dezelfde drie bestanden,
maar bewees zij de onderneming al niet. Na herstel leest ook zij alleen het register en de zoekfout.

**Indieningsdag van het verslag over 2022, na herstel:**

| Leveringen | Koppelverslag ontbreekt | Koppelverslag onleesbaar | Afwijkende bedragen |
|---|---|---|---|
| Elke levering alleen | open | open | open |
| Eerste en tweede | 11 maart 2023 | 11 maart 2023 | open |
| Alle drie | 11 maart 2023 | 11 maart 2023 | open |
| Na opruimen | 11 maart 2023 | 11 maart 2023 | open |

Opruimen bewaart nu alle drie de leveringen. Vóór herstel volstonden de tweede en derde, omdat de derde
de koppeling zelf meebracht.

**Vangt de proef nu wat zij miste?** Met een tijdelijke fout in `sec_bewijs`, waarbij alleen de nieuwste
andere levering meetelt, slaagde de oude proef en faalt de herstelde. De fout zelf uit reviewronde 4 van 07l
(een levering telt alleen als zij de onderneming zelf bewijst) deed beide proeven falen; de oude miste dus
niet elke terugkeer.

**Andere routes.** Dit was de enige plek in `backend/tests` die `bestanden` van een levering vervangt. De andere
proeven met `oudere_jaren` passen de verzameling aan of vragen een nieuwe levering, en slagen ongewijzigd.

**Controle.** `sh scripts/check.sh` slaagt: 473 backendtests en de TypeScript-controle.

**Grens.** Dit bewijs gebruikt nagebouwde leveringen. De proef met echte leveringen staat in het verslag van
07l en is niet herhaald, omdat het product gelijk bleef.

<!-- promptmanager-loop-run-trace run=842 -->
### Runspoor AIMM #247

Dit runspoor vat het opgeslagen bewijs van AIMM #247 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #247
- Keten: `Bugfix`
- Branch: `delivery/run-842-volledige-sec-storing-in-proef` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `5775ad98b818`, spec `35bf780fc0be`

#### Release

- Automatisch geaccepteerd op 2026-12-27 18:26:34 na een positieve acceptatieproef (item #14467).
- Releasecommit: `66773e5a6dc6`
- Mergecommit: `7b9fc9aa775d`
- Gedeployde commit: `7b9fc9aa775d`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `5775ad98b818`, spec `35bf780fc0be`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `5775ad98b818`, spec `35bf780fc0be`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `5775ad98b818`, spec `35bf780fc0be`
- Eerdere controlerondes: 0

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `5775ad98b818`, spec `35bf780fc0be`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #14462): controles green in 128 s, review in 51 s

#### Acceptatieproeven

- Versie `66773e5a6dc6`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
