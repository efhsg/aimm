# Koers en jaarwinst op het cijfercontract

**Status:** accepted · [roadmap](../../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
tweede kaart op het contract uit [Eén vorm voor een getoond cijfer](../een-vorm-voor-een-cijfer/spec.md) ·
schermen volgens [design.md](../../../../docs/ontwerp/design.md)

## Resultaat

**Zegt elke plek hetzelfde over koers, dividend en winst per aandeel, en blijft zichtbaar wat de bron onzeker laat?**

De kaart **Koers en jaarwinst** op Prijs stelt elk cijfer nu zelf samen uit losse velden van de uitkomst.
Zij schrijft de formules, kiest zinnen op een redencode en noemt de bron bij naam. De cijferlijst van het gesprek
leest de bedragenlijst van de kaart uit. De tekst die ik kopieer en die de specialist krijgt, vat elke periode
samen. De openingsvraag stelt de veranderingen nog een keer samen.

Straks levert Analyse elk cijfer van deze kaart in de vorm uit [cijfer.py](../../../../backend/aimm/analyse/cijfer.py):
naam, periode en peildatum, waarde met eenheid of een uitkomst in woorden, grens of reden, status, berekening met
de cijfers waaruit het volgt, voorbehoud en herkomst met de bron. Kaart, grafiek, cijferpakket, gesprek en
openingsvraag lezen dat ene cijfer.

De kaart, alle bedragen en statussen blijven gelijk. In de tekst die ik kopieer en die de specialist krijgt,
en in de cijferlijst van het gesprek lees ik ook de toelichtingen van de kaart die daar nu ontbreken.

Dit berust op de [bronproef](bronproef.md), met de toets aan de vier criteria voor een betrouwbare prijsanalyse.
De proef vond 16 soorten cijfers in maximaal 5 perioden per aandeel. Daarin zitten de gevallen die Herinvestering niet had:
een periode van dag tot dag, een dag met een eigen boekjaar, twee waarden in één regel, een uitkomst in woorden en
een reeks van duizenden dagen.

## Wat ik zie

- **De kaart Koers en jaarwinst blijft gelijk** in elke beschikbare periode: slotkoersen, dividenden,
  koersverandering met en zonder dividend, winst per aandeel, koers / winst, de strook met jaareinden, de leeszin
  en de bedragenlijst. Ook op 375 pixels breed.
- **De cijferlijst van het gesprek behoudt op dezelfde gegevens dezelfde cijfers en aantallen per aandeel en
  periode.** De gekopieerde tekst blijft dezelfde samenvatting als de tekst voor de specialist.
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
- **De bron staat bij het cijfer.** De schermcode legt geen bronnamen vast. Ik lees dezelfde namen als nu,
  uit de herkomst die Analyse meegeeft. Welke bron een koers, dividend, splitsing of
  eerste handelsdag leverde en wanneer, staat in de herkomst van het cijfer. Een tweede koersbron vraagt dan geen
  wijziging van de kaart.
- **Wat de bron onzeker laat, blijft zichtbaar en hoort bij het cijfer.** Het gaat om: een open cijfer met zijn
  reden, een dag zonder wisselkoers, een winst die later is herzien, een dividendreeks die ouder is dan de koers,
  een splitsing die de bron al verwerkte en een begin van de notering dat niet is bevestigd. Geen van deze
  gegevens wordt overschreven of weggelaten.
- **Toelichtingen overnemen (akkoord Erwin, 29 december 2026).** Ik lees een reden, voorbehoud of herziening van de kaart
  ook in de pakkettekst en de cijferlijst waar het betrokken bedrag staat of een uitkomst ervan afhangt.
  Eén vermelding volstaat als duidelijk is voor welke cijfers en perioden ze geldt. De samenvatting hoeft geen
  bedragenlijst te worden. Het bouwverslag noemt elke toevoeging met aandeel, periode en tekst.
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
| Hoeveel cijfers telde de proef? | 2.538 van de 7.449 cijfers in de cijferlijst van het gesprek over 5 jaar, in 16 soorten en 5 kaartperioden per aandeel (Sligro 4). Bijna de helft zijn dividenden. |
| Welke gevallen had Herinvestering niet? | periode van dag tot dag, peildatum met eigen boekjaar, twee waarden in één regel, uitkomst in woorden, reeks van dagen, omrekening voor een splitsing en voor een valuta |
| Hoe volledig zijn de velden voor de prijsanalyse? | slotkoers 59 van 59 perioden; koersverandering met dividend 54 van 59; winst per aandeel per boekjaar 369 van 424; koers / winst aan het begin 33 van 59 |
| Waarom is een cijfer open? | vooral omdat op de begindag nog geen jaarverslag aantoonbaar bekend was (72), het verslag bij de SEC geen XBRL heeft (40) of de wisselkoers van die dag ontbreekt (24) |
| Zegt de startversie op twee plekken iets anders over hetzelfde bedrag? | Nee: 845 bedragen vergeleken, geen verschil in status. De kaart heeft geen schattingsmerk. |

Op de meetdag ontbrak de laatste wisselkoers voor Shell en TotalEnergies. Bij een berekenbare koers / winst
aan beide uiteinden toont de kaart voor deze aandelen ook ‘Verandering winst per aandeel in EUR’.

## Acceptatietest eigenaar

Vergelijk de startversie (`main` bij de start van de bouw) en de nieuwe versie per proef op dezelfde leveringen
uit de gedeelde broncache en dezelfde vastgelegde koersen, wisselkoersen, dividenden en splitsingen per notering.
Alleen de ontbrekende toelichtingen van de kaart komen erbij in de pakkettekst en de cijferlijst.

1. Open **Prijs** van Ahold Delhaize (`AD.AS`), kaart Koers en jaarwinst, periode 1 jaar. Slotkoers aan het begin
   en einde, koersverandering zonder en met dividend, winst per aandeel aan begin en einde en koers / winst aan
   begin en einde tonen dezelfde bedragen, datums en berekening als op de startversie. De koers / winst aan het
   einde staat er met beide bedragen van de deling.
2. Een uitkomst in woorden: bij Shell (`SHELL.AS`) over 5 jaar staat bij de verandering van de winst per aandeel
   "van verlies naar winst", zonder percentage, zoals op de startversie.
3. Vergelijk Shell of TotalEnergies (`TTE.PA`) over 1 jaar met een wisselkoers op de begindag en
   positieve winst aan beide uiteinden. Zonder wisselkoers op de laatste koersdag blijven de eindwinst in EUR
   en koers / winst aan het einde open met dezelfde reden als op de startversie. Die reden staat ook in de
   pakkettekst. De winst in USD blijft leesbaar. Met de wisselkoers komen de eindwinst in EUR, de verandering
   van de winst in EUR, de koers / winst aan het einde, haar verandering en de koersfactor overeen met de startversie.
4. Een splitsing: bij Netflix (`NFLX.US`) toont de winst per aandeel over 2024 het gemelde bedrag, de deling door
   10 en het bedrag op de aandelenbasis van de koers, zoals op de startversie.
5. Een bank: Bank of America (`BAC.US`) heeft de kaart, met dezelfde cijfers als op de startversie.
6. Kopieer het cijferpakket van **Prijs** van Ahold Delhaize, Shell en Bank of America over 5 en 10 jaar.
   Vergelijk met de startversie de volledige tekst voor kopiëren en voor de specialist en daarnaast de cijferlijst
   per cijfer, inclusief getal, status en toelichting. Bij Bank of America lees ik in de samenvatting ‘1 jaar’
   van zowel de kopie als de tekst voor de specialist en in de cijferlijst dat voor 2024 de gemelde 3,21 USD
   telt en het verslag over 2025 3,19 USD noemt. Dat geldt voor de jaarwinst, de beginwinst en de veranderingen en
   koers / winst die op die winst berusten. Alle andere cijfers blijven gelijk.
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
