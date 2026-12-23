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
- `boekwaarde.py`: welk bedrag of welke grens geldt. Een rechtstreeks XBRL-bedrag gaat voor, tenzij het de toelichting tegenspreekt of
  hoger is dan de winst van alle aandeelhouders.
- `boekwaarde.tsx`: toont het opgeslagen bewijs. Analyse is niet gewijzigd.
- `PUBLICATIEKEUZE` ging van 104 naar 105, zodat AIMM opgeslagen verslagen herberekent zonder ze opnieuw op te halen.

Bij Santander ontbreekt het eigen vermogen van de aandeelhouders als XBRL-bedrag. AIMM leidt het af uit twee XBRL-feiten, alleen als de
rekenrelaties van het verslag het belang van derden met gewicht 1 in het groepstotaal meetellen.

## Proef met strijdige bedragen

In echte verslagen is telkens één plek gewijzigd. In elk geval verdween de precisering:

- ABN AMRO: een zin met 2.036, terwijl ook 2.036 bij 2,45 per aandeel past; geen verklaring voor AT1; een tweede winst per aandeel; een
  ander gewogen aantal; een rechtstreeks XBRL-bedrag van 2.100.
- ING: 6.328 in één tabel, schaal duizend, valuta USD, of geen toelichting.
- Santander: 13.478 in alleen de Spaanse versie, ook als de vergoeding daar meebeweegt.
- Nordea: de verklaring van de berekening weg.
- AT1 van ABN AMRO 3.234 in één van de tabellen: geen aftrek; de boekwaarde blijft hoogstens 27.040.

De proef vond een fout in de eerste versie: bedragen die één miljoen verschilden, golden als dezelfde afronding. Dat is hersteld en staat
in de regressietest.

Andere jaren en vormen: ABN AMRO 2024, ING 2024, Nordea 2023 en Santander 2022 worden precies. ABN AMRO 2023 blijft een grens, omdat
die toelichting platte tekst zonder tabel is. ING 2021 blijft een grens, omdat het verslag een te hoog XBRL-bedrag meldt.

## Controles

- `scripts/check.sh`: 268 backendtests geslaagd, waarvan zes nieuwe gevallen in één test. De typecheck faalde eerst op één regel in
  `boekwaarde.tsx`; na herstel slaagt hij.
- `scripts/architectuur.sh`: geen schendingen. `scripts/opslagcontrole.sh`: geslaagd.
- `scripts/vergelijk.sh 9813d63` op `loop-65`, 20 ondernemingen: alleen bij de vier banken veranderen bedragen, uitsluitend winst en
  boekwaarde. Bij de andere zestien, ook NN, Sampo, Tryg en Bank of America, verandert alleen het versienummer.
- Browserproef in de testomgeving met de vier banken: tegels en Herkomst als hierboven, op 390 en 1280 px geen horizontale overloop.

## Grenzen

- De lezer kent Engels, Zweeds en Spaans, zoals de vier banken schrijven. Een andere taal of tabelvorm houdt de grens van 07g, met de reden.
- Er is geen proef met een vijfde Europese bank. De verslagen van BNP Paribas, KBC, BBVA en Danske Bank zijn groter dan de 1 MB die de
  beschikbare ophaalroute toestaat. Dat andere banken herkend worden, is dus niet aangetoond.
- De boekwaarde blijft bij alle vier een bovengrens: een deel van het eigen vermogen is in de XBRL-relaties niet benoemd.
