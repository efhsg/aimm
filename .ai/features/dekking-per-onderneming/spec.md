# Open vragen per aandeel in de Lijst

**Status:** concept · [roadmap](../../../docs/roadmap.md#wat-komt-hierna) ·
[bronproef](bronproef.md) · schermen volgens [design.md](../../../docs/ontwerp/design.md#mijn-aandelen)

## Resultaat

**Welke conclusies kan ik vandaag trekken, en bij welk aandeel?**

Nu moet ik per aandeel twee tabbladen openen om te zien wat openblijft. Straks noemt de **Lijst** van
**Mijn aandelen** naast het rendement en koers / winst welke vragen open zijn. De redenen staan achter ⋮.

| Aandeel | Open |
|---|---|
| Alphabet | kasrendement |
| ASML, Micron | kas / winst |
| Ahold Delhaize | kas / schulden |
| Genuine Parts, Shell | kas / winst, kas / schulden |
| Nike | rentedekking, kasrendement |
| Sligro | kas / winst, kasrendement |
| TotalEnergies | rentedekking, kas / schulden |
| Bank of America, Netflix, Walt Disney | niets |

Dit volgt uit de opgeslagen analyses van 30 december 2026. Geen bedrag, status of conclusie op de bestaande
schermen verandert.

## Wat ik zie

- **De kolom Open** noemt de vragen zonder antwoord over het laatste boekjaar, en bij prijs voor vandaag.
  Is er geen, dan staat er *Niets*. Sorteren zet eerst de aandelen met de minste open vragen.
- **Achter ⋮** staan onder *Open* en *Voorbehoud* de vraag, de jaren en de reden die de kaart ook geeft, met
  een link naar het tabblad. Ook een eerder jaar dat open is, staat daar. Wat het venster nu al onder Rendement
  meldt, komt er niet dubbel in.
- **De kolom Industrie vervalt** in de Lijst, met haar sortering. Beide kolommen passen niet op één regel. De
  industrie blijft in de keuzelijst en achter ⋮.
- **Op de telefoon** staat *Open* in de Lijst op de regel van de industrie. Per sector verandert niet.

## Schermontwerp

Voorstel, nog te beoordelen door Erwin: [canvas](https://claude.ai/artifact/QyetMmqTnmB3TsM6xo13ZV#artboard-OpenLijst).
Dezelfde schermen staan in de repository: [lijst](../../../docs/ontwerp/mijn-aandelen-dekking/lijst.html),
[venster](../../../docs/ontwerp/mijn-aandelen-dekking/venster.html) en
[telefoon](../../../docs/ontwerp/mijn-aandelen-dekking/telefoon.html). Een derde weergave met alle vragen en jaren
is getekend en vervallen: zij toonde geen uitkomsten en vooral wat al vaststaat.

## Afspraken

- **De status gaat over de conclusie.**
  - *Vast*: er is een antwoord. Heeft het cijfer een toets, dan beslist die. Bij Alphabet dekt de kas in 2025
    2,5 tot 34,8 keer wat binnen een jaar vervalt: het bedrag is een bereik, het overschot staat vast.
  - *Voorbehoud*: er is een antwoord zonder toets, maar het is een grens of schatting, of er geldt een
    voorbehoud voor dat jaar. Ook een grens aan de vergelijkbaarheid van dat jaar telt, zoals bij het
    rendement van Shell.
  - *Open*: er is geen antwoord, of de toets zegt dat het onzeker is. De bekende grenzen staan bij de reden.
- **Analyse beslist.** Zij leidt per vraag en jaar de status met haar reden af uit de cijfers die zij al
  vastlegt, en bewaart die bij de uitkomst van Verdienkracht en die van Prijs. Rapportage toont en sorteert.
- **Het model bepaalt welke vragen gelden.** Een vraag die niet bij het rekenmodel past, is niet open en staat
  er niet. Geen regel noemt een onderneming of bron.
- **Open heeft altijd een reden.** Micron en Sligro hebben bij kas / winst nu geen conclusie per jaar. De reden
  staat wel in de analyse en hoort achter ⋮.
- **Ontbreken is geen *Niets*.** Een ontbrekende analyse of prijs heet *Nog niet berekend* en een leesfout *Niet
  te lezen*. Is er één van beide wel, dan staan haar open vragen er gewoon bij.
- **Alleen lezen.** De Lijst haalt hiervoor niets extra op en rekent niets opnieuw uit.
- **Bij botsing** gaat gelijk blijven voor. Blijkt een bestaande status onjuist, dan toont de Lijst dezelfde
  status en meldt de bouwer de fout apart.

## Welke gegevens dragen welk antwoord?

De volledige lijst staat in [doel en gegevens](../../../docs/theorie/ondernemingen/doel-en-gegevens.md#benodigde-gegevens).

| Vraag | Nodig | Bron | Open in het laatste jaar, 22 reguliere ondernemingen |
|---|---|---|---|
| Marge | omzet, bedrijfsresultaat | XBRL | 2 |
| Rendement | bedrijfsresultaat, totale activa, kortlopende verplichtingen | XBRL | 3 |
| Winst per aandeel | winst per gewoon aandeel | XBRL | 0 |
| Kas / winst | operationele kas, investeringen, leases, rente, groepswinst | XBRL | 11 |
| Rentedekking | bedrijfsresultaat, rentelasten | XBRL | 5 |
| Kas / schulden | kas, schuld en leases die binnen een jaar vervallen | XBRL | 10 |
| Koers / winst | koers, winst per aandeel | EODHD, XBRL | 0 van 11 in de app |
| Kasrendement | kas, aantal aandelen, koers | XBRL, anders EODHD voor het aantal; EODHD voor de koers | 3 van 11 in de app |

## Acceptatietest eigenaar

Te bewijzen met de twaalf aandelen in de app en de leveringen in de gedeelde broncache.

1. Open **Mijn aandelen** en kies **Lijst**. De kolom Open toont wat in de tabel bij Resultaat staat. Is een
   levering intussen ververst, dan geldt wat de kaart toont.
2. Het geval dat het eerst misgaat: bij **Alphabet** staat kas / schulden niet bij Open, al is het bedrag een
   bereik. Bij **Shell** staat het er wel, al zijn de grenzen bekend.
3. Open ⋮ bij **Micron**. Onder Open staat dat de nettowinst niet aantoonbaar aansluit, zoals de tegel op
   Verdienkracht.
4. Verdienkracht en Prijs van Ahold Delhaize tonen dezelfde cijfers als vóór deze stap.
5. Op 1280 pixels blijft elke rij één regel, behalve bij een signaal onder de naam. Op 375 pixels is bij Shell te
   lezen wat open is zonder zijwaarts schuiven.

De telling over de hele broncache staat in de bronproef en hoeft niet opnieuw.

## Buiten deze stap

- **De gaten zelf dichten.** Dat zijn de volgende stappen op de roadmap.
- **Een overzicht per boekjaar en een telling per vraag.** De bronproef heeft de telling al; die is er voor de
  keuze van de volgende stap, niet voor het oordeel over een aandeel.
- **Liveverversing van Ahold Delhaize.** Dat is één keer Opnieuw ophalen in de app, geen bouw. Het punt blijft
  open op de roadmap.
- **Ondernemingen die alleen in de broncache staan.** Voeg ik er een toe, dan verschijnt zij vanzelf.
- **Vereiste groei, uitkering, koers / boekwaarde, herinvestering en inkoop.** Vereiste groei rust op
  hetzelfde kasrendement en ontbreekt bij dezelfde drie aandelen. De andere maten blijven op hun kaart.
- **Een totaalscore of rangorde.** Een open antwoord zegt niets over de kwaliteit van het bedrijf.
