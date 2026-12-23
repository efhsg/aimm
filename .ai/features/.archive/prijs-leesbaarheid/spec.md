# Prijs — elk feit één keer, in gewone taal

**Status:** accepted

## Resultaat

**Lees ik op Prijs in één keer wat een getal is, van welke dag en waarop het rust?**

Op **Prijs** kloppen de bedragen, maar het scherm zegt sommige dingen dubbel, andere half en
één ding tegenstrijdig. Bij Shell Amsterdam staat sinds
[stap 07c](../07c-actualiteit-van-de-winst/spec.md) nog het volgende.

| Nu | Na deze stap |
|---|---|
| "Winst per aandeel" zonder soort. Dat het de verwaterde winst is, staat alleen in de code onder **Herkomst** | "Verwaterde winst per aandeel" in de tegel en de bijbehorende tabel, en in de legenda en tabel van **Is deze prijs hoog voor dit bedrijf?** |
| Bij Beurswaarde staat alleen de datum van het aantal aandelen of van de controle | Bij elke getoonde beurswaarde noemt de tegel de dag van de gebruikte slotkoers, duidelijk te onderscheiden van de datum van het aantal of de controle |
| De tegel Beurswaarde zegt "Controle met kwartaalcijfer van 30 september 2026" en ook "Peildatum onbekend" | Eén statusregel: het aantal heeft geen peildatum en wijkt 0,9% af van het kwartaalcijfer per 30 september 2026. Dat latere inkoop, intrekking of uitgifte kan ontbreken, staat onder **Herkomst** van het aantal |
| **Herkomst** toont `3.0 USD` en `2025-01-01 t/m 2025-12-31` | 3,00 USD en 1 januari t/m 31 december 2025, zoals de rest van het scherm |
| Publicatiedatums als `2026-03-18` | 18 maart 2026 |
| De as van de koersgrafiek toont getallen zonder valuta | De as noemt de valuta één keer |

Er verandert geen getal, geen datum van een berekening en geen reden.
De bouwer beslist welke bewerking de software nodig heeft.

## Uitgangspunt

Deze stap raakt alleen de rapportage in `frontend/app`. Alles wat het beeld nodig heeft,
staat al in de opgeslagen analyse-uitkomst.

De brede tegel koers / winst van 07c noemt elk feit al één keer en blijft zoals zij is.

**"Gepubliceerd" en "bekend op" blijven twee woorden.** AIMM schrijft "gepubliceerd" als de bron een
publicatiedatum geeft. Staat die niet vast, dan staat er "bekend op": de dag waarop het verslag in elk geval bekend was.
Alleen de notatie van de datum verandert.

## Weergave

Het [ontwerp voor Prijs na 07c–07g](../../../../docs/ontwerp/prijs-07c-07g/design.md) toont deze stap
in de [schets voor Shell](../../../../docs/ontwerp/prijs-07c-07g/shell.html), samen met de andere stappen.
De schets past de punten van deze stap al toe. Voor de tekst geldt wat hieronder staat.

Volg het [ontwerp van AIMM](../../../../docs/ontwerp/design.md), vooral de
[opbouw van een tegel](../../../../docs/ontwerp/design.md#opbouw-van-een-tegel) en
[cijfers en taal](../../../../docs/ontwerp/design.md#5-cijfers-en-taal). Het ontwerp schrijft al
voor dat een statusregel elk feit één keer noemt en dat de notatie Nederlands is.
Deze stap past dat toe op Prijs. Werk het ontwerp alleen bij waar het een regel mist.

De technische naam van een begrip en het nummer van een publicatie blijven ongewijzigd onder **Herkomst** staan,
ook als in dat nummer een datum zit, zoals `21380068P1DRHMJ8KU70-2025-12-31-ESEF-GB-0`.
Een letterlijk citaat uit een publicatie blijft ook ongewijzigd, zoals "€0.07" in Shells verklaring over één klasse aandelen.
Een aantal aandelen onder **Herkomst** krijgt dezelfde notatie als in de tegel. Een gerapporteerd bedrag houdt
alle decimalen uit de bron.

## Acceptatietest eigenaar

Open **Prijs** bij Shell Amsterdam, Ahold Delhaize en Netflix.

1. **Tegel koers / winst.** Zij is bij alle drie de aandelen gelijk gebleven.
2. **Verwaterde winst per aandeel.** Bij alle drie staat die naam in de tegel en in **Bekijk bedragen** bij de tegels.
   Controleer ook de legenda en **Bekijk bedragen** per boekjaar bij **Is deze prijs hoog voor dit bedrijf?**
3. **Tegel Beurswaarde.** Bij Shell en Netflix komt de koersdag overeen met de datum van de slotkoers bij **Koers** in
   **Bekijk bedragen**, ook als koers / winst een eerdere dag gebruikt. Bij Shell staat er één statusregel
   over het aantal aandelen, zonder tegenspraak. Bij Netflix blijft apart staan van welke dag het aantal is.
   Bij Ahold Delhaize blijft de reden staan waarom de beurswaarde ontbreekt.
4. **Bekijk bedragen, Herkomst.** Geen bedrag met een punt als decimaalteken en geen datum
   in de vorm 2025-12-31, bij alle drie de aandelen. Alleen technische namen, publicatienummers
   en letterlijke citaten mogen die vorm houden.
5. **Koersgrafiek.** De as noemt EUR bij Shell en USD bij Netflix.
6. Vergelijk vóór en na: elk getal op Prijs is gelijk gebleven.
7. Bekijk Prijs op een telefoon. Geen regel loopt buiten zijn tegel.

## Buiten deze stap

- Nieuwe cijfers of vergelijkingen. Die staan in
  [07d](../../07d-winst-sinds-het-jaarverslag/spec.md) en [07e](../../07e-uitkering-in-de-prijs/spec.md).
- De keuze van de publicatie. Bij Shell komt dezelfde winst over 2025 (3,00 USD) in de tegel uit de Britse
  indiening, bekend op 18 maart 2026, en per boekjaar uit de Nederlandse, van 12 maart 2026. Dat bepaalt de analyse
  en niet de rapportage. Het bedrag is gelijk, dus het oordeel verandert er niet door.
- Verdienkracht en **Mijn aandelen**.
- De [open punten](../../../../docs/ontwerp/design.md#open-punten) van het ontwerp.
