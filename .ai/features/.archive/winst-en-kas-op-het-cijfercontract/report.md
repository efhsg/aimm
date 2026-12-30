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

De tweede review vond twee plekken waar dezelfde aanname nog gold:

| Bevinding | Waar de aanname besliste | Nu |
|---|---|---|
| R2-F1 | `kerncijfers.py` gaf alleen bij een verdelingsbalk door welk saldo is opgeteld | De opbouw hoort bij de totalen, met of zonder balk. De kop noemt de bijtelling altijd |
| R2-F2 | De kaarten rekenden erop dat herkomst er altijd is. Zonder herkomst brak de bronregel af; daarnaast vielen de staven van de brug weg en vergeleek de sluitingscontrole met een lege som | Zonder herkomst vervallen alleen de bronregel en de controle van die som. Een staaf van de brug staat dan aan haar eigen kant van nul. Een stap of vergelijking zonder uitleg toont geen "undefined" of "NaN" |

### Ontbrekende conclusienaam

De aanname was: *de naamstap vult elke ontbrekende naam aan.* `metNamen` in [namen.ts](../../../../frontend/app/verdienkracht/namen.ts) deed dat voor reeksen,
totalen en posten, maar sloeg de conclusies over. De wegproef verborg dit: zij maakte namen leeg in plaats van ze te verwijderen.

| Waar de aanname besliste | Zonder naam, vorige versie | Nu |
|---|---|---|
| Winst en kas, conclusie over de periode | "undefined open" op de kaart en in de pakkettekst; de openingsvraag brak af | "Onbenoemde conclusie open", met de reden als die er is |
| Winst en kas, conclusie per jaar | "undefined open" in de tabel, de grafiekbeschrijving en de pakkettekst | idem |
| Brug, conclusie over de periode | geen naam in de cijferlijst | "Onbenoemde conclusie" |

De naam komt nu voor alle drie uit die ene stap. Heeft Analyse de conclusie in woorden gegeven, dan blijven die staan. Rapportage leidt geen conclusie af:
zonder woorden heet zij open. De brug toont dan "Operationele kasstroom − groepswinst" bij het bedrag, de naam die Analyse eraan geeft.

Elk kenmerk apart weglaten legde nog twee plekken op Winst en kas bloot, die nu ook zijn hersteld: "Groepswinst (undefined)" zonder `basis`, en een kaart die bij
ASML afbrak op een toelichting zonder tekst.

De formules in de cijferlijst:

| Cijfer | Formule | Bedragen, miljoen EUR |
|---|---|---|
| Ahold Delhaize 2021–2025, deel saldo van rente en dividend 1,065% | − saldo van rente en dividend ÷ operationele kasstroom × 100% | −333 en 31.257 |
| ASML 2024–2025, saldo van rente en dividend 2,041% opgeteld | saldo van rente en dividend ÷ (operationele kasstroom + saldo van rente en dividend) × 100% | 545,9 en 26.196,2 |

**Gevolg buiten deze kaarten.** `PUBLICATIEKEUZE` gaat van 165 naar 166, omdat opgeslagen jaarcijfers de naam van het brugverslag nog niet hebben. AIMM
verwerkt elke levering daardoor eenmaal opnieuw uit de broncache, zonder bronvraag. Bij de twaalf aandelen veranderde alleen die naam (en het versienummer).
Zonder vastgelegde naam noemt de reden de bronreferentie.

## Hoe het werkt

- [kaskaart.py](../../../../backend/aimm/analyse/kaskaart.py) en [brugkaart.py](../../../../backend/aimm/analyse/brugkaart.py) zetten de bestaande uitkomsten
  in de vorm van [cijfer.py](../../../../backend/aimm/analyse/cijfer.py). De bedragen en hun samenstelling komen uit `kerncijfers.py` en `kasbrug.py`. Analyse kiest nu ook de conclusie van de brug
  (minder, meer of evenveel) en de woorden van Winst en kas.
- De kaarten kiezen opmaak, volgorde, grafiekvorm en afronding, en groeperen jaren met dezelfde reden.
- **De vorm heeft vier nieuwe velden.** `kort` is de uitkomst of het voorbehoud in enkele woorden, `inbegrepen` zegt in welk ander bedrag een post al
  zit, `buiten` wijst aan wat niet in de waarde telt en `vergelijking` bevat wat de vergelijking met andere jaren begrenst.
- `herkomst` mag ook een `pad` zijn naar de herkomst die al in de jaarcijfers staat. Bij een jaarbedrag van Winst en kas staan daarnaast `verslag`, `posten`
  en `uitleg`, voor de bronregels onder Bekijk bedragen.
- Analyseversie 55: Verdienkracht en Prijs worden opnieuw berekend. Een ouder gesprek krijgt de bestaande melding; Verdienkracht is leesbaar vanaf versie 54,
  Prijs vanaf versie 50.
- Beide bestanden zijn uit `nog_zelf` in [regels.toml](../../../../scripts/architectuur/regels.toml) gehaald. Verder is daar niets gewijzigd. Het bestand is
  beschermd; de spec vraagt hiervoor een besluit van de eigenaar.

## Samenvoeging met `main`

`main` (`40ac336`) brengt "niet zinvol in plaats van open" op Prijs mee. Alleen het versienummer in `backend/aimm/analyse/__init__.py` botste: 54 hier, 53 op
`main`. Het is 55 geworden. De testdatabase van deze worktree bevat al uitkomsten met nummer 54 zonder de wijziging van `main`; met 54 zouden die als actueel
blijven gelden. De vorm van Verdienkracht wijzigt door `main` niet, dus haar leesgrens blijft 54.

Op de samengevoegde versie slagen de architectuurcontrole, TypeScript en 505 backendtests. De vergelijking van cijfers en de browserproef onder
[Bewijs](#bewijs) zijn van vóór deze samenvoeging en niet herhaald. De proeven onder [Zonder conclusienaam](#zonder-conclusienaam) zijn van erna.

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

De startversie (`b2682ab`), de vorige versie (vóór het laatste herstel) en de herstelde versie rekenden Verdienkracht opnieuw uit dezelfde leveringen, voor twaalf
aandelen over 5 en 10 jaar. De laatste twee gebruiken jaarcijfers die Normalisatie opnieuw uit de broncache maakte; die verschillen alleen in de
verslagnaam bij de brug.

| Controle op de herstelde versie | Uitkomst |
|---|---|
| Alle kaarten, pakkettekst, openingsvraag en cijferlijst tegenover de vorige versie | gelijk: 378 kaarten en 18.443 cijfers met volgorde, tekst en merk (vóór het herstel van de conclusienaam) |
| 36 open posten (ASML 14, Genuine Parts 12, Nike 10) | elke reden op de kaart, vooraan in de lijst en in het pakket |
| Architectuurcontrole, TypeScript, backendtests | geen schendingen; geen fouten; 505 geslaagd |

### Zonder conclusienaam

Nagebootst op de opgeslagen uitkomsten van versie 55, telkens met de sleutel echt verwijderd. Gezocht is naar `undefined`, `NaN` en `[object` in kaart,
grafiekbeschrijving, pakkettekst, cijferlijst en openingsvraag.

| Proef | Vorige versie | Nu |
|---|---|---|
| Gewone uitkomst, vier aandelen, beide kaarten | goed | alle uitvoer gelijk aan de vorige versie |
| ASML, alleen de conclusienamen weg | "undefined open"; openingsvraag breekt af | "112,2%, vóór leasebetalingen en betaalde rente, onbenoemde conclusie open: de leasebetalingen en betaalde rente …" |
| Shell, alleen de conclusienamen weg | "undefined open" bij jaren met een open conclusie | openingsvraag "≈ 105,0%, afgeleid uit toelichting, meer kas dan winst" |
| Shell, ook de woorden van de conclusie weg | openingsvraag breekt af | "≈ 105,0%, afgeleid uit toelichting, onbenoemde conclusie open: " |
| ASML en Shell, elk van 17 kenmerken apart weg | 5 van 34 gevallen fout | 34 van 34 goed |
| *Weg*, vier aandelen, beide kaarten | 3 van 8 kaarten fout | 8 van 8 goed |

### In de browser

ASML in de draaiende app van deze worktree, met een aangepaste uitkomst in de eigen testdatabase; die is daarna teruggezet. Telkens is Verdienkracht geopend,
Bekijk bedragen uitgeklapt en een gesprek vanaf Winst en kas gestart. Geen van de pagina's gaf een fout.

| Toestand | Verdienkracht | Gesprekspakket |
|---|---|---|
| Groepswinst zonder herkomstblok, elk jaar en totaal op beide kaarten | alle kaarten; groepswinst 6.134,6 tot 10.213,0 leesbaar, alleen haar bronregels ontbreken | werkt, 445 cijfers |
| Investeringen nagebootst op 14.000 in 2024 en 2025 | "26.196 miljoen EUR plus 546 saldo van rente en dividend", −1.258 kas na leases en rente, "Geen balk" | werkt, 441 cijfers |
| Uitkomst van versie 50, bronbestanden leesbaar | wordt bij openen opnieuw berekend naar versie 54 | werkt, 445 cijfers |
| Uitkomst van versie 50, een bronbestand ontbreekt | de bestaande melding dat de bewaarde analyse te oud is; de pagina breekt niet af | niet te openen |

De vorige versie brak op het ontbrekende herkomstblok af met "Cannot destructure property 'posten'". De kop zonder balk is gelijk aan de startversie, ook
bij 200 operationele kasstroom, 220 investeringen en 10 saldo: "200 miljoen EUR plus 10", −10 kas na leases en rente.

### Proef in drie richtingen

Over kaart, grafiek met beschrijving, pakkettekst, cijferlijst en openingsvraag, over 5 jaar. Micron heeft over 5 jaar geen brug; die kaart is over 10 jaar
getoetst.

| | Cijfers per richting | *Weg:* teksten + herkomstblokken | *Erbij:* merktekens | waarvan zichtbaar | *Keuze:* gewijzigde cijfers in de lijst |
|---|---|---|---|---|---|
| Ahold Delhaize, Winst en kas | 85 | 435 + 85 | 435 | 296 | 7 |
| Ahold Delhaize, Brug | 107 | 281 + 107 | 281 | 173 | 3 |
| ASML, Winst en kas | 83 | 446 + 82 | 446 | 297 | 6 |
| ASML, Brug | 137 | 347 + 137 | 347 | 218 | 3 |
| Micron, Winst en kas | 66 | 378 + 65 | 378 | 270 | 0 |
| Micron, Brug | 89 | 245 + 89 | 245 | 163 | 3 |
| Shell, Winst en kas | 85 | 421 + 85 | 421 | 292 | 7 |
| Shell, Brug | 125 | 328 + 125 | 328 | 200 | 3 |
| **Samen** | **777** | **2.881 + 775** | **2.881** | **1.909** | **32** |

- *Weg* is herhaald op de herstelde versie, nu met verwijderde sleutels. Alleen de lijsten `uitleg` en `merk_uitleg`, die Analyse altijd levert, zijn leeg gemaakt.
  Alle 777 bedragen blijven leesbaar in de cijferlijst. Op de kaart zelf blijft geen verwijderde tekst staan, op het vaste woord "ontbreekt" na. In het pakket staan
  dezelfde woorden en bronreferenties nog bij andere kaarten.
- *Erbij* en *Keuze* zijn hergebruikt: het laatste herstel werkt alleen als een tekst ontbreekt.
- *Erbij, de 972 merktekens zonder eigen plek*, vergeleken met de startversie:

  | Kenmerk | Aantal | Waar de tekst wel staat |
  |---|---|---|
  | naam van een gebruikt bedrag | 398 | in de formule en bij dat bedrag zelf |
  | activiteiten per bedrag | 220 | eenmaal boven het jaar, zoals op de startversie |
  | status in een formuleblok | 190 | de status van het cijfer zelf |
  | verslag en publicatiedag per bedrag | 128 | eenmaal boven het jaar, zoals op de startversie |
  | reden van een grens | 16 | als voorbehoud bij hetzelfde bedrag of bij de investeringen |
  | formule, kort voorbehoud, naam, opbouw | 19 | bij het jaarbedrag, het deel van de balk of de verhouding |
  | reden van het open leasetotaal bij ASML | 1 | nieuw in de uitkomst; de startversie toonde haar niet. Bij het deel van de balk staat dezelfde reden |

  Geen tekst van de startversie en geen toevoeging hierboven ontbreekt.
- *Keuze, bedragen gelijk:* conclusie, reden, ontbrekende betaling, uitleg en verslag volgen op de kaart, en waar zij die tonen ook in grafiek, pakket, lijst en
  openingsvraag. Micron heeft geen vergelijkbare jaren, dus daar wijzigen alleen kaart en pakket.

**Hergebruikt**, omdat tekst en opbouw gelijk bleven: de opnamen op 375 pixels van Ahold Delhaize en ASML, de acceptatiewaarden 1 tot en met 6, de gelijkheid met
Kerncijfers, de 4.888 cijfers met een eigen plek op de kaart en de eerder nagebootste gevallen met negatieve kas en een nulsaldo.

## Wat openblijft

- De browserproef las alleen het cijferpakket; er is geen vraag naar een model verstuurd.
- Ontbreken bij een conclusie zowel de woorden als de reden, dan eindigt de openingsvraag op "open: " zonder uitleg.
- Het herstel van de conclusienaam is getoetst op de weergegeven uitvoer, niet opnieuw in de browser.
- Er is geen test bijgekomen; de nagebootste gevallen zijn met tijdelijke scripts getoetst.
- De cijferlijst in het gesprek is door de genoemde posten ongeveer 10% langer dan vóór het eerste herstel.
