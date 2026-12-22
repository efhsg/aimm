# Stap 06b — Navigatie per aandeel

**Status:** accepted

## Resultaat

**Waar vind ik het antwoord op mijn vraag over dit aandeel?**

Kwaliteit en prijs zijn twee vragen. Elk aandeel krijgt daarom twee tabbladen:

1. **Verdienkracht** beantwoordt de vraag of dit een goed bedrijf is. Ik houd alle
   cijfers, voorbehouden en bronverwijzingen die ik nu zie.
2. **Prijs** beantwoordt straks de vraag wat ik betaal. Tot
   [stap 07](../../07-huidige-prijs/spec.md) lees ik hier alleen "Nog niet berekend".

Boven beide tabbladen staat dezelfde kop. Ik zie altijd over welk aandeel het gaat
en kom met één klik bij de andere vraag. Wisselen verandert geen cijfers.
De beursvaluta hoort bij de notering, de jaarcijfers houden de valuta van het jaarverslag.
Pas de regel over beursvaluta in [Cijfers en taal](../../../../docs/ontwerp/design.md#5-cijfers-en-taal)
aan zodat die ook de notering in de kop omvat.

## Weergave

Volg [Kop en tabbladen](../../../../docs/ontwerp/design.md#kop-en-tabbladen) in het ontwerp.
Het [canvas](https://claude.ai/artifact/XnGnafvYJYenryHNtWsKbG) toont de kop en de tabbladen.
De inhoud van Prijs op het canvas hoort bij latere stappen. Bij verschil geldt deze spec.

**Kop**, met de Amsterdamse notering van Shell als voorbeeld:

| Regel | Inhoud |
|---|---|
| Kruimelpad | **Mijn aandelen** / Shell PLC, in plaats van "← Mijn aandelen" |
| Paginatitel | Shell PLC, in plaats van "Verdienkracht" |
| Notering | SHELL · Euronext Amsterdam · noteert in EUR · boekjaar loopt tot eind december |
| Tabbladen | **Verdienkracht** en **Prijs** |

Is het einde van het boekjaar niet bekend, dan valt dat deel weg, zoals nu.

**Verdienkracht.** Bij reguliere ondernemingen verhuist de inhoud van de tegel
Prijs naar het nieuwe tabblad. De vier financiële tegels blijven staan. Onder
**Van winst naar kas** blijft de tabel [Groei en herinvestering](../09-groei-en-herinvestering/spec.md)
met de meetellende jaren, de gemiddelden en **Herkomst**. Banken en verzekeraars
houden hun eigen maatstaven en krijgen geen rij tegels.
De periodekeuze, **Opnieuw ophalen** en de meldingen blijven gelijk.

**Prijs.** De pagina toont de tekst die nu in de tegel staat: "Nog niet berekend.
Koers en waarde per aandeel volgen in een latere stap." Dat geldt ook voor banken en
verzekeraars. Er staat geen periodekeuze en geen **Opnieuw ophalen**.

## Gedrag

- Elk tabblad heeft een eigen adres. Herladen, terug en vooruit houden het tabblad vast.
- Een aandeel openen vanuit **Mijn aandelen** leidt naar Verdienkracht, ook na toevoegen.
- Bestaande adressen zoals `/?verdienkracht=32` blijven Verdienkracht openen.
- Wisselen van tabblad haalt geen jaarcijfers op bij de bron. Loopt er een
  ophaalbeurt, dan gaat die door en zie ik haar stand als ik terugkom.
  Is de beurt op Prijs afgerond, dan zie ik bij terugkomst dezelfde melding als
  wanneer ik op Verdienkracht was gebleven. Voor elke wijziging die de
  [bestaande vergelijking](../../../../frontend/app/verdienkracht/index.tsx) meldt,
  zie ik het boekjaar en de oude en nieuwe waarde. Dat geldt ook voor de
  geschatte vervangingsbehoefte.
- De keuze voor 5 of 10 jaar blijft staan als ik naar Prijs ga en terugkom.

Deze stap raakt alleen Rapportage. Ophalen, normalisatie, opslag en analyse veranderen niet.

## Onderbouwing

- De [roadmap](../../../../docs/roadmap.md#paginas-per-aandeel) verdeelt de vragen over de tabbladen.
  Het [kwaliteitskader](../../../../docs/theorie/kwaliteitskader.md) houdt kwaliteit en prijs gescheiden.
- Het [archief van AIMM](https://github.com/efhsg/aimm-archief) gebruikte dezelfde vorm: één kop
  per aandeel met tabbladen als links. Die verving daar één lange pagina.

## Acceptatietest eigenaar

1. Open **Shell** in **Mijn aandelen**. De kop volgt de tabel hierboven met de ticker,
   beurs en noteringsvaluta uit de gekozen rij. Verdienkracht is actief.
   Noteer **Opgehaald op** en vergelijk de vier financiële tegels bij **5 jaar**
   met de [nulmeting](#proef-in-de-loop) voor dezelfde jaarstukken.
2. Kies **10 jaar**, dan **Prijs**. De kop blijft gelijk en ik lees "Nog niet berekend".
   Ga terug naar **Verdienkracht**. **10 jaar** staat nog aan, ook bij
   **Groei en herinvestering**. Kies weer **5 jaar** en vergelijk de vier tegels
   en hun voorbehouden met stap 1.
3. Kies **Prijs** en herlaad de pagina. Ik blijf op Prijs bij Shell. Terug en vooruit in de browser
   wisselen tussen de tabbladen.
4. Open `/?verdienkracht=<nummer van Shell in deze omgeving>` met het nummer uit
   de bestaande link naar Shell. Ik zie dezelfde notering op Verdienkracht.
   **Opgehaald op** is sinds stap 1 gelijk gebleven.
5. Bekijk beide tabbladen op een telefoon. De pagina past in beeld. De rij
   tabbladen en brede tabellen kunnen elk binnen hun eigen vak opzij schuiven.
   Het actieve tabblad herken ik ook zonder kleur.
6. Kies **Opnieuw ophalen** op Verdienkracht. Ga naar **Prijs** en kom tijdens het
   ophalen terug. Ik zie de voortgang. Ga weer naar **Prijs** en kom na afloop terug.
   Ik zie welke uitkomsten zijn gewijzigd met hun oude en nieuwe waarden, of de
   melding dat de uitkomsten gelijk zijn gebleven.

## Proef in de Loop

Vergelijk op dezelfde leveringen vóór en na de wijziging. Zet in de
[eigen testomgeving](../../../../README.md#ondernemingen-klaarzetten) met
`sh scripts/klaarzetten.sh SHEL.LSE INGA.AS NN.AS` de drie bedrijfsmodellen klaar.
Bij alle drie blijven de kop en de gekozen notering gelijk bij het wisselen.

| Aandeel in `loop-65` | Controle op Verdienkracht bij 5 en 10 jaar |
|---|---|
| Shell · Londen | De kop vermeldt GBX. De jaarcijfers blijven in USD. In **Groei en herinvestering** is het verschil in 2025 2.029 miljoen USD, **afgeleid uit tabel**. Alleen 2022–2025 tellen mee voor het gemiddelde van 3.252 miljoen USD. |
| ING · Amsterdam | De kostenratio en het rendement op eigen vermogen blijven gelijk. |
| NN · Amsterdam | Het groepsrendement vóór belasting en de marge op verzekeringsdiensten blijven gelijk. |

Op `main` (`23c3cd6`) toont Shell bij **5 jaar** 10,3% marge, 9,5% rendement,
126,6% kas tegenover groepswinst over 2021–2025 en 21.768 miljoen USD kas in 2025.
Beide kasuitkomsten zijn **vóór leasebetalingen**. De conclusie blijft open.
Deze nulmeting geldt voor die versie. Vergelijk bij een latere wijziging van de
berekening met de uitkomsten bij de start van 06b.

Doe één browserproef met gecontroleerde antwoorden waarin de geschatte
vervangingsbehoefte en minstens één andere uitkomst veranderen. Kies **Opnieuw
ophalen** met dezelfde begin- en eindwaarden in twee gevallen. Blijf eerst op
**Verdienkracht**. Laat de tweede keer de ophaalbeurt op **Prijs** afronden en
keer terug. Beide keren toont de melding voor beide wijzigingen hetzelfde
boekjaar en de juiste oude en nieuwe waarde. Per keer is er precies één
verversingsverzoek.

## Buiten deze stap

- Koers, koers / winst en beurswaarde. Dat is [stap 07](../../07-huidige-prijs/spec.md).
- De tabbladen Overzicht en Beslissing. Die volgen als er een oordeel is om te tonen.
- Een slotkoers in de kop en een andere indeling van **Mijn aandelen**.
