# Shells lange koerslijn is nog niet met een vers FIRDS-antwoord bevestigd

## Symptoom en bronproef

[07k](../../../features/.archive/07k-koers-over-een-isin-wissel/spec.md) belooft dat de koerslijn van Shell Amsterdam doorloopt
over de ISIN-wissel van 31 januari 2022. Bij de acceptatie van AIMM #232 op 27 december 2026 was dat niet te zien.

- ESMA FIRDS vulde zijn index opnieuw. Om 00:25 en 00:27 uur gaf het voor Shell geen enkele regel op XAMS.
- Het opgeslagen FIRDS-antwoord van Shell bevat de handelsdagen van `GB00B03MLX29` en `GB00B03MM408`, maar geen
  namen. Het veld `gnr_full_name` vraagt AIMM pas sinds 07k op.
- Zonder namen koppelt AIMM de soorten A en B niet aan hun ISIN. De lijn begint dan op 31 januari 2022 bij
  22,57 EUR, met +102,9%. De kaart zegt dat FIRDS bij beide ISIN's geen naam geeft.

Met de namen `ROYAL DUTCH SHELLA` en `ROYAL DUTCH SHELLB` klopt elke periode uit de spec: 10 jaar vanaf
27 december 2016 (26,04 EUR, +75,9%), 5 jaar vanaf 24 december 2021 (19,438 EUR, +135,6%) en Alles vanaf
20 juli 2005 (25,40 EUR, +80,3%). Die namen komen uit een eerdere opvraag op 26 december 2026 en zijn in de
proef nagebootst. Een gewone opvraag heeft ze nog niet bevestigd.

De regel hangt van die namen af: zij moeten even lang zijn en op precies één letter verschillen. Geeft FIRDS op
XAMS andere namen, dan blijft Shell afgekapt en is de hoofdbelofte van 07k niet waargemaakt.

## Gewenst gedrag

Met een volledig FIRDS-antwoord en na eenmaal **Opnieuw ophalen** op Verdienkracht toont Shell Amsterdam de
doorlopende lijn uit de spec, zonder nagebootste gegevens.

Mislukt een benodigde opvraag, dan blijft de proef open. Hetzelfde geldt als AIMM het verse FIRDS-antwoord
weigert, een van de drie regels op XAMS ontbreekt of de levering de 20-F over 2020 mist. Probeer het dan
later opnieuw zonder de koppeling te wijzigen.

Alleen als de namen in het geaccepteerde antwoord ontbreken of de soorten A en B niet onderscheiden,
is ander publiek bewijs nodig dat elke soort bij haar ISIN hoort. Gebruik een generieke oplossing zonder
regel of lijst voor Shell. Zolang dat bewijs ontbreekt, blijft de lijn afgekapt met de reden erbij.

## Acceptatie

De voorbeelden gelden bij de slotkoers van 24 december 2026 (45,81 EUR). Bij een latere slotkoers
schuiven het begin van de vaste perioden en de percentages mee.

1. Kies bij Shell Amsterdam **Opnieuw ophalen** op Verdienkracht en open daarna **Prijs**. Controleer de
   ophaalmeldingen. Ga alleen verder als de benodigde opvragen zijn gelukt, de levering de 20-F over 2020
   bevat en AIMM een vers FIRDS-antwoord
   heeft aanvaard met regels op XAMS voor `GB00BP6MXD84`, `GB00B03MLX29` en `GB00B03MM408`.
2. Controleer onder **Herkomst** van de koerslijn welke namen bij de twee oude ISIN's staan. Blijft de lijn
   afgekapt door ontbrekende of onduidelijke namen, dan noemt de kaart dat als reden. Het rapport blijft
   open zolang de lijn is afgekapt.
3. **10 jaar** begint op 27 december 2016 bij 26,04 EUR. De regel “Kortere reeks” is weg. **5 jaar** begint op
   24 december 2021. **Alles** begint op 20 juli 2005.
4. De tekst onder de grafiek is die uit [Weergave](../../../features/.archive/07k-koers-over-een-isin-wissel/spec.md#weergave)
   van de spec. Bij dezelfde laatste slotkoers blijven koers, winst per aandeel, koers / winst en hun veranderingen
   voor **3 jaar** en **1 jaar** gelijk aan die vóór het doortrekken van de lijn. De koers steeg in het voorbeeld
   met respectievelijk 53,6% en 47,7%. De grijze strook mag voor alle perioden van 4 naar 5 jaareinden gaan
   met dezelfde grenzen van 5,0 tot 14,6, zoals in het [bouwverslag](../../../features/.archive/07k-koers-over-een-isin-wissel/report.md#wat-bij-shell-verandert).

Slaagt de proef met de bestaande koppeling, dan is geen codewijziging nodig.

## Reparatie

**Geen codewijziging.** Met een vers, geaccepteerd FIRDS-antwoord loopt Shells lijn door met de bestaande koppeling.

**Oorzaak.** Het opgeslagen FIRDS-antwoord miste de namen en de index van ESMA was in de nacht van 26 op 27 december 2026
onvolledig. Zonder namen kan AIMM de soorten A en B niet aan hun ISIN koppelen.

**Invoer.** De gewone opvraag in de app op `main` op 27 december 2026, begonnen om 15:18 UTC en zonder fout afgerond. Deze stap
las het resultaat alleen en deed zelf geen nieuwe verversing.

- Levering 105 bevat de 20-F over 2020 (`0001306965-21-000025`), opgehaald om 15:19 UTC.
- Het FIRDS-antwoord van 15:22 UTC is aanvaard. Een losse vraag aan ESMA gaf dezelfde drie regels:

| ISIN op XAMS | Naam bij FIRDS | Eerste handelsdag | Laatste handelsdag |
|---|---|---|---|
| `GB00B03MLX29` | ROYAL DUTCH SHELLA | 20 juli 2005 | 28 januari 2022 |
| `GB00B03MM408` | ROYAL DUTCH SHELLB | 20 juli 2005 | 28 januari 2022 |
| `GB00BP6MXD84` | SHELL PLC | 31 januari 2022 | geen |

**Proef.** De testomgeving nam de levering over uit de gedeelde broncache. De prijs- en rentebestanden zijn ongewijzigd
gekopieerd van `main`. Daarna is **Prijs** op het scherm bekeken. De uitkomst is per periode gelijk aan die op `main`.

| Periode | Begin | Koers, zonder dividend |
|---|---|---|
| Alles | 20 juli 2005, 25,40 EUR | +80,3% |
| 10 jaar | 27 december 2016, 26,04 EUR | +75,9% |
| 5 jaar | 24 december 2021, 19,438 EUR | +135,6% |
| 3 jaar | 27 december 2023, 29,82 EUR | +53,6% |
| 1 jaar | 24 december 2025, 31,015 EUR | +47,7% |

- “Kortere reeks” staat bij geen enkele periode. De tekst onder de grafiek is die uit de spec, bij 10 jaar, 5 jaar en Alles.
- **Herkomst** noemt SHELLA en SHELLB bij hun ISIN, met het citaat over de omruil en beide verslagen.
- De grijze strook loopt van 5,0 tot 14,6 over vijf jaareinden.

**Oorspronkelijke fout en variant**, met dezelfde bestanden en alleen het FIRDS-antwoord aangepast, zonder iets te bewaren:

| FIRDS-antwoord | Lijn begint | Reden |
|---|---|---|
| Zoals opgehaald | 20 juli 2005 | loopt door |
| Zonder namen | 31 januari 2022, 22,57 EUR, +102,9% | bij beide ISIN's ontbreekt de naam |
| Zonder de regel van A op XAMS | 31 januari 2022 | handelsdagen ontbreken; als nieuw antwoord weigert AIMM het |

3 jaar en 1 jaar zijn in alle drie de gevallen volledig gelijk, met koers, winst per aandeel en koers / winst. Erwins
nulmeting op de vorige levering (104) gaf voor beide perioden dezelfde uitkomst.

**Andere routes.** Van de negen aandelen met een opgeslagen prijs op `main` heeft alleen Shell een ISIN-wissel.
Alle kaarten volgen hetzelfde begin uit de normalisatie.

**Grenzen.**

- De controle bij het ophalen weigert een antwoord waarin een eerdere beursregel ontbreekt, maar niet een antwoord waarin alleen
  de namen ontbreken. Dan wordt de lijn weer kort, met de reden op de kaart. Deze stap heeft zo'n antwoord niet
  waargenomen en paste daarom niets aan.
- De [roadmap](../../../../docs/roadmap.md) noemt de live bevestiging nog als open. Deze stap heeft die tekst niet gewijzigd.

<!-- promptmanager-loop-run-trace run=838 -->
### Runspoor AIMM #243

Dit runspoor vat het opgeslagen bewijs van AIMM #243 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #243
- Keten: `Bugfix`
- Branch: `delivery/run-838-shell-lange-lijn-wacht-op-firds` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `bbddc66edd77`, spec `2e24bd213759`

#### Release

- Automatisch geaccepteerd op 2026-12-27 16:31:45 na een positieve acceptatieproef (item #14391).
- Releasecommit: `ad95fa44b5ef`
- Mergecommit: `c3f705ca0f9a`
- Gedeployde commit: `c3f705ca0f9a`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `bbddc66edd77`, spec `2e24bd213759`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `bbddc66edd77`, spec `2e24bd213759`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `bbddc66edd77`, spec `2e24bd213759`
- Eerdere controlerondes: 0

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `bbddc66edd77`, spec `2e24bd213759`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #14386): controles green in 109 s, review in 46 s

#### Acceptatieproeven

- Versie `ad95fa44b5ef`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
