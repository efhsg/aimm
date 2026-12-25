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

<!-- promptmanager-loop-run-trace run=791 -->
## Runspoor AIMM #196

Dit runspoor vat het opgeslagen bewijs van AIMM #196 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #196
- Keten: `Implementation`
- Branch: `delivery/run-791-twee-aandelen-naast-elkaar` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `4e1049f2ae84`, spec `1c021eb05dff`

### Release

- Automatisch geaccepteerd op 2026-12-25 21:39:10 na een positieve acceptatieproef (item #13613) en het oordeel van de Supervisor (item #13614).
- Releasecommit: `b6ecca0840d4`
- Mergecommit: `1c048b826a34`
- Gedeployde commit: `1c048b826a34`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `4e1049f2ae84`, spec `1c021eb05dff`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `4e1049f2ae84`, spec `1c021eb05dff`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `4e1049f2ae84`, spec `1c021eb05dff`
- Eerdere controlerondes: 1

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `e9b2d6d494fc`, spec `1c021eb05dff`, bevindingen: 2
  - middel: Als de netto-omzet van het eerste boekjaar niet eenduidig vaststaat, negeert groeimaatstaf de opgeslagen uitsluiting in groei.buiten die de eigen kaart wel toont, waardoor in de browserproef Aholds groei van het bedrijfsresultaat over 2022–2025 op −6,0% uitkwam tegenover +6,7% over 2021–2025 zonder…
  - middel: De vergelijking maakt alleen het hoofdgetal aanklikbaar en toont andere uitkomsten als gewone tekst, waardoor bij Ahold en Walmart de gemiddelde kasrendementen van 6,2% en 1,3% geen eigen link naar de kaart met Herkomst hebben ondanks de belofte dat elk getal doorklikbaar is.
  - Tegelijk met de controles (item #13599): controles green in 58 s, review in 89 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `4e1049f2ae84`, spec `1c021eb05dff`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #13606): controles green in 60 s, review in 72 s

### Acceptatieproeven

- Versie `b6ecca0840d4`: AKKOORD

### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
