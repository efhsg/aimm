# Stap 09h — Betrouwbare jaarcijfers in Verdienkracht

**Status:** accepted

## Resultaat

**Zie ik na verversen bij elk aandeel van dezelfde onderneming dezelfde cijfers en kan ik nagaan welke jaren mijn oordeel dragen?**

In **Verdienkracht** kan ik van de vergelijking terug naar de gekozen jaarreeks,
de verslaggevingsgrondslag en de oorspronkelijke XBRL-posten. Als bewijs ontbreekt,
zie ik welke conclusie openblijft en welke bedragen ik nog wel kan gebruiken.

### 1. Eén jaarreeks na verversen — hoogste prioriteit

Nu koppelt [Verdienkracht](../../../backend/aimm/app.py#L326) bij verversen
alleen het geopende aandeel aan de nieuwe code. Een tweede aandeel kan daardoor
de oude reeks blijven tonen.

Als de bron bevestigt dat de oude ondernemingscode (CIK) en de nieuwe code (LEI)
bij dezelfde rapporterende onderneming horen, geldt de keuze van de jaarreeks
volgens [03a](../.archive/03a-gemeenschappelijke-jaarcijfers/spec.md) voor **alle**
gekoppelde aandelen, ook als ik maar één aandeel ververs. Levert een andere
ISIN later alleen diezelfde bevestigde CIK op, dan kan ik ook dat aandeel
verversen. De keuze van de publicatie blijft dan dezelfde als bij verversen
via de gekoppelde LEI (§2).

Ik zie dezelfde boekjaren, bedragen, verslagvaluta, uitkomst, bron en ophaaltijd.
Koers en noteringsvaluta blijven per notering behouden. Na een herstart kan ik
dezelfde cijfers zonder bronverbinding terugzien.

Zonder bewijs blijven de reeksen gescheiden. Bij een onzekere of strijdige
koppeling stopt de opvraag en zie ik de reden. Bij een mislukte verversing
zie ik bij het ververste aandeel waarom en herken ik bij alle aandelen de
vorige bruikbare reeks aan haar oorspronkelijke bron en ophaaltijd. Ontbrak die
reeks, dan blijft de uitkomst open. Bedragen uit verschillende leveringen worden
nooit samengevoegd om gaten te vullen.

### 2. De publicatie bewijst de grondslag — hoogste prioriteit

Nu sluit een LEI [de SEC als bron uit](../../../backend/aimm/normalisatie/__init__.py#L69).
Als het ESEF-register geen publicatie voor de onderneming bevat, kan ik in
Verdienkracht de SEC-publicatie voor de bevestigde CIK beoordelen. Ook een
SEC-indiening in dollars kan IFRS volgen.

Voor ondernemingen, banken en verzekeraars geldt dezelfde grondslag voor
dezelfde publicatie, ook in de uitleg van het oordeel. Per publicatie en
boekjaar kan ik het XBRL-bewijs nagaan. Waar **Herkomst** het begrip met
taxonomie al toont, volstaat dat.

- Bij een bewezen grondslag zie ik die ook als AIMM de verslagvorm nog niet
  ondersteunt. Ik zie dan welke uitkomst daardoor ontbreekt.
- Bij ontbrekend of strijdig bewijs blijft de grondslag open met de reden.
  Een ontbrekende post bij een bekende grondslag krijgt een eigen uitleg.
- Binnen een boekjaar en tussen de vergeleken jaren gebruikt een berekening
  alleen posten van dezelfde grondslag en bijbehorende taxonomie. Notering,
  valuta en aanleverkanaal bewijzen de grondslag niet. EODHD levert geen jaarcijfers.

### 3. Bekend bedrag buiten de vergelijking — hoge prioriteit

De [grafiek](../../../frontend/app/verdienkracht/winstkwaliteit.tsx#L164)
kiest nu de valuta van het laatste jaar met bedragen. De [analyse](../../../backend/aimm/analyse/kasstroom.py#L171)
gebruikt het laatste vergelijkbare jaar. In **Kas en groepswinst per jaar**
volg ik de vergelijking van de analyse. Een later, onvolledig jaar in een
andere valuta mag de vergelijkbare jaren niet uit de grafiek laten verdwijnen.

Een bekend bedrag buiten de schaal blijft apart leesbaar met jaar, valuta en
reden van uitsluiting. Grafiek, tekst voor schermlezers en periodeoverzicht
onderscheiden een bekend maar uitgesloten bedrag, een ontbrekende post en nul.
De periode telt alleen de door de analyse geselecteerde jaren mee.

## Bronproef

**Koppeling.** De [broncacheproef van 09f3](../09f3-vergelijking-bronproef/implementation/report.md#praktijkproef-herstel-r8)
gebruikte CIK 40987 met nagebootste identificatie. Herhaal die overgang in
Verdienkracht met twee proefaandelen A en B met verschillende ISIN's. Beide
beginnen met de oude reeks. Laat zowel ESEF als SEC bruikbare cijfers bieden.
Ververs alleen B met een bevestigde CIK en LEI. De ESEF-publicatie levert
één extra boekjaar. Ook A toont dat jaar en dezelfde marge. Ververs daarna
A met alleen de eerder bevestigde CIK. A en B tonen nog steeds dezelfde
ESEF-publicatie, nu met de nieuwe ophaaltijd.

Herhaal het verversen van B vanuit de beginstand met een strijdige CIK en
apart met bevestigde CIK en LEI maar zonder bruikbare jaarcijfers in de
nieuwe levering. In beide gevallen behouden A en B de oude reeks en marge
met de oorspronkelijke bron en ophaaltijd. B verklaart wat er misging.

**Grondslag.** Open via de gewone route in Verdienkracht een onderneming
buiten de EU met LEI, zonder publicatie in het ESEF-register en met
`ifrs-full`-feiten voor haar 20-F in SEC Companyfacts. Controleer die
voorwaarden aan de bron, bijvoorbeeld voor [Novartis 2025](https://www.sec.gov/Archives/edgar/data/1114448/000111444826000004/nvs-20251231.htm)
([LEI](https://lei.bloomberg.com/leis/view/5493007HIVTX6SY6XD66), [Companyfacts](https://data.sec.gov/api/xbrl/companyfacts/CIK0001114448.json)).
Verwacht SEC als bron en IFRS als grondslag. Gebruik voor de bedragcontrole
bij Shell de SEC-indiening zelf, ook als er een Europese publicatie is.

| Publicatie | Controleerbaar bronfeit | Verwachting |
|---|---|---|
| [Shell 20-F 2025](https://www.sec.gov/Archives/edgar/data/1306965/000162828026017024/shel-20251231.htm), indiening `0001628280-26-017024` | [`ifrs-full:Revenue`](https://data.sec.gov/api/xbrl/companyconcept/CIK0001306965/ifrs-full/Revenue.json) over 2025, 266.886 miljoen USD | IFRS. Bij ontbrekende ondersteuning voor 20-F is die beperking zichtbaar. |
| [Apple 10-K 2025](../.archive/09e-herkomst/implementation/report.md#bronproeven) | `us-gaap:OperatingIncomeLoss` | Bedrijfsresultaat 133.050 miljoen USD onder US GAAP. |
| [Ahold Delhaize ESEF 2025](../.archive/09e-herkomst/implementation/report.md#bronproeven) | `ifrs-full:ProfitLossFromOperatingActivities` | Bedrijfsresultaat 3.542 miljoen EUR onder IFRS. |

**Valuta.** Gebruik deze fictieve reeks voor dezelfde activiteiten, met alle
overige benodigde posten beschikbaar. Bedragen in miljoenen.

| Boekjaar | Valuta | Operationele kasstroom | Groepswinst | In de vergelijking |
|---|---|---:|---:|---|
| 2023 | EUR | 100 | 80 | Ja |
| 2024 | EUR | 120 | 90 | Ja |
| 2025 | USD | 130 | ontbreekt | Nee, groepswinst ontbreekt |

De twee vergelijkbare jaren leveren samen 220 miljoen EUR operationele kasstroom
en 170 miljoen EUR groepswinst. De 130 miljoen USD blijft afzonderlijk zichtbaar.

## Afbakening

De [architectuur](../../../CLAUDE.md#architectuur) blijft leidend. De wijziging
van de kasmaat blijft bij [06a](../.archive/06a-kas-na-leases/spec.md). Deze stap vraagt geen
volledige verwerking van nieuwe verslagvormen, valutaomrekening, algemene
herbouw van de broncache of opschoning van normalisatie en tests.

## Acceptatietest eigenaar

Laat de bouwer de drie proeven buiten de eigen portefeuille klaarzetten.

1. Ververs B en open A na een herstart zonder bronverbinding. Controleer het
   extra boekjaar, de marge, ESEF als bron en de ophaaltijd bij beide aandelen.
   Herstel de bronverbinding en ververs A met alleen de bevestigde CIK.
   Beide aandelen tonen dezelfde reeks uit dezelfde ESEF-publicatie met
   een nieuwe ophaaltijd.
   Controleer bij zowel de strijdige CIK als de bevestigde koppeling zonder
   bruikbare nieuwe cijfers de oude reeks, marge, bron en ophaaltijd bij
   beide aandelen en de reden bij B.
2. Open het aandeel zonder ESEF-publicatie en controleer dat Verdienkracht
   SEC en IFRS toont. Controleer ook IFRS bij de SEC-proef van Shell. Als AIMM de
   omzet toont, moet die 266.886 miljoen USD zijn. Anders moet zichtbaar
   zijn dat AIMM deze verslagvorm nog niet ondersteunt.
3. Open de kasgrafiek. Controleer de twee EUR-jaren en de afzonderlijke
   130 miljoen USD in 2025. Alleen de groepswinst van 2025 is onbekend.
