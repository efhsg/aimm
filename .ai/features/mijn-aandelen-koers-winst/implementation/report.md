# Verslag: koers / winst in Mijn aandelen

## Resultaat

In de lijst staat naast het gemiddeld rendement koers / winst op de laatste jaarwinst, met het boekjaar en sorteerbaar. De kolom Koers is weg;
de slotkoers staat achter ⋮, met daaronder koers / winst op de laatste en op de gemiddelde winst. Een rendement met voorbehoud heeft de
waarschuwingskleur en een sterretje, ook in Per sector en op de telefoon. Tijdens het bijwerken volgt de lijst vanzelf de uitkomst van Prijs.

## Keuzes

- **Eén indicator.** `prijsindicator` in [analyse](../../../../backend/aimm/analyse/__init__.py) neemt koers / winst, koersdag, reden en gemiddelde
  over uit de opgeslagen uitkomst van Prijs en rekent niets. Zij telt alleen als die uitkomst bij de koers en jaarcijfers van nu past
  (`_opgeslagen_prijs`). Het scherm rondt het gemiddelde af met dezelfde functies als Prijs.
- **Weten wanneer de aanvulling klaar is.** De koers komt eerst binnen, daarna splitsingen, wisselkoers en ESMA FIRDS. De applicatie houdt bij
  welke noteringen nog worden aangevuld en `GET …/standen` meldt dat als `aanvullen`. Zolang dat geldt, leest het scherm de standen opnieuw.
- **Nieuwe jaarcijfers.** Past de uitkomst na het bijwerken niet meer, dan vraagt het scherm die notering nog eens om haar koers / winst.
- **Lezen op een drukke server.** De bestaande herhaling begon na vijf seconden een nieuwe lezing, ook als de vorige nog liep, en brak die
  dan af. In de proef kwam daardoor lang geen uitkomst binnen. De herhaling wacht nu op het antwoord.
- **Kolombreedtes.** De getalkolommen zijn iets breder dan in het schermontwerp: “100,0%” en “1.254,3” braken daarin af. Dat gaat van Beslissing af.

## Bewijs

Eigen testomgeving op 28 december 2026, met de twaalf aandelen van de bronproef uit de broncache en echte opvragen bij EODHD. Shell is hier de
notering in Londen. Alles gemeten in Chromium.

| Proef | Uitkomst |
|---|---|
| Alle koersen aan de beurt | Oude getallen blijven staan, dan per aandeel “bezig met bijwerken”, daarna alle twaalf getallen zonder herladen, in ongeveer 30 seconden |
| Lijst op 1280 × 800 | Elke rij 44 px, alleen Sligro met een signaal 58 px. De cijfers van alle rendementen eindigen op dezelfde pixel. Vijf sterretjes: Genuine Parts, Nike, Shell, TotalEnergies en Walt Disney |
| Boekjaren | Sligro 2024; Micron, Nike en Walt Disney 2026; de andere acht 2025 |
| Netflix naast Prijs | 25,9 op de koers van 24 december in beide |
| TotalEnergies zonder wisselkoers van 28 december (uit het opgeslagen bestand gehaald) | 14,6 in lijst en Prijs. Achter ⋮: slotkoers van 28 december, en “Berekend op 24 december 2026; voor 28 december 2026 ontbreekt nog de wisselkoers.” |
| Sorteren, omkeren, herladen | Oplopend van Micron 10,2 tot Genuine Parts 254,3, Ahold Delhaize vóór TotalEnergies; daarna omgekeerd; de volgorde staat er na herladen nog |
| Achter ⋮ | Genuine Parts 254,3 en ≈ 19,0; Sligro 17,4 en ≈ 110; Bank of America zonder zin over het gemiddelde |
| Notering die EODHD niet kent | “nog geen koers”, onderaan in beide richtingen; achter ⋮ “Er is nog geen slotkoers opgehaald.” |
| Nike met een ingevoerd verlies per aandeel | “niet zinvol”, onderaan in beide richtingen; achter ⋮ “Over 2026 is er verlies per aandeel. Koers / winst is dan niet zinvol.” |
| Nieuwe ophaaltijd van de jaarcijfers van Netflix terwijl de lijst openstaat | Eén extra opvraag; binnen een seconde staat 25,9 er weer |
| Per sector en 390 px | Ticker en koers als voorheen, met sterretje. “Filter en sorteer” biedt koers / winst niet aan; de regel zegt “op naam” |
| Langste teksten | “2025 · staat niet vast”, “2021–2022 en 2025”, “Houden · buiten je grens”, “−12,3%” en “1.254,3” passen op één regel |
| Browser breekt zes koersopvragen af | Geen notering blijft op `aanvullen` staan |

`sh scripts/check.sh` (484 tests) en `sh scripts/architectuur.sh` zijn groen op de eerste bouw. Er is geen test bijgekomen: dit gedrag is op het scherm te zien.

## Herstel na review 1

- **R1-F1, het venster achter ⋮ verdween.** De aanname: een rij en haar groep houden tijdens het lezen hun plaats. Zij besliste op twee plekken. De groep kreeg
  haar identiteit van het eerste aandeel, in de tabel en in de blokken van Per sector en de telefoon. En het venster stond in de rij zelf, terwijl
  de browser een geopend venster sluit zodra zijn rij in de pagina verhuist. Met alleen een vaste groepssleutel gingen de vensters van Bank of
  America en Genuine Parts nog dicht. Nu heeft de groep haar kop als sleutel ([aandelenlijst.tsx](../../../../frontend/app/aandelenlijst.tsx)) en staat het venster
  buiten de lijst ([aandeelmenu.tsx](../../../../frontend/app/aandeelmenu.tsx)).
- **R1-F2, de koersdag ontbrak bij alleen een gemiddelde.** De aanname: alleen koers / winst op de laatste jaarwinst kan op een eerdere koersdag
  rusten. De toelichting neemt nu de koersdag van de verhouding die er staat ([aandelenstand.tsx](../../../../frontend/app/aandelenstand.tsx)).
  Prijs zelf noemt in dat geval al de koersdag.

| Proef in Chromium | Uitkomst |
|---|---|
| Gesorteerd op koers / winst, uitkomst van Micron vertraagd; Micron vervangt daarna Bank of America als eerste rij | Het geopende venster van Bank of America, van Genuine Parts en van Micron zelf blijft open bij hetzelfde aandeel. Bij Micron wordt “Bezig met bijwerken.” vanzelf 10,2. Escape geeft de focus terug aan ⋮ |
| TotalEnergies met een ingevoerd verlies over 2025 en zonder wisselkoers van 28 december | “Over 2025 is er verlies per aandeel. Koers / winst is dan niet zinvol. De koers is ≈ 11,0 keer de gemiddelde winst over 2021–2025.” en “Berekend op 24 december 2026; voor 28 december 2026 ontbreekt nog de wisselkoers.” |
| Nike (verlies) en Shell, zonder eerdere koersdag | Geen zin over een andere koersdag |

## Grenzen

- Verhuist een aandeel bij sorteren op rendement naar een andere groep, zoals wanneer zijn eerste jaarcijfers binnenkomen, dan sluit zijn venster nog wel.

- ASML (49,4), Shell (16,4) en Sligro (17,4) wijken iets af van de bronproef. Bij ASML en Sligro stond er een nieuwere slotkoers, van 28 december;
  bij Shell gaat het om de notering in Londen in plaats van Amsterdam.
- Is ESMA FIRDS traag, dan blijft “bezig met bijwerken” zolang staan bij een aandeel zonder getal, ook als de reden al vaststaat.
- Het lezen van alle standen duurt in de testomgeving ongeveer 1,5 seconde; het nalopen van Prijs is daarvan een halve seconde.
- Tussen 1000 en 1280 px breken namen en industrieën over meer regels, zoals voorheen.
