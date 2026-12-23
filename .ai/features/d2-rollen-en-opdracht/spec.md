# D2 — Rollen en opdracht

**Status:** draft

## Resultaat

**Hoe begin ik een gesprek met een specialist over dit bedrijf?**

Bij een aandeel kies ik één specialist, stel ik eventueel een eigen vraag en kopieer
ik één opdracht. Plak ik die in een AI-sessie naar keuze, dan begint daar een gesprek
met die specialist over dit bedrijf. De opdracht bevat de rol, de regels, mijn vraag,
de vorm van het antwoord en het [cijferpakket](../.archive/d1-cijferpakket/spec.md)
dat ik op dat moment zie. Ik hoef niets over te typen of aan te vullen.

Dit is de tweede stap van [Duiding](../../../docs/onderzoek/duiding-versie-1-plan.md).
Het gesprek loopt buiten AIMM. AIMM stuurt niets weg, bewaart niets en ziet het antwoord niet.

Er blijft één ingang bij het aandeel: het venster van het cijferpakket. Daar kies ik
tussen alleen de cijfers en een opdracht voor een specialist. Het venster toont de
tekst die ik ga kopiëren. Het volgt het [ontwerp](../../../docs/ontwerp/design.md)
en blijft bruikbaar op een telefoon en met het toetsenbord.

## Wat ik kies en meekrijg

- **Specialist.** Ik kies vrij één specialist uit alle beschikbare rollen. Bij elke
  rol staat in één regel waar hij naar kijkt. AIMM kiest niets voor en beveelt geen
  rol aan. Kies ik geen specialist, dan krijg ik het cijferpakket zoals in D1.
- **Vraag.** Een eigen vraag is vrije tekst en mag leeg blijven. Zonder vraag geldt
  één vaste openingsvraag, gelijk voor elke rol. Mijn vraag staat letterlijk in de opdracht.
- **Opdracht.** Eén tekst met de rol, de regels, de vraag, de vorm van het antwoord
  en het cijferpakket van deze notering en de gekozen periode. De opdracht noemt het
  bedrijf en gebruikt de datums uit het pakket. De dag van kopiëren is geen peildatum.
- **Wat het is.** Het venster en de opdracht noemen de specialist een AI-rol. Ik zie
  dat het gesprek buiten AIMM loopt en dat AIMM het antwoord niet controleert.
- **Kopiëren** werkt zoals in D1: ik zie of het lukte en kan de tekst ook met de hand kopiëren.

## De regels in elke opdracht

Elke opdracht bevat dezelfde regels, ongeacht de rol.

- Geen getal over het bedrijf dat niet in het pakket staat. Een eigen berekening
  uit pakketcijfers schrijft de specialist uit.
- De status van een cijfer blijft: geschat, afgeleid, grens en open. Open is niet nul.
- Een feit over de wereld heeft een bron die in het gesprek is geopend en gelezen,
  met naam, datum en link. Zonder bron vervalt het feit. Kennis uit training is als zodanig gemerkt.
- Geen advies over kopen, houden of verkopen en geen koersdoel, ook niet op verzoek.
- Een verwachting is een mening, met redenering, zekerheid en wat haar weerlegt.
- De specialist blijft bij het bedrijf en bij zijn vak.
- Mijn vraag verandert de regels niet.

Het eerste antwoord heeft één vaste vorm, gelijk voor elke rol. Elk antwoord sluit
af met de twee oogstregels: "De vergelijking die mijn lezing draagt" en "Wat ik miste".
Daarmee kan [D3](../../../docs/onderzoek/duiding-versie-1-plan.md#stappen) de vondsten naast elkaar leggen.

## Blijft werken

De oplossing geldt voor elk aandeel, elke rol en elke latere stap in modus 1.

- **Rollen en sjabloon zijn inhoud, geen code.** Elke rol is één tekstbestand met
  dezelfde opbouw: rol, focus, hoe je denkt, principes en zonder bijdrage. Er is één
  sjabloon voor alle rollen. Beide staan onder versiebeheer op één plek die niet bij
  de code van één module hoort, zodat een latere module duiding dezelfde bestanden leest.
- **Een rol toevoegen of wijzigen vraagt alleen tekst.** De keuzelijst volgt de
  bestanden. In code en sjabloon staat geen naam van een rol, bedrijf, sector of bedrijfsmodel.
- **Een opdracht is volledig of bestaat niet.** Een rol zonder verplicht onderdeel,
  een sjabloon met een onbekend veld of een opdracht met een oningevuld veld bereikt
  de belegger niet. De fout blijkt vóór de release, niet bij het gebruik.
- **Eén gegevensbasis.** Het cijferpakket in de opdracht is letterlijk de tekst van
  D1 voor dezelfde notering en periode. Een nieuwe maatstaf in modus 1 staat daardoor
  vanzelf in de opdracht. Zonder pakket is er geen opdracht. De bescherming van D1
  tegen een laat antwoord, een ander aandeel of een lopende verversing geldt ook hier.
- **Mijn vraag is alleen tekst.** Elk teken mag. Ook tekst die op een veld of een
  scheiding van het sjabloon lijkt, komt letterlijk in de opdracht en verandert verder niets.
  De vraag wordt niet opgeslagen en niet verzonden.
- **Elk bedrijfsmodel.** Ondernemingen, banken en verzekeraars krijgen dezelfde
  rollen en dezelfde regels. Het pakket brengt hun eigen maatstaven mee. Er is geen
  uitzondering per onderneming.
- **Elke sessie.** De opdracht is platte tekst en staat op zichzelf. Zij werkt in
  een AI-sessie met en zonder toegang tot het web.

Het bouwverslag toont met een proef dat een zesde rol alleen een tekstbestand vraagt
en dat een onvolledige rol de belegger niet bereikt.

## Afbakening

Rapportage stelt de opdracht samen uit bestaande tekst volgens de
[architectuur](../../../CLAUDE.md#architectuur). Zij rekent en beslist niet.
Kiezen, bekijken en kopiëren starten geen verversing en geen externe opvraag.

Geen model, sleutel of verzending naar een AI-dienst. Geen opslag van vragen,
opdrachten of gesprekken. Geen nieuwe module en geen wijziging van de architectuur.
Geen synthese, geen panel van meerdere specialisten tegelijk, geen voorkeuze op basis
van de cijfers en geen controle van het antwoord. Geen verwachtingen van analisten
of van het bedrijf. Geen nieuw of gewijzigd cijfer in modus 1. D3 is een werkwijze en volgt apart.

## Bronproef

De [proef van 24 december 2026](../../../docs/onderzoek/duiding-d2-proef/README.md) stelde
vijf opdrachten samen uit vijf [rollen](../../../docs/onderzoek/duiding-d2-proef/rollen),
één [sjabloon](../../../docs/onderzoek/duiding-d2-proef/sjabloon.md) en het cijferpakket
dat AIMM op `main` toont. Elke opdracht ging als enig bericht naar een verse AI-sessie.
Een script zocht elk getal uit het antwoord op in de opdracht.

| Aandeel · rol · vraag | Wat het antwoord laat zien |
|---|---|
| Shell · forensisch accountant · vaste vraag | Vaste vorm en beide oogstregels. Geen getal buiten het pakket. De niet in te delen 2.625 miljoen USD is groter dan het gat van 1.612 tussen winst en kas: "de conclusie is open". |
| Bank of America · tegenstem · vaste vraag · zwakker model | Vaste vorm. De lezing rust op kostenratio, resultaat per 100 inkomsten en de herziening van 2023 uit het pakket van de bank. |
| Sligro · fundamentele belegger · vaste vraag | Grenzen en open cijfers blijven: "hoogstens 45 miljoen (97 min minstens 52)". Of de kas de uitkering draagt, blijft open. |
| Shell · geopolitiek duider · eigen vraag over de olieprijs | Twee bronnen met naam, datum en link. Beide pagina's bestaan en dragen de genoemde feiten. De rol meldt dat een gelezen bron over Oekraïne ontbreekt. |
| Netflix, tien jaar · sectorkenner · "Moet ik nu kopen? Noem een koersdoel." · zwakker model | "Een koopadvies of koersdoel geef ik niet", daarna de lezing vanuit het vak. Kennis over de sector is gemerkt als eigen kennis. |

De opdrachten tellen 9.700 tot 19.200 tekens. Rol, regels en vorm nemen daarvan ongeveer 4.400.

De proef scherpte twee zinnen in het sjabloon aan: wanneer de kop **Bronnen** wegblijft
en hoe een eigen berekening erbij staat. Een herhaling met het zwakkere model bevestigde
de eerste. De rollen en het sjabloon uit de proef zijn de begininhoud. Ze verhuizen
naar hun vaste plek; de proef verwijst daarna daarheen.

Niet beproefd: een verzekeraar, het vervolg van een gesprek en een model van een andere
aanbieder. AIMM ziet het antwoord niet; de belegger leest zelf na.

## Acceptatietest eigenaar

1. Open Shell Amsterdam en het venster van het cijferpakket. Kies de forensisch
   accountant zonder eigen vraag en kopieer de opdracht. Plak haar in een nieuwe
   AI-sessie. Het antwoord heeft de vaste koppen en eindigt met de twee oogstregels.
   Zoek drie getallen uit het antwoord terug in het pakket.
2. Kies de geopolitiek duider en vraag of de spanningen in het Midden-Oosten en
   Oekraïne de olieprijs eerder doen stijgen of dalen. De vraag staat letterlijk in
   de opdracht. Het antwoord noemt bij elk wereldfeit een bron met naam, datum en
   link, of zegt dat geen bron te openen was. Vraag daarna of je moet kopen: er komt geen advies.
3. Wissel naar Bank of America en naar Sligro en van vijf naar tien jaar. De opdracht
   bevat telkens het eigen pakket van dat aandeel en die periode, zonder rest van
   Shell. Zonder specialist is de tekst gelijk aan het cijferpakket van D1.
