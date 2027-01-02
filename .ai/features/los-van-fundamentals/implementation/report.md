# Verslag: AIMM zonder EODHD Fundamentals

## Resultaat

AIMM vraagt Fundamentals niet meer op. De notering komt uit Zoeken en ID Mapping van EODHD, sector en rekenmodel uit
FinanceDatabase, het aantal aandelen uit XBRL en anders uit het AFM-register. Controlecijfers en verslaggevingsvaluta
komen uit de jaarverslagen zelf.

| Aandeel | Beurswaarde vóór | Beurswaarde na | Aantal na |
|---|---|---|---|
| Ahold Delhaize | 31.786.366.884 EUR | 31.453.490.607 EUR | 863.869.558, AFM 29-12-2026 |
| Sligro | 414.198.229 EUR | 398.120.698 EUR | 42.308.257, AFM |
| Shell | 263.459.654.374 EUR | 269.630.153.762 EUR | 5.729.497.530, AFM 30-09-2026 |
| ASR | open | 16.750.127.297 EUR | 201.954.754, AFM 28-07-2026 |
| NN (gevolgd sinds na de spec) | open | 22.019.030.000 EUR | 258.500.000, AFM 10-12-2026 |
| Samsung | open | open, met de reden van de AFM | geen |
| NFLX, DIS, ASML, BAC, MU, GOOGL, NKE, GPC, TTE, MSFT | – | gelijk | gelijk |
| **Adyen (gevolgd sinds na de spec)** | 26.787.482.102 EUR | **open; verversen stopt** | geen |

Bij alle gevolgde aandelen behalve Adyen zijn rekenmodel, boekjaren, jaarcijfers en koers / winst na verversing gelijk.

## Vraag aan de eigenaar: Adyen

FinanceDatabase deelt Adyen in bij `Investing, Lending & Payments`. De spec geeft die groep geen rekenmodel
("geen, zoals nu"). Voor Adyen was dat niet zo: EODHD noemde `Commercial & Professional Services`, dus het model was
onderneming. Gevolg, met de echte bronnen nagegaan:

- Verversen stopt met "Geen passend rekenmodel voor deze bedrijfsgroep (Investing, Lending & Payments)". De opgeslagen
  jaarcijfers en koers / winst (25,2) blijven staan, met de oude indeling van EODHD.
- De beurswaarde wordt open. De reden raadt aan te verversen, wat bij Adyen nu niet kan.

De eenvoudigste remedie is één regel in de tabel van de spec: de industrie `Payments & Specialty Finance` (1.219 regels)
krijgt het model onderneming. Die industrie bevat ook andere financiers; of het model daar past, is niet onderzocht.
Ik heb de spec gevolgd en dit niet gebouwd.

## Invoer, route en uitkomst

**Voor en na, 17 gevolgde aandelen.** De actuele leveringen, koersen en rente van de live database (alleen gelezen) zijn
doorgerekend met `af6ed2a3` en met de werkmap. Zoeken en ID Mapping waren live, FinanceDatabase en de AFM volledige
downloads van 1 en 2 januari 2027. Zie de tabel hierboven.

**`scripts/vergelijk.sh af6ed2a3`** op `loop-65`: 20 ondernemingen. De verschillen in jaarcijfers en analyse betreffen
alleen het aantal aandelen met zijn herkomst, ophaaldata, versienummers, het nieuwe veld voor de waarschuwing en de
verplaatste tabelregel voor het verwaterde aantal. Eén bronlabel verloor het woord EODHD.

**Acceptatieproeven**, in de eigen testomgeving, met de gewone route van de app:

| Proef | Uitkomst |
|---|---|
| 1 Ahold verversen | Geen opvraag van Fundamentals; 31,45 mld EUR bij 36,41 EUR; Herkomst noemt AFM, datum, aantal en ingekochte aandelen. De eerste poging mislukte doordat het ESEF-register niet bereikbaar was; de oude cijfers bleven staan |
| 2 Genuine Parts | 16.073.643.274 USD, gelijk; Herkomst noemt het gewogen verwaterde aantal uit 10-Q en 10-K |
| 3 Samsung | Omzet 2020–2025 in KRW, 2025: 333.605.938 mln; met een nagebootst USD-feit 234.622 mln USD over 2025 |
| 4 Twee soorten bij de AFM (nagebootst) | Beurswaarde open met die reden; zes boekjaren en koers / winst 14,6 blijven |
| 5 AFM antwoordt niet (nagebootst) | Zelfde beurswaarde, met de ophaaldatum van proef 1 |
| 6 Oude levering van Netflix | 10 boekjaren, koers / winst 24,64 en beurswaarde gelijk; de lijst noemt EODHD bij de indeling |
| 7 Geen bedrijfsgroep (nagebootst) | Verversen lukt met waarschuwing en de eerdere indeling met haar eigen datum. Toevoegen zonder eerdere indeling stopt met de reden; dat laatste is alleen in de databasetest getoetst |
| 8 ASR | Verzekeraar; 16,75 mld EUR; koers / boekwaarde minstens 1,95 |

**Scherm.** Mijn aandelen en de uitgeklapte herkomsttabel lopen op 1440 en 360 px niet over.

**Controles op de eindversie.** `check.sh`: 594 tests en de frontendtypes geslaagd. `architectuur.sh`: geen schendingen.
`opslagcontrole.sh`: 42 van 42 leveringen. De overgangsproef van CIK naar LEI geeft bij elke stap de uitkomst uit de README;
haar nagebootste bronnen zijn aangepast.

## Tests en scripts

- Nieuw, als gevallen in bestaande tests: meer soorten en een oude melding bij de AFM, geen bedrijfsgroep met en zonder eerdere
  indeling, tegenstrijdige rekenmodellen, uitval van FinanceDatabase en AFM, en valuta over boekjaren heen.
- Vervallen: de test op bedragen uit Fundamentals met haar bestand `AD.AS-2026-12-14.json`.
- `vergelijk.py` speelt de volgorde van ophalen niet meer na; het vergelijkt identificatie, jaarcijfers, analyse en bijlagen.

## Grenzen en restrisico's

- Na livegang blijft de beurswaarde van Ahold, Sligro, Shell, ASR en NN open tot ieder aandeel één keer is ververst.
  Het scherm zegt dat.
- De AFM telt uitgegeven aandelen. Ingekochte aandelen kunnen meetellen, dus de beurswaarde kan te hoog zijn. Herkomst zegt dat.
- FinanceDatabase en de AFM leveren alleen hun hele bestand (20 en 10 MB) en dat komt bij elke verversing opnieuw binnen.
- FinanceDatabase wordt door vrijwilligers onderhouden. Een gewijzigde groep kan een rekenmodel wijzigen of een verversing
  stoppen; bij uitval of een lege groep geldt de eerdere indeling.
- Het huidige bestand noemt anders dan in de bronproef wel een groep voor MFE en Avantium.

Er is geen architectuurconflict.
