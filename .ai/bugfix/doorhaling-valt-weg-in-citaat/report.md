# Een citaat neemt doorgehaalde woorden over als gewone tekst

## Symptoom

Streept de specialist een woord door, dan staat dat woord in een citaat als gewone tekst.
Het citaat kan daardoor het omgekeerde zeggen van wat het antwoord op het scherm zegt.
De review van AIMM #217 (D4.5) vond dit; het bestond al vóór die stap.

## Reproductie

Geconstrueerd. In de drie opgeslagen antwoorden van het Shell-gesprek op 26 december 2026
staat geen doorhaling. Of specialisten in echte antwoorden doorhalen, is niet vastgesteld.

1. Een antwoord bevat `De koers is ~~niet~~ verdedigbaar.`
2. Het scherm toont *niet* doorgehaald. De belegger leest: de koers is verdedigbaar.
3. Kies *+ Invoegen → Citeer antwoord* en kies deze zin, of selecteer haar en citeer.
4. **Werkelijk:** het citaat in mijn vraag luidt “De koers is niet verdedigbaar.”
5. **Verwacht:** het citaat zegt wat het scherm zegt. De doorgehaalde woorden vallen weg of
   blijven herkenbaar als doorgehaald.

De rij van D4.5 doet dit al goed: zij toont de doorhaling.

## Oorzaak

De tekst van een citaat komt uit `passagetekst` in `frontend/app/dialoog/antwoord.tsx`.
Die functie leest de weergegeven tekst en kent wel toevoegingen, regeleinden, lijstpunten en
tabelcellen, maar geen doorhaling. Een doorgehaald woord telt daardoor als gewone tekst.

Volgens het bouwverslag van D4.5 leest de servercontrole in `backend/aimm/duiding/vraag.py`
het antwoord op dezelfde manier. Dat heb ik niet zelf nagelezen. Herstel aan één kant kan
een geldig citaat laten afwijzen; bekijk beide kanten samen.

## Verwante gevallen

- De zinnenlijst onder *Citeer antwoord* en een eigen selectie gebruiken dezelfde functie.
- De kopie van D4.4 laat de opgeslagen Markdown staan; `~~niet~~` blijft daar leesbaar als doorhaling.
- De rij van D4.5 toont de doorhaling (`zin.ts`).

## Onzeker

- Of dit in echte antwoorden voorkomt. De opdracht aan de specialist vraagt niet om doorhalingen.
- Wat de server doet met een citaat waarin de doorgehaalde woorden ontbreken.

## Gewenst gedrag

- Het citaat van de zin uit de reproductie zegt niet langer “niet verdedigbaar” als gewone tekst.
- Een citaat zonder doorhaling is woord voor woord gelijk aan nu.
- De server aanvaardt het herstelde citaat bij verzenden.

## Acceptatie

1. Zet in de testomgeving een antwoord met `De koers is ~~niet~~ verdedigbaar.` in een gesprek.
2. Citeer die zin via *+ Invoegen → Citeer antwoord*. Het citaat bevat *niet* niet als gewone tekst.
3. Verstuur de vraag met de testdienst. De beurt start zonder weigering van het citaat.
4. Citeer een zin zonder doorhaling. Het citaat is gelijk aan de zin op het scherm.
5. Herhaal met een eigen selectie, ook als die in een doorhaling begint of eindigt.
   Een selectie van uitsluitend doorgehaalde woorden wordt herkenbaar geciteerd
   of niet aangeboden. De server weigert een vervalst citaat. De oorspronkelijke
   Markdown en de doorhaling in het antwoord en het overzicht blijven intact.
