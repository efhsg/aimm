# De citaatcontrole betrekt tekst buiten de selectie

## Symptoom

Bij [AIMM #236](../.archive/doorhaling-valt-weg-in-citaat/report.md) bleek in de tweede review
dat een nagebootste leesfout in een oud antwoord ook een vraag zonder citaat blokkeert.
De melding wijst naar de cijfers. Bij veertig leesbare antwoorden was geen vertraging meetbaar.
Een storing bij een belegger is niet vastgesteld.

Ook kan de server een passage weigeren wanneer de selectie op een celrand eindigt
of gedeeltelijk in een door AIMM toegevoegd webadres valt. Dat bestond al vóór #236.

## Reproductie en oorzaak

Gebruik de testdienst met twee voltooide antwoorden. Laat alleen de tekstlezing van
het eerste antwoord mislukken. Bekijk en verstuur een vraag zonder citaat en een
vraag die alleen het tweede antwoord citeert. In `stel_op` gaan alle voltooide
antwoorden naar Rapportage. Eén fout in die verzameling treft de hele vraag.

Selecteer daarnaast in het tweede antwoord tekst van een tabelcel tot op de celrand
en tekst bij een link tot in het door AIMM toegevoegde adres. Vergelijk wat als citaat
wordt aangeboden met wat de server aanvaardt.

## Gewenst gedrag

Volgens [D4.2](../../features/.archive/d4-2-editor/spec.md) mag alleen een echte passage
uit de bedoelde beurt mee. Beperk de tekstcontrole tot de geciteerde antwoorden.
Behoud de gesprekscontext, rol, bronversie en betekenis. Een onleesbare geciteerde
bron blokkeert dat citaat met een passende uitleg. Laat de belegger geen cijfers wijzigen.

## Acceptatie

1. Herhaal de foutproef. Beide vragen zijn te bekijken en te versturen. Toon aan
   welke antwoorden voor de citaatcontrole worden gelezen.
2. Citeer het onleesbare antwoord zelf. Weiger zonder verzending en zonder verlies
   van het concept. Controleer ook een vervalst citaat en een andere beurt.
3. Citeer via selectie en Tegenstem bij beide randen van een cel en een toegevoegd
   adres. Selecteer de tekst van de eerste cel vanaf het einde van de vorige rij
   en die van de laatste cel tot het begin van de volgende rij.
   De server aanvaardt de gekozen antwoordtekst. Een celscheiding hoort alleen
   tussen gekozen teksten uit dezelfde rij. Alleen een celscheiding of toevoeging
   levert geen citaat op. Behoud mintekens en laat doorgehaalde woorden weg.
4. Laat oude onjuiste citaten opnieuw kiezen. Verander geen opgeslagen tekst.
