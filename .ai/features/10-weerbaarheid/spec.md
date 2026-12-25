# 10 — Kan het bedrijf een klap aan?

**Status:** draft

## Resultaat

**Wat bleef er over toen het tegenzat, en wat blijft er over als dat nu weer gebeurt?**

Op **Verdienkracht** beantwoordt één kaart dat bij een reguliere onderneming met één maat: hoeveel keer is het gedekt?
Ik zie elk jaar het resultaat tegenover de rente, en recht daaronder de kas tegenover wat binnen een jaar vervalt.

| | Resultaat dekt de rente | Kas dekt wat binnen een jaar vervalt |
|---|---|---|
| Ahold Delhaize | 2024: 3,7 keer · 2025: 4,3 keer · na een daling als 2022–2024: 3,2 keer | 2024: 1,3 keer · 2025: 1,0 keer |
| Shell | 2020: verlies · 2025: 5,9 keer | 2020: 1,9 keer · 2025: 3,3 keer |

Nu toont AIMM geen kas, schuld of rentelast. Straks zie ik dat Shell in 2020 verlies maakte, maar bijna twee keer de kas had
voor de leningen, leases en andere financiële verplichtingen die binnen een jaar vervielen.

Dat berust op de balans, de winststaat en de rekenrelaties in de jaarverslagen van de gedeelde broncache.
Er is geen nieuwe bron nodig en geen bedrag uit tabeltekst.

De [schets](../../../docs/ontwerp/weerbaarheid/kaart.html) toont dezelfde kaart voor alle 15 ondernemingen uit de
bronproef, breed en op een telefoon. Zij volgt het [ontwerp](../../../docs/ontwerp/design.md). De betekenis van
kas, schuld en rentelast staat bij de
[benodigde gegevens](../../../docs/theorie/ondernemingen/doel-en-gegevens.md#benodigde-gegevens), nummers 6, 14 en 15.

## Wat ik zie

**Bovenaan het antwoord** in hooguit twee zinnen met de getallen. AIMM noemt een bedrijf niet sterk of zwak en hanteert geen norm.

**Eén beeld met twee rijen op dezelfde jaarkolommen:**

1. **Resultaat tegenover rente.**
2. **Kas tegenover wat binnen een jaar vervalt.**

Beide rijen hebben dezelfde staaf. Grijs is wat nodig is en gedekt wordt. De merkkleur erboven is wat overblijft. Gearceerd is een
tekort. Boven elke staaf staat hoeveel keer het gedekt is, eronder staan de bedragen. Onder de kas staat ook het totaal aan
financiële verplichtingen; op een telefoon staat dat onder **Bekijk bedragen**. Elke rij heeft een eigen schaal vanaf nul.

- **Verlies** hangt gearceerd onder de nullijn, met het woord "verlies" in plaats van een verhouding.
- **Het krapste jaar** is het jaar waarin het resultaat de rente het minst dekte. De kolom heet zo. Het nieuwste jaar heet "nu".
- **Een grens** heeft een lichter vak met gestreepte rand en "≥" of "≤". Een benadering heeft "≈". De legenda legt het teken uit.
  Kan de waarde aan beide kanten van 1 liggen, dan volgt er geen conclusie uit.
- **Een bedrag ontbreekt.** Er staat "open" in plaats van een staaf. Het bedrag dat wel bekend is, blijft eronder staan.
- **Een hele rij ontbreekt.** De rij blijft laag, met "open" en één regel met de reden.
- **Telefoon.** Hetzelfde raster een kwartslag gedraaid: één regel per jaar, resultaat links en kas rechts.

**Rechts, achter een streeplijn, één kolom "stel": de zwaarste eerdere tegenvaller, toegepast op nu.** Hier eindigt de historie.

| Wat de jaren laten zien | Wat de kolom toont |
|---|---|
| Een of meer verliesjaren | "Verlies", met het krapste jaar. Er staat geen bedrag, want een verlies is niet om te rekenen naar nu |
| Wel een daling, geen verlies | Het nieuwste resultaat min de grootste procentuele daling van een jaar naar een later jaar, tegenover de rente van nu |
| Nooit een daling | Geen kolom. De kaart zegt dat deze jaren niet laten zien hoe het bedrijf een tegenvaller opvangt |
| Het nieuwste jaar is een verlies of open | Geen kolom |

Eén zin eronder noemt de jaren, het percentage en de uitkomst, en zegt dat het een rekensom is en geen verwachting.

**De kaart gebruikt altijd alle beschikbare jaren, tot tien.** De keuze voor vijf of tien jaar geldt hier niet, en de kaart zegt dat.
Krappe jaren zijn zeldzaam: met vijf jaar vallen de verliezen van Shell en Disney in 2020 net buiten beeld.

**Bekijk bedragen**, **Herkomst**, het cijferpakket en de opdracht voor een specialist bevatten dezelfde uitkomsten.

## Waar de bedragen vandaan komen

Een rechtstreeks gemeld standaardbedrag gaat altijd voor. Een afleiding telt alleen als dat ontbreekt.

**Kas.** Geldmiddelen en kasequivalenten, plus kortlopende beleggingen die op de balans een eigen standaardpost hebben.
Een post die ook iets anders kan bevatten, zoals "overige kortlopende financiële activa", telt niet mee en staat onder **Herkomst**.

**Rentelast.** In deze volgorde:

1. De gemelde brutorentelast. Staat de rente op leases er als aparte post naast, dan telt die erbij op.
2. Alleen de totale financieringslasten zijn gemeld. Die zijn minstens zo hoog als de rente, dus de dekking is "minstens".
3. Geen van beide is gemeld, maar de betaalde rente wel: "≈", op betaalde rente. Dat telt alleen als de betaalde leaserente
   een eigen post heeft en geen van de posten in enig beschikbaar jaar negatief is. Een negatief bedrag bewijst dat er
   ontvangen rente af is.
4. Alleen een saldo van rentelasten en rentebaten is gemeld: open.

Het teken en de plaats volgen uit de rekenrelaties. Disney meldt zijn rentelast als negatief bedrag. Bij meer rentebedragen
telt het bedrag tussen bedrijfsresultaat en winst voor belasting. Splitst de balans de schuld naar bedrijfsonderdeel, zoals bij
Ford, dan kan een deel van de rente al in de bedrijfslasten zitten. De dekking is dan "hoogstens".

**Financiële verplichtingen.** Alles wat het bedrijf aan geldgevers, verhuurders en andere financiers moet betalen: leningen,
leases en overige financiële verplichtingen, elk precies eenmaal. Handelsschulden en derivaten horen er niet bij. Belastingen,
voorzieningen, pensioenen en contractverplichtingen zijn niet financieel. De balans telt zelf op tot haar totaal; daarmee is
elke verplichting te plaatsen.

| Wat de publicatie laat zien | Wat ik zie |
|---|---|
| Elke financiële verplichting heeft een eigen post, of staat in de rekenrelaties onder een financieel subtotaal | Vast bedrag |
| Een leasebedrag staat niet zelf op de balans, maar de publicatie wijst in XBRL de post aan waarin het zit | Vast bedrag. Zit het al in een schuldpost, dan telt het niet nog eens |
| Een post staat alleen per bedrijfsonderdeel op de balans | Vast bedrag als de som van de onderdelen het groepstotaal precies laat sluiten, anders open |
| Leases ontbreken als post, en elke andere verplichting kan volgens haar standaardbegrip geen lease of lening zijn | Vast bedrag, "afgeleid volgens AIMM": de leases zitten in de leningen |
| Er blijven posten over die financieel kunnen zijn | "Hoogstens" met die posten erbij. **Herkomst** noemt ze, met wat minstens vaststaat |
| Een deel van de leases is niet gemeld en niet te plaatsen | "Minstens", met wat ontbreekt |
| De balans heeft geen bruikbare rekenrelaties | Open, met de reden |

De woorden "minstens" en "hoogstens" in deze tabel gelden voor de verplichtingen. Bij de dekking door de kas draaien ze om.

Welke standaardbegrippen financieel zijn, staat in de koppeltabel per verslaggevingsgrondslag. Een extensiebegrip telt alleen
via verankering of rekenrelaties, nooit op naam. Verplichtingen bij activa die voor verkoop worden aangehouden tellen niet mee;
**Herkomst** noemt hun totaal als het er is.

**Wat binnen een jaar vervalt.** Dezelfde posten, voor zover de balans ze onder de kortlopende verplichtingen telt.

**Verschil met bruto schuld.** Nummer 15 telt alleen leningen en leases en dient straks de waardering. Deze kaart vraagt wat er
betaald moet worden. Daarom tellen ook opgelopen rente, deposito's en andere financiële posten mee. De kaart noemt dit bedrag
nergens "bruto schuld".

Een verandering staat er alleen als beide jaren vaststaan. Tussen twee grenzen valt geen verandering te lezen.

## Bronproef

Op 25 december 2026 zijn de leveringen in de gedeelde broncache doorgerekend voor 16 reguliere ondernemingen, over alle
beschikbare jaren tot tien. Bedragen zijn in miljoenen in de valuta van het verslag.

| Onderneming | Krapste jaar | Resultaat dekt de rente, toen → nu | Kas dekt wat binnen een jaar vervalt, toen → nu |
|---|---|---|---|
| Sligro | 2023 | minstens 0,9 → minstens 2,4 | 0,3 → 0,4 |
| Shell | 2020 | verlies → 5,9 | 1,9 → 3,3 |
| Disney | 2020 | verlies → 7,9 | hoogstens 3,1 → 0,8 |
| Micron | 2023 | verlies → 937 | 24,9 → hoogstens 78,1 |
| Iberdrola | 2024 | minstens 2,2 → minstens 2,4 | 0,2 → 0,2 |
| Ahold Delhaize | 2024 | 3,7 → 4,3 | 1,3 → 1,0 |
| UnitedHealth | 2025, nu | 4,7 | hoogstens 4,0 |
| Philip Morris | 2023 | 7,6 → 9,4 | 0,4 → 1,2 |
| Walmart | 2020 | 8,0 → 11,0 | 1,1 → 0,8 |
| Air Liquide | 2020 | ≈ 12,5 → ≈ 18,8 | 0,7 → 0,7 |
| Ford | 2025, nu | verlies | 0,4 |
| LVMH | open | open | nu 0,7 |

Netflix, ASML en Alphabet staan in de schets. Kas is hier zonder kortlopende beleggingen.

**Wat voegt de kolom "stel" toe?** Zij scheidt ondernemingen die nu ongeveer even ruim lijken.

| Zwaarste eerdere tegenvaller | Ondernemingen, dekking nu → stel |
|---|---|
| Verlies | Shell 5,9, Disney 7,9 en Micron 937 → verlies |
| Daling | Sligro minstens 2,4 → minstens 0,8 · Iberdrola minstens 2,4 → minstens 2,1 · UnitedHealth 4,7 → 2,8 · Ahold Delhaize 4,3 → 3,2 · Philip Morris 9,4 → 8,4 · Walmart 11,0 → 8,7 · Netflix 17,2 → 15,6 · Alphabet 175 → 167 |
| Nooit gedaald in de beschikbare jaren | ASML, Air Liquide |
| Geen kolom | Ford (nu verlies), LVMH (open) |

De twee rijen samen onderscheiden de gevallen. Shell en Micron maakten verlies, maar hadden kas. Alleen bij Sligro kan het
resultaat in het krapste jaar onder de rente hebben gelegen terwijl ook de kas tekortschoot. Ford is het enige bedrijf waar dat
nu zo is. Ook Iberdrola, Walmart, Air Liquide en LVMH hebben minder kas dan er vervalt. De tweede rij is dus op zichzelf geen alarm en staat daarom onderaan.

**Hoe vaak is het antwoord bruikbaar?** Over de laatste vijf jaar, 75 bedrijfsjaren van 15 ondernemingen:

| | Vast | Grens | Benadering | Open |
|---|---:|---:|---:|---:|
| Financiële verplichtingen, totaal | 57 | 17 | – | 1 |
| Waarvan binnen een jaar | 57 | 17 | – | 1 |
| Rente tegenover bedrijfsresultaat | 45 | 19 | 5 | 6 |

Met alleen leningen en leases stonden 43 van de 75 vast. Geen bedrag dat toen vaststond, is veranderd.
Kas is in elk van die jaren bekend. NextEra telt niet mee: daar ontbreken de indieningen zelf in de cache.

**Wat open blijft, en waarom.**

- **LVMH, rentedekking.** AIMM heeft er geen bedrijfsresultaat, omdat LVMH het resultaat van deelnemingen erin opneemt. LVMH meldt
  ook geen brutorente. De betaalde rente is over 2021 −71 naast 231 aan leases, dus een saldo. Een hersteld bedrijfsresultaat
  alleen lost dit niet op.
- **Iberdrola 2021.** De balans heeft geen bruikbare rekenrelaties.
- **Sligro 2020.** Het bedrijfsresultaat ontbreekt.

**Is betaalde rente goed genoeg?** Bij 9 ondernemingen staan in 74 jaren beide bedragen. Bij Ahold Delhaize ligt de betaalde rente
68% tot 73% te laag, omdat de leaserente er geen eigen post heeft. Daarom geldt die voorwaarde. In de andere 68 jaren is het
verschil in de helft hooguit 7%, in 3 jaren meer dan 25%, met 86% als grootste. Voor Air Liquide verandert dat de lezing niet: ook met
dubbele rente is de dekking ruim boven 1.

**Ford.** De schuldposten staan er alleen per onderdeel. In 2021–2025 sluit hun som elk jaar precies op het groepstotaal.
Van de 57.302 aan kortlopende schuld in 2025 hoort 51.752 bij Ford Credit, dat er leningen aan klanten tegenover heeft staan.
De kaart noemt die verdeling onder het beeld.

**Klopt de plaatsing?** De toelichtingen dienden alleen als controle achteraf.

| Onderneming, 2025 | Volgens deze regels | Volgens de toelichting |
|---|---|---|
| Shell | 75.643 | 75.643, waarvan 28.933 leases |
| ASML | 4.390 tot 7.297 | 4.642: 4.390 leningen en 251 leases |
| Ahold Delhaize | 18.892 | 18.403: 5.503 leningen, 11.974 leases, 926 kortlopend |

Bij Ahold Delhaize ligt het bedrag over 2022–2025 2,5% tot 3,7% boven de leningen en leases uit de toelichting. Dat past bij de
overige financiële verplichtingen die hier meetellen. Die tabel lezen verandert het oordeel niet. Daarom gebruikt deze stap geen tekst uit een XBRL-tekstblok.

## Acceptatietest eigenaar

1. **Ahold Delhaize.** Het resultaat dekt de rente 3,7 keer in 2024 en 4,3 keer in 2025 (3.542 / 815). De kas dekt 1,3 en
   1,0 keer (3.605 / 3.582). Het totaal is 18.892. Rechts van de streeplijn staat 3,2 keer (2.617 / 815), na −26,1% zoals van 2022 naar 2024.
2. **Shell, met het scherm op vijf jaar.** Het krapste jaar is 2020 met "verlies". De kas dekte toen 1,9 keer (31.830 / 16.899).
   De staaf van −25.530 hangt onder de nullijn. De kolom "stel" zegt "verlies". Het totaal heet "afgeleid volgens AIMM".
3. **Micron.** Bij 2023 staat "verlies" zonder verhouding. Boven 2026 staat 937 keer. De kolom "stel" zegt "verlies".
4. **Disney.** Het totaal over 2026 is 47.886: 44.473 leningen en 3.413 leases, elk eenmaal geteld.
5. **Iberdrola.** De kas dekt 0,2 keer (3.670 / 16.857), met een gearceerd tekort. Handelsschulden en derivaten zitten niet in dat bedrag.
6. **Air Liquide, Ford en LVMH.** Air Liquide toont ≈ 18,8 met "op betaalde rente" (4.946 / 263). Ford toont over 2025 "verlies" en
   0,4 keer (23.356 / 57.869), met het deel van Ford Credit. Bij LVMH is de eerste rij open met de reden en staat de tweede er wel.
7. Open het cijferpakket van Ahold Delhaize en bekijk de kaart op een telefoon. De uitkomsten uit 1 staan er ook.

## Wat deze kaart niet bewijst

- **EU naast VS.** Onder US GAAP zit de rente in operationele leases in de bedrijfslasten, onder IFRS in de rentelast.
  Bij een Amerikaanse onderneming staat dat bij de rentedekking.
- **Geen verwachting.** De kolom "stel" herhaalt alleen wat in de beschikbare jaren gebeurde. Een volgende klap kan zwaarder zijn, en de rente kan stijgen terwijl het resultaat daalt.
- **Minder kas dan er vervalt is geen bewijs van nood.** Walmart had in 2026 10.727 kas tegenover 12.625. Kredietruimte en nieuwe kasstroom staan er niet bij.
- **Financieringsbedrijf in de groep.** Bij Ford staan tegenover de schuld van Ford Credit leningen aan klanten. De tweede rij oogt daardoor krapper dan bij een gewone fabrikant.
- **EU naast VS bij overige posten.** Amerikaanse balansen noemen overige financiële verplichtingen vaak niet apart. Ze blijven dan buiten beeld.
- **Meer kas is geen garantie.** Handelsschulden en andere rekeningen vragen ook kas.
- **Topjaar.** De dekking van nu kan vleien: Micron staat op 937 keer, drie jaar na een verlies. Daarom staan alle jaren en de kolom "stel" ernaast.
- **Boekjaareinde.** Kas en schuld zijn standen van één dag.

## Buiten deze stap

- **Het bedrijfsresultaat van LVMH.** Dat besluit ligt bij de Normalisatie en raakt ook marge en rendement.
- **Aflossingsschema, kredietruimte en convenanten.** Die staan vooral in tekst en tabellen. De kaart splitst alleen binnen en na een jaar.
- **Geactiveerde rente.** Alleen de rente in het resultaat telt.
- **Nettoschuld, geïnvesteerd kapitaal en ondernemingswaarde.** Dat hoort bij de waardering vanaf stap 13.
- **Een verwachting of een eigen scenario.** De kolom "stel" gebruikt alleen een daling die het bedrijf zelf heeft laten zien.
- **Banken en verzekeraars.** Schuld en rente betekenen daar iets anders.
