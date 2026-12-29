# Mijn aandelen: de reden bij het rendement

**Status:** concept · op de [roadmap](../../../docs/roadmap.md) · vervolg op
[Mijn aandelen: gemiddeld rendement](../.archive/mijn-aandelen-gemiddeld-rendement/spec.md) en
[Rendement mist voorbehoud bij weggelaten deelnemingsresultaat](../../bugfix/.archive/deelnemingen-bij-afgeleid-rendement/report.md)

## Resultaat

**Kan ik dit rendement naast de andere leggen, en zo niet, hoeveel scheelt het?** Onder het
gemiddelde rendement staat in woorden wat ik moet weten voor ik vergelijk. Waar het resultaat
uit deelnemingen aantoonbaar ontbreekt, staat er wat het rendement daarmee zou zijn.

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
“zie het venster achter ⋮”. Achter dat ene teken zitten twee verschillende dingen: herkomst
(het bedrijfsresultaat is afgeleid) en een beperkte vergelijking (deelnemingen ontbreken).
Hoe zwaar het weegt, staat nergens. Bank of America heeft een andere maat en dus het minst
vergelijkbare getal, maar geen teken. Onder de lijst leggen vier van de zes zinnen het scherm
uit in plaats van de aandelen.

Straks zie ik bij Shell dat het om ruim één punt gaat en dat de volgorde van mijn aandelen
gelijk blijft. Dat kan ik nu niet zien.

De maat van Verdienkracht verandert niet (keuze Erwin, 29 december 2026). Het rendement blijft
bedrijfsresultaat / gemiddeld aangewend kapitaal. Het rendement met deelnemingen is een
tweede getal ernaast. Analyse rekent het uit en beslist welke regel en welk gewicht een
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
- **De regels.** In deze volgorde van voorrang:
  1. `Rendement op eigen vermogen`: de korte naam van de maat, als die afwijkt van de maat van
     de meeste aandelen in mijn lijst. Een filter verandert dat niet. Dit is de bestaande regel
     van de groep “Andere maat” bij sorteren op rendement.
  2. `Met deelnemingen 12,4%`: het gemiddelde met het resultaat uit deelnemingen erbij.
  3. `Zonder deelnemingen`: het resultaat uit deelnemingen ontbreekt aantoonbaar, maar het
     tweede gemiddelde staat niet vast.
  4. `Afgeleid volgens AIMM`: het bedrijfsresultaat is in elk meegeteld jaar afgeleid.
  5. `Deels afgeleid volgens AIMM`: in een deel van de meegetelde jaren.
  6. `Met voorbehoud`: elk ander voorbehoud bij het rendement, zodat niets stil verdwijnt.
- **Gewicht.** Regel 1 en regel 6 staan in `--warn`: het getal is niet zonder meer te
  vergelijken. De andere regels staan in `--text-2`; het percentage in regel 2 staat in `--text`
  en halfvet. Het gewicht staat ook in de woorden, niet alleen in de kleur.
- **Het rendement met deelnemingen.** Per boekjaar (bedrijfsresultaat + resultaat uit
  deelnemingen) / gemiddeld aangewend kapitaal × 100%, daarna het gemiddelde over dezelfde
  boekjaren als het rendement. Analyse geeft het alleen als voor elk meegeteld jaar vaststaat
  dat het bedrijfsresultaat het resultaat uit deelnemingen mist, en het bedrag bekend is. Dat
  bewijs is het bestaande: de afleiding vanuit de netto-omzet, of het feit in de tegenproef.
  Ontbreekt het in één jaar, dan geldt regel 3. Een ontbrekend bedrag is geen nul.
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
  niet te vergelijken. Voluit achter ⋮.”
- **Venster achter ⋮.** Bij regel 2 staat onder de bestaande tekst: “Met het resultaat uit
  deelnemingen is het gemiddelde 12,4%.” Daaronder een tabel met per meegeteld boekjaar het
  rendement zonder en met deelnemingen, en het gemiddelde van beide. De overige tekst blijft
  als nu, ook “Let op.” bij elk voorbehoud.
- **Sorteren** blijft op het rendement zonder deelnemingen.
- **Wat blijft.** Het rendement, zijn boekjaren, de regel onder de naam zoals bij Sligro, koers /
  winst met de staafjes, de koersregel, en alles op Verdienkracht, in de vergelijking, bij een
  beslissing en in een gesprek.

## Grenzen

- Geen oordeel en geen drempel: de regel zegt niet of het verschil groot is.
- Bij een gerapporteerd bedrijfsresultaat staat niet vast of het resultaat uit deelnemingen
  erin zit. Daar komt geen regel, ook als de onderneming deelnemingen opgeeft. Dat volgt het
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
lettertype dan de app, dus de bouwer meet de vier regels in de app. Een rij met een regel is
op de proefpagina 58 px, een blok op de telefoon 103 px in plaats van 84.

**Voorbehouden bij het rendement.** In `backend/aimm/analyse/ondernemingen.py` zijn dat nu: het
ontbrekende resultaat uit deelnemingen, de vaststelling dat het bedrijfsresultaat is afgeleid,
en de overgang tussen een gerapporteerd en een afgeleid jaar. Het bankmodel heeft er geen.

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
   8,6%, 21,3%, 10,9%, 10,9% en 10,1%; gemiddeld 11,3% en 12,4%.
5. Open ⋮ bij TotalEnergies. In 2022 is het rendement met deelnemingen lager dan zonder: 22,5%
   tegenover 23,5%. Open ⋮ bij Nike en bij Ahold Delhaize: er staat geen tabel en de tekst is
   als nu.
6. Sorteer op Gem. rendement. De volgorde is die van vóór deze stap, met Bank of America in zijn
   eigen groep “Andere maat”.
7. Open het overzicht op 375 × 812 en in Per sector op 1280 × 800. De regel staat rechts onder de
   boekjaren. Een blok met een regel is één regel hoger dan nu, een blok zonder regel even
   hoog. Er is geen schuifbalk opzij.
8. Open Verdienkracht bij Shell. Het rendement over 2025 is 9,5% met hetzelfde voorbehoud als
   nu. De vergelijking van twee aandelen is ongewijzigd.
9. Herlaad het overzicht een paar keer. “Laden…” staat er hoogstens een ogenblik; de bouwer
   meet dat de standen van twaalf aandelen binnen een halve seconde komen.
10. Voor drie gevallen die ik niet zelf kan oproepen volstaat een browserproef van de bouwer op
    1280 × 800, met ondernemingen uit de gedeelde broncache. Een gemiddelde waarbij de
    uitsluiting niet in elk meegeteld jaar vaststaat, zoals Airbus met het voorbehoud bij 2021
    en 2022: de regel is “Zonder deelnemingen” zonder getal, tenzij alle meegetelde jaren
    eronder vallen. Een gemiddelde waarin het bedrijfsresultaat in een deel van de jaren is
    afgeleid: “Deels afgeleid volgens AIMM”. Een aandeel met een regel onder de naam én onder
    het rendement: de rij is 58 px.
