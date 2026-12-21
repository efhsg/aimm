# Bouwverslag · 06a Kas na leases en rente als hoofdmaat

Startcommit `2033acd` (spec SHA-256 `52fcd2ba…`). Werkmap `delivery/run-674-06a-kas-na-leases`.
Dit verslag beschrijft alleen wat deze bouwstap deed en mat.

## Uitkomst

Gerekend op `loop-65` via `AIMM_REKENUITVOER=1 sh scripts/vergelijk.sh 2033acd` (20 leveringen, 0 bronverzoeken). Bedragen in miljoenen.

| Acceptatiepunt | Uitkomst van de bouw |
|---|---|
| 1 · Ahold 5 jaar | **92,9%** (9.940 tegenover 10.694), minder kas dan winst, 598 niet in te delen. 2025: **2.378**, +208 (+10%) ten opzichte van 2024, meer kas dan winst (groepswinst 2.264). Waterval 6.989 · −2.564 · 4.425 · −1.944 · −103 · 2.378. Som 31.257 − 12.158 − 8.826 − 333 = 9.940. In de legenda staat het saldo van rente en dividend met teken als −333 (zie Derde herstel). |
| 2 · Ahold 10 jaar | **98,7%** (11.931 tegenover 12.091) over 2020–2025. Open: 700 aan ontvangsten is niet in te delen. |
| 3 · Shell | **126,6%** (2021–2025), **158,5%** (2019–2025), 2025 **21.768**, telkens vóór leasebetalingen. In de waterval staat bij Leases een leeg vak **Ontbreekt** zonder hoogte, geen nul. In de periodebalk staat "Leasebetalingen ontbreekt, niet afgetrokken", zonder bedrag of percentage. Niet in te delen: 16.458 en 22.618, per jaar herleidbaar tot `shel:OtherInflowsOfCashClassifiedAsInvestingActivities`. Conclusie overal open. In 2020 alleen "vóór leasebetalingen". |
| 4 · Nike 5 jaar | **92,3%**, vóór aflossing van financiële leases, minder kas dan winst, 60 niet in te delen. In de waterval staat bij Rente en dividend het vak **Al verwerkt**, met de zin "betaalde rente, ontvangen rente en ontvangen dividend al in de operationele kasstroom". In de periodelegenda staat "Saldo van rente en dividend al verwerkt in de operationele kasstroom". Eindstand **2.184**. |
| 5 · Herkomst Ahold 2025 | Ontvangen rente 130 → `ifrs-full:InterestReceivedClassifiedAsInvestingActivities`. Dividend 28 → `ifrs-full:DividendsReceivedClassifiedAsInvestingActivities`. Beide met tabelregel en iXBRL-link. |
| 6 · Bank, verzekeraar, breedte | Bij banken en verzekeraars verandert alleen `analyseversie` (16 → 17). Ahold en Shell zijn op 1280 en 375 pixels zonder overlap leesbaar (zie Reproductie). |

**Bestaande bedragen.** In `jaarcijfers` verandert van de bestaande velden alleen de betaalde rente van Shell. Die is in 2019–2025 nu bekend; voorheen gold "Leningrente niet afzonderlijk van de leasebetaling bevestigd". Verder komen alleen velden bij. De ASML-investeringen blijven open, ook nu `DividendsReceivedFromAssociatesClassifiedAsInvestingActivities` als ontvangst is ingedeeld.

**Afwijking van de eerdere bronproef** (gemeld door de monitor; de geldende spec is aangepast). Bij Nike is over tien jaar **267** niet in te delen, niet 262. Nike verplaatste 5 uit boekjaar 2019 in latere 10-K's van verkoop van bedrijfsmiddelen naar *Other investing activities*. AIMM volgt het nieuwste verslag (`0000320187-21-000028`). De bovengrens blijft 97,2% en de conclusie gelijk.

**TotalEnergies (open vraag uit de spec).** Er is geen ontvangen rente of dividend als standaardpost en de investeringskasstroom is uitgesplitst. Volgens IAS 7.31 staat er dus geen ontvangst buiten de operationele kasstroom. De periode blijft open, omdat leasebetalingen en betaalde rente ontbreken (112,1% en 127,3%).

## Herstel na de eerste versie

- **R1-F1 · Geen oordeel bij onbekende ontvangsten.** `oordeel` (`analyse/kasstroom.py`) gaf "meer kas dan winst" zodra geen betaling ontbrak, ook als niet vaststond wat er aan ontvangsten buiten de som kon staan. Nu volgt bij elke onzekerheid over ontvangsten een open conclusie, per jaar en per periode, ongeacht de richting. Tegel, kop en jaarstaven tonen die onzekerheid nu ook als voorbehoud (`kasmaat.ts`, `winstkwaliteit.tsx`).
- **R1-F2 · Geen bedrag uit één van meerdere actuele opgaven.** `kasopgave` (`normalisatie/ondernemingen/kasstroom.py`) nam ontvangen rente, ontvangen dividend en niet in te delen ontvangsten ongetoetst over uit de eerste actuele opgave. De volgorde van die opgaven staat niet vast. Nu blijft zo'n bedrag open met de reden, tenzij elke actuele opgave hetzelfde bedrag en dezelfde verwerking vaststelt. De eigen proef (100 kas tegenover 110 winst, overige ontvangsten 0 of 20) geeft in beide volgorden een open bedrag en geen "minder kas dan winst".
- **Weergave (verzoek van de monitor).**
  - In de waterval wijken bedragen boven de staven uit voor de winststreep. De kop groeit mee, zodat een uitgeweken bedrag binnen de grafiek blijft.
  - Het vak voor een post in de operationele kasstroom heet nu **Al verwerkt**.
  - De namen onder de waterval staan in de gewone tekstloop, zodat lange namen niet over de regel "Groepswinst" vallen.
  - De reeks niet in te delen ontvangsten per jaar onder de jaarstaven is vervallen; die bedragen staan onder Bekijk bedragen.
  - In de periodelegenda staat het percentage direct achter het bedrag.
  - De periodeconclusie staat alleen nog in de kop van de kaart.
- **Bewijs.** `pytest` slaagt (63 geslaagd, 2 overgeslagen zonder database), met twee nieuwe regressiegevallen. `AIMM_REKENUITVOER=1 sh scripts/vergelijk.sh 1c41db9` geeft **alles gelijk** voor alle 20 leveringen, met 0 bronverzoeken. De uitkomsten op echte publicaties veranderen dus niet; ook Shell met twee versies per jaarverslag blijft gelijk. Ook de frontend-typecontrole is groen. De schermproef is herhaald op 1280 en 375 pixels: Nike 2026 is leesbaar boven de winststreep, bij Ahold vallen de namen niet meer over de groepswinstregel, en er zijn geen overloopmeldingen.

## Tweede herstel

**Gedeelde oorzaak (R1-F5, R2-F2).** De periodesom telde een ontbrekende of al verwerkte post als nul. De rapportage leidde de betekenis daarna opnieuw af uit dat bedrag, en dat lukt niet. Nu beslist de analyse eenmaal per jaar wat elke post is: `kasmaat.posten` geeft voor leases en voor het saldo van rente en dividend `bekend`, `ontbreekt` of `verwerkt`. Een al verwerkte post (bij Nike met bedrag 0) blijft `verwerkt`. Over de periode geeft `posten_jaren` per stand de jaren. De status is `deels` als niet elk jaar dezelfde stand heeft. Een post krijgt alleen een totaal en een aandeel in de balk als hij in minstens één jaar bekend is, en het totaal telt alleen die jaren. Waterval, periodelegenda en de tekst zonder balk lezen allemaal dezelfde status (`poststand` in `kasmaat.ts`). Daardoor verschijnt een ontbrekende post nergens als nul. Een werkelijk nulsaldo toont "0" en is te onderscheiden van "al verwerkt". Bij gedeeltelijke dekking staan de jaren erbij, bijvoorbeeld "100 · 0%, ontbreekt in 2022–2025".

- **R2-F1 · Bedragen numeriek vergelijken.** De controle op gelijke actuele opgaven vergelijkt ontvangen rente, ontvangen dividend en niet in te delen ontvangsten nu als `Decimal`. De verwerkingsstatus vergelijkt ze apart. Dezelfde ontvangen rente als 20 en als 20.0 geeft 120 kas en "minder kas dan winst" tegenover 130 winst. Werkelijk verschillende opgaven (0 en 20) houden het bedrag en het oordeel open, in beide volgorden.
- **R2-F3 · Jaarstaven.** Tooltip en schermlezertekst tonen elk voorbehoud één keer en daarna alleen een conclusie die standhoudt. Bij Shell staat "vóór leasebetalingen" nu nog één keer per jaar.
- **Bewijs.**
  - `pytest`: 64 geslaagd, 2 overgeslagen zonder database. `test_een_post_houdt_over_de_periode_zijn_betekenis` dekt 200 operationele kas en 240 investeringen zonder betaalgegevens, en een jaar "al verwerkt" naast een werkelijk nulsaldo met leases die één jaar ontbreken. De precisieproef staat in de bestaande volgordetest.
  - `AIMM_REKENUITVOER=1 sh scripts/vergelijk.sh ee53912` (20 leveringen, 0 bronverzoeken): alle bedragen, percentages en oordelen blijven gelijk. Er verandert alleen dit:
    - `posten` en `posten_jaren` komen erbij;
    - periodetotaal en balkaandeel "0" van leases vervallen bij Shell, TotalEnergies, Apple en Nike, en die van het rentesaldo bij Apple en Nike.
  - Typecontrole van de frontend en `sh scripts/architectuur.sh`: geen fouten of schendingen.
  - Schermproef met `page.route`: Ahold, Shell en Nike op 5 en 10 jaar, de bank, en twee controles op Nike-basis. Op 1280 en 375 pixels zonder overloop.
    - Controle 1: in 2026 een rentesaldo van 0 en leases van 100, eerdere jaren verwerkt of ontbrekend. Waterval "0"; legenda "Saldo van rente en dividend 0 · 0%, al verwerkt in de operationele kasstroom in 2022–2025".
    - Controle 2: elk jaar 100 operationele kas en 120 investeringen, zonder betaalgegevens. De tekst zonder balk luidt "aflossing van financiële leases ontbreekt, niet afgetrokken; saldo van rente en dividend ontbreekt", zonder nul.

## Derde herstel

**R3-F1 · Teken van het saldo in de periodeweergave.** De legenda en de tekst zonder balk toonden een negatief saldo van rente en dividend zonder teken, zoals een uitgave. Een nettosaldo heeft echter een richting. Nu staat het saldo met zijn teken: −333 bij Ahold, +10 als optelling en 0 bij een werkelijk nulsaldo. Investeringen en leases blijven uitgaven zonder teken. De balkverdeling en de berekeningen zijn ongewijzigd; alleen de tekst in `winstkwaliteit.tsx` veranderde. Acceptatiepunt 1 noemt in de som "333"; het scherm toont nu "−333".

**Bewijs.** De bronbedragen zijn niet opnieuw gemeten; de meting van de monitor geldt. In één schermproef (`page.route`, 1280 en 375 pixels, geen overloop) staan vier controles op Nike-basis:
- **Negatief saldo.** 200 operationele kasstroom, 240 investeringen, 0 leases en een saldo van −10. Zonder balk: "−50 kas na leases en rente … na 240 bruto investeringen, aflossing van financiële leases 0; saldo van rente en dividend −10, uit 200 operationele kasstroom".
- **Positief saldo.** Legenda: "Saldo van rente en dividend +10 · opgeteld bij de operationele kasstroom", met "750 + saldo van rente en dividend 10 = 100%".
- **Ontbrekend.** "aflossing van financiële leases ontbreekt, niet afgetrokken; saldo van rente en dividend ontbreekt".
- **Nul naast al verwerkt.** "0 · 0%, al verwerkt in de operationele kasstroom in 2022–2025". Bij Nike zelf: "al verwerkt in de operationele kasstroom".

`sh scripts/check.sh`: exit 0 (66 tests geslaagd, typen gegenereerd).

## Vierde herstel

**R4-F1 · Jaarcijfers konden niet worden opgeslagen.** Na het ophalen bewaarde de app de reeks niet. De gebruiker zag "Interne fout bij het ophalen of verwerken van de jaarcijfers". De oorzaak zat in deze wijziging, niet in het ophalen. In `kasposten.py` (`_niet_in_te_delen`) ging het XBRL-rekengewicht als `Decimal` de herkomst in, als teken van een niet in te delen ontvangst. JSON kent geen `Decimal`, dus Opslag kon de reeks niet bewaren. Dat raakte 6 van de 20 leveringen in `loop-65`: Shell, Ahold, Apple, Alphabet, Nike en Genuine Parts. Nu gaat het gewicht als `int` (±1) de herkomst in. Bedragen, tekens en bronverwijzingen blijven gelijk.

**Waarom het onopgemerkt bleef.** `scripts/vergelijk.py` maakte met `default=str` van elke `Decimal` stil tekst. Nu doet de vergelijking per levering `json.dumps` zonder default over de reeks en de analyse, net zoals Opslag ze bewaart. Een ongeldige waarde wordt daardoor een verwerkingsfout en de uitkomst "ongeldig".

**Bewijs.**
- **Vergelijking tegen de vorige versie** (`vergelijk.sh 816c4b2`): de referentie faalt op precies die 6 leveringen met `TypeError('Object of type Decimal is not JSON serializable')`, uitkomst "ongeldig door verwerkingsfouten". Deze versie verwerkt alle 20 leveringen, zonder bronverzoeken.
- **Vergelijking tegen de start** (`vergelijk.sh 2033acd`): alle 20 leveringen verwerkt, 0 bronverzoeken.
- **Opslaan in de testomgeving.** Opnieuw ophalen was niet nodig; de leveringen 1–3 en 6 waren al opgehaald. Zonder default slagen `normaliseer` en `json.dumps` voor Nike (levering 1), Ahold (3) en Shell (6). `werk_bij` bewaart daarna de reeksen van Nike (19 jaren), Ahold (6) en Shell (7) en kiest de actuele levering.
- **Echte route, zonder `page.route`.** De browser riep alleen `POST /api/v1/aandelen/<id>/verdienkracht` aan. Over vijf jaar:
  - Ahold toont **92,9%**, minder kas dan winst, met een som 9.940 · 12.158 · 8.826 · −333 bij 31.257.
  - Shell toont **126,6%**, vóór leasebetalingen; de conclusie is open.
  - Nike toont **92,3%**, vóór aflossing van financiële leases, en minder kas dan winst.
- **Herkomst in die route.**
  - Ahold 2025: ontvangen rente 130 → `ifrs-full:InterestReceivedClassifiedAsInvestingActivities`; dividend 28 → `ifrs-full:DividendsReceivedClassifiedAsInvestingActivities`; niet in te delen 138 → `aholddelhaize:LeasePaymentsReceivedOnLeaseReceivables`, met anker en rekenrelatie (+1).
  - Shell 2025: niet in te delen 2.625 → `shel:OtherInflowsOfCashClassifiedAsInvestingActivities` (+1).
  - Nike 2026: rente en dividend 0, al in de operationele kasstroom (ASC 230).
- `sh scripts/check.sh`: exit 0, 66 tests geslaagd.

**Onbewezen.**
- Het downloaden zelf is niet opnieuw uitgevoerd.
- De schermproef op 375 pixels en de controles van R2 en R3 zijn hergebruikt (`page.route` met analyses uit de broncache).
- Op de echte route is alleen 1280 pixels bekeken.

## Wat er veranderde

- **Koppeltabel IFRS.** `rente_ontvangen` en `dividend_ontvangen` (in de investeringskasstroom) en hun operationele tegenhangers. `ontvangsten` (09f) verwijst naar de eerste twee, zodat elk begrip één keer staat.
- **Normalisatie (`kasposten.py`).** Per jaar vult de normalisatie ontvangen rente en dividend in: als bedrag, als nul als ze al in de operationele kasstroom zitten, als nul als de uitgesplitste investeringsstaat ze niet bevat, of open. Onder US GAAP zijn ze nul volgens ASC 230. `_investeringen` geeft nu ook de niet in te delen ontvangsten terug: eigen begrippen die alleen onder het algemene overige saldo zijn verankerd en het positieve algemene saldo. Alleen bladposten van de rekenrelaties tellen, zodat een subtotaal niets dubbel telt. Betaalde rente vereist de aparte leasepost alleen als de leasebetaling wordt afgetrokken. Verder legt de normalisatie `verwerkt` en, voor US GAAP, de naam "Aflossing van financiële leases" vast. `PUBLICATIEKEUZE` 72.
- **Analyse (`analyse/kasstroom.py`, `kerncijfers.py`).** `vrij` is de som van de bekende posten. `saldo_rente` is −betaalde rente + ontvangen rente + ontvangen dividend. Per jaar en per periode geeft `kasmaat` wat ontbreekt (`voor`), de niet in te delen ontvangsten, wat onzeker is en de conclusie (minder, meer, gelijk of open met reden). De periode volgt de vergelijkbare jaren van de vrije kasstroom. `kas_na_leases` vervangt `vrije_kasstroom`, `aanvullend` en `na_leases` vervallen. `ANALYSEVERSIE` 17.
- **Rapportage.** Tegels, waterval, jaarstaven, periodebalk en tabel tonen de maat met hetzelfde voorbehoud uit `kasmaat.ts`. Leases en rentesaldo hebben elk een eigen patroon. Een positief saldo staat als groene optelling. Een ontbrekende post is een leeg gestippeld vak. Op smalle schermen worden bedragen kleiner. Een vak zonder bedrag staat in de grootste vrije ruimte, buiten de winststreep.
- **Tests.** Bestaande verwachtingen zijn bijgewerkt. Nieuw is één test van het oordeel met de bronproefgetallen en een controle van de niet in te delen ontvangst bij Ahold.
- **Documentatie.** [Historische vrije kasstroom](../../../../../docs/theorie/ondernemingen/doel-en-gegevens.md#historische-vrije-kasstroom) en de [roadmap](../../../../../docs/roadmap.md) beschrijven de nieuwe maat.

Eerste versie: `pytest` (62 geslaagd, 2 overgeslagen zonder database), de frontend-typecontrole en `sh scripts/architectuur.sh` (geen schendingen) zijn groen.

## Reproductie

- Cijfers: `AIMM_REKENUITVOER=1 sh scripts/vergelijk.sh 2033acd`. Exit 1 door de bedoelde verschillen.
- Scherm: de analyses van Ahold, Shell, Nike en ING uit die uitvoer, via `page.route` als antwoord op `POST …/verdienkracht` in de eigen acceptatieomgeving (e2e-image). Gecontroleerd op 1280 en 375 pixels, met een overloopcontrole per kaart (geen meldingen) en schermafbeeldingen. **Het ophalen zelf is daarmee niet bewezen.**

## Onzeker of open

- Een positief saldo van rente en dividend (optelling in waterval en periodebalk) komt in `loop-65` niet voor bij een onderneming met een volledige maat. De weergave is alleen ontworpen, niet met echte gegevens gezien.
- Ontvangsten die onder een negatief algemeen saldo zijn weggesaldeerd, vallen buiten de bovengrens. Dat volgt uit de regel van de spec (alleen het positieve deel).

<!-- promptmanager-loop-run-trace run=674 -->
## Runspoor AIMM #79

Dit runspoor vat het opgeslagen bewijs van AIMM #79 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #79
- Keten: `Implementation`
- Branch: `delivery/run-674-06a-kas-na-leases` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `91680964a048`, spec `bbcc71e73ec8`

### Release

- Releasecommit: `5ce4a1b51e2c`
- Mergecommit: `d98a37aec2f4`
- Gedeployde commit: `d98a37aec2f4`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `91680964a048`, spec `bbcc71e73ec8`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `91680964a048`, spec `bbcc71e73ec8`
- Eerdere controlerondes: 5

### Hoofdbranch

- Hoofdbranch `5f1446c5d118` samengevoegd vóór de review: merge `b762286dee43`
- Controles op het samengevoegde resultaat (item #11737): uitkomst green

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `0c59c1636eb3`, spec `bbcc71e73ec8`, bevindingen: 5
  - hoog: Bij onbekende ontvangsten geeft de analyse toch ‘Meer kas dan winst’ zodra geen betaling ontbreekt, zoals gereproduceerd met een IFRS-publicatie met rechtstreeks gerapporteerde aankopen maar zonder uitgesplitste investeringsstaat (130 kas tegenover 110 winst), terwijl de spec bij deze onzekerheid e…
  - hoog: Bij meerdere actuele publicaties met onzekere volgorde neemt de normalisatie overige ontvangsten ongecontroleerd uit de eerste opgave over, waardoor een herclassificatie tussen publicaties van 0 naar 20 bij 100 kas tegenover 110 winst in de ESEF-proef afhankelijk van de volgorde ‘Minder kas dan win…
  - hoog: Wanneer een onderneming ontvangen dividend als IFRS-totaal met dividend van deelnemingen als onderliggende standaardpost rapporteert, verwerpt de normalisatie beide bedragen ondanks een sluitende rekenrelatie, waardoor de gereproduceerde ESEF-proef 100 kas tegenover 110 winst met open oordeel toont…
  - middel: De jaarstaven verbergen onbekende ontvangsten doordat voorbehoud alleen ontbrekende betalingen en positieve bekende ontvangsten toont en open conclusies worden weggelaten, zodat een jaar zonder uitsplitsing van ontvangen rente en dividend dezelfde toelichting kan krijgen als een volledig vastgestel…
  - middel: De periodesom zet ontbrekende leases en rentesaldi op nul en verwijdert nulbedragen uit de legenda, waardoor bij een negatieve eindstand zonder balk letterlijk ‘0 leasebetalingen’ kan verschijnen voor ontbrekende leases en bij een positieve eindstand een werkelijk nulsaldo niet te onderscheiden is …
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 7, gecontroleerde versie inhoud `ab48301547e6`, spec `bbcc71e73ec8`, bevindingen: 3
  - middel: De nieuwe controle vergelijkt bedragen als tekst, waardoor twee actuele ESEF-opgaven met dezelfde ontvangen rente in verschillende precisie (20 en 20.0) in de gereproduceerde proef 100 kas en een open oordeel opleveren in plaats van 120 kas en ‘Minder kas dan winst’ tegenover 130 winst, terwijl bei…
  - middel: De periodesom vervangt ontbrekende betalingen nog steeds door nul en verbergt nulsaldi in de legenda, waardoor bij twee investeringsjaren met samen 200 operationele kasstroom en 240 investeringen de belegger ondanks ontbrekende betaalgegevens ‘0 leasebetalingen’ en een rentesaldo van 0 leest, terwi…
  - laag: De jaarstaven voegen ontbrekende betalingen en onbekende ontvangsten zowel via voorbehoud als via oordeel toe aan dezelfde tooltip en schermlezertekst, waardoor Shell bijvoorbeeld tweemaal ‘vóór leasebetalingen’ vermeldt en de nieuwe onzekerheidsmelding eveneens dubbel verschijnt.
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `d6f35bc934b3`, spec `bbcc71e73ec8`, bevindingen: 1
  - middel: De nieuwe tekst voor een periode zonder balk verliest door Math.abs het minteken van een negatief rentesaldo, waardoor bij een onderneming in een investeringsfase met 200 miljoen operationele kasstroom, 240 miljoen investeringen en 10 miljoen netto betaalde rente de belegger een saldo van 10 leest …
  - Tegelijk met de controles (item #11737): controles green in 45 s, review in 37 s
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `feec8a4a53e3`, spec `bbcc71e73ec8`, bevindingen: 1
  - laag: De bijgewerkte Ahold-controle toont een onjuiste optelsom doordat het negatieve rentesaldo zonder omkering bij de uitgaven staat, terwijl 31.257 − 12.158 − 8.826 − 333 = 9.940 de juiste aansluiting geeft.
- Reviewronde 5: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `91680964a048`, spec `bbcc71e73ec8`, bevindingen: 1
  - laag: Het bouwverslag koppelt de opslagfout uit stuurbericht #54 ten onrechte aan R4-F1, waardoor de herstelhistorie die fout verwart met de inmiddels correct herstelde Ahold-optelsom.

### Acceptatieproeven

- Versie `816c4b2f5753`: AFKEUREN
- Versie `5ce4a1b51e2c`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-21 23:11:21: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
