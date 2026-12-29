# Bouwverslag: Opslag biedt bewerkingen in begrippen

## Resultaat

De schermen tonen bij dezelfde gegevens hetzelfde als op de startversie (`a2416b8`). De applicatie kent voor de ophaalstand,
de kernen en de lijst met bewaarde berekeningen geen tabel of kolom van Opslag meer.

| Plek | Nu |
|---|---|
| Stand van het ophalen | `Ophaalacties` in Opslag: beginnen, klik toevoegen, afronden, onderbreken, lezen en vergeten. De applicatie geeft de meldingen mee en krijgt een `Ophaalstand` terug. |
| Bewaarde berekeningen | `analyse.samenvatting` bepaalt bij het tonen waaraan de belegger een berekening herkent. Opslag geeft grondslag, invoer en uitkomst als geheel door. Bestaande rijen wijzigen niet. |
| Kernen | `vul_kernen` vraagt de kern per soort gegeven: `reeks`, `uitkomst`, `gegevens`, `prijs` en `bron`. Welke tabel daarbij hoort, weet alleen Opslag. |
| Gezondheidscontrole | `bereikbaar` in Opslag |

**Het vullen bij de start blijft.** Een kern volgens een eerdere bepaling is bij gelijke versie niet te herkennen aan de rij zelf.
Zonder vullen zou Mijn aandelen haar gewoon gebruiken.

## Wat zichtbaar anders is bij een onleesbare berekening

- Alleen het gegeven dat niet te lezen is, blijft open. De regel noemt het, bijvoorbeeld "niet te lezen: soort", onder Waardering en bij het
  besluit. De oorzaak staat in het log. Zonder naam en soort heet de rij "berekening 3".
- Geopend toont zo'n berekening "soort onbekend". Bewaren kan pas na een keuze.
- Is de berekening zelf niet te openen, dan blijven de lijst, de besluiten en andere berekeningen bruikbaar. De melding noemt wat ontbreekt.
- Bij een besluit blijft de waarschuwing over de modelzone staan zolang de bewaarde uitkomst die zone bevat. Is de zone niet te lezen, dan
  staat "modelzone" bij wat ontbreekt.
- Is de indicator voor kwaliteit niet te bepalen, dan noemt het log nu de eigenlijke oorzaak (`kwaliteitsfout` in de kern). Dit pad is
  niet apart beproefd.

## Herstel na review: een berekening telt niet alleen als geheel

De bevindingen rusten op dezelfde aanname: een bewaarde berekening is compleet en heeft de vorm van nu. Zij besliste op deze plekken.

| Plek | Nu |
|---|---|
| Besluit tegenover modelzone (R1-F1): de applicatie heropende eerst alles en vulde bij een fout zelf "wijkt niet af" in | `analyse.beslissing.tegenover_model` beslist op de bewaarde uitkomst. Alleen een berekening van vóór de prijsgrenzen heeft ook invoer en grondslag nodig. Een onleesbare zone laat de afwijking open. |
| Openen onder Waardering (R1-F2): de omzetting liep binnen de React-state-update | De omzetting gaat vooraf en noemt wat ontbreekt; de lijst en wat er al stond, blijven in beeld. |
| Bewaarde prijsgrenzen gebruiken of opnieuw berekenen (R2-F1): de applicatie en Analyse kozen elk zelf | Alleen `prijsgrenzen.van_berekening` kiest. Openen (`analyse.met_keuzes`) en vergelijken met een besluit gebruiken haar allebei. `_met_keuzes` is uit de applicatie weg. |
| De grondslag ging ongetoetst naar het scherm (R2-F2) | `heropend` toetst invoer en grondslag samen, vóór de state-update, en noemt wat ontbreekt. Waardering en "Bekijk deze berekening" gebruiken dezelfde functie. |
| Elk ander gebrek, zoals in de uitkomst, liet het tekenen van de hele pagina mislukken | Het bestaande vangnet van de dialoog staat nu als `Vang` in `melding.tsx`, ook om de drie kaarten en de berekening bij een besluit. De lijst blijft in beeld; een andere keuze probeert opnieuw. |

Proef in de browser op 390 px, met kopieën van een echte bewaarde AD.AS-berekening in de testdatabase. De zone is daarin op KOPEN gezet:

| Geval | Uitkomst |
|---|---|
| Kapotte grondslag, zone KOPEN, besluit verkopen (R1-F1) | waarschuwing blijft; alleen `koersvaluta` niet te lezen |
| Hetzelfde met intacte grondslag | dezelfde waarschuwing |
| Uitkomst zonder prijsgrenzen, grondslag intact | zone opnieuw bepaald, geen gebrek |
| Uitkomst zonder prijsgrenzen, grondslag kapot | "niet te lezen: koersvaluta en modelzone" |
| Nieuwste berekening zonder `start`, automatisch geopend (R1-F2) | "ontbreekt: start", lijst zichtbaar; een eerdere, intacte berekening opent daarna gewoon |
| Alleen `koers` binnen `start` ontbreekt | "ontbreekt: koers bij start"; de geopende berekening blijft staan |

| Nieuwste berekening zonder `start` in de grondslag, automatisch geopend (R2-F2) | "ontbreekt: start in de grondslag", lijst zichtbaar; de intacte berekening opent daarna gewoon |
| Uitkomst zonder `paden` | "Deze berekening is niet te tonen", met de lijst; de positiekaart blijft; een andere berekening opent daarna gewoon |
| Uitkomst zonder prijsgrenzen (R2-F1) | geopende berekening en besluit geven dezelfde zone |
| "Bekijk deze berekening" bij vier besluiten | intact, zonder prijsgrenzen en zonder `paden` openen; met kapotte grondslag volgt de reden |

Geen paginafouten.

## Bewijs

Eigen testomgeving, 29 december 2026, met Ahold Delhaize (`AD.AS`) en Bank of America (`BAC.US`) uit `loop-65`. Beide versies draaiden op
dezelfde database en koersen. Vergeleken zijn de volledige antwoorden van Mijn aandelen, Verdienkracht, Prijs, Waardering en Beslissing.

| Proef | Uitkomst |
|---|---|
| Zelfde gegevens | gelijk |
| Ontbrekende kern, en kern volgens een eerdere bepaling, in `leveringen` en `uitkomsten`, na herstart | gelijk aan de startversie |
| Hetzelfde met onleesbare bronbestanden | gelijk aan de startversie |
| Ophalen bezig (nagezet) en mislukt (nagezet) | gelijk |
| Herstart met een lopende ophaalactie | alleen het tijdstip in de melding verschilt; "Ophalen onderbroken" |
| BAC echt opnieuw ophalen | bezig, na 27 s klaar, zelfde jaarcijfers; dezelfde klik start niets opnieuw |
| Storing bij het ophalen (nagebootst) en onderbreking van een echte actie | melding met tijdstip, alle boekjaren blijven staan |
| BAC verwijderen en opnieuw toevoegen | geen stand meer, geen oude stand |
| Berekening met naam en horizon en een zonder naam, op de startversie bewaard; de eerste aan een besluit gekoppeld | lijst, besluit, invoer en uitkomst gelijk |
| Berekening zonder `soort`, en een met kapotte grondslag zonder `start` | op beide plekken gemeld, op 390 px breed, zonder paginafout |
| Architectuurcontrole in een kopie met beide uitzonderingen leeg | geen schendingen; buiten `opslag.py` geen `execute` in `backend/aimm` |
| Backendtests van ophalen, overgang, opruimen, prijs, waardering, besluit en verdienkracht | 230 geslaagd vóór het herstel; daarna besluit, waardering, prijsgrenzen en positie opnieuw, 26 geslaagd |

Voor een onleesbaar bronbestand verwees de database in de proef naar een bestand dat niet bestaat; de gedeelde broncache bleef ongemoeid.
Er is geen test toegevoegd.

## Grenzen en open punten

- **Cijferpakket.** Niet apart gekopieerd en vergeleken. Zijn invoer (Verdienkracht en Prijs) is voor beide aandelen gelijk en de code die
  het pakket maakt, is niet gewijzigd.
- **Voor de monitor.** De twee uitzonderingen in `regels.toml` en het voorbeeld `schoon/backend/aimm/app.py` staan er nog, zoals afgesproken.
  Ook de regels hierover in `docs/roadmap.md` zijn niet bijgewerkt.
- **`scripts/proef_overgang.py`** staat nog als proef in de README en leest en schrijft `opvragen` rechtstreeks. De tabel is
  gelijk gebleven. Het script is hier niet gedraaid.

<!-- promptmanager-loop-run-trace run=907 -->
## Runspoor AIMM #312

Dit runspoor vat het opgeslagen bewijs van AIMM #312 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #312
- Keten: `Implementation`
- Branch: `delivery/run-907-opslag-bewerkingen-in-begrippen` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `85d5b8a7fb5b`, spec `8c1e1f10d6e8`

### Release

- Automatisch geaccepteerd op 2026-12-29 23:06:09 na een positieve acceptatieproef (item #15621) en het oordeel van de Supervisor (item #15630).
- Releasecommit: `d963201adf73`
- Mergecommit: `7d4f11f17810`
- Gedeployde commit: `7d4f11f17810`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `85d5b8a7fb5b`, spec `8c1e1f10d6e8`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `85d5b8a7fb5b`, spec `8c1e1f10d6e8`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `85d5b8a7fb5b`, spec `8c1e1f10d6e8`
- Eerdere controlerondes: 2

### Hoofdbranch

- Hoofdbranch `64e2accad8ad` samengevoegd vóór de review: merge `1a9d63b367c9`
- Controles op het samengevoegde resultaat (item #15600): uitkomst green
- Hoofdbranch `e7f9149815e3` samengevoegd vóór de review: merge `d963201adf73`
- Controles op het samengevoegde resultaat (item #15614): uitkomst green

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `becfb20ced9d`, spec `8c1e1f10d6e8`, bevindingen: 2
  - hoog: Bij een onleesbare grondslag beslist de applicatie zelf dat de modelzone ontbreekt en wijkt\_af onwaar is, terwijl een bewaarde uitkomst nog KOPEN kan aangeven tegenover een verkoopbesluit, waardoor de waarschuwing verdwijnt in strijd met ‘Eén eigenaar per beslissing’ en ‘Niets gaat stil verloren’ e…
  - middel: Bij de nieuwste opgeslagen AD.AS-berekening met alleen start verwijderd in het geheugen, zoals na een veldhernoeming, meldt de samenvatting de ontbrekende koersgegevens maar geeft \_heropen de invoer door en faalt vanServer met ‘Cannot convert undefined or null to object’ binnen de React-state-updat…
  - Tegelijk met de controles (item #15580): controles green in 347 s, review in 83 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `928f15eeb055`, spec `8c1e1f10d6e8`, bevindingen: 2
  - hoog: De keuze om bewaarde persoonlijke prijsgrenzen te gebruiken of ze opnieuw te berekenen staat nu zowel in de applicatie als in Analyse, waardoor bij een gewijzigde uitkomstvorm de geopende berekening en de waarschuwing bij het besluit uiteen kunnen lopen en volgens ‘Eén eigenaar per beslissing’ beid…
  - middel: Bij de opgeslagen AD.AS-berekening 1 met alleen basis.start verwijderd in het geheugen, zoals na een veldhernoeming, slagen \_heropen, grondslagkenmerk en vanServer maar faalt verschillen tijdens het tekenen op het lezen van koers, waardoor automatisch openen nog steeds de keuze van een eerdere bere…
  - Tegelijk met de controles (item #15600): controles green in 264 s, review in 88 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `85d5b8a7fb5b`, spec `8c1e1f10d6e8`, bevindingen: 1
  - middel: Bij een kopie van de opgeslagen AD.AS-berekening 1 met een extra kapitaalveld, zoals na het vervallen van een eerdere aanname, slaagt heropend maar crasht naarServer op de onbekende veldnaam buiten alle vangnetten, waardoor automatisch openen de keuze voor een andere berekening nog steeds blokkeert…
  - Tegelijk met de controles (item #15614): controles green in 566 s, review in 76 s

### Acceptatieproeven

- Versie `d963201adf73`: AKKOORD

### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
