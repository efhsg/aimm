# Een rol zonder zichtbare naam of focuspunt wordt niet afgekeurd

## Symptoom

Een rolbestand waarvan de kop alleen spaties bevat, komt zonder naam in de keuzelijst
van [D2](../../features/.archive/d2-rollen-en-opdracht/spec.md). De belegger ziet dan
een keuze zonder naam en kan de verkeerde specialist kiezen. Een vet focuspunt van
alleen spaties geeft een leeg punt achter “Kijkt naar”.

De vijf geleverde rollen hebben dit niet. Het risico zit in een latere tekstwijziging.
D2 belooft dat zo'n wijziging geen code vraagt en dat een onvolledige rol de belegger
niet bereikt.

## Oorzaak en bronproef

[leesRol](../../../frontend/app/duidingsbestanden.ts) toetst of de naam en de focuspunten
bestaan, niet of ze zichtbare tekens bevatten. Proef op `b09d97f` met de echte
`leesDuiding` op een kopie van `duiding/`, telkens met één wijziging in `rollen/tegenstem.md`:

| Wijziging | Uitkomst nu | Gewenst |
|---|---|---|
| Kop is `#` met alleen spaties erachter | Geslaagd, met een rol zonder naam | Afgekeurd |
| Eerste focuspunt is `**  **` | Geslaagd, met een focuspunt van twee spaties | Afgekeurd |
| Kop is alleen `#` | Afgekeurd met bestand en reden | Afgekeurd |
| Geen wijziging | Geslaagd, vijf rollen | Geslaagd |

De review van AIMM #151 meldde het eerste geval als R1-F1. Het tweede heeft dezelfde oorzaak.

## Gewenst gedrag

De belegger ziet in de keuzelijst alleen rollen met een leesbare naam en leesbare focuspunten.

- Elke tekst die de keuzelijst uit een rol toont, bevat zichtbare tekens. Anders houdt
  de bestaande keuring de build tegen met het bestand en de reden, zoals bij de andere gebreken.
- Los dit op in de bestaande keuring. Geen nieuw mechanisme en geen wijziging van de
  rollen, het sjabloon of het scherm.
- De vijf rollen blijven slagen. De keuzelijst en elke opdracht blijven gelijk.

## Acceptatie

1. Herhaal de vier proeven uit de tabel. De eerste twee worden afgekeurd met het
   bestand en de reden. De laatste twee houden hun uitkomst.
2. Open Shell Amsterdam met de ongewijzigde `duiding/`. De keuzelijst toont dezelfde
   vijf rollen met dezelfde focuspunten. De opdracht voor de forensisch accountant
   is gelijk aan die van vóór het herstel.

De build is de controle. Een nieuwe automatische test is niet nodig volgens [CLAUDE.md](../../../CLAUDE.md#automatische-tests).
