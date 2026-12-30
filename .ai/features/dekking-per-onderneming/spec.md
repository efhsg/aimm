# Dekking per onderneming

**Status:** concept · [roadmap](../../../docs/roadmap.md#wat-komt-hierna) ·
[bronproef](bronproef.md) · schermen volgens [design.md](../../../docs/ontwerp/design.md#mijn-aandelen)

## Resultaat

**Welke conclusies kan ik vandaag trekken, en bij welk aandeel?**

Nu moet ik per aandeel twee tabbladen openen om te zien wat vaststaat en wat openblijft. Straks heeft
**Mijn aandelen** naast Per sector en Lijst een derde weergave: **Dekking**. Eén regel per aandeel, één
kolom per vraag. Elke cel zegt of het antwoord vaststaat en voor hoeveel van de laatste vijf boekjaren
er een antwoord is.

| Aandeel | Marge | Rendement | Winst per aandeel | Kas tegenover winst | Rentedekking | Kas tegenover verplichtingen | Koers / winst | Kasrendement |
|---|---|---|---|---|---|---|---|---|
| ASML | Vast · 5 van 5 | Vast · 5 van 5 | Vast · 5 van 5 | **Open** · 1 van 5 | Voorbehoud · 5 van 5 | Vast · 5 van 5 | Vast | Vast |
| Ahold Delhaize | Vast · 5 van 5 | Vast · 5 van 5 | Vast · 5 van 5 | Vast · 5 van 5 | Vast · 5 van 5 | **Open** · 0 van 5 | Vast | Voorbehoud |
| Nike | Vast · 5 van 5 | Vast · 5 van 5 | Vast · 5 van 5 | Vast · 3 van 5 | **Open** · 0 van 5 | Vast · 5 van 5 | Vast | **Open** |
| Bank of America | Vast · 5 van 5 | Vast · 3 van 5 | n.v.t. | n.v.t. | n.v.t. | n.v.t. | Vast | n.v.t. |

De tabel zegt in woorden wat het scherm met blokjes toont. Dit zijn de uitkomsten van 30 december 2026. Ze staan nu al in de opgeslagen analyses, maar nergens bij
elkaar. Geen bedrag, status of conclusie op de bestaande schermen verandert.

## Wat ik zie

- **Per cel** vijf blokjes, één per boekjaar, met rechts het laatste. Gevuld is vast, half gevuld is met
  voorbehoud, leeg is open. Is het laatste jaar niet vast, dan staat *voorbehoud* of *open* eronder. Koers /
  winst en kasrendement gelden vandaag en hebben één blokje.
- **Onder elke kolom** bij hoeveel aandelen het antwoord nu open is. Zo zie ik welk gat het vaakst voorkomt.
- **Een klik op een aandeel** klapt de redenen uit: per vraag de jaren die open zijn of een voorbehoud
  hebben, met de reden die de kaart ook geeft. Een link opent het tabblad met de kaart.
- **Zonder kleur leesbaar.** Op 375 pixels breed staan de aandelen onder elkaar, met alleen wat open is of een
  voorbehoud heeft. Uitgeklapt staat er ook wat vast is.

## Schermontwerp

Voorstel, nog te beoordelen door Erwin: [canvas](https://claude.ai/artifact/QyetMmqTnmB3TsM6xo13ZV#artboard-DekkingLijst).
Dezelfde schermen staan in de repository: [weergave](../../../docs/ontwerp/mijn-aandelen-dekking/dekking.html),
[redenen open](../../../docs/ontwerp/mijn-aandelen-dekking/redenen.html) en
[telefoon](../../../docs/ontwerp/mijn-aandelen-dekking/telefoon.html). De standen zijn echt; alleen bij Shell zijn
de redenen uitgewerkt. De kolomkoppen zijn korter dan de vragen in deze spec.

## Afspraken

- **De status gaat over de conclusie.**
  - *Vast*: er is een antwoord. Heeft het cijfer een toets, dan beslist die. Bij Alphabet dekt de kas in 2025
    2,5 tot 34,8 keer wat binnen een jaar vervalt: het bedrag is een bereik, het overschot staat vast.
  - *Voorbehoud*: er is een antwoord zonder toets, maar het is een grens of schatting, of er geldt een
    voorbehoud voor dat jaar. Ook een grens aan de vergelijkbaarheid van dat jaar telt, zoals bij het
    rendement van Shell.
  - *Open*: er is geen antwoord, of de toets zegt dat het onzeker is. De bekende grenzen staan bij de reden.
- **Analyse beslist.** Zij leidt de dekking af uit de cijfers die zij al vastlegt, en bewaart haar bij de
  uitkomst van Verdienkracht en die van Prijs. Rapportage toont haar en telt alleen de open cellen per kolom.
- **Het model bepaalt welke vragen gelden.** Een vraag die niet bij het rekenmodel past heet *n.v.t.*, niet
  open. Geen regel noemt een onderneming of bron.
- **Open heeft altijd een reden.** Micron en Sligro hebben bij Kas tegenover winst nu geen conclusie per jaar.
  De reden staat wel in de analyse en hoort in de cel. Een ontbrekende analyse of prijs heet *Nog niet
  berekend* en een leesfout *Niet te lezen*; geen van beide telt als open.
- **Alleen lezen.** De weergave haalt niets op en rekent niets opnieuw uit. Ze volgt vanzelf wat na verversen
  is opgeslagen.
- **Bij botsing** gaat gelijk blijven voor. Blijkt een bestaande status onjuist, dan toont Dekking dezelfde
  status en meldt de bouwer de fout apart.

## Welke gegevens dragen welk antwoord?

De volledige lijst staat in [doel en gegevens](../../../docs/theorie/ondernemingen/doel-en-gegevens.md#benodigde-gegevens).

| Vraag | Nodig | Bron | Open in het laatste jaar, 22 reguliere ondernemingen |
|---|---|---|---|
| Marge | omzet, bedrijfsresultaat | XBRL | 2 |
| Rendement | bedrijfsresultaat, totale activa, kortlopende verplichtingen | XBRL | 3 |
| Winst per aandeel | winst per gewoon aandeel | XBRL | 0 |
| Kas tegenover winst | operationele kas, investeringen, leases, rente, groepswinst | XBRL | 11 |
| Rentedekking | bedrijfsresultaat, rentelasten | XBRL | 5 |
| Kas tegenover verplichtingen | kas, schuld en leases die binnen een jaar vervallen | XBRL | 10 |
| Koers / winst | koers, winst per aandeel | EODHD, XBRL | 0 van 11 in de app |
| Kasrendement | kas, aantal aandelen, koers | XBRL, anders EODHD voor het aantal; EODHD voor de koers | 3 van 11 in de app |

## Acceptatietest eigenaar

Te bewijzen met de twaalf aandelen in de app en de leveringen in de gedeelde broncache.

1. Open **Mijn aandelen** en kies **Dekking**. De vier aandelen uit de tabel bij Resultaat tonen die statussen;
   *n van 5* telt de blokjes die niet leeg zijn.
   Is een levering intussen ververst, dan geldt wat de kaart toont.
2. Het geval dat het eerst misgaat: **Alphabet** heeft bij Kas tegenover verplichtingen *Vast · 5 van 5*, al is
   elk bedrag een bereik. **Shell** heeft daar *Open · 0 van 5*, al zijn de grenzen bekend.
3. **Micron** heeft bij Kas tegenover winst *Open · 0 van 5*. De uitklap noemt dat de nettowinst niet aantoonbaar
   aansluit, zoals de tegel op Verdienkracht.
4. Verdienkracht en Prijs van Ahold Delhaize tonen dezelfde cijfers als vóór deze stap.
5. Op 375 pixels breed is elke status van Ahold Delhaize leesbaar zonder zijwaarts schuiven.

De telling over de hele broncache staat in de bronproef en hoeft niet opnieuw.

## Buiten deze stap

- **De gaten zelf dichten.** Dat zijn de volgende stappen op de roadmap; deze weergave laat zien welke het meest
  opleveren.
- **Liveverversing van Ahold Delhaize.** Dat is één keer Opnieuw ophalen in de app, geen bouw. Het punt blijft
  open op de roadmap.
- **Ondernemingen die alleen in de broncache staan.** Zij hebben geen notering in de app en dus geen prijs.
  Voeg ik er een toe, dan verschijnt zij vanzelf.
- **Vereiste groei, uitkering, koers / boekwaarde, herinvestering en inkoop.** Vereiste groei rust op
  hetzelfde kasrendement en ontbreekt bij dezelfde drie aandelen. De andere maten blijven op hun kaart.
- **Een totaalscore of rangorde.** Een open antwoord zegt niets over de kwaliteit van het bedrijf.
