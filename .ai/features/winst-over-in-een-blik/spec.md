# Houdt het bedrijf genoeg winst over voor de groei die de koers vraagt?

**Status:** concept · [roadmap](../../../docs/roadmap.md) · ontwerp op het
[canvas](https://claude.ai/artifact/EVNv5rkZNqNB1fMnyjv7GT) en als [vast blad](../../../docs/ontwerp/winst-over-in-een-blik/kaart.html) ·
opmaak volgens [design.md](../../../docs/ontwerp/design.md)

## Resultaat

**Ik begrijp in één blik of het bedrijf na dividend en inkoop genoeg winst overhoudt voor de groei die de koers
vraagt, of dat antwoord omslaat als ik van een ander kasbedrag uitga, en tot welk rendement het standhoudt.**

De kaart **Bleef er winst over voor die groei?** op Prijs geeft dat antwoord nu in drie tegels, zes staven met een
oordeel eronder en een rij losse zinnen. De belegger moet het zelf samenstellen. Dat het antwoord van Shell omslaat
bij de gemiddelde kas, ziet hij pas als hij zelf wisselt. Straks staat bovenaan één antwoord, met de omslag eronder.

De kaart rekent nu alleen 7, 8, 9 en 10% uit. Wie een ander rendement eist, vindt er geen antwoord. Het **omslagpunt**
geeft dat wel: bij Shell blijft er op de kas van 2025 genoeg over tot ≈ 7,0% rendement per jaar.

**De bestaande berekening verandert niet.** Wat per jaar overbleef, wat de groei vraagt, de grenzen, het verschil en de
telling blijven gelijk. Nieuw zijn het omslagpunt, het woord voor het antwoord, de zinnen en het beeld.

Met de slotkoersen van 31 december 2026:

| | Nu op de kaart | Straks bovenaan |
|---|---|---|
| Shell, 8%, kas 2025 | verschil ≈ 2.445 miljoen USD te kort | **Te kort: ≈ 2,4 miljard USD per jaar**, en: met de gemiddelde kas draait dit om |
| Shell, 8%, gemiddelde kas | verschil ≈ 2.558 miljoen USD over | **De koers vraagt geen groei** |
| Shell, 7%, kas 2025 | verschil ≈ 12 miljoen USD te kort | **Ongeveer gelijk** |

## De regel

**Het antwoord** volgt per rendement en kasbedrag uit de bestaande bedragen. De eerste regel die past, geldt:

| Antwoord | Wanneer |
|---|---|
| De koers vraagt geen groei | vast staat dat de groei nul vraagt; "minstens nul" is niet genoeg |
| Open | het bestaande verschil is open, of wat de groei vraagt is open |
| Ongeveer gelijk | het verschil is kleiner dan 5% van wat de groei vraagt en rust niet op een grens |
| Te kort of Over | het bestaande verschil, met zijn bedrag |

De 5% is een afspraak voor de leesbaarheid, geen foutmarge. De kaart noemt haar onder **Hoe berekend?**.

**De zinnen eronder:**

1. "Gemiddeld bleef 2,6 miljard USD per jaar over; de groei vraagt ≈ 5,0 miljard USD." Vraagt de koers geen groei,
   dan vervalt het tweede deel. Is het gemiddelde zeker negatief, dan staat er hoeveel het bedrijf gemiddeld per jaar
   méér uitkeerde dan het verdiende. Is het antwoord open, dan zegt de zin waardoor.
2. "In 2023, 2024 en 2025 keerde het bedrijf meer uit dan het verdiende." Alleen de jaren waarvan dat vaststaat, dus
   waarvan ook de bovengrens onder nul ligt. Zonder zulke jaren vervalt de zin.
3. Een open jaar staat erbij, met dat het niet meetelt in het gemiddelde.

**De omslag** vergelijkt het antwoord met dat bij hetzelfde rendement en de andere kas:

- Van te kort naar over of geen groei, of andersom: "Met de gemiddelde kas over 2021–2025 draait dit om", met wat er
  dan uitkomt.
- Elk ander verschil in antwoord: "is de uitkomst anders", met wat er dan uitkomt. Dat geldt ook bij "geen groei" als
  het bedrijf gemiddeld meer uitkeerde dan het verdiende: er blijft dan niets over.
- Hetzelfde antwoord: geen melding, ook als het bedrag verschilt.

**Het omslagpunt** is het rendement waarbij de groei precies vraagt wat er gemiddeld overbleef. Het hangt af van het
kasbedrag en niet van het gekozen rendement. Het volgt uit dezelfde formule als de vereiste groei, andersom opgelost:

> gedragen groei = gemiddeld overgebleven ÷ kapitaal zonder kas
>
> omslagpunt = kasrendement + gedragen groei × (1 + kasrendement), met kasrendement = kas ÷ beurswaarde

| Wat de kaart zegt | Wanneer |
|---|---|
| "Omslagpunt: ≈ 7,0% rendement per jaar. Tot daar blijft er gemiddeld genoeg over, daarboven is er te kort." | geen van de bedragen is een grens |
| "Omslagpunt: hoogstens 5,4% rendement per jaar. Daarboven is er zeker te kort." | wat overbleef of de kas is hoogstens bekend, of het kapitaal minstens; bij een onder- en bovengrens telt de bovengrens |
| "Geen bruikbaar omslagpunt", met de gedragen groei en de rente | de gedragen groei ligt boven de rente op tienjaars staatsleningen; zo veel kan blijvende groei niet zijn |
| "Geen omslagpunt. Gemiddeld bleef er niets over voor groei." | het gemiddelde is zeker negatief |
| niets | de vereiste groei, het gemiddelde of het kapitaal is open |

Ontbreekt de rente, dan staat het omslagpunt er met de bestaande melding dat de groei niet is getoetst.
Is alleen de kas een ondergrens, dan is het omslagpunt "minstens" en is er tot daar zeker genoeg. Trekken grenzen het
beide kanten op, dan blijft het open.

**"Genoeg in x van y jaren"** blijft de bestaande telling en vervalt als de koers geen groei vraagt.

## Wat ik zie

Waar canvas en spec verschillen, geldt de spec.

- **Titel:** "Houdt het bedrijf genoeg winst over voor de groei die de koers vraagt?"
- **Uitlegregel** eronder, bij elk antwoord dezelfde: "Hoe hoger de koers, hoe harder het bedrijf moet groeien voor jouw
  rendement. Die groei kost geld. Hier zie je of de winst na dividend en inkoop daarvoor genoeg is."
- **Antwoord** met de zinnen, het omslagpunt in één decimaal, de omslag en
  "Aanname: het kapitaal groeit even hard als de koers vraagt.". De omslag heeft een knop die naar de andere kas
  wisselt. Rust het antwoord op een schatting, dan staat dat erbij in woorden.
- **Grafiek "Winst na dividend en inkoop":** per boekjaar één staaf vanaf de nullijn, en rechts op een eigen vlak
  een staaf voor het gemiddelde. Eén streeplijn toont wat de groei vraagt. Het stuk tussen het gemiddelde en de lijn is
  het antwoord: bij een tekort als leeg vak boven de staaf, met het bedrag ernaast. Een oordeel per jaar staat niet
  meer onder de staven.
- **Grenzen en open** houden hun huidige vorm: een licht vak met gestreepte rand voor grenzen en een grijs vlak voor
  open. Het lege vak begint bij de bovengrens van het gemiddelde. Is het antwoord open, dan is er geen leeg vak.
- **Negatieve staaf:** gearceerd, met "Meer uitgekeerd dan verdiend. Dit is niet vanzelf een kastekort." en een link
  naar **Draagt de kas de uitkering?**. Die kaart heeft nog geen anker.
- **Tik op een staaf**, ook met het toetsenbord: bij een jaar winst, dividend, inkoop en uitkomst; bij het gemiddelde
  wat overbleef, wat de groei vraagt en het verschil. Hele bedragen, elk met zijn status.
- **Twee keuzes:** het rendement (7, 8, 9 of 10%) en de kas (laatste jaar of gemiddelde). De kaart start op 8% en het
  laatste jaar en toont één variant tegelijk.
- **Bedragen** staan op 0,1 miljard als het gemiddelde 1 miljard of meer is, en anders in hele miljoenen. Die eenheid
  geldt voor de hele kaart en wisselt niet met een keuze. Vanaf 1.000 miljard is het biljoenen. Zou een bedrag dat
  geen nul is als 0,0 verschijnen, dan staat het in miljoenen met die eenheid erbij.
- **Hoe berekend?**, ingeklapt, bevat de som in hele bedragen, de som van het omslagpunt met twee decimalen, de
  5%-grens, elke zin en elk voorbehoud die nu onder de grafiek staan, en de tabel van **Bekijk bedragen**.
- **Telefoon:** de keuzes staan direct onder het antwoord, zodat je het ziet veranderen. Alles past zonder zijwaarts
  schuiven.
- **Gesprek en cijferpakket** houden alle scenario's zonder voorkeur, met dezelfde cijfers. Elk scenario krijgt het
  nieuwe antwoord erbij, elk kasbedrag zijn omslagpunt. **Bespreek** en het aanwijzen van cijfers blijven werken.
- De kaart geeft geen oordeel over de prijs en geen advies. Is de vereiste groei open, dan toont zij zoals nu alleen
  wat overbleef, met de reden. Banken en verzekeraars krijgen haar niet.

## Wie beslist

| Beslissing | Eigenaar |
|---|---|
| Bedragen, grenzen, verschil en telling | Analyse, [winstover.py](../../../backend/aimm/analyse/winstover.py), ongewijzigd |
| Het omslagpunt met zijn grens en de toets aan de rente | Analyse, met de formule en de rente van [vereistegroei.py](../../../backend/aimm/analyse/vereistegroei.py) |
| De uitleg van het omslagpunt | [rekenkader](../../../docs/theorie/ondernemingen/rekenkader.md#winst-over-voor-de-vereiste-groei); de bouwer vult het aan |
| Het antwoord met de 5%-grens, de jaren met meer uitkering dan winst, de omslag, en welke zin geldt | Analyse, [winstoverkaart.py](../../../backend/aimm/analyse/winstoverkaart.py) |
| Beeld, eenheid, afronding, de gekozen staaf en de twee keuzes | Rapportage, [winstover.tsx](../../../frontend/app/winstover.tsx), zonder een bedrag te vergelijken om een antwoord te kiezen |

De opgeslagen prijsuitkomsten worden volgens de bestaande werkwijze opnieuw berekend. De bouwer werkt de
[beschrijving van de kaart](../../../docs/ontwerp/design.md#de-kaart-bleef-er-winst-over-voor-die-groei) en de
verwijzingen naar haar oude titel bij.

**Bij botsing:**

- *De berekening blijft gelijk* gaat over de bestaande bedragen. Het woord mag wel veranderen: Ahold Delhaize gaat bij 8% en kas 2025
  van "over" naar "ongeveer gelijk", want 3,5 van 138,5 miljoen is 2,5%.
- *Een grens* gaat voor "ongeveer gelijk" en voor "geen groei".
- *De telling* gaat voor het nieuwe woord: zij blijft streng per jaar tellen, ook naast "ongeveer gelijk".
- *Het omslagpunt* is afgerond en het antwoord niet. Bij Shell ligt het op 6,99%, zodat de kaart "≈ 7,0%" zegt en er bij
  7% toch 12,5 miljoen te kort is. Het antwoord gaat voor; de exacte waarde staat onder **Hoe berekend?**.
- *Meer dan de rente* gaat bij het omslagpunt voor het getal. De antwoorden bij 7 tot 10% houden hun bestaande melding.
- *Het verschil* komt uit de hele bedragen. Het kan daardoor 0,1 afwijken van het verschil tussen de afgeronde bedragen.

## Acceptatietest eigenaar

Te bewijzen met de leveringen in de gedeelde broncache en de slotkoersen van 31 december 2026. De bouwer vergelijkt
eenmaal de oude en nieuwe uitkomsten; de acceptatie gebruikt dat bewijs voor dezelfde versie.

1. **Shell** (47,06 EUR) opent op 8% en kas 2025 met "Te kort: ≈ 2,4 miljard USD per jaar". Eronder staat dat gemiddeld
   2,6 overbleef en de groei ≈ 5,0 vraagt, dat Shell in 2023, 2024 en 2025 meer uitkeerde dan het verdiende, en dat het
   antwoord met de gemiddelde kas omdraait. Het omslagpunt is ≈ 7,0%, en ≈ 10,0% op de gemiddelde kas.
   In de grafiek vult een leeg vak de ruimte tussen 2,6 en 5,0. Tik op het gemiddelde: 2.557,8, ≈ 5.002,9 en ≈ 2.445,1 miljoen USD.
2. **Shell, de twee andere varianten.** Met de gemiddelde kas: "De koers vraagt geen groei", zonder telling. Met 7% en
   kas 2025: "Ongeveer gelijk"; de bedragen zijn ≈ 2.570,3 en ≈ 12,5 miljoen USD te kort.
3. **Shell, tik op 2025:** winst 17.837, dividend 8.472, inkoop 13.879 en uitkomst −4.514 miljoen USD. Er staat dat dit
   niet vanzelf een kastekort is. De link opent **Draagt de kas de uitkering?**.
4. **Hier gaat het het eerst mis: grenzen.**
   - Genuine Parts (116,59 USD) heeft bij 8% en de gemiddelde kas minstens 1,1 miljoen USD te kort. Dat blijft
     "Te kort: minstens …" en wordt niet "Ongeveer gelijk". Het gemiddelde ligt tussen 159 en 283 miljoen. Het
     omslagpunt is hoogstens 5,4% op de kas van 2025.
   - Micron (680,03 USD) vraagt bij 7% en kas 2026 minstens nul. Dat is "Open" en niet "De koers vraagt geen groei".
     Er is geen bruikbaar omslagpunt, want daar hoort 14,5% groei bij. De staaf van 2024 heet "−35 miljoen" en niet
     "−0,0".
5. **Sligro** (9,41 EUR) staat in miljoenen: minstens ≈ 33 te kort. 2020 is open, telt niet mee en heeft geen staaf van nul.
6. Op 375 pixels breed zijn bij Shell en Genuine Parts het antwoord, de keuzes, alle staven en de lijn te lezen zonder
   zijwaarts schuiven.
7. **Navertellen.** Erwin laat iemand die de kaart niet kent Shell zien. Die vertelt vraag en antwoord na, en zegt wat
   een staaf onder nul wel en niet betekent. Dit doet hij na de oplevering; de Loop wacht er niet op.

De kleinste automatische test bewaakt de twee antwoorden van punt 4.

## Buiten deze stap

- **Een andere berekening van de bestaande bedragen**, een eigen rendementseis, tien jaar of een kolom in Mijn aandelen.
- **Of de kas de uitkering draagt.** Dat beantwoordt de kaart waarnaar de link gaat.
- **Andere kaarten.** Hun cijfers en zinnen blijven gelijk. Alleen de uitkeringskaart krijgt een anker.

## Bronproef

Op 2 januari 2027 zijn de regels doorgerekend op de opgeslagen uitkomsten van de veertien aandelen met deze kaart, met
de koersen van 31 december 2026 (Samsung 30 december). Bedragen in miljoenen.

| | Gemiddeld | De groei vraagt | Verschil | Antwoord |
|---|---:|---:|---:|---|
| Shell 8%, kas 2025 | 2.557,8 | ≈ 5.002,9 | ≈ 2.445,1 te kort | Te kort |
| Shell 8%, gemiddelde kas | 2.557,8 | ≈ 0 | ≈ 2.557,8 over | Geen groei |
| Shell 7%, kas 2025 | 2.557,8 | ≈ 2.570,3 | ≈ 12,5 te kort | Ongeveer gelijk |
| Shell 10%, gemiddelde kas | 2.557,8 | ≈ 2.599,0 | ≈ 41,2 te kort | Ongeveer gelijk |
| Ahold Delhaize 8%, kas 2025 | 142,0 | ≈ 138,5 | ≈ 3,5 over | Ongeveer gelijk |
| TotalEnergies 7%, kas laatste jaar | 2.169,6 | 2.090,9 | 78,7 over | Ongeveer gelijk |
| Genuine Parts 8%, gemiddelde kas | 159–283 | minstens 284,4 | minstens 1,1 te kort | Te kort |
| ASML 10%, gemiddelde kas | 1.455,6 | minstens 1.458,8 | minstens 3,2 te kort | Te kort |
| Netflix 10%, gemiddelde kas | hoogstens 2.534,5 | 2.625,9 | minstens 91,4 te kort | Te kort |
| Micron 7%, kas 2026 | 18.144,6 | minstens 0 | open | Open |
| Nike 7%, gemiddelde kas | −891,4 | 0 | 891,4 te kort | Geen groei |

- **Waar de voor de hand liggende bouw faalt.** Wie alleen naar het getal kijkt en niet naar de grens, geeft bij Genuine
  Parts, ASML, Netflix en Micron het verkeerde antwoord. In de andere gevallen merkt hij niets.
- **Nike** vraagt geen groei en keerde gemiddeld toch meer uit dan het verdiende. Daarom noemt de eerste zin dat.
- **Samsung en Adyen** hebben geen vereiste groei. Zij houden één open scenario zonder lijn.
- **Het ontwerp** toont Shell, Sligro en Microsoft in zes schermen. Genuine Parts, met een onder- en bovengrens, is niet
  getekend. De drie antwoorden voor Shell zijn erin nagelopen; een nieuwe lezer heeft het nog niet gezien.

**Het omslagpunt**, nagerekend op dezelfde uitkomsten. Het valt overal tussen de rendementen waar het oordeel wisselt.

| | Gedragen groei | Kas laatste jaar | Gemiddelde kas |
|---|---:|---:|---:|
| Shell | 0,99% | ≈ 6,99% | ≈ 9,98% |
| Ahold Delhaize | 0,49% | ≈ 8,01% | ≈ 6,78% |
| TotalEnergies | 1,26% | 7,05% | 12,30% |
| Disney | 1,40% | 6,10% | 5,18% |
| Sligro | hoogstens 1,31% | hoogstens ≈ 3,51% | hoogstens ≈ 4,12% |
| Genuine Parts | hoogstens 2,69% | hoogstens 5,38% | hoogstens 7,99% |
| Nike | negatief | geen | geen |
| ASML | 8,17% | niet bruikbaar | niet bruikbaar |
| Microsoft | 9,58% | niet bruikbaar | niet bruikbaar |
| Micron | 14,52% | niet bruikbaar | niet bruikbaar |

Ook bij Netflix (hoogstens 7,13%) en Alphabet (hoogstens 8,92%) ligt de gedragen groei boven de rente. Zonder die toets
zou Micron een omslagpunt van hoogstens 23,3% tonen. De rente op 31 december 2026 was 5,21% in USD.
