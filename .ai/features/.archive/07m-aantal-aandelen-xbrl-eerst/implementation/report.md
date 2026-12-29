# Bouwverslag 07m: het aantal aandelen, XBRL eerst

Hoort bij de [spec](../spec.md) en de [bronproef](../bronproef.md).

## Resultaat

Bij een Europese onderneming komt het aantal aandelen nu uit het laatste jaarverslag als dat het in XBRL meldt:
rechtstreeks, en anders als uitgegeven min ingekochte aandelen. Alleen als beide ontbreken, levert EODHD het, met de
reden. Voor Amerikaanse ondernemingen verandert niets.

| Onderneming | Vóór | Nu | Herkomst |
|---|---|---|---|
| ASML | 385.417.742, zonder dag | 385.400.000 per 31 december 2025 | gerapporteerd |
| TotalEnergies | 2.180.379.851, zonder dag | 2.142.883.014 per 31 december 2025 | afgeleid: 2.206.585.543 − 63.702.529 |
| Ahold Delhaize, Shell, LVMH, Air Liquide, Iberdrola, Sligro | EODHD | hetzelfde aantal | EODHD, met de reden |

## Hoe het werkt

- **Normalisatie beslist de bron.** `_uitstaand` in `normalisatie/per_aandeel.py` leest alle indieningen van het laatste
  jaarverslag samen; `_standen` leest er één. De begrippen en onderdelen staan in `tabellen/ifrs.json`.
- **Analyse** behandelt een aantal uit het jaarverslag als dat van het SEC-voorblad: peildatum, splitsingscontrole en geen `≈`.
  Bij open bewijs over de soorten vergelijkt zij het met het EODHD-jaarcijfer, niet met het latere kwartaalcijfer.
- **Rapportage** toont één gedeelde rij `Aantalrij`, ook bij banken en verzekeraars.
- Opgeslagen jaarcijfers en prijzen worden opnieuw berekend: `PUBLICATIEKEUZE` 163 en `PRIJSVERSIE` 37.

Keuzes waar de spec ruimte liet:

- Een afleiding telt alleen als het verslag onder `NumberOfSharesIssued` precies geplaatst kapitaal en ingekochte aandelen
  als onderdelen noemt. Het minteken bij ingekochte aandelen mag ontbreken; de kolom zegt al wat het is.
- Verschillen twee indieningen alleen in afronding, dan spreken zij elkaar niet tegen.
- Meldt een verslag het aantal alleen per soort, dan staan die aantallen in **Herkomst** en blijft het totaal open. AIMM valt
  dan niet terug op EODHD, want dat kan één van de soorten zijn.

## Herstel van R1-F1 tot en met R1-F4

**Aanname die niet klopte:** wie de broncode en de volgorde van de posten kent, kent ook hun betekenis. Zij besliste op deze plekken:

| Plek | Wat daar opnieuw werd beslist | Nu vastgelegd door |
|---|---|---|
| `prijstabel.tsx`, bron `ESEF` | welk EODHD-cijfer toetst, op welk moment, en dat het kwartaalcijfer alleen informatie is | Analyse: `controlerol`, en bij de narekening `naam`, `maat` en `jaar` |
| `prijstabel.tsx`, eerste en tweede post, `Math.abs` | wat uitgegeven en ingekocht is en met welk teken het telt | Normalisatie: per post `rol` en `bijdrage`; het saldo is hun som |
| `prijstabel.tsx`, aanwezigheid van `feiten` | of het aantal gerapporteerd of afgeleid is | Normalisatie: `methode` |
| `prijs.py`, drie keer bron `ESEF` | welke maat geldt | één keer in `_aantal`; de narekening volgt `controlerol` |

- **R1-F3:** aantallen per soort blijven nu ook staan als het verslag daarnaast een totaal meldt. Het totaal telt.
- **R1-F4:** een splitsing na de peildatum gaat voor op een mislukte narekening. De regel is bij R2-F1 verbreed.

**Bewijs bij dit herstel**

- Commit `cc4f578` en deze code geven op 37 leveringen (register en `proef-09k`, proefkoers 100) hetzelfde aantal en
  dezelfde beurswaarde en uitkomsten. Alleen de vastgelegde toelichting bij het aantal verschilt.
- Scherm opnieuw bekeken op ASML, TotalEnergies en Ahold Delhaize: bedragen, narekening en herkomst kloppen, ook op 320 px.
- Met omgedraaide posten bij TotalEnergies houden uitgegeven en ingekocht op het scherm hun eigen rol en teken.
- R1-F3, nagebootst: een totaal van 100 naast soorten van 70 en 30 geeft 100 en bewaart beide soorten. Op het scherm staan
  soorten onder **Herkomst**, ook nagebootst.
- R1-F4, nagebootst: ASML met een splitsing 2 voor 1 op 1 mei 2026 en verdubbelde EODHD-cijfers meldt die splitsing.
  Daarvoor stond er "Niet na te rekenen".
- `scripts/check.sh` en `scripts/architectuur.sh` slagen. `scripts/opslagcontrole.sh` is groen: 37 van 37 leveringen.

## Herstel van R2-F1

**Aanname die niet klopte:** een splitsing telt alleen als verklaring wanneer het narekenen mislukt. Zij besliste op één plek,
`_beurswaarde` in `analyse/prijs.py`, en werkte door in alles wat die reden overneemt: beurswaarde, kasrendement,
uitkeringsrendement, vereiste groei en bij een bank koers / boekwaarde. Een bank wordt niet nagerekend en kreeg de datum nooit.

De regel kijkt nu niet meer naar de narekening, maar naar het aantal:

| Aantal | Reden bij een open beurswaarde |
|---|---|
| Met peildatum, volledigheid niet bewezen | een bekende splitsing na de peildatum, anders de soortreden |
| Zeker meer dan één soort | altijd de soortreden; het aantal is dan niet bruikbaar |
| Zonder peildatum, of zonder bruikbare waarde | de soortreden, zoals vóór deze stap |

Alleen een peildatum als voorwaarde volstaat niet. Nike en Ford hebben een oud voorbladtotaal (17 juli 2015 en 28 april 2011).
De splitsing van Nike in december 2015 zou daar de reden over meer soorten aandelen verdringen.

**Bewijs**

Commit `ffbe567` en deze code zijn vergeleken op 37 leveringen (register en `proef-09k`, proefkoers 100 op 18 december 2026):
zonder splitsing en met een nagebootste splitsing 2 voor 1 op 24 december 2015, 1 mei 2026 of 10 december 2026.

- **Zonder splitsing:** op alle 37 leveringen is elke uitkomst gelijk.
- **Nordea**, 3.434.000.000 aandelen: zonder splitsing blijft "Niet bewezen dat er één soort aandelen uitstaat…". Met de splitsing
  op 1 mei 2026 blijft de beurswaarde open met "Het aandeel is gesplitst op 1 mei 2026 (2 voor 1)."; de verhoudingen met de
  boekwaarde noemen die reden ook.
- **ASML** en **TotalEnergies** melden de splitsing op 1 mei 2026 zoals eerder.
- **Nike**, **Ford** en **Alphabet** houden bij elke splitsing hun reden over meer soorten aandelen.
- **Bank of America**, **Travelers** en **Progressive** hebben ook een aantal met peildatum en open soortbewijs. Alleen bij een
  splitsing na die peildatum noemen zij nu de datum. Zonder splitsing verandert er niets.
- **Iberdrola** heeft een EODHD-aantal zonder peildatum. Bij een splitsing na de controledatum meldt het weer de mislukte
  narekening, zoals vóór deze stap.

`scripts/check.sh` (495 tests) en `scripts/architectuur.sh` slagen. Er is geen test bijgekomen: de beurswaarde was in elk geval al
open, alleen de reden verandert. Het scherm is niet opnieuw bekeken.

## Bewijs

**Bronproef, vóór en na.** Elke levering uit het register en uit `proef-09k` is met commit `87bb0d8` en met deze code
genormaliseerd en geprijsd op dezelfde proefkoers van 100, met de cache alleen-lezen.

- Alleen bij ASML en TotalEnergies veranderen beurswaarde, kasrendement, uitkeringsrendement en vereiste groei.
- Bij Nordea verandert het aantal naar 3.434.000.000; de beurswaarde was en blijft open door het bewijs over de soorten.
- Bij elke andere Europese onderneming verandert alleen de toelichting bij het aantal. Alle Amerikaanse uitkomsten zijn gelijk,
  ook Walmart met 7.918.469.898 per 25 november 2026.
- LVMH houdt 490.630.174 van EODHD, met de reden dat het verslag alleen uitgegeven aandelen meldt.
- Met een nagebootste splitsing op 10 februari 2026 blijft de beurswaarde van ASML en TotalEnergies open, met die datum.

**Scherm.** In de testomgeving, met klaargezette leveringen en de koers van 28 december 2026:

| Proef | Gezien |
|---|---|
| ASML | "Aantal per 31 december 2025; wijkt 0,5% af van het kwartaalcijfer per 30 september 2026"; in **Herkomst** 0,9% onder het EODHD-jaarcijfer over 2025; geen `≈` om het aantal |
| TotalEnergies | 2.142.883.014, afgeleid, beide posten met een eigen link; verschil 5,1%; de beurswaarde staat er |
| Ahold Delhaize | 873.011.999, zonder peildatum; de reden staat in **Herkomst**; `≈` blijft |
| Breedte 320 px | geen horizontaal schuiven op deze drie pagina's |

De feit-id's in de links staan in de opgeslagen rapportpakketten op de regels "Balance at December 31, 2025" (ASML) en
"Au 31 décembre 2025" (TotalEnergies).

**Regressietests** in `tests/test_prijs.py`: welk aantal als uitstaand telt, en de vergelijking met het jaarcijfer.

## Wat open blijft

- **Externe verslaglinks:** niet bevestigd is dat de viewer van filings.xbrl.org opent en de regel selecteert. Op 29 december
  2026 kwam vanuit deze omgeving geen verbinding tot stand. Vast staat alleen dat de feit-id's in de opgeslagen
  rapportpakketten op de juiste regels staan. Dit raakt stap 2 en 4 van de acceptatietest.
- LVMH en Walmart zijn niet op het scherm bekeken; zij staan niet in de lijst voor de testomgeving. Hun aantallen komen uit de
  bronproef.
- Een aantal per soort, twee strijdige indieningen en een verslag met een ander onderdeel komen in de cache niet voor. Zij
  zijn alleen met nagebootste feiten getoetst, ook de weergave per soort.
- Het begrip garandeert niet dat eigen aandelen eraf zijn. Bij Nordea zijn dat er 14,0 miljoen (0,4%). **Herkomst** zegt dat
  AIMM ze niet aftrekt.

<!-- promptmanager-loop-run-trace run=883 -->
## Runspoor AIMM #288

Dit runspoor vat het opgeslagen bewijs van AIMM #288 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #288
- Keten: `Implementation`
- Branch: `delivery/run-883-07m-aantal-aandelen-xbrl-eerst` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `f113cfb8e0ed`, spec `0bf020b82d5f`

### Release

- Releasecommit: `2ec704a34050`
- Mergecommit: `def0bf939d01`
- Gedeployde commit: `def0bf939d01`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `1ed1fc7730ed`, spec `0bf020b82d5f`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `1ed1fc7730ed`, spec `0bf020b82d5f`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `1ed1fc7730ed`, spec `0bf020b82d5f`
- Eerdere controlerondes: 3

### Hoofdbranch

- Hoofdbranch `7337cbb55ed7` samengevoegd vóór de review: merge `cc4f5782fcc9`
- Controles op het samengevoegde resultaat (item #15066): uitkomst green
- Hoofdbranch `10fbe943263a` samengevoegd vóór de review: merge `ffbe5676dd20`
- Controles op het samengevoegde resultaat (item #15079): uitkomst green
- Hoofdbranch `630faff630d7` samengevoegd vóór de review: merge `ff78b80ae50a`
- Controles op het samengevoegde resultaat (item #15100): uitkomst green
- Hoofdbranch `0254a6a007e1` samengevoegd vóór de review: merge `845e47c70b79`
- Controles op het samengevoegde resultaat (item #15115): overgenomen van item #15100, de hoofdbranch bracht alleen Markdown
- Hoofdbranch `89d49b2aaee5` samengevoegd na de acceptatie: merge `2ec704a34050`
- Controles op het samengevoegde resultaat (item #15143): overgenomen van item #15115, de hoofdbranch bracht alleen Markdown

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `af8d4cd38fda`, spec `0bf020b82d5f`, bevindingen: 4
  - hoog: Bij ASML bepaalt Analyse dat het jaarcijfer de volledigheid toetst en bij TotalEnergies blijft de kwartaalafwijking van 5,1% informatief, maar Rapportage leidt die betekenis en het voorbehoud opnieuw af uit de broncode ESEF, in strijd met één eigenaar per beslissing uit CLAUDE.md, zodat Analyse de …
  - hoog: Bij TotalEnergies bepaalt Normalisatie het saldo van 2.206.585.543 uitgegeven en 63.702.529 ingekochte aandelen, maar Rapportage kent zelfstandig de betekenis van de eerste en tweede post en herhaalt de tekenbewerking met Math.abs terwijl zij het meegegeven teken negeert, waardoor de uitleg bij een…
  - middel: Een nagebootst verslag met een rechtstreeks gemeld totaal van 100 en daarnaast 70 aandelen A en 30 aandelen B levert uitsluitend het totaal op doordat beide functies vroeg terugkeren, waardoor bij een onderneming die haar kapitaal zowel geconsolideerd als per aandelenklasse rapporteert de belegger …
  - middel: Bij een nagebootste splitsing van ASML van twee voor één op 1 mei 2026 met een overeenkomstig aangepast EODHD-jaarcijfer stopt de beurswaardecontrole bij de afwijkende aantallen en ontbreekt de vereiste splitsingsdatum, waardoor de belegger een verschil in aandelenbasis kan aanzien voor ontbrekende…
  - Tegelijk met de controles (item #15066): controles green in 199 s, review in 192 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `d14be2d27b4b`, spec `0bf020b82d5f`, bevindingen: 1
  - middel: Analyse geeft een splitsing alleen voorrang bij een mislukte narekening, waardoor bij een bank zoals Nordea met open soortbewijs en 3.434.000.000 gerapporteerde aandelen een nagebootste splitsing van twee voor één op 1 mei 2026 uitsluitend de melding over ontbrekend soortbewijs oplevert en de beleg…
  - Tegelijk met de controles (item #15079): controles green in 190 s, review in 70 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `f113cfb8e0ed`, spec `0bf020b82d5f`, bevindingen: geen bevindingen

### Acceptatieproeven

- Versie `ffbe5676dd20`: AFKEUREN
- Versie `845e47c70b79`: ONVOLLEDIG

### Eigenaarsbesluiten

- 2026-12-29 02:51:09: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
