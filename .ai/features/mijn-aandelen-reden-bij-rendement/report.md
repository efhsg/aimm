# Verslag Mijn aandelen: de reden bij het rendement

## Resultaat

Onder het gemiddelde rendement staat hoogstens één regel met wat de belegger moet weten voor hij vergelijkt. Bij Shell is dat “Met deelnemingen 12,4%”,
bij Bank of America in oranje “Rendement op eigen vermogen”. Geen getal is nog oranje en er is geen sterretje. Achter ⋮ staat per boekjaar het
rendement zonder en met deelnemingen. Onder de lijst staat de uitleg ingeklapt.

## Keuzes

- **Analyse beslist.** `kwaliteit` in [analyse](../../../backend/aimm/analyse/__init__.py) levert de regel, het gewicht en het tweede gemiddelde. `vergelijk_maten` bepaalt
  eenmaal over de hele lijst welke maat de gewone is. Regel, sorteergroep en uitleg lezen die indeling; de telling in Rapportage is weg.
- **Applicatie en Opslag.** `lees_standen` brengt de indicatoren bijeen, op naam met de Nederlandse sortering van PostgreSQL. Alleen deze opvraag gebruikt die volgorde.
- **Bedrag en bewijs.** Het bedrag is `winstposten.deelnemingen`, dat Verdienkracht al bewaart, met zijn teken in de winst. Het bewijs van uitsluiting is het bestaande `_zonder_deelnemingen`.
- **Geen nieuwe analyseversie.** De uitkomst van Verdienkracht is ongewijzigd. Het korte deel voor de lijst maakt de API bij elke start opnieuw.
- **Korte namen.** Is de bank de gewone maat, dan heet de afwijkende “Rendement op kapitaal (ROCE)”; “Rendement op aangewend kapitaal” past niet op één regel. Bij een verzekeraar is het “Groepsrendement”.

## Afwijking van de acceptatietest

Punt 6 verwacht bij een lijst met alleen Ahold Delhaize en Bank of America dat de bank de afwijkende maat is, omdat Ahold op naam eerst zou staan. In de live app
heet het aandeel “Koninklijke Ahold Delhaize NV”, en dat komt ná Bank of America. Volgens de afspraak “het eerste aandeel op naam” is de bank daar dus de gewone maat
en krijgt Ahold in oranje “Rendement op kapitaal (ROCE)”. Dat volgt de afspraak en is dezelfde indeling als vóór deze stap. De regel zelf is bewezen met Airbus en Bank of America:
de bank is eerder toegevoegd, Airbus staat op naam eerst, en de bank is de afwijkende maat in regel, groep en uitleg, ook na filteren op de bank.

## Bewijs

Op 29 december 2026 in de testomgeving, met de twaalf aandelen uit de spec en Airbus uit de gedeelde broncache.

| Proef | Uitkomst |
|---|---|
| Lijst, 1280 × 800 | Alle twaalf gemiddelden en regels als in de spec. Rij met regel 58 px, zonder 44 px, geen schuifbalk opzij. De langste regel past met 8 px over |
| ⋮ bij Shell en TotalEnergies | Alle jaarwaarden en gemiddelden uit de bronproef, ook 22,5% tegenover 23,5% in 2022 |
| ⋮ bij Nike en Ahold Delhaize | Geen tabel, tekst als voorheen |
| Sorteren op rendement | Van hoog naar laag op het oorspronkelijke gemiddelde, Bank of America onder “Andere maat” |
| 375 × 812 en Per sector | Regel rechts onder de boekjaren, blok ongeveer 20 px hoger, geen schuifbalk opzij |
| Airbus, 2021–2022 | 8,5%, “Met deelnemingen 8,7%”; met een signaal onder de naam blijft de rij 58 px |
| Walt Disney zonder bewijs voor 2025 | “Deels zonder deelnemingen”; achter ⋮ 2022–2024 en 2026; 5,7% blijft, geen tabel |
| Walt Disney zonder bedrag voor 2025 | “Zonder deelnemingen”, geldt voor alle jaren; 5,7% blijft, geen tabel |
| Genuine Parts, deels afgeleid met een open jaar ertussen | “Deels afgeleid volgens AIMM” |
| Nike met een overgang 2023–2024 | “Met voorbehoud” in oranje |
| Shell met een ongecontroleerde herziening | “Met voorbehoud” in oranje; achter ⋮ alle redenen en de tabel met 12,4% |
| Verdienkracht bij Shell | 9,5% over 2025 met hetzelfde voorbehoud |
| Snelheid, dertien aandelen | De standen kwamen op een drukke machine in 155 tot 380 ms in de browser |

De bewerkte gevallen zijn gemaakt in een kopie van de testdatabase, die daarna is teruggezet. Een test in `test_verdienkracht.py` bewaakt dat het tweede gemiddelde
er alleen staat als elk meegeteld jaar bewijs én bedrag heeft: een onterecht getal zou op het scherm niet opvallen.

## Grenzen

- De vergelijking van twee aandelen is niet op het scherm nagelopen; haar code en gegevens zijn niet gewijzigd.
- Per meegeteld jaar zonder bevestigd bedrag vervalt het tweede gemiddelde in zijn geheel, ook als het verslag het bedrag wel noemt maar Verdienkracht het niet kon bevestigen.
