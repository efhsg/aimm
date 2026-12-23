# Bouwverslag 07h · Prijs van Europese banken

## Resultaat

Op **Prijs** staat bij vier Europese banken nu een ondergrens van het rendement op boekwaarde. Die was bij alle vier open.
Vergeleken met 07g (`9813d63`) op dezelfde opgeslagen levering, over 2025 in miljoen EUR:

| Bank | Winst voor gewone aandeelhouders | Boekwaarde | Rendement op boekwaarde |
| --- | --- | --- | --- |
| ABN AMRO | hoogstens 2.252 → **2.035** (2.252 − 217) | hoogstens 27.040 → **hoogstens 23.807** (− 3.233 AT1) | open → **minstens 8,5%** |
| ING | hoogstens 6.327 → **6.327** | hoogstens 49.698, gelijk | open → **minstens 12,7%** |
| Nordea | hoogstens 4.814 → **4.814** | hoogstens 32.419, gelijk | open → **minstens 14,8%** |
| Santander | hoogstens 14.101 → **13.479** (14.101 − 622) | open → **hoogstens 103.170** (112.748 − 9.578) | open → **minstens 13,1%** |

**Koers / boekwaarde en rendement op de koers blijven bij alle vier open.** Bij ING, Nordea en Santander is niet bewezen dat er
één soort aandelen uitstaat; die regel uit 07 is niet veranderd. De notering van ABN AMRO is een certificaat, waarvan de
verhouding tot het aandeel niet vaststaat. Koers / winst blijft op de verwaterde winst per aandeel: ING 12,8, Nordea 11,4,
Santander 11,7 en ABN AMRO open.

In **Bekijk bedragen → Herkomst** staan het verslag, de link, de regel en kolom, het gedrukte bedrag, de verklaring, de aftrek en
de aansluiting op de winst per aandeel in XBRL. ABN AMRO en Santander melden de winst als “tabelbedrag”; bij ING en Nordea blijft het
XBRL-bedrag de bron en bewijst de toelichting alleen dat dit de teller is.

## Waar wat wordt beslist

- `lezers/banktoelichting.py`: wat de bank zelf aanwijst. Drie vormen: een regel “Basic earnings” naast aantal en winst per aandeel, de
  winstregel die de verklaring noemt, of het subtotaal na precies de aanpassingen uit de verklaring. Niet leesbaar geeft een reden.
- `toelichtingsbewijs.py`: of dat aansluit op de XBRL-feiten, over alle tabellen en taalversies. De winst per aandeel controleert alleen.
- `boekwaarde.py`: welk bedrag of welke grens geldt. Een rechtstreeks XBRL-bedrag gaat voor, tenzij het een ander XBRL-bedrag of de
  toelichting tegenspreekt of hoger is dan de winst van alle aandeelhouders. Dat wordt over alle indieningen en taalversies samen
  beslist, vóór de keuze ertussen. De volgorde van de versies doet er daardoor niet toe.
- `boekwaarde.tsx`: toont het opgeslagen bewijs. Analyse is niet gewijzigd.
- `PUBLICATIEKEUZE` ging van 104 naar 105, zodat AIMM opgeslagen verslagen herberekent zonder ze opnieuw op te halen.

Bij Santander ontbreekt het eigen vermogen van de aandeelhouders als XBRL-bedrag. AIMM leidt het af uit twee XBRL-feiten, alleen als de
rekenrelaties van het verslag het belang van derden met gewicht 1 in het groepstotaal meetellen.

## Tegenspraak

Wie in de gebruikte toelichting dezelfde winst of balansstand noemt, moet hetzelfde bedrag in de valuta van het XBRL-feit noemen. Dat geldt
voor tabelregels, voetnoten en zinnen. Een regel met een andere betekenis telt niet mee. Is het bewijs niet eenduidig, dan vervalt alleen
het bedrag dat ervan afhangt.

In echte verslagen van 2025 is telkens één plek gewijzigd:

| Wijziging | Uitkomst |
| --- | --- |
| Santander, rechtstreeks XBRL-bedrag van 13.400, in USD of met zichzelf in strijd, in één taalversie | winst terug naar hoogstens 14.101, ongeacht welke versie het meldt |
| Santander, tweede bedrag voor minderheidsbelangen in één taalversie | boekwaarde open, winst blijft 13.479 |
| ING, rechtstreeks 6.100 of een tweede “Basic earnings” van 6.337 (ook die geeft 2,12 per aandeel) | hoogstens 6.327 |
| ING, extra regel “Profit from continuing operations” van 6.337 | winst blijft 6.327 |
| ABN AMRO, 2.036 voor gewone aandeelhouders in een tweede tabel, onder een tussenkopje, zonder jaar, of als “EUR 2,036m” | hoogstens 2.252 |
| ABN AMRO, hetzelfde bedrag 2.035 nog eens, of 2.186 over 2024 | winst blijft 2.035 |
| ABN AMRO, AT1 van 2.000 op 31 december 2025 in een zin of tabel, of 3.234 in één tabel | geen aftrek: hoogstens 27.040, minstens 7,5% |
| ABN AMRO, vermogenstabel “in USD millions” | geen aftrek; met “in EUR millions” blijft de aftrek |

Ook een ontbrekende verklaring (ABN AMRO, Nordea), een verkeerde schaal (ING) en een afwijkend bedrag in alleen de Spaanse tekst (Santander)
geven de grens terug. De vermogenstabel van ABN AMRO noemt zelf geen valuta. Dan telt de aansluiting op het XBRL-totaal; alleen een
afwijkende valuta weerlegt het bewijs.

Andere jaren en vormen: ABN AMRO 2024, ING 2024, Nordea 2023 en Santander 2022 worden precies. ABN AMRO 2023 blijft een grens, omdat
die toelichting platte tekst zonder tabel is. ING 2021 blijft een grens, omdat het verslag een te hoog XBRL-bedrag meldt.

## Controles

- `scripts/check.sh`: 275 backendtests en de typecheck geslaagd. Drie nieuwe tests in `test_boekwaarde.py` bewaken de teller, een
  strijdig bedrag in één indiening, en de stand en valuta van een ander instrument.
- `scripts/architectuur.sh`: geen schendingen. `scripts/opslagcontrole.sh`: geslaagd.
- `scripts/vergelijk.sh 9813d63` op `loop-65`, 20 ondernemingen: alleen bij de vier banken veranderen bedragen, uitsluitend winst en
  boekwaarde. Bij de andere zestien, ook NN, Sampo, Tryg en Bank of America, verandert alleen het versienummer.
- Browserproef in de testomgeving met de vier banken: tegels en Herkomst als hierboven, op 390 px geen horizontale overloop. De
  aansluiting toont de hele schaal: bij Santander 13.479 miljoen EUR ÷ 14.890.304.840 aandelen, tegenover 0,905 EUR in XBRL.

## Grenzen

- De lezer kent Engels, Zweeds en Spaans, zoals de vier banken schrijven. Een andere taal of tabelvorm houdt de grens van 07g, met de reden.
- Er is geen proef met een vijfde Europese bank. De verslagen van BNP Paribas, KBC, BBVA en Danske Bank zijn groter dan de 1 MB die de
  beschikbare ophaalroute toestaat. Dat andere banken herkend worden, is dus niet aangetoond.
- Een bedrag zonder valuta of schaalwoord in een lopende zin geldt niet als tegenspraak.
- De boekwaarde blijft bij alle vier een bovengrens: een deel van het eigen vermogen is in de XBRL-relaties niet benoemd.
