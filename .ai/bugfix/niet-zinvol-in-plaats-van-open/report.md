# Bij verlies staat "open" waar "niet zinvol" hoort

**Status:** concept · [roadmap](../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
besluit Erwin op 30 december 2026: overal "niet zinvol", met het verliesbedrag in de reden

## Symptoom

Maakt een onderneming verlies, dan heeft koers / winst geen betekenis. Analyse zegt dat al: de uitkomst draagt
`niet_zinvol` met de reden "Over 2020 is er verlies per aandeel. Koers / winst is dan niet zinvol." Maar wat ik zie,
hangt af van de plek:

| Plek | Toont bij verlies |
|---|---|
| Grafiek op Koers en jaarwinst, Mijn aandelen, de bankkaart | "niet zinvol" |
| Tabel op Koers en jaarwinst | een streepje, met de reden |
| Cijferlijst van het gesprek en de pakkettekst | "open", met de reden |

Bij de twaalf aandelen zijn het over 5 jaar 18 cijfers in de cijferlijst:

- Koers en jaarwinst, 10: onder meer Shell (`SHELL.AS`) over 5 jaar, "Koers / winst aan het begin" op 29 december
  2021: open, "Over 2020 is er verlies per aandeel. Koers / winst is dan niet zinvol."
- Prijs door de jaren, 6: bij Sligro (`SLIGR.AS`) "Koers / winst 2020, op de winst over 2020" en "Koers / winst 2021,
  op de winst over 2020": open, "Verlies per aandeel. Koers / winst is dan niet zinvol." Ook bij Shell, Micron en
  Genuine Parts.
- Uitkering en kas, 2: bij Netflix (`NFLX.US`) "Uitgekeerd deel van de kas 2021": open, "De kas is nul of negatief.
  Een percentage is dan niet zinvol."

"Open" betekent in AIMM dat een bedrag onbekend is. Verlies is geen onbekende: het staat in het jaarverslag. De
specialist leest nu dat er een gegeven ontbreekt, terwijl vaststaat dat een waardering op winst hier niet past. En
de reden noemt het bedrag niet, zodat de omvang van het verlies bij het cijfer ontbreekt.

## Oorzaak

Analyse onderscheidt "niet zinvol" van "open", maar niet elke lezer volgt dat. De cijferlijst kent voor een cijfer
zonder getal alleen "open". De tabel op Koers en jaarwinst zet er met opzet een streepje
([koerscijfers.ts](../../../frontend/app/koerscijfers.ts): "niet zinvol staat bij de grafiek"). De reden schrijft
Analyse op vier plekken, telkens zonder het bedrag:
[koerswinst.py](../../../backend/aimm/analyse/koerswinst.py), [prijs.py](../../../backend/aimm/analyse/prijs.py),
de prijshistorie en [uitkering.py](../../../backend/aimm/analyse/uitkering.py). Alleen
[boekwaarde.py](../../../backend/aimm/analyse/boekwaarde.py) geeft het bedrag mee.

De soort: een uitkomst in woorden die Analyse vaststelt, wordt onderweg een ontbrekend cijfer.

## Gewenst gedrag

- **Zegt Analyse dat een verhouding niet zinvol is, dan toont elke plek "niet zinvol"**: kaart, tegel, grafiek,
  tabel, Mijn aandelen, pakkettekst, cijferlijst en openingsvraag. Nergens staat dan "open" en nergens alleen een
  streepje.
- **De reden noemt het bedrag dat de verhouding zinloos maakt**, met jaar, waarde en eenheid, zoals het in het
  jaarverslag staat of is berekend. Bij koers / winst is dat de winst per aandeel, bij het uitgekeerde deel van de
  kas de kas na leases en rente, bij koers / boekwaarde de boekwaarde. Het geldt bij verlies en bij precies nul.
- **Analyse schrijft het woord en de reden.** Geen lezer leidt "niet zinvol" zelf af uit een bedrag of teken.
- **Een cijfer dat van zo'n verhouding afhangt, blijft open** met dezelfde reden, zoals de verandering van koers /
  winst en de koersfactor. Dat is echt niet te bepalen.
- **Geen getal, grens of merk wijzigt.** Een cijfer dat om een andere reden open is, blijft "open" met zijn reden.
  Laagste, middelste en hoogste op Prijs door de jaren blijven gelijk.
- **Op 375 pixels breed** mag de tabel het streepje houden als "niet zinvol" er niet past, zolang het woord met de
  reden er direct bij staat. De bouwer toetst dat.
- Buiten dit herstel: een negatieve koers / winst tonen, en het winstrendement (winst gedeeld door koers) als nieuw
  cijfer. Dat laatste is een eigen stap.

## Acceptatie

Beproef op een proefdatabase met de leveringen uit de gedeelde broncache en dezelfde vastgelegde prijsgegevens als
de startversie (`main` bij de start van de bouw).

1. **Prijs** van Shell over 5 jaar, kaart Koers en jaarwinst: "Koers / winst aan het begin" op 29 december 2021 toont
   "niet zinvol" in de grafiek, in de tabel, in de pakkettekst en in de cijferlijst. De reden noemt de winst per
   aandeel over 2020 met haar bedrag en valuta. "Verandering koers / winst" blijft open met dezelfde reden.
2. **Prijs** van Sligro, kaart Prijs door de jaren: de koers / winst over 2020 en die van 2021 op de winst over 2020
   tonen "niet zinvol" met het verliesbedrag. Laagste, middelste en hoogste zijn gelijk aan de startversie.
3. **Prijs** van Netflix, kaart Uitkering en kas: het uitgekeerde deel van de kas over 2021 toont "niet zinvol" met
   het bedrag van de kas na leases en rente.
4. Alle 18 cijfers uit het symptoom tonen in de cijferlijst over 5 jaar "niet zinvol". Het bouwverslag noemt ze elk
   met aandeel, cijfer, bedrag en reden.
5. Alle andere cijfers van de twaalf aandelen op Verdienkracht en Prijs, over 5 en 10 jaar, zijn gelijk aan de
   startversie: getal, grens, status, merk en toelichting. Een cijfer dat om een andere reden open is, blijft "open".
6. **Mijn aandelen** toont dezelfde koers / winst en dezelfde woorden als op de startversie.
7. De lezers volgen Analyse: haal in een proefkopie van de uitkomst bij één van de 18 cijfers `niet zinvol` weg en
   zet het bij een cijfer dat om een andere reden open is. Het eerste toont dan "open", het tweede "niet zinvol",
   op elke plek. Een bouw die het woord uit het teken van de winst afleidt, zakt hierop.
8. Op 375 pixels breed is de kaart Koers en jaarwinst van Shell leesbaar: "niet zinvol" staat in de tabel, of het
   streepje staat er met het woord en de reden er direct bij.
