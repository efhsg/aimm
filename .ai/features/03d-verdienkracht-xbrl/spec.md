# Stap 3d — Verdienkracht van reguliere ondernemingen uit XBRL

**Status:** concept

## Resultaat

Hoeveel houdt de onderneming operationeel over van elke 100 omzet?
In **Verdienkracht** ziet de belegger de operationele marge over maximaal
vijf boekjaren. Via **Bekijk bedragen** kan hij de omzet en het bedrijfsresultaat
herleiden tot de geconsolideerde jaarrekening. Ontbreekt een passend bedrag,
dan ziet hij de reden en blijft het andere bedrag zichtbaar.

## Van publicatie naar jaarcijfers

Gebruik ESEF/XBRL voor Europese en SEC/XBRL voor Amerikaanse verslaggeving.
Vervang de financiële jaarcijfers uit EODHD voor reguliere ondernemingen.
Behoud de bestaande margeberekening en de [gedeelde jaarreeks van 03a](../.archive/03a-gemeenschappelijke-jaarcijfers/spec.md).

Normalisatie selecteert per boekjaar alleen rechtstreeks gerapporteerde
bedragen die passen bij de [economische definities van omzet en bedrijfsresultaat](../../../docs/theorie/ondernemingen/doel-en-gegevens.md).
Gebruik de nieuwste geconsolideerde publicatie voor dat jaar, inclusief
herziene vergelijkingscijfers. Houd beide bedragen binnen dezelfde publicatie,
periode, valuta en verslaggevingsgrondslag.

Een passend standaardbegrip gaat voor. Een eigen begrip van de onderneming
volstaat als de publicatie de betekenis eenduidig onderbouwt. Zo kan een
rekenrelatie bevestigen dat een gerapporteerd subtotaal accijnzen uitsluit.
De naam van een tag alleen bewijst dat niet. Ontbreekt een betrouwbaar
gerapporteerd bedrag, laat het open. Leid in deze stap geen bedragen af.

## Acceptatietest eigenaar

Open **Verdienkracht** voor boekjaar 2025 en controleer de bronposten in
**Bekijk bedragen**. Bedragen hieronder zijn in miljoenen.

1. **Apple** — zie je in de SEC-publicatie 416.161 USD omzet en 133.050 USD
   bedrijfsresultaat voor het boekjaar tot en met 27 september, met **32,0%** marge?
2. **Heineken** — zie je in het Europese verslag de gerapporteerde netto-omzet
   van 28.753 EUR en 3.406 EUR bedrijfsresultaat, met **11,8%** marge? De omzet vóór accijnzen
   van 34.257 EUR zou de marge onderschatten.
3. **Altria** — blijft 9.899 USD bedrijfsresultaat zichtbaar en is duidelijk
   waarom de marge ontbreekt? De gerapporteerde 23.279 USD omvat accijnzen.
   De omzet exclusief accijnzen is hier geen rechtstreeks beschikbaar
   geconsolideerd XBRL-bedrag.
