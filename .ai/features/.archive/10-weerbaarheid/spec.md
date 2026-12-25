# 10 — Kan het bedrijf een klap aan?

**Status:** accepted

## Resultaat

**Wat bleef er over toen het tegenzat, en wat blijft er over als dat nu weer gebeurt?**

Op **Verdienkracht** beantwoordt één kaart dat bij een reguliere onderneming met één maat: hoeveel keer is het gedekt?
Ik zie elk jaar het resultaat tegenover de rente, en recht daaronder de kas tegenover wat binnen een jaar vervalt.

| | Resultaat dekt de rente | Kas dekt wat binnen een jaar vervalt |
|---|---|---|
| Ahold Delhaize | 2024: 3,7 keer · 2025: 4,3 keer · na een daling als 2022–2024: 3,2 keer | 2025: 3.605 miljoen EUR kas, dekking onzeker zolang de overige verplichtingen onvoldoende zijn uitgesplitst |
| Micron | 2023: verlies · 2026: 937 keer | 2023: zelfs alle kortlopende verplichtingen samen waren kleiner dan de kas |

Ook bij verlies zie ik of de kas volstond voor wat binnen een jaar aan financiers verviel, voor zover de grenzen dat bewijzen. Anders zie ik wat onzeker of open blijft.

Dat berust op de balans, de winststaat en de rekenrelaties in de jaarverslagen van de gedeelde broncache.
Er is geen nieuwe bron nodig en geen bedrag uit tabeltekst.

De [schets](../../../../docs/ontwerp/weerbaarheid/kaart.html) toont alleen de vorm, volgens het [ontwerp](../../../../docs/ontwerp/design.md).
Haar kasbedragen, grenzen en conclusies in de tweede rij zijn verouderd en hoeven niet te worden bijgewerkt.
De bronproef hieronder is leidend. De betekenis van
kas, schuld en rentelast staat bij de
[benodigde gegevens](../../../../docs/theorie/ondernemingen/doel-en-gegevens.md#benodigde-gegevens), nummers 6, 14 en 15.

## Wat ik zie

**Bovenaan het antwoord** in hooguit twee zinnen met de getallen. AIMM noemt een bedrijf niet sterk of zwak en hanteert geen norm.

**Eén beeld met twee rijen op dezelfde jaarkolommen:**

1. **Resultaat tegenover rente.**
2. **Kas tegenover wat binnen een jaar vervalt.**

Beide rijen hebben dezelfde staaf. Grijs is wat nodig is en gedekt wordt. De merkkleur erboven is wat overblijft. Gearceerd is een
tekort. Boven elke staaf staat hoeveel keer het gedekt is, eronder staan de bedragen. Onder de kas staat ook het totaal aan
financiële verplichtingen; op een telefoon staat dat onder **Bekijk bedragen**. Elke rij heeft een eigen schaal vanaf nul.

- **Verlies** hangt gearceerd onder de nullijn, met het woord "verlies" in plaats van een verhouding.
- **Het krapste jaar** is het jaar met de laagste rentedekking als de volgorde vaststaat. Bij een onzekere volgorde
  staat er bijvoorbeeld "laagste ondergrens" of "laagste schatting". Bij verlies volstaat "verliesjaar".
  Het nieuwste jaar heet "nu".
- **Een grens** heeft een lichter vak met gestreepte rand en "≥" of "≤". Een benadering heeft "≈". De legenda legt het teken uit.
  Toon beide grenzen zodra ze bekend zijn, bij het bedrag en bij de dekking. Beoordeel vóór afronding.
  Ligt de hele band onder 1, dan is er een tekort. Vanaf 1 is er genoeg, boven 1 een overschot.
  Ook één grens kan dit bewijzen. Blijven tekort en voldoende dekking beide mogelijk, zeg dan dat het onzeker is.
  Toon rond 1 genoeg precisie om de conclusie te kunnen volgen.
- **Geen bruikbare grens of bedrag.** Er staat "open" in plaats van een staaf. Het bekende bedrag blijft eronder staan.
- **Een hele rij ontbreekt.** De rij blijft laag, met "open" en één regel met de reden.
- **Telefoon.** Hetzelfde raster een kwartslag gedraaid: één regel per jaar, resultaat links en kas rechts.

**Rechts, achter een streeplijn, één kolom "stel": de zwaarste bekende tegenvaller, toegepast op nu.** Hier eindigt de historie.

Vergelijk voor de rentedekking alleen bekende dekkingen en voor de daling alleen bekende bedrijfsresultaten.
Noem bij hiaten in het antwoord en bij "stel" (ook als die kolom vervalt) de ontbrekende jaren voor die vergelijking.
Beperk de conclusie dan tot de bekende jaren.

| Wat de jaren laten zien | Wat de kolom toont |
|---|---|
| Een of meer verliesjaren | "Verlies", met het verliesjaar of de verliesjaren. Er staat geen bedrag, want een verlies is niet om te rekenen naar nu |
| Wel een daling, geen verlies | Het nieuwste resultaat min de grootste procentuele daling van een jaar naar een later jaar, tegenover de rente van nu |
| Geen daling gezien | Geen kolom. De kaart zegt dat deze jaren niet laten zien hoe het bedrijf een tegenvaller opvangt |
| Het nieuwste jaar is een verlies of open | Geen kolom |

Eén zin eronder noemt de jaren, het percentage en de uitkomst, en zegt dat het een rekensom is en geen verwachting.

**De kaart gebruikt altijd alle beschikbare jaren, tot tien.** De keuze voor vijf of tien jaar geldt hier niet, en de kaart zegt dat.
Krappe jaren zijn zeldzaam: met vijf jaar vallen de verliezen van Shell en Disney in 2020 net buiten beeld.

**Bekijk bedragen**, **Herkomst**, het cijferpakket en de opdracht voor een specialist bevatten dezelfde uitkomsten.

## Waar de bedragen vandaan komen

Een rechtstreeks gemeld standaardbedrag gaat altijd voor. Een afleiding telt alleen als dat ontbreekt.

**Kas.** Geldmiddelen en kasequivalenten, plus kortlopende beleggingen die op de balans een eigen standaardpost hebben.
Tel beleggingen die al in een totaal zitten eenmaal. Een post die ook iets anders kan bevatten,
zoals "overige kortlopende financiële activa", telt niet mee en staat onder **Herkomst**.

**Rentelast.** In deze volgorde:

1. De gemelde brutorentelast. Staat de rente op leases er als aparte post naast, dan telt die erbij op.
2. Alleen de totale financieringslasten zijn gemeld. Die zijn minstens zo hoog als de rente, dus de dekking is "minstens".
3. Geen van beide is gemeld, maar de betaalde rente wel: "≈", op betaalde rente. Dat telt alleen als de betaalde leaserente
   een eigen post heeft en geen van de posten in enig beschikbaar jaar negatief is. Een negatief bedrag bewijst dat er
   ontvangen rente af is.
4. Alleen een saldo van rentelasten en rentebaten is gemeld: open.

Het teken en de plaats volgen uit de rekenrelaties. Disney meldt zijn rentelast als negatief bedrag. Bij meer rentebedragen
telt het bedrag tussen bedrijfsresultaat en winst voor belasting. Splitst de balans de schuld naar bedrijfsonderdeel, zoals bij
Ford, dan kan een deel van de rente al in de bedrijfslasten zitten. Die rente verhoogt bij terugtelling zowel het
resultaat als de rentelast met hetzelfde bedrag. Bij positieve afzonderlijke rente is de ongeronde verhouding boven 1
dus "hoogstens", tussen 0 en 1 inclusief 0 "minstens" en bij 1 precies 1. Zo wordt 50 / 100 bij 100 extra rente
150 / 200. Onder 1 blijft er een tekort. Vermeld bij verlies "verlies na rente in de bedrijfslasten".
Of er vóór die rente verlies was, staat dan niet vast.

**Financiële verplichtingen.** Alles wat het bedrijf aan geldgevers, verhuurders en andere financiers moet betalen: leningen,
leases en overige financiële verplichtingen, elk precies eenmaal. Handelsschulden en derivaten horen er niet bij. Belastingen,
voorzieningen, pensioenen en contractverplichtingen zijn niet financieel. Een sluitende balans bewijst de som.
Of de samenstelling vaststaat, volgt uit de begrippen en rekenrelaties.

| Wat de publicatie laat zien | Wat ik zie |
|---|---|
| Een bedrag hoort aantoonbaar bij de financiële verplichtingen | Tel het eenmaal. Een lease in een schuldpost zit er al in. Een som per bedrijfsonderdeel moet aansluiten op het groepstotaal |
| Leases ontbreken als post en alle andere posten sluiten leases uit | De leases zitten in de leningen, "afgeleid volgens AIMM" |
| Een ontbrekend bedrag, zoals een lease, past niet aantoonbaar binnen de meegetelde posten | Alleen "minstens" het zekere deel. Zonder bruikbare grens blijft het bedrag open |
| De balans heeft geen bruikbare rekenrelaties | Open, met de reden |

Pas dit bij IFRS en US GAAP apart toe op het totaal en op wat binnen een jaar vervalt.

- **Ondergrens.** De som van de zekere financiële bedragen.
- **Bovengrens.** Tel daar elke post bij die nog financiering kan bevatten. Dat geldt bij elke onderneming ook voor een
  gemengd financieel subtotaal en voor verzamelbegrippen als "handels- en overige schulden" of "crediteuren en
  overlopende posten". Haal bekende uitgesloten en al getelde delen er eerst uit. Een hele post valt alleen af als zijn
  standaardbegrip, of het begrip waaronder de rekenrelaties hem plaatsen, een handelsschuld, derivaat of
  niet-financiële post is. Een ontbrekende lease die in zo'n post past, verhoogt de grens niet verder.
- **Weergave.** Het bedrag staat alleen vast als beide grenzen samenvallen. Is er alleen een positieve bovengrens, toon
  dan alleen de minimumdekking. Ontbrekend is geen nul. Noem de onzekerheid bij het bedrag en de posten onder **Herkomst**.

Deel de kas door de hoogste verplichting voor de laagste dekking en omgekeerd. Deel nooit door nul.
Arceer alleen het tekort dat zelfs bij de laagste verplichting overblijft.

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

| Onderneming | Voorbeeldjaar | Resultaat dekt de rente, toen → nu |
|---|---|---|
| Sligro | 2023, laagste bekende ondergrens (2020 open) | minstens 0,9 → minstens 2,4 |
| Shell | 2020 | verlies → 5,9 |
| Disney | 2020 | verlies → 7,9 |
| Micron | 2023 | verlies → 937 |
| Iberdrola | 2024, laagste ondergrens | minstens 2,2 → minstens 2,4 |
| Ahold Delhaize | 2024 | 3,7 → 4,3 |
| UnitedHealth | 2025, nu | 4,7 |
| Philip Morris | 2023 | 7,6 → 9,4 |
| Walmart | 2020, laagste bovengrens | 7,9 → hoogstens 12,9 |
| Air Liquide | 2022, laagste schatting (2020 en 2021 open) | ≈ 15,9 → ≈ 18,8 |
| Ford | 2025, nu | verlies na rente in de bedrijfslasten |
| LVMH | open | open |

Netflix, ASML en Alphabet staan in de schets. Bij ASML is 61,3 in 2024 de laagste ondergrens. De werkelijke dekking kan hoger zijn dan die van 2023 (minstens 62,6).

**Wat voegt de kolom "stel" toe?** Zij scheidt ondernemingen die nu ongeveer even ruim lijken.

| Zwaarste bekende tegenvaller | Ondernemingen, dekking nu → stel |
|---|---|
| Verlies | Shell 5,9, Disney 7,9 en Micron 937 → verlies |
| Daling | Sligro minstens 2,4 → minstens 0,8 (2020 open) · Iberdrola minstens 2,4 → minstens 2,1 · UnitedHealth 4,7 → 2,8 · Ahold Delhaize 4,3 → 3,2 · Philip Morris 9,4 → 8,4 · Walmart hoogstens 12,9 → hoogstens 10,1 · Netflix 17,2 → 15,6 · Alphabet 175 → 167 |
| Nooit gedaald in de beschikbare jaren | ASML, Air Liquide |
| Geen kolom | Ford (nu verlies), LVMH (open) |

**Wat verandert door kortlopende beleggingen?** Bedragen in miljoenen USD.

- [Micron, balans per 31 augustus 2023](https://www.sec.gov/Archives/edgar/data/723125/000072312523000077/mu-20231130.htm).
  De kas is 8.577 + 1.017 = 9.594. Zelfs het totaal kortlopend van 4.765 (278 schuld, 3.958 crediteuren en
  overlopende posten, 529 overig) geeft ruim twee keer dekking. De proef vond 344 aan leningen en leases.
  Met die uitsplitsing ligt de dekking tussen 9.594 / 4.765 en 9.594 / 344, dus circa 2,01–27,89 keer.
- [Alphabet, balans 2025](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm).
  Het gepubliceerde totaal van 126.843 omvat al 30.708 geldmiddelen en kasequivalenten en 96.135 effecten.
- [Shell, balans 2020](https://www.sec.gov/Archives/edgar/data/1306965/000130696521000023/a6-karroyaldutchshellplc20.htm).
  Met 16.899 korte schuld en 41.677 ongesplitste handels- en overige schulden is de band 16.899–58.576.
  Bij 31.830 kas is de dekking circa 0,54–1,88 keer, dus onzeker.
- [Disney, balans 2026 en leaseoverzicht](https://www.sec.gov/Archives/edgar/data/1744489/000174448926000066/dis-20261003.htm).
  De balans toont 6.679 kas zonder aparte kortlopende beleggingen. Alleen al 7.331 leningen bewijst een tekort.
  De 568 leases zit in 20.347 crediteuren en overlopende posten. Met de leases afzonderlijk bewezen is
  7.899 zeker. Zolang de verzamelpost ongesplitst blijft is het maximum 7.331 + 20.347 = 27.678. De 7.229 aan
  vooruitontvangen opbrengsten heeft een niet-financieel standaardbegrip en telt niet mee.

[Air Liquide, geconsolideerde winststaat, vergelijkend cijfer 2024](https://www.airliquide.com/sites/airliquide.com/files/2026-04/air-liquide-2025-universal-registration-document-eaccessible.pdf#page=197)
meldt 4.945,6 miljoen EUR bedrijfsresultaat. Afgerond is dat 4.946. De schets kapt het bedrag af.

**Hoe vaak is de rentedekking bruikbaar?** In de laatste vijf jaar van 15 ondernemingen zijn er 40 vaste
uitkomsten, 24 grenzen, 3 benaderingen en 8 open jaren. Bij NextEra ontbreken de indieningen in de cache.

**Hoe vaak geeft de kas antwoord?** Eén waarneming per onderneming, het laatste jaar in de schets.
Bij de uitsplitsing op de openbare balansen zijn er **7 tekorten, 4 keer voldoende kas, 4 onzeker en 0 open**.
Dit is geen hertelling van 75 bedrijfsjaren of controle van de XBRL-koppelingen in de cache.
Voor een zekere conclusie staat hieronder alleen de beslissende grens. Bij onzekerheid kan een verdere
XBRL-uitsplitsing de conclusie nog veranderen. Bedragen zijn afgerond in miljoenen.
De kaart kan onzekerder zijn dan deze balansen: bij Iberdrola 2025 bewijst de XBRL het tekort niet.

Een snelle proef op de XBRL-posten in de broncache geeft over alle beschikbare jaren een minder zeker beeld.
In 85 boekjaren van 14 ondernemingen is de kas 34 keer voldoende, 19 keer te laag en 32 keer onzeker.
Bij UnitedHealth is elk van de 10 jaren onzeker, bij Walmart 7 van de 10. Ford telt niet mee, omdat de proef
zijn schuld per bedrijfsonderdeel niet optelt.

| Onderneming en boekjaar | Kas | Wat de vergelijking met kortlopende posten bewijst |
|---|---:|---|
| [Sligro 2024](https://sligrofoodgroup.nl/sites/default/files/pdf-jaarverslagen/Sligro%20Food%20Group%20Jaarverslag_2024.pdf) | 78 | Tekort bij 43 + 124 leningen en 29 leases |
| Ford 2025 | 38.487 | Tekort al bij 57.302 leningen |
| Iberdrola 2025 | 3.670 | Tekort al bij 11.931 financiering |
| Disney 2026 | 6.679 | Tekort al bij 7.331 leningen |
| [Walmart 2026](https://www.sec.gov/Archives/edgar/data/104169/000010416926000091/wmtfy26annualreport-final.pdf#page=56) | 10.727 | Tekort bij 6.596 + 3.542 leningen en 1.631 operationele leases |
| [Air Liquide 2024](https://www.airliquide.com/sites/airliquide.com/files/2025-04/fy2024-credit-investors-presentation.pdf#page=49) | 1.915 | Tekort al bij 2.671 leningen |
| [LVMH 2024](https://urd.lvmh.com/en/2024) | 9.631 | Tekort bij 10.851 leningen en 2.972 leases, zelfs inclusief de beleggingen uit de toelichting (samen circa 13.600 kas) |
| [Micron 2026](https://www.sec.gov/Archives/edgar/data/723125/000072312526000044/mu-20261203.htm) | 38.364 + 5.070 | Voldoende voor alle 27.482 kortlopende verplichtingen |
| Alphabet 2025 | 126.843 | Voldoende voor alle 102.745 kortlopende verplichtingen |
| [Netflix 2025](https://www.sec.gov/Archives/edgar/data/1065280/000106528026000034/nflx-20251231.htm) | 9.062 | Voldoende zelfs na alleen aftrek van 901 handelsschulden en 1.776 vooruitontvangen omzet van 10.981 kortlopend |
| ASML 2025 | 12.916 + 405,9 | Voldoende bij maximaal 4.176,1 |
| Ahold Delhaize 2025 | 3.605 | Onzeker bij maximaal 12.591 zonder zekere korte deelpost |
| [Shell 2025](https://www.sec.gov/Archives/edgar/data/1306965/000162828026017027/shellannualreportandacco.htm) | 30.216 | Onzeker bij 9.128 schuld en 57.770 handels- en overige schulden |
| [UnitedHealth 2025](https://www.sec.gov/Archives/edgar/data/731766/000073176626000062/unh-20251231.htm) | 24.365 + 3.756 | Onzeker bij 6.069 schuld plus mogelijk financiering in 38.032 crediteuren en overlopende posten en 28.046 overige verplichtingen |
| [Philip Morris 2025](https://www.sec.gov/Archives/edgar/data/1413329/000162828026021174/pmi_2025xannualreport.pdf#page=78) | 4.872 | Onzeker bij 168 + 3.533 schuld en 3.298 overige overlopende posten |

**Wat open blijft, en waarom.**

- **LVMH, rentedekking.** AIMM heeft er geen bedrijfsresultaat, omdat LVMH het resultaat van deelnemingen erin opneemt. LVMH meldt
  ook geen brutorente. De betaalde rente is over 2021 −71 naast 231 aan leases, dus een saldo. Een hersteld bedrijfsresultaat
  alleen lost dit niet op.
- **Iberdrola 2021.** De balans heeft geen bruikbare rekenrelaties.
- **Iberdrola 2022–2025, kas.** Het verslag verankert de eigen post voor bankschuld en obligaties alleen aan een gemengd financieel subtotaal.
  De dekking is daardoor onzeker.
- **Walmart vanaf 2021, rentedekking.** De rente op leases staat onder een eigen begrip zonder bewijs. De dekking is daarom "hoogstens".
- **Air Liquide 2020 en 2021, rentedekking.** De verslagen verankeren de betaalde leaserente niet aan de leasebetaling.
- **Sligro 2020.** Het bedrijfsresultaat ontbreekt.

**Is betaalde rente goed genoeg?** Bij 9 ondernemingen staan in 74 jaren beide bedragen. Bij Ahold Delhaize ligt de betaalde rente
68% tot 73% te laag, omdat de leaserente er geen eigen post heeft. Daarom geldt die voorwaarde. In de andere 68 jaren is het
verschil in de helft hooguit 7%, in 3 jaren meer dan 25%, met 86% als grootste. Voor Air Liquide verandert dat de lezing niet: ook met
dubbele rente is de dekking ruim boven 1.

**Klopt de plaatsing?** De toelichtingen controleren de balans. Ze leveren geen tabeltekst aan de berekening.

| Onderneming, 2025 | Eerste proef, alle looptijden | Volgens de toelichting |
|---|---|---|
| Shell | 75.643 | 75.643, waarvan 28.933 leases |
| ASML | 4.390,9 tot 7.297,4 | circa 4.642 inclusief 251 leases |
| Ahold Delhaize | 18.892 | 18.403 waaronder 5.503 leningen, 11.974 leases en 926 aan roodstand en korte leningen |

**Binnen een jaar, boekjaar 2025.** De bedragen hieronder zijn in miljoenen. Vergelijk de kortlopende boekwaarden.
Toekomstige betalingen inclusief rente kunnen daarvan afwijken. De grenzen hieronder gelden bij de vermelde
uitsplitsing. Gebruik nauwere grenzen als de XBRL-bedragen die bewijzen. Een detail uit de toelichting alleen
mag de grens op de kaart niet versmallen.

- [Ahold Delhaize, toelichtingen 22, 23, 26 en 33](https://media.aholddelhaize.com/media/um1hqw4v/annual-report-2025.pdf).
  Van de 5.503 leningen vervalt 926 binnen een jaar, van de 11.974 leases 1.448. Met 590 roodstand en 336 korte
  leningen is dat 3.300 EUR. De 489 extra bestaat uit 282 kort (104 herverzekering, 92 rente, 31 deposito’s en
  53 overig) en 207 lang (139 herverzekering, 51 overig, 12 derivaten en 5 garanties). Zo sluit 3.582 kort aan.
  In beide posten overig zit 50 voor een pensioenafwikkeling. De 18.892 omvat dus ook uitgesloten posten.
  De afgeronde onderdelen van 282 tellen op tot 280. De gepubliceerde totalen blijven leidend.
  De bedragen 3.300 en 18.403 dienen alleen als controle. Op de [balans](https://media.aholddelhaize.com/media/um1hqw4v/annual-report-2025.pdf#page=214)
  zijn de overige financiële verplichtingen en de handels- en overige schulden gemengd. Zonder afzonderlijke
  XBRL-details is alleen het maximum bekend. In 2025 is dat 3.582 + 9.009 = 12.591 EUR, in 2024
  4.610 + 8.524 = 13.134 EUR. De overige niet-financiële verplichtingen (3.594 en 3.583) tellen niet mee.
  De minimumdekking is dus circa 0,29 respectievelijk 0,47 keer. In beide jaren blijft de dekking onzeker.
  Over alle looptijden zijn in 2025 de 4.577 langlopende leningen zeker. Met 10.733 overige
  langlopende financiële verplichtingen erbij is het maximum 4.577 + 10.733 + 12.591 = 27.901. De 212 overige
  langlopende verplichtingen zijn niet-financieel.
- [ASML, IFRS-balans 2025](https://ourbrand.asml.com/m/6ea363f69344ebd4/original/asml-2025-annual-report-based-on-ifrs.pdf).
  Tegenover 1.681,9 korte leningen en 2.494,2 overlopende en overige verplichtingen staat 12.916,0 EUR
  plus 405,9 kortlopende beleggingen. Bij deze afzonderlijke posten is de dekking 13.321,9 / 4.176,1 tot
  13.321,9 / 1.681,9, circa 3,19–7,92 keer. Ook als de beleggingen geen eigen standaardbegrip hebben,
  volstaat 12.916,0 (circa 3,09–7,68 keer). Lang komt er 2.709,0 zeker en maximaal 412,3 extra bij.
- [Iberdrola, balans en toelichtingen 24, 29, 32 en 33](https://www.iberdrola.com/documents/20125/5613162/gsm26-annual-accounts-consolidated-2025-acc.pdf).
  In 2026 vervalt 7.820 in euro en 4.111 in andere valuta, samen 11.931 EUR aan financiering. Met 139 als schuld
  verantwoorde eigenvermogensinstrumenten, 178 leases (ook 178 in de looptijdtabel voor 2026) en 4.609 overige
  financiële verplichtingen sluit dit op 16.857. Ook 23.694 min 6.463 handelsschulden en 374 derivaten geeft 16.857.
  De 4.609 bevat onder meer 479 personeelsbeloningen. De 1.190 overige kortlopende verplichtingen staan in
  de rekenrelaties onder de niet-financiële posten en tellen niet mee. Volgens de toelichting ligt de band tussen 12.248 en 16.857.
  De kas is 3.670. Het subtotaal beleggingen van 2.677 bestaat uit 244 derivaten en 2.433 overige financiële activa en telt daarom niet als kas.
  De dekking van circa 0,22–0,30 keer wijst op een tekort. De XBRL draagt dat niet: de 11.931 en de 139 zijn alleen verankerd aan de
  kortlopende financiële verplichtingen, waar ook handelsschulden en derivaten onder vallen. Op de kaart is alleen de 178 leases zeker.
- [Ford, balans en toelichtingen over kas, overige verplichtingen, leases en schuld](https://www.sec.gov/Archives/edgar/data/37996/000003799626000015/f-20251231.htm).
  De kortlopende schuld sluit in 2021–2025 per onderdeel aan. In 2025 is dat 5.550 buiten Ford Credit (inclusief
  136 financiële leases) en 51.752 bij Ford Credit, samen 57.302 USD. De kaart noemt die verdeling onder het beeld.
  Met 567 operationele leases komt de proef op 57.869. In dezelfde kortlopende verzamelpost van 31.779 staat ook
  1.453 te betalen rente. Inclusief die rente is al 59.322 aanwijsbaar. De kas is 23.356 plus 15.131 afzonderlijk
  gerapporteerde kortlopende effecten, samen 38.487. Met de lease apart en de rest van de verzamelpost
  ongesplitst is de band 57.869–114.890 (57.302 + 31.779 + 25.809 crediteuren en overlopende posten),
  dus circa 0,33–0,67 keer. Is ook de rente
  afzonderlijk aantoonbaar in XBRL, dan stijgt de ondergrens naar 59.322 en daalt de hoogste dekking tot
  net onder 0,65. De bovengrens van de verplichtingen blijft gelijk zolang geen uitgesloten delen zijn afgezonderd.

## Acceptatietest eigenaar

Vergelijk met de leveringen in de gedeelde broncache. Controleer bij afwijkende grenzen in **Herkomst**
welke XBRL-posten het verschil verklaren.

1. **Ahold Delhaize.** Het resultaat dekt de rente 3,7 keer in 2024 en 4,3 keer in 2025 (3.542 / 815).
   Zonder verdere uitsplitsing staat er in 2024 bij 6.169 kas hoogstens 13.134 kort en in 2025 bij 3.605 kas
   hoogstens 12.591 kort en 4.577–27.901 totaal. Beide jaren zijn onzeker, met alleen de minimumdekking uit de bronproef.
   Rechts van de streeplijn staat 3,2 keer (2.617 / 815), na −26,1% zoals van 2022 naar 2024.
2. **Shell, met het scherm op vijf jaar.** Het krapste jaar is 2020 met "verlies". Bij 31.830 kas en
   16.899–61.471 kort is de dekking circa 0,52–1,88 keer, dus onzeker. Dit volgt uit het ESEF-verslag over 2021 in de
   broncache, met 2020 als vergelijkend cijfer. De SEC-balans in de bronproef meldt een lager bedrag aan handels- en overige schulden.
   De staaf van −25.530 hangt onder de nullijn. De kolom "stel" zegt "verlies". Bij afgeleide leases staat "afgeleid volgens AIMM".
3. **Micron.** Bij 2023 staat "verlies" zonder verhouding. De kas van 9.594 volstaat ook bij de hoogste
   verplichting. Boven 2026 staat 937 keer. De kolom "stel" zegt "verlies".
4. **Disney.** In 2026 tellen 44.473 leningen en 3.413 leases elk eenmaal mee, samen 47.886 vóór eventuele overige verplichtingen.
   Bij de uitsplitsing uit de bronproef staat 6.679 kas tegenover 7.899–27.678 kort, circa 0,24–0,85 keer.
   Ook zonder afzonderlijke leasepost blijft de dekking hoogstens circa 0,91 keer. Het zekere tekort is gearceerd.
5. **Iberdrola.** In 2025 toont de kaart bij 3.670 kas en 178–16.857 kort een dekking van circa 0,22–20,6 keer: onzeker,
   zonder arcering. Handelsschulden en derivaten tellen aan geen van beide kanten mee. **Herkomst** toont de 11.931 en de 139 onder
   "kan financiering bevatten", met het begrip waaraan het verslag ze koppelt.
6. **Air Liquide, Ford en LVMH.** Air Liquide toont over 2024 ≈ 18,8 met "op betaalde rente" (4.946 / 263).
   Ford toont over 2025 "verlies na rente in de bedrijfslasten" en 38.487 kas tegenover de grenzen
   uit de bronproef, met een zeker tekort en het deel van Ford Credit. Bij LVMH is de eerste rij open met de reden en staat de tweede er wel.
7. Open het cijferpakket van Ahold Delhaize en bekijk de kaart op een telefoon. De uitkomsten uit 1 staan er ook.
8. **Sligro.** Het antwoord noemt 2023 de laagste bekende ondergrens (minstens 0,9). Bij het antwoord en bij
   "stel" (daling 2019–2023, minstens 0,8) staat dat het bedrijfsresultaat over 2020 open is.
   De kas over 2020 wordt los daarvan beoordeeld: 13 tegenover 37–106, een zeker tekort.
9. **Alphabet en ASML.** Bij Alphabet is de kas in 2025 126.843. Vergelijk bij ASML 2025 de kas en beide grenzen
   met de bronproef. Herkomst verklaart of de 405,9 meetelt. In beide gevallen volstaat de kas.

## Wat deze kaart niet bewijst

- **EU naast VS.** Onder US GAAP zit de rente in operationele leases in de bedrijfslasten, onder IFRS in de rentelast.
  Bij een Amerikaanse onderneming staat dat bij de rentedekking.
- **Geen verwachting.** De kolom "stel" herhaalt alleen wat in de beschikbare jaren gebeurde. Een volgende klap kan zwaarder zijn, en de rente kan stijgen terwijl het resultaat daalt.
- **Minder kas dan er vervalt is geen bewijs van nood.** Bij Ford volstaat zelfs de kas inclusief effecten niet. Kredietruimte en nieuwe kasstroom staan er niet bij.
- **Financieringsbedrijf in de groep.** Bij Ford staan tegenover de schuld van Ford Credit leningen aan klanten. De tweede rij oogt daardoor krapper dan bij een gewone fabrikant.
- **Overige posten.** Een grens kan ook niet-financiële bedragen omvatten als de balans die niet afzondert.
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
