# Wat is het hele bedrijf waard als er meer soorten aandelen zijn?

**Status:** accepted · [roadmap](../../../docs/roadmap.md) · [bronproef](../../../docs/onderzoek/aandelensoorten.md) ·
weergave volgens [design.md](../../../docs/ontwerp/design.md)

## Resultaat

**Ik zie op Prijs de beurswaarde van alle gewone aandelen samen, ook als het bedrijf meer soorten gewone aandelen heeft.**

Nu blijft de beurswaarde open zodra het laatste 10-K het aantal per soort meldt. Kasrendement, uitkeringsrendement en
vereiste groei blijven dan ook open. Straks, met de koersen van 30 december 2026:

| | Aantal gewone aandelen | Beurswaarde nu | Straks | Kasrendement straks |
|---|---:|---|---:|---|
| Alphabet | 12.294 mln per 30 september 2026 | open | 3.468 miljard USD | hoogstens 2,1% (2025) |
| Nike | 1.483,5 mln per 8 juli 2026 | open | 48,2 miljard USD | 4,5% (2026), vóór aflossing van financiële leases |

Bij een nieuwere koers geldt dezelfde berekening. De andere prijsmaten volgen uit de bestaande regels; hun eigen voorbehouden blijven staan.

## De regel

**Welk aantal.** Gebruik bij meer soorten gewone aandelen het nieuwste totaal dat een 10-K of 10-Q
op zijn balans rechtstreeks in XBRL meldt voor alle gewone aandelen samen.
Ontbreekt dat, of is het ouder dan het voorblad van het laatste 10-K, tel dan de soorten op dat voorblad op.
Het aantal houdt zijn eigen peildatum.

**Wanneer het telt.** Alle soorten krijgen dezelfde koers. Dat klopt alleen als zij economisch gelijk zijn en het aantal compleet is:

1. Het laatste 10-K meldt over het boekjaar één gewone (niet verwaterde) winst per aandeel voor alle soorten of gelijke bedragen
   per soort. Vergelijk de soorten steeds voor hetzelfde winstbegrip en dezelfde periode.
2. Het aantal ligt hooguit 5% van het gewogen verwaterde aantal dat datzelfde 10-K voor alle aandelen samen meldt.
3. Het aantal ligt hooguit 5% van het laatste kwartaalcijfer van EODHD.

Ontbreekt een van deze gegevens, spreekt het verslag zichzelf tegen of slaagt een controle niet, dan blijft de beurswaarde open met die reden.
De 5% is de bestaande marge. Controle 1 is nodig naast de aantallen: bij Visa wijkt de som van de soorten maar 7,3% af, terwijl een aandeel C
vier keer zoveel winst krijgt als een aandeel A.

**Wat een soort is.** Alleen een uitsplitsing naar aandelensoort telt. Meldt een voorblad aantallen van verschillende rechtspersonen, dan
worden die niet opgeteld.

**Preferente aandelen** tellen niet mee in de beurswaarde van de gewone aandelen. Bij één gewone soort naast preferente aandelen
geldt het rechtstreeks in XBRL gemelde totaal van de gewone aandelen met de nieuwste peildatum tot en met de koersdatum,
van de balans of het voorblad van een 10-K of 10-Q. Ook dan gelden alle drie de controles.
Een preferent aandeel waarvoor het verslag een eigen winst per aandeel meldt, valt onder controle 1.
Staan preferente aandelen uit, dan noemt Herkomst het aantal, de peildatum en hun mogelijke aanspraak op de kas.
Analyse vermeldt bij zowel het kasrendement als de vereiste groei in de bestaande vorm voor voorbehouden dat eventueel
preferent dividend niet van de kas is afgetrokken.

## Wat ik zie

- De beurswaarde, het kasrendement en de andere prijsmaten staan op hun bestaande plek in de bestaande vorm. Er komt geen kaart of tegel bij.
- **Herkomst** van het aantal toont de peildatum, het gemelde totaal of elke soort met haar aantal, en de uitkomst van de drie controles.
- Daar staat ook dat AIMM voor alle soorten de koers van deze notering gebruikt. Bij Alphabet heeft soort C een eigen koers.
- Cijferpakket, dialoog en vergelijking volgen dezelfde uitkomst.

## Wie beslist

| Beslissing | Eigenaar |
|---|---|
| Aantallen, winst per aandeel per soort en gewogen aantal, met peildatum en bronfeit | Normalisatie, uit de opgeslagen SEC-bestanden |
| Welke begrippen dat zijn | de koppeltabel voor US GAAP |
| Of het aantal voor de beurswaarde telt, en waarom niet | Analyse, `prijs.py` |
| Weergave | Rapportage, zonder eigen berekening |

Het bewijs dat er één soort aandelen is, verandert niet. De boekwaarde gebruikt dat voor een andere vraag en houdt haar uitkomst.

**Bij botsing.** De regel gaat voor een voorbeeldbedrag. De bouwer meldt het verschil. Bestaande beurswaarden veranderen niet.
Zonder uitsplitsing naar soort blijven het huidige aantal en de controles gelden, behalve als bij een SEC-verslag alleen
preferente aandelen de beurswaarde nu openhouden.

## Acceptatietest eigenaar

Te bewijzen met de leveringen in de gedeelde broncache en een vaste koers.

1. **Alphabet.** Bij 282,05 USD is de beurswaarde 3.468 miljard USD en het kasrendement over 2025 hoogstens 2,1%. Herkomst noemt 12.294 mln per
   30 september 2026, de drie geslaagde controles, de ene koers voor alle soorten en de 19 mln preferente aandelen. Bij kasrendement en
   vereiste groei staat het voorbehoud over preferent dividend. Een bouw die alleen het voorblad
   optelt, toont hier 12.097 mln.
2. **Nike.** Bij 32,47 USD is de beurswaarde 48,2 miljard USD. Herkomst toont soort A en B met 281,4 en 1.202,1 mln per 8 juli 2026.
3. **Het geval dat het eerst misgaat, nagebootst.** Neem Nike en geef soort A in het 10-K een andere gewone winst per aandeel dan soort B.
   De aantallen passen nog, maar de beurswaarde blijft open met de ongelijke winst per aandeel als reden.
4. **Shell, Disney en Netflix** houden hun aantal, beurswaarde en controles.
5. Op 375 pixels breed zijn bij Nike de soorten en de peildatum in Herkomst te lezen.
6. **Eén soort gewone aandelen naast preferente, nagebootst.** Neem Alphabet met één gewone soort en dezelfde totalen.
   Laat alleen het voorblad van het 10-Q het nieuwste totaal melden. Herkomst toont 12.294 mln per 30 september 2026
   van dat voorblad. De beurswaarde blijft 3.468 miljard USD. Laat vervolgens het kwartaalcijfer van EODHD weg. De beurswaarde blijft dan open
   met het ontbrekende kwartaalcijfer als reden.

De kleinste automatische test bewaakt punt 3.

## Buiten deze stap

- **Europa.** Geen ESEF-verslag in de broncache meldt aantallen per soort. De beurswaarde blijft daar bij meer soorten open.
- **Soorten met verschillende winst per aandeel**, zoals bij Visa en Berkshire Hathaway. Zij blijven open.
- **Aantallen per soort op voorbladen van 10-Q's.** Companyfacts levert wel totalen zonder uitsplitsing.
  Voor de aantallen per soort wordt niets nieuws opgehaald.
- **Banken en verzekeraars** houden hun eigen route.
- **Een eigen koers per soort.** Bij Alphabet geeft 1% koersverschil tussen A en C 0,45% verschil in beurswaarde.

## Bronproef

Nagerekend op 31 december 2026 met de 10-K's en Companyfacts in de broncache; de volledige tabel en de tegenproeven staan in het
[onderzoek](../../../docs/onderzoek/aandelensoorten.md).

| | Alphabet | Nike | Ford |
|---|---:|---:|---:|
| Som van het voorblad (mln) | 12.097 | 1.483,5 | 3.989,5 |
| Totaal op de laatste balans (mln) | 12.294 | niet gemeld | niet gemeld |
| Gebruikt tegenover verwaterd aantal in het 10-K | +0,5% | +0,2% | +0,3% |
| Gebruikt tegenover EODHD | −0,6% | −0,2% | −2,1% |
| Gewone winst per aandeel | 10,91 voor A, B, C en totaal | 2,10, één bedrag | −2,06, één bedrag |

Ford had in 2025 verlies. Het verslag meldt het gewogen aantal rechtstreeks, zodat controle 2 daar niet uit de winst hoeft te volgen.

In de SEC-gegevens van `proef-09k-28` en het register vond ik alleen bij Alphabet en Bank of America een positief laatste aantal
uitstaande preferente aandelen. Alphabet heeft drie gewone soorten en banken vallen buiten deze stap. Daarom is punt 6 nagebootst.
