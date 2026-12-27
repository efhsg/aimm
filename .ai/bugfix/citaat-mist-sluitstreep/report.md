# Een citaat van een absolute waarde kan de sluitstreep missen

## Symptoom en reproductie

De [review van #238](../.archive/citaatcontrole-buiten-de-selectie/report.md) vond R3-F1.
Bij een tabel met de cellen `Marge` en `|−3%|` aanvaardt de server ook
`Marge | |−3%` en `|−3%`. Bevestigd met de gelezen rij
`Marge\n\x02\n|−3%|` en de echte servercontrole in `duiding/vraag.py`.
De controle herkent de aangehechte streep alleen aan het begin.

De huidige zinnenlijst en selectie nemen de volledige formule over. Alleen een
tussenversie maakte het onjuiste citaat. Er is geen bekend opgeslagen geval.
De server moet ook een gewijzigd citaat toetsen volgens D4.2.

## Gewenst gedrag

Een citaat mag een absolute waarde niet halverwege afbreken. Behoud gewone
tekst, letterlijke strepen en het onderscheid met een celscheiding.

## Acceptatie

1. Bekijk en verstuur via de testdienst een citaat van de hele rij en van
   de volledige formule. Beide lukken, ook voor een waarde in gewone tekst.
2. Laat links, rechts of aan beide kanten de aangehechte streep weg.
   Alleen de onvolledige citaten worden geweigerd. Geen beurt erbij.
3. Controleer een gewone tabel zonder formule, een los scheidingsteken
   tussen woorden en een negatief percentage zonder absolute waarde.
   Controleer de selectie en de zinnenlijst. Bewaar een kleine regressieproef.

## Reparatie

**Keuze:** een formule met spaties erin, zoals `|marge − gemiddelde|`, geldt ook als één absolute waarde. Het rapport noemt
alleen `|−3%|`, maar bij zo'n langere formule brak ook een gewone selectie op het scherm het citaat af.

### Oorzaak

De server keek alleen of er vlak vóór het citaat een `|` stond, niet erna. Server en scherm kenden bovendien geen
formule als geheel: het scherm vulde aan tot de eerstvolgende spatie, en de server zag `|marge` als een heel woord.

### Herstel

- `_staat_in` in `backend/aimm/duiding/vraag.py` weigert een citaat dat direct vóór een aangehechte `|` eindigt, zoals het al
  een citaat weigerde dat er direct na begint. Het weigert ook elke grens midden in een formule.
- Een formule heeft een `|` aan beide kanten tegen de inhoud aan, zonder letter of cijfer direct erbuiten. Een los `|` tussen
  spaties, `A|B` en een celscheiding zijn dus geen formule.
- `geselecteerd` in `frontend/app/dialoog/antwoord.tsx` vult een selectie met dezelfde regel aan tot de hele formule.
- `backend/tests/test_citaat.py` is de gevraagde kleine regressieproef.

### Bewijs

Eigen testomgeving, Ahold Delhaize uit de broncache, Chromium en de testdienst. Het antwoord is geconstrueerd, met formules in
een alinea, tabelcellen, vette tekst en rond een link, naast gewone tabelrijen, `Omzet | winst`, `A|B`, `−5%` en `-4%`.

| Proef | Uitkomst |
|---|---|
| Startversie van de servercontrole: `Marge \| \|−3%`, `\|−3%`, `\|marge`, `gemiddelde\|` | Aanvaard; na herstel geweigerd |
| 17 juiste citaten, waaronder de hele rij, de hele formule en alle gewone gevallen | Voorvertoning aanvaardt alle |
| 21 onvolledige citaten: streep links, rechts of beide weg, of een halve langere formule | Voorvertoning en verzending weigeren alle; geen beurt erbij |
| 15 vaste selecties, zoals alleen `gemiddelde` of `−3%` | Steeds de hele formule; `−5%`, `110` en `winst` blijven zoals ze zijn |
| 225 verschillende citaten uit 400 willekeurige selecties | Alle aanvaard |
| Alle 12 zinnen uit de zinnenlijst | Alle aanvaard, formules heel |
| Rij, formule in de cel en formule in de alinea samen verstuurd | Aanvaard |
| Rij uit de zinnenlijst en *Vraag de tegenstem* op `gemiddelde`, verstuurd via het scherm | Aanvaard, met `\|marge − gemiddelde\|` |

`check.sh` (468 tests en typecontrole), `architectuur.sh` en `opslagcontrole.sh` slagen.

### Routes

- Voorvertoning en verzending delen `_staat_in`; beide beproefd.
- Eigen selectie, zinnenlijst en *Vraag de tegenstem*: beproefd.
- *Opnieuw proberen* stuurt de vastgelegde invoer opnieuw en toetst geen citaat. Niet gewijzigd, niet beproefd.

### Grenzen

- Staan de strepen los, zoals `| −4% |`, dan zijn ze niet te onderscheiden van een scheidingsteken. `−4%` alleen blijft citeerbaar.
- Staat er een letter of cijfer tegen de streep aan en staan er spaties binnen, zoals `2|a − b|`, dan herkent AIMM de formule
  niet als geheel. `2|a` wordt dan nog aanvaard; `2|−7%|` is wel beschermd.
- Uit `A|B` is `A` alleen niet meer te citeren, net als `B` al niet. Het scherm bood altijd al `A|B` aan.
- Een oud concept met een afgebroken formule vraagt om opnieuw te citeren. Opgeslagen vragen zijn niet aangepast.
