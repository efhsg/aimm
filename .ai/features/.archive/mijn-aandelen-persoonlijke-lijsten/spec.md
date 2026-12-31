# Mijn aandelen met persoonlijke lijsten

**Status:** accepted · [roadmap](../../../../docs/roadmap.md#wat-komt-hierna) ·
[ontwerp van Mijn aandelen](../../../../docs/ontwerp/design.md#mijn-aandelen)

## Resultaat

**Welke aandelen in deze industrie overweeg ik te kopen en welke volg ik alleen?**
Ik kan mijn eigen selectie terugvinden en daarvan de kwaliteit en prijs opnieuw beoordelen.
Nu zie ik in de industrie *Entertainment* zowel Netflix als Walt Disney. Zet ik Netflix op
mijn **Kooplijst** en Walt Disney op mijn **Kijklijst**, dan toont **Kooplijst** samen met
*Entertainment* alleen Netflix. Ik kan dit al doen voordat ik een besluit heb vastgelegd.

Ik kan Netflix ook op mijn eigen lijst **Streaming** zetten. In **Per groep** vind ik Netflix
dan op twee plaatsen. Beide openen hetzelfde aandeel met dezelfde cijfers, voorbehouden en
besluiten. Een lijstkeuze zegt niets over bezit en verandert mijn beslissing niet.

## Schermontwerp

[Open de klikproef](../../../../docs/ontwerp/mijn-aandelen-persoonlijke-lijsten/voorbeeld.html) in een browser.
De [compacte kop](../../../../docs/ontwerp/mijn-aandelen-persoonlijke-lijsten/compact.png)
toont op 1280 px breed de titel, het zoekveld, beide filters, de drie weergaven en
**+ Aandeel** op één regel. De teller staat onder de titel. Bij een actieve filterkeuze
staat **Filters wissen** naast de teller of, bij nul treffers, in de melding.

Ik zie de gekozen lijst en sector of industrie op de filterknoppen. Een actieve keuze staat
vet en krijgt een vinkje in het geopende menu. Onderaan het
[lijstfilter](../../../../docs/ontwerp/mijn-aandelen-persoonlijke-lijsten/desktop.png)
staat **Lijsten beheren**, ook als ik al een lijst heb gekozen.

Op een smaller scherm mag de kop over meer regels lopen.
[Op de telefoon](../../../../docs/ontwerp/mijn-aandelen-persoonlijke-lijsten/mobiel.png)
staan de filters direct naast elkaar onder het zoekveld, met de weergaven eronder.
Via **⋮ → Lijsten** kan ik
[Netflix op meerdere lijsten zetten](../../../../docs/ontwerp/mijn-aandelen-persoonlijke-lijsten/telefoon.png).

De klikproef toont bij de eerste keer de vier aandelen uit de bronproef in **Per groep**.
Met **Voorbeeld instellen → Begin zonder indeling** start ik de acceptatieproef in **Lijst**.
De klikproef bewaart mijn indeling lokaal in de browser. De cijfers komen uit het
[eerdere lijstontwerp](../../../../docs/ontwerp/mijn-aandelen-licht-rendement/lijst.html).
Toevoegen en Verdienkracht zijn vereenvoudigd voor de proef. In de app blijven de bestaande
zoekfunctie voor nieuwe aandelen en de volledige analyse beschikbaar.

## Lijsten beheren

- Bij de eerste ingebruikname staan **Kooplijst** en **Kijklijst** leeg klaar. Bestaande
  en nieuw toegevoegde aandelen beginnen zonder lijst. Ik kies zelf welke ik indeel.
- Via **Lijsten beheren** kan ik ook zonder aandelen een lijst maken, hernoemen of na
  bevestiging verwijderen. Dit geldt ook voor de twee meegeleverde lijsten. Na heropenen
  blijven mijn keuzes bewaard. Een verwijderde lijst keert niet vanzelf terug.
- **Alle lijsten** en **Zonder lijst** zijn gereserveerd voor het filter. Bij een lege,
  dubbele of gereserveerde naam krijg ik uitleg en blijven de bestaande lijsten intact.
- Via **⋮ → Lijsten** bij een aandeel zie ik alle lidmaatschappen en kan ik er meerdere
  tegelijk kiezen of weghalen. Een andere beursnotering voor hetzelfde ISIN behoudt de keuzes.
- Een aandeel van een lijst halen of een lijst verwijderen laat het aandeel in **Mijn aandelen**
  en laat andere lijsten intact. Alleen de aparte actie **Verwijderen uit Mijn aandelen**
  verwijdert het aandeel na bevestiging uit het overzicht en daarmee uit alle lijsten.
- Bij een mislukte opslag zie ik wat niet lukte en kan ik opnieuw proberen. Een onleesbare
  indeling geldt nooit als **Zonder lijst**. De overige beschikbare gegevens blijven bruikbaar.

## Selecteren en groeperen

| Keuze | Wat ik zie |
|---|---|
| Alle lijsten | Alle aandelen, ook zonder lijst |
| Eén persoonlijke lijst | Alleen de leden van die lijst |
| Zonder lijst | Alleen aandelen die op geen enkele lijst staan |

De lijstkeuze, de bestaande keuze voor sector of industrie en de zoekterm gelden tegelijk.
In **Lijst**, **Per sector** en **Per groep** zie ik steeds dezelfde selectie, ook na wisselen
van weergave en bij terugkeer uit een aandeel. In de eerste twee verschijnt elk aandeel eenmaal.
**Lijst** blijft de standaard zonder eigen voorkeur en behoudt de bestaande sortering.

**Per groep** gebruikt de vlakken van **Per sector**. Bij **Alle lijsten** zie ik per lijst
een blok met naam en aantal treffers, daarbinnen de aandelen op naam. **Zonder lijst** staat
onderaan. Bij één gekozen lijst of **Zonder lijst** zie ik alleen dat blok. Lege blokken
vervallen. De teller bovenaan en de koersregel onder de lijst tellen elk aandeel één keer,
ook bij overlap.

Met de pijltjestoetsen volg ik de zichtbare volgorde. Ook als een aandeel twee keer verschijnt,
markeert zoeken of bladeren maar één vlak tegelijk. Enter en ⋮ werken op de gekozen plek.
Na een wijziging kloppen alle blokken en de teller meteen. Hernoem ik de gekozen lijst,
dan blijft die geselecteerd.
Verwijder ik haar, dan geldt **Alle lijsten** met behoud van sector en zoekterm.

Bij nul treffers zie ik de actieve keuzes. **Filters wissen** zet beide filters terug op
**Alle lijsten** en **Alle sectoren** en behoudt de zoekterm. Zo vind ik een bestaand aandeel
buiten de selectie terug zonder het opnieuw toe te voegen. Ook op de telefoon
kan ik zien wat geldt, filteren en lijsten beheren zonder opzij te schuiven.

## Bewezen oplossing

[Apple Aandelen](https://support.apple.com/nl-nl/guide/iphone/iph4fff7afb5/ios) laat een aandeel
op meerdere volglijsten staan. [Portfolio Performance](https://help.portfolio-performance.info/en/reference/file/new/)
behoudt het aandeel als een lijst verdwijnt. AIMM neemt beide afspraken over en combineert
de lijsten met de bestaande GICS-indeling. **Per groep** laat de overlap tegelijk zien.

## Afbakening en eigenaarschap

Opslag bewaart lijsten en lidmaatschappen bij de bestaande aandelen. De applicatie coördineert
lezen en wijzigen. Rapportage biedt het beheer en past de selectie en weergave toe. De compacte
kop en de filters in alle drie de weergaven gaan voor op het huidige ontwerp. Werk bij de bouw
[Mijn aandelen](../../../../docs/ontwerp/design.md#mijn-aandelen) bij.

Geen nieuwe bronopvraag of berekening voor lijsten. Sector, industrie, analyses en besluiten
houden hun bestaande betekenis. Portefeuille, brokerfilter en transacties volgen in stap 2.
De CSV-imports voor DEGIRO en ING volgen afzonderlijk.

## Bronproef

De gedeelde broncache bevestigt deze indeling in de EODHD-bestanden onder `General`.
De laatste kolom is de invoer voor de proef.

| Notering | GicSector | GicIndustry | Persoonlijke lijsten |
|---|---|---|---|
| GOOGL.US | Communication Services | Interactive Media & Services | Kooplijst |
| NFLX.US | Communication Services | Entertainment | Kooplijst, Streaming |
| DIS.US | Communication Services | Entertainment | Kijklijst |
| SHELL.AS | Energy | Oil, Gas & Consumable Fuels | Geen |

Op `d697c336` gebruikt [het overzicht](../../../../frontend/app/overzicht.ts) de sectorkeuze alleen
in **Lijst**. De markering, [de rij](../../../../frontend/app/aandelenlijst.tsx) en
[het menu](../../../../frontend/app/aandeelmenu.tsx) herkennen een aandeel aan zijn nummer.
Dat alleen onderscheidt de twee plaatsen van Netflix niet. [Opslag](../../../../backend/aimm/opslag.py)
houdt bij een noteringswissel hetzelfde aandeel aan.

## Acceptatietest eigenaar

1. Begin met de vier aandelen uit de tabel zonder indeling. Kies daarvoor in de klikproef
   **Voorbeeld instellen → Begin zonder indeling → Opnieuw beginnen**. Kies *Entertainment*.
   Netflix en Walt Disney zijn zichtbaar. Kies **Alle sectoren**. Maak via **Alle lijsten → Lijsten beheren**
   de lijst **Streaming** en deel de aandelen in volgens de tabel. Heropen **Mijn aandelen**.
   Kies **Kooplijst** en *Entertainment*. In elk van de drie weergaven blijft alleen Netflix
   over. Zoek op `DIS`. Er zijn nul treffers. Kies **Filters wissen**.
   De zoekterm blijft staan en Walt Disney verschijnt.
2. Wis de zoekterm en kies **Per groep**. De vier blokken bevatten samen vijf vlakken.
   De teller meldt vier aandelen. **Zonder lijst** bevat alleen Shell. Zoek op `NFLX`.
   Er blijven twee vlakken en één aandeel over. Druk ↓ en Enter. Alleen het tweede vlak
   was gemarkeerd en Verdienkracht van Netflix opent.
3. Ga terug en open ⋮ bij Netflix in **Streaming**. Haal Netflix alleen van die lijst.
   Het vlak in **Kooplijst** blijft staan. Zet Netflix terug op **Streaming**.
   Kies op 375 px breed **Streaming** en *Entertainment* via de twee zichtbare filters.
   Open **Streaming → Lijsten beheren** en hernoem de lijst. De nieuwe naam blijft
   geselecteerd. Verwijder die lijst. **Alle lijsten**, *Entertainment* en `NFLX` staan
   nu in de kop. Na heropenen staat Netflix nog op **Kooplijst** met dezelfde cijfers.
