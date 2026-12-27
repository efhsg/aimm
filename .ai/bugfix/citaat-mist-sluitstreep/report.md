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
