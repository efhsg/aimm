# D7 — Claude als tweede dienst

**Status:** accepted · vervolg op [D6](../d6-model-en-denktijd/spec.md) op de [roadmap](../../../../docs/roadmap.md#duiding-in-gesprek-met-een-specialist)

## Resultaat

**Houdt de verklaring stand als een andere dienst dezelfde vraag beantwoordt?**

Nu beantwoordt alleen Codex mijn vragen. Straks kies ik per gesprek Codex of Claude, met het model
en de denktijd van D6. Rol, opdracht en cijfers zijn bij beide gelijk. Verschillen de antwoorden, dan kan ik
de aannames, de bronnen en de manier waarop de specialist die las nagaan.

**Aanleiding.** Op 28 december 2026 vroeg ik bij Ahold Delhaize: "Hoe doet de concurrentie het?"
Codex zette Ahold met 0,5% groei in de VS boven Kroger met 0,1%. Het noemde niet dat lagere
medicijnprijzen de ketens ongelijk raakten. Claude kreeg dezelfde modelinvoer en zag dat wel: na
dezelfde correctie staat Kroger op ongeveer 1,5% en Ahold op ongeveer 1,1%.

## Wat ik zie

- **De dienst naast model en denktijd.** Kies ik een andere dienst, dan volgen haar eigen modellen en niveaus.
- **Eén dienst per gesprek.** Codex en Claude kennen elkaars gesprekken niet. Wissel ik in een
  lopend gesprek, dan zegt AIMM vóór het versturen dat een nieuw gesprek begint. Mijn getypte vraag, rol,
  kaarten en de vastgelegde cijfers en periode voor mijn volgende bericht gaan mee, inclusief ingevoegde cijfers.
  Een citaat hoort bij het oude gesprek. Vóór de wissel zie ik welk citaat ik eerst moet verwijderen als ik
  wil wisselen. Het oude gesprek blijft bestaan.
- **Hetzelfde antwoordscherm.** Gecontroleerde cijfers, het teken *niet te controleren*, de geopende pagina's met hun
  herkomst, zoekopdrachten, tegenvraag, stoppen en kopiëren werken bij beide diensten gelijk.
  Kreeg de specialist een uittreksel van een webpagina, dan zie ik dat bij de bronnen en in de kopie.
- **Een dienst die niet kan antwoorden, zegt waarom.** Bij een ontbrekende of verlopen aanmelding, een bereikte
  limiet of een verdwenen sessie zie ik wat ik kan doen. Meldt de dienst een weigering, dan herken ik die
  ook als er al tekst staat. Die tekst telt dan niet als voltooid antwoord. De andere dienst blijft bruikbaar.

## Afspraken

- Claude draait op mijn abonnement, met een eigen [aanmelding](#aanmelding) voor AIMM. AIMM valt nooit terug op betaalde API-toegang.
- **Geopend is alleen wat de specialist kon lezen.** Een pagina die een fout gaf, staat niet
  tussen de geopende pagina's. Een pdf telt pas als de tekst is gelezen. Kon de specialist het gevraagde
  deel niet lezen, dan staat dat bij het antwoord.
- Claude leest ook pdf's. Ondernemingen publiceren hun verslagen vaak alleen zo, en juist die bron staat het
  dichtst bij het feit.
- De specialist kan zoeken en lezen op het web, meer niet. Zij bereikt geen aanmelding, sleutels, database, broncache of
  hulpagent. De opgeslagen kopie van een pagina die zij zelf opende, hoort bij dat lezen.
- De versie van Claude ligt vast, net als die van Codex, omdat de versie bepaalt welk gereedschap het model krijgt.
- Wat voor beide diensten geldt, bestaat één keer. Wat eigen is aan een dienst, blijft daarbij. Een derde dienst
  vraagt dan geen wijziging van scherm, opslag of opdracht.

De bouwer beslist hoe dit eruitziet, volgens de [huisstijl](../../../../docs/ontwerp/design.md).

## Architectuur

Erwin keurde op 29 december 2026 twee gewijzigde zinnen goed. Zij staan in [CLAUDE.md](../../../../CLAUDE.md#architectuur),
onder "Duiding legt uit en wijzigt niets". Er kwam geen regel bij.

## Aanmelding

AIMM neemt de werkwijze van PromptManager over: een token dat een jaar geldig is, uit de lokale `.env`.
Erwin maakt het eenmaal met `claude setup-token`: link openen, code plakken, token in `.env` zetten.

| Mogelijkheid | Oordeel |
|---|---|
| Token van een jaar | Gekozen. Anthropic wijst deze route aan voor omgevingen zonder browser. Er is geen bestand dat ververst of gedeeld moet worden. |
| `claude auth login` in de container | Werkt ook met link en code. De aanmelding verloopt eerder en vraagt schrijfbare opslag. |
| Aanmelding van de computer kopiëren | Vervalt. Twee plekken delen dan één aanmelding die ververst wordt; de documentatie zegt niet of dat goed gaat. |

PromptManager bewaart daarnaast een aanmeldbestand voor zijn verbruiksmeter. AIMM heeft die meter niet en laat dat weg.

- Alleen het werkproces krijgt het token, en geeft het alleen door aan Claude. Het staat niet in Git, log, database of antwoord.
- Een API-sleutel gaat bij Claude vóór het token. Claude krijgt er daarom geen, zodat AIMM niet ongemerkt op betaalde toegang draait.
- Sessies en opgeslagen pagina's van Claude blijven bewaard als de container wordt vernieuwd. Anders eindigt elk gesprek bij een release.
- Een worktree krijgt geen persoonlijk token, net als bij Codex.

## Bronproef

Proef op 28 december 2026 met Claude Code 2.1.358, die al in het image staat, op mijn abonnement. De proef draaide op
de ontwikkelcomputer, in een lege map en zonder eigen instellingen. De modelinvoer kwam letterlijk uit
AIMM. Opdrachtregel en antwoorden staan in [bronproef.md](bronproef.md).

| Vraag | Uitkomst |
|---|---|
| Blijft het gereedschap beperkt? | Ja. Het programma meldt alleen `WebSearch` en `WebFetch`. |
| Volgt Claude de vorm van AIMM? | Ja, in drie van drie antwoorden: vaste onderdelen, links naar AIMM-cijfers en het blok met herkomst. De controle van die cijfers door AIMM is niet beproefd. |
| Kon de specialist elke gelinkte pagina lezen? | Alle 26 links in de drie antwoorden waren opgevraagd. Opus noemt de pdf van Ahold onleesbaar en haalt de marge al uit het persbericht. |
| Is een mislukte pagina herkenbaar? | Alleen aan de code. Een 403 of 404 komt binnen als een geslaagde stap. |
| Leest Claude pdf's? | Niet met `WebFetch` alleen: de kwartaalcijfers van Ahold bleven onleesbaar. Met leesrecht op zijn eigen opgeslagen kopie wel. Hij gaf toen de juiste Amerikaanse marge: 4,3% tegen 4,6%. |
| Blijven andere bestanden dan dicht? | Ja. `/etc/hostname` en Claudes eigen instellingenbestand `.claude.json` werden geweigerd. |
| Werkt het token van een jaar in een container? | Ja, op 29 december in de container van PromptManager, met een lege map en zonder aanmeldbestand. Zoeken, lezen en de pdf slaagden. |
| Start het aanmaken van een token in de container van AIMM? | Ja. Het toont een link en vraagt een code. Afronden doet Erwin. |
| Is een ontbrekend of ongeldig token herkenbaar? | Ja, in de container van AIMM. Ontbrekend: "Not logged in". Ongeldig: fout 401. |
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
bestandsnaam, zoals na het [herstel van de paginatitel](../../../bugfix/.archive/onleesbare-paginatitel/report.md).
Een volledige beurt in de container van AIMM is nog niet beproefd; daarvoor is Erwins token nodig.
Per pagina uit een pdf lezen mislukte, omdat `pdftoppm` ontbrak. Dat programma ontbreekt ook in het image van AIMM.
De hele pdf in één keer lezen lukte wel. Of dat bij een lang jaarverslag ook lukt, is niet beproefd.

## Acceptatietest eigenaar

In de worktree mag de bouwer Claude nabootsen en de echte beurten in het bouwverslag openlaten.
Slagen de proeven met nabootsing, dan gaat D7 live (akkoord Erwin, 29 december 2026). De echte beurten
houden die livegang niet tegen: zonder token werkt Codex gewoon door.

Na de livegang doe ik in mijn eigen AIMM proef 1 zonder token. Daarna maak ik het token volgens de README,
zet ik het in de lokale `.env` en voer ik de overige proeven uit. D7 geldt pas als geslaagd als het
bouwverslag voor proef 2 en 3 de echte beurten met vraag, antwoord en geopende pagina's bevat,
inclusief het leesbewijs uit proef 3.

1. Vóór de aanmelding: kies Claude en verstuur een vraag. AIMM zegt dat de aanmelding ontbreekt en hoe ik die
   regel. Een gesprek met Codex werkt gewoon.
2. Open na de aanmelding Ahold Delhaize, kaart *Klant en concurrentie*, 5 jaar, Fundamentele belegger. Kies Claude, Opus 5.6
   en `high` en vraag: "Hoe doet de concurrentie het?" De ketens zijn op dezelfde maatstaf en correcties vergeleken,
   of het verschil staat erbij. Een klik op een onderstreept cijfer opent de kaart.
3. Vraag daarna: "Lees het tussentijdse verslag van Ahold over het derde kwartaal van 2026 als pdf. Wat was de onderliggende
   marge in de Verenigde Staten, en een jaar eerder?" Het antwoord noemt 4,3% en 4,6%. De pdf staat bij de geopende pagina's.
   Het bouwverslag toont dat Claude de tekst van die pdf met de marges las. Vraag ook naar een passage
   achterin een lang jaarverslag in pdf. Claude leest die passage of meldt dat dit niet lukte.
4. Typ een vraag met een ingevoegd cijfer en een citaat uit Claudes antwoord. Zet de kaart op 10 jaar
   en laat het gesprek op 5 jaar staan. Kies Codex. AIMM kondigt een nieuw gesprek aan en wijst
   vóór de wissel het citaat aan dat niet mee kan. Verwijder het citaat, wissel en verstuur de vraag.
   Controleer dat de tekst, het ingevoegde cijfer, rol, kaarten en dezelfde cijfers over 5 jaar meegingen.
   Het gesprek met Claude blijft leesbaar.
5. Verstuur een vraag en stop haar tijdens het antwoord. De tekst tot dan toe blijft staan en ik kan verder vragen.
6. Kopieer het antwoord van proef 2. De kopie noemt Claude, het model en de denktijd. Bij de bronnen
   en in de kopie zie ik dat Claude webpagina's via een uittreksel las.

Het bouwverslag mag de volgende gevallen nabootsen. Een pagina met status 403 of 404 en een opgehaalde
maar onleesbare pdf ontbreken bij de geopende pagina's. Bij een bereikte limiet zie ik wat ik kan doen.
Bij een weigering na de eerste regels zie ik dat het antwoord onvolledig is en waarom.

## Buiten deze stap

- Beide diensten tegelijk laten antwoorden of hun antwoorden automatisch vergelijken.
- Een lopend gesprek met zijn geschiedenis overzetten naar de andere dienst.
- Een oordeel van AIMM over welke dienst beter is.
- Andere diensten dan Codex en Claude.
