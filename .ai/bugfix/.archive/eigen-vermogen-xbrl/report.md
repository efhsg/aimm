# Verdienkracht mist aantoonbaar totaal eigen vermogen

## Symptoom

Na verversen ontbreekt het rendement vóór belasting bij BAC.US en JPM.US.
In de SEC-publicaties voor 2025 sluit StockholdersEquity op beide balansdatums
exact aan op Assets min Liabilities. De normalisatie herkent alleen het expliciete
groepstotaal inclusief minderheidsbelangen.

## Gewenst gedrag

Behoud het rechtstreeks gerapporteerde groepstotaal als eerste keuze. Ontbreekt
dat, gebruik dan het gerapporteerde eigen vermogen van de aandeelhouders wanneer
de geconsolideerde balans bevestigt dat dit het hele eigen vermogen is.
Gebruik dezelfde XBRL-publicatie, balansdatum en valuta. Houd de gebruikte
bronposten herleidbaar. Bij ontbrekend of tegenstrijdig bewijs blijft de stand open.

Los dit één keer op in de bestaande gedeelde balansnormalisatie voor US GAAP
en IFRS. Laat de keuze van publicatie en openingsstand intact. Geen extra
bron, bedrijfsuitzondering of wijziging buiten normalisatie.

## Acceptatie

Controleer 2025 in miljoenen USD. Bank of America rapporteert 37.695
vóór belasting op gemiddeld 298.603 eigen vermogen (293.963 en 303.243),
dus 12,62%. JPMorgan rapporteert 72.595 op 353.598 (344.758 en 362.438),
dus 20,53%. Een afwijkend balanstotaal mag geen rendement opleveren via dit alternatief.

De herziene opening van ABN AMRO in 2023 blijft 22.650 miljoen euro
(15,14%). Bij Ahold blijft de marge intact en blijft het kapitaalrendement
open zolang schuld inclusief leases of kas en beleggingen onzeker zijn.

## Reparatie

De gedeelde balansnormalisatie las alleen het expliciete groepstotaal.
Daardoor ontbraken bij beide banken de begin- en eindstand, terwijl het
resultaat vóór belasting wel beschikbaar was.

In `backend/aimm/normalisatie/xbrl.py` blijft het groepstotaal leidend.
Alleen als die post ontbreekt, gebruikt de normalisatie voor US GAAP en IFRS
het gerapporteerde aandeelhoudersvermogen dat exact gelijk is aan activa
min verplichtingen uit dezelfde publicatie, balansdatum en valuta.
De drie bedragen blijven als bronposten bewaard. Een gerapporteerd
minderheidsbelang moet eenduidig nul zijn en wordt dan ook vastgelegd.
De keuze van publicatie en openingsstand is ongewijzigd.

Met de relevante SEC-XBRL-posten uit de 10-K over 2025 heb ik de ontbrekende
standen gereproduceerd en daarna normalisatie en analyse opnieuw uitgevoerd.
Bedragen in miljoenen USD.

| Bank en SEC-publicatie | Vóór belasting | Begin | Eind | Gemiddeld | Rendement |
|---|---:|---:|---:|---:|---:|
| BAC.US · 0000070858-26-000157 | 37.695 | 293.963 | 303.243 | 298.603 | 12,62% |
| JPM.US · 0001628280-26-008131 | 72.595 | 344.758 | 362.438 | 353.598 | 20,53% |

Met één dollar extra activa op de einddatum bleef bij beide banken alleen
de beginstand bruikbaar en bleef het rendement open.

Een lokale IFRS-proef bevestigde de voorrang van het groepstotaal, de
sluitende balans en het afwijzen van tegenstrijdige bedragen. Met nagebouwde
ESEF-gegevens koos de analyseketen de herziene opening van 22.650 miljoen EUR
voor 2023. Bij ontbrekende schuld en kas bleef de operationele marge
beschikbaar en het kapitaalrendement open. De volledige publicaties van
ABN AMRO en Ahold kon ik niet narekenen doordat web-fetch de JSON-bestanden
afkapte.

### Controle van het passivatotaal

De vergelijking met activa min verplichtingen liet een afzonderlijk
gerapporteerd passivatotaal buiten beschouwing. Bij activa 100, verplichtingen
80, aandeelhoudersvermogen 20 en passiva 101 gaf de proef met een resultaat
vóór belasting van 4 daardoor voor beide taxonomieën 20% rendement.

De gedeelde normalisatie controleert nu bij het alternatief ook
`us-gaap:LiabilitiesAndStockholdersEquity` of `ifrs-full:EquityAndLiabilities`
als die post aanwezig is. Het bedrag moet eenduidig en gelijk aan de activa
zijn en wordt dan als bronpost bewaard.

In dezelfde proef bleven de betrokken stand en het rendement nu open bij
101, bij twee verschillende totalen en bij een ongeldige waarde. Dit gold
voor begin- en eindstand bij US GAAP en IFRS. Met passiva 100 of zonder
afzonderlijk passivatotaal bleef het rendement 20%. Een rechtstreeks
gerapporteerd groepstotaal behield voorrang.

In de hierboven genoemde SEC-publicaties heb ik de passivatotalen met de
activa vergeleken. Beide zijden waren op 31 december 2024 en 2025 gelijk
voor BAC.US (3.261.299 en 3.411.738 miljoen USD) en JPM.US (4.002.814 en
4.424.900 miljoen USD).

<!-- promptmanager-loop-run-trace run=621 -->
### Runspoor AIMM #26

Dit runspoor vat het opgeslagen bewijs van AIMM #26 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #26
- Keten: `Bugfix`
- Branch: `delivery/run-621-eigen-vermogen-xbrl` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `115affbb59ac`, spec `238c96a7316f`

#### Release

- Releasecommit: `f1908276cce5`
- Mergecommit: `cc7ba5fe716f`
- Gedeployde commit: `cc7ba5fe716f`
- Back-upverwijzing: `artifacts/backup-20261217T164609Z.dump`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `115affbb59ac`, spec `238c96a7316f`
- Eerdere controlerondes: 1

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `a7b567c0f903`, spec `238c96a7316f`, bevindingen: 1
  - hoog: Het alternatief negeert een tegenstrijdig gerapporteerd passivatotaal (us-gaap:LiabilitiesAndStockholdersEquity of ifrs-full:EquityAndLiabilities), waardoor een proef met activa 100, verplichtingen 80, aandeelhoudersvermogen 20 en passivatotaal 101 toch 20% rendement opleverde en de belegger ondank…
  - Tegelijk met de controles (item #10449): controles green in 20 s, review in 43 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `115affbb59ac`, spec `238c96a7316f`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #10456): controles green in 13 s, review in 26 s

#### Acceptatieproeven

- Versie `f1908276cce5`: AKKOORD

#### Eigenaarsbesluiten

- 2026-12-17 17:46:04: release geaccepteerd
