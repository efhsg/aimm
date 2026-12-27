# D5 — De specialist raadpleegt zelf bronnen

**Status:** concept · vervolg op D4.6 op de [roadmap](../../../docs/roadmap.md#duiding-in-gesprek-met-een-specialist)

**Besluit van Erwin, 27 december 2026:** de nieuwe architectuurregel is goedgekeurd, op voorwaarde
dat de bronproef in AIMM zelf slaagt. Zie [Architectuur](#architectuur).

## Resultaat

**Krijg ik een volledig onderbouwd antwoord, en waarop rust het?**

Een specialist in AIMM kent nu alleen het cijferpakket en haar eigen, mogelijk
verouderde kennis. Mist zij iets, dan kan zij het alleen opsommen. Straks haalt zij
zelfstandig op wat zij mist. Zij bepaalt welke feiten het antwoord nodig heeft, welke
bron zij daarvoor opent en wanneer zij genoeg weet. Ik zie onder het antwoord welke pagina's zij opende en
van wie die zijn, zodat ik zelf weeg wie het zegt.

**Volledig onderbouwd** betekent: elke bewering die het antwoord draagt, rust op een
cijfer van AIMM of op een geopende bron. Wat zij niet kon vinden of alleen vermoedt,
staat er als zodanig bij. Volledig betekent niet dat alles te vinden is.

De cijfers over kwaliteit en prijs blijven die van AIMM. Wat de specialist op het web
vindt, is uitleg en wordt nooit een cijfer van AIMM.

**Aanleiding.** Het gesprek over Shell PLC (SHELL · Euronext Amsterdam) van
26 december 2026 om 16:46, Fundamentele belegger via Codex (gpt-6.3-astra). Mijn vraag:

> Hoe verklaren we het winstherstel. Is dat alleen de hogere olieprijs?

Het antwoord opent met: "Ik kan hier de ontwikkeling van de olieprijs en de actuele
toelichting van Shell niet extern verifiëren." Acht mogelijke oorzaken staan onder
*eigen kennis, kan verouderd zijn*. Onder *Wat ik miste* staan zeven gegevens, zoals
gerealiseerde prijzen, productievolumes en winst per bedrijfsonderdeel.

Die gegevens zijn openbaar. De specialist wist wat zij miste en kon er niet bij.

## Wat ik zie

- **Zoeken zonder dat ik erom vraag.** De specialist beslist zelf of zij bronnen nodig
  heeft. Zoekopdrachten kunnen delen van mijn vraag bevatten; ik zie ze bij de beurt.
- **De geraadpleegde bronnen onder het antwoord.** Per pagina zie ik de herkomst in
  woorden, de titel, het domein en het tijdstip van openen. Een klik opent de pagina
  buiten AIMM. Ik lees ook waarop de specialist zocht.
- **Drie soorten uitspraken blijven te onderscheiden:** een cijfer van AIMM, een feit
  uit een geopende pagina en eigen kennis van de specialist.

## Doel van de specialist

Dit doel komt in het [sjabloon](../../../duiding/sjabloon.md):

> Geef de belegger een antwoord dat zelf na te rekenen en na te lezen is. Bepaal welke feiten
> je daarvoor nodig hebt, zoek op wat je mist en ga door tot je antwoord staat of blijkt
> dat iets niet te vinden is. Kies de bron die er het dichtst bij staat, meestal de
> onderneming zelf of een toezichthouder. Laat zien waarop elk feit rust en waar jouw
> eigen lezing begint.

Het doel vervangt regel 1 en 3 van het sjabloon. Die verbieden nu elk getal buiten het
cijferpakket en elk feit zonder geopende bron. Dat paste bij een specialist die niets kon
opzoeken.

## Wat AIMM doet

- AIMM toont en bewaart bij de beurt waarop is gezocht en welke pagina's zijn geopend, met
  hun herkomst. De kopie van [D4.4](../.archive/d4-4-antwoord-meenemen/spec.md) neemt ze mee.
- Alleen cijfers van AIMM krijgen een streep en openen een kaart, zoals nu.
- Lukt raadplegen niet, dan komt er toch een antwoord en zegt het dat.

De bouwer beslist hoe dit eruitziet, volgens de [huisstijl](../../../docs/ontwerp/design.md).

## Architectuur

Erwin keurde op 27 december 2026 goed dat het model zelf het web op mag, zonder uitknop
per beurt. Dat gaat in als de bronproef in AIMM zelf slaagt. In
[CLAUDE.md](../../../CLAUDE.md#architectuur) wijzigen dan twee zinnen en komt er geen regel bij.

"Het model heeft geen gereedschap, web, geheimen, database of broncache" wordt:

> Het model zoekt en leest zelfstandig op het web om zijn antwoord te onderbouwen.
> Ander gereedschap, geheimen, database en broncache heeft het niet.

"Een gesprek haalt nooit financiële bronnen op en wijzigt geen berekening, these of
beslissing" wordt korter, want een bericht van de onderneming lezen mag nu:

> Een gesprek wijzigt geen jaarcijfers, berekening, these of beslissing.

Dat alleen de applicatie bronleveringen ophaalt, staat al onder *Eerst Opslag raadplegen*.
Kiest de bronproef een ander middel dan Codex, dan wijzigt die naam mee.

## Bronproef

De spec schrijft het middel niet voor. Een bronproef kiest het.

**Vastgesteld op 26 december 2026**, in het werkproces van de app op `main`.

*Codex 0.180.0, het huidige middel.*

- Het protocol kent de stap `webSearch`, met zoekopdracht en geopend adres.
- Een echte beurt over Shell met zoeken aan gaf die stap niet. Het antwoord: "De
  zoekfunctie is technisch geblokkeerd."
- Alle dertien modellen van het abonnement hebben `tool_mode: code_mode_only`. Het
  model zoekt niet rechtstreeks. Het schrijft een programma dat zoekt en laat dat
  uitvoeren door een apart hulpprogramma, de code-mode-host.
- AIMM zet `code_mode_host` uit en het hulpprogramma zit niet in het image.
- Wat zo'n programma naast zoeken kan aanroepen, is niet beproefd.

*Claude Code 2.1.358, aanwezig in het image en nu ongebruikt.*

- Het programma heeft een optie `--tools` die bepaalt welk ingebouwd gereedschap het
  model krijgt, en een uitvoer in losse stappen (`stream-json`).
- Een hulpmodel leest de pagina en geeft door wat de specialist vroeg. Zij ziet de
  volledige tekst dus meestal niet.
- De voorwaarden van Anthropic zeggen niet duidelijk of een abonnement in een eigen app
  mag. Voor apps wijzen ze naar een API-sleutel.

*Proef op 27 december 2026*, met Claude Code 2.1.358 en claude-fable-5-2, op de host en
dus buiten AIMM. Vraag: het winstherstel van Shell in de eerste helft van 2026, met
`--tools "WebSearch,WebFetch"`, zonder MCP en zonder eigen instellingen.

| Punt | Uitkomst |
|---|---|
| Begrenzing | De sessie meldde alleen `WebFetch` en `WebSearch`. |
| Zichtbaarheid | Elke zoekopdracht en elk adres stond in het verloop, ook drie mislukte pagina's. |
| Vondst | Zij vond en opende zelf het halfjaarbericht bij de SEC, naast EIA en vakpers. Duur: ruim twee minuten. |
| Cijfers | De nagelezen cijfers over winst, segmenten, productie en winst per aandeel kloppen met het bericht. |
| Onderbouwing | Twee fouten, zie hieronder. |
| In AIMM, op het abonnement | Niet beproefd. |

- Het antwoord gaf de olieprijs "ongeveer een kwart" van het herstel. Dat is het aandeel
  van het segment Upstream, niet het effect van de olieprijs. Shell noemt zo'n aandeel niet.
- Het citeerde "mainly driven by higher refining margins" en liet "and higher trading and
  optimisation" weg. Daardoor leek raffinage de enige motor van de productmarges.

Goede bronnen maken een antwoord dus nog niet onderbouwd. De proefopdracht vroeg om bronnen
bij feiten, niet om een antwoord dat de belegger kan nalezen. Het
[doel](#doel-van-de-specialist) vraagt dat nu wel. Of dat genoeg is, toont de volgende proef.

*Een toets met een bekend antwoord.* Het halfjaarbericht van Shell van 30 juli 2026
staat bij de SEC als indiening 0001628280-26-050763. Het bevat onder *Integrated Gas* de zin:

> Total oil and gas production, compared with the first half 2025, decreased by 16%

Die daling geldt alleen dat segment (920 naar 769 duizend vaten per dag). Voor heel Shell
daalde de productie van 2.760 naar 2.603, dus 6%. Het bericht noemt ook hogere gerealiseerde prijzen, handel en marges als oorzaken. Een
specialist die zelfstandig goed zoekt, vindt dit bericht.

**Wat de volgende proef toont.** Eén echte beurt in AIMM met de vraag uit de aanleiding en
het nieuwe doel, op het abonnement. Naast Shells bericht gelegd blijkt of het antwoord
klopt, of het model alleen kon zoeken en lezen, en of elke pagina zichtbaar was. Schiet de
onderbouwing tekort, scherp dan eerst het doel aan.

Voor Codex vraagt dit het downloaden van `codex-code-mode-host` uit de officiële
uitgave. Dat gebeurt alleen met Erwins toestemming en in een wegwerpcontainer.

Kan geen middel het model tot zoeken en lezen beperken, dan kiest Erwin hoe het verder gaat.

## Acceptatietest eigenaar

Deze stap vraagt nieuwe brongegevens: de uitkomst hangt af van wat het web toont. Het
bewijs is een echte beurt, vastgelegd in het bouwverslag met vraag, antwoord en de
geopende pagina's.

1. Open Shell PLC, kies *Dialoog* en begin een gesprek met de Fundamentele belegger
   over 5 jaar.
2. Stel de vraag: "Hoe verklaren we het winstherstel. Is dat alleen de hogere
   olieprijs?" Verzend.
3. Het antwoord noemt naast hogere prijzen ook raffinagemarges en handel, en
   ik kan elke oorzaak terugvinden in de bron waarnaar het verwijst. Ik zie wat haar
   eigen lezing is en wat zij niet kon vinden.
4. Onder het antwoord staan de geopende pagina's, elk met een herkomst in woorden. Een
   pagina van `sec.gov` heet toezicht. Een klik opent de pagina.
5. Een getal van het web heeft geen streep. De winst per aandeel van 2,91 USD heeft die
   wel en opent haar kaart, zoals nu.

## Buiten deze stap

- Een oordeel van AIMM of een bewering op een pagina klopt.
- Een score of rangorde per bron.
- Bewaren van de inhoud van een pagina.
- Passages uit het tussentijdse bericht door AIMM zelf laten ophalen. Die route is
  onderzocht en staat in de geschiedenis van deze spec (commit `d7892ab`). Zij geeft de
  specialist geen zelfstandigheid.
- Verwachtingen van analisten; die blijven een aparte wens voor modus 1.
