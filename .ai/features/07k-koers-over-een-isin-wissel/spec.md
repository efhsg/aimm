# 07k · Koers over een ISIN-wissel

**Status:** draft · na [07j](../.archive/07j-volgde-de-koers-de-winst/spec.md) op de [roadmap](../../../docs/roadmap.md)

## Resultaat

**Zie ik de koers over de volle periode, ook als het aandeel tussendoor een nieuwe ISIN kreeg?**

Bij Shell in Amsterdam begint de koerslijn nu op 31 januari 2022. Die dag kreeg het aandeel de ISIN
`GB00BP6MXD84`. **10 jaar**, **5 jaar** en **Alles** tonen daardoor dezelfde korte lijn, met de regel
"Kortere reeks". Na deze stap loopt de lijn door over de wissel en beginnen 10 en 5 jaar op hun eigen dag.

Een nieuwe ISIN is meestal administratief. Soms hoort er een splitsing of samenvoeging bij, en dan zijn de
oudere koersen niet vergelijkbaar. AIMM laat de onderneming zelf beslissen welke van de twee het is:

- **De lijn loopt door** als een jaarverslag van vóór de wissel en het eerste van erna over hetzelfde boekjaar
  dezelfde winst per aandeel melden.
- **De lijn blijft afgekapt** als die bedragen verschillen, of als een van beide verslagen ontbreekt.
  De kaart noemt dan de reden.

Dit berust op de verslaggevingsregels. IAS 33 en US GAAP verplichten een onderneming de winst per aandeel van
eerdere jaren aan te passen na een splitsing of samenvoeging. Een onveranderd bedrag bewijst dus dezelfde
aandeleneenheid. Bij een kleine herziening geldt de grens die de
[historie](../../../backend/aimm/normalisatie/historie.py) al gebruikt.

Het verslag van vóór de wissel moet aantoonbaar bekend zijn vóór de dag van de wissel. Een verslag dat later
verscheen, kan de aanpassing al bevatten en bewijst niets, ook als zijn boekjaar eerder eindigde.

De regel geldt voor elke onderneming en elke wissel apart. Er is geen lijst per aandeel.
De bouwer beslist welke bewerking de software nodig heeft.

## Toegestane afwijking

Bij Shell staat het enige XBRL-jaarverslag van vóór de wissel bij de SEC: de 20-F over 2020, ingediend op
11 maart 2021. Het oudste ESEF-verslag, over 2021, staat pas sinds 15 maart 2022 in het register.
De [architectuur](../../../CLAUDE.md#architectuur) noemt ESEF/XBRL voor Europese verslaggeving.
Erwin heeft op 26 december 2026 toegestaan dat deze stap de 20-F gebruikt als tweede XBRL-publicatie van dezelfde
IFRS-jaarrekening. Het akkoord geldt alleen voor het bewijs van de aandeleneenheid. De getoonde jaarcijfers
blijven uit ESEF komen.

## Bronproef

Opgehaald op 26 december 2026 uit ESMA FIRDS, het ESEF-register (filings.xbrl.org) en de SEC.
Het bedrag is de verwaterde winst per aandeel, het begrip dat de kaart al toont. Een rechtstreeks gemeld
standaardbedrag gaat voor; er is hier geen afleiding nodig.

| | Shell (Amsterdam) | Atos (Parijs) |
|---|---|---|
| Nieuwe ISIN | `GB00BP6MXD84`, eerste handelsdag 31 januari 2022 | `FR001400X2S4`, eerste handelsdag 24 april 2025 |
| Eerdere ISIN op deze beurs | `GB00B03MLX29` (A) en `GB00B03MM408` (B), tot en met 28 januari 2022 | `FR0000051732`, tot en met 23 april 2025 |
| Verslag vóór de wissel | 20-F over 2020, SEC, 11 maart 2021: 2020 −2,78 USD, 2019 1,95 USD | ESEF over 2024, register 15 april 2025: 2024 0,031 EUR |
| Eerste verslag erna | ESEF over 2021, register 15 maart 2022: 2020 −2,78 USD, 2019 1,95 USD | ESEF over 2025, register 18 maart 2026: 2024 311,72 EUR |
| Slotkoers rond de wissel | 22,795 EUR en 22,57 EUR | 0,0035 EUR en 34,60 EUR |
| Uitkomst | de lijn loopt door | de lijn blijft afgekapt |

Atos voegde 10.000 aandelen samen tot één. Het vergelijkende bedrag is daarop aangepast.

In de [gedeelde broncache](../../../docs/broncache.md) is Shell de enige wissel binnen de jaren met XBRL.
Ahold Delhaize (18 juli 2016) en ASML (26 november 2012) wisselden vóór hun eerste XBRL-verslag. Hun lijn
blijft daar beginnen.

## Weergave

Volg het [ontwerp van AIMM](../../../docs/ontwerp/design.md), in het bijzonder
[de kaart Volgde de koers de winst](../../../docs/ontwerp/design.md#de-kaart-volgde-de-koers-de-winst).
Er komt geen nieuw beeld bij. Alleen de regel onder de grafiek verandert.

Bij Shell vervangt deze tekst de regel "De lijn begint op 31 januari 2022: …":

> De lijn loopt door over de ISIN-wissel van 31 januari 2022. Het jaarverslag over 2020, ingediend bij de SEC op
> 11 maart 2021, en het jaarverslag over 2021, in het register sinds 15 maart 2022, melden over 2020 dezelfde
> verwaterde winst per aandeel: −2,78 USD. De aandelen zijn bij de wissel dus niet gesplitst of samengevoegd.
> Tot en met 28 januari 2022 handelde het aandeel op deze beurs onder ISIN GB00B03MLX29 en GB00B03MM408.

Bij Atos staat er:

> De lijn begint op 24 april 2025: die dag kreeg het aandeel een nieuwe ISIN. Het jaarverslag over 2025 meldt over
> 2024 een andere verwaterde winst per aandeel (311,72 EUR) dan het verslag over 2024 (0,031 EUR). Oudere koersen
> zijn daarom niet vergelijkbaar en tellen niet mee.

Ontbreekt een van beide verslagen, dan blijft de bestaande regel staan. Beide verslagen zijn via
**Bekijk bedragen** te herleiden tot hun publicatie.

## Grenzen

- **Elke kaart volgt dezelfde beslissing.** De normalisatie beslist één keer waar de koersreeks begint. Bij Shell
  verdwijnt daardoor ook op "Is deze prijs hoog voor dit bedrijf?" de reden "De huidige notering begon op
  31 januari 2022, na het einde van dit boekjaar". Het bouwverslag noemt elk getal dat hierdoor verandert.
- **Een eerdere wissel blijft een grens.** Onder **Alles** begint de lijn bij de eerstvolgende wissel zonder bewijs,
  met haar reden.
- **Twee soorten in één ISIN.** Bij Shell gingen A en B op in één ISIN. Het bewijs geldt alleen als de winst per
  aandeel voor alle gewone aandelen samen is gemeld. Meldt een onderneming winst per soort, dan blijft de lijn
  afgekapt. Het bouwverslag noemt van welke eerdere ISIN de geleverde koersen zijn, of dat de bron dat niet zegt.
- **De winst blijft bij Shell beginnen op 15 maart 2022.** Winst per aandeel en koers / winst blijven bij 10 en
  5 jaar open, met de bestaande reden. De koersverandering staat er wel.
- **Onzeker is afgekapt.** Een fout in het bewijs maakt de lijn korter, nooit langer.

## Acceptatietest eigenaar

Open **Prijs** bij Shell Amsterdam. De getallen gelden bij de laatste slotkoers van 24 december 2026 (45,81 EUR)
en de koersen die EODHD op 26 december 2026 leverde; bij een latere koers schuiven begin en percentage mee.

1. **10 jaar.** De lijn begint op 27 december 2016 bij 26,04 EUR. De koers staat op +75,9%.
   De regel "Kortere reeks" is weg.
2. **5 jaar.** De lijn begint op 24 december 2021 en verschilt van 10 jaar.
3. **De wissel.** Op 28 en 31 januari 2022 loopt de lijn door, van 22,795 naar 22,57 EUR volgens de bron. De tekst onder de grafiek
   is die uit [Weergave](#weergave).
4. **Winst.** Winst per aandeel en koers / winst zijn bij 10 en 5 jaar open, met de reden over 15 maart 2022.
   Bij 3 jaar en 1 jaar is elk getal gelijk aan dat van vóór deze stap.
5. **Atos.** Voeg Atos Parijs toe. De lijn begint op 24 april 2025 en de tekst is die uit [Weergave](#weergave).
6. **Andere aandelen.** Bij Ahold Delhaize, ASML en TotalEnergies is de kaart gelijk gebleven.

Bewijs voor de bouwer: de levering van Shell in de gedeelde broncache, aangevuld met de 20-F over 2020
(`0001306965-21-000025`). Voor Atos volstaan de twee ESEF-verslagen uit de [bronproef](#bronproef) en het
antwoord van FIRDS.

## Buiten deze stap

- **Winst van vóór het eerste ESEF-verslag.** Shells 20-F's leveren de winst per aandeel met indieningsdag vanaf
  boekjaar 2017. Daarmee krijgen 5 en 10 jaar ook een beginwaarde. Dat is een eigen stap en valt buiten het akkoord hierboven.
- Een wissel waarbij de onderneming van LEI verandert, zoals na een fusie in een nieuwe rechtspersoon.
- Koersen van een andere leverancier of een eigen sleutel per effect.
