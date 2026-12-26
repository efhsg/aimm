# D4.6 — Twijfel naast het getal

**Status:** concept · vervolg op D4.5 op de [roadmap](../../../docs/roadmap.md#duiding-in-gesprek-met-een-specialist)

## Resultaat

**Welk getal kon AIMM niet controleren, en waarom?**

Kan AIMM een getal van de specialist niet bevestigen, dan staat de reden nu tussen
haakjes midden in de zin. Straks blijft de zin heel. Bij het getal staat een kort teken
dat ik ook zonder kleur herken. Een klik toont de reden en het gegeven waar de
specialist naar wees, zodat ik zelf kan vergelijken. Per antwoord zie ik hoeveel
getallen niet te controleren zijn.

**Aanleiding.** De [beoordeling van de dialoog](https://claude.ai/artifact/2YuVZJdxyxGw9p9twgvZGJ)
van 26 december 2026. In het Shell-gesprek staat in beurt 1:

> Komt de groepswinst in 2026 boven de 20.630 miljoen USD (niet te controleren: de verwijzing gaat over 2021, hier staat een ander jaar of een andere periode) van 2021, dan is de daling sinds dat jaar volledig goedgemaakt.

De toevoeging breekt de zin. Zij zegt ook niet dat de verwijzing wees naar
Groepswinst 2021, 20.630 miljoen USD, hetzelfde bedrag als in de zin.

## Wat ik zie

- **Een teken bij het getal.** Het getal blijft gewone tekst en krijgt direct erachter
  een kort teken met de woorden *niet te controleren* voor wie het aanwijst of
  voorleest. Het verschilt in vorm van een onderstreept, gecontroleerd getal.
- **De reden op verzoek.** Een klik op het teken opent de reden op de plek waar nu de
  onderbouwing van een gecontroleerd getal staat. Wees de specialist naar een gegeven
  uit het pakket, dan staan daar ook naam, periode, waarde en status van dat gegeven.
  Erbij staat dat AIMM de uitspraak niet bevestigt. Escape of Sluiten brengt me terug.
- **Hetzelfde voor elke mislukte verwijzing.** Ook een verwijzing naar een kaart, cijfer
  of passage die niet is meegegeven, krijgt het teken met haar reden. De vindplaats bij
  een geldige passage blijft staan zoals nu.
- **Het aantal per antwoord.** Onder het antwoord staat naast *Gebruikte cijfers* hoeveel
  getallen niet te controleren zijn. Dat aantal opent een lijst met elk getal en zijn
  reden. Staat er geen, dan staat er niets. De rij van [D4.5](../.archive/d4-5-gesprek-overzien/spec.md)
  toont hetzelfde aantal.
- **De uitleg onder het antwoord** noemt beide tekens: een onderstreept getal klopt met
  de cijfers, een getal met het teken kon AIMM niet controleren.

## Afspraken

- De regels van de controle veranderen niet. Wat AIMM bevestigt of afwijst, blijft
  gelijk. Alleen de weergave van een afwijzing verandert.
- Een getal met het teken is niet te openen als gecontroleerd cijfer en telt niet mee
  bij *Gebruikte cijfers*.
- De kopie van [D4.4](../.archive/d4-4-antwoord-meenemen/spec.md) houdt de reden als tekst
  direct achter het getal. Buiten AIMM is er geen teken om te openen.
- Een citaat neemt het teken en de reden niet mee, zoals nu.
- Zolang een antwoord binnenkomt of de controle loopt, staat er geen teken.
- Het teken werkt naast de cijfers, vergroot, op de telefoon en met het toetsenbord,
  in de [huisstijl](../../../docs/ontwerp/design.md). Status is zonder kleur te zien.
- Geen automatische test, tenzij de bouwer een ernstig risico ziet dat de proef mist.

## Volgorde

Bij het schrijven van deze spec bleken de drie toevoegingen in het Shell-gesprek alle
drie een juist bedrag af te wijzen. Dat was een vraag over de regels van de controle,
niet over de weergave. Zij is hersteld met het
[bugfixrapport](../../bugfix/.archive/juist-bedrag-afgewezen/report.md) en AIMM #209.
Sindsdien toont het Shell-gesprek geen toevoeging meer en zijn alle 23 verwijzingen
bevestigd. D4.6 dient de twijfel die overblijft. Deze spec leunt daarom voor haar
bewijs op de testdienst, niet op het Shell-gesprek.

## Bronproef

De testdienst uit de [README](../../../README.md) geeft op een vraag met “foute links”
twee goede verwijzingen naast vijf onjuiste. Dat zijn vijf getallen die AIMM terecht
niet bevestigt. Gebruik AD.AS uit de gedeelde cache.

Het Shell-gesprek *Groei van omzet tot winst* toonde op 26 december 2026, vóór het herstel van de controle, drie toevoegingen:

| Beurt | Getal in de zin | Reden op het scherm | Gegeven waar de verwijzing naar wijst |
|---|---|---|---|
| 1 | 20.630 miljoen USD | de verwijzing gaat over 2021, hier staat een ander jaar of een andere periode | Groepswinst 2021 · 20.630 miljoen USD · gerapporteerd · hele groep |
| 1 | 3,00 USD | de verwijzing gaat over Winst per aandeel, hier staat een ander begrip | Winst per aandeel 2025 · 3,00 USD · verwaterd · gerapporteerd · voortgezette activiteiten |
| 2 | 18.119 miljoen USD | AIMM legde 18.119 miljoen USD vast | Groepswinst 2025 · 18.119 miljoen USD · gerapporteerd · hele groep |

Na het herstel toont geen van de drie beurten nog een toevoeging. De tabel blijft staan als voorbeeld van de vorm.

## Proef in de Loop

1. Stel met de testdienst een vraag met “foute links”. Het antwoord toont twee
   onderstreepte getallen en vijf getallen met het teken. Geen zin bevat een reden
   tussen haakjes. Onder het antwoord staat het aantal vijf.
2. Klik op een teken. De reden verschijnt op de plek van de onderbouwing, met het
   gegeven waar de verwijzing naar wees, als dat in het pakket staat. Sluit met Escape.
3. Open de lijst achter het aantal. Zij telt vijf regels, elk met getal en reden.
4. Kopieer het antwoord. De vijf redenen staan als tekst direct achter hun getal.
5. Citeer een zin met een teken. Het citaat bevat het getal zonder teken en reden.
6. Herhaal stap 1 en 2 op 390 × 844 en met het toetsenbord.

## Acceptatietest eigenaar

1. Open een gesprek met een antwoord waarin AIMM een getal niet kon controleren.
   In het Shell-gesprek *Groei van omzet tot winst* zijn dat nu beurt 1 en beurt 2.
   Heeft de reparatie van de controle ze laten verdwijnen, lees dan het bouwverslag
   met de proef op vijf foute verwijzingen.
2. Lees de zin. Er staat geen reden tussen haakjes. Bij het getal staat het teken.
3. Klik op het teken. Je ziet de reden en, bij een verwijzing naar het pakket, het
   gegeven met naam, periode en waarde. Vergelijk het met de zin.
4. Onder het antwoord staat het aantal uit de bronproef. Open de lijst en tel.
5. Klik op een onderstreept getal in hetzelfde antwoord. De kaart wijst het aan, zoals nu.

## Buiten deze stap

Een teken bij eigen rekenwerk van de specialist: elk getal zonder verwijzing zou het
krijgen, ook jaartallen. De regels van de controle zelf horen bij het onderzoek uit
*Volgorde*.
