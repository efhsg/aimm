# D8 — De vernieuwde dialoog

**Status:** accepted · vervolg op [D7](../.archive/d7-claude-als-dienst/spec.md) op de [roadmap](../../../docs/roadmap.md#duiding-in-gesprek-met-een-specialist) ·
[klikproef](../../../docs/ontwerp/dialoog-vernieuwd/voorbeeld.html) · [bronproef](bronproef.md) · [huisstijl](../../../docs/ontwerp/design.md)

## Resultaat

**Welke vraag kan mijn oordeel nu nog veranderen, en klopt het cijfer waarop het rust?**

Nu staat het schrijfvlak onder een lang antwoord, met de knoppen verspreid eromheen. Ik bedenk elke vervolgvraag zelf.
Een aangeklikt cijfer toont één jaar.

Straks begin ik bovenaan met mijn vraag. Onder het schrijfvlak stelt de specialist hooguit drie vragen voor die uit haar
laatste antwoord volgen. Klik ik in dat antwoord op de groepswinst van Shell over 2025, 18.119 miljoen USD, dan zie ik
de hele reeks: 20.630, 42.874, 19.636, 16.521 en 18.119. Zo zie ik meteen dat het herstel ver onder 2022 blijft.
Eén regel bovenaan toont mijn dienst, model, denktijd en verbruik.

De [bronproef](bronproef.md) onderbouwt dit. Codex en Claude gaven in vier van vier beurten drie vragen in de gevraagde vorm.
Tien van de twaalf waren bruikbaar. Beide diensten melden hun weeklimiet, Claude alleen tijdens een beurt.

## Wat ik zie

De [klikproef](../../../docs/ontwerp/dialoog-vernieuwd/voorbeeld.html) toont tien standen: lezen, schrijven, rol kiezen, statusbalk,
vergroot, telefoon, gesprekken, lang antwoord, tegenvraag en mislukt. Zij bepaalt indeling en bediening.
Spreekt zij deze spec tegen, dan geldt de spec.

### Schrijven

- **Het schrijfvlak staat bovenaan.** Tijdens het lezen is het één regel, met mijn concept als dat er is. Een klik of Alt+R opent het.
  Alt+F maakt het groot, Esc brengt mij terug naar lezen en Ctrl/⌘+Enter verstuurt. Mijn concept blijft staan.
- **Rol, invoegen en versturen zitten in hetzelfde kader.** De rol kies ik uit een lijst waarin ik kan zoeken. Bij elke rol staat
  de vraag die zij beantwoordt. *+ Invoegen* houdt alles wat er nu in staat, behalve de rol. *Vraag de tegenstem* vervalt als losse knop:
  ik kies de rol Tegenstem.
- **Opmaakknoppen** verschijnen alleen in het grote schrijfvlak en in *Vergroot*.

### Doorvragen

- **Onder het geopende schrijfvlak staan hooguit drie vragen**, elk met een korte reden. Hoort een vraag bij een andere rol dan mijn gekozen rol,
  dan staat die erbij. Zij blijven staan als ik al schrijf. In *Vergroot* staan zij naast het schrijfvlak.
- **Een klik verstuurt niets.** De vraag komt in het schrijfvlak en de rol wordt gekozen. Wat ik al schreef, blijft staan.
- **De vragen horen bij het laatste antwoord.** Is dat gestopt, mislukt of een tegenvraag, of gaf de specialist geen vragen,
  dan staan er geen. Dat is geen fout. Ook bij gesprekken van vóór deze stap ontbreken zij.

### Lezen

- **Een ronde is mijn vraag met het antwoord.** De nieuwste staat bovenaan. Bij het openen van een gesprek staat alleen de nieuwste open.
  Een ingeklapte ronde toont mijn vraag en de eerste zin van het antwoord, volgens [D4.5](../.archive/d4-5-gesprek-overzien/spec.md).
  Ook als de ronde waarin ik overstapte is ingeklapt, zie ik welke rondes op de oude cijfers rusten en welke op de nieuwe.
  Bij een lang antwoord blijft de vraag in beeld. *Alles inklappen* sluit alle rondes, behalve een lopende en een met een open tegenvraag.
- **Een bevestigd cijfer** heeft een lichte stippellijn. Een klik toont direct eronder de waarde, status en berekening, en de jaarreeks als die er is.
  Vandaar open ik de herkomst en de kaart. Staat de kaart ernaast, dan wijst AIMM het cijfer daar ook aan, zoals nu.
- **In een tabel** krijgt een rij met bevestigde cijfers van één begrip een klein beeld van de jaarreeks. In *Vergroot* staan de
  jaarreeksen bij de open ronde groot naast het antwoord.
- **Cijfers en bronnen** is één rustige regel onder het antwoord. Daarachter staan de gebruikte cijfers, de geopende pagina's, de verslagtekst, het model
  en de denktijd. Kopiëren staat ernaast. Kon AIMM iets niet controleren, dan staat het aantal wel op die regel.
  Onder elk voltooid antwoord met tekst lees ik zonder klikken wat de stippellijn en het teken betekenen en dat AIMM
  getallen zonder streep of teken niet heeft gecontroleerd, ook als er geen aantal staat.

### Statusbalk en gesprekken

- **De statusbalk** toont dienst, model, denktijd, week en context. Een klik opent de keuze, met het verbruik van beide diensten
  naast elkaar en *Wat stuur ik mee?*.
- **Bij elk verbruik staat wanneer het is gemeten** en wanneer de limiet opnieuw begint. Dat mag in de geopende balk.
- **De titel opent de gesprekken** van deze notering. Ik kan erin zoeken en er een nieuw gesprek beginnen.

## Afspraken

1. **Wat nu werkt, blijft werken.** De klikproef tekent niet alles. De gekozen kaarten, de verslagtekst die meegaat, het overstappen op andere
   cijfers, de wissel van dienst met een citaat, een vervallen cijfer en een verdwenen sessie houden hun werking. Zij staan bij het schrijfvlak en zijn
   ook zichtbaar als dat dicht is, voor zover zij versturen tegenhouden.
2. **Twijfel gaat voor rust.** Het teken *niet te controleren* blijft direct bij het getal staan, met de reden op verzoek zoals in
   [D4.6](../.archive/d4-6-twijfel-naast-het-getal/spec.md). Alleen cijfers die kloppen, worden onopvallender.
3. **Een jaarreeks bestaat uit vastgelegde cijfers van deze beurt.** Het zijn de waarden met dezelfde naam op dezelfde kaart, per boekjaar, met hun eigen status.
   Zijn jaren volgens de kaart van die beurt beperkt of niet vergelijkbaar, dan zie ik bij de geopende reeks voor welke jaren dat geldt en waarom.
   Bij de grote reeksen in *Vergroot* zie ik dit al zonder op een cijfer te klikken.
   Een open jaar blijft zichtbaar open en is geen nul. Een verlies staat onder de nullijn. Een cijfer dat bij een periode of dag hoort,
   krijgt geen reeks. Dat geldt ook voor *Koers / winst*, waar de klikproef wel een reeks tekent.
4. **Een vervolgvraag is een voorstel van de specialist, geen bevinding van AIMM.** De vragen staan los van het antwoord. Zij verschijnen er tijdens het binnenkomen niet
   in en gaan niet mee in de kopie of een citaat. Een onbekende rol vervalt; de vraag blijft dan met mijn gekozen rol. Een onleesbaar blok
   levert geen vragen op en laat het antwoord heel.
5. **Verbruik is wat de dienst meldt.** AIMM verstuurt nooit een beurt om verbruik te meten. Een ontbrekende meting heet onbekend en is geen 0%.
   Is het tijdstip voorbij waarop de limiet opnieuw begint, dan geldt het oude percentage niet meer. Meldt een dienst meer limieten met een bekende duur, dan toont de
   balk de limiet die het verst is gebruikt, met haar duur. Verbruik houdt versturen nooit tegen.
6. **Context hoort bij het gesprek.** Zij is het deel van het geheugen dat de laatste stap van de laatste beurt gebruikte. Bij Codex is dat `last`,
   niet `total`. Een nieuw gesprek heeft nog geen meting.

Botst rust met een zichtbare waarschuwing, dan gaat de waarschuwing voor. Botst de klikproef met bestaande werking, dan gaat de werking voor.

## Wie beslist wat

| Module | Beslist |
|---|---|
| Duiding | Vraagt de specialist om vervolgvragen, haalt ze uit de tekst en levert ze naast het antwoord. Zij bepaalt ook de vraag die elke rol beantwoordt. Per dienst vertaalt zij limiet en context naar één vorm. |
| Opslag | Bewaart de vervolgvragen en de context bij de beurt, en het laatst gemelde verbruik per dienst met zijn meetmoment. |
| Applicatie | Geeft ze door. Het werkproces leest het verbruik van Codex samen met de modellenlijst, want alleen dat proces kent de aanmeldingen. Na elke beurt bewaart het wat de dienst meldde. |
| Rapportage | Toont alles. Zij leest de jaarreeks uit de vastgelegde cijfers en rekent niets uit. |

Er verandert geen regel in [CLAUDE.md](../../../CLAUDE.md#architectuur). Een beurt start alleen als ik verstuur.

**Doel van de opdracht voor vervolgvragen.** Help de belegger naar de vraag die zijn oordeel over kwaliteit of prijs nu het meest kan veranderen:
wat openbleef, waar de conclusie op rust, of het sterkste argument ertegen. Hij begrijpt de vraag zodra hij het antwoord heeft gelezen,
ziet haar in één oogopslag en vraagt één ding. De proef miste die laatste zin: twee vragen kwamen uit de lucht vallen en twee
stelden twee dingen tegelijk. De bouwer kiest de woorden. AIMM keurt vragen niet op inhoud.

## Waar het het eerst misgaat

- **Smal:** het paneel naast de kaarten en de telefoon van 390 px. De statusbalk, een tabelrij met jaarreeks en een lange vervolgvraag passen
  zonder zijwaarts schuiven en zonder dat een bedrag wegvalt.
- **Lang:** een reeks van tien jaar en een antwoord van meer schermen.
- **Tijdens het binnenkomen:** het blok met vragen is nog niet compleet.
- **De eerste keer:** een dienst zonder meting, en Claude vóór zijn eerste beurt.

## Proef in de Loop

Gebruik de [testdienst](../../../README.md#de-dialoog-naspelen) met Ahold Delhaize uit de gedeelde broncache. Breid haar uit met vervolgvragen en verbruik.
Er is geen echte beurt nodig. Gebruik 1280 px, *Vergroot* en 390 px.

1. Open een gesprek met drie rondes. Het schrijfvlak is één regel bovenaan. De nieuwste ronde staat open, de andere twee tonen vraag en eerste zin.
2. Verstuur een vraag en kijk tijdens het binnenkomen mee. Er verschijnt geen deel van het blok met vragen in het antwoord. Daarna staan er drie vragen
   onder het geopende schrijfvlak. De kopie bevat ze niet.
3. Schrijf een halve zin en klik een vraag van de Tegenstem aan. De zin blijft staan, de vraag volgt en de rol is Tegenstem. Er is niets verstuurd.
4. Laat de dienst een onbekende rol, een regel zonder reden, vijf vragen en een onleesbaar blok geven. Het antwoord blijft steeds heel. Er staan nooit meer dan drie vragen.
5. Klik in het antwoord op de groepswinst van 2025 uit de groeikaart, 2.264 miljoen EUR.
   De reeks over 2021–2025 begint met 2.246 en elk bedrag is gelijk aan dat op de kaart.
   Kies 10 jaar en laat de testdienst de groepswinst in een tabel tonen. In *Vergroot* lees ik vóór de eerste klik op een cijfer
   bij de grote reeks dat de vergelijking met 2020 beperkt is omdat dat boekjaar 53 weken telt.
   Klik op de groepswinst van 2025. Bij de geopende reeks lees ik hetzelfde voorbehoud en elk bedrag klopt met de kaart.
   Laat ook een reeks zien met een open jaar en een met een verlies; die mogen zijn nagebootst.
6. Klik op een koersverandering over een periode. Ik zie waarde, status en berekening, zonder jaarreeks.
7. Laat Codex het verbruik uit de bronproef melden. De balk toont Week 6% en Context 27%, niet 407%. Laat Claude 53% melden. De balk toont 53% en niet de 74%
   van de onbekende limiet. Zet het herstartmoment in het verleden: het oude percentage geldt niet meer.
8. Doorloop een antwoord met een niet te controleren getal, een open tegenvraag, een mislukte beurt, een wissel van dienst met citaat en een
   overstap op andere cijfers. Alles werkt zoals vóór deze stap en elke waarschuwing is zichtbaar.
   Stap in ronde 2 van 3 over. Ook met ronde 2 dicht zie ik dat ronde 1 de oude cijfers gebruikt en rondes 2 en 3 de nieuwe.
   Stel een vraag met *zonder links* en stuur geen verslagtekst mee. Er staat geen aantal *niet te controleren*.
   Toch lees ik direct dat AIMM getallen zonder streep of teken niet heeft gecontroleerd.
9. Doorloop schrijven, rol zoeken, doorvragen en versturen met alleen het toetsenbord.

Voeg alleen een automatische test toe als de bouwer een ernstig risico ziet dat deze proef mist.

## Acceptatietest eigenaar

Na de livegang, in mijn eigen AIMM. Dit kost twee beurten van mijn abonnementen.

1. Open bij Shell het gesprek *Shell PLC in het algemeen*. Meldt AIMM dat de cijfers van dit gesprek niet te lezen zijn, kies dan *Overstappen*.
   Stel daar aan Codex de vervolgvraag "Wat zegt de groepswinst van 2025 uit de groeikaart over het herstel sinds 2022? Noem het bedrag van 2025."
   Klik in het antwoord op de groepswinst van 2025. Ik zie 20.630, 42.874, 19.636, 16.521 en 18.119 miljoen USD en kan de bron openen.
2. Bij datzelfde antwoord krijg ik hooguit drie vragen die ik begrijp na het lezen van het antwoord. Een klik zet er een in het schrijfvlak.
   De balk toont week en context.
3. Begin bij Ahold Delhaize een gesprek met Claude en vraag: "Hoe doet de concurrentie het?" Vóór het antwoord staat er wat AIMM van het verbruik weet, met het tijdstip.
   Na het antwoord is dat bijgewerkt.
4. Open hetzelfde gesprek op mijn telefoon. Ik kan een vraag kiezen, aanpassen en een cijfer controleren.

## Buiten deze stap

- Vervolgvragen bij oude antwoorden, of vragen die AIMM zelf bedenkt.
- Een grafiek van cijfers die de specialist van het web haalde.
- Een jaarreeks voor cijfers met het boekjaar in hun naam, zoals *Koers / winst eind boekjaar 2025*. Dat vraagt een keuze in Analyse, in de vorm van
  [het cijfercontract](../.archive/koers-en-jaarwinst-op-het-cijfercontract/spec.md).
- Verbruik over tijd, een waarschuwing vooraf of automatisch wisselen van dienst.
- Gesprekken van andere aandelen in de lijst. De klikproef toont ze als voorbeeld; de lijst blijft bij de gekozen notering.
