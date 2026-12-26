# Bouwverslag 14 · Economische waarde en prijsoordeel

## Resultaat

Op **Prijs** staat bij een reguliere onderneming de kaart "Is de koers verdedigbaar?". De belegger ziet welke operationele marge de koers vraagt naast
de eigen boekjaren, de waarde per aandeel in vier paden, de financiering per pad, het effect van minder concurrentievoordeel en van een andere schuld.
Eronder legt de belegger een eigen prijsoordeel vast. Koers, aandelen, omzet, kas en rente staan al ingevuld; schuld en aannames vult de belegger zelf in.
Elke wijziging rekent door. **Bewaar** voegt een berekening toe die met haar grondslag te heropenen is.

## Waar de beslissingen staan

| Beslissing | Plaats |
|---|---|
| Waarde, financiering, eindfase, vereiste marge, geldigheid van het oordeel | `analyse/waardering.py` |
| Momentopname van koers, aandelen en jaarcijfers | `analyse/waarderingsbasis.py` |
| Bewaarde berekeningen per ISIN en notering, alleen toevoegen | `Waarderingen` in `opslag.py` |
| Controle van invoer en grondslag, routes | `app.py` |
| Invoer lezen, tonen en bewaren | `frontend/app/waardering/` |
| Vorm voor aanname naast feit | `docs/ontwerp/design.md` |

## Bewijs

Gerekend in de app met de vaste invoer uit de spec, koersen van 24 december 2026.

| Proef | Uitkomst |
|---|---|
| Vier paden | €19,87, €26,91, €31,87 en €40,05 |
| Vereiste marge, interval 0–10% | 4,2152884%, boven 3,84% (2025) en onder 4,39% (2021) |
| Jaar 1 en eindfase van de basis | omzet 94.199,04, winst 2.084,67, uitkering 1.707,88; duurzame winst 2.305,98, eindwaarde 30.926,619 |
| Positief pad, jaar 1 | herinvestering 960,46, uitkering 1.609,06; aandeel 36,2% in jaar 5, daarna 16,7% |
| Andere schuld 18.403 en 57,72% | 8,55% kapitaalkosten, €29,53 en 4,44% marge, boven 2021 |
| Alleen de koers naar €30 of €500 | marge 3,63% of "Geen oplossing"; de vier waarden blijven |
| Nieuw rendement gelijk aan de kapitaalkosten | €29,79 |
| Eenmalige uitgave 5.500 in jaar 1 | kas −187,12, basis open, positief blijft €40,05 |
| Eenmalige uitgave 2.000 in jaar 1 | kas 3.312,88 onder de buffer, €29,78 voorwaardelijk |
| Duurzame groei gelijk aan de kapitaalkosten | geen eindwaarde, met reden; andere paden blijven |
| Bewaren, herladen, koers wijzigen | uitkomst, oordeel en onderbouwing terug; daarna "Nog te bevestigen" |
| Berekening op een koers van €35,10 van 17 december | blijft staan met oud → nieuw; de knop rekent met €36,52. De oude grondslag is hiervoor nagemaakt |
| Shell Amsterdam | begint leeg; zonder wisselkoers alleen USD-waarden met reden, met 1,07054 USD per EUR ook in EUR |
| ING | geen kaart |
| 375 px | geen schuivende pagina |

Een losse narekening buiten de rekenkern gaf dezelfde spec-uitkomsten. De hele backendtest (377), de typecontrole en de architectuurcontrole slagen.
Nieuw is `test_waardering.py` met vier tests: de proef, tekorten, geld uit aandelen en de geldigheid van een oordeel.

## Hersteld na een bericht tijdens de bouw

Beide fouten lieten geld in de jaarbrug los van zijn tegenpost.

| Fout | Nu |
|---|---|
| Een buffertekort in het laatste jaar verdween bij de eindfase: uitgaven van 3.000 en 5.000 gaven beide €30,41 | Het tekort gaat van de eerste uitkering erna af: €29,63 bij 3.000. Bij 5.000 dekt die uitkering het niet; de waarde blijft open. Met zeven jaren rekent dit door. Geldt ook voor de vereiste marge |
| Emissie of teruggetelde aandelenbeloning zonder aandelen verhoogde de waarde | Een emissie vraagt een emissieprijs, waaruit de aandelen volgen. Beloning vraagt uitgegeven aandelen in hetzelfde jaar. Anders blijft het pad open met de reden. Uitgeven en inkopen tegen dezelfde prijs geeft weer €31,87 |

## Keuzes

- Een leeg pad volgt de kolom "Alle paden", niet de basis. Een schok in de basis raakt de andere paden dus niet.
- Een duurzame groei boven de risicovrije rente geeft geen eindwaarde, dezelfde grens als in 13.
- Zijn er andere aanspraken op de winst, of is dat niet vastgesteld, dan blijft de waarde open.
- Een rekenproef draagt geen oordeel goedkoop, fair of duur. "Onzeker" mag altijd, met een reden.
- De vereiste marge is alleen gezocht in het gekozen interval, in honderd stappen. Twee oplossingen binnen één stap vallen niet op.

## Wat open blijft

- De kaart zit niet in het cijferpakket en is niet met **Bespreek deze kaart** te gebruiken. De spec vraagt dit niet.
- Een andere schuld past de bèta aan via de ingevulde verhouding. AIMM toont schuld ÷ beurswaarde ter controle, maar kiest de verhouding niet zelf.
- Kredietvoorwaarden zijn niet getoetst; de kaart zegt dat.
