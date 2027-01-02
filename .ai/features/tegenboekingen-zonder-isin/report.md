# Verslag: tegenboekingen zonder ISIN bij ING

## Resultaat

Bij **CSV importeren → ING** kiest de belegger nu ook bij een onbekende geldmutatie het aandeel. Is het bewijs
compleet, dan staan de twee beleggingsregels en hun twee geldregels onder **Al verwerkt**, zonder boeking. De details
noemen het opheffende bedrag, het gekozen aandeel, dat de export geen ISIN noemt, en de vindplaats van alle vier de
regels. **Ander aandeel kiezen** blijft daar ook na bevestiging beschikbaar, zonder de bestanden opnieuw te kiezen.

## Oorzaak

Eén aanname hield geen stand: een geldmutatie is één bronregel die zelf haar aandeel noemt. Zij besliste op vier plekken.

- De ING-lezer gaf de Waarde van een onbekende beleggingsregel alleen als component door. Het scherm toonde ‘Niet te lezen’.
- Analyse liet bij een onbekende regel geen aandeelkeuze toe, en na bevestiging geen herziening.
- De herkenning eiste een ISIN uit de bron en vergeleek losse regels. Twee lege omschrijvingen golden als gelijk.
- De geldkant viel als algemene geldbeweging buiten de selectie, ook als zij bij een onbekende mutatie hoorde.

## Keuzes

- [tegenboeking.py](../../../backend/aimm/analyse/tegenboeking.py) weegt al het bewijs, voor DEGIRO en ING met dezelfde
  regel. Een mutatie is bij DEGIRO één regel en bij ING een beleggingsregel met de geldregels van hetzelfde nummer.
  Een paar sluit alleen als twee bewezen mutaties elkaars enige mogelijke partner zijn.
- [bronimport.py](../../../backend/aimm/analyse/bronimport.py) verwerkt die uitkomst. Elke import beoordeelt opnieuw,
  ook met eerder bewaarde geldregels. Zo sluit of heropent later bewijs het paar.
- Een geldregel met het nummer van een open onbekende beleggingsregel staat nu ook open en verwijst daarnaar, ook zonder
  mogelijke partner. Eerder stond daar ten onrechte dat zij bij de rekening als geheel hoort.
- Een geldregel die een al verwerkte ISIN-wissel tegenspreekt, houdt haar bestaande vraag. Het paar blijft dan open.
- Opslag en het scherm zijn niet gewijzigd.

## Bewijs

Fictieve waarden in de bewezen ING-kolommen, door de echte lezer en `importvoorstel`. Bevestigen is nagebootst door de
regels uit het opslagplan bij de volgende controle aan te bieden. Geen enkele stap maakt een boeking.

| Proef | Uitkomst |
|---|---|
| +12 en −12 EUR met beide geldregels, geen aandeel gekozen | Vier regels open |
| Zelfde klasse bij beide, ook met Notabedrag 12 of Notabedrag en Orderbedrag 12 | Vier verklaard |
| Herimport, ook omgekeerd, gedeeltelijk en zonder bestanden | Vier verklaard, niets te wijzigen |
| Eén geldkant ontbreekt, later alleen die geldregel aangeboden | Eerst drie open, daarna vier verklaard |
| Extra geldregel −12 EUR, meteen of na bevestiging | Alle vijf regels, dus drie mutaties, open |
| 1,80 EUR Belasting bij +12 EUR in beide exports | Vier open |
| Notabedrag 13, Orderbedrag 0, ander geldbedrag, andere geldomschrijving, twee geldregels met één nummer | Open |
| Klasse A en klasse C | Vier open |
| Paar op A, één beleggingsregel herzien naar C, daarna herimport | Vier open, keuze blijft; terug naar A sluit weer |
| Derde mutatie van klasse C met hetzelfde bedrag | Paar van klasse A blijft verklaard |
| DEGIRO met twee lege omschrijvingen | Beide open |
| DEGIRO met omschrijving en een gelijk dividend | Paar verklaard, dividend eenmaal |

`test_zonder_isin_vervalt_een_tegenboeking_alleen_met_volledig_bewijs` bewaakt de kern en de bestaande DEGIRO-test ook
de lege omschrijving. Alle tests in `test_bronimport.py` en `scripts/architectuur.sh` slagen.

## Grenzen

- De echte exports, PostgreSQL en het scherm in een browser zijn in deze stap niet gebruikt.
- Een Notabedrag of Orderbedrag van 0 naast een Waarde geldt als afwijkend en houdt het paar open.
- Levert ING dezelfde geldregel later met andere inhoud, dan staan er twee geldregels bij één nummer en gaat het paar
  open. Bij een geldregel die AIMM als algemene geldbeweging leest, kan de belegger niet aangeven welke versie geldt.
- Beleggingsregels die vóór deze versie open zijn bewaard, doen mee, maar tonen in de lijst ‘Niet te lezen’ als bedrag
  tot de export opnieuw is aangeboden. De Waarde staat wel in de details.
