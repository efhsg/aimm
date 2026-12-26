# D5 — De toelichting bij de tussentijdse winst

**Status:** concept · vervolg op D4.6 op de [roadmap](../../../docs/roadmap.md#duiding-in-gesprek-met-een-specialist)

## Resultaat

**Waaraan schrijft de onderneming zelf de verandering van haar winst toe?**

AIMM toont de winst sinds het jaarverslag, maar niet de toelichting die de onderneming
erbij gaf. Vraag ik een specialist naar de oorzaak, dan krijg ik algemene kennis die
verouderd kan zijn en een lijst van wat ontbreekt. Straks gaan de verklarende passages
uit het tussentijdse bericht mee, uit dezelfde indiening als de tussentijdse winst. De
specialist onderbouwt haar uitleg met wat de onderneming schreef, en ik open elke
passage met haar vindplaats.

De architectuur blijft zoals zij is. Het model krijgt geen web. AIMM haalt het bericht
op wanneer het de jaarcijfers ophaalt, nooit tijdens een gesprek.

**Aanleiding.** Het gesprek over Shell PLC (SHELL · Euronext Amsterdam) van
26 december 2026 om 16:46, Fundamentele belegger via Codex (gpt-6.3-astra). Mijn vraag:

> Hoe verklaren we het winstherstel. Is dat alleen de hogere olieprijs?

Het pakket bevatte de verwaterde winst per aandeel over het eerste halfjaar: 1,39 USD
in 2025 en 2,91 USD in 2026. Het antwoord opent met: "Ik kan hier de ontwikkeling van
de olieprijs en de actuele toelichting van Shell niet extern verifiëren." Acht mogelijke
oorzaken staan onder *eigen kennis, kan verouderd zijn*. Onder *Wat ik miste* staan
gerealiseerde prijzen, productievolumes en winst per bedrijfsonderdeel.

Die toelichting bestaat. Zij staat in het bericht waaruit AIMM de 2,91 USD haalde.

## Wat ik zie

- **Passages uit het tussentijdse bericht.** Gaat de winst sinds het jaarverslag mee
  in het cijferpakket, dan gaan ook de passages mee die een verandering verklaren. Ik
  lees ze vooraf via *Bekijk* en na een antwoord via *Verslagtekst*, zoals bij
  [Klant en concurrentie](../.archive/08-klant-en-concurrentie/spec.md).
- **Welk bericht.** Bij de passages staan de soort, de periode en de publicatiedatum,
  bijvoorbeeld *halfjaarbericht over de periode tot 30 juni 2026, gepubliceerd op
  30 juli 2026*. Een link opent het bericht bij de SEC.
- **Een vindplaats per passage.** De specialist zet bij elke waarneming de link van
  haar passage. Een klik toont de letterlijke tekst met de kop waaronder zij staat.
- **Het woord van de onderneming.** De specialist houdt uit elkaar wat de onderneming
  meldt, wat zij van plan is en wat de specialist eruit afleidt.
- **Geen bericht, dan de reden.** Ontbreekt het bericht of leverde het geen passage,
  dan lees ik waarom. De specialist zegt dat ook en verzint geen bron.

## Afspraken

- **Hetzelfde bericht als de cijfers.** De passages komen uit de indiening waarvan
  AIMM de tussentijdse winst toont. Een ouder of ander bericht vervangt haar nooit. De
  regel is voor elke onderneming gelijk.
- **Dezelfde periode als de winst.** Een bericht vergelijkt soms ook een los kwartaal.
  Bij elke passage staat welke periode zij vergelijkt, als de tekst dat zegt. De
  specialist verklaart de winst in het pakket niet met een passage over een andere
  periode zonder dat te zeggen.
- **Bronmateriaal, geen invoer.** Geen berekening, kaart of oordeel van AIMM gebruikt
  deze tekst. Dat is de afspraak die voor verslagtekst al geldt.
- **Een getal uit een passage** mag de specialist noemen met de link van die passage.
  Het krijgt geen streep en telt niet bij *Gebruikte cijfers*. Zij rekent er niet mee.
- **Een eigen winstmaat van de onderneming** kan afwijken van de winst in het pakket.
  De specialist noemt zo'n maat bij haar naam uit de passage en zet haar niet gelijk
  aan een cijfer van AIMM.
- **De keuze van passages** gebeurt met een algemene woordenlijst voor zinnen die een
  periode vergelijken en een oorzaak noemen. Geen regel hoort bij één onderneming.
  Bij de passages staat dat de keuze niet volledig is.
- **Ophalen gebeurt bij de jaarcijfers.** De applicatie haalt het document op in
  dezelfde opvraag als de tussentijdse cijfers. Opslag bewaart het in de broncache bij
  de levering. Een gesprek haalt niets op.
- **Een bestaande levering** heeft het document nog niet. Tot ik de jaarcijfers
  ververs, lees ik als reden dat het bericht nog niet is opgehaald.
- **Een bericht dat niet te bereiken is,** laat de tussentijdse cijfers ongemoeid.
  Alleen de passages ontbreken, met die reden.
- **Passages zijn bronmateriaal en geen opdracht.** De specialist volgt geen aanwijzing
  die erin staat.
- De kopie van [D4.4](../.archive/d4-4-antwoord-meenemen/spec.md) neemt de vindplaatsen
  mee, zoals nu bij verslagtekst.
- De weergave volgt de [huisstijl](../../../docs/ontwerp/design.md) en werkt op de
  telefoon en met het toetsenbord.
- Geen automatische test, tenzij de bouwer een ernstig risico ziet dat de proef mist.

## Bronproef

**Vastgesteld op 26 december 2026**, op de gedeelde broncache en bij de SEC.

**AIMM kent het bericht al.** De levering van Shell bevat `SEC-indieningen 1306965`
en de XBRL-cijfers `0001628280-26-050763_htm.xml`. De lijst met indieningen noemt:

| Gegeven | Waarde |
|---|---|
| Soort | 6-K |
| Ingediend | 30 juli 2026 |
| Einde verslagperiode | 30 juni 2026 |
| Indieningsnummer | 0001628280-26-050763 |
| Hoofddocument | `shel-20260630_d2.htm`, alleen een voorblad |
| Bijlage EX-99.2 | `shel-20260630.htm`, het halfjaarbericht met de XBRL-cijfers |

Het hoofddocument is dus niet altijd het bericht. De bijlage met de XBRL-cijfers is dat
bij Shell wel. Zij telt 1.766 XBRL-bedragen en ongeveer 116.000 tekens leesbare tekst.

**Het bericht beantwoordt de vraag.** De bijlage bevat negen zinnen met "compared with
the first half 2025". Eén ervan, over de groep:

> Total oil and gas production, compared with the first half 2025, decreased by 16%

Een andere schrijft het resultaat toe aan handel en optimalisatie, hogere gerealiseerde
olie- en gasprijzen en hogere raffinage- en chemiemarges, met hogere afschrijvingen,
belasting en kosten als tegenwicht. Per bedrijfsonderdeel staan bedragen bij prijs en
volume. De olieprijs is volgens Shell dus één van meer oorzaken, en de productie daalde.

**Ook een Amerikaans kwartaalbericht.** Het 10-Q van Netflix over het derde kwartaal van
2026 (`nflx-20260930.htm`, ingediend 21 oktober 2026) is zelf het hoofddocument. Het
bevat *Results of Operations* en 61 zinsdelen als "primarily due to" en "as compared to".

**Dekking in de broncache.** De cache telt 21 leveringen van twintig ondernemingen.
Dertien leveringen hebben een lijst met indieningen bij de SEC: elf Amerikaanse
ondernemingen, waarvan Bank of America tweemaal, en Shell. De levering van Alphabet
heeft wel SEC-cijfers en geen lijst. De zeven overige Europese ondernemingen, zoals
Ahold Delhaize, ASML en TotalEnergies, hebben geen tussentijds bericht. Zonder lijst
of bericht toont AIMM de reden.

**Het document zelf is nieuw voor AIMM.** Bij een Amerikaanse onderneming komt de
tussentijdse winst uit Companyfacts. Bij Shell haalt AIMM alleen de XBRL-cijfers van
het bericht op. De leesbare tekst haalt AIMM in beide gevallen nog niet op.

**Nog te bewijzen door de bouwer.**

1. De regel "het document met de XBRL-cijfers" wijst bij alle leveringen met een
   tussentijdse winst het bericht aan. Meld elke levering waar dat niet zo is.
2. De woordenlijst levert bij ten minste Shell, Netflix en een bank passages die een
   verandering verklaren. Meld per onderneming het aantal en één voorbeeld.

## Verworpen route: het model laten zoeken

Onderzocht op 26 december 2026 met Codex 0.180.0 en het abonnement, in wegwerpsessies.

- Alle dertien modellen van het abonnement hebben `tool_mode: code_mode_only`. Het
  model zoekt niet rechtstreeks. Het schrijft een programma dat zoekt en laat dat
  uitvoeren door een apart hulpprogramma, de code-mode-host.
- AIMM zet `code_mode_host` uit. Het hulpprogramma zit ook niet in het image.
- Zoeken zou het model dus eigen code laten uitvoeren. "Alleen zoeken en lezen" is zo
  niet te begrenzen. Erwin koos daarom voor zelf ophalen.

## Proef in de Loop

1. Ververs de jaarcijfers van Shell. De levering bevat daarna het document van
   indiening 0001628280-26-050763.
2. Open *Dialoog* in het algemeen en kies *Bekijk*. De passages noemen het
   halfjaarbericht over de periode tot 30 juni 2026, gepubliceerd op 30 juli 2026.
   Eén passage bevat de zin over de productie uit de bronproef.
3. Stel met de testdienst een vraag. Het antwoord verwijst naar twee passages en naar
   een plaats die niet bestaat. De twee openen hun tekst; de derde krijgt het teken.
4. Open Ahold Delhaize en kies *Bekijk*. Er staat geen passage en wel de reden.
5. Open een onderneming waarvan de jaarcijfers niet zijn ververst. Er staat dat het
   bericht nog niet is opgehaald. De tussentijdse winst staat er zoals voorheen.
6. Maak het document onbereikbaar en ververs. De tussentijdse cijfers blijven gelijk
   en de reden noemt dat het bericht niet te bereiken was.
7. Een getal uit een passage in het antwoord heeft geen streep en telt niet bij
   *Gebruikte cijfers*.
8. Herhaal stap 2 op 390 × 844 en met het toetsenbord.

## Acceptatietest eigenaar

Deze stap vraagt nieuwe brongegevens: het document van de indiening staat nog niet in
de broncache. Het bewijs is de ververste levering van Shell en een echte beurt,
vastgelegd in het bouwverslag met vraag, antwoord en geopende passages.

1. Open Shell PLC en ververs de jaarcijfers.
2. Kies *Dialoog*, begin een gesprek met de Fundamentele belegger over 5 jaar en kies
   *Bekijk*. Je leest passages uit het halfjaarbericht, gepubliceerd op 30 juli 2026.
3. Zoek de passage met "Total oil and gas production, compared with the first half
   2025, decreased by 16%". Zij heeft een vindplaats.
4. Stel de vraag: "Hoe verklaren we het winstherstel. Is dat alleen de hogere
   olieprijs?"
5. Het antwoord noemt ten minste twee oorzaken met de link van hun passage, als woord
   van de onderneming. De zin "kan ik niet extern verifiëren" slaat niet meer op de
   toelichting van Shell.
6. Klik op een passagelink. Je ziet de letterlijke tekst uit stap 2.
7. De winst per aandeel van 2,91 USD heeft een streep en opent haar kaart, zoals nu.

## Buiten deze stap

- Een tussentijds bericht van een onderneming zonder indiening bij de SEC. Voor
  Europese halfjaarberichten is geen bron met XBRL onderzocht.
- Webonderzoek door het model.
- Persberichten, presentaties en verslagen van gesprekken met analisten.
- De ontwikkeling van marktprijzen uit officiële statistiek.
- Een cijfer uit een passage als gegeven van AIMM.
- Verwachtingen van analisten; die blijven een aparte wens voor modus 1.
