# D1 — Cijferpakket

**Status:** accepted

## Resultaat

**Welke cijfers kan ik over dit aandeel aan een specialist meegeven, en hoe zeker zijn ze?**

Bij een aandeel kan ik vanuit **Verdienkracht** en **Prijs** hetzelfde cijferpakket
bekijken en als leesbare tekst kopiëren. Ook buiten AIMM begrijp ik bij welk
bedrijf, welke notering en welke periode een bedrag hoort en welke conclusies
de gegevens toelaten. Ik hoef niets over te typen. Ik kies zelf waar ik de tekst plak.

Dit is de eerste stap van [Duiding](../../../../docs/onderzoek/duiding-versie-1-plan.md).
Eén herkenbare ingang bij het aandeel volstaat. Toon wat ik ga kopiëren, laat
weten of kopiëren lukt en houd de tekst ook met de hand kopieerbaar. De bestaande
schermen blijven bruikbaar, ook op een telefoon.

## Wat ik meekrijg

- Naam, notering en valuta. Onderscheid verslagvaluta en koersvaluta. Gebruik de
  werkelijke perioden, koersdatum en beschikbare broninformatie. De dag van
  kopiëren zegt niets over de actualiteit van een cijfer.
- **Verdienkracht** voor de gekozen vijf of tien boekjaren. De kernuitkomsten,
  jaarreeksen en bijbehorende vergelijkingen volgen het bedrijfsmodel op het
  scherm. Denk bij ondernemingen aan marge, kapitaalrendement, winst en kas en
  herinvestering, bij banken aan kostenratio en rendement en bij verzekeraars
  aan groep en verzekeringsdiensten. Behoud de jaren waarop een vergelijking rust.
- **Prijs** voor dezelfde notering met de eigen perioden van de prijsanalyse.
  Neem de laatste koers, de beschikbare prijsmaatstaven, hun grondslagen en
  de getoonde historische vergelijkingen mee. Behoud het onderscheid tussen
  jaarwinst, gemiddelde winst en laatste twaalf maanden en tussen uitkering,
  kasrendement en rendement op boekwaarde waar van toepassing.
- De tekst geeft de uitkomsten van beide tabbladen compact weer. Een jaarreeks
  mag één kop voor jaren, valuta en schaal delen. Benoem afwijkingen bij het
  cijfer zelf. Vat een koersgrafiek samen met de beschikbare periode-uitkomsten.
  Dagkoersen uit de hele reeks, bronbestanden en de volledige uitklapbare
  bewijsvoering horen niet in het pakket.
- Behoud de betekenis van ieder cijfer, inclusief teken, eenheid, schaal,
  herkomst en voorbehoud voor zover de analyse die geeft. Een afleiding,
  tabelbedrag, schatting of grens blijft herkenbaar. Een open uitkomst houdt
  haar reden. Een nul blijft nul. Een ontbrekend onderdeel laat de andere
  bruikbare cijfers staan. Vermeld het als er nog geen opgeslagen prijs is.

## Eén gegevensbasis

Rapportage geeft de bestaande analyse-uitkomsten een tweede vorm volgens de
[architectuur](../../../../CLAUDE.md#architectuur). Gebruik dezelfde betekenis,
selectie en weergave van cijfers als op het scherm. Laat een gewijzigde maatstaf
via dezelfde definitie doorwerken. Voorkom dubbele beslisregels, aparte berekeningen
en uitzonderingen per bedrijf. Waar een benodigde betekenis nu alleen in de
weergave zit, houd die bij de verantwoordelijke module. Beperk dit tot wat D1 nodig heeft.

Het pakket gebruikt alleen de beschikbare resultaten voor dit aandeel. Bekijken
en kopiëren starten zelf geen verversing of externe opvraag. Combineer geen
uitkomsten van verschillende noteringen of onverenigbare jaarreeksen.
Bij wisselen of verversen mag een laat antwoord geen cijfers van de vorige
keuze in het pakket zetten. De gekopieerde tekst is de getoonde versie.

Geen nieuwe databron, financiële maatstaf, opslag van pakketten, specialistrol,
verwachting, advies of verzending naar een AI-dienst. D2 kan de tekst later
gebruiken. D1 staat op zichzelf.

## Bronproef

De eerdere handmatige pakketten voor [Shell](../../../../docs/onderzoek/verhaalmodus-proef-shell/pakket-shell.md)
en [Ahold Delhaize](../../../../docs/onderzoek/verhaalmodus-proef-ahold/pakket.md)
laten zien welke jaarcijfers en voorbehouden de specialist nodig heeft. De
handmatig toegevoegde verwachtingen vallen buiten D1. De opgeslagen analyse
bij de gekozen notering is leidend.

Op de leveringen uit de gedeelde broncache op 23 december 2026 geeft AIMM
onder meer deze uitkomsten. De bedragen zijn voorbeelden in miljoenen,
geen invoerregels. Ahold, ABN AMRO en NN komen uit de selectie `loop-65`,
Shell Amsterdam en Sligro uit het register.

| Aandeel | Wat de tekst moet overbrengen |
|---|---|
| Shell Amsterdam | In 2025 is het bedrijfsresultaat 27.582 USD, afgeleid. Over 2021–2025 is de kas na leases en rente geschat op 123.617 USD. De koers noteert in EUR. |
| Ahold Delhaize | In 2025 is het bedrijfsresultaat 3.542 EUR, gerapporteerd. De operationele marge is 3,8%. |
| Sligro | De beginbalans van 2023 is niet bevestigd in het verslag over 2024. Het kapitaalrendement blijft daar open. De marge van 2023 blijft beschikbaar. |
| ABN AMRO | De kostenratio over 2025 is 64,4%. [07h](../07h-prijs-europese-banken/implementation/report.md) geeft minstens 7,5% rendement op boekwaarde. Koers / boekwaarde blijft open. |
| NN Group | In 2025 bedraagt het verzekeringsresultaat 1.369 EUR en de winst vóór belasting 1.509 EUR. |

## Acceptatietest eigenaar

1. Open Shell Amsterdam, bekijk het pakket en plak het in een lege teksteditor.
   Vergelijk de jaarreeks, de schatting en de laatste koers met beide tabbladen.
   Wissel van vijf naar tien jaar. Controleer dat de perioden en bijbehorende
   vergelijkingen kloppen en dat de prijs zijn eigen peildatum houdt.
2. Wissel naar Ahold en Sligro. Vergelijk een gerapporteerd en een open cijfer
   met het scherm. Controleer dat de reden leesbaar blijft en niets van Shell
   achterblijft. Zonder opgeslagen prijs blijven de jaarcijfers bruikbaar.
3. Controleer bij een bank en een verzekeraar dat het pakket hun eigen maatstaven
   bevat. Volg bij ABN AMRO de ondergrens en de ontbrekende koers / boekwaarde
   van scherm naar geplakte tekst. De tekst mag geen preciezer oordeel suggereren.
