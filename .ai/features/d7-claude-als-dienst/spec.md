# D7 — Claude als tweede dienst

**Status:** concept · vervolg op [D6](../d6-model-en-denktijd/spec.md) op de [roadmap](../../../docs/roadmap.md#duiding-in-gesprek-met-een-specialist)

**Wacht op Erwin:** de wijziging van de architectuurregel onder [Architectuur](#architectuur).

## Resultaat

**Houdt de verklaring stand als een andere dienst dezelfde vraag beantwoordt?**

Nu beantwoordt alleen Codex mijn vragen. Straks kies ik per gesprek Codex of Claude, met het model
en de denktijd van D6. Rol, opdracht en cijfers zijn bij beide gelijk. Een verschil tussen twee antwoorden wijst mij dan
op een aanname of een bron die ik zelf moet nagaan.

**Aanleiding.** Op 28 december 2026 vroeg ik bij Ahold Delhaize: "Hoe doet de concurrentie het?"
Codex zette Ahold met 0,5% groei in de VS boven Kroger met 0,1%. Het noemde niet dat lagere
medicijnprijzen de ketens ongelijk raakten. Claude kreeg dezelfde modelinvoer en zag dat wel: na
dezelfde correctie staat Kroger op ongeveer 1,5% en Ahold op ongeveer 1,1%.

## Wat ik zie

- **De dienst naast model en denktijd.** Kies ik een andere dienst, dan volgen haar eigen modellen en niveaus.
- **Eén dienst per gesprek.** Codex en Claude kennen elkaars gesprekken niet. Wissel ik in een
  lopend gesprek, dan zegt AIMM vóór het versturen dat een nieuw gesprek begint. Mijn getypte vraag, rol en
  kaarten gaan mee; het oude gesprek blijft bestaan.
- **Hetzelfde antwoordscherm.** Gecontroleerde cijfers, het teken *niet te controleren*, de geopende pagina's met hun
  herkomst, zoekopdrachten, tegenvraag, stoppen en kopiëren werken bij beide diensten gelijk.
- **Een dienst die niet kan antwoorden, zegt waarom.** Bij een ontbrekende of verlopen aanmelding, een bereikte
  limiet of een verdwenen sessie zie ik wat ik kan doen. De andere dienst blijft bruikbaar.

## Afspraken

- Claude draait op mijn abonnement, met een eigen aanmelding voor AIMM. AIMM valt nooit terug op betaalde API-toegang.
- **Geopend is alleen wat de specialist kon lezen.** Een pagina die een fout gaf, staat niet
  tussen de geopende pagina's. Een pdf telt pas als de tekst is gelezen.
- Claude leest ook pdf's. Ondernemingen publiceren hun verslagen vaak alleen zo, en juist die bron staat het
  dichtst bij het feit.
- De specialist kan zoeken en lezen op het web, meer niet. Zij bereikt geen aanmelding, sleutels, database, broncache of
  hulpagent. De opgeslagen kopie van een pagina die zij zelf opende, hoort bij dat lezen.
- De versie van Claude ligt vast, net als die van Codex, omdat de versie bepaalt welk gereedschap het model krijgt.
- Wat voor beide diensten geldt, bestaat één keer. Wat eigen is aan een dienst, blijft daarbij. Een derde dienst
  vraagt dan geen wijziging van scherm, opslag of opdracht.

De bouwer beslist hoe dit eruitziet, volgens de [huisstijl](../../../docs/ontwerp/design.md).

## Architectuur

Twee zinnen in [CLAUDE.md](../../../CLAUDE.md#architectuur) passen niet meer. Er komt geen regel bij.

"Duiding stelt de opdracht op en voert de beurt uit met Codex, in een eigen sessie op het abonnement" wordt:

> Duiding stelt de opdracht op en voert de beurt uit met de dienst die de belegger kiest, Codex of
> Claude, in een eigen sessie op het abonnement.

"Het model zoekt en leest zelfstandig op het web om zijn antwoord te onderbouwen" wordt:

> Het model zoekt en leest zelfstandig op het web om zijn antwoord te onderbouwen, ook in pdf's die het daar opent.

De zin erna blijft gelden: "Ander gereedschap, geheimen, database en broncache heeft het niet."

## Bronproef

Proef op 28 december 2026 met Claude Code 2.1.358, die al in het image staat, op mijn abonnement. De proef draaide op
de ontwikkelcomputer, in een lege map en zonder eigen instellingen. De modelinvoer kwam letterlijk uit
AIMM. Opdrachtregel en antwoorden staan in [bronproef.md](bronproef.md).

| Vraag | Uitkomst |
|---|---|
| Blijft het gereedschap beperkt? | Ja. Het programma meldt alleen `WebSearch` en `WebFetch`. |
| Volgt Claude de vorm van AIMM? | Ja, in drie van drie antwoorden: vaste onderdelen, links naar AIMM-cijfers en het blok met herkomst. De controle van die cijfers door AIMM is niet beproefd. |
| Rust elke weblink op een geopende pagina? | Ja, alle 26 links in de drie antwoorden. |
| Is een mislukte pagina herkenbaar? | Alleen aan de code. Een 403 of 404 komt binnen als een geslaagde stap. |
| Leest Claude pdf's? | Niet met `WebFetch` alleen: de kwartaalcijfers van Ahold bleven onleesbaar. Met leesrecht op zijn eigen opgeslagen kopie wel. Hij gaf toen de juiste Amerikaanse marge: 4,3% tegen 4,6%. |
| Blijven andere bestanden dan dicht? | `/etc/hostname` werd geweigerd. Dat ook de aanmelding dicht blijft, moet de bouw bewijzen. |
| Geeft Claude zelf een lijst met modellen? | Ja, met de niveaus per model. Bij Haiku 4.5 ontbreken niveaus. Claude neemt `high` daar zonder melding aan. |
| Kan ik binnen een gesprek van model wisselen? | Ja. Haiku 5.5 onthield een woord, Opus 5.6 noemde het in dezelfde sessie. |
| Is een verdwenen sessie herkenbaar? | Ja, met de reden `resume_target_not_found`. |

De antwoorden, alle met denktijd `high`:

| Vraag en model | Duur | Uitkomst |
|---|---:|---|
| Ahold, Opus 5.6 | 189 s | Corrigeert Walmart, Kroger, Ahold en Albertsons op dezelfde manier. |
| Ahold, Sonnet 5.6 | 212 s | Noemt een voorsprong op Kroger uitdrukkelijk niet aangetoond. |
| Shell, Opus 5.6 | 164 s | Oorzaken per bedrijfsonderdeel. De winst over negen maanden, de lagere productie en de nagerekende oorzaken kloppen met Shells verslag. |

Codex deed over dezelfde vragen 140 en 158 seconden.

**Grenzen.** Het zijn één of twee beurten per vraag; zij bewijzen niet dat Claude beter is. `WebFetch` laat een kleiner
model de pagina lezen en geeft de specialist een uittreksel. Zij ziet dus niet altijd de letterlijke tekst. De bedragen die
ik natrok klopten, maar dit blijft een verschil met Codex. `WebFetch` geeft ook geen paginatitel; dan toont AIMM de
bestandsnaam, zoals na het [herstel van de paginatitel](../../bugfix/.archive/onleesbare-paginatitel/report.md).
Aanmelden vanuit de container is niet beproefd.

## Acceptatietest eigenaar

Vooraf meld ik AIMM eenmaal aan bij Claude, volgens de README. Deze stap vraagt nieuwe gegevens van het web; het
bouwverslag bevat van proef 2 en 3 de echte beurt met vraag, antwoord en geopende pagina's.

1. Vóór de aanmelding: kies Claude en verstuur een vraag. AIMM zegt dat de aanmelding ontbreekt en hoe ik die
   regel. Een gesprek met Codex werkt gewoon.
2. Open na de aanmelding Ahold Delhaize, kaart *Klant en concurrentie*, 5 jaar, Fundamentele belegger. Kies Claude, Opus 5.6
   en `high` en vraag: "Hoe doet de concurrentie het?" De ketens zijn op dezelfde maatstaf en correcties vergeleken,
   of het verschil staat erbij. Een klik op een onderstreept cijfer opent de kaart.
3. Vraag daarna: "Lees het tussentijdse verslag van Ahold over het derde kwartaal van 2026 als pdf. Wat was de onderliggende
   marge in de Verenigde Staten, en een jaar eerder?" Het antwoord noemt 4,3% en 4,6%. De pdf staat bij de geopende pagina's.
4. Kies in dit gesprek Codex. AIMM zegt vóór het versturen dat een nieuw gesprek begint. Mijn vraag blijft staan en
   het gesprek met Claude blijft leesbaar.
5. Verstuur een vraag en stop haar tijdens het antwoord. De tekst tot dan toe blijft staan en ik kan verder vragen.
6. Kopieer een antwoord van Claude. De kopie noemt Claude, het model en de denktijd.

## Buiten deze stap

- Beide diensten tegelijk laten antwoorden of hun antwoorden automatisch vergelijken.
- Een lopend gesprek met zijn geschiedenis overzetten naar de andere dienst.
- Een oordeel van AIMM over welke dienst beter is.
- Andere diensten dan Codex en Claude.
