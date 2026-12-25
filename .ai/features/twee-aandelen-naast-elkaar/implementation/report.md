# Bouwverslag: twee aandelen naast elkaar

## Resultaat

**Vergelijk met…** in de kop van een aandeel opent een eigen adres (`/?vergelijk=<id>&met=<id>`) met één tabel en
twee kolommen. De tabel leest de opgeslagen uitkomsten van beide aandelen. Elk getal staat bij zijn voorbehoud. De hele
cel is één link naar de kaart met de herkomst, die daar openstaat.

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

Na het herstel hieronder zijn opnieuw gedraaid: de vijf paren, doorklikken, de breedte op 375 px, de typecontrole en de
webbuild. De vergelijking van de eigen pagina's met de vorige versie is niet herhaald. Daar is alleen de regel over
uitgesloten jaren naar een gedeelde functie verplaatst; de tekst is in de proef gelijk gebleven.

De typecontrole en de webbuild slagen op de laatste versie. `check.sh`, `architectuur.sh` en `opslagcontrole.sh` zijn in
deze stap niet gedraaid. Er is geen automatische test toegevoegd.

## Herstel van R1-F1 en R1-F2

Gedeelde aanname: de vergelijking koos zelf welk deel van de kaart ertoe doet. Wat daarbuiten viel, verloor zijn reden of
zijn weg naar de herkomst.

- **R1-F1.** `groeimaatstaf` sloeg de opgeslagen lijst `groei.buiten` over, ook als er helemaal geen vergelijkbare periode
  is. Kaart en vergelijking lezen haar nu via dezelfde functie `buitenPeriode`.
- **R1-F2.** De link zat alleen om het hoofdgetal. Dat raakte niet alleen het gemiddelde kasrendement, maar ook de
  jaarbedragen bij groei, het rendement op de koers en bedragen in een voorbehoud, zoals "boekwaarde hoogstens 49.698
  miljoen EUR". De link omvat nu de hele cel, zonder regel per soort getal.

| Proef | Uitkomst |
| --- | --- |
| Klik op 6,2% (Ahold Delhaize) en 1,3% (Walmart) | Elk opent de prijsbedragen van het eigen aandeel, in beeld, open en met Herkomst. |
| Alle maatstafcellen van de vijf paren | Geen getal buiten een link en geen link in een link. |
| Ahold Delhaize met open netto-omzet over 2021 | Bedrijfsresultaat −6,0% over 2022–2025, met direct daaronder "2021 · niet in deze vergelijking, de netto-omzet is open" en de reden. De eigen kaart toont dezelfde zin. |

Voor de laatste proef is in het opgeslagen antwoord de netto-omzet over 2021 leeggemaakt en de groei met de bestaande
rekenmodule opnieuw bepaald, alleen in de proefbrowser. De winst per aandeel bleef daarin leeg, omdat haar invoer niet in
dat antwoord zit.

## Gewijzigd op de bestaande pagina

Op de rendementskaart is "of vergelijkbaar bedrijf" vervallen uit de zin over wat nog ontbreekt om het rendement tegen af
te zetten. Die vergelijking bestaat nu.

## Grenzen en resterende risico's

- Bij Disney noemt het voorbehoud bij het rendement ook 2019 en 2021, buiten de vijf getoonde jaren. Dat komt uit Analyse
  en was al vastgelegd in commit `e337d4b`. De vergelijking neemt de zin ongewijzigd over.
- Bij ING en ABN AMRO blijft koers / boekwaarde open, bij ABN AMRO ook koers / winst. De reden staat erbij, net als op de
  eigen pagina.
- Een schermlezer leest de hele cel als één linktekst. Losse links per getal zouden tot tien tabstops per cel geven.
- De telefoonproef is gedaan in een browser met een smal venster, niet op een toestel.
