# Bouwverslag D1 · Cijferpakket

## Resultaat

Bovenaan elk aandeel staat **Cijferpakket bekijken**. De knop opent vanuit Verdienkracht en Prijs hetzelfde venster met de tekst die
**Kopiëren** op het klembord zet. AIMM meldt “Gekopieerd.” of “Kopiëren is niet gelukt.” In dat laatste geval is de tekst al geselecteerd om
zelf te kopiëren.

De tekst noemt de notering, koersvaluta, verslagvaluta, boekjaren, ophaaldatum en koersdatum. Daarna volgen Verdienkracht over de gekozen vijf
of tien jaar en Prijs met zijn eigen perioden. Geschat, afgeleid, tabelbedrag, minstens, hoogstens en open met reden blijven staan.

## Keuzes

- **Eén weergave, twee vormen.** `tekstvorm.tsx` rendert de componenten van het scherm nog eens als tekst. Daardoor staat geen beslissing over
  selectie, afronding of voorbehoud op een tweede plek. Een grafiek komt mee via haar beschrijving, een tabel als regel per reeks.
  Uitklapbaar bewijs blijft op het scherm.
- **Alleen lezen.** Vanuit Verdienkracht leest het pakket de opgeslagen prijs met één GET. Vanuit Prijs doet het geen enkel verzoek.
  Het tabblad Prijs werkt de koers bij zoals voorheen.
- **Cijfers die bij elkaar horen.** De prijs verschijnt alleen als hij op de getoonde jaarcijfers rust. Anders staat er dat er nog geen opgeslagen
  prijs bij deze notering en deze jaarcijfers is.

Alleen de rapportage en de README zijn gewijzigd. Er is geen architectuurconflict.

## Bewijs

Proeven in de browser op de testomgeving van deze werkmap, 23 december 2026, met Ahold Delhaize, ABN AMRO, NN, Nike, Shell Amsterdam, Sligro,
Bank of America, Travelers en ASML.

| Vraag | Uitkomst |
| --- | --- |
| Staan de voorbeelden uit de bronproef in de tekst? | Ja, alle vijf aandelen. Shell: 27.582 (afgeleid) en ≈ 123.617 miljoen USD, koers in EUR. Ahold: 3.542 en 3,8%. Sligro: rendement 2023 open met reden, marge 0,5%. ABN AMRO: 64,4%, minstens 7,5%, koers / boekwaarde ontbreekt. NN: 1.369 en 1.509. |
| Ontbreekt er een getal? | Nee. Elk zichtbaar getal buiten de grafieken staat bij alle negen aandelen over tien jaar in de tekst. Alleen drie aslabels ontbreken. |
| Zijn de bestaande schermen gelijk gebleven? | Ja, 54 van 54 vergelijkingen met `6ee97ee`: vijf jaar, tien jaar en Prijs, op 1280 en 390 pixels breed. Buiten beschouwing bleven stijlnamen, automatische nummers in grafieken en twee onzichtbare beschrijvingen, die bewust zijn aangepast. |
| Klopt het gedrag? | Ja, 16 van 16 proeven, waaronder: klembord gelijk aan de getoonde tekst, mislukt kopiëren, wissel naar tien jaar, een laat antwoord van Shell bij Sligro, oude prijs bij nieuwe jaarcijfers, geen prijs, prijsfout en telefoonbreedte. |

De typecontrole en de productiebuild slagen. Er is geen automatische test toegevoegd, omdat de tekst uit dezelfde componenten komt als het scherm.

## Resterende risico's

- Een nieuwe grafiek komt alleen volledig mee als haar beschrijving (`aria-label`) alle waarden noemt.
- Verversen, late antwoorden en fouten zijn in de browser nagebootst, niet met een echte verversing bij de bron.
- Een notering in Britse pence is niet in het pakket beproefd.
- De periode kiest de belegger op Verdienkracht; het venster zelf heeft geen periodekeuze.
