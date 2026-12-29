# Bij Codex ontbreekt welke pagina's niet gelezen konden worden

## Symptoom

Kon Claude een opgevraagde pagina niet lezen, dan staat zij onder het antwoord bij *Opgevraagd, maar niet gelezen*.
Bij Codex staat daar nooit iets, ook niet als een bron onbereikbaar was. De belegger kan dan denken dat elke
opgevraagde bron is gelezen.

Nagespeeld op 29 december 2026 met de live code, het echte Codex 0.180.0 en `gpt-6.3-astra`. Codex kreeg de opdracht
`https://www.jumbo.com/nieuws/deze-pagina-bestaat-niet-12345/` te openen en zei zelf dat dit mislukte. AIMM legde vast:
`"ongelezen": []`.

In de proefbeurten van 27 december gebeurde hetzelfde met het volledige jaarverslag 2025 van Ahold Delhaize en een
marktbericht van NielsenIQ. In de live gesprekken sinds 28 december mislukte geen enkele opening.

## Oorzaak en bronproef

Duiding heeft één plek voor wat niet is gelezen: `miste` in [raadpleging.py](../../../../backend/aimm/duiding/raadpleging.py).
Die kwam er met [D7](../../../features/.archive/d7-claude-als-dienst/report.md), maar alleen Claude meldt daar iets.
[codex.py](../../../../backend/aimm/duiding/codex.py) slaat in `_neem_op` elk resultaat zonder adres over. Dat was juist zolang
AIMM alleen geopende pagina's kende: een mislukte opening is geen geopende pagina. Zij is wel een gemiste.

Dit ontvangt AIMM van Codex, ingekort:

```json
{"action": {"type": "openPage", "url": "https://www.jumbo.com/nieuws/deze-pagina-bestaat-niet-12345/"},
 "results": [{"type": "text_result", "ref_id": "turn1view0", "title": "Internal Error"}]}

{"action": {"type": "findInPage", "url": "https://media.aholddelhaize.com/media/um1hqw4v/annual-report-2025.pdf", "pattern": "758"},
 "results": [{"type": "text_result", "ref_id": "turn20view0", "title": "Internal Error"}]}

{"action": {"type": "findInPage", "url": null, "pattern": "zebrapad"},
 "results": [{"type": "text_result", "ref_id": "turn3view0", "title": "QR - 2026 Q3 DOC", "url": "https://media.aholddelhaize.com/media/voehurnq/ahold-delhaize-q3-2026-interim-report.pdf"}]}

{"action": {"type": "openPage", "url": "https://nielseniq.com/global/nl/bestaat-niet-1/"},
 "results": [{"type": "text_result", "ref_id": "turn4view0", "title": "Internal Error"}, {"type": "text_result", "ref_id": "turn4view1", "title": "Internal Error"}]}

{"action": {"type": "other"}, "results": []}
```

- Eerste en tweede: niet gelezen. Het adres staat bij de opdracht, niet bij het resultaat.
- Derde: gelezen, alleen zonder treffer voor het zoekwoord.
- Vierde: Codex kreeg de opdracht ook `https://nielseniq.com/global/nl/bestaat-niet-2/` te openen. De opdracht noemt alleen het
  eerste adres. Welk resultaat bij welk adres hoort, staat er niet.
- Vijfde: een afbeelding van een bladzijde. Dat is geen mislukte opening.

Alle webstappen buiten het zoeken, uit de bewaarde Codex-sessies van december:

| Stap | Aantal |
|---|---:|
| Met het adres van de gelezen pagina | 485 |
| Mislukt, met adres bij de opdracht | 11 |
| Mislukt, zonder adres (`other`) | 2 |
| Zonder resultaat (afbeelding van een bladzijde) | 5 |

## Gewenst gedrag

De belegger ziet bij Codex, net als bij Claude, welke opgevraagde bron niet is gelezen. De lezer van Codex in Duiding
beslist wat een mislukte opening is. Het vastleggen, het scherm en de kopie bestaan al en gelden voor beide diensten.

- Een pagina die Codex opvroeg en niet kon lezen, staat met haar adres bij *Opgevraagd, maar niet gelezen* en in de kopie.
- Las Codex dezelfde pagina in die beurt wel, eerder of later, dan staat zij alleen bij de geopende pagina's.
- AIMM noemt nooit een pagina als niet gelezen op een gok. Is niet vast te stellen welk adres mislukte, dan blijft die opening
  onvermeld. Dat is een bekende grens en gaat vóór volledigheid.
- Zoeken zonder treffer in een gelezen pagina, een afbeelding van een bladzijde en een gewone zoekopdracht zijn geen gemiste pagina.
- Geopende pagina's, hun titel, tijdstip en herkomst, de zoekopdrachten en alles bij Claude blijven gelijk.

## Acceptatie

De webstappen van Codex zijn in de testomgeving niet op te roepen zonder abonnement. Verwerk daarom de vijf stappen hierboven, zoals
Codex ze gaf, met de lezer van Codex.

1. Na stap 1 en 2 staan het Jumbo-adres en het Ahold-jaarverslag bij de niet gelezen pagina's. Nu blijft die lijst leeg.
2. Stap 3 en 5 voegen daar niets aan toe. Het kwartaalbericht `QR - 2026 Q3 DOC` staat bij de geopende pagina's.
3. Stap 4 noemt `bestaat-niet-1` en niet `bestaat-niet-2`.
4. Slaagt een opening van het Jumbo-adres in dezelfde beurt, vóór of na de mislukking, dan staat het alleen bij de geopende pagina's.
5. Lukt in één stap het eerste adres en mislukt het tweede, dan staat het eerste niet bij de niet gelezen pagina's.
6. Een antwoord van Codex met de uitkomst van stap 1 toont het Jumbo-adres op het scherm onder *Opgevraagd, maar niet gelezen*.
   **Kopieer antwoord** noemt het ook.

Al bewaarde antwoorden blijven zoals ze zijn. Een nieuwe automatische test is niet nodig volgens
[CLAUDE.md](../../../../CLAUDE.md#automatische-tests).

## Reparatie

**Oorzaak.** `_neem_op` in [codex.py](../../../../backend/aimm/duiding/codex.py) sloeg een opening zonder adres over en keek niet naar het
adres in de opdracht.

**Herstel.** De lezer van Codex bekijkt nu alle openingen van een stap samen, dus alle resultaten met `view` in hun kenmerk:

- Heeft geen enkele opening een adres, dan is het adres uit de opdracht gemist (`miste`).
- Lukte elke opening, dan is het adres uit de opdracht gelezen. `bereikte` in [raadpleging.py](../../../../backend/aimm/duiding/raadpleging.py)
  onthoudt dat, ook als de pagina zelf een ander adres noemt. Dat komt voor: Codex vroeg bij EUR-Lex `CELEX:32017R0585` op en kreeg
  `CELEX%3A32017R0585` terug. Zonder deze regel bleef zo'n pagina na een eerdere mislukking als niet gelezen staan.
- Lukte een deel, dan blijft onvermeld wat mislukte.

Opslag, scherm, kopie en de lezer van Claude zijn niet gewijzigd. De README noemt de grens. Er is geen test toegevoegd.

**Bewijs.**

- De vijf stappen uit dit rapport en de volgordes van acceptatie 4 en 5 gaven met de lezer van Codex de verwachte uitkomst.
- Alle webstappen uit 74 bewaarde Codex-sessies (38 van AIMM, 36 van de ontwikkelomgeving) zijn per sessie door de oude en de nieuwe lezer
  gehaald. Zoekopdrachten, geopende pagina's, titels en herkomst zijn gelijk; het tijdstip is niet vergeleken. De oude lezer noemde
  0 ongelezen pagina's, de nieuwe 7 en 25. Geen daarvan is in dezelfde sessie ook geopend.
- Schermproef op 320 pixels breed met Ahold Delhaize: een Codex-antwoord van de nagebootste modeldienst, waarbij de uitkomst van stap 1
  in de proefdatabase is gezet. Het Jumbo-adres staat onder *Opgevraagd, maar niet gelezen* en in **Kopieer antwoord**.
- `sh scripts/check.sh` slaagt: 497 backendtests en de typecontrole.

**Routes.** Openen en zoeken binnen een pagina lopen door dezelfde regel. Een mislukte opening binnen een zoekstap of een stap `other` heeft
geen adres en blijft onvermeld.

**Grenzen.**

- Lukt een deel van een stap, dan staat niet vast welk adres mislukte. In de sessies van AIMM kwam dat niet voor.
- Opent Codex een eerder mislukte pagina daarna onder een ander adres, en noemt die stap het eerste adres niet, dan blijft het eerste
  adres als niet gelezen staan. AIMM kan dan niet vaststellen dat het dezelfde pagina is.
- Een beurt met het echte model van Codex is niet uitgevoerd.

### Herstel van de opslagcontrole

**Oorzaak.** `sh scripts/opslagcontrole.sh` liep in de tijdslimiet door geheugentekort, niet door het herstel van Codex: de controle gebruikt
Duiding niet. In de achtergebleven container stond `oom_kill 1`: Linux had één deelproces afgebroken. De overige processen deden niets meer.
`multiprocessing.Pool` meldt zo'n afgebroken proces niet. De levering was kwijt en het script bleef erop wachten.

**Herstel.** [opslagcontrole.py](../../../../scripts/opslagcontrole.py) verwerkt elke levering nu in een eigen proces en merkt het als dat wegvalt.
Dan volgt één nieuwe poging. Valt het proces weer weg, dan is die levering rood met de reden. Wat de controle per levering toetst, is gelijk
gebleven. Geen ander script gebruikt zo'n `Pool`. De README noemt de duur, het geheugen en de nieuwe poging.

**Bewijs.**

- Volledige controle waarin het proces van TotalEnergies met opzet werd afgebroken (`SIGKILL`, zoals Linux bij geheugentekort doet): de levering werd
  opnieuw verwerkt en de controle eindigde groen, 37 van 37 leveringen in 242 s.
- Nagebootst: een proces dat eenmaal wegvalt, slaagt alsnog. Een proces dat altijd wegvalt, geeft rood. De andere leveringen lopen door.
- `sh scripts/architectuur.sh`: geen schendingen.

**Grens.** De controle gebruikte tot 5,5 GB. Volgens de Loopmonitor delen lussen samen 8 GB. Draaien er twee tegelijk, dan kan een proces dus opnieuw
worden afgebroken. Gebeurt dat twee keer bij dezelfde levering, dan is de controle rood met de reden.

<!-- promptmanager-loop-run-trace run=897 -->
### Runspoor AIMM #302

Dit runspoor vat het opgeslagen bewijs van AIMM #302 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #302
- Keten: `Bugfix`
- Branch: `delivery/run-897-codex-verzwijgt-ongelezen-paginas` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `1e3ba9512d3b`, spec `4c3709104d76`

#### Release

- Automatisch geaccepteerd op 2026-12-29 18:49:35 na een positieve acceptatieproef (item #15463).
- Releasecommit: `f32690c6e376`
- Mergecommit: `d60655499c05`
- Gedeployde commit: `d60655499c05`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `1e3ba9512d3b`, spec `4c3709104d76`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `1e3ba9512d3b`, spec `4c3709104d76`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `1e3ba9512d3b`, spec `4c3709104d76`
- Eerdere controlerondes: 1

#### Hoofdbranch

- Hoofdbranch `63a749b37e20` samengevoegd vóór de review: merge `a87a5e75bb2e`
- Controles op het samengevoegde resultaat (item #15412): uitkomst red
- Hoofdbranch `4ad83e9bfe14` samengevoegd vóór de review: merge `746e1883d8b5`
- Controles op het samengevoegde resultaat (item #15453): uitkomst green
- Hoofdbranch `d1ff7cd1f303` samengevoegd na de acceptatie: merge `28a7c1eb7356`
- Controles op het samengevoegde resultaat (item #15465): uitkomst green; deze controles gaven de geaccepteerde release vrij
- Hoofdbranch `12f8b8ef28fb` samengevoegd na de acceptatie: merge `f32690c6e376`
- Controles op het samengevoegde resultaat (item #15469): overgenomen van item #15465, de hoofdbranch bracht alleen Markdown

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `20661f542b5c`, spec `4c3709104d76`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #15412): controles red in 3604 s, review in 30 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `1e3ba9512d3b`, spec `4c3709104d76`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #15453): controles green in 231 s, review in 33 s

#### Acceptatieproeven

- Versie `746e1883d8b5`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
