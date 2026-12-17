# Verdienkracht blokkeert SEC-jaarcijfers bij ontbrekend tweede ISIN

## Symptoom

Registreer JPMorgan Chase (JPM.US) en open Verdienkracht. AIMM meldt
‘Het ISIN ontbreekt of wijkt af bij EODHD.’ Bank of America (BAC.US)
geeft dezelfde melding.

## Oorzaak

Sinds 03a behandelt normalisatie een ontbrekend ISIN in Fundamentals als
tegenspraak met de registratie. Daardoor valt de CIK weg vóór de SEC-opvraag.
Op 17 december 2026 leverde EODHD voor beide primaire noteringen het ISIN
bij zoeken en een leeg General.ISIN bij Fundamentals.

| Notering en PrimaryTicker | ISIN bij zoeken | General.Code | General.CIK |
|---|---|---|---|
| JPM.US | US46625H1005 | JPM | 0000019617 |
| BAC.US | US0605051046 | BAC | 0000070858 |

## Gewenst gedrag

Een ontbrekend tweede ISIN verhindert het gebruik van de CIK niet wanneer
de levering de geregistreerde notering eenduidig bevestigt. Dit geldt ook
bij normalisatie van bewaarde leveringen. Bij twijfel of strijdige gegevens
blijven ondernemingen gescheiden en ziet de belegger waarom.

## Acceptatie

1. Kies voor JPM.US en BAC.US **Opnieuw ophalen**, ook als de eerdere fout
   al is opgeslagen. Zie je bij beschikbare SEC-jaarcijfers voor elke bank
   de eigen kostenratio en onderliggende bedragen?
2. Controleer met dezelfde levering een afwijkend ISIN, en daarna een ontbrekend
   ISIN zonder bevestigde notering. Blijven de cijfers van een andere onderneming
   buiten beeld en eerder betrouwbare cijfers behouden?

## Reparatie

Normalisatie eiste dat Fundamentals het geregistreerde ISIN herhaalde.
Met de JPM-velden uit dit rapport gaf dat vóór de wijziging de gemelde
fout en geen CIK. Bij ophalen en bij de overgang van bewaarde leveringen
krijgt normalisatie nu ook de noteringscode van de levering. Ontbreekt het
ISIN, dan moeten PrimaryTicker en Code overeenkomen met respectievelijk
de volledige notering en de ticker. Een afwijkend ISIN blijft blokkerend.
Ook bij een eerdere CIK-koppeling ziet de belegger de specifieke reden.

In een geïsoleerde PostgreSQL-proef stond voor beide banken de oude fout
opgeslagen. Bij verversen vroeg AIMM met de velden uit het rapport
respectievelijk CIK 19617 en 70858 op. Met gesimuleerde SEC-antwoorden
verschenen per bank de bijbehorende bedragen en kostenratio (44,21% en
61,65% in de proef). Bij een afwijkend of tegenstrijdig ISIN, ontbrekende
PrimaryTicker, andere beurs of afwijkende Code volgde geen nieuwe
SEC-opvraag en bleef de eerdere uitkomst gelijk. De overgang van bewaarde
BAC-bestanden koppelde de reeks aan CIK 70858 en nam de kosten over.
De vier bestaande Verdienkracht-tests slaagden. Live brongegevens en
browserweergave zijn niet getoetst.

<!-- promptmanager-loop-run-trace run=607 -->
### Runspoor AIMM #12

Dit runspoor vat het opgeslagen bewijs van AIMM #12 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #12
- Keten: `Bugfix`
- Branch: `delivery/run-607-ontbrekend-isin` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `01b3160478e1`, spec `73004ee63735`

#### Release

- Releasecommit: `c7d1bf68fb4f`
- Mergecommit: `6f8ed6ffa799`
- Gedeployde commit: `6f8ed6ffa799`
- Back-upverwijzing: `artifacts/backup-20261217T024809Z.dump`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `01b3160478e1`, spec `73004ee63735`
- Eerdere controlerondes: 0

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `01b3160478e1`, spec `73004ee63735`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #10278): controles green in 16 s, review in 30 s

#### Acceptatieproeven

- Versie `c7d1bf68fb4f`: AKKOORD

#### Eigenaarsbesluiten

- 2026-12-17 03:48:03: release geaccepteerd
