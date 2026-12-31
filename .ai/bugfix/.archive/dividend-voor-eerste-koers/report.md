# Een vervallen dividend vóór de eerste koers blokkeert Prijs

## Symptoom

Op `daa05eba` blijft de verandering met dividend voor SLIGR.AS in alle vijf
perioden open. De koers van 30 december 2026 staat op € 9,44. Normalisatie
weigert de verversing wegens een ontbrekende betaling op 28 april 1994.

## Oorzaak

EODHD levert 41 in plaats van 45 betalingen. De vier verdwenen ex-datums
liggen vóór de eerste geleverde slotkoers van 19 juli 1994. De controle in
`normalisatie/prijs.py` vraagt ook voor die betalingen bewijs uit de koers.
Dat ontbreekt per definitie. De oude levering blijft staan en loopt achter
op de koers. De vergelijkbare grafiek begint door een onderbreking pas op
24 juli 2018.

Voor de proef volstaan de EODHD-bestanden tot 30 december 2026. Vul voor de
vorige levering de vier oude regels aan in EUR per aandeel.

| Ex-datum | value | unadjustedValue |
|---|---:|---:|
| 1990-05-23 | 0.00907 | 0.03628 |
| 1992-05-01 | 0.01195 | 0.0478 |
| 1993-05-03 | 0.01992 | 0.07968 |
| 1994-04-28 | 0.02479 | 0.09916 |

## Gewenst gedrag

Bij elke notering laat Normalisatie verdwenen betalingen van vóór de eerste
geleverde slotkoers buiten de controle op verlies van dividend. Behoud de
bestaande bescherming binnen de koershistorie en bij ontbrekende koersen.

## Acceptatie

Speel de verversing van SLIGR.AS in de testomgeving na. Prijs toont zonder
dividendfout over één jaar € 0,40 dividend en −2,57% inclusief dividend,
en vanaf 24 juli 2018 € 4,85 en −60,63%. Laat in dezelfde nieuwe levering
ook de betaling van 25 september 2026 weg. Dan blijft de oude reeks beschermd.

## Reparatie

**Oorzaak.** `_onbevestigd_weg` in `normalisatie/prijs.py` eiste voor elke verdwenen betaling bewijs uit de
koers, ook voor ex-datums waarvoor EODHD geen koers levert.

**Herstel.** Dezelfde functie laat verdwenen ex-datums van vóór de eerste geleverde slotkoers nu eerst weg.
Voor de overige geldt de bestaande toets ongewijzigd. Zonder koersbestand valt er niets weg en blijft elk
verlies geweigerd. De grens is de eerste slotkoers uit het bestand, niet het latere begin van de vergelijkbare
grafiek: een verlies tussen beide blijft dus beschermd.

**Bereik.** De regel geldt voor elke notering. Prijs openen en Mijn aandelen bijwerken gebruiken dezelfde
ophaalfunctie en controle. Kaart, tabel, cijferlijst, gekopieerd pakket en openingsvraag lezen de uitkomst
die daaruit volgt; daar is niets gewijzigd.

**Bewijs.** Invoer: de op `main` bewaarde EODHD-koers en splitsingen en FIRDS-bestanden van SLIGR.AS, en een op
31 december 2026 opgehaalde dividendlevering, koers en dividend begrensd tot en met 30 december 2026. De nieuwe
levering telt 41 betalingen. De vorige is dezelfde reeks met de vier regels uit de tabel, samen 45. De
verversing liep via `open_prijs` in de eigen testomgeving, met deze bestanden als bronantwoord.

| Code | Nieuwe levering | Uitkomst |
|---|---|---|
| Vóór herstel | 41 betalingen | Geweigerd op 1994-04-28, dividend open in alle vijf perioden |
| Na herstel | 41 betalingen | Bewaard zonder fout, dividend in alle vijf perioden |
| Na herstel | Ook zonder 2026-09-25 | Geweigerd op 2026-09-25, vorige 45 betalingen bewaard |

Na herstel is het dividend over één jaar € 0,40 en de verandering daarmee −2,57%. Vanaf 24 juli 2018 is dat
€ 4,85 en −60,63%. De verandering zonder dividend is in alle drie de gevallen gelijk.

Regressie: twee gevallen toegevoegd aan
`test_alleen_de_koers_bewijst_dat_een_verdwenen_dividend_een_correctie_is`: alleen verlies vóór de eerste koers,
en dat samen met verlies erna. De backendtests (527), de typecontrole en de architectuurcontrole slagen.
De opslagcontrole sloeg zichzelf over, omdat de verwerking van jaarleveringen niet is geraakt.

**Grenzen en open punten.**

- De proef liep zonder jaarcijfers van Sligro en het scherm is niet in een browser bekeken. De bedragen
  komen uit de opgeslagen gegevens en de kaartuitkomst van de API.
- Na een terechte weigering is de bewaarde reeks ouder dan de koers. De verandering met dividend blijft dan open
  tot een bruikbare levering volgt. Dat is de bestaande bescherming.
- Een verdwenen betaling op de dag van de eerste slotkoers zelf blijft beschermd, zoals het rapport vraagt.

### Herstel van R1-F1: een oude betaling eiste een vervanging op

**Oorzaak.** De uitsluiting stond in `_onbevestigd_weg`, na het koppelen van verdwenen aan nieuwe ex-datums.
Een betaling van vóór de eerste koers kon daardoor nog de vervanger van een latere betaling opeisen.
Die latere betaling leek dan verloren en de levering werd geweigerd.

**Herstel.** `_weggevallen` slaat betalingen van vóór de eerste slotkoers nu over vóór het koppelen, met de
bestaande `koersbegin`. De uitsluiting in `_onbevestigd_weg` is vervallen. De regel staat zo op één plek.
De eerste koersdag zelf blijft in de toets. Bereik en grenzen hierboven gelden ongewijzigd.

**Afgewogen (stuurbericht #253).** De Loopmonitor stelde voor de ondergrens op beide leveringen toe te passen.
Dat verhelpt R1-F1 ook, maar weigert een betaling die van de eerste koersdag naar een dag ervoor schuift. De
versie vóór deze wijziging aanvaardt die. Een ex-datum die al in de vorige levering stond, geldt ook in de
gekozen vorm niet als nieuwe vervanger.

**Bewijs.** Nagebootste koers vanaf 5 januari 2026, waarin € 2 dividend op 12 januari is verwerkt.

| Vorige reeks | Nieuwe levering | Vóór | Nu | Voorstel #253 |
|---|---|---|---|---|
| € 0,50 op 2 januari, € 2 op 5 januari (R1-F1) | € 2 op 12 januari | Geweigerd | Aanvaard | Aanvaard |
| € 0,50 op 5 januari, € 2 op 12 januari | € 0,50 op 2 januari, € 2 op 12 januari | Aanvaard | Aanvaard | Geweigerd |
| € 2 op 12 januari | € 2 op 2 januari | Geweigerd | Geweigerd | Geweigerd |
| € 2 op 2 en 12 januari | € 2 op 2 januari | Geweigerd | Geweigerd | Geweigerd |

De Sligro-proef is met dezelfde invoer en route herhaald: 41 betalingen bewaard zonder fout, € 0,40 en −2,57%
over één jaar, € 4,85 en −60,63% vanaf 24 juli 2018. Zonder 25 september 2026 is de levering geweigerd en
blijven de 45 oude betalingen staan.

In de regressietest vervangt het geval van R1-F1 het eerdere geval met alleen verlies vóór de eerste koers. Het
geval met ook verlies erna blijft. De backendtests (527) en de architectuurcontrole slagen. Daarna is alleen
nog de toelichting bij `_weggevallen` herschreven. De frontend is niet gewijzigd en niet opnieuw gecontroleerd.

<!-- promptmanager-loop-run-trace run=937 -->
### Runspoor AIMM #342

Dit runspoor vat het opgeslagen bewijs van AIMM #342 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #342
- Keten: `Bugfix`
- Branch: `delivery/run-937-dividend-voor-eerste-koers` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `1d8092e0ab01`, spec `2a08f9d02bf5`

#### Release

- Automatisch geaccepteerd op 2026-12-31 02:32:54 na een positieve acceptatieproef (item #16313).
- Releasecommit: `437fc83b2d25`
- Mergecommit: `9bbe766b16a8`
- Gedeployde commit: `9bbe766b16a8`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `1d8092e0ab01`, spec `2a08f9d02bf5`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `1d8092e0ab01`, spec `2a08f9d02bf5`
- Opdracht `sh scripts/opslagcontrole.sh --bij-wijziging`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `1d8092e0ab01`, spec `2a08f9d02bf5`
- Eerdere controlerondes: 1

#### Hoofdbranch

- Hoofdbranch `b2cc5c8c88fc` samengevoegd vóór de review: merge `437fc83b2d25`
- Controles op het samengevoegde resultaat (item #16308): uitkomst green

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `946b38ad6d8f`, spec `2a08f9d02bf5`, bevindingen: 1
  - hoog: De uitsluiting gebeurt pas nadat \_weggevallen een vervangende ex-datum heeft toegewezen, waardoor bij een eerste koers op 5 januari 2026 een verdwenen betaling van € 0,50 op 2 januari de vervanging van € 2 op 5 januari door € 2 op 12 januari opeist en de verversing aantoonbaar wordt geweigerd terwi…
  - Tegelijk met de controles (item #16300): controles green in 33 s, review in 72 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `1d8092e0ab01`, spec `2a08f9d02bf5`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #16308): controles green in 29 s, review in 19 s

#### Acceptatieproeven

- Versie `437fc83b2d25`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
