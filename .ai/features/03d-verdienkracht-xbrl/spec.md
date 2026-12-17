# Stap 3d — Verdienkracht van reguliere ondernemingen uit XBRL

**Status:** accepted

## Resultaat

Hoeveel houdt de onderneming operationeel over van elke 100 omzet?
In **Verdienkracht** ziet de belegger de operationele marge over het laatste
gerapporteerde boekjaar en maximaal vier direct voorafgaande boekjaren.
Ontbrekende tussenjaren tellen mee en blijven zichtbaar.
Via **Bekijk bedragen** kan hij de omzet en het bedrijfsresultaat
herleiden tot de geconsolideerde jaarrekening. Ontbreekt een passend bedrag,
dan ziet hij de reden en blijft het andere bedrag zichtbaar.

## Van publicatie naar jaarcijfers

Gebruik ESEF/XBRL voor Europese en SEC/XBRL voor Amerikaanse verslaggeving.
Vervang de financiële jaarcijfers uit EODHD voor reguliere ondernemingen.
Behoud de bestaande margeberekening en de [gedeelde jaarreeks van 03a](../.archive/03a-gemeenschappelijke-jaarcijfers/spec.md).
Bij de reekskeuze van 03a telt alleen een berekenbare marge binnen de
getoonde periode van de betreffende reeks.

Normalisatie selecteert per boekjaar alleen rechtstreeks gerapporteerde
bedragen die passen bij de [economische definities van omzet en bedrijfsresultaat](../../../docs/theorie/ondernemingen/doel-en-gegevens.md).
Gebruik de nieuwste geconsolideerde publicatie voor dat jaar, inclusief
herziene vergelijkingscijfers. Houd beide bedragen binnen dezelfde publicatie,
periode, valuta en verslaggevingsgrondslag. Vul een ontbrekende of onduidelijke
post niet aan uit een oudere publicatie.

Een passend standaardbegrip gaat voor. Een eigen begrip van de onderneming
volstaat als de publicatie de betekenis eenduidig onderbouwt. Zo kan een
rekenrelatie bevestigen dat een gerapporteerd subtotaal accijnzen uitsluit.
De naam van een tag alleen bewijst dat niet. Ontbreekt een betrouwbaar
gerapporteerd bedrag, laat het open. Leid in deze stap geen bedragen af.

## Acceptatietest eigenaar

Open **Verdienkracht**. Kies bij een bewaarde uitkomst **Opnieuw ophalen**
om de bronselectie te controleren. Vergelijk in **Bekijk bedragen** de bronposten
met de nieuwste geconsolideerde publicatie voor elk boekjaar in de levering.
De bedragen hieronder (in miljoenen) gelden voor de oorspronkelijke XBRL-jaarverslagen
over 2025 van Apple en Altria (SEC Form 10-K) en Heineken N.V. (ESEF).
Gebruik bij een nieuwere publicatie de daarin gerapporteerde cijfers.

1. **Apple** — zie je in de SEC-publicatie 416.161 USD omzet en 133.050 USD
   bedrijfsresultaat voor het boekjaar tot en met 27 september, met **32,0%** marge?
2. **Heineken** — zie je in het Europese verslag de gerapporteerde netto-omzet
   van 28.753 EUR en 3.406 EUR bedrijfsresultaat, met **11,8%** marge? De omzet vóór accijnzen
   van 34.257 EUR zou de marge onderschatten.
3. **Altria** — blijft 9.899 USD bedrijfsresultaat zichtbaar en is duidelijk
   waarom de marge ontbreekt? De gerapporteerde 23.279 USD omvat accijnzen.
   De omzet exclusief accijnzen is hier geen rechtstreeks beschikbaar
   geconsolideerd XBRL-bedrag.
4. **Ahold Delhaize** — gebruik de ESEF-jaarverslagen over 2023 en 2024.
   Zie je voor 2023 de [herziene omzet](../.archive/02-verdienkracht/bronnenonderzoek.md#ahold-delhaize--adas--eur)
   van 88.734 miljoen EUR uit 2024 in plaats van de oorspronkelijke 88.649 miljoen?
   Laat in de geïsoleerde proef de vergelijkende omzet in de publicatie over 2024 weg.
   Blijven omzet en marge voor 2023 dan open en blijft het bedrijfsresultaat zichtbaar?
5. Ververs een bruikbare reeks met een levering die tot en met 2025 rapporteert
   en alleen voor 2020 een berekenbare marge heeft. Blijven de vorige bedragen,
   marge en oorspronkelijke ophaaltijd staan?
