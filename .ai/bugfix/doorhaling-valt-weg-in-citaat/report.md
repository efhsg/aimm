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

## Reparatie

**Keuze:** doorgehaalde woorden vallen weg uit het citaat. Het citaat blijft zo platte tekst die
woordelijk te controleren is, zonder een tweede schrijfwijze voor opmaak.

### Oorzaak

Scherm en server lazen het antwoord allebei zonder doorhaling te kennen. Drie plekken op het scherm
rekenden met die tekst: de zinnenlijst, de eigen selectie en het aanvullen van een selectie tot hele
woorden en bedragen. De servercontrole keurde “niet verdedigbaar” daardoor goed.

### Herstel

- `frontend/app/dialoog/antwoord.tsx`: `zonderDoorhaling` haalt doorgehaalde tekst weg, voor de citaattekst
  en voor het aanvullen. In `≈ ~~100~~ 110` hoort het teken zo bij 110. Een selectie van uitsluitend
  doorgehaalde woorden wordt niet aangeboden.
- `backend/aimm/duiding/vraag.py`: `_leesbaar` laat dezelfde tekst weg. In de beschrijving van een beeld toont
  het scherm geen doorhaling; daar blijft de tekst staan.
- Een lijstpunt zonder eigen tekst levert geen los streepje meer op. Zonder dit weigerde de server een selectie
  over een volledig doorgehaald punt.
- `README.md` noemt de regel.

### Bewijs

Eigen testomgeving, Ahold Delhaize uit de broncache, beurten via de testdienst. De antwoorden zijn
geconstrueerd en in de proefdatabase gezet. Echte antwoorden met een doorhaling zijn niet gezocht.

| Proef in de browser | Uitkomst |
|---|---|
| Zin uit de reproductie via *Citeer antwoord* | “De koers is verdedigbaar.” |
| Selectie van midden in *niet* tot in *verdedigbaar* | “verdedigbaar.” |
| Alleen *niet* geselecteerd | Niet aangeboden; het menu vraagt een zin te kiezen |
| Vraag met beide citaten verstuurd | 200, de beurt start |
| Zelfde verzoek, onderweg vervalst tot “niet verdedigbaar” | 422, citaat geweigerd |
| Doorhaling in het antwoord na verzenden | Alle 13 staan er nog |

Daarnaast zijn oude en nieuwe code vergeleken op willekeurige selecties in drie antwoorden, met doorhalingen
in alinea's, koppen, lijsten, tabellen, bedragen, links en nadruk. Elk citaat ging door de servercontrole.

- Alle zinnen uit de zinnenlijst van de drie antwoorden worden aanvaard.
- Zonder doorhaling: 6.981 selecties. Elk citaat dat de server al aanvaardde, is gelijk gebleven. De 85
  verschillende gevallen betreffen het losse streepje; die citaten weigerde de server eerder allemaal.
- Backendtests (457) en typecontrole slagen. Er is geen test toegevoegd: loopt één kant uit de pas, dan
  weigert de server het citaat zichtbaar.

### Routes

- Zinnenlijst, eigen selectie en *Vraag de tegenstem* gebruiken dezelfde citaattekst. De laatste is niet apart beproefd.
- Voorvertoning en verzending gebruiken dezelfde servercontrole; alleen verzending is beproefd.
- De kopie en de rij in het overzicht lezen de opgeslagen Markdown en zijn niet gewijzigd.

### Blijft open

- Een concept met een oud citaat waarin doorgehaalde woorden staan, wordt bij verzenden geweigerd met het verzoek
  opnieuw te citeren. Dat is bedoeld: dat citaat zegt iets anders dan het antwoord.
- De server weigert een selectie die precies op een celrand van een tabel begint of eindigt, of in een toevoeging
  van AIMM zoals een webadres. Hetzelfde geldt voor een selectie die met een los minteken begint en over een lijst
  doorloopt. De eerste twee gebeuren ook zonder doorhaling. De melding vraagt opnieuw te citeren.
