# Een later verslag maakt een onzekere winststijging schijnbaar zeker

## Symptoom

Bij Prijs kan de laatste winst 0,1% boven het gemiddelde lijken te liggen terwijl afronding ook een daling toelaat.
Dit is R4-F1 van AIMM #193, versie `71ac17c`. De proef is geconstrueerd.
De acceptatieproef vond dit verschil bij geen van de 32 onderzochte ondernemingen.

## Reproductie

1. Neem drie boekjaren met 100, 100,3 en 100,3 miljoen winst voor gewone aandeelhouders.
   Het eigen verslag over 2023 meldt 100 op hele miljoenen. De afrondingsmarge is 0,5 miljoen.
   De overige winsten staan op duizenden, met een marge van 0,0005 miljoen.
2. Laat de gemelde winst per aandeel over 2023 alleen uit het verslag over 2025 komen.
   Dat vermeldt voor 2023 ook 100 miljoen, nu op duizenden. Houd periode, valuta, activiteiten en status gelijk.
3. Vergelijk welke winstbron en marge Prijs gebruikt. De vergelijking in
   [aandeelhouders.py](../../../backend/aimm/normalisatie/ondernemingen/aandeelhouders.py)
   behandelt beide bronnen als gelijk. Daardoor kan de marge van het latere verslag blijven staan.
4. Met de latere marge geeft de [analyse](../../../backend/aimm/analyse/gemiddeldewinst.py) +0,0998%
   zonder voorbehoud over de richting. Met de oorspronkelijke marge geeft zij bij hetzelfde percentage
   `onbeslist`. Beide afzonderlijke stappen zijn op een kopie van deze versie nagegaan.

## Oorzaak en verwacht gedrag

De bronvergelijking houdt geen rekening met de afrondingsmarge van de winst.
Bij 100,5 miljoen in 2023 ligt het gemiddelde boven de laatste winst, bij 99,5 eronder.
De belegger moet kunnen zien dat de richting onzeker blijft.

## Controle op herstel

- Gebruik voor Prijs de marge van de winst uit het eigen verslag, bij ontbreken uit het volgende verslag.
  Herkomst toont de gebruikte bron. De tegel, Bekijk bedragen en het cijferpakket geven hetzelfde voorbehoud.
- Als ook het eigen verslag op duizenden rapporteert, blijft de stijging aantoonbaar.
- Controleer de bestaande uitkomsten van Shell, Sligro en kaart 11. Het winstbedrag zelf verandert in deze proef niet.
