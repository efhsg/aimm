<!-- promptmanager-loop-run-trace run=620 -->
## Runspoor AIMM #25

Dit runspoor vat het opgeslagen bewijs van AIMM #25 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #25
- Keten: `Implementation`
- Branch: `delivery/run-620-04-rendement-op-kapitaal` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `d449078863e3`, spec `59ed52f888a4`

### Release

- Releasecommit: `61d407968d24`
- Mergecommit: `43bac54cc0fb`
- Gedeployde commit: `43bac54cc0fb`
- Back-upverwijzing: `artifacts/backup-20261217T160734Z.dump`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `d449078863e3`, spec `59ed52f888a4`
- Eerdere controlerondes: 1

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 5, gecontroleerde versie inhoud `8559716f2013`, spec `59ed52f888a4`, bevindingen: 5
  - hoog: De schuldnormalisatie beschouwt leningen en leases onder dezelfde ouder als volledige schuld en negeert overige schuldcomponenten, waardoor een gecontroleerde uitsplitsing van 44 leningen, 6 leases en 20 converteerbare leningen ten onrechte 50 in plaats van 70 schuld oplevert en het rendement wordt…
  - hoog: Voor terugval op een oudere openingsstand volstaat één willekeurige overeenkomende jaarpost, waardoor in een gereproduceerde SEC-proef uitsluitend gelijke afschrijvingen voldoende waren om oud eigen vermogen te gebruiken zonder onderbouwing van de vergelijkbaarheid van groepsresultaat en balans.
  - hoog: Een ontbrekend aangekondigd ESEF-rapportpakket blokkeert de volledige banklevering, ook wanneer het beschikbare XBRL-feitenbestand rechtstreeks alle bedragen voor 15,14% rendement bevat, zodat bij verversing oude cijfers kunnen blijven staan ondanks een berekenbaar nieuw rendement.
  - hoog: Normalisatie en analyse begrenzen beide zelfstandig de reeks op vijf boekjaren, in strijd met de architectuurregel dat iedere inhoudelijke beslissing één eigenaar heeft, waardoor uitbreiding van het analysevenster stilzwijgend op reeds weggefilterde gegevens stuit.
  - middel: De nieuwe rendementsmaten worden buiten de bestaande vergelijking bij herzieningen berekend en zonder breukmelding getoond, waardoor een materiële verandering van het gerapporteerde eigen vermogen als een verbetering van de verdienkracht kan overkomen.
  - Tegelijk met de controles (item #10430): controles green in 19 s, review in 87 s

### Acceptatieproeven

- Versie `61d407968d24`: ONVOLLEDIG

### Eigenaarsbesluiten

- 2026-12-17 17:07:29: release geaccepteerd, archiveren gekozen

## Aanvullende ROCE-proef op 17 december 2026

Lokale versie `3775e47`, buiten Loop #25. De proef gebruikte EODHD-bedrijfsgroepen,
opgeslagen SEC Companyfacts en ESEF-jaarverslagen, aangevuld met ontbrekende registerbestanden.
Per berekenbaar jaar is het resultaat nagerekend uit de twee XBRL-balansen en het bedrijfsresultaat.

| Onderneming | Boekjaren met ROCE | Laatste ROCE |
|---|---|---:|
| Apple | 2022–2026 | 73,82% |
| Microsoft | 2022–2026 | 29,09% |
| Caterpillar | 2021–2025 | 18,98% |
| Coca-Cola | 2021–2025 | 17,33% |
| ASML | 2021, 2022, 2025 | 37,87% |
| Unilever | 2021, 2022, 2025 | 17,49% |
| Shell | Geen rechtstreeks herkend bedrijfsresultaat | — |
| Siemens | Geen publicaties in het geraadpleegde ESEF-register voor de gebruikte LEI | — |

26 van 40 boekjaren zijn berekenbaar. Bij ASML veranderde de omzetpost en bij Unilever
zijn vergelijkingscijfers herzien. Voor 2023 en 2024 bevestigt de nieuwe opgave daardoor
de eerdere volledige opgave onvoldoende. De nieuwste cijfers blijven staan.

De browserproef toonde de herberekende Apple-uitkomst met bronposten. De geïsoleerde
databaseproef bevestigde de reekskeuze zonder omzet en het vervallen van een eerdere ROCE
na herclassificatie. Het rekenvoorbeeld van ABN AMRO gaf 15,14% en bleef zonder opening leeg.

## Afronding spec 04

De huidige [spec](../spec.md) is op verzoek van de eigenaar geaccepteerd op basis
van de ROCE-proef en de volgende aanvullingen op de oorspronkelijke release.

- Bij `ea8a67a` wisselden beide kaarten en tabellen in de browser samen tussen vijf
  en tien jaar. Bank of America en JPMorgan toonden tien jaren, Ahold en ABN AMRO zes.
- Bij `6674021` bleef de herziene omzet van Ahold over 2023 behouden. De opgeslagen
  XBRL-publicaties gaven 8,67% ROCE. De regressieproef laat de opening vervallen
  bij een gewijzigd bedrijfsresultaat of een afwijkende eindbalans.
- Op dezelfde acht reguliere ondernemingen kwam ASML 2024 erbij (33,50%).
  Daarmee zijn 27 van de 40 meest recente boekjaren berekenbaar. De overige
  uitkomsten bleven gelijk. Alle twaalf tests en de TypeScript-controle slaagden.
