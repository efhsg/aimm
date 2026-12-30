# Dekt de kas wat binnen een jaar vervalt?

**Status:** concept · [roadmap](../../../docs/roadmap.md#wat-komt-hierna) ·
[onderzoek](../../../docs/onderzoek/kas-en-verplichtingen.md) · kaart volgens [design.md](../../../docs/ontwerp/design.md)

## Resultaat

**Heeft het bedrijf genoeg kas voor wat het binnen een jaar aan financiers moet betalen?**

Bij 10 van 22 reguliere ondernemingen in de broncache is dat over het laatste jaar *onzeker*. Straks staat het bij Shell,
Heineken en Genuine Parts vast, op de kaart **Kan het bedrijf een klap aan?** van Verdienkracht. Bedragen in miljoenen:

| Onderneming, 2025 | Kas | Binnen een jaar, nu | Straks | Oordeel nu | Straks |
|---|---:|---:|---:|---|---|
| Shell, USD | 30.216 | 9.128–66.898 | 9.128–13.799 | onzeker | **overschot**, 2,19 tot 3,31 keer |
| Heineken, EUR | 4.773 | 3.088–13.179 | 3.088–3.708 | onzeker | **overschot**, 1,29 tot 1,55 keer |
| Genuine Parts, USD | open → hoogstens 477 | 1.692–3.593 | gelijk | open | **tekort**, hoogstens 0,28 keer |
| Ahold Delhaize, EUR | 3.605 | hoogstens 12.591 | hoogstens 4.397 | onzeker | onzeker, minstens 0,82 keer |

Ook eerdere jaren veranderen. Shell krijgt over 2020–2024 een overschot, Ahold Delhaize over 2020 en 2024. Genuine Parts
krijgt over 2024 een tekort. Erwin zag het onderzoek met de gewijzigde oordelen en vroeg daarna om deze spec
(30 december 2026). De jaren 2020 kwamen er bij het narekenen voor deze spec bij.

## De twee regels

**1. Handels- en overige schulden zijn bij IFRS geen lening.** IFRS vraagt om deze post apart te tonen van andere financiële
verplichtingen. Een schuld aan een bank hoort er alleen in als zij naar aard en functie op een handelsschuld lijkt
([besluit IFRIC, december 2020](https://www.ifrs.org/content/dam/ifrs/supporting-implementation/agenda-decisions/2020/supply-chain-financing-arrangements-reverse-factoring-december-2020.pdf)).
Er kan wel te betalen rente in zitten: bij Heineken 234 miljoen EUR in 2025.

- `ifrs-full:TradeAndOtherCurrentPayables` telt daarom in de bovengrens mee tot hoogstens de rentelast van dat boekjaar, en
  nooit voor meer dan de post zelf. De ondergrens verandert niet.
- Een eigen begrip dat alleen aan deze post is verankerd, volgt haar. De rentelast telt per balans eenmaal, ook bij
  meerdere posten. Zo valt het statiegeld van Heineken (543) onder dezelfde grens.
- De rentelast moet bekend zijn als volledig bedrag of als bovengrens daarvan, zoals de totale financieringslasten. Is zij
  open, alleen een ondergrens of benaderd met betaalde rente, dan telt de hele post mee zoals nu.
- Splitst de publicatie de post zelf uit, dan beslist die uitsplitsing, zoals nu.
- Dezelfde regel geldt voor het totaal, ook later. Bij Shell gaat die bovengrens in 2025 van 137.876 naar 84.777.

**2. Kas inclusief geblokkeerde kas is een bovengrens.** Meldt de balans bij US GAAP geen eigen bedrag voor geldmiddelen, maar wel
kas, kasequivalenten en geblokkeerde kas samen, dan is de kas *hoogstens* dat bedrag, plus de kortlopende beleggingen die nu al meetellen.

- Is dat maximum lager dan de zekere verplichtingen, dan staat het tekort vast. Anders blijft het oordeel onzeker, met de
  bekende grens. Een overschot volgt nooit uit een maximum.
- Bij Genuine Parts zijn 2021–2023 daarom niet meer open zonder bedrag, maar onzeker met een hoogste dekking. In 2023 is dat 1,69 keer.

De rentelast als grens is een voorzichtige aanname van AIMM, geen feit uit het verslag. Wie de post geheel weglaat, geeft Ahold
Delhaize over 2025 een overschot van 0,6%. Dat is te stellig.

## Wat ik zie

- De kaart, de zin erboven, het beeld en **Bekijk bedragen** gebruiken de nieuwe grenzen. Een maximum heet overal *hoogstens*,
  ook in het beeld. Gearceerd is alleen het tekort dat zelfs bij de hoogste kas overblijft.
- **Herkomst** toont de hele post, het deel dat in de bovengrens telt en waarom. Zij noemt ook dat leveranciersfinanciering in
  deze post kan zitten en niet als lening telt.
- Cijferpakket en dialoog volgen dezelfde uitkomst.

## Wie beslist

| Beslissing | Eigenaar |
|---|---|
| Welk begrip onder welke regel valt | koppeltabel per grondslag, groep `ondernemingen.weerbaarheid` |
| De grenzen van kas en verplichtingen, met hun posten | Normalisatie, `ondernemingen/verplichtingen.py` en `weerbaarheid.py` |
| Dekking en oordeel uit die grenzen, met de woorden | Analyse, `weerbaarheid.py` en `weerbaarheidscijfers.py` |
| Beeld en tekst | Rapportage, zonder eigen berekening |

Bij `ifrs-full:TradeAndOtherCurrentPayables` vervangt regel 1 de afspraak uit [stap 10](../.archive/10-weerbaarheid/spec.md)
dat zo'n verzamelbegrip geheel in de bovengrens telt. Voor andere verzamelbegrippen blijft die afspraak staan. Geen regel noemt
een onderneming.

**Bij botsing.** Een bewezen uitsplitsing of leaseplaats uit het verslag gaat voor regel 1. Blijkt een voorbeeldbedrag hierboven
onjuist, dan gaan de regels voor en meldt de bouwer het verschil.

## Acceptatietest eigenaar

Te bewijzen met de leveringen in de gedeelde broncache.

1. **Shell en Heineken, 2025.** De kaart toont een overschot met de bedragen uit de tabel. Herkomst van Shell noemt de
   57.770 aan handels- en overige schulden en dat daarvan hoogstens 4.671 meetelt.
2. **Het geval dat het eerst misgaat: Ahold Delhaize, 2025.** Het oordeel blijft onzeker, met minstens 0,82 keer. Een bouw die de
   post geheel weglaat, toont hier een overschot.
3. **Genuine Parts, 2025.** De kas is hoogstens 477 en het tekort staat vast. Over 2023 blijft het oordeel onzeker.
4. **LVMH, 2020.** De rentelast is open, dus de bovengrens blijft 24.597 en het oordeel onzeker.
5. **Alphabet en ASML** houden hun bedragen en oordelen. Rentedekking, de overige kaarten en Prijs veranderen bij geen enkel aandeel.
6. Op 375 pixels breed is bij Genuine Parts *hoogstens* bij de kas en het tekort te lezen.

## Buiten deze stap

- **Apple, Philip Morris en UnitedHealth.** Overige verplichtingen onder US GAAP zijn een restpost, waarin leases en rente kunnen zitten.
- **TotalEnergies en Iberdrola.** Hun eigen begrip is alleen aan een breed totaal verankerd. Een naam is geen bewijs.
- **NextEra.** Er is geen verslag over deze boekjaren verwerkt. De oorzaak is een aparte vraag.
- **Leveranciersfinanciering als schuld tellen.** Bij Ahold gaat het in 2025 om 1.396 miljoen EUR. Bij andere ondernemingen is het bedrag
  niet nagegaan, en het staat bij Ahold alleen in een tekstblok.
- **Leases in handelsschulden.** Staat een lease nergens op de balans, dan geldt de bestaande aanname dat zij in de leningen zit.

Deze punten blijven staan in het [onderzoek](../../../docs/onderzoek/kas-en-verplichtingen.md#wat-open-blijft).

## Bronproef

Op 30 december 2026 nagerekend met de uitkomsten van `main`, zonder netwerk. De tien IFRS-ondernemingen Heineken, Airbus, Air
Liquide, Shell, TotalEnergies, LVMH, Iberdrola, Sligro, ASML en Ahold Delhaize zijn over alle jaren doorgerekend. Alleen bij
Shell, Heineken en Ahold Delhaize verandert een grens of oordeel. Bij de andere ontbreekt de post als afzonderlijke mogelijke
post, of is de rentelast niet volledig bekend. Sligro meldt in 2023 en 2024 een ander begrip, voor overlopende posten; dat blijft
zoals nu.
Genuine Parts is van de 22 de enige die in de laatste vijf jaren alleen kas inclusief geblokkeerde kas meldt.

| Post, 2025 | Shell, USD | Heineken, EUR | Ahold Delhaize, EUR |
|---|---:|---:|---:|
| Zeker financieel | 9.128 | 3.088 | – |
| Andere mogelijke posten | – | – | 3.582 |
| Handels- en overige schulden | 57.770 | 9.548 + 543 | 9.009 |
| Rentelast | 4.671 | 620 | 815 |
| Nieuwe bovengrens | 13.799 | 3.708 | 4.397 |

De proef rekende met de opgeslagen grenzen, niet met gewijzigde code.
