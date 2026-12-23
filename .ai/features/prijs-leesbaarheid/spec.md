# Prijs — elk feit één keer, in gewone taal

**Status:** draft

## Resultaat

**Lees ik op Prijs in één keer wat een getal is, van welke dag en waarop het rust?**

Op **Prijs** kloppen de bedragen, maar het scherm zegt sommige dingen dubbel, andere half en
één ding tegenstrijdig. Bij Shell Amsterdam stond op 22 december 2026 het volgende.

| Nu | Na deze stap |
|---|---|
| De tegel koers / winst noemt "laatst berekenbaar" twee keer en de datum drie keer | De naam, het getal en één regel met dag, koers en winst. De statusregel zegt alleen waarom het een eerdere dag is |
| "Winst per aandeel" zonder soort. Dat het de verwaterde winst is, staat alleen in de code onder **Herkomst** | "Verwaterde winst per aandeel" in de tegel en in **Bekijk bedragen** |
| De tegel Beurswaarde zegt "Controle met kwartaalcijfer van 30 september 2026" en ook "Peildatum onbekend" | Eén statusregel: het aantal heeft geen peildatum en wijkt 0,9% af van het kwartaalcijfer per 30 september 2026 |
| **Herkomst** toont `3.0 USD` en `2025-01-01 t/m 2025-12-31` | 3,00 USD en 1 januari t/m 31 december 2025, zoals de rest van het scherm |
| Publicatiedatums als `2026-03-18` | 18 maart 2026 |
| De as van de koersgrafiek toont getallen zonder valuta | De as noemt de valuta één keer |
| Dezelfde winst over 2025 komt in de tegel uit de Britse indiening, "bekend op 18 maart 2026", en per boekjaar uit de Nederlandse, "gepubliceerd 12 maart 2026" | Eén publicatie en één woord voor de datum bij hetzelfde bedrag |

Er verandert geen getal, geen datum van een berekening en geen reden.
De bouwer beslist welke bewerking de software nodig heeft.

## Uitgangspunt

Deze stap raakt alleen de rapportage in `frontend/app`. Alles wat het beeld nodig heeft,
staat al in de opgeslagen analyse-uitkomst.

Het laatste punt van de tabel kan een keuze van de analyse zijn. Kiest de analyse voor
hetzelfde bedrag twee publicaties, dan valt dat punt buiten deze stap. De bouwer meldt het
en bouwt de rest.

## Weergave

Het [ontwerp voor Prijs na 07c–07g](../../../docs/ontwerp/prijs-07c-07g/design.md) toont deze stap
in de [schets voor Shell](../../../docs/ontwerp/prijs-07c-07g/shell.html), samen met de andere stappen.
De schets past de punten van deze stap al toe. Voor de tekst geldt wat hieronder staat.

Volg het [ontwerp van AIMM](../../../docs/ontwerp/design.md), vooral de
[opbouw van een tegel](../../../docs/ontwerp/design.md#opbouw-van-een-tegel) en
[cijfers en taal](../../../docs/ontwerp/design.md#5-cijfers-en-taal). Het ontwerp schrijft al
voor dat een statusregel elk feit één keer noemt en dat de notatie Nederlands is.
Deze stap past dat toe op Prijs. Werk het ontwerp alleen bij waar het een regel mist.

De technische naam van een begrip en het nummer van een publicatie blijven onder **Herkomst** staan.

## Acceptatietest eigenaar

Open **Prijs** bij Shell Amsterdam, Ahold Delhaize en Netflix.

1. **Shell, tegel koers / winst.** De datum 21 december 2026 staat er één keer bij de koers.
   De statusregel noemt alleen dat de wisselkoers van de nieuwste dag ontbreekt.
2. **Shell, tegel winst per aandeel.** Er staat "verwaterd".
3. **Shell, tegel Beurswaarde.** Er staat één statusregel over het aantal aandelen, zonder tegenspraak.
4. **Bekijk bedragen, Herkomst.** Geen bedrag met een punt als decimaalteken en geen datum
   in de vorm 2025-12-31, bij alle drie de aandelen.
5. **Koersgrafiek.** De as noemt EUR bij Shell en USD bij Netflix.
6. **Shell, winst over 2025.** De tegel en de regel per boekjaar noemen dezelfde publicatie
   en dezelfde datum, of de bouwer meldt waarom dat buiten deze stap valt.
7. Vergelijk vóór en na: elk getal op Prijs is gelijk gebleven.
8. Bekijk Prijs op een telefoon. Geen regel loopt buiten zijn tegel.

## Buiten deze stap

- Nieuwe cijfers of vergelijkingen. Die staan in [07c](../.archive/07c-actualiteit-van-de-winst/spec.md),
  [07d](../07d-winst-sinds-het-jaarverslag/spec.md) en [07e](../07e-uitkering-in-de-prijs/spec.md).
- Verdienkracht en **Mijn aandelen**.
- De [open punten](../../../docs/ontwerp/design.md#open-punten) van het ontwerp.
