# Bouwverslag 09b — Lezers

Spec: [spec.md](../spec.md) (SHA-256 `9dd1473f…`).
Referentiecommit: `36f3aab` (startcommit op `main`).
Getoetste versie: `4c98f7b` op branch `delivery/run-648-09b-lezers`, zonder lokale wijzigingen.
Tussen `5159841` en `4c98f7b` is `backend/aimm` gelijk gebleven. De merge van `main` bracht alleen
`CLAUDE.md`, `scripts/architectuur.sh` en `scripts/check.sh` mee, zoals die op `main` staan.

## Wijziging

- **Lezers.** Alle ontleding van opgeslagen bronbestanden staat in `backend/aimm/normalisatie/lezers/`:
  - `xbrl.py`: begrip splitsen in voorvoegsel en naam, kop herkennen, rol-URI en laatste paddeel,
    valutacode, namespaces, schema's en boekjaar.
  - `esef.py`: xBRL-JSON-feiten in OIM-vorm (begrip, entiteit, periode, eenheid, dimensies),
    iXBRL-tabelregels en rekenrelaties.
  - `sec.py`: Companyfacts, de instance en linkbases van een indiening, en segmentleden.
  - `identificatie.py`: CIK, ISIN en LEI op vorm gecontroleerd, landcode, noteringscode,
    AIMM-sleutelsoort en de antwoorden van EODHD, GLEIF en FIRDS.
- **Modelcode.** Betekenisregels die meerdere modellen delen, staan één keer in `normalisatie/gedeeld.py`:
  de rolfilters, `TOELICHTING`, `RESULTAATKOP`, `groepsstaten`, `_jaarstaten` en de SEC-dossierkeuze.
  - De segmentkeuze staat als betekenisregel in `ondernemingen/segmenten.py`.
  - `_bevestig_bruto` blijft in `ondernemingen/kasposten.py`.
  - `sec_xbrl.py` is opgegaan in `lezers/sec.py` en `gedeeld.py`.
- **Tests.**
  - De bestaande tests verwijzen naar de nieuwe plek van de code.
  - Nieuw is `backend/tests/test_koppeling.py`, dat `controleer_koppeling` vastlegt in zes gevallen:
    - een eerdere ISIN maakt plaats voor een CIK;
    - een onbevestigde wijziging van CIK of LEI wordt geweigerd, ook als die met een fout samengaat;
    - de bevestigde overgang van CIK naar LEI blijft toegestaan.
- **Hulpmiddel.** `sh scripts/vergelijk.sh <referentiecommit>` werkt als volgt:
  - Het draait in het api-image en rekent beide versies door op dezelfde opgeslagen leveringen.
  - Daarbij speelt het de stappen van `app.verzamel` na.
  - Per onderneming en onderdeel toont het **gelijk**, **verschil** of **ontbreekt**.
  - De vergelijking gebruikt de SHA-256 van JSON met gesorteerde sleutels.
- **Niet gewijzigd.** De diff ten opzichte van `main` raakt `frontend` en `scripts/check.sh` niet.
  Onder `backend/aimm` wijzigt alleen `normalisatie`.

## Gelijke uitkomsten

`sh scripts/vergelijk.sh 36f3aab` op `4c98f7b` sloot af met exit 0 en de melding „Resultaat: alles gelijk”.
Alle 19 ondernemingen zijn aanwezig. De kolom Levering geeft het nummer van de opgeslagen
levering in de eigen database. Die leveringen zijn eenmaal opgehaald met AIMM op `36f3aab`.

| Onderneming | Levering | Model | Identificatie | Jaarcijfers | Analyse | Identificatiebronnen | Aanvullende bronnen | Bijlagen |
|---|---|---|---|---|---|---|---|---|
| Shell | 1 | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Ahold Delhaize | 2 | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Heineken | 9 | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| TotalEnergies | 10 | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| ASML | 11 | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Airbus | 12 | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| ING | 13 | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| ABN AMRO | 14 | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Nordea | 15 | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Santander | 16 | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| NN Group | 17 | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Sampo | 18 | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Tryg | 19 | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Apple | 3 | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Alphabet | 4 | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Nike | 5 | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Bank of America | 6 | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Travelers | 7 | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Progressive | 8 | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |

- **Eerdere run.** Om 18:00 gaf een run op de werkmap met de wijzigingen van `5159841` dezelfde hashes per onderdeel.
- **Proef op het hulpmiddel.** Een tijdelijke tekstwijziging in de uitleg leverde **verschil** op.
  Die wijziging is teruggedraaid.
- **Sampo en Tryg.** Beide hebben in beide versies geen jaarcijfers. De reden staat in de uitkomst.
  „Gelijk” betekent hier dus gelijk leeg, met dezelfde reden.
- **Identificatie.** 108 synthetische gevallen gaven op `36f3aab` en op de nieuwe code dezelfde
  identificatie-uitkomst en melding. Ze bestrijken ISIN, CIK en LEI, met geldige en ongeldige vorm,
  en de antwoorden van EODHD, GLEIF en FIRDS.

## Lokale controles

De onderstaande controles zijn op 2026-12-19 in deze worktree geslaagd.

- **Karakteriseringstest.** `test_koppeling.py` draaide in het api-image tegen `backend/aimm` van `36f3aab`
  en van `4c98f7b`. Beide keren slaagden alle zes gevallen.
- **Architectuurcontrole.** `sh scripts/architectuur.sh` op `4c98f7b` geeft het volgende beeld:
  - A1 = 0, A2 = 0 en A5 = 0.
  - A3 = 293, met geen enkele melding in `normalisatie/lezers/`.
  - A4 = 77, met geen enkele melding buiten de modelcode (`ondernemingen/`, `banken.py`,
    `verzekeraars.py` en `gedeeld.py`).
  - Het script sluit af met exit 1, omdat A3 en A4 melden. Dat is volgens de spec de nulmeting van 09c.
- **`sh scripts/check.sh`.** Om 18:09 slaagde de controle op `4c98f7b` met exit 0, 53 geslaagde
  backendtests en frontendtypes zonder fouten.
- **Verdienkracht.** Via de API toonden Shell, ING, NN Group, Apple, Bank of America en Progressive
  Verdienkracht met jaren en bronverwijzingen.

## Servercontrole

De laatst bekende servercontrole is rood. `sh scripts/check.sh` sloot af met exit 1 bij het bouwen
van het image `pm36-wt568-9bfdab-api`, met de melding
`open /home/appuser/.docker/buildx/activity/default: permission denied`.

Dat is een fout in de Docker-configuratie van de serveromgeving, niet in de code. In deze worktree was
het bestand om 18:08 en na de lokale run van 18:09 van appuser, net als de hele map `~/.docker`.
De lokale `check.sh` op dezelfde commit slaagt.

Eén van deze correcties in de serveromgeving heft de fout op:

- Draai de controle als appuser met diens eigen `~/.docker`.
- Of geef stappen die als root draaien een eigen `DOCKER_CONFIG`.
- Of verwijder het root-eigen `~/.docker/buildx/activity/default`, of zet het met `chown` op appuser.

## Open punten

- **R1-F2 (laag).** Waar `jaarreeks.py` vroeger `veld.replace("_", " ")` deed, staat nu de tabel `_LEESBAAR`,
  omdat buiten de modelcode geen tekstbewerking mag staan. Vandaag geeft dat dezelfde tekst.
  Een nieuw veld met `_` moet aan die tabel worden toegevoegd. Anders verschijnt de technische naam
  in de uitleg.
- **A3 en A4 in de modelcode.** De resterende meldingen vormen het werk van 09c.
