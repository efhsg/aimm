# Bouwverslag 09l · Eén broncache voor heel AIMM

## Uitkomst

- De app leest en bewaart bronbestanden in de gedeelde broncache. Het volume `bronnen` en de symbolische links zijn weg.
- Een onderneming die al in de cache staat, verschijnt zonder jaarverslagen op te halen, met haar oorspronkelijke ophaaldatum.
- De bouwcontrole toetst naast de 20 vaste leveringen ook de gekozen leveringen uit het register en noemt ze met naam.
- De overgang op de host is nog niet uitgevoerd. De opdrachten staan in de [README](../../../../README.md#overgang).

## Hoe het werkt

- **Register.** Eén onveranderlijk bestand per levering, `register/<SHA-256>.json`, met verzoek, ophaaltijden, bestanden,
  zo nodig de bevestigende levering en de vorige sleutels. Bewaarders schrijven nooit in hetzelfde bestand.
- **Ophalen.** `lever` blijft de enige ingang. De keuze in de database gaat voor. Zonder keuze, en bij verversen, neemt de
  app eerst de leveringen uit de cache op in de database. Daarna kiest `gegevensbasis`.
- **Bewaren en opruimen.** Een gedeeld slot laat meerdere bewaarders tegelijk toe en opruimen alleen als niemand
  bewaart. De volgorde is bestanden, register, database. `backend/aimm/opruimen.py` bevat de bewaarregels.
- **Worktree.** De cache is alleen-lezen gekoppeld. Eigen leveringen staan in het volume `eigen`.
- **Rechten.** `scripts/cacherechten.sh` stelt standaardrechten in. Opslag wijzigt geen rechten van mappen meer.

## Bewijs

De app op `main`, haar database en haar volume zijn niet gelezen of gewijzigd. De gedeelde cache is alleen gelezen. De
proef gebruikte een kopie van die cache en een nagemaakte app: de code van startcommit `76155ca` met Shell, Ahold
Delhaize, Apple en Bank of America uit `loop-65`, en Disney (twee keer), Netflix en Sligro live opgehaald. Daarin zijn
de gevallen van `main` nagebootst: onbekend verzoek, een oude `ISIN:`-sleutel, oude leveringen en een verwijderd aandeel.

| Proef | Uitkomst |
|---|---|
| `overnemen`, twee keer | 103 bestanden (0,24 GB) nieuw, daarna 0. De oude app draaide door |
| Nieuwe app, één Disney-bestand ontbreekt | Melding bij de start en op het scherm, cijfers blijven staan, opruimen weigert |
| `registreren` | 5 geregistreerd; Ahold, de oude `ISIN:`-sleutel en Bank of America niet, met reden |
| `vergelijken`, vóór en na opruimen | Alle aandelen gelijk in jaarcijfers, analyse en keuze |
| `opruimen` | 5 van 11 leveringen weg, daarna 0. Vooraf dezelfde lijst |
| Nike toevoegen via **Zoeken** in de browser | 46.398 miljoen USD in 2026, opgehaald op 20 december 2026, opgevraagd: geen |
| Disney en Shell toevoegen in een lege database | Uit register en lijst, opgevraagd: geen. Disney 2026: 102.344 en marge 14,7% |
| Alphabet C (ander ISIN, zelfde CIK) | Alleen EODHD voor de identificatie, jaarverslagen gedeeld |
| Disney verversen | Nieuwe levering gekozen, de oude opgeruimd |
| Bouwcontrole op de kopie | Groen, 24 leveringen, waaronder Disney, Netflix, Sligro en Shell (SHELL.AS) uit het register |
| Vier bewaarders tegelijk; `kill -9` tijdens bewaren | 100 van 100 leveringen volledig; na de onderbreking alleen volledige leveringen |
| Lege of onbereikbare cache | Melding, geen bronvraag |
| Onleesbare map `register`, `selecties` of `bronnen` (Nike) | Stopt vóór ophalen, opruimen en back-up |
| Back-up met beschadigd bestand | Goede kopie blijft, foutstatus. Zonder goede kopie geen nieuwe dump |
| Herstel van database en cache in een lege omgeving | Alle aandelen gelijk |
| Toegang met echte ACL's, host en app onder eigen uid | Lezen en aanvullen in beide richtingen, ook in nieuwe mappen; back-up leest alleen |
| Overgang van CIK naar LEI (`proef_overgang.sh`) | Alle stappen zoals in de README |
| `vergelijk.sh 76155ca` | 140 van 140 gelijk, 0 bronverzoeken |
| `check.sh`, `architectuur.sh`, `opslagcontrole.sh` | 70 tests geslaagd, geen schendingen, groen |

Er is één test bij, `test_opruimen.py`: opruimen kan ongemerkt betrouwbare cijfers of bewijs wissen.
De aanwijzingen tijdens de bouw over `te_gaan.pop()` en over onderdrukte leesfouten zijn verwerkt en nagespeeld.

## Wat nog open is

- **De telling op `main`.** De verwachting van 83 naar 8 leveringen en 111 bestanden is niet nageteld, omdat de bouwlus de
  app niet mag raken. `overnemen` en `opruimen` tonen de echte aantallen vóór er iets verdwijnt.
- **De hostopdrachten zelf.** De scripts zijn beproefd met volumes in plaats van de hostmap. De rechtenproef draaide in één
  container met een nagebootste `docker`. `systemctl` en de koppeling met schrijfrecht zijn niet beproefd.
  `cacherechten.sh` stopt als de toegang niet klopt.
- **ROCE van Disney (9,0%)** is niet apart afgelezen. De analyse is wel gelijk aan die van de oude code.
- **Oude back-upaanvulling.** Verwijder na de overgang `bronproeven.conf` op de host (README). Anders blijft de oude
  kopieerstap naast de nieuwe draaien.
- **Volume `aimm_bronnen`.** Blijft staan tot Erwin uitdrukkelijk akkoord geeft.
- **Worktrees** verwijzen naar gedeelde bestanden. Ruimt `main` zo'n levering op, dan meldt de worktree het ontbreken en
  houdt zij haar opgeslagen cijfers.
