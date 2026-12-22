# Stap 07b — Prijs in perspectief

**Status:** accepted

## Resultaat

**Is deze prijs hoog of laag voor dit bedrijf?**

[Stap 07](../.archive/07-huidige-prijs/spec.md) laat zien hoeveel keer de jaarwinst ik betaal.
Deze stap zet dat getal op het tabblad **Prijs** naast twee vergelijkingen.

1. **Eigen historie.** Ik zie koers / winst aan het eind van de laatste vijf boekjaren,
   met de laagste, middelste en hoogste waarde. Zo zie ik of ik nu meer of minder
   voor de winst betaal dan beleggers toen deden.
2. **Kasrendement.** Ik zie hoeveel procent van de beurswaarde het bedrijf in het laatste
   boekjaar aan kas overhield, en hoeveel dat is met de gemiddelde kas van vijf jaar.
   Zo zie ik of ook de kas de prijs draagt.

Bij Shell Amsterdam betaal ik 15,9 keer de winst. Dat is meer dan aan het eind van
elk van de vier vergelijkbare boekjaren (2022–2025). De huidige notering begon pas
op 31 januari 2022. De kas over 2025 is 6,2% van de beurswaarde.

Werk het Shell-voorbeeld in de [roadmap](../../../docs/roadmap.md) bij met deze vier
boekjaren en hun mediaan (ongeveer 11,9).

De eigen historie bewijst niet dat een prijs terecht is. Of het aandeel goedkoop of duur is,
beoordeel ik bij stap 14. Er staat geen kleuroordeel bij.

## Uitgangspunt

Deze stap bouwt voort op 07: dezelfde koers, winst per aandeel, wisselkoers, aandelensoort
en beurswaarde. De kas komt uit **Kas na leases en rente** van
[Verdienkracht](../../../docs/theorie/ondernemingen/doel-en-gegevens.md#historische-vrije-kasstroom).
Het [archief van AIMM](https://github.com/efhsg/aimm-archief) toonde ook een historische band
en een kasrendement. Alleen de vraag en de les over splitsingen gaan mee, niet de code.

## Weergave

Volg het [ontwerp van AIMM](../../../docs/ontwerp/design.md), vooral de
[grafieken](../../../docs/ontwerp/design.md#4-grafieken) en
[onzekerheid](../../../docs/ontwerp/design.md#6-onzekerheid). De tegels van 07 blijven gelijk.

**Tegel Kasrendement**, met Shell Amsterdam als voorbeeld.

| Regel van de tegel | Inhoud |
|---|---|
| Periode | kas 2025 |
| Getal | **6,2%** |
| Vergelijking | 9,2% met de gemiddelde kas over 2021–2025 |
| Status | Het voorbehoud van de kas, bij Shell "geschat" en "afgeleid uit toelichting" |

**Kaart "Is deze prijs hoog voor dit bedrijf?"** De grafiek heeft één punt per berekenbaar boekjaar en
rechts het actuele punt van 07a. De middelste waarde is een gestreepte lijn. Elk punt draagt
zijn waarde. Onder de grafiek staat één zin, zoals:

> Vandaag 15,9. Aan het eind van de boekjaren 2022–2025 lag koers / winst tussen 5,0 en 12,4, met ongeveer 11,9 in het midden.

Valt 07a terug op een eerdere koersdag, vermeld dan bij het rechterpunt en in de zin
de werkelijke rekendatum in plaats van ‘vandaag’.

Een hoge waarde kan ook door een lage winst komen. Daarom staat bij elk punt onder de
jaartallen de winst per aandeel van dat jaar. Bij verlies is er geen punt, wel het verlies.
Vermeld bij de jaartallen waar de winst per aandeel overgaat van de oude naar de nieuwe
aandelenbasis, bijvoorbeeld ‘splitsing 10 voor 1’.

**Bekijk bedragen** toont per boekjaar koers en datum, winst per aandeel, wisselkoers en
koers / winst. Is de koers omgerekend voor een splitsing, toon dan ook de toegepaste factor.
Voor het kasrendement staan er kas, rekendatum, wisselkoers en gebruikte beurswaarde.
Er is geen periodekeuze. Banken en verzekeraars houden de melding van 07.

## Methode

**Koers / winst per boekjaar.** Deel de slotkoers van de laatste handelsdag op of vóór het
boekjaareinde door de verwaterde winst per aandeel over dat jaar. Gebruik de slotkoers
zonder dividendcorrectie. Reken bij een andere valuta om met de wisselkoers van die handelsdag.

Volg de grenzen van 07a voor het begin en de continuïteit van de gekozen notering.
Is het begin onbevestigd zonder aanwijzing voor een wisseling, behoud dan de historie
met het voorbehoud van 07a. Bij onzekerheid over alleen een splitsing telt per boekjaar
of koers en winst op dezelfde aandelenbasis staan.

**Winst per aandeel per boekjaar.** Gebruik het bedrag uit het jaarverslag over dat jaar.
Ontbreekt dat verslag, gebruik dan het vergelijkende cijfer uit het volgende verslag.
De keuze van begrip en aandelensoort volgt 07.

**Koers en winst op dezelfde aandelenbasis.** Reken de historische koers alleen om voor
splitsingen die al in de gekozen winst per aandeel zitten en nog niet in de koers.
De vermelde aandelenbasis en vergelijkende cijfers gaan voor op datums. Was het gebruikte
verslag al vóór de splitsing bekend, dan blijft de koers staan. Ook voor een vergelijkend
cijfer telt het verslag waaruit het komt.

Bij SEC kan de oorspronkelijke indieningsdatum uitsluitsel geven. Bij ESEF bewijst een
latere indiening op zichzelf niets. Volgens [IAS 33.64](https://www.ifrs.org/content/dam/ifrs/publications/pdf-standards/english/2023/issued/part-a/ias-33-earnings-per-share.pdf?bypass=on#page=16)
telt of de splitsing vóór goedkeuring van de jaarrekening voor publicatie viel.
Bij ongedateerde kopieën staat de eerste publicatiedatum niet zonder meer vast.
`date_added` is alleen de registratiedatum.
Blijft de aandelenbasis onzeker, laat dan alleen dat jaar open met de reden.

**Tegenstrijdige bedragen.** Spreken twee versies van hetzelfde jaarverslag elkaar tegen,
gebruik dan het bedrag dat het volgende verslag op dezelfde aandelenbasis bevestigt.
Bevestigt dat verslag geen van beide, dan blijft het jaar open. Ook bij één versie blijft
het jaar open met de reden als het volgende verslag wijst op een onverklaarde schaalfout
(bijvoorbeeld een factor 100 op dezelfde aandelenbasis). Een latere winstherziening of
omrekening wegens bonusaandelen vervangt het oorspronkelijke bedrag niet.

**Middelste waarde.** Neem de mediaan van de jaren met een berekende koers / winst.
Het gemiddelde is ongeschikt: één jaar met bijna geen winst trekt het scheef.
Toon het laagste, middelste en hoogste getal vanaf drie jaren. Noem de jaren die ontbreken.
Bij minder dan drie jaren blijven alleen de punten staan.

**Kasrendement.** Deel **Kas na leases en rente** van het laatste boekjaar en de gemiddelde
kas door dezelfde beurswaarde. Gebruik de slotkoers en het aantal aandelen van 07.
Is omrekening nodig, volg dan de datumkeuze van 07a voor koers / winst. Gebruik de
wisselkoers en de slotkoers van diezelfde dag. Toon bij terugval de rekendatum op de
tegel Kasrendement. De tegel Beurswaarde behoudt de nieuwste koers.

Gebruik van de laatste vijf
jaren alleen de jaren die volgens Verdienkracht vergelijkbaar zijn met het laatste boekjaar,
in dezelfde valuta. Noem de gebruikte jaren. Bij minder dan drie blijft alleen de vergelijking
open. Neem elk voorbehoud van de kasmaat over. Geeft
[stap 09k](../.archive/09k-gemelde-posten-gebruiken/spec.md) een bovengrens, toon dan **hoogstens**.
De kas is van de hele groep, dus ook van aandeelhouders in deels eigen dochters.
Aandelenbeloning is er niet van afgetrokken. Beide staan bij de uitleg in de kaart.

**Plaats.** Volg de [architectuur](../../../CLAUDE.md#architectuur). Normalisatie bepaalt de
winst per aandeel per boekjaar, Analyse rekent en bewaart de uitkomst bij Prijs, Rapportage toont.
Gebruik de koers- en wisselkoersreeksen die [07a](../.archive/07a-koersverloop/spec.md)
al bewaart, zonder extra opvraag. Ga voor de historische koers uit van de geleverde
slotkoers. De grafiekpunten van 07a staan al op de huidige aandelenbasis.
Openen haalt geen jaarstukken op en verandert Verdienkracht niet.

## Wanneer een uitkomst open blijft

| Situatie | Wat ik zie |
|---|---|
| Boekjaareinde vóór de begindatum van 07a | Dat jaar blijft open met de reden en de begindatum van de notering |
| 07a sluit de slotkoers uit wegens een eerdere ISIN zonder bekende wisseldatum, een onderbreking of een onverklaarde sprong | Dat jaar blijft open met de reden uit 07a |
| Verlies of nul winst in een boekjaar | Het verlies per aandeel, zonder punt. Dat jaar telt niet mee in de mediaan |
| Koers, wisselkoers of winst van een jaar ontbreekt | Dat jaar open met de reden, de andere jaren blijven staan |
| Actuele koers / winst is open | De historie blijft staan, zonder actueel punt |
| Kas van het laatste jaar ontbreekt | Kasrendement ontbreekt, met de reden van Verdienkracht |
| Beurswaarde is open | Kasrendement open met de reden uit 07 |
| Omrekening van kas nodig en geen geschikte dag met beide koersen | Kasrendement open met de reden |
| Negatieve kas | Een negatief percentage |
| Certificaat of onbekende eenheid | Historie en kasrendement open |

## Bronproef

Gedaan op 22 december 2026 met de jaarverslagen in de broncache en slotkoersen van EODHD,
bij zestien reguliere ondernemingen.

**De historie.** Alle zestien hebben ten minste drie winstjaren. Bij Shell Amsterdam
begint de handel onder de huidige ISIN volgens [07a](../.archive/07a-koersverloop/spec.md)
op 31 januari 2022. Daardoor valt 2021 af voor koers / winst en blijft het meetellen
voor de gemiddelde kas. Bij Sligro ontbreekt 2025 en was 2020 een verliesjaar. Daar blijven vier jaren over.

**Shell Amsterdam 2025.** [TradeDirect, EAM](https://cug.tradedirect.ch/td/details/overview/115606002%2C38%2C814?lang=en_GB)
bevestigt de slotkoers van 31,475 EUR op 31 december. Het [jaarverslag, winst-en-verliesrekening en noot 31](https://www.sec.gov/Archives/edgar/data/1306965/000162828026017024/shel-20251231.htm)
geeft 3,00 USD verwaterde winst per aandeel. Met zowel de [ECB-referentiekoers](https://www.ecb.europa.eu/stats/exchange/eurofxref/shared/pdf/2025/12/20251231.pdf)
van 1,1750 als het vastgelegde slot van 1,17566 USD per EUR is koers / winst **12,3**.

In miljoenen USD bevestigt [Stock Analysis, FY 2025](https://stockanalysis.com/stocks/shel/financials/cash-flow-statement/)
de vrije kasstroom vóór leases en rente uit Shells kasstroomoverzicht, 42.863 − 18.947 = 23.916.
Verdienkracht schat de leaseaflossing op 7.127 aan leasebetalingen (noot 22) min 1.866
aan leaserentelasten (noot 10), zodat rente maar één keer meetelt.
Na betaalde en ontvangen rente resteert 23.916 − 5.261 − 4.104 + 1.956 = **16.507**.
Met de [wisselkoers en beurswaarde van 07](../.archive/07-huidige-prijs/spec.md#acceptatietest-eigenaar)
op 21 december 2026 geeft dat **6,2%**.

**Drie valkuilen in echte verslagen**

- **Walmart, boekjaar 2024.** [Wolfe Research, FactSet](https://www.wolferesearch.com/wp-content/uploads/2024/03/TheWolfeAlphaList_February2024.pdf#page=24)
  bevestigt het slot van 165,25 USD op 31 januari 2024. De [10-K, noot 1 en winst-en-verliesrekening](https://www.sec.gov/Archives/edgar/data/104169/000010416924000056/wmt-20240131.htm)
  verwerkt de splitsing van drie voor één van 23 februari al in de verwaterde winst van
  1,91 USD. Daarom is koers / winst 165,25 / 3 / 1,91 = **28,8**. Zonder correctie zou er 86,5 staan.
- **TotalEnergies 2022.** De ene versie van het verslag meldt 0,0785 USD, de andere 7,85.
  Het verslag over 2023 bevestigt 7,85. Het verkeerde bedrag geeft ongeveer 799 in plaats van **8,0**.
  Is van 2022 alleen 0,0785 beschikbaar naast dat tegenbewijs, dan zie ik een mogelijke schaalfout en geen punt.
- **Air Liquide 2021 en 2023.** Het volgende verslag rekent de winst om na bonusaandelen,
  bijvoorbeeld van 5,42 naar 4,92 EUR. De koers van toen hoort bij 5,42.

**Het gemiddelde misleidt.** Genuine Parts verdiende in 2025 nog 0,47 USD per aandeel. Dat geeft
261,6. De mediaan over 2021–2025 blijft 20,9; het gemiddelde zou 67,6 zijn.

**De kas is bij de helft bekend.** Acht van de zestien hebben kas over het laatste boekjaar:
Shell, Ahold Delhaize, Netflix, Disney, TotalEnergies, Apple, Nike en Air Liquide.
In de [proef van 07](../.archive/07-huidige-prijs/implementation/report.md) bleef de
beurswaarde open bij onder meer Nike, Apple, Air Liquide en Ahold Delhaize.
[07a](../.archive/07a-koersverloop/implementation/report.md) bewijst inmiddels één
aandelenklasse bij Shell. Bij Ahold [ontbreekt dat bewijs nog](../../bugfix/.archive/prijs-bij-bronuitval/report.md).

Bij ASML, Alphabet, LVMH, Sligro, Genuine Parts, Airbus, Heineken en Walmart
zijn de bruto investeringen onzeker. 09k lost dat voor een deel op. Deze stap wacht daar niet op.

## Acceptatietest eigenaar

Open in **Mijn aandelen** de vier aandelen uit 07 en kies **Prijs**. Koers / winst van vandaag,
beurswaarde en kasrendement hieronder gelden bij de slotkoersen van 21 december 2026.
De historie verandert niet door een nieuwere koers.

| Aandeel | Vandaag | Koers / winst per boekjaar | Laagste · midden · hoogste | Kasrendement (gemiddelde kas) |
|---|---:|---|---|---:|
| Shell · Amsterdam | 15,9 | 2022–2025: 5,0 · 11,5 · 12,4 · 12,3 | 5,0 · ≈ 11,9 · 12,4 | 6,2% (9,2%) |
| Ahold Delhaize · Amsterdam | 14,3 | 2021–2025: 13,9 · 10,6 · 13,4 · 16,6 · 13,8 | 10,6 · 13,8 · 16,6 | Open met de reden uit 07 (één aandelenklasse is niet bewezen) |
| Sligro · Amsterdam | 16,9 | 2021–2024: 47,3 · 18,7 · 113,3 · 20,6 | 18,7 · 34,0 · 113,3 | Ontbreekt, met reden |
| Netflix · VS | 24,9 | 2021–2025: 53,6 · 29,6 · 40,5 · 44,9 · 37,1 | 29,6 · 40,5 · 53,6 | 3,7% (2,4%) |

1. **Shell.** Bij 2021 zie ik waarom het punt ontbreekt. De huidige notering begon op
   31 januari 2022. Controleer de mediaan met de onafgeronde waarden van 2023 en 2025.
   De regel voor 07b in de roadmap noemt dezelfde vier jaren en dezelfde mediaan.
   Reken 2025 na: 31,475 EUR × 1,17566 / 3,00 USD = 12,3. Het kasrendement is
   16.507 miljoen USD / 1,07044 / 250.070 miljoen EUR = 6,2%.
   Ontbreekt in de [proef van 07a](../.archive/07a-koersverloop/spec.md) de wisselkoers
   van 22 december, dan blijven 15,9 en 6,2% zichtbaar met datum 21 december.
   De tegel Beurswaarde toont de waarde van 22 december.
2. **Sligro.** Bij 113,3 zie ik ook de winst van 0,14 EUR per aandeel. Zo begrijp ik dat de
   lage winst dit getal verklaart. 2020 staat er als verliesjaar, zonder punt. Voor 2025 blijft de waarschuwing uit 07 staan.
3. **Netflix.** Tussen 19,83 USD per aandeel in 2024 en 2,53 USD in 2025 zie ik de splitsing
   van tien voor één. Op dezelfde basis als 2025 toont de tegel van 07 voor 2024
   [1,98 USD](https://www.sec.gov/Archives/edgar/data/1065280/000106528026000034/nflx-20251231.htm).
   De kas is vóór aflossing van financiële leases en het gemiddelde gaat over 2022–2025.
4. Bekijk Prijs op een telefoon. Elk punt houdt zijn jaar, waarde en winst per aandeel.

**Proef in de Loop.** Reken met vastgelegde koersen en wisselkoersen, zonder ze op te halen.

| Aandeel | Verwacht |
|---|---|
| Walmart, boekjaren 2022–2026 | 28,7 · 33,7 · 28,8 · 40,7 · 43,6 met 33,7 in het midden. In **Bekijk bedragen** kan ik voor 2024 narekenen hoe 165,25 / 3 / 1,91 uitkomt op 28,8 |
| TotalEnergies, 2021–2025 | 8,5 · 8,0 · 7,8 · 8,3 · 11,3 met 8,3 in het midden |
| Genuine Parts, 2021–2025 | 22,5 · 20,9 · 14,8 · 18,0 · 261,6 met 20,9 in het midden |
| Air Liquide, 2020–2024 | 26,1 · 28,3 · 25,1 · 30,0 · 27,4 met 27,4 in het midden |
| ING en NN | De melding van 07 |

Controleer dat Verdienkracht en de drie tegels van 07 gelijk blijven.

## Buiten deze stap

- Een periodekeuze van tien jaar en het koersverloop zelf. Dat laatste is
  [stap 07a](../../../docs/roadmap.md#eerst-de-winst-toetsen-en-de-prijs-zichtbaar-maken).
- Een historische reeks van het kasrendement. Daarvoor is per jaar een betrouwbaar aantal aandelen nodig.
- Vergelijking met andere bedrijven, verwachte winst, EV/EBITDA en dividendrendement.
- Banken en verzekeraars.
