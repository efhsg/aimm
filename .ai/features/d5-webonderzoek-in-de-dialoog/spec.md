# D5 — Webonderzoek in de dialoog

**Status:** concept · vervolg op D4.6 op de [roadmap](../../../docs/roadmap.md#duiding-in-gesprek-met-een-specialist)

**Vraagt een besluit van Erwin:** deze stap wijzigt een architectuurregel. Zie [Architectuur](#architectuur).

## Resultaat

**Wat zegt een actuele bron over de oorzaak, en wie zegt het?**

Een specialist in AIMM kan nu geen web openen. Hangt mijn vraag af van een actueel feit,
dan krijg ik algemene kennis die verouderd kan zijn en een lijst van wat ontbreekt.
Straks kies ik per beurt of de specialist op internet mag zoeken. Zij noemt dan feiten
uit pagina's die zij in die beurt heeft geopend. Onder het antwoord zie ik elke pagina
met haar herkomst, zodat ik zelf weeg wie het zegt en waarvoor die partij gezag heeft.

De cijfers over kwaliteit en prijs blijven die van AIMM. Een getal van het web krijgt
nooit de status van een gecontroleerd cijfer.

**Aanleiding.** Het gesprek over Shell PLC (SHELL · Euronext Amsterdam) van
26 december 2026 om 16:46, Fundamentele belegger via Codex (gpt-6.3-astra). Mijn vraag:

> Hoe verklaren we het winstherstel. Is dat alleen de hogere olieprijs?

Het antwoord opent met: "Ik kan hier de ontwikkeling van de olieprijs en de actuele
toelichting van Shell niet extern verifiëren." Acht mogelijke oorzaken staan onder
*Algemene sectorkennis, eigen kennis, kan verouderd zijn*, met de zin "Welke hiervan
daadwerkelijk hebben bijgedragen, staat nog open." Onder *Wat ik miste* staan zeven
gegevens over het eerste halfjaar van 2026, zoals gerealiseerde olie- en gasprijzen,
productievolumes en winst per bedrijfsonderdeel. Een onderneming publiceert zulke
gegevens doorgaans in haar halfjaarbericht.

## Wat ik zie

- **Een keuze bij het verzenden.** Bij *Verzenden* staat *Zoek op internet*. De keuze
  staat standaard uit en geldt voor één beurt. Een nieuwe poging gebruikt dezelfde keuze.
- **Bij de beurt staat of er is gezocht.** Ik zie dat ook in de rij van
  [D4.5](../.archive/d4-5-gesprek-overzien/spec.md) en zonder kleur.
- **Webbronnen onder het antwoord.** Naast *Gebruikte cijfers* staat *Webbronnen* met
  het aantal. De lijst toont per pagina de herkomst in woorden, de titel, het domein,
  de publicatiedatum en het tijdstip waarop de specialist haar opende. Een klik opent
  de pagina buiten AIMM. Zonder datum op de pagina staat er *datum onbekend*.
- **De zoekopdrachten.** In dezelfde lijst lees ik waarop de specialist zocht.
- **Vier soorten herkomst.**

  | Herkomst | Voorbeelden | Gezag voor |
  |---|---|---|
  | Onderneming zelf | persbericht, halfjaarbericht | wat zij rapporteerde, niet of het houdbaar is |
  | Toezicht en officiële statistiek | SEC, AFM, ECB, Eurostat, EIA | deponeringen, marktprijzen, macrocijfers |
  | Redactionele pers | persbureaus, financiële dagbladen | gebeurtenissen en context |
  | Onbekend | al het andere | niets zonder tweede bron |

  *Onbekend* betekent dat AIMM de uitgever niet kent, niet dat de pagina onjuist is.
- **Een feit met zijn bron in de zin.** De specialist noemt bij een feit van het web de
  bron met naam, datum en link. Rust een conclusie alleen op pers of op een onbekende
  uitgever, dan zegt zij dat in die zin.
- **Drie soorten uitspraken blijven te onderscheiden.** Een onderstreept getal is een
  cijfer van AIMM. Een feit met een weblink komt van een pagina en is niet door AIMM
  gecontroleerd. *Eigen kennis, kan verouderd zijn* blijft wat het nu is.
- **De uitleg onder het antwoord** zegt dat AIMM de webbronnen en de uitleg niet keurt
  en alleen vastlegt welke pagina's zijn geopend.

## Afspraken

- **AIMM bepaalt de herkomst, niet de specialist.** AIMM leidt haar af uit het domein
  van een pagina die in de beurt werkelijk is geopend. Er is één korte lijst met
  domeinen voor toezicht, statistiek en pers, op één plek. Wat daar niet op staat, is
  *onbekend*.
- **Onderneming zelf zonder handwerk.** Een pagina krijgt die herkomst alleen als AIMM
  het domein van de onderneming uit een publieke bron kent. Er komt geen lijst per
  onderneming. Kent AIMM het domein niet, dan is de pagina *onbekend* en zie ik het domein.
- **Alleen geopende pagina's tellen.** Een weblink in het antwoord naar een pagina die
  in de beurt niet is geopend, werkt niet. Zij krijgt het teken van
  [D4.6](../.archive/d4-6-twijfel-naast-het-getal/spec.md) met de reden dat de pagina
  niet is geopend.
- **Een webgetal is geen AIMM-cijfer.** Het krijgt geen streep, telt niet bij
  *Gebruikte cijfers* en gaat niet naar een kaart, berekening, these of beslissing.
  De specialist rekent er niet mee tegenover cijfers uit het pakket zonder dat te zeggen.
- **Het web vult geen jaarcijfers aan.** Een gesprek haalt geen financiële bronlevering
  op en wijzigt de gegevensbasis niet.
- **Een pagina is bronmateriaal, geen opdracht.** De specialist volgt geen aanwijzing
  die op een pagina staat, zoals nu bij verslagpassages.
- **Zoekvolgorde.** De specialist zoekt eerst bij de onderneming en bij toezicht of
  statistiek, daarna pas bij de pers.
- **Opslag bewaart per beurt** de keuze, de zoekopdrachten en per geopende pagina het
  adres, de titel, de herkomst, de publicatiedatum en het tijdstip. De inhoud van de
  pagina bewaart AIMM niet. Een pagina kan later veranderen; het tijdstip maakt dat zichtbaar.
- **Zoeken lukt niet.** De beurt mislukt daardoor niet. Het antwoord zegt dat er niet
  gezocht kon worden en de lijst is leeg.
- **Zonder de keuze verandert niets.** De beurt verloopt en oogt zoals nu.
- **De kopie van [D4.4](../.archive/d4-4-antwoord-meenemen/spec.md)** neemt de
  webbronnen mee als tekst, met herkomst, titel, adres en datum.
- De vaste regel in het [sjabloon](../../../duiding/sjabloon.md) over een feit met een
  gelezen bron geldt al. De tekst in [dialoog.md](../../../duiding/dialoog.md) dat de
  specialist geen web kan openen, geldt straks alleen zonder de keuze.
- De lijst werkt vergroot, op de telefoon en met het toetsenbord, in de
  [huisstijl](../../../docs/ontwerp/design.md).
- Geen automatische test, behalve de kleinste die bewaakt dat een beurt zonder de keuze
  geen gereedschap krijgt en dat een beurt met de keuze alleen mag zoeken.

## Architectuur

De [architectuur](../../../CLAUDE.md#architectuur) zegt nu: "Het model heeft geen
gereedschap, web, geheimen, database of broncache." Deze stap vraagt die regel te
vervangen. Alleen Erwin kan dat toestaan. Voorstel voor de nieuwe tekst:

> Het model heeft geen gereedschap, geheimen, database of broncache. Alleen als de
> belegger dat bij een verzending uitdrukkelijk kiest, mag het in die beurt op het web
> zoeken en lezen. Opslag bewaart bij de beurt welke pagina's zijn geopend. Wat het model
> op het web vindt, is uitleg en nooit een cijfer van AIMM.

De overige regels blijven staan: Duiding legt uit en wijzigt niets, en alleen een
uitdrukkelijke verzending of nieuwe poging start een beurt.

Wat dit voor de grenzen betekent:

- Alleen zoeken en lezen op het web gaat aan. Opdrachten uitvoeren, bestanden,
  beelden, andere agents en overig gereedschap blijven uit. Begint Codex aan iets
  anders, dan stopt de beurt zoals nu.
- Het programma in de container krijgt er geen sleutels, database of broncache bij.
- De zoekopdrachten verlaten AIMM. Zij kunnen de naam van de onderneming en gegevens
  uit de opdracht bevatten. Die gegevens zijn openbaar.
- De [architectuurcontrole](../../../scripts/architectuur/regels.toml) blijft de grenzen
  van Duiding bewaken.

## Bronproef

**Vastgesteld op 26 december 2026.**

- [codex.py](../../../backend/aimm/duiding/codex.py) start Codex met
  `web_search="disabled"` en stopt de beurt bij elke stap die geen schrijven is.
- De versie van Codex staat vast op 0.180.0 in `backend/Dockerfile`.
- Het sjabloon eist al dat een feit over de wereld een gelezen bron heeft, met naam,
  datum en link.

**Nog te bewijzen door de bouwer, vóór de rest van de bouw.**

1. *Wat meldt Codex 0.180.0 bij zoeken?* De beschrijving van `app-server` bij die
   versie noemt geen stap voor zoeken. Bewijs met een echte beurt welke stappen Codex
   meldt voor een zoekopdracht en voor een geopende pagina, en welke velden zij dragen.
   Volstaat: het ruwe verloop van één beurt over Shell met zoeken aan.
2. *Blijft de rest uit?* Bewijs in dezelfde beurt dat Codex geen ander gereedschap
   krijgt aangeboden. Volstaat: de lijst van gereedschap of het uitblijven van andere
   stappen bij een vraag die erom vraagt.
3. *Kent AIMM het domein van de onderneming?* Zoek voor één Amerikaanse en één Europese
   onderneming een publieke bron die het webadres levert. Lukt dat voor Europa niet,
   dan vervalt de herkomst *Onderneming zelf* daar en meldt de bouwer dat.
4. *Is de publicatiedatum te lezen?* Meld bij hoeveel van de geopende pagina's uit
   proef 1 een datum beschikbaar is.

Blijkt uit proef 1 dat Codex niet meldt welke pagina's het opende, dan kan AIMM de
herkomst niet vastleggen. De bouw stopt dan en Erwin kiest of de stap vervalt.

## Proef in de Loop

1. Stel bij Shell de vraag uit de aanleiding zonder de keuze. Het antwoord noemt geen
   webbron en er staat geen aantal *Webbronnen*.
2. Stel dezelfde vraag met *Zoek op internet*. Bij de beurt staat dat er is gezocht.
   Onder het antwoord staat *Webbronnen* met een aantal van ten minste één.
3. Open de lijst. Elke regel toont herkomst, titel, domein, datum of *datum onbekend*
   en het tijdstip. De zoekopdrachten staan erbij.
4. Vergelijk de lijst met de vastgelegde stappen van Codex. Elke pagina in de lijst is
   in de beurt geopend en geen geopende pagina ontbreekt.
5. Een getal bij een weblink heeft geen streep en telt niet bij *Gebruikte cijfers*.
6. Laat de testdienst een weblink noemen naar een pagina die niet is geopend. De link
   werkt niet en draagt het teken met de reden.
7. Laat de testdienst een stap melden die geen schrijven of zoeken is. De beurt stopt
   met de bestaande melding.
8. Kopieer het antwoord. De webbronnen staan als tekst onder de gebruikte cijfers.
9. Herhaal stap 2 en 3 op 390 × 844 en met het toetsenbord.

## Acceptatietest eigenaar

Deze stap vraagt nieuwe brongegevens: de uitkomst hangt af van wat het web op dat
moment toont en is niet te bewijzen met de gedeelde broncache. Het bewijs is een echte
beurt, vastgelegd in het bouwverslag met vraag, antwoord en de lijst van webbronnen.

1. Open Shell PLC, kies *Dialoog* en begin een gesprek met de Fundamentele belegger
   over 5 jaar.
2. Stel de vraag: "Hoe verklaren we het winstherstel. Is dat alleen de hogere
   olieprijs?" Kies *Zoek op internet* en verzend.
3. Het antwoord noemt ten minste één feit over 2026 met bron, datum en link. De zin
   "kan ik niet extern verifiëren" staat er niet meer zonder reden.
4. Open *Webbronnen*. Elke regel heeft een herkomst in woorden. Een pagina van
   `sec.gov` heet *Toezicht en officiële statistiek*. Een klik opent de pagina.
5. Zoek in het antwoord een getal van het web. Het heeft geen streep. Een cijfer uit het
   pakket in hetzelfde antwoord heeft die wel en opent zijn kaart, zoals nu.
6. Stel een vervolgvraag zonder de keuze. Die beurt toont geen webbronnen.

## Buiten deze stap

- Een oordeel van AIMM of een bewering op een pagina klopt.
- Een score of rangorde per bron.
- Zoeken beperken tot bepaalde domeinen.
- Het halfjaarbericht zelf ophalen en als passages meegeven, zoals de verslagtekst.
- Bewaren van de inhoud van een pagina.
- Webonderzoek bij het kopiëren van een opdracht voor een gesprek buiten AIMM.
- Verwachtingen van analisten; die blijven een aparte wens voor modus 1.
