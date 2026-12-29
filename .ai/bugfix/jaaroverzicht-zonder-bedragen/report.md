# De toelichting bij een open cijfer noemt "miljoenen undefined" en een lijst zonder bedragen

## Symptoom

Op **Verdienkracht** staat bij Sligro (`SLIGR.AS`) het kerncijfer *Kas na leases en rente / groepswinst* op
"Ontbreekt · Geen vergelijkbare jaren." Haalt een antwoord in de dialoog dat cijfer aan, dan staat in de
toelichting onder *Gebruikte cijfers*:

> Voorbehoud · Som van de kas gedeeld door de som van de groepswinst over de jaren die meetellen. Kas na leases en
> rente tegenover groepswinst per jaar in miljoenen undefined. 2020: niet in beeld. 2021: niet in beeld. 2022: niet
> in beeld. 2023: niet in beeld. 2024: niet in beeld.

Gemeten op 29 december 2026 op de live versie, bij alle twaalf aandelen over 5 en 10 jaar, in elke zichtbare
tekst en elk kenmerk van een cijfer:

| Aandeel | Periode | Toelichting bij dit kerncijfer |
|---|---|---|
| Sligro (`SLIGR.AS`) | 5 en 10 jaar | "miljoenen undefined", elk jaar "niet in beeld" |
| Micron (`MU.US`) | 5 jaar | "miljoenen undefined", elk jaar "niet in beeld" |
| Micron (`MU.US`) | 10 jaar | "miljoenen USD", maar ook hier elk jaar "niet in beeld" |
| De andere tien | 5 en 10 jaar | geen "undefined" |

Er is geen bedrag fout. De tekst staat niet op de kaart, niet in het cijferpakket en gaat niet naar het model.

## Oorzaak

[`kasPerWinst`](../../../frontend/app/verdienkracht/kerncijfers.tsx) maakt één tekst per jaar, `perJaarTekst`, die
het kleine verloop in de tegel beschrijft. De tegel tekent dat verloop alleen als er punten zijn. De toelichting
neemt de tekst altijd over, ook als geen enkel jaar een bedrag heeft. Zij beschrijft dan een beeld dat er niet is.

Zonder vergelijkbare jaren levert Analyse terecht geen valuta: er is niets om in een valuta uit te drukken. De
tekst vult die toch in en wordt "undefined". Bij Micron over 10 jaar is er wel een valuta, omdat jaren met alleen
een bovengrens meetellen in de som. Dezelfde tekst is daar even leeg.

Een andere valuta of een streepje invullen herstelt dus alleen het woord, niet de oorzaak.

## Gewenst gedrag

- De toelichting noemt de bedragen per jaar alleen als minstens één jaar een bedrag heeft. Heeft geen enkel jaar
  een bedrag, dan vervalt de hele jaarzin met zijn eenheid.
- De reden dat het cijfer openblijft, "Geen vergelijkbare jaren.", blijft in de toelichting staan. Dat geldt ook
  voor de uitleg hoe het cijfer wordt berekend.
- Heeft minstens één jaar een bedrag, dan blijft de toelichting letterlijk gelijk. Jaren zonder bedrag heten daar
  nog steeds "niet in beeld".
- Rapportage beslist dit, want het gaat om de beschrijving van haar eigen beeld. De uitkomst van Analyse wijzigt
  niet, en er komt geen vervangende valuta.
- Geen bedrag, status, kaart, cijferpakket of vergelijking van twee aandelen verandert.

Erbuiten valt de toelichting die al in een eerder gesprek is vastgelegd.

## Acceptatie

Te bewijzen met de leveringen in de gedeelde broncache, op **Verdienkracht**. De toelichting is te lezen in de
dialoog, bij het cijfer onder *Gebruikte cijfers* of in de lijst met alle vastgelegde cijfers.

- [ ] Sligro over 5 en over 10 jaar: de toelichting bij *Kas na leases en rente / groepswinst* noemt "Geen
      vergelijkbare jaren." en hoe het cijfer wordt berekend. "undefined" en "niet in beeld" staan er niet.
- [ ] Micron over 5 jaar: hetzelfde.
- [ ] Het geval dat misgaat als alleen het woord is hersteld, Micron over 10 jaar: de toelichting houdt
      "15.184 tegenover 28.296 miljoen USD" en de zin over 343 miljoen USD aan ontvangsten. De lijst met tien keer
      "niet in beeld" is weg.
- [ ] Ahold Delhaize (`AD.AS`) over 5 en 10 jaar: de toelichting bij dit cijfer is letterlijk gelijk aan die van de
      startversie, met de bedragen per jaar.
- [ ] De tegels van Sligro en Micron en hun cijferpakket over 5 en 10 jaar zijn gelijk aan die van de startversie.
