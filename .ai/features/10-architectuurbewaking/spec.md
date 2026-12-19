# Stap 10 — Architectuurbewaking

**Status:** draft

**Voorwaarde.** De hernoeming staat op `main`: `koppelingen` wordt `ophalen`, `jaarcijfers`
wordt `normalisatie` en `verdienkracht` wordt `analyse`. Deze spec gebruikt de nieuwe namen.

## Resultaat

**Houdt de code zich aan de [bewaakte opbouw](../../../CLAUDE.md#architectuur)?**

Ik draai vanuit de projectmap `sh scripts/architectuur.sh`. De controle gebruikt geen database
of netwerk en leest alleen de productiecode onder `backend/aimm` en de koppeltabellen.
Tests vallen erbuiten. Per schending zie ik de regel, het bestand met regelnummer, de gevonden
tekst en één zin uitleg. Daarna volgt per regel de telling of het woord **onvolledig** met de reden.

- **Status 0** alleen als alle vijf regels volledig zijn uitgevoerd en niets vinden.
- **Onvolledig** als een regel niet kon draaien, bijvoorbeeld door een ontbrekende
  ontwikkelafhankelijkheid of een onleesbaar tabelbestand. De status is dan niet 0 en de
  telling van die regel blijft leeg. Een ontbrekende telling is geen nul.
- **Een map die nog niet bestaat** (`lezers/`, `tabellen/`, `strategieen/`) levert geen schending op.

| Regel | Wat de controle afdwingt |
|---|---|
| **A1 Modulegrenzen** | `ophalen`, `normalisatie`, `opslag` en `analyse` importeren elkaar niet, ook niet via een omweg. `app` gebruikt alleen hun publieke ingang, dus het pakket zelf en geen onderliggende module zoals `aimm.analyse.ondernemingen`. Gedeelde gegevenstypen in `brondata` en `noteringen` blijven toegestaan. |
| **A2 Modellen en strategieën** | Binnen `normalisatie` en binnen `analyse` importeren `ondernemingen`, `banken` en `verzekeraars` elkaar niet. Strategieën in een map `strategieen/` importeren elkaar niet. Gedeelde code zonder modelregels staat buiten die map. |
| **A3 Taxonomiebegrippen** | De productiecode bevat geen begrip als tekst. Dat geldt voor een voorvoegsel met dubbele punt (`ifrs-full:`, `us-gaap:`, `srt:`, `dei:`) en voor elke tekst in de vorm `prefix:Begrip`. Het geldt ook voor een losse begripsnaam: één woord van minstens drie delen die elk met een hoofdletter beginnen, zoals `StatementBusinessSegmentsAxis`. Begrippen staan alleen in de koppeltabellen. |
| **A4 Tekstinspectie** | Buiten `normalisatie/lezers/` bekijkt `normalisatie` geen delen van teksten. Dat betekent geen `re` of `fnmatch` en geen `startswith`, `endswith`, `find`, `split`, `partition`, `lower`, `upper` of `casefold`. Ook de varianten van deze methoden vallen eronder. Exacte vergelijking en lidmaatschap blijven toegestaan. Elk gebruik is een aparte melding. |
| **A5 Koppeltabellen** | `normalisatie/tabellen/` bevat alleen leesbare JSON- of TOML-bestanden, geen code. Elke tekstwaarde in de vorm `prefix:Begrip` heeft het voorvoegsel `ifrs-full`, `us-gaap`, `srt` of `dei`. Een extensiebegrip zoals `shel:InterestAndOtherIncome` is een schending. |

**Grenzen van de belofte.**
- Nul meldingen bewijst niet dat een koppeling inhoudelijk klopt of dat een begrip bestaat.
  Bij een typefout zoals `ifrs-full:Reveneu` blijft het bedrag open. Het wordt dus niet verkeerd.
  Wie een tabelregel toevoegt, verantwoordt het standaardbegrip en de betekenis met bronbewijs.
  De review beoordeelt dat.
- Een deeltekstvergelijking met `in` zonder tekstmethode is statisch niet te onderscheiden
  van lidmaatschap. Die blijft reviewwerk.
- Lezers halen alleen feiten en relaties uit de bestanden. Een betekenisregel die naar `lezers/`
  verhuist, blijft een inhoudelijke schending, ook als de controle die niet meldt.

**Twee voorbeelden die niet gemeld mogen worden.**
- De hostcontrole in `toegang.py` valt buiten de reikwijdte van A4.
- Het lidmaatschap `"ESEF-register" in bestanden` in `normalisatie` is een exacte vergelijking.

De controle kent geen uitzondering per bestand. Alleen `lezers/`, `tabellen/` en `strategieen/`
hebben een eigen rol. Die rollen staan op één plek in de configuratie van de controle.

Deze stap wijzigt geen applicatiecode en geen uitkomsten. De controle zelf staat buiten
`backend/aimm`. `scripts/check.sh` blijft ongewijzigd, dus de controle blokkeert nog niets.
De lijst op `main` is de nulmeting voor de volgende stap. Die meting hoort bij de gemeten
revisie.

## Bewezen oplossing

- **Architectuur als automatische controle.** In *Building Evolutionary Architectures*
  (Ford, Parsons en Kua) heet dit een fitness function. AIMM legt de opbouw vast als
  controle in de pipeline, zoals ArchUnit dat voor Java doet.
- **Modulegrenzen (A1, A2).** Gebruik [import-linter](https://import-linter.readthedocs.io/)
  met de contracttypen *independence* en *forbidden*. *independence* dekt ook indirecte imports.
  Voeg import-linter alleen toe als ontwikkelafhankelijkheid.
- **Begrippen, tekst en tabellen (A3 tot en met A5).** Import-linter controleert modules,
  maar geen tekstwaarden of gegevensbestanden. Daarvoor dient een klein eigen script met de
  standaardmodule `ast`. Dat is de enige eigen methode in deze stap.
- **Koppeltabellen als gegevens (A3, A5).** [edgartools](https://edgartools.readthedocs.io/en/latest/xbrl/concepts/standardization/)
  koppelt meer dan 2.900 XBRL-begrippen via JSON-tabellen aan 95 standaardbegrippen.
  AIMM neemt de vorm over. Het bewijs voor elke afzonderlijke koppeling blijft bij AIMM.
- **Extensiebegrippen (A5).** De ESEF-verordening ([2019/815, geconsolideerd, bijlage IV](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A02019R0815-20260407))
  verlangt dat extensies in de primaire staten verankerd worden in de IFRS-taxonomie.
  Subtotalen van andere posten in dezelfde staat zijn daarvan uitgezonderd. Daarom staan in
  CLAUDE.md zowel verankering als rekenrelaties. Een tabel met namen per uitgever is niet nodig.
  Het voorbeeld van Shell staat in [de bronproef voor het bedrijfsresultaat](../../../docs/onderzoek/bedrijfsresultaat-xbrl.md).

## Acceptatietest eigenaar

1. **De nulmeting.** Draai in de worktree `sh scripts/architectuur.sh`.
   - De status is niet 0.
   - A1 en A2 melden 0. Er is geen regel onvolledig.
   - De tellingen komen overeen met het aantal meldingen in de lijst.
   - De lijst bevat in elk geval de meldingen hieronder, elk met bestand, regelnummer,
     gevonden tekst en uitleg.

   | Regel | Bestand | Verwachte vondst |
   |---|---|---|
   | A3 | `normalisatie/ondernemingen/kasposten.py` | `"ifrs-full:"` |
   | A3 | `normalisatie/xbrl.py` | het patroon in `RESULTAATKOP` |
   | A3 | `normalisatie/sec_xbrl.py` | `StatementBusinessSegmentsAxis` |
   | A4 | `normalisatie/ondernemingen/bedrijfsresultaat.py` | het `re`-gebruik bij `_NIET_OPERATIONEEL` en `_GEMENGDE_BATEN` |
   | A4 | `normalisatie/ondernemingen/bedrijfsresultaat.py` | `"excise" in t.lower()` |

   De hostcontrole in `toegang.py` en `"ESEF-register" in bestanden` staan niet in de lijst.
2. **De voorbeelden.**
   - Bekijk per regel het kleine voorbeeld met een schending. Elk voorbeeld laat zijn regel afgaan.
   - Voor A1 hoort daarbij een import van `aimm.analyse.ondernemingen` in `app`.
   - Voor A5 hoort daarbij een tabel met `shel:InterestAndOtherIncome` naast een geldige regel
     met `ifrs-full:Revenue`. Alleen de Shell-regel wordt gemeld.
3. **Schoon en onvolledig.**
   - Dezelfde voorbeelden zonder schending geven status 0 en vijf tellingen van 0.
   - Een voorbeeld met een onleesbaar tabelbestand toont A5 als onvolledig, met een status die
     niet 0 is.
4. **Geen gedragswijziging.** Controleer dat `sh scripts/check.sh` slaagt en dat de diff niets
   wijzigt onder `backend/aimm` of in `frontend`.

## Na de merge, buiten deze stap

Erwin neemt het script en de configuratie van de controle op in `protected_paths` van
`.ai/loop.json`. Zo kan de volgende bouwer de norm niet aanpassen. Pas na de herbouw van de
normalisatie komt de aanroep in `scripts/check.sh` en de refactorstap in de Loop.
