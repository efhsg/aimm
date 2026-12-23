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
  Uitklapbaar bewijs blijft op het scherm. Wat daarin van belang is voor de status, noemt de tekst zelf: “(afgeleid)” staat bij elk bedrag
  waarvan de opgeslagen herkomst meer dan één post optelt of aftrekt of een formule noemt. Voor kasposten en de uitkering staat dat in één regel per
  onderdeel. Alleen de meetellende posten beslissen: ook een berekende grens is afgeleid, een open bedrag met alleen bekende posten niet.
- **Een grens houdt haar richting.** In de kasbrug staat de aftrek in de tekst in de naam, “Af: bruto investeringen minstens 52”. Het
  minteken van de grafiek zou de ondergrens omkeren.
- **Alleen lezen.** Vanuit Verdienkracht leest het pakket de opgeslagen prijs met één GET. Heropenen leest opnieuw en wacht op
  het antwoord. Vanuit Prijs doet het geen enkel verzoek en geeft het de prijs op het scherm.
  Het tabblad Prijs werkt de koers bij zoals voorheen.
- **Cijfers die bij elkaar horen.** De prijs verschijnt alleen als hij op de getoonde jaarcijfers rust. Anders staat er dat er nog geen opgeslagen
  prijs bij deze notering en deze jaarcijfers is. Meldt de server dat er geen geldige prijs is, dan vervalt de eerdere, ook op het tabblad Prijs.
- **Voorbehouden volgen de cijfers.** Een ontbrekend boekjaar, verouderde winst of deels opgehaalde jaarcijfers blijven tijdens een verversing
  vermeld op beide tabbladen en in het pakket. De tekst zegt bovenaan dat de verversing loopt en op welke jaarcijfers de uitkomsten nog rusten.

Alleen de rapportage en de README zijn gewijzigd. Er is geen architectuurconflict.

## Bewijs

Proeven in de browser op de testomgeving van deze werkmap, 23 december 2026, met Ahold Delhaize, ABN AMRO, NN, Nike, Shell Amsterdam, Sligro,
Bank of America, Travelers en ASML.

| Vraag | Uitkomst |
| --- | --- |
| Staan de voorbeelden uit de bronproef in de tekst? | Ja, alle vijf aandelen. Shell: 27.582 (afgeleid) en ≈ 123.617 miljoen USD, koers in EUR. Ahold: 3.542 en 3,8%. Sligro: rendement 2023 open met reden, marge 0,5%. ABN AMRO: 64,4%, minstens 7,5%, koers / boekwaarde ontbreekt. NN: 1.369 en 1.509. |
| Is afleiding herkenbaar buiten het bedrijfsresultaat? | Ja. Bank of America: totale inkomsten 113.097 (afgeleid) in 2025 en ook in 2021–2024. Travelers: winst na belasting. Bruto investeringen: Sligro 2022–2024 (2024: minstens 52, uit 10 en 42) en ASML 2019–2025, met grens en reden erbij. Open bedragen, zoals de vervangingsbehoefte van Nike, kregen geen aanduiding. Rechtstreeks gemelde bedragen, zoals 3.542 bij Ahold, ook niet. Verder verdween er bij de negen aandelen niets uit de tekst. |
| Geldt dat ook voor bedragen op Prijs? | Ja, nagebootst. Nike met 2.307 gewoon en 100 preferent dividend: afgeleid. Met een aftrek van 100: afgeleid. Eén rechtstreekse post met bevestigende en mogelijke posten ernaast: geen aanduiding. Bank of America: winst na aftrek afgeleid, de rechtstreekse winst niet. |
| Vervalt een ongeldige prijs? | Ja. Shell met een tweede leesverzoek zonder prijs: de koers verdwijnt, de jaarcijfers blijven. Tijdens het wachten valt er niets te kopiëren. |
| Blijven voorbehouden staan tijdens verversen? | Ja. Sligro: geen regel verdwijnt en alleen de melding van de verversing komt erbij. Na afloop is de tekst weer gelijk. |
| Ontbreekt er een getal? | Nee. Elk zichtbaar getal buiten de grafieken staat bij alle negen aandelen over tien jaar in de tekst. Alleen drie aslabels ontbreken. |
| Zijn de bestaande schermen gelijk gebleven? | Ja, buiten een verversing: 54 van 54 vergelijkingen met de versie vóór de laatste wijziging, die zelf 54 van 54 gelijk was aan `6ee97ee`. Het gaat om vijf jaar, tien jaar en Prijs, op 1280 en 390 pixels breed. Buiten beschouwing bleven stijlnamen, automatische nummers in grafieken en, tegenover `6ee97ee`, twee bewust aangepaste onzichtbare beschrijvingen. |
| Klopt het overige gedrag? | Ja: klembord gelijk aan de getoonde tekst, mislukt kopiëren, een laat antwoord van Shell bij Sligro, een oude prijs bij nieuwe jaarcijfers, een prijsfout, wegvallende verbinding en telefoonbreedte. |

De typecontrole en de productiebuild slagen. Er is geen automatische test toegevoegd, omdat de tekst uit dezelfde componenten komt als het scherm.

## Resterende risico's

- Een nieuwe grafiek komt alleen volledig mee als haar beschrijving (`aria-label`) alle waarden noemt.
- Staat Prijs al open terwijl een andere sessie ververst, dan tonen scherm en pakket de eerdere prijs tot Prijs of het pakket opnieuw leest.
- Verversen, ongeldige prijzen, late antwoorden en fouten zijn in de browser nagebootst, niet met een echte verversing bij de bron.
- Dividend en bankwinst uit meerdere posten komen bij de negen aandelen niet voor en zijn met nagebootste antwoorden beproefd. Voor een
  boekwaarde na aftrek is de aanduiding niet beproefd.
- Een notering in Britse pence is niet in het pakket beproefd.
- De periode kiest de belegger op Verdienkracht; het venster zelf heeft geen periodekeuze.
