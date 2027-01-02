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
| Adyen (gevolgd sinds na de spec) | 26.787.482.102 EUR | 26.896.278.562 EUR | 31.694.884, AFM 30-09-2026 |

Bij deze aandelen zijn rekenmodel, boekjaren, jaarcijfers en koers / winst na verversing gelijk.

## Twee besluiten van Erwin, 2 januari 2027

- **Betaalbedrijven als onderneming.** De industrie `Payments & Specialty Finance` krijgt het ondernemingsmodel, zoals
  `Conglomerates` een eigen regel heeft. Adyen is daarmee live ververst: koers / winst blijft 25,25 en de melding "geen passend
  rekenmodel" vervalt. De andere industrieën in `Investing, Lending & Payments` houden geen model. Of het model bij
  kredietverstrekkers in deze industrie past, zoals Affirm en ORIX, is niet onderzocht.
- **Wel in de lijst, zonder cijfers.** Een aandeel zonder passend rekenmodel komt in Mijn aandelen en in de CSV-import, met
  bezit en koers. De jaarcijfers ontbreken, met de reden. De toevoegroute is daarom niet gewijzigd.

Beide besluiten staan in de geaccepteerde spec.

## Eerste herstel: de aanname en waar zij besliste

De bouw nam aan dat een bedrag of keuze zonder haar bewijs verder mag: de bedrijfsgroep zonder haar bron, de indeling zonder
het oordeel van Normalisatie, het gewogen aantal zonder zijn afronding en het aantal uit de winst zonder zijn status. Dat besliste op
deze plaatsen: de ene tabel voor twee bronnen (R1-F5), de keuze van de eerdere indeling in de applicatie (R1-F3), het delen
van een levering vóór de modeltoets (R1-F1), het twee keer lezen van het gewogen aantal (R1-F2) en de 5%-toets van een oudere
AFM-melding (R1-F4 en R1-F6).

| Bevinding | Nu | Bewijs |
|---|---|---|
| R1-F1 | Zonder rekenmodel stopt de opvraag vóór een bestaande levering wordt gedeeld | GOOG toegevoegd naast GOOGL, met nagebootste groep `Banks`: geen jaarcijfers, reden zichtbaar. Met het echte antwoord: gedeeld |
| R1-F2 | Prijs gebruikt het gewogen aantal dat per boekjaar al is genormaliseerd, met zijn afronding | Netflix: 4.343.863.000 met marge 500, hetzelfde gegeven op beide plaatsen |
| R1-F3 | Normalisatie kiest met dezelfde regel en hetzelfde bewijs als Mijn aandelen | Ahold: verversing van 00:40:46 UTC mislukt na de indeling; de volgende, zonder bedrijfsgroep, gebruikt de indeling van 00:40:46 |
| R1-F4 | Een bovengrens kan een te hoge melding weerleggen, maar geen melding bevestigen. De afronding van het gewogen aantal telt ook mee | Test met bewezen winst (telt) en met een bovengrens (open) |
| R1-F5 | Elke bron heeft een eigen tabel met groepen | `Banks` uit FinanceDatabase geeft geen model |
| R1-F6 | De 5%-toets op winst ÷ winst per aandeel geldt ook voor banken en verzekeraars | Dezelfde test, met een bank |

**Behouden.** `scripts/vergelijk.sh a15626ec`, 20 ondernemingen: modellen, identificatie en bijlagen gelijk. Van de jaarcijfers wijzigt
alleen de toegevoegde afronding bij het gewogen aantal (HEIA, ASML, AAPL, GOOGL, NKE, GPC), naast versienummers. Ahold,
Sligro, Shell, ASR, NN en Adyen zijn live ververst en geven de bedragen uit de tabel hierboven; Netflix is gelijk. DIS, MU en MSFT
zijn na dit herstel niet opnieuw doorgerekend; hun uitkomst komt uit de eerste bouw. Dat geldt ook voor de schermproef.

## Tweede herstel: de aanname en waar zij besliste

De gedeelde aanname: wat ontbreekt, bewijst vanzelf iets. Een kwartaal zonder gewogen aantal gold als "geen nieuwer kwartaal" (R2-F1), een
aantal zonder `opgaven` als AFM-melding (R2-F2), een vermelding onder een andere naam als een andere instelling (R2-F3), en een
industrie gold zonder naar haar groep te kijken (R2-F4).

| Bevinding | Nu | Bewijs |
|---|---|---|
| R2-F1 | Het resultaat in de 10-Q's en 10-K's bepaalt de nieuwste periode. Ontbreekt daarover het gewogen aantal, dan is er geen controle en blijft de beurswaarde open | Alphabet uit de broncache zonder de cijfers over september 2026: voorheen 3.457.687.500.000 USD op het junicijfer, nu open met de reden; koers / winst blijft 26,02. Ongewijzigd telt Alphabet gewoon. De controle van alle 19 verschillende SEC-leveringen in de cache is gelijk |
| R2-F2 | Normalisatie haalt bij een oude reeks die niet opnieuw te verwerken is alleen weg wat uit Fundamentals kwam. Analyse herkent een AFM-aantal aan zijn bron | De 19 reeksen uit de live database met een vaste proefkoers: voorheen bij alle 19 een fout bij het openen van Prijs, nu koers en koers / winst bij alle 19. NFLX, BAC, GPC en TTE houden ook hun beurswaarde; bij de andere is zij open met de reden |
| R2-F3 | Ophalen levert elke vermelding die de naam of een ingevuld KvK-nummer deelt. Normalisatie beslist: het KvK-nummer, en de naam als een van beide er geen noemt | Ahold met een nagebootste melding van 30 december onder een nieuwe naam en zonder ISIN: beurswaarde open met die reden. Met het echte register weer 31.453.490.607 EUR |
| R2-F4 | De regel voor betaalbedrijven geldt alleen binnen `Investing, Lending & Payments` | Alle 25 groepen uit het huidige bestand geven het model uit de spec; `Banking` met deze industrie blijft bank, een onbekende groep krijgt geen model. Toevoegen, delen en verversen gebruiken dezelfde regel. Adyen live ververst: 26.896.278.562 EUR, koers / winst 25,25 |

**Extra gevonden: het AFM-register komt soms zonder ISIN's.** De bron levert wisselend 9,7 MB (volledig) en 3,2 MB (alle 4.273
vermeldingen, geen enkel ISIN); in één reeks van acht opvragen was het drie keer de kleine. AIMM las dat als "Het AFM-register noemt deze
onderneming niet", waardoor Adyen na een gewone verversing zijn beurswaarde verloor. Zo'n antwoord telt nu als onvolledig:
Ophalen vraagt tot vier keer, en daarna geldt de regel uit de spec voor een AFM die niet antwoordt. Daarna kwam Adyen wel goed door.

Een oudere reeks zonder gewogen aantal uit de verslagen laat de beurswaarde open bij DIS, ASML, MU, GOOGL, NKE en MSFT.
Dat speelt alleen zolang hun bronbestanden onleesbaar zijn; het controlecijfer van Fundamentals mag niet meer tellen.

## Derde herstel: de aanname en waar zij besliste

De aanname: Companyfacts bevat elk verslag dat AIMM kent. De lijst met indieningen in dezelfde levering kan een nieuwer 10-Q of 10-K
noemen. De tussentijdse winst keek al in die lijst, de controle van het aantal aandelen niet. Dat besliste op één plaats,
`met_gewogen_aantal`, voor alle drie de modellen: bij een gemist 10-Q telde een ouder kwartaal als controle, en zonder eerder kwartaal of
bij een gemist 10-K het jaarcijfer.

**Nu (R3-F1).** De nieuwste periode is de laatste uit de verslagfeiten én de lijst met indieningen (10-Q en 10-K). Eindigt een verslag
in de lijst meer dan acht dagen later, dan is er geen controle en blijft de conclusie die haar nodig heeft open, met de reden. Die
speling gold al voor de tussentijdse winst. Een ontbrekende of onleesbare lijst bewijst geen nieuwere periode; dan beslissen de feiten.

| Proef, koers 281,25 USD | Voorheen | Nu |
|---|---|---|
| Alphabet, volledige gegevens | 3.457.687.500.000 USD; koers / winst 26,02 | Gelijk |
| Alphabet, alleen het gewogen aantal over september weg (R2-F1) | Open | Open met de reden; koers / winst 26,02 |
| Alphabet, hele 10-Q over september weg uit Companyfacts (R3-F1) | Beurswaarde op het junicijfer | Open met de reden; koers / winst 26,02 |
| Alle 20 SEC-leveringen in de cache, ongewijzigd | – | Controle, beurswaarde en koers / winst gelijk bij 19; NextEra wijzigt terecht |
| Dezelfde 19 met een lijst, zonder hun nieuwste 10-Q of 10-K | Ouder kwartaal als controle, gezien bij GOOGL, MSFT, MU, NKE en BAC | Bij alle 19 geen controle |

**NextEra is een echt geval van deze fout.** In de levering van 22 december 2026 loopt Companyfacts tot en met maart, terwijl de lijst de
10-Q's over juni en september noemt. De beurswaarde steunde op het maartcijfer en is nu open; koers / winst blijft. NextEra wordt nu niet gevolgd.

De leveringen omvatten alle SEC-aandelen uit de bronproef, en ook AAPL, TRV en PGR. Is bewezen dat één soort aandelen uitstaat, zoals bij
NFLX, BAC en GPC, dan vraagt de beurswaarde deze controle niet en blijft zij staan.

**Routes.** Toevoegen, verversen, delen en hergebruik verwerken de levering met dezelfde regel; publicatiekeuze 186 verwerkt bestaande
reeksen opnieuw. Van een oude reeks met onleesbare bronbestanden telt alleen een controle met een verslagfeit. Geen van de 24 reeksen in de
live database heeft die, dus daar kan geen ouder gewogen aantal meetellen.

## Samenvoeging met main (`ccdc9d3a`)

Main bracht **Portefeuille bijwerken**: de exports van DEGIRO en ING in één keer verwerken. Alleen `README.md` gaf een conflict. De nieuwe
alinea over Portefeuille bijwerken staat er nu in, gevolgd door de tekst van deze stap over FinanceDatabase. De oude zin over `GicSector` en
`GicIndustry` uit het EODHD-bestand is vervallen, omdat hij niet meer klopt.

De andere gedeelde bestanden (`app.py`, `normalisatie/__init__.py`, `analyse/__init__.py`, `page.tsx`, `design.md`) zijn automatisch samengevoegd
en nagelezen: de code van main raakt de indeling, het aantal aandelen en het ophalen van bronnen niet, en noemt Fundamentals nergens.

Gedraaid op het samengevoegde resultaat: `test_bijwerken`, `test_bronimport`, `test_aandelen` en `test_bronlevering` (43 geslaagd),
`architectuur.sh` (geen schendingen) en de frontendtypes (geslaagd). De volledige suite, de live verversingen en de schermproef zijn in deze stap niet herhaald.

## Invoer, route en uitkomst

**Voor en na, 17 gevolgde aandelen (eerste bouw).** De actuele leveringen, koersen en rente van de live database (alleen gelezen) zijn
doorgerekend met `af6ed2a3` en met de werkmap. Zoeken en ID Mapping waren live, FinanceDatabase en de AFM volledige
downloads van 1 en 2 januari 2027. Zie de tabel hierboven.

**`scripts/vergelijk.sh af6ed2a3`** (eerste bouw) op `loop-65`: 20 ondernemingen. De verschillen in jaarcijfers en analyse betreffen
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
| 7 Geen bedrijfsgroep (nagebootst) | Verversen lukt met waarschuwing en de eerdere indeling met haar eigen datum. Wolters Kluwer toegevoegd via de gewone route, zonder eerdere indeling: in de lijst met koers, zonder jaarcijfers, met "Zonder bedrijfsgroep kan AIMM geen rekenmodel kiezen" |
| 8 ASR | Verzekeraar; 16,75 mld EUR; koers / boekwaarde minstens 1,95 |

**Scherm.** Mijn aandelen en de uitgeklapte herkomsttabel lopen op 1440 en 360 px niet over.

**Controles op de eindversie.** `check.sh`: 608 tests en de frontendtypes geslaagd. `architectuur.sh`: geen schendingen.
`opslagcontrole.sh`: 44 van 44 leveringen. Alle drie zijn na het derde herstel gedraaid. De overgangsproef van CIK naar LEI geeft bij elke stap de uitkomst uit de README;
haar nagebootste bronnen zijn aangepast. Zij is na het tweede herstel voor het laatst gedraaid, de schermproef
na de eerste bouw.

## Tests en scripts

- Nieuw, als gevallen in bestaande tests: meer soorten en een oude melding bij de AFM, geen bedrijfsgroep met en zonder eerdere
  indeling en na een mislukte verversing, een bestaande levering zonder rekenmodel, tegenstrijdige rekenmodellen, uitval van FinanceDatabase en AFM, en valuta over boekjaren heen.
- Nieuw bij het tweede herstel: een ontbrekend gewogen aantal over de nieuwste periode, een oude reeks met een aantal uit Fundamentals, een
  naamswijziging en een onvolledig register bij de AFM, en de regel op industrie binnen haar groep.
- Bij het derde herstel: één geval erbij in de test op het gewogen aantal, waarin alleen de lijst het nieuwste 10-Q noemt.
- Vervallen: de test op bedragen uit Fundamentals met haar bestand `AD.AS-2026-12-14.json`.
- `vergelijk.py` speelt de volgorde van ophalen niet meer na; het vergelijkt identificatie, jaarcijfers, analyse en bijlagen.

## Grenzen en restrisico's

- Na livegang blijft de beurswaarde van Ahold, Sligro, Shell, ASR, NN en Adyen open tot ieder aandeel één keer is ververst.
  Het scherm zegt dat.
- Loopt Companyfacts achter op een nieuw 10-Q of 10-K, dan blijft de beurswaarde open waar zij de controle nodig heeft, tot een verversing
  het gewogen aantal wel bevat.
- De AFM telt uitgegeven aandelen. Ingekochte aandelen kunnen meetellen, dus de beurswaarde kan te hoog zijn. Herkomst zegt dat.
- FinanceDatabase en de AFM leveren alleen hun hele bestand (20 en 10 MB) en dat komt bij elke verversing opnieuw binnen, bij een onvolledig AFM-antwoord meer dan eens.
- FinanceDatabase wordt door vrijwilligers onderhouden. Een gewijzigde groep kan een rekenmodel wijzigen of een verversing
  stoppen; bij uitval of een lege groep geldt de eerdere indeling.
- Het huidige bestand noemt anders dan in de bronproef wel een groep voor MFE en Avantium.

Er is geen architectuurconflict.
