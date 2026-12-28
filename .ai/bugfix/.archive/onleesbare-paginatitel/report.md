# Een geopende webpagina krijgt opmaakcode als titel

## Symptoom

Onder een antwoord in de dialoog staan de webpagina's die de specialist opende. De belegger
leest daar op welke bron het antwoord rust. In de live versie stond op 28 december 2026 bij
een Ahold-vraag als titel `<visual_element id="e1">`. Bedoeld was de toelichting van het
bestuur bij het derde kwartaal van 2026:
`https://media.aholddelhaize.com/media/2vrj4ulc/ahold-delhaize-q3-2026-management-prepared-remarks.pdf`.
De link en de herkomst klopten wel.

## Oorzaak en bronproef

[Raadpleging.neem_op](../../../../backend/aimm/duiding/raadpleging.py) bewaart per adres de eerste
titel die langskomt, ook uit een zoekresultaat. Bij een pdf beschrijft die titel vaak niet het
document, maar het gevonden fragment: een kop, een zin uit de tekst of opmaakcode van de
tekstherkenning. Het openen van een pagina levert een eigen resultaat, met een kenmerk als
`turn19view0`. Het zoekresultaat gaat vooraf en wint daardoor.

Voor dit document gaf Codex in dezelfde beurt, met de fragmenttekst weggelaten:

```json
{"ref_id": "turn0search16", "title": "<visual_element id=\"e1\">", "url": "https://media.aholddelhaize.com/media/2vrj4ulc/ahold-delhaize-q3-2026-management-prepared-remarks.pdf"}
{"ref_id": "turn19view0", "snippet": "Total lines: 417", "url": "https://media.aholddelhaize.com/media/2vrj4ulc/ahold-delhaize-q3-2026-management-prepared-remarks.pdf"}
```

Het openen meldde dus geen titel. Zonder titel toont
[het scherm](../../../../frontend/app/dialoog/raadpleging.tsx) al de bestandsnaam. Die is hier leesbaar.

Alle 63 bewaarde Codex-sessies zijn nagelezen, met de regel van nu toegepast op 173 geopende pagina's:

| Titel die AIMM bewaart | Aantal |
|---|---:|
| Gelijk aan de titel bij het openen | 154 |
| Geen titel, ook niet bij het openen | 14 |
| Alleen uit een zoekresultaat | 5 |

De laatste vijf zijn steeds dit Ahold-document: viermaal `<visual_element id="e1">` en eenmaal
`Ahold Delhaize`. Een titel uit een zoekresultaat gaf in deze sessies dus nooit een betere naam.
Andere zoekresultaten hebben hetzelfde gebrek, zoals `<table id="e1">` bij Philip Morris en
`We calculate identical sales, excluding fuel, …` bij Kroger. Die adressen kwamen alleen
als zoekresultaat voorbij, maar kunnen bij een volgende vraag wel worden geopend.

## Gewenst gedrag

De belegger herkent aan de naam welke pagina de specialist opende.

- De getoonde naam hoort bij de geopende pagina zelf, niet bij een fragment uit een zoekresultaat.
- Meldt de pagina geen titel, dan blijft de bestandsnaam zichtbaar, zoals nu al gebeurt.
- Los dit op bij de keuze van de titel. Een lijst met verboden tekens of woorden herstelt de
  oorzaak niet: ook een gewone zin uit een fragment is geen titel.
- Adres, tijdstip, herkomst, volgorde en zoekopdrachten blijven gelijk.

## Acceptatie

1. Verwerk de twee resultaten hierboven in deze volgorde. Het Ahold-document toont
   `ahold-delhaize-q3-2026-management-prepared-remarks.pdf`.
2. Een pagina die bij het openen een titel meldt, houdt die titel, ook als een eerder
   zoekresultaat iets anders noemde. Voorbeeld: Aholds kwartaalbericht blijft `QR - 2026 Q3 DOC`.
3. Een geopende SEC-bijlage zonder titel toont nog steeds haar bestandsnaam, zoals
   `quarterlyexhibit992-q32026.htm`.

Al bewaarde antwoorden houden hun oude titel. Een overgang daarvoor is niet nodig.
Een nieuwe automatische test is niet nodig volgens [CLAUDE.md](../../../../CLAUDE.md#automatische-tests):
een verkeerde titel is zichtbaar en verandert geen cijfer.

## Reparatie

**Oorzaak.** `Raadpleging.neem_op` hield titels per adres bij, los van de vraag of het resultaat een opening was.
Het eerste zoekresultaat bepaalde zo de naam van een pagina die pas later openging.

**Herstel.** [raadpleging.py](../../../../backend/aimm/duiding/raadpleging.py) slaat resultaten zonder `view` in hun
kenmerk nu over. De titel staat bij de geopende pagina zelf. De eerste titel die een opening meldt geldt, ook als
een eerdere opening van dezelfde pagina er geen had. De aparte titellijst is vervallen. Het scherm is niet gewijzigd.

**Bewijs.** De oude en de nieuwe code verwerkten op 28 december 2026 dezelfde 63 bewaarde Codex-sessies uit de live
omgeving, met 173 geopende pagina's:

| Uitkomst | Aantal |
|---|---:|
| Titel gelijk | 168 |
| Titel gewijzigd, steeds het Ahold-document, nu zonder titel | 5 |

- Acceptatie 1: de twee resultaten uit dit rapport, in die volgorde, geven geen titel. Het scherm toont dan het laatste
  deel van het adres: `ahold-delhaize-q3-2026-management-prepared-remarks.pdf`.
- Acceptatie 2: `QR - 2026 Q3 DOC` blijft staan.
- Acceptatie 3: `quarterlyexhibit992-q32026.htm` heeft nog steeds geen titel en houdt dus haar bestandsnaam.
- Adressen, volgorde, herkomst zonder benoeming en zoekopdrachten zijn in alle sessies gelijk.

**Routes.** Openen en zoeken in een geopende pagina (`findInPage`) komen beide met een `view`-kenmerk door `neem_op`.
De stand tijdens de beurt, het bewaarde antwoord en **Kopieer antwoord** gebruiken allemaal die ene titel.
Weblinks in het antwoord worden op adres herkend en veranderen niet.

**Grenzen.** De schermnaam is afgeleid uit de ongewijzigde code van `titelVan`, niet in een browser bekeken.
De sessies zijn rechtstreeks aan `neem_op` gegeven; er is geen nieuwe beurt met Codex gestart. Een titel die de pagina
zelf meldt blijft staan, ook als die weinig zegt, zoals `PRESS RELEASE` bij Shell.

<!-- promptmanager-loop-run-trace run=879 -->
### Runspoor AIMM #284

Dit runspoor vat het opgeslagen bewijs van AIMM #284 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #284
- Keten: `Bugfix`
- Branch: `delivery/run-879-onleesbare-paginatitel` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `0029c4eb4e0e`, spec `d19f12745c13`

#### Release

- Automatisch geaccepteerd op 2026-12-28 23:38:28 na een positieve acceptatieproef (item #15001).
- Releasecommit: `ff77963eb956`
- Mergecommit: `4806c8e3cc65`
- Gedeployde commit: `4806c8e3cc65`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `0029c4eb4e0e`, spec `d19f12745c13`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `0029c4eb4e0e`, spec `d19f12745c13`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `0029c4eb4e0e`, spec `d19f12745c13`
- Eerdere controlerondes: 0

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `0029c4eb4e0e`, spec `d19f12745c13`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #14996): controles green in 239 s, review in 23 s

#### Acceptatieproeven

- Versie `ff77963eb956`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
