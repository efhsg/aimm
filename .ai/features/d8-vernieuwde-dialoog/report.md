# Verslag D8 — De vernieuwde dialoog

## Resultaat

Het schrijfvlak staat bovenaan, met hooguit drie vervolgvragen van de specialist eronder. Een klik op een bevestigd cijfer toont de waarde, status,
berekening en jaarreeks direct onder de zin of tabel. Eén balk toont dienst, model, denktijd, week en context. De nieuwste ronde staat bovenaan.

## Keuzes

- **Vervolgvragen in een blok.** [dialoog.md](../../../duiding/dialoog.md) vraagt om een blok `vervolg` onder het antwoord. Duiding haalt het eruit, ook terwijl de tekst nog binnenkomt,
  en Opslag bewaart de vragen los van het antwoord. Kopie en citaat bevatten ze daardoor niet.
- **Verbruik in één vorm.** [verbruik.py](../../../backend/aimm/duiding/verbruik.py) bewaart per limiet de duur, het percentage, het herstartmoment en het meetmoment.
  Een limiet zonder bekende duur telt niet mee. Claudes context komt uit `get_context_usage`; mislukt die meting, dan is zij onbekend en blijft het antwoord staan.
- **De jaarreeks leest de vastgelegde kaart.** [jaarreeks.tsx](../../../frontend/app/dialoog/jaarreeks.tsx) neemt dezelfde naam op dezelfde kaart en rekent niets uit.
  Een voorbehoud dat alleen voor bepaalde jaren geldt, stond tot nu toe als zin op de kaart. De kaarten geven het nu ook per jaar mee.
- **Smalle reeks in rijen.** Passen de bedragen niet boven staven, dan staat elk jaar op een rij. Een verlies staat dan links van de nullijn in plaats van eronder.
- **Een tabel met veel kolommen** wordt in het paneel en op de telefoon een lijst per begrip, zodat elk bedrag heel blijft.
- **De reden bij een niet te controleren getal** staat nu altijd in het antwoord zelf. Voorheen stond zij in het paneel naast de analyse.
- **Esc** sluit één ding tegelijk: eerst waar de focus staat, daarna het venster.

## Bewijs

Op 29 december 2026 in de testomgeving, met de testdienst en de leveringen van Ahold Delhaize en Shell uit de gedeelde broncache. Codex en Claude Code zijn de echte programma's; het model is nagebootst.

| Proef uit de spec | Uitkomst |
|---|---|
| 1 Drie rondes openen | Schrijfvlak één regel. Ronde 3 open, 1 en 2 tonen vraag en eerste zin |
| 2 Meekijken tijdens binnenkomen | Geen deel van het blok in het antwoord. Daarna drie vragen; de kopie bevat ze niet |
| 3 Halve zin en een vraag van de Tegenstem | De zin blijft, de vraag volgt, de rol is Tegenstem, niets verstuurd |
| 4 Afwijkende blokken | Onbekende rol: vraag blijft, rol vervalt. Zonder reden: vraag zonder reden. Vijf vragen: drie. Onleesbaar: geen. Het antwoord bleef heel |
| 5 Groepswinst van 2025 | 2.246, 2.546, 1.874, 1.764 en 2.264, gelijk aan de kaart. Bij 10 jaar staat het voorbehoud over 53 weken in *Vergroot* vóór de eerste klik en bij de geopende reeks |
| 5 Open jaar en verlies | Rendement van Ahold Delhaize: 2020 open, met reden. Shell: 2020 −21.534, en 20.630, 42.874, 19.636, 16.521 en 18.119 zoals in de spec |
| 6 Koersverandering | +4,44% met status en berekening, zonder reeks |
| 7 Verbruik | Codex Week 6% en Context 27%. Claude 53%, niet 74%. Na het herstartmoment: onbekend |
| 8 Bestaande werking | Vijf niet te controleren getallen met reden, tegenvraag, mislukte beurt, dienstwissel met citaat, vervallen cijfer, verdwenen sessie en gekozen kaarten met verslagtekst. Na een overstap in ronde 2 van 3 staat de grens er ook met alles dicht. *Zonder links*: geen aantal, wel de uitleg |
| 9 Alleen toetsenbord | Nieuw gesprek, schrijven, rol zoeken, doorvragen, versturen en een cijfer openen en sluiten |
| 390 px, laag scherm en donker | Geen zijwaarts schuiven op 390 px; elk bedrag in tabel en reeks is heel |

De browserproef vond drie fouten die nu hersteld zijn: Esc deed niets zolang de cursor in de tekst stond, een nieuw gesprek kreeg geen focus, en bij een open jaar stond “reden hierboven” in plaats van de reden.

`scripts/check.sh` (499 tests en de types) en `scripts/architectuur.sh` slaagden. Er is geen automatische test bijgekomen. Na `check.sh` wijzigde alleen de tekst van een keuzelijst die nog laadt;
de types zijn daarna opnieuw gecontroleerd.

## Grenzen

- Er is geen echte beurt verstuurd. Hoe goed de vragen van het echte model zijn met de uiteindelijke opdrachttekst, blijkt pas uit de acceptatietest.
- Claude Code geeft een venster dat al voorbij is niet door. Het verlopen percentage van Claude is daarom getoetst door het opgeslagen herstartmoment te verzetten.
- Het open jaar is getoetst met een tijdelijke tabel in de testdienst; die staat niet in de code.
- Aanraakbediening is alleen op schermbreedte getoetst, niet op een echte telefoon.

## Samenvoeging met `main`

`main` (`730b973`) is in deze branch samengevoegd. Het enige conflict stond in de imports van [onderbouwing.tsx](../../../frontend/app/dialoog/onderbouwing.tsx):

- `main` verving de eigen foutopvang door het gedeelde `Vang` uit `melding.tsx`; `Component` is daardoor niet meer nodig.
- D8 toont de onderbouwing in het gesprek in plaats van op de kaart; `createPortal` is daardoor niet meer nodig.

Beide imports zijn weg en beide wijzigingen staan erin. `opslag.py` en de roadmap voegde Git zelf samen; de wijzigingen raken verschillende delen.
Na de samenvoeging slaagden de typecontrole van de frontend en `scripts/architectuur.sh`. De backendtests en de browserproef zijn in deze stap niet herhaald.
