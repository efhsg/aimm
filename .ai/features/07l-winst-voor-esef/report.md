# 07l · Winst vóór ESEF · verslag

## Resultaat

Op **Prijs → Volgde de koers de winst?** telt de jaarwinst uit een IFRS/XBRL-jaarverslag bij de SEC mee vanaf de eigen indieningsdag.
Shell Amsterdam gaat bij 5 jaar van −2,78 naar 3,00 USD: "van verlies naar winst", zonder percentage. Koers / winst gaat van niet zinvol naar 16,3.
Het kwaliteitsoordeel verandert niet.

## Hoe het werkt

- `normalisatie/voor_esef.py` beslist welk SEC-jaarverslag telt. Het moet IFRS-winst per aandeel melden. Elke gedeelde winst moet gelijk zijn
  aan die in het eerste ESEF-verslag. Elk ouder verslag sluit daarna aan op het volgende.
- Een SEC-jaar vervangt nooit een ESEF-jaar. `sec_kandidaat.py` deelt de zoekstap met de tussentijdse winst.
- De centrale bronlevering vraagt eerst het nieuwste oudere verslag op. De rest volgt alleen als dat verslag IFRS-winst meldt.
- Mist een verversing een SEC-bestand, dan blijft het bewijs uit een eerdere levering gelden (`sec_bewijs`). Opruimen bewaart die levering.

## Hersteld in deze hervatting

| Aanname die niet klopte | Waar zij besliste | Herstel |
|---|---|---|
| Elke bron die Normalisatie noemt, kent Ophalen | `haal_aanvulling` kende `SEC-lijsten` niet. De zoekfout ving dit stil op, dus ondernemingen met vervolglijsten (Shell, ING, Santander) kregen nooit oudere jaren | Bron aangesloten |
| Eén onleesbaar SEC-bestand zegt iets over alle jaren | `voor_esef` opende dan ook het bewezen 2020 | Alleen dat jaar blijft open, met reden |
| Winst per aandeel staat in één valuta | TotalEnergies meldt USD en omgerekend EUR | De valuta van de winst in de jaarrekening wijst het bedrag aan |

Eén regressietest in `test_prijs.py` loopt van bronvraag tot tellende jaren. Hij faalt zonder elk van de eerste twee herstelpunten.

## Hoe de verversing is getoetst

**Er is geen verversing gedaan met de oorspronkelijke SEC-bestanden.** www.sec.gov weigert verzoeken zonder contactadres (HTTP 403).
De testomgeving heeft een adres, maar dat is niet verstuurd: daarvoor is Erwins uitdrukkelijke akkoord nodig.

De proef liep door de echte opvraag, opslag en analyse in een aparte database, die daarna is verwijderd. EODHD, ESEF, GLEIF en de
indieningenlijsten van de SEC kwamen live binnen. De namenlijst kwam uit de cache. De oudere XBRL-instanties zijn nagebouwd uit
SEC Companyfacts, met per indieningsnummer de echte bedragen. Dat bewijst de verwerking en de bedragen, niet het lezen van die originele
bestanden. Alleen de 20-F van Shell over 2020 is als origineel gelezen.

## Dekking per onderneming

| Onderneming | Telt | Open, en waarom |
|---|---|---|
| Shell | 2017 1,56 · 2018 2,80 · 2019 1,95 · 2020 −2,78 USD | 2005–2016: bij de SEC zonder XBRL |
| TotalEnergies | 2017 3,34 · 2018 4,24 · 2019 4,17 · 2020 −2,90 · 2021 5,92 USD | 2015 en 2016: zonder XBRL |
| Santander (bank) | 2017–2019 sluiten aan op ESEF | Bedrag toch open: onbekend of de koers de splitsing van 16 november 2020 (24 voor 23) al bevat. 2016 en ouder: zonder XBRL |
| ING (bank) | geen | 20-F meldt over 2020 2.250 mln EUR winst, ESEF 2.485 mln. Gelijke grondslag niet bewezen |
| Aegon (verzekeraar) | geen | 20-F meldt over 2020 −146 mln EUR, ESEF 45 mln. Ook de winst per aandeel over 2021 en 2022 uit ESEF is al open |
| ASML | geen | 20-F volgt US GAAP |
| Ahold Delhaize | geen | Volgens de bewaarde namenlijst geen SEC-onderneming met deze naam. Niet opnieuw ververst |
| Deutsche Bank | geen | Geen jaarcijfers uit ESEF, dus geen aansluiting mogelijk |

Shell over 2017 (ingediend 15 maart 2018), 2018 (14 maart 2019) en 2019 (12 maart 2020): in levering 105 ontbreken deze bestanden.
De kaart noemt dat en vraagt om de jaarcijfers opnieuw op te halen. Daarna horen de bedragen uit de tabel te tellen.

## Per acceptatiecriterium

1. **Shell, 5 jaar: geslaagd.** 19,438 → 45,805 EUR, +135,6%. De bedragentabel verwijst naar de 20-F en noemt 11 maart 2021.
   Het cijferpakket geeft dezelfde uitkomst.
2. **Publicatiegrenzen: geslaagd, met de beperking van de nagebouwde bestanden.** Op 10 maart 2021 geldt nog 2019 (koers / winst 11,3) en vanaf
   11 maart 2020 (niet zinvol). Van 10 tot en met 14 maart 2022 zijn winst en koers / winst open. Vanaf 15 maart telt 2021 (2,57).
   Het begin op 27 december 2016 is open: het verslag over 2015 heeft geen XBRL. 10 jaar en Alles zijn ook na verversen bekeken.
3. **Nulmeting en storingen: geslaagd.**
   - Oude en nieuwe code zijn vergeleken op dezelfde levering van tien aandelen. Het kwaliteitsoordeel is overal gelijk.
   - Bij Shell, TotalEnergies, Sligro, Netflix en Bank of America is ook Prijs volledig vergeleken. Buiten de winst en koers / winst van 5 jaar,
     10 jaar en Alles, de winststrook en de versiegegevens verschilt niets.
   - Eén jaar ontbrekend, onleesbaar of met strijdige winst: alleen dat jaar wordt open.
   - Een afwijkend bedrag per aandeel in één ouder verslag geldt als latere herziening. Het bedrag van toen blijft staan.
   - SEC onbereikbaar bij verversen: de oudere jaren van Shell en Santander blijven gelijk, ook na heropenen.
4. **Eigenschappen.**
   - *Permanent*: bewijs blijft bij storing en opruimen behouden.
   - *Generiek*: geen namen, ISIN's of jaartallen van ondernemingen in de code.
   - *Robuust*: twijfel opent alleen het betrokken jaar.
   - *Voldoende*: ja voor Shell en TotalEnergies. Bij geen van de getoetste banken en verzekeraars levert het nu een bruikbare winst van vóór ESEF op.

Backendtests: 471 geslaagd. Architectuurcontrole: geen schendingen.

## Risico's en open punten

- Het lezen van de originele oudere SEC-bestanden is te bewijzen door Shell en TotalEnergies te verversen in de app met een contactadres.
- Bij een SEC-storing vervalt de winst over de laatste twaalf maanden van Shell tot de volgende geslaagde zoekopdracht. Dat gedrag bestond al en is niet gewijzigd.
