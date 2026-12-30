# Winst en kas op het cijfercontract · verslag

## Resultaat

De kaarten **Winst en kas** en **Brug van winst naar kas** lezen elk cijfer uit de analyse-uitkomst, met naam, formule, status, conclusie, reden,
voorbehoud en bron. Kaart, grafiek, pakkettekst, cijferlijst en openingsvraag gebruiken datzelfde cijfer. Vergeleken met de startversie (`b2682ab`)
houdt bij twaalf aandelen elk bestaand cijfer zijn bedrag, grens, status en schattingsmerk.

- **Open brugposten hebben een reden**, ook de 36 uit de bronproef. Zij staat onder "Herkomst" bij het streepje op de kaart, onder "Open posten"
  in de pakkettekst en vooraan in de cijferlijst.
- **De pakkettekst zegt waarom een bedrag van Winst en kas openblijft**, onder "Open bedragen". Bij ASML zijn dat de leasebetaling en de betaalde rente.
- **De cijferlijst noemt de conclusies, periodetotalen en percentages** die alleen op de kaart stonden; zie [Toevoegingen](#toevoegingen).

De proef legde geen verschil bloot tussen het getal op de ene en de andere plek.

## Herstel na de review

De gedeelde aanname was: *Rapportage kan uit teken, veldnaam of losse kasvelden afleiden hoe Analyse rekende, en elk cijfer heeft een plek op de kaart.*
Zij besliste op deze plekken en doet dat daar niet meer:

| Bevinding | Waar de aanname besliste | Nu |
|---|---|---|
| R1-F1 | De cijferlijst las van elk cijfer het kaartelement. Een open leasetotaal zonder balk en een nulsaldo van "Overige posten" hadden er geen, en het hele pakket brak af | De lijst volgt alleen uit de uitkomst. Het open totaal is aan te wijzen in de zin zonder balk, het nulsaldo bij het jaartal |
| R1-F2 | `kaskaart.py` schreef de formule van een percentage los van de berekening in `kerncijfers.py` | `kerncijfers.py` levert bij de verdeling het teken en de noemer; formule en gebruikte bedragen volgen daaruit |
| R1-F3 | De kaart bepaalde uit het teken wat is opgeteld, wat samen 100 is en welke brugposten plus of min zijn, en schreef zelf wat niet meetelt | Analyse levert `samenstelling`, per som de gebruikte posten, en de uitleg |
| R1-F4 | De kaart koos `winstbron`, las bronposten en uitleg uit losse kasvelden en maakte een postnaam uit het begrip. `brugkaart.py` ontleedde de ESEF-referentie | Elk jaarbedrag draagt zijn verslag, posten en uitleg. Normalisatie legt bij de brug de naam van het gebruikte verslag vast. Een ontbrekende naam heet "Onbenoemd bedrag" |
| R1-F5 | "Overige posten" had per jaar geen berekening, en de plussen en minnen noemden hun posten niet | Elk jaarbedrag verwijst naar de posten die dat jaar meetellen. In de plussen en minnen staat "Overige posten (10), gesaldeerd" |

De formules in de cijferlijst:

| Cijfer | Formule | Bedragen, miljoen EUR |
|---|---|---|
| Ahold Delhaize 2021–2025, deel saldo van rente en dividend 1,065% | − saldo van rente en dividend ÷ operationele kasstroom × 100% | −333 en 31.257 |
| ASML 2024–2025, saldo van rente en dividend 2,041% opgeteld | saldo van rente en dividend ÷ (operationele kasstroom + saldo van rente en dividend) × 100% | 545,9 en 26.196,2 |

**Gevolg buiten deze kaarten.** `PUBLICATIEKEUZE` gaat van 165 naar 166, omdat opgeslagen jaarcijfers de naam van het brugverslag nog niet hebben. AIMM
verwerkt elke levering daardoor eenmaal opnieuw uit de broncache, zonder bronvraag. Bij de twaalf aandelen veranderde alleen die naam (en het versienummer).
Zonder vastgelegde naam noemt de reden de bronreferentie.

## Hoe het werkt

- [kaskaart.py](../../../backend/aimm/analyse/kaskaart.py) en [brugkaart.py](../../../backend/aimm/analyse/brugkaart.py) zetten de bestaande uitkomsten
  in de vorm van [cijfer.py](../../../backend/aimm/analyse/cijfer.py). De bedragen en hun samenstelling komen uit `kerncijfers.py` en `kasbrug.py`. Analyse kiest nu ook de conclusie van de brug
  (minder, meer of evenveel) en de woorden van Winst en kas.
- De kaarten kiezen opmaak, volgorde, grafiekvorm en afronding, en groeperen jaren met dezelfde reden.
- **De vorm heeft vier nieuwe velden.** `kort` is de uitkomst of het voorbehoud in enkele woorden, `inbegrepen` zegt in welk ander bedrag een post al
  zit, `buiten` wijst aan wat niet in de waarde telt en `vergelijking` bevat wat de vergelijking met andere jaren begrenst.
- `herkomst` mag ook een `pad` zijn naar de herkomst die al in de jaarcijfers staat. Bij een jaarbedrag van Winst en kas staan daarnaast `verslag`, `posten`
  en `uitleg`, voor de bronregels onder Bekijk bedragen.
- Analyseversie 51: Verdienkracht wordt opnieuw berekend. Een ouder gesprek krijgt de bestaande melding; Prijs blijft leesbaar vanaf versie 50.
- Beide bestanden zijn uit `nog_zelf` in [regels.toml](../../../scripts/architectuur/regels.toml) gehaald. Verder is daar niets gewijzigd. Het bestand is
  beschermd; de spec vraagt hiervoor een besluit van de eigenaar.

## De 36 open posten

De reden luidt: "Het … noemt deze post voor dit jaar niet afzonderlijk in de brug. De brug sluit zonder deze post." Het genoemde verslag is dat
waaruit AIMM de brug van dat jaar leest. In al deze jaren tellen de wel genoemde posten exact op tot het verschil.

| Onderneming | Gebruikt verslag | Open posten en jaren |
|---|---|---|
| ASML (14) | jaarverslag over 2023 | Impairment And Loss On Disposal, Undistributed Profits Of Associates: 2021 |
| | jaarverslag over 2024 | dezelfde twee en Disposal Of Investments In Subsidiaries Joint Ventures And Associates: 2022 |
| | jaarverslag over 2025 | Disposals Property Plant And Equipment, Equity Method Investments, Disposal Of Investments In Subsidiaries…: 2023, 2024 en 2025 |
| Genuine Parts (12) | SEC-verslag van 2024-02-22 | Defined Benefit Plan (Settlement and Curtailment), First Brands Reserve, Operating Lease Right Of Use Asset, Other Current And Noncurrent Assets, Operating Lease Liabilities, Other Current And Noncurrent Liabilities: 2021 |
| | SEC-verslag van 2025-02-21 | Defined Benefit Plan, First Brands Reserve, Other Operating Assets and Liabilities, Net: 2022 |
| | SEC-verslag van 2026-02-20 | Other Operating Assets and Liabilities, Net: 2023, 2024 en 2025 |
| Nike (10) | SEC-verslag van 2024-07-25 | Depreciation, Depletion and Amortization; Asset Impairment Charges: 2022 |
| | SEC-verslag van 2025-07-17 | Depreciation; Amortization Impairment And Other: 2023 |
| | SEC-verslag van 2026-07-15 | dezelfde twee: 2024, 2025 en 2026 |

Dezelfde regel geldt voor alle ondernemingen. Over 10 jaar krijgen zo ook Alphabet, Micron, Netflix en Shell een reden bij hun open posten.

## Ingevulde vorm

Conclusie over de periode, Ahold Delhaize:

```json
{"begrip": "Conclusie", "periode": {"jaren": [2021, 2022, 2023, 2024, 2025]}, "woorden": "Minder kas dan winst", "kort": ["minder kas"],
 "voorbehoud": ["Over 2021–2025 is 598 miljoen EUR aan ontvangsten niet in te delen; die conclusie houdt stand: ook als ze allemaal meetellen, blijft de kas lager dan de winst."],
 "herkomst": {"formule": "kas na leases en rente tegenover groepswinst", "status": "berekend", "merk": "afgeleid",
  "invoer": [{"naam": "Kas na leases en rente", "pad": ["totalen", "vrij"]}, {"naam": "Groepswinst", "pad": ["totalen", "groepswinst"]}]}}
```

Kas na leases en rente als bovengrens met een ontbrekende betaling, ASML 2021. De naam staat bij de reeks:

```json
{"periode": {"jaar": 2021, "start": "2021-01-01", "eind": "2021-12-31"}, "basis": "Hele groep", "waarde": "9966900000", "eenheid": "EUR",
 "grens": "hoogstens", "reden": "Onzeker of afzonderlijk gemelde investeringen al zijn inbegrepen", "status": "berekend",
 "kort": ["vóór leasebetalingen en betaalde rente"],
 "voorbehoud": ["Vóór leasebetalingen en betaalde rente: niet bekend en niet afgetrokken.",
  "Alleen een bovengrens bekend. Onzeker of afzonderlijk gemelde investeringen al zijn inbegrepen."],
 "herkomst": {"pad": ["kas", "vrij"], "verslag": {"publicatie": null, "referentie": "724500Y6DUVHQD6OXN27-2021-12-31-ESEF-NL-0, …"}}}
```

Periodetotaal, Ahold Delhaize:

```json
{"begrip": "Bruto investeringen", "periode": {"jaren": [2021, 2022, 2023, 2024, 2025]}, "waarde": "12158000000.0", "eenheid": "EUR",
 "status": "berekend", "herkomst": {"formule": "Som over 2021–2025", "invoer": [], "status": "berekend", "merk": "afgeleid"}}
```

Brugpost, ASML: de reeks met een open en een bekend jaar:

```json
{"soort": "eigen", "reeks": {"begrip": "Adjustments For Impairment And Loss On Disposal", "eenheid": "EUR", "status": "eigen post"},
 "jaren": {
  "2021": {"periode": {"jaar": 2021}, "eenheid": "EUR", "reden": "Het jaarverslag over 2023 noemt deze post voor dit jaar niet afzonderlijk in de brug. De brug sluit zonder deze post.", "herkomst": {"feiten": []}},
  "2024": {"periode": {"jaar": 2024}, "eenheid": "EUR", "waarde": "35800000.0", "status": "gerapporteerd", "herkomst": {"pad": ["kas", "brug", "asml:AdjustmentsForImpairmentAndLossOnDisposal"]}}}}
```

## Toevoegingen

### Kaart

"Herkomst" met de reden bij een open brugpost. Verder kreeg de uitleg onder Bekijk bedragen één ontbrekende spatie terug ("mee.Aandelenbeloning").

### Pakkettekst

Geen regel is weg. Nieuw zijn "Open posten" bij de brug en "Open bedragen" bij Winst en kas, elke reden eenmaal met de bedragen en jaren.

| Aandeel | "Open bedragen" over 5 jaar |
|---|---|
| ASML | leasebetalingen en betaalde rente, 2021–2025 |
| Disney | bruto investeringen, vrije kasstroom, kas na leases en rente, een leasepost en niet in te delen ontvangsten, 2022 |
| Alphabet, Genuine Parts, Nike | aflossing van financiële leases, in de jaren zonder bedrag |
| Micron | verschil met de winst 2022–2026; aflossing van financiële leases 2024–2026 |
| Shell | aandelenbeloning, 2021–2025: "Geen afzonderlijke XBRL-post" |
| Sligro | alle bedragen van 2020, behalve wat al bij de grafiek staat; losse bedragen in 2021–2024 |
| TotalEnergies | leasebetalingen, betaalde rente en aandelenbeloning, 2021–2025 |
| Ahold Delhaize, Netflix, Bank of America | geen |

Over 10 jaar komt Netflix erbij en gelden dezelfde redenen voor de oudere jaren.

### Nieuwe cijfers in de cijferlijst

Elk staat er eenmaal, met toelichting.

- **Winst en kas:** de verhouding kas na leases en rente / groepswinst, de conclusie over de periode en per jaar, elk periodetotaal, het totaal aan niet
  in te delen ontvangsten en de percentages van de balk ("Deel …").
- **Brug:** de conclusie, de totalen van groepswinst, operationele kasstroom en verschil, het periodetotaal per post en van "overig", en per jaar het
  verschil, de som van de plussen, de som van de minnen en "overig".

Over 5 jaar, in miljoenen:

| Aandeel | Aantal nieuw | Verhouding en conclusie | Kas na leases en rente | Groepswinst |
|---|---|---|---|---|
| Ahold Delhaize 2021–2025 | 57 | 92,9%, minder kas | 9.940 EUR | 10.694 EUR |
| ASML 2024–2025 | 60 | 112,2%, open: leasebetalingen en betaalde rente ontbreken | 20.826,1 EUR | 18.562,0 EUR |
| Disney 2023–2026 | 53 | 102,1%, meer kas | 33.942 USD | 33.242 USD |
| Alphabet 2021–2025 | 56 | hoogstens 76,7%, minder kas | hoogstens 338.863 USD | 442.088 USD |
| Genuine Parts 2021–2025 | 58 | 94,9%, minder kas | 4.147,259 USD | 4.368,036 USD |
| Netflix 2022–2025 | 56 | 84,2%, minder kas | 24.927,156 USD | 29.592,746 USD |
| Nike 2022–2026 | 54 | 92,3%, minder kas | 21.371 USD | 23.143 USD |
| Shell 2021–2025 | 60 | ≈ 105,0%, meer kas | 123.617 USD, geschat | 117.780 USD |
| TotalEnergies 2021–2025 | 49 | 112,1%, open | 99.036 USD | 88.308 USD |
| Micron | 1 | open: geen vergelijkbare jaren | geen som | geen som |
| Sligro | 5 | open | geen som | geen som |
| Bank of America | 0 | heeft deze kaarten niet | | |

Bij Sligro zijn de nieuwe brugcijfers de conclusie, 89, +314 en 403 miljoen EUR. Bij +314 staat "Niet uitgesplitst · Het verslag meldt ontvangsten en
betalingen, geen posten vanaf de winst."

### Toelichting bij bestaande cijfers

- Een tussenstap staat er nu bij: "Vrije kasstroom volgens Morningstar · Bruto investeringen · …" in plaats van "Bruto investeringen · …". Dat geldt ook
  voor Kerncijfers, Prijsmaatstaven, Uitkering en kas en Vereiste groei, die naar deze kas verwijzen.
- Bij een ontvangst of betaling die nul is omdat zij al in de operationele kasstroom zit, staat de uitleg nu overal (ASML, Netflix, Shell, Sligro).
- Bij een groepswinst buiten de vergelijking staat waarom (Disney, Micron).
- Weg is alleen herhaling: bij Shell "= ≈ 5.740" achter de rekenregel van de leasebetaling, dat al het cijfer zelf is, en bij Sligro 2020 regels met
  alleen een naam en "miljoenen".

### Openingsvraag

Dezelfde selectie. Alleen bij Ahold Delhaize over 10 jaar luidt de open reden iets anders: "ontvangsten zijn niet in te delen (700 miljoen EUR)" in plaats
van "700 miljoen EUR aan ontvangsten is niet in te delen".

## Bewijs

Beide versies rekenden Verdienkracht opnieuw uit dezelfde opgeslagen leveringen, voor twaalf aandelen over 5 en 10 jaar. De herstelde versie gebruikt
jaarcijfers die Normalisatie opnieuw uit de broncache maakte. "Vorige" is de versie vóór het herstel; die was al gelijk aan de startversie, op de
toevoegingen hierboven na.

| Controle op de herstelde versie | Uitkomst |
|---|---|
| Alle kaarten tegenover de vorige | tekst en opbouw gelijk, op de genoemde spatie na |
| Pakkettekst en openingsvraag tegenover de vorige | gelijk |
| Cijferlijst tegenover de vorige | 18.433 cijfers, zelfde volgorde, tekst en merk. De toelichting verschilt alleen bij de percentages van de balk, "Overige posten" en de plussen en minnen |
| Beide kaarten tegenover de cijferlijst | 4.888 cijfers; elk heeft een plek op de kaart met dezelfde waarde |
| 36 open posten (ASML 14, Genuine Parts 12, Nike 10) | elke reden op de kaart, vooraan in de lijst en in het pakket. De brug sluit in die jaren. Shell noemt over 10 jaar "Het jaarverslag over …" |
| Genuine Parts, "Overige posten" −364,642 miljoen USD | tien posten over de periode; per jaar alleen de posten van dat jaar, in 2023 negen |
| Architectuurcontrole, TypeScript, backendtests | geen schendingen; geen fouten; 505 geslaagd |

**Nagebootste gevallen**, gemaakt uit de jaarcijfers van Genuine Parts. In de vorige versie braken beide af met de gemelde fout.

- *Negatieve kas:* twee jaren met operationele kasstroom 100, investeringen 110 en een open leasebetaling. Het pakket werkt. De kaart zegt "−20 kas na leases
  en rente na 220 bruto investeringen, aflossing van financiële leases ontbreekt …" en de lijst "open · Geen bedrag in 2024–2025."
- *Nulsaldo:* "Overige posten" precies nul in 2024 en 2025. Het pakket werkt en noemt de posten.
- Zonder enige aanwijsbare plek op de kaarten geven beide dezelfde cijferlijst.

**Proef in drie richtingen** op de herstelde versie, over kaart, grafiek met beschrijving, pakkettekst, cijferlijst en openingsvraag. Micron heeft over
5 jaar geen brug; die kaart is over 10 jaar getoetst, nu ook op de keuze.

| Cijfers per richting | Winst en kas | Brug |
|---|---|---|
| Ahold Delhaize | 85 | 107 |
| ASML | 83 | 137 |
| Micron | 66 | 89 |
| Shell | 85 | 125 |

- *Weg:* 2.711 teksten verwijderd uit de uitkomst. Wat blijft, zijn formules bij de bronposten in de jaarcijfers, het woord "gerapporteerd" in die herkomst en
  dezelfde zin op een andere kaart. Een verwijderde postnaam komt niet meer terug.
- *Losse kasvelden weg:* zonder bronposten, uitleg, `winstbron` en verslagnamen in de jaarcijfers blijven beide kaarten letterlijk gelijk.
- *Erbij:* elke tekst een eigen merkteken. Naam, conclusie, voorbehoud, uitleg, posten en verslag verschijnen waar de kaart ze toont. Niet apart getoond worden
  de naam van een invoer (die staat in de formule), de activiteiten per bedrag (die staan boven het jaar) en de reden van een grens die al als voorbehoud staat.
- *Keuze, bedragen gelijk:* conclusie, uitleg, verslag en waterval volgen op de kaart. Telt Analyse het saldo bij ASML niet meer op, dan verdwijnen de bijtelling uit
  titel en balk en het plusteken, en meldt de sluitingscontrole 2 procentpunt verschil. Verplaatst Analyse een brugpost van de plussen naar de minnen, dan volgt
  de grafiek, ook bij de brug van Micron over 10 jaar.

**Hergebruikt van de vorige versie**, omdat de getoonde tekst en opbouw gelijk bleven: de opnamen op 375 pixels van Ahold Delhaize en ASML (losse kaarten met de stijl
van AIMM, niet de draaiende app), de acceptatiewaarden 1 tot en met 6, de gelijkheid met Kerncijfers en de leesbaarheid van oudere uitkomsten.

## Wat openblijft

- De draaiende app is niet in een browser bekeken.
- Er is geen test bijgekomen; de nagebootste gevallen zijn met tijdelijke scripts getoetst.
- De cijferlijst in het gesprek groeit door de genoemde posten met ongeveer 10%.
