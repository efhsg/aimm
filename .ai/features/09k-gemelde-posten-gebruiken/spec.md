# Stap 09k — Gemelde posten gebruiken en tonen

**Status:** concept

## Resultaat

**Staat het bedrag in het jaarverslag, waarom zie ik het dan niet?**

1. AIMM gebruikt een rechtstreeks gemelde standaardpost uit de eigen groepsstaat, tenzij de
   publicatie haar aantoonbaar tegenspreekt. Twijfel wordt een voorbehoud en geen leeg vak.
2. Blijft een bedrag toch open, dan zie ik onder **Herkomst** welke posten wel zijn gemeld, met
   hun bedrag en de reden waarom AIMM ze niet gebruikt.

Ik krijg daardoor marge, rendement en vrije kasstroom bij ondernemingen waar die nu zonder goede
reden ontbreken. Waar iets echt ontbreekt, kan ik dat zelf nagaan.

## Bronproef

Op 22 december 2026 rekende een proef in het geheugen de 20 leveringen van `loop-65` en negen
nieuwe leveringen door met twee soepeler regels, voor omzet en investeringen. Geen bestaand bedrag
in omzet, resultaat, marge, investeringen, vrije kasstroom of ROCE veranderde. Alleen open plekken
werden gevuld. Nieuwste boekjaar, in miljoenen:

| Onderneming | Nu open | Met de proef | Waarom AIMM het nu weigert |
|---|---|---|---|
| Walmart 2026, USD | omzet, investeringen | 713.163 · 26.642 · marge 4,2% | Een andere batenpost van 6.750. Een verkoop van aandelen van 927 |
| Philip Morris 2025, USD | omzet, investeringen | 40.648 · 1.569 · marge 36,6% | Een accijnsbedrag buiten de winststaat |
| ASML 2025, EUR | omzet, investeringen | 32.667 · 2.710 · marge 36,9% | De omzet heet daar contractomzet, maar staat wel in de brutowinst |
| UnitedHealth 2025, USD | investeringen | 3.622 | Verstrekte leningen en overige investeringen |
| Alphabet 2025, USD | investeringen | 91.447 | Een post met overnames en immateriële activa van 1.592 |
| Heineken, Airbus, Iberdrola 2025, EUR | investeringen | 2.402 · 3.964 · 8.318 | Leningen, deelnemingen of verkoopopbrengsten |
| Genuine Parts 2025, USD | investeringen | 470 | Een verkoopopbrengst van 0,9 |

**Valkuilen.** Bij Ford en LVMH herkent AIMM geen aankooppost. De eerste proef toonde daar
0 aan investeringen. De onafhankelijke toets vond met nagebootste cijfers nog twee fouten: een klein deel
van de aankopen verscheen als totaal, en omzet inclusief accijns verscheen als netto-omzet. De methode
hieronder sluit alle drie uit. Die aanscherping is nog niet beproefd.

**Dekking.** Over de laatste vijf boekjaren van 19 ondernemingen stijgt het aandeel beschikbare
kernbedragen in de proef van 80% naar 91%. Van de 85 omzetbedragen lagen er 84 binnen 2% van EODHD.

## Methode

De regels gelden voor alle ondernemingen, zonder uitzondering per bedrijf.

**Omzet.** Een standaardpost voor omzet telt als zij in de rekenrelaties van de groepsstaat optelt
in de gemelde brutowinst of het gemelde bedrijfsresultaat, rechtstreeks of via tussentotalen. Dat geldt ook
voor contractomzet. Via tussentotalen is nog niet beproefd. Bij Air Liquide 2024 gaat het om 27.058 miljoen EUR.
De omzet blijft open bij tegenspraak:

- De staat trekt accijnzen of verkoopbelasting van die omzet af.
- Een toelichting meldt een accijnsbedrag en het omzetbegrip sluit belasting niet zelf uit. Bij Philip
  Morris sluit het begrip belasting wel uit.
- Het omzetbegrip zegt zelf dat belasting is inbegrepen, of zijn bedrag is gelijk aan zo'n gemelde post.
- Een andere post die volgens de koppeltabel omzet kan zijn, telt los daarvan mee in het resultaat. Bij
  Walmart zit de andere batenpost al in het gebruikte totaal.

**Bruto investeringen.** Het totaal wordt pas getoond als de aankoop van materiële vaste activa is herkend.
Bevat de investeringskasstroom ook uitgaven die AIMM niet kan indelen, dan staat er **minstens** bij het
bedrag en **hoogstens** bij de vrije kasstroom, met de posten en bedragen erbij. Dat voorbehoud blijft in elk
jaar bewaard. Analyse laat alleen conclusies staan die ook bij hogere investeringen gelden, ook bij
[herinvestering](../.archive/09-groei-en-herinvestering/spec.md). Ontvangsten uit verkoop maken de aankopen niet onzeker.

Deze regels vervangen de strengere regels voor omzet en investeringen in
[doel en gegevens](../../../docs/theorie/ondernemingen/doel-en-gegevens.md). De bouwer past die tekst mee aan.

**Bedrijfsresultaat.** Een gemeld bedrijfsresultaat in de winststaat van de groep telt ook als die
staat daarnaast kolommen per onderdeel toont. Voorwaarde is dat het bedrag voor de hele groep geldt
en aansluit op die staat. Bij Ford 2025 is dat −9.169 miljoen USD, bij een omzet van 187.267:
een marge van −4,9%. Dit deel is nog niet beproefd.

**Koppeltabellen.** Twee standaardbegrippen ontbreken daar mogelijk:
`us-gaap:RegulatedAndUnregulatedOperatingRevenue` (NextEra, 27.412 in 2025) en
`us-gaap:PaymentsToAcquireProductiveAssets` (Ford, 8.815 in 2025). De bouwer beslist met bronbewijs.

## Zicht op de keuze

**Bij het bedrag.** Onder **Herkomst** staat bij een open bedrag een blok **Gemeld, niet gebruikt**,
met per post de leesbare naam, het bedrag, de publicatie en de reden. Een eigen post van de onderneming
staat er alleen als de publicatie haar aan het standaardbegrip verankert. De eerste regel noemt de koppeling
in gewone taal: "Netto-omzet komt uit de post Revenues van het jaarverslag". De verwijzing naar de
koppeltabel blijft eronder staan. Een voorbehoud bij een gebruikt bedrag staat open in beeld.
Volg het [ontwerp van AIMM](../../../docs/ontwerp/design.md), vooral
[onzekerheid](../../../docs/ontwerp/design.md#6-onzekerheid).

**In de controle na elke bouw.** `scripts/opslagcontrole.sh` noemt per levering het nieuwste boekjaar
waarin omzet, bedrijfsresultaat, investeringen of leases open zijn terwijl een post wel is gemeld.
Ze toont ook welk deel van de kernbedragen over de laatste vijf boekjaren beschikbaar is, en welke
ondernemingen geen jaarcijfers hebben. Dat is informatie en maakt de controle niet rood. Ze vindt alleen begrippen uit de koppeltabellen.
Is de omzet open zonder herkende post, terwijl er een winststaat is, dan meldt ze dat apart.

**Plaats.** Volg de [architectuur](../../../CLAUDE.md#architectuur). Alleen Normalisatie beslist en legt
gemelde maar niet gebruikte posten vast onder de bestaande sleutel `herkomst`. Analyse geeft ze
ongewijzigd door en beoordeelt of een conclusie standhoudt. Rapportage toont ze.

## Afbakening

- Een bedrag dat AIMM nu al toont, blijft gelijk. Elk verschil op `loop-65` is een gevuld open bedrag.
- AIMM leidt het bedrijfsresultaat van TotalEnergies 2021–2023 en Disney 2023–2024 zelf af. Dat wijkt
  26% tot 43% af van EODHD. De bouwer verklaart dit verschil in het verslag en wijzigt het bedrag hier niet.
- LVMH meldt een eigen bedrijfsresultaat inclusief deelnemingen. Dat blijft hier open, met de post in beeld
  die LVMH aan het standaardbegrip verankert.
- Siemens heeft in het gebruikte register geen XBRL-jaarverslag. ExxonMobil heeft een nieuwe holding
  met een nieuw SEC-nummer, zonder jaarverslagen. Beide vragen een andere oplossing.
- Leasebetalingen uit de toelichting horen bij [09j](../.archive/09j-leasebetalingen-uit-toelichting/spec.md).
- Een leesbare lijst van alle koppelingen in de app volgt pas als de belegger haar mist.
- Banken en verzekeraars blijven gelijk.

## Acceptatietest eigenaar

1. Voeg Walmart (WMT) toe en open **Verdienkracht**. Boekjaar 2026 toont omzet **713.163** miljoen USD,
   marge **4,2%** en bruto investeringen **26.642**. De verkoop van aandelen van 927 maakt dat bedrag niet onzeker.
2. Voeg LVMH (MC) toe en open **Herkomst** bij het open bedrijfsresultaat van 2024. Ik zie
   **Gemeld, niet gebruikt** met het gemelde bedrag van 18.907 miljoen EUR en de reden.
3. Open Disney. Omzet, marge en rendement zijn gelijk aan nu: 102.344, 14,7% en 9,0% in 2026.
