# Bouwverslag 10 · Weerbaarheid

## Resultaat

Op **Verdienkracht** staat bij een reguliere onderneming onderaan de kaart "Kan het bedrijf een klap aan?".
Zij toont over alle beschikbare jaren tot tien hoeveel keer het resultaat de rente dekt en de kas wat binnen een jaar vervalt,
met het antwoord erboven, de kolom "stel" rechts en de grenzen in beeld. Op een telefoon staat er één regel per jaar.
**Bekijk bedragen** toont per jaar elk bedrag met **Herkomst**: welke posten zeker meetellen, welke alleen in de bovengrens en welke niet.
Het cijferpakket, de opdracht voor een specialist en **Bespreek deze kaart** gebruiken dezelfde uitkomsten.

## Waar de beslissingen staan

| Beslissing | Plaats |
|---|---|
| Welke standaardbegrippen financieel, uitgesloten of kas zijn | groep `ondernemingen.weerbaarheid` in `ifrs.json` en `us-gaap.json` |
| Rente, kas en grenzen per balans | `normalisatie/ondernemingen/rentelast.py`, `verplichtingen.py` en `weerbaarheid.py` |
| Dekking, oordeel, krapste jaar en "stel" | `analyse/weerbaarheid.py` |
| Beeld en tekst | `frontend/app/verdienkracht/weerbaarheid.tsx` |

`PUBLICATIEKEUZE` is 125 en `ANALYSEVERSIE` 33. AIMM werkt opgeslagen aandelen daardoor vanzelf bij, zonder bronvraag.

## Uitkomst van de acceptatieproeven

Doorgerekend met de leveringen in de gedeelde broncache. Bedragen in miljoenen.

| Proef | Uitkomst |
|---|---|
| Ahold Delhaize | 3,7 (2024) en 4,3 (2025); stel 3,2 na −26,1%. Kort hoogstens 13.134 en 12.591, totaal 2025 4.577–27.901, beide jaren onzeker |
| Shell, scherm op vijf jaar | 2020 verlies van 25.530 in beeld; stel "verlies"; kas 2020 onzeker, zie hieronder |
| Micron | 2023 verlies, kas 9.594 voldoende; 2026 937 keer; stel "verlies" |
| Disney 2026 | 6.679 tegenover 7.899–27.678: 0,24–0,85, tekort. Totaal minstens 47.886 |
| Iberdrola 2025 | 3.670 tegenover 12.248–16.857: 0,22–0,30, tekort |
| Air Liquide 2024 | ≈ 18,8 op betaalde rente |
| Ford 2025 | verlies na rente in de bedrijfslasten; 38.487 kas, tekort; 51.752 van de 57.302 leningen bij Ford Credit |
| LVMH | rente open met reden; kas 9.631 tegenover 13.823–32.465, tekort |
| Sligro | 2023 laagste ondergrens, minstens 0,9; stel minstens 0,8 (2019–2023), 2020 open bij beide genoemd |
| Alphabet en ASML 2025 | kas 126.843; ASML 13.322 inclusief 405,9 tegenover 1.682–4.176. Beide voldoende |

## Verschillen met de spec

- **Shell 2020.** De spec rekent met 41.677 handels- en overige schulden uit de SEC-balans. De app gebruikt het ESEF-jaarverslag over 2021,
  met 31 december 2020 als vergelijkend cijfer. Daar meldt `ifrs-full:TradeAndOtherCurrentPayables` 44.572
  (`21380068P1DRHMJ8KU70-2021-12-31-ESEF-GB-0`). De band is daardoor 16.899–61.471 en de dekking 0,52–1,88 in plaats van 0,54–1,88.
  De conclusie blijft onzeker. **Herkomst** noemt het verslag, de post en dat het een vergelijkend cijfer is.
- **Walmart.** De regel telt de afzonderlijke rente op leases bij de brutorente: 2.318 + 481. Dat geeft 10,7 (2026), 7,9 (2020) en stel 8,4.
  De tabel in de spec noemt 11,0, 8,0 en 8,7, met een kleiner bedrag uit de toelichting. De regeltekst is gevolgd.
- **ASML 2024.** De ESEF-verslagen over 2024 en 2025 melden 9.937,1 resultaat en 162,6 financieringslasten: minstens 61,1. De spec noemt 61,3.
  2024 blijft de laagste ondergrens.
- **Nauwere grenzen door XBRL-uitsplitsing.** Ford 2025: 59.322–106.666 in plaats van hoogstens 114.890. De rente van 1.453 is apart bewezen
  en uitgesloten delen zijn afgezonderd. Micron 2023: hoogstens 2.606 in plaats van 4.765. De conclusies zijn gelijk.

## Wat open blijft

- **Rentedekking.** TotalEnergies (2021–2025), Apple (2024–2026) en Nike melden geen bruikbare brutorente. LVMH heeft geen bedrijfsresultaat.
- **Kas.** Genuine Parts meldt vanaf 2019 alleen een totaal inclusief geblokkeerde kas.
- **Balans.** Shell 2019 en ASML 2019 hebben geen opgeslagen verslag met die balans. Bij Iberdrola 2021 ontbreken bruikbare rekenrelaties.
  Bij Ford is 2016–2018 kort niet uitgesplitst en sluit het totaal van 2019 niet.
- **NextEra** heeft in de cache geen verslagen; daar is de hele kaart open.

## Bewijs

- 22 ondernemingen genormaliseerd en geanalyseerd uit de broncache, over alle jaren.
- Opslagcontrole: 36 van 36 leveringen verwerkt. Architectuurcontrole: geen schendingen. Typecontrole: goed. De 319 bestaande tests slagen.
- Eén nieuwe test met vijf gevallen, `test_weerbaarheid.py`: een post die financiering kan bevatten bewijst nooit een tekort of overschot.
- Browserproef in de eigen testomgeving met 13 ondernemingen, op 1100, 800 (donker) en 390 pixels breed. Bij Shell geeft de keuze voor 5 of 10 jaar
  dezelfde kaart. Het cijferpakket van Ahold Delhaize en de opdracht voor een specialist bevatten de kaart.
- Niet geprobeerd: een echt antwoord van een specialist over deze kaart.

`docs/roadmap.md`, `docs/ontwerp/design.md` en de README zijn bijgewerkt.
