# Bouwverslag: dividend aan de eigen aandeelhouders

## Resultaat

Meldt de kasstroom alleen het totale dividend, dan rekent AIMM het zonder grens aan de eigen aandeelhouders toe als het
vermogensverloop het volledig bij de moeder verdeelt (A) of als de betaling exact aansluit op toegekend en te betalen dividend (B).
Geen dividendbedrag wijzigt; alleen de grens vervalt.

| | Dividend | Kas min uitkering | Deel van de kas |
|---|---|---|---|
| Genuine Parts 2021–2025 (B) | 465,6 · 495,9 · 526,7 · 554,9 · 563,8 mln USD | 2024 −21, 2025 −143 mln USD | 86% |
| ASML 2021–2025 (A) | 1.368,3 · 2.559,8 · 2.348,3 · 2.452,9 · 2.550,3 mln EUR | 2021–2023 hoogstens 38, 23, 264 mln EUR | 31% in 2024, 74% in 2025, samen 55% |
| Sligro 2022–2024 (A) | 13 · 24 · 13 mln EUR | 2022 en 2024 hoogstens −8 en −4 mln EUR | inkoop open |

Onder de conclusie op de kaart, zonder openklappen:

> **2024** · Het tekort van 21 miljoen USD gaat ervan uit dat de dividendschuld aan het begin van het jaar, 133 miljoen USD, volledig
> aan de eigen aandeelhouders toekwam. Klopt dat niet, dan kan het tekort wegvallen.
>
> **2025** · Het tekort van 143 miljoen USD gaat ervan uit dat de dividendschuld aan het begin van het jaar, 134 miljoen USD, volledig
> aan de eigen aandeelhouders toekwam. Klopt dat niet, dan kan het tekort alleen kleiner worden: ook dan blijft minstens 8,6 miljoen USD over.

De tegel en de tabelregel Uitkeringsrendement noemen de aanname in één korte regel. Herkomst toont bij Genuine Parts 2025
134.355, 572.778 en 143.291 duizend USD en bij ASML 2025 de 2.550,3 mln EUR bij de ingehouden winst.

## Waar de keuzes vallen

- **Normalisatie**, `ondernemingen/uitkering.py`: `_verdeling` (A) en `_aansluiting` (B), na de bestaande regels. B legt de twee
  boekjaren en de beginschuld vast als `aanname`. De begrippen staan in beide koppeltabellen onder `dividend_verloop`.
- **Analyse**: `uitkering.py` rekent bij een tekort uit wat overblijft als de hele beginschuld naar de minderheid ging.
  `uitkeringskaart.py` maakt daar het voorbehoud van. De bestaande rekenregels zijn gelijk gebleven.
- **Rapportage** toont dat voorbehoud ook bij het verschil in de tabel en in de cijferlijst van het gesprek.
- `PUBLICATIEKEUZE` en `ANALYSEVERSIE` zijn verhoogd, zodat opgeslagen cijfers opnieuw worden verwerkt.

Strenger uitgelegd dan de spec letterlijk zegt, telkens ten gunste van de bovengrens:

- Meldt de kasstroom apart een minderheidsdividend dat de bestaande regels niet konden plaatsen, dan gelden A en B niet.
- Ook een uitkering aan de minderheid onder een eigen standaardbegrip telt als minderheidsdividend.
- Bij B mag het totaal in het verloop in geen van beide jaren afwijken van het bedrag van de moeder.
- Zonder minderheidskolom faalt A zodra het verslag ergens een standaardbegrip voor een minderheidsbelang uit de koppeltabel gebruikt.

## Bewijs

Invoer: alle 41 leveringen van de standaardlijst en het register in de gedeelde broncache. Route: `normalisatie.normaliseer`, en voor de
kaart `analyse.analyseer` en `uitkeringskaart`, vóór en na de wijziging.

- **Alleen de grens vervalt.** Geen dividendbedrag en geen inkoop verschilt. Gewijzigd: Genuine Parts 2012–2025 (B), ASML 2019–2025,
  Sligro 2022–2024 en Walmart 2012–2019 (A). Samsung, Alphabet, Shell, Ahold Delhaize en Nike zijn gelijk, met hun reden en herkomst.
- **Eerste misser, op de echte leveringen.** Te betalen dividend van Genuine Parts eind 2024 plus 1 duizend USD: 2024 en 2025 zijn weer
  een bovengrens, 2021–2023 blijven vast. ASML met een bedrag bij het minderheidsbelang in 2025: alleen 2025 is weer een bovengrens.
- **Blijvende test** in `backend/tests/test_uitkering.py`: deze gevallen en 10 + 50 − 8 = 52 met 2 voor de minderheid in het vorige jaar.
- `architectuur.sh` en de typecontrole van de frontend vonden niets. Van de tests voor uitkering, prijs en kapitaalallocatie slaagden er
  226; één test in `test_prijs.py` vraagt een database die deze losse proef niet had.

## Grenzen

- Walmart staat niet in de spec. De regel geldt voor elke onderneming en het verslag voldoet aan A. De gewijzigde jaren zijn 2012–2019.
- Het uitkeringsrendement is niet met de koersen van 30 december 2026 nagerekend, en de kaart is niet in de browser bekeken.
  De tekst van tegel en tabelregel is met een aangenomen beurswaarde gecontroleerd.
- Een minderheid die het verslag alleen onder een eigen begrip meldt, herkent AIMM niet altijd. Bij B noemt de aanname dat risico voor de beginschuld.
