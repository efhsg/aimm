# Stap 09a — Architectuurbewaking

**Status:** accepted

**Voorwaarde.** De hernoeming staat op `main`: `koppelingen` wordt `ophalen`, `jaarcijfers`
wordt `normalisatie` en `verdienkracht` wordt `analyse`. Deze spec gebruikt de nieuwe namen.

## Resultaat

**Houdt de code zich aan de [bewaakte opbouw](../../../../CLAUDE.md#architectuur)?**

Ik draai vanuit de projectmap `sh scripts/architectuur.sh`. Met een map als argument controleert
het script die map, die dezelfde opbouw heeft als de projectmap. De controle gebruikt geen database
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
| **A2 Modellen en strategieën** | Binnen `normalisatie` en binnen `analyse` importeren `ondernemingen`, `banken` en `verzekeraars` elkaar niet. Strategieën importeren elkaar niet. A2 omvat automatisch elke map `strategieen/` op elk niveau in beide modules en elke nieuwe strategie daarin. Gedeelde code zonder modelregels staat buiten die map. |
| **A3 Taxonomiebegrippen** | A3 meldt in tekstliteralen van productiecode een voorvoegsel met dubbele punt (`ifrs-full:`, `us-gaap:`, `srt:`, `dei:`) en elke tekst in de vorm `prefix:Begrip`. A3 meldt ook losse begripsnamen in de vorm van één woord van minstens drie delen die elk met een hoofdletter beginnen, zoals `StatementBusinessSegmentsAxis`. Docstrings en commentaar tellen niet mee. |
| **A4 Tekstinspectie** | Buiten de lezers leidt `normalisatie` niets af uit tekst. Binnen `normalisatie` behalve in `normalisatie/lezers/` meldt A4 elk gebruik van `re` of `fnmatch` en elke methodeaanroep `x.naam(...)` met een van de volgende namen, ongeacht het type van `x` of waar het patroon is gedefinieerd. Het gaat om `search`, `match`, `fullmatch`, `findall`, `finditer`, `sub`, `startswith`, `endswith`, `find`, `rfind`, `split`, `rsplit`, `splitlines`, `partition`, `rpartition`, `removeprefix`, `removesuffix`, `replace`, `strip`, `lstrip`, `rstrip`, `lower`, `upper`, `casefold`, `capitalize`, `title` en `swapcase`. Exacte vergelijking en lidmaatschap blijven toegestaan. Elk gebruik telt één keer, ook bij `re.search(...)`. |
| **A5 Koppeltabellen** | `normalisatie/tabellen/` bevat alleen leesbare JSON- of TOML-bestanden, geen code. A5 controleert sleutels en tekstwaarden op elk niveau. Elk XBRL-begrip moet voluit als `prefix:Begrip` staan, ook binnen een taxonomiegroep. Toegestane voorvoegsels zijn `ifrs-full`, `us-gaap`, `srt` of `dei`. A5 meldt ook elke losse naam zonder voorvoegsel die met een hoofdletter begint, ongeacht het aantal delen. |

**Grenzen van de belofte.**
- Begripsnamen horen alleen in de koppeltabellen. A3 mist losse namen van één of twee delen
  (`Assets`, `ProfitLoss`), korte naamdelen (`PurchaseOf`) en taxonomienamen zonder dubbele punt
  (`us-gaap`). Die blijven reviewwerk, ook bij status 0.
- A5 kan een losse naam met een kleine beginletter niet onderscheiden van een AIMM-naam
  zoals `rente`. De review controleert ook die namen op ontbrekende voorvoegsels.
- Nul meldingen bewijst niet dat een koppeling inhoudelijk klopt of dat een begrip bestaat.
  Bij een typefout zoals `ifrs-full:Reveneu` kan een bedrag open blijven of verkeerd uitvallen
  doordat de berekening terugvalt op een ander begrip of een uitsluiting wegvalt.
  Wie een tabelregel toevoegt, verantwoordt het standaardbegrip en de betekenis met bronbewijs.
  De review beoordeelt dat.
- Een deeltekstvergelijking met `in` zonder tekstmethode is statisch niet te onderscheiden
  van lidmaatschap. Die blijft net als tekstinspectie via slices reviewwerk.
- Lezers halen feiten en relaties uit alle opgeslagen bronbestanden (ESEF, SEC, EODHD, GLEIF
  en FIRDS) en controleren de vorm van CIK, ISIN en LEI. Modelkeuze en vergelijking tussen
  bronnen blijven buiten `lezers/` en gebruiken alleen exacte vergelijkingen. Een betekenisregel
  in `lezers/` blijft een inhoudelijke schending, ook als de controle die niet meldt.
- A4 onderscheidt tekst uit een bronbestand niet van eigen AIMM-tekst, zoals uitleg, sleutels
  en referenties. Ook die meldingen tellen. Alleen het ontleden van een opgeslagen bronbestand
  verhuist naar `lezers/`. Eigen tekst wordt gestructureerde gegevens met exacte vergelijking.

**Voorbeeld dat niet gemeld mag worden.** Het lidmaatschap `"ESEF-register" in bestanden` in
`normalisatie` is een exacte vergelijking.

De controle kent geen uitzondering per bestand. Alleen `lezers/`, `tabellen/` en `strategieen/`
hebben een eigen rol. Die rollen staan op één plek in de configuratie van de controle.

Deze stap vervangt in `CLAUDE.md` onder **Bewaakte opbouw van de normalisatie** de woorden
‘uit ESEF- en SEC-bestanden’ door ‘uit de opgeslagen bronbestanden’.
Deze stap wijzigt geen applicatiecode en geen uitkomsten. De controle zelf staat buiten
`backend/aimm`. `scripts/check.sh` blijft ongewijzigd, dus de controle blokkeert nog niets.
De nulmeting is de uitvoer op de commit waarmee 09a op `main` komt. Er wordt geen bestand opgeslagen.

Verduidelijk in de [roadmap](../../../../docs/roadmap.md#fundament-onder-de-volgende-stappen)
dat ook 09 nieuwe begrippen voor afschrijvingen vraagt. Voor afronding van 09b moet het script
op de dan actuele `main` status 0 geven. Dat omvat ook wijzigingen uit 09 als die al op `main` staan.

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
  Het voorbeeld van Shell staat in [de bronproef voor het bedrijfsresultaat](../../../../docs/onderzoek/bedrijfsresultaat-xbrl.md).

## Acceptatietest eigenaar

1. **De nulmeting.** Draai `sh scripts/architectuur.sh`.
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
   | A4 | `normalisatie/ondernemingen/kasposten.py` | `_BREDE_AANKOOP.replace("PurchaseOf", "ProceedsFromDisposalsOf")` |
   | A4 | `normalisatie/__init__.py` | `vorige.startswith(("CIK:", "LEI:"))` |

   A4 meldt in `normalisatie/__init__.py` de losse functieaanroep `replace(kenmerken, lei=lei)`
   niet. Ook `"ESEF-register" in bestanden` staat niet in de lijst.
2. **De voorbeelden.** Dit zijn kleine bestanden voor deze proef, geen automatische test.
   Ik draai het script met hun map als argument.
   - Bekijk per regel het kleine voorbeeld met een schending. Elk voorbeeld laat zijn regel afgaan.
   - Voor A1 hoort daarbij een import van `aimm.analyse.ondernemingen` in `app`.
   - Voor A4 staat `tekst.strip()` in `ophalen/`, in `normalisatie/lezers/` en in een strategie
     onder `normalisatie/`. De strategie roept ook `patroon.search(tag)` aan met een patroon
     uit `lezers/`. A4 meldt precies de twee aanroepen in de strategie.
   - Voor A5 wordt in `{"shel:InterestAndOtherIncome": "rente", "ifrs-full:Revenue": "omzet"}`
     alleen de Shell-sleutel gemeld. In `{"shel": ["InterestAndOtherIncome", "Revenue"]}`
     meldt A5 alleen de twee namen zonder voorvoegsel.
3. **Schoon en onvolledig.**
   - Dezelfde voorbeelden zonder schending geven status 0 en vijf tellingen van 0.
   - Een voorbeeld met een onleesbaar tabelbestand toont A5 als onvolledig, met een status die
     niet 0 is.
4. **Geen gedragswijziging.** Controleer dat `sh scripts/check.sh` slaagt en dat de diff niets
   wijzigt onder `backend/aimm` of in `frontend`.
5. **CLAUDE.md.** Onder **Bewaakte opbouw van de normalisatie** staat ‘uit de opgeslagen
   bronbestanden’ in plaats van ‘uit ESEF- en SEC-bestanden’.
6. **Roadmap.** Controleer dat de motivering ook de afschrijvingen van 09 noemt en dat
   09b status 0 op de actuele `main` vereist, ook voor wijzigingen na de nulmeting van 09a.

## Na de merge, buiten deze stap

Erwin neemt het script en de configuratie van de controle op in `protected_paths` van
`.ai/loop.json`. Zo kan de volgende bouwer de norm niet aanpassen. Pas na de herbouw van de
normalisatie komt de aanroep in `scripts/check.sh` en de refactorstap in de Loop. Dat is
[stap 09b](../../../../docs/roadmap.md#fundament-onder-de-volgende-stappen) in de roadmap.
