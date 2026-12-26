# Bij een half gevuld FIRDS-antwoord verdwijnt de uitleg over de ISIN-wissel

## Symptoom en bronproef

Sinds [07k](../../features/07k-koers-over-een-isin-wissel/spec.md) loopt de koerslijn door over een ISIN-wissel
als de verslagen en ESMA FIRDS dat bewijzen. Ontbreekt bewijs, dan blijft de lijn afgekapt en noemt de kaart
“Volgde de koers de winst?” wat ontbreekt.

Dat laatste gaat mis als FIRDS de regels van de eerdere ISIN's op de eigen beurs niet levert, maar wel regels op
andere handelsplaatsen. De reviewer van AIMM #232 (bevinding R3-F1) nam bij Shell Amsterdam de twee oude regels
op XAMS weg (`GB00B03MLX29` en `GB00B03MM408`). Er bleven 134 regels voor A en B op andere handelsplaatsen over.

- AIMM aanvaardt dat antwoord als volledig.
- De kaart toont alleen de oude regel: “De lijn begint op 31 januari 2022: de handel onder deze ISIN op deze beurs
  begon op 31 januari 2022. Oudere koersen horen bij een eerder effect en tellen niet mee.”
- De verklaring uit het jaarverslag dat elk A- of B-aandeel één gewoon aandeel werd, staat er niet meer.
- De bronlink vraagt alleen de nieuwe ISIN op.

De belegger kan dan niet zien dat er wel een wissel was en welk bewijs voor de langere koersreeks ontbreekt.
De lijn zelf blijft veilig afgekapt; er verschijnt geen onbewezen rendement.

Het geval is aannemelijk. Op 26 december 2026 vulde FIRDS zijn index opnieuw. Om 00:03 uur op 27 december gaf
de opvraag op de LEI van Shell (`21380068P1DRHMJ8KU70`) nog 21 regels, tegen enkele honderden die ochtend:
geen enkele op XAMS en geen voor `GB00B03MLX29`. Tijdens zo'n vulling komen regels in delen terug.

## Gewenst gedrag

Kent FIRDS bij dezelfde onderneming een eerdere ISIN van dezelfde soort die op andere handelsplaatsen rond de
eerste handelsdag van de huidige ISIN verviel, maar ontbreekt haar regel op de eigen beurs, dan:

1. blijft de koerslijn afgekapt op de eerste handelsdag van de huidige ISIN;
2. zegt de kaart dat FIRDS voor die eerdere ISIN op deze beurs geen handelsdagen geeft, en noemt zij die ISIN;
3. blijft een verklaring over de omruil uit het jaarverslag zichtbaar, als die er is;
4. vraagt de bronlink ook de eerdere ISIN's op, met de velden waarop de beslissing rust.

Er komt geen regel per onderneming. Een antwoord dat FIRDS zelf onvolledig levert, verlengt de lijn nooit.

## Acceptatie

1. Neem de opgeslagen levering van Shell Amsterdam met het volledige FIRDS-antwoord en verwijder de regels van
   `GB00B03MLX29` en `GB00B03MM408` op XAMS. De lijn begint op 31 januari 2022. De kaart noemt beide ISIN's,
   zegt dat FIRDS hun handelsdagen op deze beurs niet geeft en toont de omruil uit het jaarverslag over 2021.
2. De bronlink onder **Bekijk bedragen** vraagt de drie ISIN's op.
3. Met het volledige antwoord loopt de lijn bij Shell door tot 20 juli 2005, zoals in het
   [bouwverslag van 07k](../../features/07k-koers-over-een-isin-wissel/report.md).
4. Bij Atos, ASML, Ahold Delhaize en TotalEnergies is de kaart gelijk gebleven.
