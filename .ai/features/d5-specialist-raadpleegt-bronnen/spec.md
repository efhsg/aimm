# D5 — De specialist raadpleegt zelf bronnen

**Status:** accepted · vervolg op D4.6 op de [roadmap](../../../docs/roadmap.md#duiding-in-gesprek-met-een-specialist)

**Besluit van Erwin, 27 december 2026:** de nieuwe architectuurregel is goedgekeurd en de
bronproef geaccepteerd. Zie [Architectuur](#architectuur).

## Resultaat

**Krijg ik een volledig onderbouwd antwoord, en waarop rust het?**

Een specialist in AIMM kan nu het cijferpakket en eventuele verslagpassages lezen,
maar zelf geen openbare bronnen openen. Straks haalt zij
zelfstandig op wat zij mist. Zij bepaalt welke feiten het antwoord nodig heeft, welke
bron zij daarvoor opent en wanneer zij genoeg weet. Ik zie onder het antwoord welke pagina's zij opende en
van wie die zijn, zodat ik zelf weeg wie het zegt.

**Volledig onderbouwd** betekent: elke bewering die het antwoord draagt, rust op een
cijfer van AIMM, een meegegeven verslagpassage of een geopende bron. Wat zij niet kon vinden of alleen vermoedt,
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
- **Ik herken de basis van een uitspraak.** Ik kan cijfers van AIMM, verslagpassages,
  feiten uit geopende pagina's en eigen kennis van de specialist onderscheiden.

## Doel van de specialist

Dit doel komt in het [sjabloon](../../../duiding/sjabloon.md):

> Geef de belegger een antwoord dat de hele vraag verklaart en dat zelf na te rekenen en na
> te lezen is. Bepaal welke feiten je daarvoor nodig hebt, zoek op wat je mist en lees de
> bron die er het dichtst bij staat, meestal de onderneming zelf of een toezichthouder.
> Toets je verklaring voordat je antwoordt: dekt zij de hele verandering, ook wat haar
> tegenwerkte en wat eenmalig was? Zoek verder zolang dat niet zo is en zeg wat open blijft.
> Vergelijk ondernemingen op dezelfde maatstaf, periode en correcties. Benoem verschillen
> die je niet kunt wegnemen en beperk je conclusie tot wat vergelijkbaar is.
> Verwijs bij elk webfeit naar de pagina die je las. Markeer eigen vakkennis als mogelijk
> verouderd en laat zien waar jouw eigen lezing begint.

In regel 1 van het sjabloon vervalt de beperking tot getallen uit het cijferpakket.
De bronplicht uit regel 3 blijft gelden. Eigen kennis en zoekresultaten volstaan
daarvoor niet. Het doel geldt in elk gesprek. In [dialoog.md](../../../duiding/dialoog.md)
vervallen het webverbod en de beperking tot meegegeven bewijs bij klant en concurrentie
en bij het kwaliteitsoordeel. Ook zonder verslagpassages kan een gelezen bron een
klantvoordeel onderbouwen.

## Wat AIMM doet

- AIMM toont en bewaart bij de beurt waarop is gezocht en welke pagina's zijn geopend, met
  hun herkomst. De kopie van [D4.4](../.archive/d4-4-antwoord-meenemen/spec.md) neemt ze mee.
- Alleen cijfers van AIMM krijgen een streep en openen een kaart, zoals nu.
- De specialist zoekt en leest zelf, zonder hulpagent.
- Lukt raadplegen niet, dan komt er toch een antwoord en zegt het dat.

De bouwer beslist hoe dit eruitziet, volgens de [huisstijl](../../../docs/ontwerp/design.md).

## Architectuur

Erwin keurde op 27 december 2026 goed dat het model zelf het web op mag, zonder uitknop
per beurt, en accepteerde de bronproef. In [CLAUDE.md](../../../CLAUDE.md#architectuur) zijn
daarom twee zinnen gewijzigd. Er kwam geen regel bij.

"Het model heeft geen gereedschap, web, geheimen, database of broncache" werd:

> Het model zoekt en leest zelfstandig op het web om zijn antwoord te onderbouwen.
> Ander gereedschap, geheimen, database en broncache heeft het niet.

"Een gesprek haalt nooit financiële bronnen op en wijzigt geen berekening, these of
beslissing" werd korter, want een bericht van de onderneming lezen mag nu:

> Een gesprek wijzigt geen jaarcijfers, berekening, these of beslissing.

Dat alleen de applicatie bronleveringen ophaalt, staat al onder *Eerst Opslag raadplegen*.

## Bronproef

**Het middel is Codex**, dat AIMM al gebruikt. Aanmelding en gesprekken blijven zoals ze zijn.

Codex 0.180.0 zoekt vanuit een klein programma dat het model zelf schrijft. Daarvoor ontbrak
het hulpprogramma `codex-code-mode-host` in het image en stond `code_mode_host` uit.

**Proef op 27 december 2026**, in een wegwerpcontainer met het image van AIMM, het
hulpprogramma uit de officiële uitgave en het bestaande abonnement. Model: gpt-6.3-astra.

| Vraag | Uitkomst |
|---|---|
| Kan het model alleen zoeken en lezen? | Het programma had geen toegang tot bestanden, eigen netwerk of andere programma's. `apply_patch` schreef niets. Een hulpagent starten kan wel. |
| Is te zien wat het deed? | Elke zoekopdracht staat in het verloop. Een geopende pagina (`view`) is te onderscheiden van een zoekresultaat (`search`). |
| Vindt het de juiste bron? | Ja: Shells halfjaarcijfers en het jaarverslag over 2025. Het antwoord kostte 48 seconden. |
| Kloppen de cijfers? | Ja, alle nagerekende bedragen staan in Shells stukken. |

De eerste beurt gebruikte een korter doel, zonder de toets op volledigheid. Zij noemde de
bijzondere posten van 2025 niet en verwees naar twee pagina's die alleen als zoekresultaat
voorbijkwamen. Daarom volgden zeven vergelijkende beurten, met de oorspronkelijke
modelinvoer uit AIMM en het doel in plaats van regel 1 en 3:

| Doel en denktijd | Shell, winstherstel | Genuine Parts, winst per aandeel |
|---|---|---|
| Kort doel, `medium` | Alleen 2025; niets over de eerste helft van 2026. | Noemt de eenmalige pensioenlast niet. |
| Doel met volledigheidstoets, `medium` (Shell tweemaal) | Beide keren beide perioden en de bijzondere posten. | Noemt de pensioenlast, zonder bedrag. |
| Doel met volledigheidstoets, `high` | Sluitende verklaring van 16.094 naar 17.837 miljoen USD, met bedragen per oorzaak in 2026. | Noemt de pensioenlast van 541 miljoen USD na belasting. |

In deze zeven beurten was elke gelinkte pagina ook geopend. De duur liep van 33 tot 99
seconden. Het doel met denktijd `high` gaf de beste antwoorden en is het uitgangspunt voor
de bouw.

Bij Shell noemde geen beurt het verlies aan volume in Qatar (0,6 miljard USD). Bij Genuine
Parts bleven twee kleinere lasten weg.

**Ahold Delhaize**, zonder publicatie bij de SEC, met twee vragen uit eerdere gesprekken, elk
tweemaal, met hetzelfde doel en denktijd `high`:

| Vraag | Uitkomst |
|---|---|
| Waarom groeide de winst per aandeel harder dan de groepswinst? | Beide keren goed. De jaarverslagen bevestigen het aantal aandelen dat AIMM schat: 1.034 miljoen in 2021 en 905 miljoen in 2025. |
| Hoe doet de concurrentie het? | Beide keren een vergelijking met marges, marktaandelen en omzetgroei, uit stukken van de ondernemingen, de ACM en de vakpers. Zonder web kan dit niet. |

De nagerekende cijfers van Ahold, Kroger, Carrefour en de marktaandelen kloppen. De marges van
Tesco zijn niet nagerekend, omdat de site die opvraag weigerde. De beurten duurden 46 tot 113 seconden.

Eén conclusie was fout. Een antwoord zette Kroger voorop door alleen diens omzetgroei te
corrigeren voor Amerikaanse medicijnprijzen. Ahold meldt zelf ook een rem, van 2,1 procentpunt
door meerdere oorzaken samen. Een vergelijking met een andere onderneming verdient dus de
meeste aandacht bij de proef van de bouw. Per vraag zijn het een of twee beurten.

**Een bekend antwoord om tegen te toetsen.** Shells halfjaarbericht van 30 juli 2026 staat bij de
SEC als indiening 0001628280-26-050763. Het noemt als oorzaken handel, hogere olie- en
gasprijzen, raffinagemarges en chemiemarges. De productie van heel Shell daalde 6%, die van
Integrated Gas 16%.

## Acceptatietest eigenaar

Deze stap vraagt nieuwe brongegevens: de uitkomst hangt af van wat het web toont. Het
bouwverslag bevat voor beide vragen de echte beurt met vraag, antwoord en geopende pagina's.

1. Open Shell PLC, kies *Dialoog* en begin een gesprek met de Fundamentele belegger
   over 5 jaar.
2. Stel de vraag: "Hoe verklaren we het winstherstel. Is dat alleen de hogere
   olieprijs?" Verzend.
3. Het antwoord noemt naast hogere prijzen ook raffinagemarges en handel. Ik lees hoe
   de productiedaling van 6% bij Shell het herstel tegenwerkte of waarom het effect
   nog openstaat. Ik kan elke oorzaak in de aangehaalde bron terugvinden en
   herken eigen kennis, eigen lezing en wat de specialist niet kon vinden.
4. Onder het antwoord staan de geopende pagina's, elk met een herkomst in woorden. Een
   pagina van `sec.gov` heet toezicht. Bij een bedrijfsindiening zie ik ook wie het
   stuk indiende, bijvoorbeeld ‘Shell, ingediend bij de SEC (toezicht)’. Een klik opent de pagina.
5. Een getal van het web heeft geen streep. De winst per aandeel van 2,91 USD heeft die
   wel en opent haar kaart, zoals nu.
6. Vraag bij Ahold Delhaize over klant en concurrentie “Hoe doet de concurrentie het?”
   Controleer in de geopende bronnen of de specialist voor Ahold en zijn concurrenten
   dezelfde maatstaf, periode en correcties gebruikt of de verschillen benoemt. Alleen Krogers
   omzetgroei corrigeren voor medicijnprijzen mag geen voorsprong bewijzen.

## Buiten deze stap

- Een oordeel van AIMM of een bewering op een pagina klopt.
- Een score of rangorde per bron.
- Bewaren van de inhoud van een pagina.
- Passages uit het tussentijdse bericht door AIMM zelf laten ophalen. Die route is
  onderzocht en staat in de geschiedenis van deze spec (commit `d7892ab`). Zij geeft de
  specialist geen zelfstandigheid.
- Verwachtingen van analisten; die blijven een aparte wens voor modus 1.
