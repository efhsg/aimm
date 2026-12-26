# Shells lange koerslijn is nog niet met een vers FIRDS-antwoord bevestigd

## Symptoom en bronproef

[07k](../../features/.archive/07k-koers-over-een-isin-wissel/spec.md) belooft dat de koerslijn van Shell Amsterdam doorloopt
over de ISIN-wissel van 31 januari 2022. Bij de acceptatie van AIMM #232 op 27 december 2026 was dat niet te zien.

- ESMA FIRDS vulde zijn index opnieuw. Om 00:25 en 00:27 uur gaf het voor Shell geen enkele regel op XAMS.
- Het opgeslagen FIRDS-antwoord van Shell bevat de handelsdagen van `GB00B03MLX29` en `GB00B03MM408`, maar geen
  namen. Het veld `gnr_full_name` vraagt AIMM pas sinds 07k op.
- Zonder namen koppelt AIMM de soorten A en B niet aan hun ISIN. De lijn begint dan op 31 januari 2022 bij
  22,57 EUR, met +102,9%. De kaart zegt dat FIRDS bij beide ISIN's geen naam geeft.

Met de namen `ROYAL DUTCH SHELLA` en `ROYAL DUTCH SHELLB` klopt elke periode uit de spec: 10 jaar vanaf
27 december 2016 (26,04 EUR, +75,9%), 5 jaar vanaf 24 december 2021 (19,438 EUR, +135,6%) en Alles vanaf
20 juli 2005 (25,40 EUR, +80,3%). Die namen komen uit een eerdere opvraag op 26 december 2026 en zijn in de
proef nagebootst. Een gewone opvraag heeft ze nog niet bevestigd.

De regel hangt van die namen af: zij moeten even lang zijn en op precies één letter verschillen. Geeft FIRDS op
XAMS andere namen, dan blijft Shell afgekapt en is de hoofdbelofte van 07k niet waargemaakt.

## Gewenst gedrag

Met een volledig FIRDS-antwoord en na eenmaal **Opnieuw ophalen** op Verdienkracht toont Shell Amsterdam de
doorlopende lijn uit de spec, zonder nagebootste gegevens.

Lukt dat niet door de namen bij FIRDS, dan is een ander bewijs nodig dat elke soort bij haar ISIN hoort. Dat bewijs
is generiek en komt uit een publieke bron; er komt geen regel of lijst voor Shell. Zolang het ontbreekt, blijft de
lijn afgekapt met de reden erbij.

## Acceptatie

1. FIRDS levert voor `GB00BP6MXD84`, `GB00B03MLX29` en `GB00B03MM408` weer regels op XAMS, met naam.
2. Kies bij Shell Amsterdam **Opnieuw ophalen** op Verdienkracht en open daarna **Prijs**.
3. **10 jaar** begint op 27 december 2016 bij 26,04 EUR; de regel “Kortere reeks” is weg. **5 jaar** begint op
   24 december 2021. **Alles** begint op 20 juli 2005. Bij een latere laatste koers schuiven begin en percentage mee.
4. De tekst onder de grafiek is die uit [Weergave](../../features/.archive/07k-koers-over-een-isin-wissel/spec.md#weergave)
   van de spec. **3 jaar** en **1 jaar** zijn gelijk gebleven.
5. Blijft de lijn afgekapt, dan noemt de kaart de reden en volgt een herstel volgens Gewenst gedrag.
