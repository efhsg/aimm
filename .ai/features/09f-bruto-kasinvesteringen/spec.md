# Stap 09f — Bruto kasinvesteringen onderbouwen

**Status:** draft

**Voorstel voor de volgorde.** Na [09e](../.archive/09e-herkomst/spec.md) en vóór
[09](../09-groei-en-herinvestering/spec.md). Onderbouwing en vindplaatsen staan in
de [bronproef](../../../docs/onderzoek/bruto-kasinvesteringen.md).

## Resultaat

**Wat betaalde de onderneming voor bedrijfsmiddelen en hoeveel kas bleef er over?**

In **Verdienkracht → Van winst naar kas** wil ik zien hoeveel operationele
kasstroom na investeringen overblijft en hoe die zich verhoudt tot de
groepswinst. Ik wil per jaar kunnen onderscheiden of de betalingen zijn
veranderd of dat gegevens ontbreken. Via **Bekijk bedragen → Herkomst**
kan ik de bedragen en de grenzen van de vergelijking herleiden tot de publicatie.

Pas de [kernwaarde van AIMM](../../../CLAUDE.md#doel) toe. Een betrouwbaar
totaal volstaat voor deze vraag. Hoe de onderneming dat totaal over gebouwen
en software verdeelt, verandert de vrije kasstroom niet. Of de betaling voor
software in het totaal zit, kan de uitkomst wél veranderen. Richt de bouw en
de onafhankelijke beoordeling op dat onderscheid.

Bij Ahold Delhaize 2025 zie ik in miljoenen euro **6.989 − 2.564 = 4.425**
vrije kasstroom volgens Morningstar en **4.425 − 1.944 − 261 = 2.220**
na leases en rente. De betaling van 2.564 komt rechtstreeks uit de
kasstroomstaat en telt één keer. De oorspronkelijke XBRL-tag blijft zichtbaar.

## Wat de bron moet onderbouwen

Volg de [architectuur](../../../CLAUDE.md#architectuur) en de [definitie van vrije kasstroom](../../../docs/theorie/ondernemingen/doel-en-gegevens.md#historische-vrije-kasstroom).
Bruto kasinvesteringen omvatten betalingen voor bedrijfsmiddelen, inclusief
immateriële activa, vóór verkoopontvangsten. Overnames, financiële beleggingen
en toevoegingen zonder betaling vallen erbuiten.

Gebruik het passende gerapporteerde XBRL-totaal of de onderbouwde som van
afzonderlijke betalingen. Behoud de bestaande routes via standaardfeiten,
verankering, rekenrelaties en de segmentcontrole. Dezelfde economische
relatie heeft in ESEF en SEC dezelfde betekenis, ook bij een andere
formulering, taal of volgorde.

**Bij een smalle tag** kan de aankoop als uitgave in de investeringskasstroom
vaststaan terwijl onzeker is wat zij omvat. Onderzoek dan hoe de onderneming
die betaling in dezelfde publicatie verbindt met haar totale bruto
kasinvesteringen. Gebruik de gepubliceerde kasberekening om die relatie te
toetsen. Koppen en voetnoten helpen de juiste broncellen te vinden. Een
omschrijving, herhaald bedrag of passende som alleen bewijst de reikwijdte
niet. Een berekening voor uitsluitend materiële activa kan evengoed sluiten.

**Bij tegenbewijs** zoals een mogelijke extra aankoop, een gemengde betaling
of een afwijkend nettobedrag, zoek gericht uit wat het verschil verklaart.
Een ongespecificeerd overig saldo op zichzelf ontkracht een onderbouwd
totaal niet. Laat dat saldo onverdeeld. Als de reikwijdte onzeker blijft,
toon dan de bekende betaling met haar eigen betekenis en de concrete
beperking. Laat alleen de afhankelijke uitkomsten open. Behoud bruikbare
tussenstanden. Toon per vergelijking de meetellende jaren en hiaten.

**Voorbeeld uit de [bronproef](../../../docs/onderzoek/bruto-kasinvesteringen.md#bronproef-ahold-delhaize).**
Ahold koppelt de aankoop van vaste activa expliciet aan de bruto
kasinvesteringen. De getagde aankoop f-317 en verkoop f-319 sluiten in
2025 aan op de gepubliceerde netto-investeringen, **2.564 − 82 = 2.482**.
De verkoop verlaagt de bruto uitgave in AIMM niet. De mutatiestaten in
het onderzoek onderbouwen de referentiewaarden. De normale berekening
heeft die reconstructie niet nodig.

## Inpassing in AIMM

Gebruik de opgeslagen publicatie. Ophalen en opslag blijven gelijk.
De lezer levert feiten, relaties, context en vindplaatsen. De aansluiting
zelf kan in ongetagde tabelcellen of gegroepeerde tekstvakken staan. Bij
SEC zijn alleen de opgeslagen feiten, relaties, dimensies en eventuele
tekstblokken beschikbaar. Een pdf dient alleen als leeswijzer.

De strategie in de normalisatie beoordeelt de reikwijdte binnen dezelfde
groep, activiteiten, periode, valuta en schaal. Volg de juiste jaarkolom
en de bestaande keuze bij herzieningen. Respecteer de gerapporteerde
nauwkeurigheid. Bewaar de oorspronkelijke betaling één keer in de gedeelde
jaarcijfers. Verhoog de normalisatieversie voor de bestaande leveringen.

Analyse en rapportage gebruiken dezelfde jaarcijfers en de bestaande
formules. De herkomst toont de tag, het bedrag en de vindplaats van de
betaling en, waar nodig, de onderbouwing van de reikwijdte. Verwijs bij
een ongetagde cel naar tabel, rij en jaarkolom. Toon een gecombineerde
betaling nooit ook als afzonderlijk bewezen materiële aankoop.

## Behoud van bruikbare uitkomsten

In [09d](../.archive/09d-naamregels/implementation/report.md#veldverschillen-en-hun-reden)
verdwenen zes eerder bekende kasuitkomsten. Een vergelijking met alleen
de vorige versie kan zo'n verlies missen. Vergelijk met
`sh scripts/vergelijk.sh <startcommit>` de twintig leveringen en betrek
ook de onafhankelijk gecontroleerde bedragen uit de eigenaarstest.
Houd de referenties bij de proefgegevens, buiten de productiecode.
Vergelijk dezelfde bronversies. Maak zichtbaar welke uitkomsten veranderen,
welke jaren wegvallen en wat door een gewijzigde of ontbrekende levering
of een rekenfout niet kon worden getoetst.

Gebruik de bestaande negatieve proef met alleen tabeltekst en een kleine
bedrijfsonafhankelijke proef met een onderbouwd totaal. Controleer of de
uitkomst bij gelijkwaardige formuleringen behouden blijft en of een
beperking tot materiële activa of een strijdig nettobedrag bij dezelfde
aankoop terecht doorwerkt in de kasvergelijking.

Leg in `implementation/report.md` uit wat de verschillen betekenen voor de
belegger. Laat de onafhankelijke review de bronproeven en verschillen wegen.
Leg een inhoudelijke wijziging van een eerder bewezen uitkomst buiten de
opdracht met bron, oorzaak en gevolgen aan Erwin voor.

## Acceptatietest eigenaar

1. Open Ahold Delhaize in **Verdienkracht** zonder opnieuw op te halen.
   Controleer de vijfjaarsweergave en kies daarna **10 jaar**. De proeflevering
   heeft zes jaren. Vergelijk met de [publicaties](../../../docs/onderzoek/bruto-kasinvesteringen.md#bronproef-ahold-delhaize).
   Bedragen in miljoenen euro, uitgaven positief.

   | Jaar | Operationeel | Bruto | Vrij volgens Morningstar | Leases | Rente | Na leases en rente |
   |---|---:|---:|---:|---:|---:|---:|
   | 2020 | 6.343 | 2.659 | 3.684 | 1.584 | 149 | 1.951 |
   | 2021 | 5.468 | 2.371 | 3.097 | 1.569 | 138 | 1.390 |
   | 2022 | 6.110 | 2.490 | 3.620 | 1.755 | 174 | 1.691 |
   | 2023 | 6.466 | 2.434 | 4.032 | 1.815 | 226 | 1.991 |
   | 2024 | 6.224 | 2.299 | 3.925 | 1.743 | 230 | 1.952 |
   | 2025 | 6.989 | 2.564 | 4.425 | 1.944 | 261 | 2.220 |

2. Controleer voor 2021–2025 de totalen **19.099** vrij en **9.244** na
   leases en rente. Operationele kasstroom gedeeld door groepswinst blijft
   **31.257 / 10.694 = 292,3%**. Alle vijf jaren tellen mee. Met 2020 erbij
   zijn de kastotalen **22.783** en **11.195**. Aholds eigen definitie van
   vrije kasstroom (2.600 in 2025) vervangt geen van de AIMM-uitkomsten.
3. Klap bij 2025 de **Herkomst** van de bruto investeringen uit. Volg de
   gerapporteerde aankoop f-317 naar de koppeling met de bruto kasinvesteringen.
   Controleer de verkoop f-319 en **2.564 − 82 = 2.482** netto. De 61 aan overige
   kasstromen blijft apart. Controleer bij 2020 de afronding van **2.659 − 108**
   tegenover de gepubliceerde **2.550**. Controleer dat de uitkomst behouden
   blijft zonder uitsplitsing van de toevoegingen. Bij alleen tabeltekst
   of een strijdig nettobedrag zie ik de bekende betaling en de beperking.
4. Controleer in miljoenen USD bij **Alphabet 2025** dat de 91.447 aan
   materiële aankopen zichtbaar blijft en de gemengde 1.592 geen bewezen
   totaal oplevert. **Apple 2025** behoudt 12.715 en **Disney 2025** 8.024.
   Controleer bij [Sanofi en Air Liquide](../../../docs/onderzoek/groei-en-herinvestering.md)
   respectievelijk de grens tussen groep en voortgezette activiteiten en
   het eenmaal meetellen van dezelfde aankoop. Leg deze aanvullende proeven
   apart vast als ze buiten de twintig leveringen vallen.
5. Controleer het verschillenoverzicht en het oordeel van de onafhankelijke
   review. Laat in de geïsoleerde proef zien dat een weggevallen bewezen
   betaling ook wordt gemeld als beide vergeleken versies haar missen.
   De bewaarde negatieve proef en de nieuwe positieve proef slagen
   beide. `sh scripts/check.sh` slaagt en `sh scripts/architectuur.sh` meldt
   nul schendingen.

**Overgang naar 09.** Bij acceptatie van 09f moet de eigenaarstest van 09
weer uitgaan van de bewezen bruto bedragen voor 2023–2025. De eerdere
verwachting *open* geldt voor de situatie zonder voldoende bewijs. Bij
afschrijvingen van 2.133 / 2.144 / 2.186 zijn de verschillen 301 / 155 / 378
en het gemiddelde 278. Deze vergelijking en de schatting van de vervangingsbehoefte
blijven onderdeel van 09. Stap 09f verandert de winst, operationele kasstroom,
waardering en andere financiële modellen niet.
