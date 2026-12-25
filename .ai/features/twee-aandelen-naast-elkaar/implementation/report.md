# Bouwverslag: twee aandelen naast elkaar

## Resultaat

**Vergelijk met…** in de kop van een aandeel opent een eigen adres (`/?vergelijk=<id>&met=<id>`) met één tabel en
twee kolommen. De tabel leest de opgeslagen uitkomsten van beide aandelen. Elk getal staat bij zijn voorbehoud en linkt
naar de kaart met de herkomst, die daar openstaat.

Alleen Rapportage is gewijzigd:

- `vergelijking.tsx` en `vergelijkkeuze.tsx` zijn nieuw.
- De inhoud van een tegel (getal, periode, vergelijking, status) staat los van haar vorm. Tegel en vergelijking gebruiken
  dezelfde functies in `kerncijfers.tsx`, `groei.tsx`, `prijs.tsx` en `boekwaarde.tsx`.
- `docs/ontwerp/design.md` heeft een sectie Vergelijking.

## Invoer

De opgeslagen leveringen van tien aandelen in de testomgeving van deze worktree: Ahold Delhaize, Walmart, Shell,
TotalEnergies, ING, ABN AMRO, NN, Progressive, Disney en Airbus. Koersen van 24 december 2026, opgehaald met de gewone
knoproute van **Prijs**.

## Proeven

| Proef | Uitkomst |
| --- | --- |
| Ahold Delhaize en Walmart | Kas per winst 92,9% en 73,6%, gelijk aan de bronproef. Beide einddatums en de zin over IFRS en US GAAP staan er. |
| Shell en TotalEnergies | 105,0% en 112,1%, met de reden waarom de conclusie bij TotalEnergies open blijft. Beide voorbehouden over deelnemingen staan er. Shell: winst per aandeel +16,7%, groepswinst −12,2%. |
| ING en ABN AMRO | Kostenratio 54,6% en 64,4%, rendement vóór belasting 17,9% en 11,6%. Geen marge of kasrendement. |
| Ahold Delhaize en ING | Geen tabel, wel de reden en de keuze voor een ander aandeel. |
| Prijsrijen tegenover het eigen tabblad | Gelijk: Ahold 14,6, ≈ 15,5 en 7,5%; Walmart 45,7, ≈ 60,9 en 1,4%. Zelfde koersdatum. |
| Telefoon, 375 px breed | Geen horizontale overloop. Cellen onder elkaar, elk met de bedrijfsnaam. |
| NN–Progressive, Disney–Airbus | Waarden, grenzen en redenen staan er. |
| Openen | Alleen leesverzoeken. Zonder opgeslagen prijs staat er "Open eerst Prijs" en blijven kwaliteit en groei staan. |
| Nagebootst: geen jaarcijfers, mislukte verversing, nieuw jaarverslag | De melding staat bij het juiste bedrijf. |
| Doorklikken en terug | De kaart staat in beeld met open bedragen. De terugknop werkt. |
| Eigen pagina's, vóór en na | Tekst en cijferpakket van beide tabbladen van alle tien aandelen vergeleken met de vorige versie. Verschil: de nieuwe keuzelijst en de zin hieronder. Daarna zijn alleen het moment van scrollen en de ruimte boven een kaart nog aangepast. |

De typecontrole en de webbuild slagen op de laatste versie. `check.sh`, `architectuur.sh` en `opslagcontrole.sh` zijn in
deze stap niet gedraaid. Er is geen automatische test toegevoegd.

## Gewijzigd op de bestaande pagina

Op de rendementskaart is "of vergelijkbaar bedrijf" vervallen uit de zin over wat nog ontbreekt om het rendement tegen af
te zetten. Die vergelijking bestaat nu.

## Grenzen en resterende risico's

- Bij Disney noemt het voorbehoud bij het rendement ook 2019 en 2021, buiten de vijf getoonde jaren. Dat komt uit Analyse
  en was al vastgelegd in commit `e337d4b`. De vergelijking neemt de zin ongewijzigd over.
- Bij ING en ABN AMRO blijft koers / boekwaarde open, bij ABN AMRO ook koers / winst. De reden staat erbij, net als op de
  eigen pagina.
- De telefoonproef is gedaan in een browser met een smal venster, niet op een toestel.
