# Stap 06b — Navigatie per aandeel

**Status:** concept

## Resultaat

**Waar vind ik het antwoord op mijn vraag over dit aandeel?**

Kwaliteit en prijs zijn twee vragen. Elk aandeel krijgt daarom twee tabbladen:

1. **Verdienkracht**: is dit een goed bedrijf? Hier staan alle cijfers en kaarten van nu.
2. **Prijs**: wat betaal ik? Hier staat nu alleen "Nog niet berekend".
   [Stap 07](../07-huidige-prijs/spec.md) vult deze pagina en volgt direct hierop.

Boven beide tabbladen staat dezelfde kop. Ik zie altijd over welk aandeel het gaat
en kom met één klik bij de andere vraag. Geen cijfer verandert.

## Weergave

Volg [Kop en tabbladen](../../../docs/ontwerp/design.md#kop-en-tabbladen) in het ontwerp.
Het [canvas](https://claude.ai/artifact/XnGnafvYJYenryHNtWsKbG) toont de kop en de tabbladen.
De inhoud van Prijs op het canvas hoort bij latere stappen. Bij verschil geldt deze spec.

**Kop**, met Shell als voorbeeld:

| Regel | Inhoud |
|---|---|
| Kruimelpad | **Mijn aandelen** / Shell PLC, in plaats van "← Mijn aandelen" |
| Paginatitel | Shell PLC, in plaats van "Verdienkracht" |
| Notering | SHELL · Euronext Amsterdam · EUR · boekjaar loopt tot eind december |
| Tabbladen | **Verdienkracht** en **Prijs** |

Is het einde van het boekjaar niet bekend, dan valt dat deel weg, zoals nu.

**Verdienkracht.** De tegel Prijs verdwijnt; vier tegels blijven over. De periodekeuze,
**Opnieuw ophalen**, de meldingen en de kaarten blijven gelijk.

**Prijs.** De pagina toont de tekst die nu in de tegel staat: "Nog niet berekend.
Koers en waarde per aandeel volgen in een latere stap." Dat geldt ook voor banken en
verzekeraars. Er staat geen periodekeuze en geen **Opnieuw ophalen**.

## Gedrag

- Elk tabblad heeft een eigen adres. Herladen, terug en vooruit houden het tabblad vast.
- Een aandeel openen vanuit **Mijn aandelen** leidt naar Verdienkracht, ook na toevoegen.
- Bestaande adressen zoals `/?verdienkracht=32` blijven Verdienkracht openen.
- Wisselen van tabblad haalt geen jaarcijfers op bij de bron. Loopt er een
  ophaalbeurt, dan gaat die door en zie ik haar stand als ik terugkom.
- De keuze voor 5 of 10 jaar blijft staan als ik naar Prijs ga en terugkom.

Deze stap raakt alleen Rapportage. Ophalen, normalisatie, opslag en analyse veranderen niet.

## Onderbouwing

- De [roadmap](../../../docs/roadmap.md#paginas-per-aandeel) verdeelt de vragen over de tabbladen.
  Het [kwaliteitskader](../../../docs/theorie/kwaliteitskader.md) houdt kwaliteit en prijs gescheiden.
- Het [archief van AIMM](https://github.com/efhsg/aimm-archief) gebruikte dezelfde vorm: één kop
  per aandeel met tabbladen als links. Die verving daar één lange pagina.

## Acceptatietest eigenaar

1. Open **Shell** in **Mijn aandelen**. Ik zie de kop uit de tabel hierboven en
   Verdienkracht is het actieve tabblad. Er staan vier tegels. Bij 5 jaar tonen ze nog steeds
   10,3%, 9,5%, 126,6% en 21.768 miljoen USD.
2. Kies **10 jaar**, dan **Prijs**. De kop blijft gelijk en ik lees "Nog niet berekend".
   Ga terug naar **Verdienkracht**: 10 jaar staat nog aan.
3. Herlaad op **Prijs**. Ik blijf op Prijs bij Shell. Terug en vooruit in de browser
   wisselen tussen de tabbladen.
4. Open `/?verdienkracht=32`. Ik zie Shell met Verdienkracht. **Opgehaald op** is
   in deze hele proef niet veranderd.
5. Bekijk beide tabbladen op een telefoon. Alleen de rij tabbladen mag opzij schuiven,
   niet de pagina. Het actieve tabblad herken ik ook zonder kleur.

**Proef in de Loop.** Mijn lijst bevat geen bank of verzekeraar. Open er van elk één uit de
broncache. De kop en de tabbladen zijn er ook, en Verdienkracht toont dezelfde cijfers als vóór deze stap.

## Buiten deze stap

- Koers, koers / winst en beurswaarde. Dat is [stap 07](../07-huidige-prijs/spec.md).
- De tabbladen Overzicht en Beslissing. Die volgen als er een oordeel is om te tonen.
- Een slotkoers in de kop en een andere indeling van **Mijn aandelen**.
