# Tellen de ontvangen leasebetalingen van Ahold mee in de kas?

Onderzoek van 30 december 2026, met de code op `main`, de leveringen in de gedeelde broncache en de live uitkomst op **Prijs**.

## Antwoord

Economisch horen ze erbij. XBRL bewijst dat niet zonder op de naam van de post af te gaan. Het voorbehoud blijft
daarom staan. AIMM toont beide uitkomsten al.

## Wat de post is

Ahold huurt panden en verhuurt een deel door. Bij een financiële lease staat de huur van de onderhuurder in de
investeringskasstroom, onder `aholddelhaize:LeasePaymentsReceivedOnLeaseReceivables`.

| miljoen EUR | 2021 | 2022 | 2023 | 2024 | 2025 | Samen |
|---|---|---|---|---|---|---|
| Ontvangen leasebetalingen | 103 | 115 | 117 | 125 | 138 | 598 |

- **Toelichting op de kasstroom, verslagen over 2022–2025:** de regel bevat aflossing en rente op vorderingen uit financiële leases.
- **Leasetoelichting over 2025:** de netto-investering in leases daalt door aflossingen van 138 (2025) en 125 (2024). Dat
  zijn dezelfde bedragen. Nieuwe vorderingen komen vooral uit gebruiksrechten: 110 in 2025 en 144 in 2024.
- **Eigen definitie van Ahold:** de vrije kasstroom telt deze ontvangsten mee. Over 2025 sluit die aan op AIMM:
  2.378 + 138 + 82 aan desinvesteringen = 2.598, tegenover 2.600 gerapporteerd (afronding).

AIMM trekt de volledige leasebetaling van Ahold af, ook voor doorverhuurde panden. De huur uit operationele onderverhuur
zit al in de operationele kasstroom. Alleen deze ontvangsten ontbreken, waardoor de kas eerder te laag is dan te hoog.

## Waarom XBRL het niet beslist

- Het begrip is van Ahold zelf en alleen verankerd aan overige investeringskasstromen
  (`ifrs-full:OtherInflowsOutflowsOfCashClassifiedAsInvestingActivities`). Dat zegt niet wat het is.
- In vier onderzochte IFRS-labelbestanden staat geen standaardbegrip voor ontvangen leasebetalingen in de kasstroom.
- Het bewijs staat in tekstblokken. Tekst telt alleen als Erwin dat per stap toestaat ([Architectuur](../../CLAUDE.md#architectuur)).

## Effect

| Vereiste groei bij 10% rendement | Zonder | Met | Rente |
|---|---|---|---|
| Op de kas over 2025 | 2,36% | 1,95% | 3,26% |
| Op de gemiddelde kas 2021–2025 | 3,54% | 3,18% | 3,26% |

Koers van 30 december 2026. Alleen de laatste rij wisselt van kant, met 0,08 procentpunt. Bij 7%, 8% en 9% ligt de
vereiste groei in beide gevallen onder de rente. Op **Verdienkracht** blijft de kas over vijf jaar in beide gevallen lager dan de winst.

## Andere ondernemingen

Bij de 21 andere onderzochte ondernemingen staat onder de niet in te delen ontvangsten geen aparte leaseontvangst.
Bij Shell gaat het om een eigen verzamelpost (2.625 miljoen USD in 2025), bij Heineken om terugbetaalde leningen
van klanten en andere beleggingen, bij Amerikaanse ondernemingen om het algemene overige saldo. Zo'n saldo kan leaseontvangsten
bevatten, maar toont ze niet. Een regel voor leaseontvangsten verandert daar niets.

## Advies: niet bouwen

Tekst lezen om deze post in te delen, helpt één onderneming bij één rendementseis. De belegger leest nu al dat de vereiste
groei rond de rente ligt en ziet beide percentages. Pak dit opnieuw op als een tweede onderneming zulke ontvangsten
apart meldt of als IFRS er een standaardbegrip voor krijgt.

**Niet vastgelegd:** de aansluiting op de leasetoelichting is alleen voor 2024 en 2025 nagegaan. Het verslag over 2021 heeft de
toelichting niet als tekstblok; dat jaar rust op hetzelfde begrip in het verslag over 2022.
