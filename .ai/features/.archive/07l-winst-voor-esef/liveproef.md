# 07l · Liveproef van 27 december 2026

De [bouwproef](report.md) gebruikte voor een deel nagebouwde bestanden.
Na uitrol van 60c1fe7 zijn **Verdienkracht** en **Prijs** via de gewone applicatie
ververst. Beide opvragen waren gereed en Prijs meldde geen fouten. Opslag
bevestigt de oorspronkelijke SEC/XBRL-bestanden in leveringen 106 en 107.

## Dekking en betrouwbaarheid

| Doel en bron | Wat de proef bewijst | Grens |
|---|---|---|
| Winst per aandeel uit SEC/XBRL vóór ESEF | Shell 2017–2020 in USD per aandeel uit voortgezette activiteiten, 1,56 / 2,80 / 1,95 / −2,78. TotalEnergies 2017–2021 in USD per aandeel, 3,34 / 4,24 / 4,17 / −2,90 / 5,92. Alle negen bedragen zijn ingelezen. | Vergelijk alleen dezelfde onderneming, boekjaren, valuta, activiteiten en aandelenbasis. Deze twee proeven bewijzen geen algemene dekkingsgraad. |
| Toen bekende winst uit SEC-indieningen en ESEF | Shells 20-F 0001306965-21-000025 meldt over 2020 rechtstreeks −2,78 USD vanaf 11 maart 2021. ESEF bevestigt het bedrag. | De nieuwe SEC-indiening op 10 maart 2022 beëindigt dit vak. De winst over 2021 telt vanaf de ESEF-registratie op 15 maart. |
| Prijs met EODHD-koersen, dagvaluta, splitsingen en FIRDS-notering | Op 24 december 2021 tot 24 december 2026 stijgt Shell van 19,438 naar 45,805 EUR, +135,6% zonder dividend. De winst gaat van −2,78 naar 3,00 USD. De slotverhouding is 16,3. | Bij verlies is koers/winst niet zinvol. Geen groeipercentage of toerekening van de koersstijging. Het tienjaarsbegin mist XBRL van het toen bekende jaar 2015. |
| Kwaliteit met bestaande ESEF-resultaten, balans en kasstromen | Tussen 105 en 106 verschilt in Shells Verdienkracht alleen de ophaaltijd. Alle koerspunten en de volledige vensters van één en drie jaar zijn gelijk. De bouwproef vergeleek tien aandelen. | Historische winst per aandeel vult geen ontbrekende kasstromen of balansen aan. |

## Toets en aanpassing van het voorstel

| Criterium | Voorstel en aanpassing | Oplevering |
|---|---|---|
| Permanent | Deels. Eerder diende één verslag alleen voor de wissel. De gewone opvraag zoekt nu de relevante jaren en hergebruikt bewijs uit eerdere leveringen. | Deels. Geen handwerk per run. Een nieuw bronformaat of gewijzigde economische betekenis kan aanpassing van de lezer vragen. Alleen configuratiewerk bij elke denkbare bronwijziging is niet aangetoond. |
| Generiek | Voldoet door dezelfde genormaliseerde jaarwinst en prijsregels per bewezen grondslag te gebruiken. | Voldoet. Geen aparte analyse voor Shell, een SEC-formulier of een financieel model. |
| Robuust | Deels. De review vond verloren correcties en indieningsdagen. De nieuwe versie weegt versies samen en houdt bewijs bij uitval en opruiming beschikbaar. | Voldoet voor de getoetste jaarwinst. Ook de [testhulp](../../../bugfix/.archive/volledige-sec-storing-in-proef/report.md) simuleert nu werkelijk een volledige storing. |
| Voldoende | Deels. De beginwinst en herkomst ontbraken. De kaart toont nu het bedrag, de indiening, de overgang van verlies naar winst en de grens aan koers/winst. | Voldoet voor de vijfjaarsvraag. Geen reden om de kwaliteitsanalyse uit te breiden. |

## Risico en stopgrens

Bij ING en Aegon sloten de getoetste winstbedragen niet aan. Bij Santander ontbreekt
zekerheid over de koersaanpassing bij de splitsing. Voor een aanvullend oordeel zijn
oorspronkelijke publicaties op overeenkomstige grondslag en bewijs van de aandelenbasis
nodig. De proef onderbouwt geen bruikbare extra winst voor deze financiële instellingen.
De totale dekking voor andere ondernemingen is onbekend zonder hun indieningen,
jaarverslagen en noteringshistorie. Een storing kan de afzonderlijke winst over de
laatste twaalf maanden tijdelijk openlaten. De jaarwinst vervangt die maat niet.

Geen reconstructie van oude pdf's, kwartaaloptellingen of geschatte koersen.
Die geven geen gelijkwaardig bewijs voor de toen bekende jaarwinst. De geverifieerde
vijfjaarsconclusie verandert er niet door.
