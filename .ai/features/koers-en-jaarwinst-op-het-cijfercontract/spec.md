# Koers en jaarwinst op het cijfercontract

**Status:** concept · [roadmap](../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
tweede kaart op het contract uit [Eén vorm voor een getoond cijfer](../.archive/een-vorm-voor-een-cijfer/spec.md) ·
schermen volgens [design.md](../../../docs/ontwerp/design.md)

## Resultaat

**Zegt elke plek hetzelfde over koers, dividend en winst per aandeel, en zie ik overal wat de bron onzeker laat?**

De kaart **Koers en jaarwinst** op Prijs is de grootste kaart: 2.538 van de 7.449 cijfers in het cijferpakket van de
twaalf aandelen. Zij stelt elk cijfer nu zelf samen uit losse velden van de uitkomst. Zij schrijft de formules,
kiest zinnen op een redencode en noemt de bron bij naam. Het cijferpakket en het gesprek lezen de cijfers terug
uit de weergave. De openingsvraag stelt ze nog een keer samen.

Straks levert Analyse elk cijfer van deze kaart in de vorm uit [cijfer.py](../../../backend/aimm/analyse/cijfer.py):
naam, periode en peildatum, waarde met eenheid of een uitkomst in woorden, grens of reden, status, berekening met
de cijfers waaruit het volgt, voorbehoud en herkomst met de bron. Kaart, grafiek, cijferpakket, gesprek en
openingsvraag lezen dat ene cijfer.

Voor mij blijft elk getal en elke status gelijk. Eén soort verbetering moet ik zelf toestaan (zie Afspraken): een
voorbehoud of herziening die nu op één plek staat, staat straks overal bij het cijfer.

Dit berust op de [bronproef](bronproef.md), met de toets aan de vier criteria voor een betrouwbare prijsanalyse.
De kaart heeft 16 soorten cijfers in 5 perioden per aandeel. Daarin zitten de gevallen die Herinvestering niet had:
een periode van dag tot dag, een dag met een eigen boekjaar, twee waarden in één regel, een uitkomst in woorden en
een reeks van duizenden dagen.

## Wat ik zie

- **De kaart Koers en jaarwinst blijft gelijk**, in elk van de vijf perioden: slotkoersen, dividenden,
  koersverandering met en zonder dividend, winst per aandeel, koers / winst, de strook met jaareinden, de leeszin
  en de bedragenlijst. Ook op 375 pixels breed.
- **In het cijferpakket en in een gesprek staan dezelfde 2.538 cijfers van deze kaart**, met hetzelfde getal en
  dezelfde status. Een toelichting groeit alleen met een voorbehoud, reden of herziening die de kaart al toont.
- **De openingsvraag bij de kaart noemt dezelfde veranderingen** als de kaart.
- **Zonder kleur leesbaar.** Periode, peildatum, eenheid, status en reden staan in woorden.

## Afspraken

- **Analyse is eigenaar van elk cijfer op deze kaart**, zoals het contract zegt. De kaart kiest indeling, volgorde,
  grafiekvorm en afronding. Zij schrijft geen naam, formule, status, reden of voorbehoud.
- **Een periode van dag tot dag en een peildatum naast een boekjaar passen in de vorm.** Koers / winst op een dag
  heeft de koersdag als peildatum en het boekjaar van de winst als periode. Past de vorm niet, dan past de bouwer de
  vorm aan en meldt hij het, niet de kaart.
- **Eén cijfer heeft één waarde.** De regel "18,29 op winst 2024 · 13,83 op winst 2025" bij een jaareinde zijn twee
  cijfers met dezelfde peildatum. De kaart en de cijferlijst mogen ze samen op één regel tonen, zoals nu.
- **Een reeks deelt wat voor al haar punten geldt.** De dagkoersen, de dagelijkse koers / winst en de dividenden
  dragen naam, eenheid, bron en voorbehoud eenmaal. Per punt blijven dag, waarde en zo nodig de reden. Een dag met
  verlies houdt "niet zinvol" met zijn reden; dat is niet open.
- **De bron staat bij het cijfer.** De kaart noemt geen bron bij naam. Welke bron een koers, dividend, splitsing of
  eerste handelsdag leverde en wanneer, staat in de herkomst van het cijfer. Een tweede koersbron vraagt dan geen
  wijziging van de kaart.
- **Wat de bron onzeker laat, blijft zichtbaar en hoort bij het cijfer.** Het gaat om: een open cijfer met zijn
  reden, een dag zonder wisselkoers, een winst die later is herzien, een dividendreeks die ouder is dan de koers,
  een splitsing die de bron al verwerkte en een begin van de notering dat niet is bevestigd. Geen van deze
  gegevens wordt overschreven of weggelaten.
- **Voorstel voor één soort zichtbare verbetering, te beslissen door Erwin vóór de bouw.** Een voorbehoud, reden of
  herziening die de startversie op één plek van de kaart toont, hoort straks bij het cijfer en staat daardoor ook in
  het cijferpakket en het gesprek. Bekend geval: een herziene winst per aandeel staat nu alleen in de bedragenlijst.
  Bij Bank of America noemt het jaarverslag over 2025 voor 2024 3,19 USD; gemeld en geldend is 3,21 USD. Het
  bouwverslag noemt elk geval met aandeel, periode en tekst.
- **Een getal, status of merk wijzigt niet.** De meting vond daarin geen verschil tussen twee plekken. Legt de proef er
  toch een bloot, dan wijzigt de bouwer niets, meldt hij het met aandeel, periode en bedrag, en beslist Erwin.
- **Opgeslagen gegevens zijn vervangbaar.** Een hoger versienummer laat de uitkomsten opnieuw berekenen. Eerdere
  gesprekken hoeven niet te worden omgezet; de app toont de bestaande melding.
- **Bewijs met de proef in twee richtingen**, over kaart, cijferpakket, cijferlijst en openingsvraag:
  - *weg*: haal naam, formule, status, reden, voorbehoud en bron uit de uitkomst; dan toont geen lezer ze nog, op
    vaste uitleg na;
  - *erbij*: geef elk cijfer een herkenbare naam, status, reden en bron; dan staat elk kenmerk overal waar de
    startversie het toont, ook bij een reeks als geheel.
  De proef mislukt bij een bouw die alleen de cijferlijst uit de uitkomst vult en de kaart haar zinnen laat houden.
- Er komt geen regel per onderneming of per bron, en geen nieuwe test tenzij een ernstig risico anders onopgemerkt
  blijft. De bouwer beslist welke bewerking nodig is.

## Bronproef

De volledige [bronproef](bronproef.md) van 29 december 2026 leest de twaalf aandelen in de app op `e4f9f35`.

| Vraag | Uitkomst |
|---|---|
| Hoeveel cijfers heeft de kaart? | 2.538, in 16 soorten en 5 perioden per aandeel (Sligro 4). Bijna de helft zijn dividenden. |
| Welke gevallen had Herinvestering niet? | periode van dag tot dag, peildatum met eigen boekjaar, twee waarden in één regel, uitkomst in woorden, reeks van dagen, omrekening voor een splitsing en voor een valuta |
| Hoe volledig zijn de velden voor de prijsanalyse? | slotkoers 59 van 59 perioden; koersverandering met dividend 54 van 59; winst per aandeel per boekjaar 369 van 424; koers / winst aan het begin 33 van 59 |
| Waarom is een cijfer open? | vooral omdat op de begindag nog geen jaarverslag aantoonbaar bekend was (72), het verslag bij de SEC geen XBRL heeft (40) of de wisselkoers van die dag ontbreekt (24) |
| Zegt de startversie op twee plekken iets anders over hetzelfde bedrag? | Nee: 845 bedragen vergeleken, geen verschil in status. De kaart heeft geen schattingsmerk. |

## Acceptatietest eigenaar

Te bewijzen met de leveringen in de gedeelde broncache. De startversie is `main` bij de start van de bouw. Elke
proef toont dat ik hetzelfde zie als nu, op de verbetering uit de afspraken na.

1. Open **Prijs** van Ahold Delhaize (`AD.AS`), kaart Koers en jaarwinst, periode 1 jaar. Slotkoers aan het begin
   en einde, koersverandering zonder en met dividend, winst per aandeel aan begin en einde en koers / winst aan
   begin en einde tonen dezelfde bedragen, datums en berekening als op de startversie. De koers / winst aan het
   einde staat er met beide bedragen van de deling.
2. Een uitkomst in woorden: bij Shell (`SHELL.AS`) over 5 jaar staat bij de verandering van de winst per aandeel
   "van verlies naar winst", zonder percentage, zoals op de startversie.
3. Het geval dat het eerst misgaat, een open cijfer door een ontbrekende wisselkoers: staat bij Shell of
   TotalEnergies (`TTE.PA`) de koers / winst aan het einde open, dan noemt de kaart dezelfde reden als op de
   startversie, en staat die reden ook in het cijferpakket.
4. Een splitsing: bij Netflix (`NFLX.US`) toont de winst per aandeel over 2024 het gemelde bedrag, de deling door
   10 en het bedrag op de aandelenbasis van de koers, zoals op de startversie.
5. Een bank: Bank of America (`BAC.US`) heeft de kaart, met dezelfde cijfers als op de startversie.
6. Kopieer het cijferpakket van **Prijs** van Ahold Delhaize, Shell en Bank of America, over 5 en 10 jaar. Elk
   cijfer van de kaart Koers en jaarwinst heeft hetzelfde getal en dezelfde status als op de startversie. Een
   toelichting wijkt alleen af met een voorbehoud, reden of herziening die de kaart op de startversie al toont. Alle
   andere cijfers zijn gelijk.
7. Open een gesprek bij Ahold Delhaize met de kaart Koers en jaarwinst. De openingsvraag noemt dezelfde
   veranderingen als de kaart.
8. Op 375 pixels breed ziet de kaart van Ahold Delhaize eruit als op de startversie.
9. De proef in twee richtingen slaagt bij Ahold Delhaize, Shell, Netflix en Bank of America, in alle perioden. Het
   bouwverslag noemt per richting het aantal getoetste cijfers en reekspunten.
10. Het bouwverslag toont de ingevulde vorm voor: koers / winst aan een jaareinde met twee winstjaren, een dividend
    met zijn ex-datum, één dagpunt met "niet zinvol", en de koersverandering over een periode van dag tot dag.

## Buiten deze stap

- **De andere 14 kaarten.** Elk in een eigen stap, met dezelfde meting en proef.
- **Bewaking door de architectuurcontrole.** Die komt naar voren: na deze stap voor de kaarten die het contract al
  gebruiken, in een eigen stap buiten een bouwlus. Zie de bronproef, criterium 1.
- **Oudere winst dan XBRL levert.** Een koers / winst op een begindag van vóór het eerste XBRL-jaarverslag blijft
  open. Meer bronnen zoeken verandert de prijsanalyse van nu niet.
- **De bron van het aantal aandelen.** Analyse vertakt daar op de bronnaam. Dat hoort bij de kaart Prijsmaatstaven.
- **Waardering en Beslissing.** Die kaarten vult de belegger zelf in.
