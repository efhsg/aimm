# Deelnemingen houden Kas tegenover winst open

**Status:** open · [bronproef](../../../../docs/onderzoek/investeringen-met-bovengrens.md) ·
[roadmap](../../../../docs/roadmap.md#wat-staat-nog-open)

## Symptoom

Vastgesteld op `main` (`5026b2ed`) met de leveringen van de app. Bedragen in miljoenen.

- **Micron (MU.US).** Kas tegenover winst is in alle vijf jaren 2022–2026 open. De groepswinst ontbreekt in 2023–2026 met de reden
  "De nettowinst sluit niet aantoonbaar aan op de winststaat en de operationele kasstroom". Het verslag over 2026 meldt een nettowinst
  van 84.969 USD.
- **Sligro (SLIGR.AS).** Kas tegenover winst is in elk jaar open. De bruto investeringen over 2022–2024 staan open met de reden
  "Een andere investeringskasstroom kan aankopen van bedrijfsmiddelen bevatten".

## Oorzaak

Normalisatie kent deelnemingen niet op twee plaatsen waar het verslag ze met standaardbegrippen aanwijst. Zij behandelt een bewezen
regel daardoor als onverklaard en laat het hele bedrag open.

1. **Winst, US GAAP.** `_bevestigt_netto` in `kas/strategieen/us_gaap.py` laat de nettowinst de groepswinst alleen vervangen als de
   winststaat precies `winst vóór belasting − belasting` optelt. De rekenrelatie van Micron telt ook
   `us-gaap:IncomeLossFromEquityMethodInvestments` op. In 2026 sluit dat aan: 99.671 − 14.761 + 59 = 84.969. Dezelfde nettowinst staat
   in de rekenrelatie van de operationele kasstroom.
2. **Investeringen, IFRS.** De koppeltabel `tabellen/ifrs.json` (`kasposten`) mist `ifrs-full:PurchaseOfInterestsInAssociates` en
   `ifrs-full:ProceedsFromSalesOfInterestsInAssociates`. Sligro verankert daaraan twee eigen posten: leningen aan en aankoop van
   deelnemingen (gewicht −1, in 2022–2024 nul) en de ontvangsten daaruit (gewicht +1, 18 in 2022 en daarna nul). Beide hebben als ruimer
   anker alleen de investeringskasstroom. Het zijn volgens de verankering dus geen aankopen van bedrijfsmiddelen.

## Gewenst gedrag

De belegger ziet of de kas van Micron en Sligro hoger of lager was dan de winst in de jaren waarin het verslag dat bewijst.
Normalisatie beslist, op grond van de rekenrelaties, de verankering en de koppeltabellen.

- De nettowinst geldt als groepswinst als het verslag haar optelt uit winst vóór belasting, belasting en eventueel het resultaat uit
  deelnemingen, de bedragen sluiten en de operationele kasstroom met dezelfde nettowinst begint. Sluiten de bedragen niet of is er een
  minderheidsbelang, dan blijft de groepswinst open.
- Koop en verkoop van deelnemingen zijn kasstromen voor financiële belangen. Zij tellen niet mee in de bruto investeringen en houden
  die niet open.
- Een eigen saldo zonder zo'n verankering blijft onzeker, ook als het nul is: het kan aankopen en verkopen tegen elkaar wegstrepen.
- Bij ondernemingen waar deze twee regels niet spelen, blijven bedragen, grenzen en oordelen gelijk.

**Grens.** Kas na leases en rente gaat uit van bruto investeringen. Overheidssteun en andere investeringsontvangsten tellen
zoals nu niet mee. Bij Micron bepaalt dat in 2023 de uitkomst. Met de 710 miljoen USD aan
[investeringssteun](https://www.sec.gov/Archives/edgar/data/723125/000072312525000028/mu-20250828.htm)
zou de kas volgens de bronproef −5.516 zijn, hoger dan de winst van −5.833. In 2024–2026 verandert de richting niet.
Micron 2022 en Sligro 2021 hebben een andere oorzaak en mogen open blijven met hun huidige reden.

## Acceptatie

Gebruik de leveringen uit de broncache. De bouwer legt de uitkomsten vast voor hergebruik bij review en acceptatie.

1. **Micron** toont bij Kas tegenover winst voor 2023 tot en met 2026 dat de kas lager was dan de winst. Voor 2023 blijkt uit de
   berekening met bruto investeringen dat de kas zonder steun −6.226 bedraagt tegenover een winst van −5.833.
   In 2026 staat een winst van 84.969
   tegenover een kas van hoogstens 58.963, met het bestaande voorbehoud over de aflossing van financiële leases. Herkomst noemt de drie posten
   van de winst.
2. **Sligro** toont:

   | | 2022 | 2023 | 2024 |
   |---|---:|---:|---:|
   | Bruto investeringen | 61 | 83 | 52 |
   | Kas na leases en rente | 5 | 26 | 9 |
   | Winst | 39 | 6 | 24 |
   | Kas tegenover winst | lager | hoger | lager |

3. **Het eerste dat misgaat bij alleen het gemelde geval.** Wijkt het resultaat uit deelnemingen in een nagebootst verslag van Micron 1.000 af
   van de optelling, dan blijft de groepswinst open.
4. **Vergelijking.** Vergelijk voor alle reguliere ondernemingen in de broncache eenmalig Kas tegenover winst met de startversie
   op dezelfde leveringen. Onderbouw elk gewijzigd bedrag, elke gewijzigde grens en elk gewijzigd oordeel met de rekenrelatie
   voor de groepswinst of met het standaardbegrip of de verankering voor koop of verkoop van deelnemingen.

## Reparatie

**Oorzaak.** Beide oorzaken uit dit rapport zijn bevestigd met de leveringen uit de broncache. Beide zitten in Normalisatie.

**Winst, US GAAP** (`kas/strategieen/us_gaap.py`). De nettowinst geldt als groepswinst bij één van twee optellingen in de rekenrelatie:
winst vóór belasting min belasting, met of zonder `us-gaap:IncomeLossFromEquityMethodInvestments`. De bestaande voorwaarden gelden voor beide:
elke groepsstaat toont dezelfde optelling, de bedragen sluiten binnen de bronprecisie, de operationele kasstroom telt dezelfde nettowinst mee
en er is geen minderheidsbelang. De toelichting bij de herkomst noemt de posten van de bewezen optelling. Zij geeft er geen bedragen bij;
het bronfeit blijft de nettowinst.

**Investeringen, IFRS** (`tabellen/ifrs.json`). `ifrs-full:PurchaseOfInterestsInAssociates` staat bij `aankoop_deelnemingen` en
`ifrs-full:ProceedsFromSalesOfInterestsInAssociates` bij `ontvangsten`. De bestaande verankeringsregels herkennen daarmee beide posten van
Sligro. Er is geen regel voor nulbedragen toegevoegd: een eigen saldo zonder zo'n verankering blijft onzeker.

**Doorwerking.** `PUBLICATIEKEUZE` gaat van 172 naar 173, zodat de app opgeslagen jaarcijfers opnieuw berekent. Kaart, tegels,
periodetotalen en Herkomst lezen dezelfde jaarcijfers en volgen vanzelf. Bij Micron vullen de groepswinst en de brug van winst naar kas zich
ook voor 2023–2026, en komt de groepswinst in Groei en de winststroom. Analyse en Rapportage zijn niet gewijzigd.

### Bewijs

Startversie `3570fef1` tegenover de werkmap, zonder netwerk, op dezelfde leveringen. Bedragen in miljoenen van de verslagvaluta.

| Micron | 2023 | 2024 | 2025 | 2026 | Samen |
|---|---:|---:|---:|---:|---:|
| Winst (was open) | −5.833 | 778 | 8.539 | 84.969 | 88.453 |
| Kas na leases en rente, hoogstens | −6.226 | 121 | 1.668 | 58.963 | 54.526 |
| Kas tegenover winst (was open) | lager | lager | lager | lager | lager |

| Sligro | 2022 | 2023 | 2024 | Samen |
|---|---:|---:|---:|---:|
| Bruto investeringen (was open) | 61 | 83 | 52 | 196 |
| Kas na leases en rente (was open) | 5 | 26 | 9 | 40 |
| Winst | 39 | 6 | 24 | 69 |
| Kas tegenover winst (was open) | lager | hoger | lager | lager |

- **Punt 3.** `test_resultaat_uit_deelnemingen_telt_alleen_als_de_optelling_sluit` gebruikt de bedragen van Micron over 2026. Met 59 uit
  deelnemingen is de winst 84.969; wijkt dat bedrag 1.000 af, dan blijft de groepswinst open.
- **Punt 4.** Vergeleken zijn alle velden van jaarcijfers en analyse, op `PUBLICATIEKEUZE` na, voor elke unieke levering van een reguliere
  onderneming in het register, `loop-65` en `proef-09k`. Van de 28 leveringen (23 ondernemingen) met een uitkomst wijzigen alleen Micron en
  Sligro. De andere 26 zijn volledig gelijk, inclusief grenzen, oordelen en herkomst. Banken en verzekeraars zijn niet vergeleken.
- 96 tests rond kasstroom, winst, groei, leases en uitkering slagen. De architectuurcontrole vindt geen schendingen.

### Wat open blijft

- **Micron 2021 en 2022:** geen publicatie meldt winst en kasstroom samen. **Sligro 2021:** de volgorde van de publicaties staat niet vast.
- **Samsung (SSNLF.US)** is niet te vergelijken: de verwerking stopt in beide versies met `KeyError: 'start'`. Dat is een bestaande fout met een
  eigen bugfixrapport (`d2cb3d87`). Of deze reparatie daar iets wijzigt, is dus onbekend.
- **Verwante begrippen.** De tabellen missen `us-gaap:ProceedsFromSaleOfEquityMethodInvestments` (Disney, Micron) en
  `ifrs-full:OtherCashReceiptsFromSalesOfInterestsInJointVenturesClassifiedAsInvestingActivities`. Zij houden bij geen vergeleken onderneming
  een jaar open en zijn daarom niet toegevoegd.

### Herstel van de rode opslagcontrole

**Oorzaak.** De controle verwerkte 40 van 41 leveringen. De ene levering die in de eerdere vergelijking stopte, is Samsung: `_kas` in
`normalisatie/herkomst.py` las een periode in een kasopgave die alleen een reden heeft. Die fout bestond al in de startversie. De
reparatie uit `.ai/bugfix/kasopgave-zonder-periode` stond nog niet op `main` toen deze branch `main` ophaalde.

**Herstel.** De drie regels van die reparatie zijn letterlijk overgenomen uit `main` (`8e550413`); `herkomst.py` is daarmee gelijk aan
`main`. De reparatie voor deelnemingen is niet gewijzigd.

**Bewijs.** Registerlevering `2bf83ef798d2` van Samsung geeft weer geldige JSON voor jaarcijfers en analyse: zes jaren (2020–2025), elk met de
reden "Geen eenduidige periode, valuta of grondslag voor de kasstromen". De startversie met alleen deze drie regels geeft exact dezelfde
uitkomst, op `PUBLICATIEKEUZE` na. Daarmee vervalt het open punt over Samsung hierboven: de reparatie voor deelnemingen wijzigt daar niets.
De vergelijking dekt nu 29 leveringen van 24 ondernemingen. De regels raken alleen een kasopgave zonder periode, waarop de verwerking eerder
altijd stopte; de andere uitkomsten blijven dus geldig. De architectuurcontrole vindt geen schendingen. De volledige opslagcontrole is
in deze stap niet opnieuw gedraaid.

<!-- promptmanager-loop-run-trace run=949 -->
### Runspoor AIMM #354

Dit runspoor vat het opgeslagen bewijs van AIMM #354 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #354
- Keten: `Bugfix`
- Branch: `delivery/run-949-deelnemingen-houden-kasoordeel-open` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `4ab7968cfd46`, spec `9b7825e7ddea`

#### Release

- Automatisch geaccepteerd op 2026-12-31 15:29:34 na een positieve acceptatieproef (item #16507).
- Releasecommit: `0b06e515db77`
- Mergecommit: `e1d744997492`
- Gedeployde commit: `e1d744997492`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `4ab7968cfd46`, spec `9b7825e7ddea`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `4ab7968cfd46`, spec `9b7825e7ddea`
- Opdracht `sh scripts/opslagcontrole.sh --bij-wijziging`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `4ab7968cfd46`, spec `9b7825e7ddea`
- Eerdere controlerondes: 1

#### Hoofdbranch

- Hoofdbranch `0ed825f8934b` samengevoegd vóór de review: merge `8c89a836f842`
- Controles op het samengevoegde resultaat (item #16485): uitkomst red
- Hoofdbranch `5066efb41c60` samengevoegd vóór de review: merge `2225c9ae9efe`
- Controles op het samengevoegde resultaat (item #16498): uitkomst green
- Hoofdbranch `7bc8f32c0353` samengevoegd na de acceptatie: merge `0b06e515db77`
- Controles op het samengevoegde resultaat (item #16523): overgenomen van item #16498, de hoofdbranch bracht alleen Markdown

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `89d98df83751`, spec `9b7825e7ddea`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #16485): controles red in 765 s, review in 31 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `4ab7968cfd46`, spec `9b7825e7ddea`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #16498): controles green in 332 s, review in 24 s

#### Acceptatieproeven

- Versie `2225c9ae9efe`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
