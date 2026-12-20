# Welke kasinvesteringen tellen mee voor de vrije kasstroom?

Onderzoek voor [09f](../../.ai/features/.archive/09f-bruto-kasinvesteringen/spec.md), 20 december 2026.
Bedragen in miljoenen van de verslagvaluta.

Voor de [historische vrije kasstroom](../theorie/ondernemingen/doel-en-gegevens.md#historische-vrije-kasstroom)
volstaan bij Ahold de bruto betalingen uit de XBRL-kasstroomstaat. De belegger
kan daarmee beoordelen hoeveel kas na investeringen, leases en rente overblijft.
Een algemeen saldo van overige investeringskasstromen zegt op zichzelf niets
over een ontbrekende aankoop.

## Bruikbare bestaande werkwijzen

[Stap 06](../../.ai/features/.archive/06-winstkwaliteit/spec.md#bewezen-oplossing)
volgt [Morningstar](https://www.morningstar.com/investing-terms/free-cash-flow)
voor de vrije kasstroom en [Stock Analysis](https://stockanalysis.com/quote/ams/AD/financials/cash-flow-statement/)
voor de vergelijking na leases. AIMM laat ook zien wat na betaalde leningrente resteert.
De [vergelijking voor Ahold in 2025](normalisatie-aandelenanalyse.md#van-kas-naar-waardering-bij-hetzelfde-bedrijf)
laat zien waarom de definitie ertoe doet. Stap 06 en Stock Analysis komen op
4.425 uit. Ahold rekent onder meer verkoopontvangsten mee en rapporteert 2.600.

## Waar het misging

Toen [09d de herkenning op naam verwijderde](../../.ai/features/.archive/09d-naamregels/implementation/report.md#veldverschillen-en-hun-reden),
bleef de aankoop van 2.564 beschikbaar. Door het overige saldo van −61
liet AIMM het totaal aan investeringen open. Zo vielen bij Ahold alle zes
jaren uit de vergelijking. De [normalisatie](../../backend/aimm/normalisatie/ondernemingen/kasposten.py#L84)
laat bij US GAAP een algemeen overig saldo al buiten de berekening.

De [oude test](../../backend/tests/test_verdienkracht.py#L812) verwacht ook
[bij 2.564 en −61](../../backend/tests/test_verdienkracht.py#L829) dat de uitkomst
openblijft. **Testverwachtingen die alleen op zo’n algemeen saldo berusten,
mogen vervallen.** De aankoop is rechtstreeks gerapporteerd. De tekst van een
tabel hoeft haar niet opnieuw te bevestigen.

De [proef met een afzonderlijke softwarebetaling](../../backend/tests/test_verdienkracht.py#L743)
illustreert een ander risico. Of die 364 al in het aankoopbedrag zit, verandert
de vrije kasstroom met 364. Dat onderscheid blijft relevant.

## Bronproef Ahold Delhaize

In vijf openbare ESEF-pakketten komt de getagde aankoop van materiële activa
voor alle zes boekjaren overeen met de gepubliceerde bruto kasinvesteringen.
De tabel documenteert hoe we dat hebben vastgesteld. Het reconstrueren van
mutatiestaten of het aansluiten op netto-investeringen in AIMM zou de uitkomst
voor de belegger niet verbeteren.

| Jaar en ESEF-pakket | Materieel + immaterieel + vastgoed | Regulier − gebruiksrechten + correctie | Bruto XBRL-uitgave | Verkoop | Netto gepubliceerd |
|---|---:|---:|---:|---:|---:|
| [2020 in 2021](https://filings.xbrl.org/724500C9GNBV20UYRX36/2022-01-02/ESEF/NL/0/aholddelhaize-2022-01-02-en.zip) | 2.256 + 428 + 8 = 2.692 | 4.448 − 1.756 − 33 | 2.659 | 108 | 2.550 |
| [2021 in 2022](https://filings.xbrl.org/724500C9GNBV20UYRX36/2023-01-01/ESEF/NL/0/aholddelhaize-2023-01-01-en.zip) | 1.942 + 468 + 29 = 2.439 | 4.187 − 1.748 − 68 | 2.371 | 82 | 2.289 |
| [2022 in 2023](https://filings.xbrl.org/724500C9GNBV20UYRX36/2023-12-31/ESEF/NL/0/aholddelhaize-2023-12-31-en.zip) | 1.918 + 535 + 9 = 2.462 | 4.053 − 1.591 + 28 | 2.490 | 288 | 2.202 |
| [2023 in 2024](https://filings.xbrl.org/724500C9GNBV20UYRX36/2024-12-29/ESEF/NL/0/aholddelhaize-2024-12-29-en.zip) | 1.872 + 485 + 10 = 2.367 | 4.051 − 1.683 + 66 | 2.434 | 136 | 2.298 |
| [2024 in 2025](https://filings.xbrl.org/724500C9GNBV20UYRX36/2025-12-28/ESEF/NL/0/724500C9GNBV20UYRX36-2025-12-28.xbri) | 1.756 + 531 + 11 = 2.298 | 3.673 − 1.375 + 1 | 2.299 | 250 | 2.049 |
| [2025](https://filings.xbrl.org/724500C9GNBV20UYRX36/2025-12-28/ESEF/NL/0/724500C9GNBV20UYRX36-2025-12-28.xbri) | 1.981 + 544 + 6 = 2.531 | 4.161 − 1.630 + 33 | 2.564 | 82 | 2.482 |

De bruto uitgave sluit in elk jaar exact aan. Bij de toevoegingen in 2023
en de netto-investeringen in 2020 wijkt de som één miljoen af van het
gepubliceerde bedrag. Dat past bij afronding op miljoenen.

### Jaarbedragen Ahold

De berekening uit stap 06 met de gerapporteerde betalingen in miljoenen euro.
Uitgaven staan positief.

| Jaar | Operationeel | Bruto aankopen | Vrij | Leases | Rente | Na leases en rente |
|---|---:|---:|---:|---:|---:|---:|
| 2020 | 6.343 | 2.659 | 3.684 | 1.584 | 149 | 1.951 |
| 2021 | 5.468 | 2.371 | 3.097 | 1.569 | 138 | 1.390 |
| 2022 | 6.110 | 2.490 | 3.620 | 1.755 | 174 | 1.691 |
| 2023 | 6.466 | 2.434 | 4.032 | 1.815 | 226 | 1.991 |
| 2024 | 6.224 | 2.299 | 3.925 | 1.743 | 230 | 1.952 |
| 2025 | 6.989 | 2.564 | 4.425 | 1.944 | 261 | 2.220 |

### Hoe de proef van 2025 te herhalen

In de [ESEF-kasstroomstaat](https://filings.xbrl.org/724500C9GNBV20UYRX36/2025-12-28/ESEF/NL/0/aholddelhaize-2025-12-28-en/reports/ixbrlviewer.html#f-f-317)
staat 2.564 bij feit f-317, `ifrs-full:PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities`.
Van de operationele kasstroom van 6.989 blijft 4.425 over. Na 1.944 aan leases
en 261 aan rente resteert 2.220.

Ahold koppelt in het [investeringsoverzicht](https://media.aholddelhaize.com/media/toibtcys/ahold-delhaize-annual-report-2025-interactive.pdf#page=57)
dezelfde aankoop aan de bruto kasuitgave. De verkoopontvangst van 82 verklaart
het nettobedrag van 2.482. De [toelichting](https://filings.xbrl.org/724500C9GNBV20UYRX36/2025-12-28/ESEF/NL/0/aholddelhaize-2025-12-28-en.json)
bij f-539 verklaart 60 van de 61 aan overige netto-uitstroom als mutatie in
verstrekte leningen. Voor de vrije kasstroom volstaat de bruto aankoop.

## Tegenproeven

Bij [Alphabet in 2025](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm)
blijft na materiële aankopen 164.713 − 91.447 = 73.266 over. Een andere
betaling van 1.592 omvat onder meer overnames en immateriële aankopen.
De [tussenstand](xbrl-aansluiting.md#bronproef-alphabet) is bruikbaar.
Voor de belegger volstaat de melding dat de totale kasinvesteringen onzeker
zijn. AIMM hoeft de gemengde post niet te ontleden.

Bij [Disney](https://www.sec.gov/Archives/edgar/data/1744489/000174448925000155/dis-20250927.htm)
verklaren de segmenten samen het bedrag van 8.024. Bij
[Apple](https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm)
is de aankoop van 12.715 rechtstreeks beschikbaar.
De [Europese voorbeelden uit 09](groei-en-herinvestering.md) laten zien
waar verschillen in activiteiten of dubbeltellingen het oordeel wél veranderen.
