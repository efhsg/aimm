# Verslag beginposities uit een portefeuilleoverzicht

## Resultaat

**CSV importeren** leest één portefeuilleoverzicht van DEGIRO of ING, los of samen met de gewone exports. Per aandeel staat er een beginpositie met datum,
dat de stand aansluit op de boekingen, of wat niet is overgenomen. Bij DEGIRO vult de belegger de dag eenmaal in, ING noemt haar zelf.

## Keuzes

- **Normalisatie** leest posities: [degiro.py](../../../backend/aimm/normalisatie/lezers/degiro.py) en [ing.py](../../../backend/aimm/normalisatie/lezers/ing.py). Koers en waarde gaan niet mee.
  Van ING wordt alleen de tabel gelezen, niet de persoonlijke regels erboven. Het rekeningnummer is dus ook geen rekeningkenmerk; de belegger bevestigt de rekening.
- **Analyse beslist** in `_met_beginstand` ([bronimport.py](../../../backend/aimm/analyse/bronimport.py)). Zij beoordeelt eerst de transacties zonder het overzicht.
  Komen de boekingen dan al op de stand uit, ook door aankopen uit dezelfde import, dan blijft de historie gelden. Anders volgt een beginpositie via de bestaande regel voor handmatige beginposities.
- **Geen onterechte nul.** Een onleesbaar of dubbel genoemd aantal laat de stand open. Transacties van dat aandeel wachten, tenzij er al stukken op deze rekening zijn geboekt of de belegger de beginpositie zelf opgeeft.
- **Niet overgenomen standen** worden niet bewaard. Bevestigen vraagt er een vinkje voor; opnieuw aanbieden kan altijd.
- Een handmatige beginpositie in dezelfde import gaat voor het overzicht.
- Twee beginbestanden, een ontbrekende dag of een dag na de peildatum of vandaag houden de import tegen bij Bestanden.

## Bewijs

Backendversies: `cd backend; sha256sum aimm/analyse/{__init__,bronimport}.py aimm/app.py aimm/normalisatie/{__init__,lezers/{degiro,ing}}.py | sha256sum`.
De proeven hieronder zijn op `b584d5212b0d375b`. Daarna wijzigde alleen de tekst bij een al bestaande latere beginpositie (`43eb2e8f2ca43cd7`).

**Echte overzichten, door de monitor** via `controleer_import` en `bevestig_import`, teruggedraaid. Alle zes overzichten van eind 2024, 2025 en 2026 gaven per ISIN exact de juiste aantallen in voorstel en opslag.
Samen met de drie DEGIRO- of zes ING-exports klopten alle bewezen standen van eind 2025 en 2026, in beide volgordes. Alleen verwachte overboekingen bleven onzeker. Herimport gaf nul nieuwe boekingen. Dit is geen browserproef.

**Browser, fictieve boekingen**, Chromium op de eigen testomgeving:

| Proef | Uitkomst |
|---|---|
| Acceptatie 1, DEGIRO: ASML 5, Ahold 3, Shell 10 en een kasregel, met verkoop van 2 ASML in 2025 | Zonder dag, en met peildatum 30 juni 2024, gaat de import niet verder. Daarna begin 5 en 3, eind 2025 3 en 3. Shell sluit aan |
| Na opslag | 3, 3 en 10 stuks. Shell heeft één boeking en is in bezit vanaf 1 maart 2024. Elke beginpositie noemt bestand en regel |
| Herimport | Drie keer “sluit aan”, geen nieuwe gegevens |
| Acceptatie 2, ING op 390 px: `1.250` en een gelijknamige regel met streepjes | Eén beginpositie van 1.250 op 31 december 2024. Niets schuift zijwaarts. Na annuleren bestaat er geen ING-rekening |
| Na opslag opnieuw, met `1.300` | 1.250 blijft staan; het scherm noemt beide aantallen |

Geen van beide proeven opende vanzelf transacties.

**In Analyse nagerekend:** `1.500` bij DEGIRO (de waarde van de positie beslist, anders open), dubbel ISIN, fout ISIN, aandeel zonder notering, een latere beginpositie, een afwijkende historie en handmatige invoer ernaast.
Dit vond de verkeerde datum bij een latere beginpositie; die is hersteld en opnieuw getoetst.

`test_bronimport.py`, `test_bezit.py` en `test_aandelen.py` slagen (17), net als de typecontrole en de architectuurcontrole. De volledige testreeks is niet gedraaid.
Er zijn twee tests bij: voor een dubbele of onterechte beginstand, en voor het ING-recht en de persoonlijke kopgegevens.

## Open

- ING-regels met een ander type dan Aandelen worden niet overgenomen en staan als open punt in beeld. De bronproef kent alleen Aandelen.
- Verwijdert de belegger een ingelezen beginpositie en biedt hij het overzicht opnieuw aan, dan stelt AIMM haar weer voor. Een verwijderde transactie blijft wel weg.
- De bestandsnaam staat bij de boeking, zoals bij andere imports. Bevat die een rekeningnummer, dan staat dat daar ook.
- In de testomgeving staan de fictieve rekeningen DEGIRO · Proef en ING · Proef nog. Gebruik voor een nieuwe proef een andere rekeningnaam.
