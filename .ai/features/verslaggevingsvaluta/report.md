# Bouwverslag: verslaggevingsvaluta

## Resultaat

Meldt een jaarverslag dezelfde jaarcijfers in twee valuta's, dan kiest Normalisatie per verslag en boekjaar
eenmaal de verslaggevingsvaluta. Jaarbedragen, balansen en winst per aandeel volgen dezelfde keuze. Samsung staat
daardoor voor 2020–2025 in KRW, waar eerst alles open bleef.

| Samsung (SSNLF.US) | Uitkomst |
|---|---|
| Omzet 2025 | 333.605.938 mln KRW |
| Operationele kasstroom 2025 | 85.315.148 mln KRW |
| Omzet 2022 | 302.231.360 mln KRW, zonder melding van een herziening |
| Verwaterde winst per aandeel 2025 | 6.603 KRW |
| Prijs | koers 65,21 USD, winst per aandeel in KRW |

Elk bedrag verwijst naar het XBRL-feit in het ESEF-verslag. De bronuitleg noemt beide valuta's en het bewijs voor de keuze,
bij Verdienkracht en bij de winst per aandeel in Prijs.

## Hoe de keuze valt

De regel staat in `backend/aimm/normalisatie/verslagvaluta.py` en geldt alleen als een verslag minstens twee kernposten van
hetzelfde boekjaar in meer dan één valuta meldt (omzet, winst vóór belasting, balanstotaal, eigen vermogen van de
aandeelhouders, operationele kasstroom).

1. Een afzonderlijk XBRL-feit met de presentatievaluta over dat boekjaar beslist.
2. Anders zijn minstens twee kernposten nodig die in precies één valuta gelijk zijn aan de bedragen van EODHD voor dat jaar,
   of ongewijzigd terugkomen in een ander jaarverslag. Het valutalabel van EODHD telt niet.
3. Anders blijft het boekjaar open, met de reden. Een ouder verslag vult het niet stil aan.

Ontbreekt een post in de gekozen valuta, dan blijft alleen die post open.

**Volgorde van verslagen (ook voor andere ondernemingen).** Alle Samsung-verslagen zijn ongedateerd, waardoor een herziening onzichtbaar
bleef. Een pakket dat al vóór het einde van een later boekjaar was geregistreerd, geldt nu als eerder dan het verslag over
dat jaar, ook als dat latere verslag geen datum heeft (`publicaties.py`). Daarom is een verwachting in `test_esef.py` aangepast en
registreert de testopzet in `test_verdienkracht.py` beide pakketten nu pas na het laatste boekjaar.

## Bewijs

Invoer: de Samsung-levering in de gedeelde broncache, zonder nieuwe opvraag. Route: `normalisatie.normaliseer` en
`analyse.analyseer`. Prijs is berekend met de bewaarde koersbestanden van 31 december 2026.

| Nagebootste variant | Uitkomst |
|---|---|
| Omzet 2022 in het verslag over 2023 naar 250.000.000 mln KRW | “was 302.231.360 miljoen KRW, nu 250.000.000 miljoen KRW” |
| XBRL-feit noemt USD voor 2025 | omzet 2025 234.622.273 duizend USD, winst per aandeel 4,64 USD; 2024 blijft KRW |
| Feit noemt een valuta die het verslag niet gebruikt | 2025 open met reden |
| EODHD zonder 2025 | 2025 open met reden, 2024 in KRW |
| EODHD leeg | 2022–2024 in KRW, 2025 open met reden |
| Omzet of winst per aandeel 2025 ontbreekt in KRW | alleen die post open, geen USD-bedrag |
| Alle EODHD-labels USD, of XBRL-feiten in omgekeerde volgorde | gelijk aan de gewone uitkomst |

**Andere ondernemingen.** Alle 40 andere leveringen in de broncache zijn vóór en na de wijziging doorgerekend. Omzet, resultaat en
de meldingen over herzieningen zijn overal gelijk. In 21 leveringen verandert niets. In 19 werkt de volgorderegel door: vooral de
bronverwijzing gaat naar het nieuwste verslag, en soms verandert de reden bij een open post. Twee leveringen veranderen in cijfers:

- Iberdrola: 2023 telt nu mee in kas per winst. Dat wordt over tien jaar hoogstens 59,0% (was 54,7%) en over vijf jaar hoogstens 61,4%
  (was 56,3%). Het verslag over 2023 was al op 23 april 2024 geregistreerd, dus het verslag over 2024 is zeker nieuwer. De
  conclusie “Minder kas dan winst” blijft.
- Sligro: ontvangen rente en overige ontvangsten over 2021 staan op 0 in plaats van open.

De nieuwe test `test_parallelle_valuta_geeft_alleen_bedragen_in_de_bewezen_verslaggevingsvaluta` dekt bewijs via EODHD, een
genoemde valuta en een open jaar. In een testrun zonder database slagen 517 tests. De 18 andere stoppen omdat
`AIMM_TEST_DATABASE_URL` ontbreekt. De architectuurcontrole en de typecontrole van de frontend zijn schoon. De
schermen zijn niet in de browser bekeken.

## Resterende risico's

- **Kleine herziening.** Het bestaande kwaliteitskader meldt een herziening pas vanaf 1% en als zij minstens de helft van de verandering
  verklaart. Bij 300.000.000 mln KRW voor 2022 (−0,7%) toont AIMM het nieuwe bedrag zonder melding. Het oude blijft wel bij de
  opgaven bewaard.
- **Koers/winst van Samsung.** Er is nog geen wisselkoers USD/KRW bewaard; tot die er is, blijft koers/winst open met die reden. Met een
  nagebootste koers van 1.450 berekent AIMM haar wel. De echte opvraag is niet beproefd.
- **Beurswaarde van Samsung.** Zij blijft open, omdat het aantal aandelen niet is na te rekenen. Ook sommige kasposten blijven om
  bestaande redenen open.
- **Bewijs uit de praktijk.** Van de 111 ESEF-verslagen in de broncache hebben alleen die van Samsung parallelle valuta's. Een onbekende
  schrijfwijze van een presentatievaluta laat het jaar open.
