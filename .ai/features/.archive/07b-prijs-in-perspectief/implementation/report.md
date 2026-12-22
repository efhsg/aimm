# Stap 07b — Prijs in perspectief: verslag

## Resultaat

Op **Prijs** staat een vierde tegel, **Kasrendement**, en de kaart **Is deze prijs hoog voor dit bedrijf?**
met koers / winst aan het eind van de laatste vijf boekjaren naast die van nu. Elk punt draagt zijn waarde, met
de winst per aandeel en een splitsing onder het jaartal. **Bekijk bedragen** toont elke berekening.
Banken en verzekeraars houden de melding van 07. Het Shell-voorbeeld in de roadmap is bijgewerkt.

## Waar elke beslissing staat

| Beslissing | Plaats |
|---|---|
| Wat elk jaarverslag over welk boekjaar meldt | `normalisatie/ondernemingen/per_aandeel.py` |
| Welk bedrag telt, op welke aandelenbasis, en welke koers daarbij hoort | `normalisatie/historie.py` |
| Koers / winst per jaar, laagste, middelste, hoogste en kasrendement | `analyse/prijs.py` |
| Gemiddelde kas over vergelijkbare jaren | `analyse/kasstroom.py`, met de vergelijkbaarheid van Verdienkracht |
| Rekendatum bij een ontbrekende wisselkoers | `_rekendag` in `analyse/prijs.py`, gedeeld door koers / winst en kasrendement |
| Grafiek en zin | `frontend/app/prijshistorie.tsx` |

Er is geen extra opvraag. Een boekjaar telt voor winst per aandeel van 363 tot en met 370 dagen, omdat
Sligro's boekjaar 2020 368 dagen duurde.

## Bewijs

Gerekend met de leveringen uit de broncache en vastgelegde koersen tot en met 21 december 2026.

| Aandeel | Koers / winst per boekjaar | Midden | Kasrendement (gemiddeld) |
|---|---|---:|---|
| Shell · Amsterdam, 2022–2025 | 5,0 · 11,5 · 12,4 · 12,3 | 11,94 | 6,2% (9,2%) |
| Ahold Delhaize, 2021–2025 | 13,9 · 10,6 · 13,4 · 16,6 · 13,8 | 13,8 | open, één aandelenklasse niet bewezen |
| Sligro, 2021–2024 | 47,3 · 18,7 · 113,3 · 20,6 | 34,0 | ontbreekt, met reden |
| Netflix, 2021–2025 | 53,6 · 29,6 · 40,5 · 44,9 · 37,1 | 40,5 | 3,7% (2,4%) |
| Walmart, 2022–2026 | 28,7 · 33,7 · 28,8 · 40,7 · 43,6 | 33,7 | 1,5% (1,3%) |
| TotalEnergies, 2021–2025 | 8,5 · 8,0 · 7,8 · 8,3 · 11,3 | 8,3 | 5,7% (10,9%) |
| Genuine Parts, 2021–2025 | 22,5 · 20,9 · 14,8 · 18,0 · 261,6 | 20,9 | 2,6% (5,2%) |
| Air Liquide, 2020–2024 | 26,1 · 28,3 · 25,1 · 30,0 · 27,4 | 27,4 | open, één aandelenklasse niet bewezen |

- **Bestaande uitkomsten gelijk.** Bij 33 leveringen is Verdienkracht vóór en na deze stap identiek, en bij de
  noteringen met vastgelegde koersen ook de drie tegels van 07 en het koersverloop.
- **Terugval.** Zonder wisselkoers van 22 december rekenen koers / winst en kasrendement met 21 december;
  de beurswaarde blijft van 22 december.
- **Schaalfout.** Met alleen de versie van TotalEnergies 2022 die 0,0785 meldt, blijven 2021 en 2022 open.
- **Tests.** Eén nieuwe test met veertien gevallen in `backend/tests/test_prijs.py` bewaakt de aandelenbasis, tegenstrijdige
  versies, de schaalfout en nulwinst, telkens met een neutrale splitsing van 1 voor 1 erbij. Een fout daarin geeft een
  aannemelijk maar verkeerd getal of maakt Prijs onbereikbaar.
- **Latere splitsing.** Een verslag kan alleen splitsingen tot en met zijn publicatie bevatten. Met een herzien vergelijkend
  cijfer van 0,03 naar 0,01 en een splitsing van 3 voor 1 erna blijft 120 / 6 gelijk aan 20,0.
- **Eén cent verschil.** Op dezelfde aandelenbasis moeten bedragen exact gelijk zijn. Bij versies van 0,01 en 0,02 en een
  volgend verslag met 0,02 telt in beide volgordes 0,02. Afrondingsruimte is er alleen na omrekening voor een splitsing;
  passen dan beide bedragen, dan blijft het jaar open.
- **Grovere afronding.** Vergelijkende cijfers wijzen alleen een aandelenbasis aan als er één past, met voor elke basis
  dezelfde afrondingsruimte. Gaat een bedrag van 0,014 naar 0,01 rond een mogelijke splitsing van 2 voor 1, dan passen
  beide en blijft het ESEF-jaar open.
- **Nulwinst en 1 voor 1.** Nulwinst blijft een bedrag zonder verhouding. Normalisatie laat een splitsing van 1 voor 1 weg
  vóór koersgrafiek, historie en de controles van 07. De overige prijsinformatie blijft staan.
- **Scherm.** Bekeken op 1280 en 375 px, ook donker. Shell Londen liep via de echte API. De andere aandelen gebruikten
  het scherm met vooraf berekende uitkomsten.

## Keuzes in de weergave

- De tegel van Shell noemt ook 2.625 miljoen USD aan niet in te delen ontvangsten. De spec noemt als voorbeeld
  alleen “geschat” en “afgeleid uit toelichting”, maar vraagt elk voorbehoud van de kasmaat.
- Een geschat kasrendement krijgt `≈`, zoals het ontwerp vraagt.
- Mislukt het ophalen van de koers, dan staat de koersdatum in plaats van “vandaag” bij het rechterpunt.

## Wat overblijft

- Een aandelenbasis die alleen in de tekst van een verslag staat, leest AIMM niet. Zonder bewijs uit datums of
  vergelijkende cijfers blijft dat jaar open.
- Verwerkt een verslag een aangekondigde splitsing die pas na zijn publicatie ingaat, dan ziet AIMM dat niet. Het
  boekjaar kan dan een te hoge koers / winst tonen.
- Een schaalfout in het nieuwste verslag valt pas op als het volgende verslag er is.
- Er is geen architectuurconflict gevonden.

<!-- promptmanager-loop-run-trace run=712 -->
## Runspoor AIMM #117

Dit runspoor vat het opgeslagen bewijs van AIMM #117 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #117
- Keten: `Implementation`
- Branch: `delivery/run-712-07b-prijs-in-perspectief` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `24f500799474`, spec `def9bba81b1d`

### Release

- Releasecommit: `f18a9203a3f0`
- Mergecommit: `8cf011ff0d01`
- Gedeployde commit: `8cf011ff0d01`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `24f500799474`, spec `def9bba81b1d`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `24f500799474`, spec `def9bba81b1d`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `24f500799474`, spec `def9bba81b1d`
- Eerdere controlerondes: 2

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `7f2db7e3ecea`, spec `def9bba81b1d`, bevindingen: 4
  - hoog: Een herzien vergelijkend cijfer kan een toekomstige splitsing ten onrechte aan een al gepubliceerd verslag toeschrijven. In een gereproduceerde proef veranderde de vergelijkende winst van 0,03 naar 0,01 USD, bijvoorbeeld door een winstherziening, en volgde vier maanden na publicatie een splitsing v…
  - hoog: Een gerapporteerde nulwinst laat het volledige tabblad Prijs uitvallen. Bij 0,00 retourneert 'waarde and str(waarde)' een Decimal die de JSON-opslag in 'opslag.py:910' niet kan verwerken. De proef met de publieke prijsnormalisatie reproduceert de serialisatiefout. Een onderneming die rond het break…
  - hoog: De afrondingsmarge behandelt twee verschillende bedragen op dezelfde aandelenbasis als gelijk wanneer ze precies één cent verschillen. Bij twee versies met 0,01 en 0,02 USD en een volgend verslag dat 0,02 bevestigt, leverde omkeren van de versievolgorde respectievelijk 0,01 en 0,02 op. Bij een bedr…
  - middel: Een splitsingsrecord met verhouding 1/1 veroorzaakt bij historische koersen een gereproduceerde ZeroDivisionError door deling door log(1). De bestaande koersgrafiek slaat zulke neutrale records al over, maar de nieuwe historie verwerkt ze alsnog. Een administratief record zonder wijziging van het a…
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `72450abe09f6`, spec `def9bba81b1d`, bevindingen: 1
  - hoog: De nieuwe exacte vergelijking voor tegenstrijdige versies wordt ook gebruikt om de aandelenbasis af te leiden, waardoor bij een ESEF-verslag dat na een splitsing van twee voor één is geregistreerd een wijziging in rapportageprecisie van 0,014 naar 0,01 USD ten onrechte de splitsing bewijst, terwijl…
  - Tegelijk met de controles (item #12347): controles green in 58 s, review in 90 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `24f500799474`, spec `def9bba81b1d`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #12354): controles green in 56 s, review in 50 s

### Acceptatieproeven

- Versie `f18a9203a3f0`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-22 23:18:41: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
