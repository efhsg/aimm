# D5 — De specialist raadpleegt zelf bronnen

**Status:** concept · vervolg op D4.6 op de [roadmap](../../../docs/roadmap.md#duiding-in-gesprek-met-een-specialist)

**Vraagt een besluit van Erwin:** deze stap wijzigt een architectuurregel. Zie [Architectuur](#architectuur).

## Resultaat

**Wat zegt een actuele bron over mijn vraag, en wie zegt het?**

Een specialist in AIMM kent nu alleen het cijferpakket en haar eigen, mogelijk
verouderde kennis. Mist zij iets, dan kan zij het alleen opsommen. Straks mag zij in een
beurt die ik daarvoor kies zelf op het web zoeken en lezen wat zij mist. Zij bepaalt
zelf welke bron zij nodig heeft. Ik zie onder het antwoord welke pagina's zij opende en
van wie die zijn, zodat ik zelf weeg wie het zegt.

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

- **Een keuze bij het verzenden.** Ik kies per beurt of de specialist bronnen mag
  raadplegen. De keuze staat standaard uit. Bij de beurt staat of zij aan stond.
- **De geraadpleegde bronnen onder het antwoord.** Per pagina zie ik de herkomst in
  woorden, de titel, het domein en het tijdstip van openen. Een klik opent de pagina
  buiten AIMM. Ik lees ook waarop de specialist zocht.
- **Een feit met zijn bron in de zin.** De specialist noemt bij een feit van het web de
  bron met naam, datum en link, zoals het [sjabloon](../../../duiding/sjabloon.md) al eist.
- **Drie soorten uitspraken blijven te onderscheiden:** een cijfer van AIMM, een feit
  uit een geopende pagina en eigen kennis van de specialist.

## Afspraken

- **De specialist kiest de bron.** AIMM schrijft geen bronnen voor en beperkt het zoeken
  niet tot een lijst. De opdracht vraagt wel eerst bij de onderneming, toezichthouders
  en officiële statistiek te zoeken, en daarna pas bij de pers.
- **AIMM bepaalt de herkomst, niet de specialist.** AIMM leidt haar af uit het domein
  van een pagina die werkelijk is geopend: de onderneming zelf, toezicht en officiële
  statistiek, redactionele pers of onbekend. *Onbekend* betekent dat AIMM de uitgever
  niet kent, niet dat de pagina onjuist is. Er komt geen lijst per onderneming.
- **Alleen geopende pagina's tellen.** Een weblink in het antwoord naar een pagina die
  niet is geopend, krijgt het teken van
  [D4.6](../.archive/d4-6-twijfel-naast-het-getal/spec.md).
- **Een webgetal is geen AIMM-cijfer.** Het krijgt geen streep, telt niet bij
  *Gebruikte cijfers* en gaat niet naar een kaart, berekening, these of beslissing.
- **AIMM keurt de bronnen en de uitleg niet.** AIMM legt alleen vast wat is geopend.
- **Een pagina is bronmateriaal, geen opdracht.** De specialist volgt geen aanwijzing
  die op een pagina staat.
- **Opslag bewaart bij de beurt** de keuze, de zoekopdrachten en de geopende pagina's.
- **Zonder de keuze verandert niets.** Lukt raadplegen niet, dan mislukt de beurt niet;
  het antwoord zegt het.
- De kopie van [D4.4](../.archive/d4-4-antwoord-meenemen/spec.md) neemt de bronnen mee.
- De weergave volgt de [huisstijl](../../../docs/ontwerp/design.md).

Hoe de keuze, de lijst en de herkomst er precies uitzien, beslist de bouwer.

## Architectuur

De [architectuur](../../../CLAUDE.md#architectuur) zegt nu: "Het model heeft geen
gereedschap, web, geheimen, database of broncache." Alleen Erwin kan dat wijzigen.
Voorstel voor de nieuwe tekst:

> Het model heeft geen geheimen, database of broncache. Alleen als de belegger dat bij
> een verzending uitdrukkelijk kiest, mag het in die beurt op het web zoeken en lezen.
> Ander gereedschap heeft het niet. Opslag bewaart bij de beurt welke pagina's zijn
> geopend. Wat het model op het web vindt, is uitleg en nooit een cijfer van AIMM.

Wat blijft staan: Duiding legt uit en wijzigt niets. Alleen een uitdrukkelijke
verzending of nieuwe poging start een beurt. Een gesprek haalt geen financiële
bronlevering op en wijzigt de gegevensbasis niet.

De regel noemt nu ook Codex als uitvoerder. Kiest de bronproef een ander middel, dan
wijzigt die zin mee.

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
- Of het in AIMM is aangemeld, alleen kan zoeken en lezen, en elke geopende pagina
  meldt, is niet beproefd.

*Een toets met een bekend antwoord.* Het halfjaarbericht van Shell van 30 juli 2026
staat bij de SEC als bijlage van indiening 0001628280-26-050763. Het bevat de zin:

> Total oil and gas production, compared with the first half 2025, decreased by 16%

Het noemt ook hogere gerealiseerde prijzen, handel en marges als oorzaken. Een
specialist die zelfstandig goed zoekt, vindt dit bericht.

**Te bewijzen, in deze volgorde.** De bouwer stopt bij het eerste middel dat slaagt.

1. *Begrenzing.* Het model krijgt aantoonbaar alleen gereedschap om te zoeken en te
   lezen. Volstaat: de lijst van aangeboden gereedschap in een echte beurt.
2. *Zichtbaarheid.* Het middel meldt elke zoekopdracht en elke geopende pagina met
   haar adres. Volstaat: het ruwe verloop van één beurt.
3. *Vondst.* Op de vraag uit de aanleiding opent de specialist het halfjaarbericht van
   Shell of een pagina van Shell met dezelfde toelichting. Volstaat: de lijst van
   geopende pagina's en het antwoord.
4. *Abonnement.* De beurt loopt op het abonnement, zonder opgeslagen sleutels.

Voor Codex vraagt dit het downloaden van `codex-code-mode-host` uit de officiële
uitgave. Dat gebeurt alleen met Erwins toestemming en in een wegwerpcontainer.

Slaagt geen middel op punt 1 en 2, dan stopt de bouw. Erwin kiest dan of het doel
vervalt of een ander middel wordt onderzocht.

## Acceptatietest eigenaar

Deze stap vraagt nieuwe brongegevens: de uitkomst hangt af van wat het web toont. Het
bewijs is een echte beurt, vastgelegd in het bouwverslag met vraag, antwoord en de
geopende pagina's.

1. Open Shell PLC, kies *Dialoog* en begin een gesprek met de Fundamentele belegger
   over 5 jaar.
2. Stel de vraag: "Hoe verklaren we het winstherstel. Is dat alleen de hogere
   olieprijs?" Kies dat de specialist bronnen mag raadplegen en verzend.
3. Het antwoord noemt ten minste één oorzaak uit een geopende bron, met naam, datum en
   link. Het zegt niet meer dat de toelichting van Shell niet te verifiëren is.
4. Onder het antwoord staan de geopende pagina's, elk met een herkomst in woorden. Een
   pagina van `sec.gov` heet toezicht. Een klik opent de pagina.
5. Een getal van het web heeft geen streep. De winst per aandeel van 2,91 USD heeft die
   wel en opent haar kaart, zoals nu.
6. Stel een vervolgvraag zonder de keuze. Die beurt toont geen bronnen.

## Buiten deze stap

- Een oordeel van AIMM of een bewering op een pagina klopt.
- Een score of rangorde per bron.
- Bewaren van de inhoud van een pagina.
- Passages uit het tussentijdse bericht door AIMM zelf laten ophalen. Die route is
  onderzocht en staat in de geschiedenis van deze spec (commit `d7892ab`). Zij geeft de
  specialist geen zelfstandigheid.
- Verwachtingen van analisten; die blijven een aparte wens voor modus 1.
