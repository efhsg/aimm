# Jaarcijfers uit een 20-F en een 40-F

**Status:** accepted · [roadmap](../../../docs/roadmap.md) · [bronproef](bronproef.md) ·
weergave volgens [design.md](../../../docs/ontwerp/design.md)

## Resultaat

**Ik kan een onderneming van buiten Europa en de VS op dezelfde manier beoordelen als Ahold of Nvidia, zodra zij haar
jaarverslag met XBRL als 20-F of 40-F bij de SEC indient.**

Nu staan zulke aandelen in Mijn aandelen met een koers en zonder jaarcijfers. De reden is steeds de soort verslag:
"AIMM verwerkt IFRS-jaarcijfers uit een SEC 40-F nog niet." Straks geldt voor deze verslagen wat voor elk ander
jaarverslag geldt. Dit komt in het nieuwste boekjaar te staan, met de koersen van 2 januari 2027:

| | Pan American Silver (2025) | Barrick (2025) | Alibaba (boekjaar tot en met maart 2026) |
|---|---:|---:|---:|
| Verslag | 40-F, IFRS | 40-F, IFRS | 20-F, US GAAP |
| Omzet | 3.619 mln USD | 16.956 mln USD | 1.023.670 mln CNY |
| Bedrijfsresultaat | 1.233 mln USD | open | 50.150 mln CNY |
| Operationele marge | 34,1% | open | 4,9% |
| Rendement op kapitaal (ROCE) | 16,0% | open | 3,6% |
| Operationele kasstroom | 1.333 mln USD | 7.689 mln USD | 76.213 mln CNY |
| Verwaterde winst per aandeel | 2,56 USD | 2,93 USD | 5,50 CNY |
| Koers / winst | 12,8 | 11,9 | open |
| Beurswaarde | open | 58,4 mld USD | open |

Bij een nieuwere koers geldt dezelfde berekening. Wat openblijft, heeft een reden die de belegger kan lezen:

- **Barrick, bedrijfsresultaat.** Het verslag meldt geen bedrijfsresultaat. De bestaande regels kunnen het niet afleiden.
- **Pan American, beurswaarde.** Het voorblad noemt 421.847.046 aandelen. Dat is 10,6% meer dan het gewogen verwaterde
  aantal over 2025, en de XBRL van het verslag bewijst niet dat er één soort is. Dan geldt de bestaande grens van 5%.
- **Alibaba, koers / winst en beurswaarde.** De notering is een certificaat (ADR) voor meer dan één aandeel.

## De regels

**De grondslag kiest de regels, het kanaal alleen de lezer.** Een IFRS-jaarverslag van de SEC levert dezelfde feiten en
relaties als een ESEF-verslag en volgt daarna de bestaande IFRS-koppeltabellen en strategieën. Een US GAAP-jaarverslag in
een 20-F of 40-F volgt de bestaande route van de 10-K. Er komt geen tabel, strategie of uitzondering bij per
formulier of onderneming.

**De volgorde van XBRL blijft gelijk.** Eerst de rechtstreeks gemelde standaardpost, dan de bestaande afleidingen. Een
SEC-verslag heeft geen verankering van eigen begrippen. Een eigen begrip telt daar alleen via de rekenrelaties van
het verslag. Bewijzen die niets, dan blijft het bedrag open.

**De lijst met indieningen bepaalt welke jaarverslagen er zijn.** Companyfacts mist het nieuwste 20-F van TSMC en
Toyota, terwijl het XBRL-bestand van dat verslag bij de SEC staat. Een IFRS-verslag wordt daarom uit zijn eigen
XBRL-bestanden gelezen. Kent de lijst een nieuwer jaarverslag dat AIMM niet kon lezen, dan zegt AIMM dat. Het oudere
jaar geldt dan niet stil als het nieuwste. Ontbreekt de lijst of is ze onleesbaar, dan blijven de bekende jaarcijfers
zichtbaar met de melding dat AIMM niet kon vaststellen welk jaarverslag het nieuwste is.

**De verslaggevingsvaluta.** Veel buitenlandse verslagen rekenen alleen het nieuwste jaar om naar USD, voor het gemak van
de lezer. Het bestaande bewijs laat dat jaar dan open. `verslagvaluta` krijgt daarom één bewijs erbij, na de
bestaande: staan de andere boekjaren van hetzelfde verslag allemaal in dezelfde ene valuta, dan is dat de
verslaggevingsvaluta. De SEC-route volgt dezelfde keuze, ook voor de winst per aandeel.

**Het aantal aandelen** komt uit XBRL: de jaarrekening of het voorblad van hetzelfde verslag. Het AFM-register hoort bij
Nederlandse uitgevende instellingen en wordt voor deze verslagen niet gevraagd. Spreken voorblad en balans elkaar voor
dezelfde aandelen op dezelfde peildatum tegen, dan blijft de beurswaarde open met reden zolang het verslag die
tegenspraak niet opheldert. Dat geldt ook bij één bewezen soort. Alibaba meldt per 31 maart 2026 op het voorblad
1.858.037.427 aandelen en op de balans 18.580.374.278. De bestaande 5%-controle toetst alleen bij onzekerheid over de
aandelensoorten of het aantal volledig is.

**Wie beslist.** Normalisatie (`grondslag`) beslist welk verslag telt en welke bestanden nodig zijn. Ophalen haalt die op,
zoals nu bij een 10-K. De lezer van Normalisatie vertaalt ze. Analyse noemt de juiste verslagvorm en legt bij de
winst sinds het jaarverslag uit dat AIMM bij deze SEC-jaarverslagen geen 6-K's leest.

**Eén plek voor de verslagvormen.** Welke SEC-formulieren een jaarverslag zijn en welke AIMM verwerkt, staat alleen bij
`grondslag`. Alle andere onderdelen van Normalisatie volgen die keuze en houden geen eigen lijst met jaarverslagvormen bij. Een volgende
verslagvorm vraagt dan één wijziging. De [bronproef](bronproef.md#waar-de-vorm-van-het-verslag-nu-vastligt) noemt de plekken van nu.

## Welke eis voorgaat

1. Noemt het ESEF-register een verslag van de onderneming, dan levert ESEF de jaarcijfers, ook als zij een 20-F indient.
2. Het nieuwste jaarverslag bepaalt de grondslag. Oudere verslagen met een andere grondslag tellen niet mee, met reden.
   Een kortere reeks gaat dus voor een langere reeks met een breuk.
3. Wat nu vaststaat, verandert niet. De nieuwe valutaregel geldt alleen waar de keuze anders openblijft.
4. Een open bedrag met reden gaat voor een bedrag dat alleen waarschijnlijk is.

Erwin ging op 2 januari 2027 akkoord met SEC/XBRL als bron voor ondernemingen van buiten de VS die een 20-F of 40-F
indienen en geen ESEF-verslag hebben. [CLAUDE.md](../../../CLAUDE.md#architectuur) legt dat vast.

## Acceptatietest eigenaar

Alibaba, Barrick en Pan American staan zonder XBRL-bijlagen in de gedeelde broncache. De testomgeving haalt die bijlagen en
TSMC live op bij de SEC. Proef 5 gebruikt bestaande leveringen uit de broncache. De acceptatie mag het bewijs van de bouw
voor dezelfde versie hergebruiken.

1. Ververs Pan American Silver. De bedragen uit de tabel staan er. De beurswaarde is open en noemt de afwijking van meer
   dan 5%.
2. Ververs Barrick. Omzet, kas, winst per aandeel, koers / winst en beurswaarde staan er (1.675.360.395 aandelen × de
   koers). Marge en rendement zijn open met de reden. Het AFM-register is niet gevraagd.
3. Ververs Alibaba (US01609W1027). Omzet, bedrijfsresultaat en winst per aandeel over 2026 staan in CNY, niet in USD en niet open.
   Koers / winst en beurswaarde zijn open omdat de notering een certificaat is. Nergens staat een beurswaarde op basis van
   1,86 miljard aandelen.
4. Voeg TSMC toe (US8740391003). Het nieuwste boekjaar is 2025, met 3.809.054 mln TWD omzet, een bedrijfsresultaat van
   1.936.092 mln TWD en een ROCE van 32,8%. Ook hier blijven koers / winst en beurswaarde open wegens het certificaat.
   Ontbreekt het XBRL-bestand van het nieuwste verslag in de levering, dan meldt AIMM dat verslag als niet gelezen.
   Ontbreekt alleen de lijst met indieningen, dan staat bij de jaarcijfers dat het nieuwste verslag onzeker is.
5. Herbereken Genuine Parts, Ahold Delhaize en Samsung uit de broncache. Jaarcijfers, koers / winst en beurswaarde zijn gelijk aan
   die van vóór deze stap.

**Bronbewijs voor proef 3 en 4.** Controleer de CFI-code bij het ISIN in de gebruikte FIRDS-gegevens. AIMM herkent
een certificaat aan `ED`. Ter vergelijking vermeldt Quotrix `EDSXFR` voor
[Alibaba](https://www.quotrix.de/dokument-download/quotrix/kursblatt/Kursblatt-Quotrix-2026.03.23.pdf#page=57),
[TSMC](https://www.quotrix.de/dokument-download/quotrix/kursblatt/Kursblatt-Quotrix-2024.08.06.pdf#page=629),
[Novartis](https://www.quotrix.de/dokument-download/quotrix/kursblatt/Kursblatt-Quotrix-2025.03.28.pdf#page=796) en
[Toyota](https://www.quotrix.de/dokument-download/quotrix/kursblatt/Kursblatt-Quotrix-2025.09.04.pdf#page=1055).

## Waar het het eerst misgaat

- Een verslag levert zijn relaties los (`_pre.xml` en `_cal.xml`) of in het schema (`.xsd`), zoals Alibaba en de nieuwste
  twee van Toyota. Beide vormen moeten hetzelfde opleveren.
- Een aanvulling (20-F/A) kan zonder jaarrekening komen, zoals bij Alibaba op 23 februari 2024. Zij vervangt het jaarverslag niet.
- TSMC meldt de winst per aandeel ook per certificaat (327,34 naast 65,47 TWD). Alleen het bedrag per gewoon aandeel telt.
- De cijfers van een recent jaar kunnen ouder zijn dan de laatste kwartaalcijfers. Buitenlandse ondernemingen publiceren
  die in een 6-K. AIMM mag niet de indruk wekken dat er niets nieuwers is.

## Buiten deze stap

Alles hieronder staat als vervolg op de [roadmap](../../../docs/roadmap.md).

- **Het bedrijfsresultaat als het verslag het niet meldt**, zoals bij Barrick, Agnico Eagle en Canadian Natural. Elk van de drie
  heeft een andere opbouw. Vanaf boekjaar 2027 verplicht IFRS 18 een gemeld bedrijfsresultaat.
- **Hoeveel aandelen een certificaat vertegenwoordigt.** Nodig voor de prijs van Alibaba, TSMC, Novartis en Toyota.
- **Banken en verzekeraars met een 20-F of 40-F.** Zij houden hun huidige melding.
- **Winst uit een 6-K.** De winst sinds het jaarverslag blijft open met reden.
- Ondernemingen zonder ESEF- of SEC-verslag met XBRL.
