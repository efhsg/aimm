# Weerbaarheid mist een zeker tekort na saldering

## Symptoom

Bij 50 miljoen kas en een kortlopende schuld van 100 miljoen min 40 miljoen verrekenbare activa
toont **Verdienkracht → Kan het bedrijf een klap aan?** een onzekere dekking van minstens 0,83 keer.
Zelfs na de volledige aftrek resteert 60 miljoen schuld. Er ontbreekt dus zeker 10 miljoen.

Dit is het open punt R6-F1 uit AIMM #191, na het [herstel van R5](../../features/.archive/10-weerbaarheid/report.md#herstel-van-r5).
Het gaat om een gereproduceerd rekenvoorbeeld. Van de 182 onderzochte boekjaren bij 22 ondernemingen
is geen verkeerd oordeel door deze fout bekend.

## Reproductie

Op de uitgebrachte versie van 25 december 2026 geeft het bestaande voorbeeld
`test_een_saldo_telt_nooit_voor_meer_dan_zijn_uitkomst` in
[de bronproef voor saldering](../../../backend/tests/test_weerbaarheid.py) de invoer.

1. Neem het brede anker `ifrs-full:CurrentFinancialLiabilities`. Het eigen subtotaal is de enige verplichting.
   De rekenrelaties bewijzen 100 kortlopende leningen met gewicht +1 en 40 financiële activa met gewicht −1.
2. Bepaal de grenzen voor kort en totaal. Beide geven nu alleen een maximum van 60.
3. Vergelijk met 50 kas in plaats van 80. De analyse geeft ‘onzeker’. Bij 80 geeft zij terecht ‘overschot’.

## Oorzaak

De [verdeling van verplichtingen](../../../backend/aimm/normalisatie/ondernemingen/verplichtingen.py)
behoudt bij een onbekende samenstelling met een aftrekpost alleen het saldo als maximum.
Daardoor gaat ook het deel verloren dat zelfs na volledige aftrek zeker financiering blijft.

## Gewenst gedrag en controle

- Bij deze sluitende uitsplitsing zijn kort en totaal beide 60. Bij 50 kas is de dekking 0,83 keer met een tekort van 10.
  Bij 60 is de dekking precies 1 en bij 80 is er een overschot. Herkomst maakt de aftrek controleerbaar.
- Bewaar onzekerheid waar de samenstelling ook na de aftrek ruimte laat voor meerdere uitkomsten.
  Een gemengd saldo bewijst op zichzelf geen financiering.
- Vergelijk met de opgeslagen leveringen, in het bijzonder Netflix. Onderbouw een veranderd oordeel met de bronposten.
