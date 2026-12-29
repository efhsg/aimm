# Mijn aandelen: de reden bij het rendement

**Status:** accepted · op de [roadmap](../../../docs/roadmap.md) · vervolg op
[Mijn aandelen: gemiddeld rendement](../.archive/mijn-aandelen-gemiddeld-rendement/spec.md) en
[Rendement mist voorbehoud bij weggelaten deelnemingsresultaat](../../bugfix/.archive/deelnemingen-bij-afgeleid-rendement/report.md)

## Resultaat

**Kan ik dit rendement naast de andere leggen, en zo niet, hoeveel scheelt het?** Onder het
gemiddelde rendement staat in woorden wat ik moet weten voor ik vergelijk. Waar het resultaat
uit deelnemingen aantoonbaar ontbreekt, zie ik of dat voor alle meegetelde jaren geldt of voor
een deel. Alleen als het voor alle jaren geldt en alle bedragen bekend zijn, zie ik het effect
van bijtellen.

```
Gem. rendement
11,3%  2021–2025              Shell
Met deelnemingen 12,4%
12,2%  2021–2022 en 2025      Bank of America
Rendement op eigen vermogen
18,9%  2022–2026              Nike
Afgeleid volgens AIMM
```

Nu staan vijf van de twaalf rendementen in oranje met een sterretje, en de voet zegt alleen
“zie het venster achter ⋮”. In deze lijst gaat het om herkomst
(het bedrijfsresultaat is afgeleid) en een beperkte vergelijking (deelnemingen ontbreken).
Hoe zwaar het weegt, staat nergens. Bank of America heeft een andere maat en dus het minst
vergelijkbare getal, maar geen teken. Onder de lijst leggen vier van de zes zinnen het scherm
uit in plaats van de aandelen.

Straks zie ik bij Shell dat het om ruim één punt gaat en dat de volgorde van mijn aandelen
gelijk blijft. Dat kan ik nu niet zien.

De maat van Verdienkracht verandert niet (keuze Erwin, 29 december 2026). Voor ondernemingen blijft dat
bedrijfsresultaat / gemiddeld aangewend kapitaal. Het rendement met deelnemingen is een
tweede getal ernaast. Achter ⋮ zie ik waarom dit geen zuivere ROCE vóór belasting is.
Analyse rekent het uit en beslist welke regel en welk gewicht een
voorbehoud krijgt; Rapportage toont wat zij levert. Volg het
[ontwerp](../../../docs/ontwerp/design.md#mijn-aandelen) en werk daarin de paragraaf Mijn
aandelen bij.

## Schermontwerp

De voorbeelden staan op het [canvas](https://claude.ai/artifact/QyetMmqTnmB3TsM6xo13ZV#artboard-SterLijst)
en in de repository. De aandelen en getallen zijn die van de live app op 29 december 2026.

- [Lijst](../../../docs/ontwerp/mijn-aandelen-reden-bij-rendement/lijst.html): alle twaalf op naam.
- [Onder de lijst](../../../docs/ontwerp/mijn-aandelen-reden-bij-rendement/onder-de-lijst.html):
  nu, straks en straks met de uitleg open.
- [Telefoon](../../../docs/ontwerp/mijn-aandelen-reden-bij-rendement/telefoon.html): de laatste
  vijf blokken en de voet.
- [Venster](../../../docs/ontwerp/mijn-aandelen-reden-bij-rendement/venster.html): ⋮ bij Shell,
  het deel Rendement.

De voorbeelden zijn schetsen in een ander lettertype dan de app. Bij een verschil met de
afspraken hieronder gelden de afspraken.

## Afspraken

- **Eén regel per rendement.** Heeft het gemiddelde een voorbehoud of een andere maat, dan staat
  onder het rendement en zijn boekjaren één korte regel. Analyse levert de tekst en kiest welke
  regel geldt als er meer redenen zijn. Zonder reden staat er niets.
- **Andere maat.** De applicatie brengt de indicatoren van de hele lijst bijeen. Analyse bepaalt
  eenmaal welke maat het vaakst voorkomt. Bij gelijke aantallen geldt zoals nu de maat van
  het eerste aandeel op naam. Filteren, sorteren en de volgorde van toevoegen veranderen dat niet. De regel, de sorteergroep
  en de uitleg gebruiken diezelfde indeling. Dit vervangt de telling in Rapportage (`maten`).
- **De regels.** In deze volgorde van voorrang:
  1. `Rendement op eigen vermogen`: de korte naam van de afwijkende maat.
  2. `Met voorbehoud`: elk ander voorbehoud dan afleiding of weggelaten deelnemingsresultaat,
     ook een overgang tussen gerapporteerd en afgeleid.
  3. `Met deelnemingen 12,4%`: het gemiddelde met het resultaat uit deelnemingen erbij.
  4. `Deels zonder deelnemingen` als de uitsluiting alleen voor een deel van de meegetelde
     jaren vaststaat. `Zonder deelnemingen` als de uitsluiting voor elk meegeteld jaar
     vaststaat maar minstens één bedrag ontbreekt.
  5. `Afgeleid volgens AIMM`: het bedrijfsresultaat is in elk meegeteld jaar afgeleid.
  6. `Deels afgeleid volgens AIMM`: in een deel van de meegetelde jaren.
- **Gewicht.** Regel 1 en regel 2 staan in `--warn`: het getal is niet zonder meer te
  vergelijken. De andere regels staan in `--text-2`; het percentage in regel 3 staat in `--text`
  en halfvet. Het gewicht staat ook in de woorden, niet alleen in de kleur.
- **Het rendement met deelnemingen.** Per boekjaar (bedrijfsresultaat + resultaat uit
  deelnemingen) / gemiddeld aangewend kapitaal × 100%, daarna het gemiddelde over dezelfde
  boekjaren als het rendement. Analyse geeft het alleen als voor elk meegeteld jaar vaststaat
  dat het bedrijfsresultaat het resultaat uit deelnemingen mist, en het bedrag bekend is. Dat
  bewijs is het bestaande: de afleiding vanuit de netto-omzet, of het feit in de tegenproef.
  Ontbrekend is geen nul.
- **Het resultaat uit deelnemingen** is de rechtstreeks gerapporteerde standaardpost die
  Verdienkracht al bewaart. Er komt geen nieuwe bron, koppeling of afleiding bij.
- **Geen sterretje en geen kleur op het getal.** Het rendement staat in de gewone kleur. Een
  schermlezer leest de regel na de boekjaren.
- **Plaats.** In de lijst op een breed scherm staat de regel onder het rendement, binnen de twee
  kolommen van Gem. rendement, op één regel. Op de telefoon en in Per sector staat zij rechts
  onder de boekjaren.
- **Hoogte.** Een rij met een regel is even hoog als de rij van Sligro nu, 58 px. Een rij zonder
  regel blijft 44 px. De lijst wordt niet breder.
- **Onder de lijst** staan de koersregel en twee ingeklapte regels: “Uitleg van de kolommen” en
  de bestaande regel over indeling en herkomst. De zinnen over de maten, koers / winst en de
  staafjes verhuizen ongewijzigd naar de uitleg. De zin over het sterretje vervalt. Erbij komt:
  “Regel onder een rendement: wat ik moet weten voor ik het getal naast de andere leg. Oranje:
  niet zonder meer te vergelijken. Voluit achter ⋮.”
- **Venster achter ⋮.** Als het tweede gemiddelde vaststaat, ook bij voorrang van een
  waarschuwing, staat onder de bestaande tekst “Met het resultaat uit deelnemingen is het
  gemiddelde 12,4%.” Analyse voegt toe “Het bedrijfsresultaat is vóór belasting, het resultaat
  uit deelnemingen doorgaans ná belasting bij die deelnemingen.”
  Daaronder een tabel met per meegeteld boekjaar het
  rendement zonder en met deelnemingen, en het gemiddelde van beide. De overige tekst blijft
  als nu, ook “Let op.” bij elk voorbehoud.
- **Sorteren** blijft op het oorspronkelijke gemiddelde van Verdienkracht.
- **Wat blijft.** Het rendement, zijn boekjaren, de regel onder de naam zoals bij Sligro, koers /
  winst met de staafjes, de koersregel, en alles op Verdienkracht, in de vergelijking, bij een
  beslissing en in een gesprek.

## Grenzen

- Geen oordeel en geen drempel: de regel zegt niet of het verschil groot is.
- Bij een gerapporteerd bedrijfsresultaat staat niet vast of het resultaat uit deelnemingen
  erin zit. Zo’n jaar geeft op zichzelf geen aanleiding voor een regel over deelnemingen. Dat volgt het
  eerdere herstel: de melding blijft weg waar de uitsluiting niet is aangetoond.
- Bij Shell laat de afleiding alle baten buiten de netto-omzet weg. Het tweede rendement telt
  alleen de deelnemingen erbij; de rest staat voluit achter ⋮.
- Verdienkracht en de vergelijking tonen het tweede rendement nog niet. Dat is een vervolg.
- Het overzicht blijft snel: de standen van twaalf aandelen komen binnen een halve seconde.

## Bronproef

Op 29 december 2026 in de live app, uit de opgeslagen uitkomst van Verdienkracht. Het
rendement per boekjaar zonder en met het resultaat uit deelnemingen, en dat resultaat in
miljoenen:

| Aandeel | Boekjaar | Zonder | Met | Resultaat uit deelnemingen |
|---|---|---|---|---|
| Shell | 2021 | 7,3% | 8,6% | 4.097 USD |
| | 2022 | 20,0% | 21,3% | 3.972 USD |
| | 2023 | 9,7% | 10,9% | 3.725 USD |
| | 2024 | 9,9% | 10,9% | 2.993 USD |
| | 2025 | 9,5% | 10,1% | 1.618 USD |
| | **Gemiddeld** | **11,3%** | **12,4%** | |
| TotalEnergies | 2021 | 11,9% | 13,6% | 3.438 USD |
| | 2022 | 23,5% | 22,5% | −1.892 USD |
| | 2023 | 17,2% | 18,1% | 1.845 USD |
| | 2024 | 13,2% | 14,0% | 1.575 USD |
| | 2025 | 10,8% | 12,1% | 2.553 USD |
| | **Gemiddeld** | **15,3%** | **16,1%** | |
| Walt Disney | 2022 | 3,8% | 4,2% | 816 USD |
| | 2023 | 2,9% | 3,4% | 782 USD |
| | 2024 | 5,0% | 5,3% | 575 USD |
| | 2025 | 8,0% | 8,2% | 295 USD |
| | 2026 | 9,0% | 9,2% | 328 USD |
| | **Gemiddeld** | **5,7%** | **6,1%** | |

Zonder deelnemingen geeft dezelfde som bij alle elf aandelen met ROCE het gemiddelde dat de app
toont. Het resultaat uit deelnemingen staat in de uitkomst als
`ifrs-full:ShareOfProfitLossOfAssociatesAndJointVenturesAccountedForUsingEquityMethod` of
`us-gaap:IncomeLossFromEquityMethodInvestments`. Bij TotalEnergies is 2022 een verlies: het
rendement met deelnemingen is dat jaar lager.

**Aansluiting Shell 2025.** De [geconsolideerde winststaat, balans en noot 14 van Shell](https://www.sec.gov/Archives/edgar/data/1306965/000162828026017024/shel-20251231.htm)
geven in miljoenen USD de volgende controle op de opgeslagen bedragen.

- Omzet min uitgaven exclusief rente = 266.886 − (243.975 − 4.671) = 27.582.
  Van de overige baten telt alleen het aandeel in de winst van joint ventures en
  geassocieerde ondernemingen mee (243 + 1.375 = 1.618). Rente en overige inkomsten van
  5.227 blijven buiten beide tellers.
- Activa min kortlopende verplichtingen, gemiddeld over eind 2024 en eind 2025 =
  ((387.609 − 95.034) + (370.350 − 82.415)) / 2 = 290.255. De activa bevatten op die
  data respectievelijk 23.445 en 27.775 aan joint ventures en geassocieerde ondernemingen.
- 27.582 / 290.255 geeft 9,5% en 29.200 / 290.255 geeft 10,1%.

Holmes, Sugden en Gee laten bij [ROCE voor de hele onderneming](https://ndl.ethernet.edu.et/bitstream/123456789/39856/1/50pdf.pdf#page=149)
de deelnemingen in het kapitaal en nemen het winstaandeel mee. AIMM toont alleen het effect
van die ene bijtelling op de [bestaande maat](../../../docs/theorie/ondernemingen/rekenkader.md#historische-verdienkracht).
Het [winstaandeel na belasting](https://www.ifrs.org/content/dam/ifrs/meetings/2018/november/cmac/ap2.pdf#page=15)
terugrekenen naar winst vóór belasting zou extra gegevens of aannames vragen.

De volgorde tussen de elf aandelen met dezelfde maat blijft met deze drie getallen gelijk.

Wat de app op dat moment toont:

| Aandeel | Gem. rendement | Voorbehoud nu | Regel straks |
|---|---|---|---|
| Alphabet | 28,8% | geen | geen |
| ASML | 36,1% | geen | geen |
| Bank of America | 12,2% | geen; andere maat | Rendement op eigen vermogen |
| Genuine Parts | 14,7% | afgeleid | Afgeleid volgens AIMM |
| Ahold Delhaize | 10,1% | geen | geen |
| Micron | 21,5% | geen | geen |
| Netflix | 21,2% | geen | geen |
| Nike | 18,9% | afgeleid | Afgeleid volgens AIMM |
| Shell | 11,3% | deelnemingen en afgeleid | Met deelnemingen 12,4% |
| Sligro | 4,4% | geen | geen |
| TotalEnergies | 15,3% | deelnemingen en afgeleid | Met deelnemingen 16,1% |
| Walt Disney | 5,7% | deelnemingen en afgeleid | Met deelnemingen 6,1% |

Ahold Delhaize geeft elk jaar deelnemingen op, 18 tot 44 miljoen EUR, en Micron alleen in 2022,
4 miljoen USD. Bij beide is het bedrijfsresultaat gerapporteerd en de uitsluiting niet
aangetoond. Daar komt dus geen regel.

De bank heet bij Analyse “Rendement op eigen vermogen vóór belasting”. Die naam past niet op
één regel onder het rendement; daarom levert Analyse een korte naam en staat de volledige naam
met de formule achter ⋮, zoals nu.

**Ruimte.** Op de proefpagina is de ruimte onder het rendement 193 px; de langste regel,
“Rendement op eigen vermogen”, vraagt daar 184 px. De proefpagina gebruikt een ander
lettertype dan de app, dus de bouwer meet de regels in de app. Een rij met een regel is
op de proefpagina 58 px, een blok op de telefoon 103 px in plaats van 84.

**Voorbehouden bij het rendement.** Analyse bundelt ze al in `_voorbehouden`. Bij beide
modellen kan een mogelijke herziening ongecontroleerd zijn of kan de vergelijking tussen
jaren breken door andere valuta, niet-aansluitende balansen, ontbrekende gezamenlijke
bevestiging of een herziening. Bij ondernemingen komen daar afleiding, weggelaten
deelnemingsresultaat en de overgang tussen gerapporteerd en afgeleid bij. Een overgang
telt alleen als beide jaren meetellen.

## Acceptatietest eigenaar

1. Open Mijn aandelen op 1280 × 800 in Lijst, op naam. Geen rendement is oranje en nergens
   staat een sterretje. Nu zijn dat er vijf. Onder het rendement lees ik: bij Shell “Met
   deelnemingen 12,4%”, bij TotalEnergies “Met deelnemingen 16,1%”, bij Walt Disney “Met
   deelnemingen 6,1%”, bij Nike en Genuine Parts “Afgeleid volgens AIMM”, en bij Bank of America
   in oranje “Rendement op eigen vermogen”. Bij de andere zes staat geen regel.
2. Elke rij met zo'n regel is even hoog als de rij van Sligro. Elke andere rij is 44 px. De
   regel staat op één regel en de pagina heeft geen schuifbalk opzij.
3. Onder de lijst staan de koersregel, “Uitleg van de kolommen” en de regel over indeling en
   herkomst. Er staat geen zin over een sterretje. Open de uitleg: ik lees wat Gem. rendement,
   koers / winst, de staafjes en de regel onder een rendement betekenen.
4. Open ⋮ bij Shell. Onder Rendement staat “Met het resultaat uit deelnemingen is het gemiddelde
   12,4%.” en een tabel met 2021 tot en met 2025: zonder 7,3%, 20,0%, 9,7%, 9,9% en 9,5%; met
   8,6%, 21,3%, 10,9%, 10,9% en 10,1%; gemiddeld 11,3% en 12,4%. Ik lees dat het
   bedrijfsresultaat vóór belasting is en het deelnemingsresultaat doorgaans na belasting.
5. Open ⋮ bij TotalEnergies. In 2022 is het rendement met deelnemingen lager dan zonder: 22,5%
   tegenover 23,5%. Open ⋮ bij Nike en bij Ahold Delhaize: er staat geen tabel en de tekst is
   als nu.
6. Sorteer op Gem. rendement. De volgorde is die van vóór deze stap, met Bank of America in zijn
   eigen groep “Andere maat”. Bij een lijst met alleen Ahold Delhaize en Bank of America
   blijft de bank bij gelijke aantallen de afwijkende maat in regel, groep en uitleg: Ahold
   Delhaize staat op naam eerst. Dat geldt ook als ik de bank het eerst toevoegde en als ik op
   de bank filter.
7. Open het overzicht op 375 × 812 en in Per sector op 1280 × 800. De regel staat rechts onder de
   boekjaren. Een blok met een regel is één regel hoger dan nu, een blok zonder regel even
   hoog. Er is geen schuifbalk opzij.
8. Open Verdienkracht bij Shell. Het rendement over 2025 is 9,5% met hetzelfde voorbehoud als
   nu. De vergelijking van twee aandelen is ongewijzigd.
9. Herlaad het overzicht een paar keer. “Laden…” staat er hoogstens een ogenblik; de bouwer
   meet dat de standen van twaalf aandelen binnen een halve seconde komen.
10. Voor de volgende gevallen volstaat een browserproef van de bouwer op 1280 × 800.
    - Bij de [eerdere levering van Airbus](../.archive/mijn-aandelen-gemiddeld-rendement/report.md)
      tellen alleen 2021 en 2022 mee (8,5%). Beide jaren hebben het deelnemingsresultaat
      in de tegenproef. Ik zie “Met deelnemingen” met het tweede gemiddelde over die twee
      jaren. De open jaren daarna tellen in geen van beide gemiddelden mee.
    - Neem de uitkomst van Walt Disney uit de broncache en laat in een kopie voor 2025
      alleen het bewijs van uitsluiting weg. Ik lees “Deels zonder deelnemingen” en zie
      achter ⋮ dat de uitsluiting vaststaat voor 2022–2024 en 2026. Laat daarna voor 2025
      alleen het bedrag weg, met het bewijs intact. Ik lees “Zonder deelnemingen” en zie
      achter ⋮ dat de uitsluiting voor alle vijf jaren vaststaat. In beide gevallen blijft
      5,7% over 2022–2026 staan, zonder tweede gemiddelde of tabel.
    - Bij een deels afgeleid bedrijfsresultaat zonder ander voorbehoud, bijvoorbeeld bij
      niet-opeenvolgende jaren, staat “Deels afgeleid volgens AIMM”. Bij een overgang tussen
      twee meegetelde jaren staat in oranje “Met voorbehoud”.
    - Voeg bij Shell in een kopie de waarschuwing over een ongecontroleerde herziening toe.
      Onder 11,3% staat in oranje “Met voorbehoud”. Achter ⋮ blijven de waarschuwing,
      de overige redenen en de tabel met 12,4% zichtbaar.
    - Een rij met een regel onder de naam én onder het rendement is 58 px hoog.
