# Eerdere winst vóór belasting verdwijnt uit beeld

## Symptoom

Op 2ee4663e toont Verdienkracht bij deze banken en verzekeraars voor 2022
het bedrag uit het verslag over 2023 zonder de eerdere waarde. Bij ASR
verandert zelfs het teken. Reproductie op de gedeelde broncache via
Broncache.levering, normalisatie.normaliseer en analyse.analyseer.
Winst of resultaat vóór belasting, in miljoenen EUR.

| Aandeel en levering | 2021 | 2022 in verslag 2022 | 2022 in verslag 2023 |
|---|---:|---:|---:|
| ASRNL.AS register cea1cca4fbbf | 1.209 | 929 | −2.323 |
| NN.AS loop-65 nr. 11 | 4.010 | 1.660 | 1.747 |
| SAMPO.HE loop-65 nr. 12 | 3.171 | 1.863 | 2.744 |
| NDA-FI.HE loop-65 nr. 9 | 4.936 | 4.768 | 4.762 |

## Oorzaak

Sinds #357 kan de volgorde van deze verslagen worden vastgesteld.
Normalisatie bewaart beide waarden in de opgaven. Analyse toetst in
vergelijking.py de door het model aangemelde maatstaven, zoals rendement.
Bij alle vier ontbreekt minstens één rendement over 2021–2022 wegens een
onzekere balans. Ook een berekenbaar rendement bewijst op zichzelf niet
of de winst is herzien. Bij het jaarbedrag zelf toetst met_jaargrenzen
de kalender, maar ontbreekt de vergelijking van de gepubliceerde bedragen.
Rapportage toont wat Analyse bij het bedrag meegeeft.

## Gewenst gedrag

Bij banken en verzekeraars maakt Analyse een aantoonbare herziening van
het getoonde jaarresultaat vóór belasting in Verdienkracht herleidbaar.
Bij het bedrag zijn het boekjaar, de eerdere en geldende waarde, de eenheid
en de betrokken verslagen herkenbaar, ook als het rendement open is.
De geldende waarde en de selectie van Normalisatie blijven intact.
Vergelijk hetzelfde begrip over dezelfde periode in dezelfde valuta.
Gelijke kopieën tellen eenmaal. Een onbeslist conflict is geen herziening.

Onderscheid de eerdere opgave bij het bedrag van een waarschuwing over
het verloop. Volg voor die waarschuwing het kwaliteitskader onder
Vergelijking bij herzieningen, met de bestaande drempels en het eerdere
verloop. Een klein verschil blijft bij het bedrag na te gaan zonder het
als vertekening te presenteren.

## Acceptatie

Open de vier leveringen in de testomgeving en controleer bij 2022
de twee opgaven uit de tabel. Bij ASR en Sampo is het effect op het
verloop vanaf 2021 zichtbaar, bij NN en Nordea geeft de wijziging van
deze post geen waarschuwing over het verloop. Bij Sampo geven dubbele
pakketten geen dubbele melding. De gelijke opgaven over 2021 leveren
geen herziening op. Controleer ook dat een eerder bewaarde analyse het
herstel bij openen krijgt zonder nieuwe bronopvraag.

## Reparatie

**Oorzaak.** Normalisatie bewaarde alle opgaven al, maar Analyse vergeleek alleen maatstaven
zoals rendement en nooit het jaarbedrag zelf.

**Herstel.** `vergelijking.py` in Analyse beslist nu over beide vragen:

- `eerdere_opgaven` zet bij het geldende bedrag wat oudere verslagen over dezelfde periode in
  dezelfde valuta meldden. De zin noemt boekjaar, beide waarden, eenheid en verslagen. Hij staat
  in het nieuwe veld `eerder` van het cijfer en is geen voorbehoud. Gelijke kopieën vallen samen.
  Is het geldende bedrag open, dan volgt geen zin.
- `herzien_verloop` toetst het verloop van het bedrag met de bestaande functie `breuken` en
  dezelfde drempels. De waarschuwing loopt via de bestaande `jaargrenzen`, ook bij een open
  rendement.

Normalisatie is ongewijzigd. Analyseversie 64 laat een bewaarde analyse bij openen opnieuw
rekenen uit de opgeslagen jaarcijfers.

**Bereik.** Banken en verzekeraars, IFRS en US GAAP: de tabel onder de rendementskaart, de
waarschuwing bij die kaart, het cijferpakket en de cijferlijst van het gesprek.

**Bewijs.** In de testomgeving, op de leveringen uit het rapport, vooraf teruggezet naar
analyseversie 63 zonder de nieuwe velden. Bedragen over 2022 in miljoenen EUR:

| Aandeel | Eerder → nu bij het bedrag | Waarschuwing 2021–2022 |
|---|---|---|
| ASR | 929 → −2.323 | ja, eerder verloop 1.209 → 929 |
| Sampo | 1.863 → 2.744, eenmaal gemeld | ja, eerder verloop 3.171 → 1.863 |
| NN | 1.660 → 1.747 | nee |
| Nordea | 4.768 → 4.762 | nee |

- Na openen stond bij alle vier versie 64 in de database. 2021 kreeg geen melding.
- De pagina loopt op 1280 en 360 pixels niet buiten beeld. Het cijferpakket is bij ASR gelezen.
  De cijferlijst van het gesprek is alleen in de code en met de typecontrole nagegaan.
- Oude en nieuwe Analyse op dezelfde 13 genormaliseerde reeksen van banken en verzekeraars
  verschillen alleen in `eerder`, de grens bij dit bedrag en de analyseversie.
- `scripts/check.sh` (549 tests en typecontrole) en `scripts/architectuur.sh` zijn groen. Eén nieuwe
  test dekt tekenwissel, klein verschil, dubbel pakket en onbeslist conflict bij een open rendement.

**Ook zichtbaar geworden.** ASR 2024 (1.608 → 1.625), Santander 2023 en 2024, Bank of America
2016, 2023 en 2024, en Progressive 2022 en 2023. Santander en Bank of America krijgen ook een
waarschuwing over 2022–2023.

**Open gelaten.**

- Bij Progressive is het verschil (922,1 → 922) waarschijnlijk afronding. De opgaven bewijzen
  dat niet, daarom zegt de zin "eerder gemeld" en niet "herzien".
- De openingsvraag noemt alleen maatstaven van het nieuwste jaar en niet dit bedrag. Zij is
  ongewijzigd, net als de toetscijfers bij een besluit.
- De regel over ASR, NN, Sampo en Nordea in `docs/roadmap.md` beschrijft nog de oude stand.
- De testomgeving logde eenmaal `SAMPO.HE: prijs aanvullen mislukt` (TypeError) bij het aanvullen van
  koersbronnen. Die route leest de nieuwe velden niet. De oorzaak is niet onderzocht.

<!-- promptmanager-loop-run-trace run=954 -->
### Runspoor AIMM #359

Dit runspoor vat het opgeslagen bewijs van AIMM #359 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #359
- Keten: `Bugfix`
- Branch: `delivery/run-954-herziening-voor-belasting` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `4470bb15ff0d`, spec `be73f1aeef0d`

#### Release

- Automatisch geaccepteerd op 2027-01-01 15:40:02 na een positieve acceptatieproef (item #16655).
- Releasecommit: `7030640ca2a1`
- Mergecommit: `7fe6b7c455a2`
- Gedeployde commit: `7fe6b7c455a2`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `4470bb15ff0d`, spec `be73f1aeef0d`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `4470bb15ff0d`, spec `be73f1aeef0d`
- Opdracht `sh scripts/opslagcontrole.sh --bij-wijziging`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `4470bb15ff0d`, spec `be73f1aeef0d`
- Eerdere controlerondes: 0

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `4470bb15ff0d`, spec `be73f1aeef0d`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #16650): controles green in 163 s, review in 86 s

#### Acceptatieproeven

- Versie `7030640ca2a1`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
