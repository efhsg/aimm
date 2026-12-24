# D4 — Geïntegreerde dialoog bij een aandeel

**Status:** accepted

## Resultaat

**Welke verklaring voor wat ik op de kaart zie houdt stand als ik doorvraag?**

Ik open bij Ahold Delhaize de groeikaart en vraag waarom de winst per aandeel
zoveel harder steeg dan de groepswinst. Naast de cijfers lees ik de uitleg van
een AI-specialist. Ik open de bedragen waarop die uitleg rust, voeg de kaart
over aandelen toe en vraag de tegenstem wat daarmee nog onbewezen blijft.
De volgende dag kan ik hetzelfde gesprek in AIMM voortzetten. Bij elk antwoord
vind ik de cijfers terug die de specialist toen kreeg.

D4 gebruikt het [cijferpakket van D1](../.archive/d1-cijferpakket/spec.md),
de [rollen en regels van D2](../.archive/d2-rollen-en-opdracht/spec.md) en
de opgeslagen analyses. Het bestaande kopiëren blijft beschikbaar.
[Ontwerp](../../../docs/ontwerp/dialoog/design.md) en [klikproef](../../../docs/ontwerp/dialoog/voorbeeld.html)
tonen ook latere verrijkingen. De onderstaande afbakening geldt voor D4.

Leg [besluit 3 van Erwin](../../../docs/onderzoek/verhaalmodus.md#L34-L37)
vast in [CLAUDE.md](../../../CLAUDE.md#architectuur). Duiding wordt de zesde
module en verzorgt het gesprek met Codex. Voor de cijfers krijgt Duiding via
Opslag per beurt het D1-pakket dat ik vóór verzending zie. Rapportage gebruikt
voor kopiëren en dialoog dezelfde pakketdefinitie op basis van de vastgelegde
analyse-uitkomsten.
Duiding bewaart de gebruikte bronnen en schrijft alleen haar eigen uitkomst.
Pas de [roadmap](../../../docs/roadmap.md#L231)
en het [dialoogontwerp](../../../docs/ontwerp/dialoog/design.md#L87-L95) hierop aan.

## Eén gesprek naast de cijfers

- **Dialoog** in de kop opent bij Verdienkracht en Prijs de gesprekken van deze
  notering. **Bespreek deze kaart** opent hetzelfde paneel met de gekozen kaart
  als onderwerp. Ik zie onderneming, notering, gekozen periode en beschikbare
  boekjaren. Bij prijsgegevens zie ik ook koersdatum en valuta.
- **Gesprekken** toont per onderwerp de laatste activiteit en zo nodig
  **Bezig**, **Wacht op jou** of **Onderbroken**. **Nieuw gesprek** begint
  met een eigen geschiedenis en sessie. Mijn eerdere gesprekken blijven staan.
  Het wisselen van notering neemt geen vraag, antwoord of sessie mee.
- Op een breed scherm blijven kaart en gesprek naast elkaar leesbaar. Ik kan
  vergroten en terugkeren. Op de telefoon opent de dialoog groot. **Toon cijfers**
  brengt me naar de besproken kaart. Ik zie de periode van het gesprek en
  bij een afwijking ook die van de kaart. Bij terugkeer staat mijn concept er nog.
  Ook wisselen tussen de twee tabbladen van dezelfde notering behoudt het concept.
  De bediening werkt met het toetsenbord en volgt de [huisstijl](../../../frontend/app/globals.css).
- Ik kies één van de vijf D2-rollen. De rol blijft gekozen tot ik wissel.
  Wisselen geldt vanaf mijn volgende bericht. De tegenstem ziet in hetzelfde
  gesprek de eerdere lezing. Voor een onafhankelijke lezing begin ik opnieuw.
  Elk antwoord vermeldt de gebruikte AI-rol en dienst.

## Van vraag naar antwoord

1. Ik schrijf in de compacte Tiptap-editor met nadruk, lijsten en citaten.
   Enter begint een alinea. Ik kan de openingsvraag van D2 invoegen en aanpassen.
   Via **Bespreek deze kaart** kan ik een volgende kaart uit dezelfde periode en gegevensversie
   toevoegen. De geselecteerde kaarten zijn zichtbaar en afzonderlijk te verwijderen.
   Verwijderen uit de selectie verandert het onderliggende D1-pakket niet.
2. **Wat stuur ik mee?** toont vóór verzending de opdracht met rol, regels,
   vraag, kaartselectie en het gebruikte cijferpakket met peildatums. Ik zie
   dat Codex via mijn abonnement eerdere beurten in deze sessie kent.
   Alleen expliciet verzenden van een ingevulde vraag met rol en bruikbaar pakket
   start een beurt, via **Verstuur** of Ctrl/⌘+Enter. Openen, selecteren,
   kopiëren en herladen doen geen modelaanroep.
3. Ik zie de voortgang en het antwoord terwijl het binnenkomt. Ik kan stoppen
   of het paneel sluiten. Na stoppen zie ik **Gestopt**. Sluiten laat de beurt doorlopen. Tijdens een beurt
   kan ik alvast schrijven. Een dubbele verzending of tweede venster start
   geen tweede gelijktijdige beurt in hetzelfde gesprek.
4. Ik kan doorvragen, corrigeren of een tegenvraag beantwoorden. Een tegenvraag
   blijft met eventuele opties en ruimte voor eigen tekst staan tot ik antwoord.
   Mijn antwoord hoort herkenbaar bij die vraag. Een correctie is een nieuw
   bericht. De oorspronkelijke uitwisseling blijft leesbaar.
5. Bij herladen, sluiten van de browser of herstart vind ik verzonden berichten,
   antwoorden en open vragen terug. Bij opnieuw verbinden zie ik een lopend
   antwoord vanaf het laatst ontvangen deel, zonder dubbel bericht. Als de
   uitvoering wegviel, zie ik **Onderbroken** bij het onvolledige antwoord.

## Wat de specialist weet en wat ik kan controleren

**Dezelfde basis als op het scherm.** De eerste beurt legt de gekozen notering,
periode, versies van Verdienkracht en Prijs, kaartselectie en bijbehorende
herkomst vast. Ook als alleen een deel beschikbaar is, blijven bruikbare
cijfers bespreekbaar. Ontbreekt elk bruikbaar cijfer, dan zie ik waarom en
blijft verzenden uit. Een gesprek start geen financiële bronopvraag.

**Herkomst per beurt.** Bij elk antwoord kan ik via **Gebruikte cijfers** de
vastgelegde bedragen en hun oorspronkelijke **Herkomst** openen, ook na een
herberekening, verversing of reguliere opruiming van de broncache. Ik herken
periode, valuta, eenheid, status en bronposten. Alleen verwijzingen die bij
de meegegeven gegevens horen openen als AIMM-bron. Is bewijs onleesbaar,
dan staat de reden erbij. Een nieuwe publicatie mag het oude bewijs nooit
stilzwijgend vervangen.

**Andere periode of gegevensversie.** Een andere schermperiode of nieuwere
cijfers veranderen het gesprek niet. Ik zie welke periode of datums verschillen
en kan doorgaan op de oude basis of expliciet overstappen voor het vervolg.
Een afwijkende kaart kan ik pas na die overstap toevoegen.
De specialist krijgt de nieuwe basis met de instructie eerdere cijfers alleen
als historie te behandelen. Wijzigt de basis tussen voorvertoning en verzending,
dan blijft de getoonde basis gelden of stopt verzending met uitleg.

**Duiding blijft herkenbaar.** De D2-regels gelden bij iedere beurt, ook na
een rolwissel. Het eerste antwoord volgt de vaste vorm, daarna kan ik vrij
doorvragen. De twee oogstregels blijven bij inhoudelijke antwoorden staan.
Een verzoek om verduidelijking mag op zichzelf staan. Bedrijfsgetallen komen
uit het pakket. Eigen berekeningen tonen invoer en bewerking. Een schatting,
grens of open bedrag behoudt die status. Eigen aannames zijn herkenbaar.
Zonder webtoegang zijn actuele wereldfeiten niet te verifiëren. De specialist
benoemt die beperking en geeft geen handelsadvies of koersdoel. AIMM toont
dat een AI-antwoord fouten kan bevatten. Geen antwoord wijzigt een berekening,
een beleggingsthese of een beslissing. Gesprekken gaan niet automatisch naar D3.

## Uitvoering en herstel

De [architectuur van AIMM](../../../CLAUDE.md#architectuur) blijft leidend.
Binnen die grenzen gelden de eerdere keuzes voor de
[editor](https://github.com/efhsg/aimm-archief/blob/eacf4a1c65b1392931ff3c3369dd7b20e26055f4/project/aimm_techstack.md#L322-L349)
en de [blijvende dialoog](https://github.com/efhsg/aimm-archief/blob/eacf4a1c65b1392931ff3c3369dd7b20e26055f4/project/aimm_chat_architecture.md#L108-L146).

- Rapportage gebruikt Tiptap met React en toont antwoorden als veilig weergegeven
  Markdown. Opslag bewaart per beurt de oorspronkelijke Tiptap-inhoud met
  schemaversie, de afgeleide modelinvoer, gevalideerde rol en instructieversie,
  gegevensverwijzingen, sessiekoppeling, voortgang en uitkomst.
- De applicatie coördineert via REST, een afzonderlijk werkproces uit dezelfde
  backendimage en hervatbare voortgang via SSE. Eén actieve beurt per gesprek.
  Een open tegenvraag houdt geen werkproces bezet. De bestaande AIMM-toegang
  geldt ook voor historie en voortgang.
- AIMM gebruikt [Codex via de eigen sessie](https://github.com/efhsg/aimm-archief/blob/eacf4a1c65b1392931ff3c3369dd7b20e26055f4/project/aimm_chat_architecture.md#L191-L204)
  met `codex app-server`. Elke beurt hervat uitsluitend de gekoppelde thread.
  AIMM gebruikt eigen sessieopslag en het abonnement. Geen betaalde API-terugval,
  gedeelde PM-sessies, webonderzoek of toegang van het model tot geheimen,
  shell, database of broncache. Normalisatie en Analyse blijven ongewijzigd.
- Bij ontbrekende login of uitvoeringsfout zie ik de oorzaak en blijft mijn
  vraag beschikbaar. Een gestopt, mislukt of onderbroken antwoord blijft als
  zodanig gemarkeerd. Alleen **Opnieuw proberen** start een nieuwe poging op
  dezelfde vraag. Is de sessie verloren, dan blijft de geschiedenis leesbaar
  en kan ik expliciet een nieuw gesprek starten.

## Afbakening

D4 levert de dialoog met Codex, gewone rolkeuze en verwijzingen naar hele
analysekaarten. De volgende verrijking omvat `@rol`, `/opdracht`, eigen
contextblokken, losse bronverwijzingen op de cursorpositie, een antwoordselectie
citeren en de snelkeuze **Vraag de tegenstem**. Daarna volgt Claude voor nieuwe
gesprekken. Deze uitbreidingen, een notitiebibliotheek en synthese vallen buiten D4.

## Bronproef

De bestaande [groeiproef](../.archive/groei-van-omzet-tot-winst/spec.md#bronproef)
en [aandelenproef](../.archive/11-kapitaalallocatie/report.md#L39-L44) gebruiken
Ahold Delhaize uit de gedeelde broncache, selectie `loop-65`.

| Ahold Delhaize | 2021 | 2025 | Verandering |
|---|---:|---:|---:|
| Groepswinst, miljoen EUR | 2.246 | 2.264 | +0,8% |
| Winst per aandeel, EUR | 2,17 | 2,50 | +15,2% |
| Gewogen gemiddeld aantal aandelen, miljoen | ≈ 1.035,0 | ≈ 905,6 | ≈ −12,5% |

De [onzekerheid over de winst voor gewone aandeelhouders](../.archive/11-kapitaalallocatie/spec.md#L215-L222)
werkt door in de afgeleide aantallen. De daling maakt het verschil in groei
aannemelijk. Ze bewijst niet hoeveel aandelen zijn ingekocht of dat de prijs
gunstig was. Dit is bewijs voor de gespreksbasis. De dialoog zelf moet nog
worden beproefd. Er zijn geen nieuwe financiële leveringen nodig.

## Acceptatietest eigenaar

1. Open Ahold Delhaize, vijf jaar, bij **Verdienkracht**. Kies bij de groeikaart
   **Bespreek deze kaart** en de fundamentele belegger. Vraag “Waarom groeide
   de winst per aandeel harder?” Controleer vóór verzending de basis hierboven.
2. Verstuur. Open vanuit het antwoord **Gebruikte cijfers** en controleer
   +0,8% en +15,2% met hun bedragen en herkomst. Kies op het scherm tien jaar
   en probeer de aandelenkaart toe te voegen. Blijf bij vijf jaar. De tienjaarskaart
   blijft buiten de vraag. **Toon cijfers** toont vijf jaar of maakt het
   verschil zichtbaar. Voeg de aandelenkaart voor vijf jaar toe.
3. Kies **Tegenstem** en vraag “Bewijst dat verschil dat de inkoop waarde
   creëerde?” Herlaad tijdens het antwoorden. Ik zie één vervolg op de eerdere
   uitleg, de afgeleide aantallen met voorbehoud en waarom de inkoopprijs
   hiermee niet te beoordelen is. Het eerste antwoord houdt zijn eigen rol.
4. Sluit en heropen het gesprek. Vraag “Wat blijft er ondanks dat voorbehoud
   overeind?” Beide eerdere antwoorden blijven te controleren.
5. Zet in de geïsoleerde proef een herkenbaar afwijkende versie klaar. Verwijder
   de oude levering met haar uitkomsten alleen uit de proefdatabase. Laat de
   gedeelde broncache ongemoeid. Controleer dat de oude levering en uitkomsten
   in de proefdatabase ontbreken. Ga eerst door op de oude basis. Controleer
   in de modelinvoer dat de oude bedragen meegaan. Stap dan expliciet over.
   Controleer bij het volgende antwoord de nieuwe basis en in de modelinvoer
   de instructie om eerdere cijfers alleen als historie te behandelen. Bij het eerste antwoord
   vind ik nog steeds 2.246 en 2.264 miljoen EUR en 2,17 en 2,50 EUR per aandeel
   met hun oorspronkelijke herkomst. Bij de tegenstem kan ik nog steeds voor
   ≈ 1.035,0 en ≈ 905,6 miljoen aandelen de berekening, het voorbehoud en de
   oorspronkelijke herkomst controleren.

Gebruik voor de geïsoleerde proef een testdienst met de echte opgeslagen
cijfers. Laat de testdienst in stap 4 wachten na het eerste deel. Stop de beurt.
Het deelantwoord blijft zichtbaar als **Gestopt**.
Controleer apart dat uitval tijdens een beurt **Onderbroken** oplevert.

Stel bij de eerste aansluiting de drie vragen uit stappen 1, 3 en 4 met dezelfde
kaartkeuze en rolwissel in één eigen geautoriseerde Codex-sessie. Laat ook het
laatste antwoord voltooien. Controleer of de vervolgantwoorden de eerdere uitleg meenemen,
de bedragen en berekeningen herleidbaar zijn tot het pakket en de tegenstem
ook bij doorvragen de aantallen als schattingen behandelt en het oordeel over
de inkoopprijs openlaat. Leg apart vast wat met de testdienst en wat met Codex is gezien.

Controleer dat CLAUDE.md, roadmap en dialoogontwerp Duiding als zesde module
voor de dialoog aanwijzen. Volg de eerste vraag in de code tot de Codex-aanroep
in Duiding. Controleer dat het D1-pakket uit **Wat stuur ik mee?** via Opslag
ongewijzigd in de modelinvoer komt en dat Duiding de gebruikte bronnen bij
haar eigen uitkomst bewaart zonder de analyse te wijzigen.
