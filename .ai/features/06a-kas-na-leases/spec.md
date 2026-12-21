# Stap 06a — Kas na leases als hoofdmaat

**Status:** concept

## Resultaat

**Hoeveel van de groepswinst blijft over als kas, nadat het bedrijf zijn winkels, kantoren en installaties heeft betaald?**

Bij een reguliere onderneming toont **Verdienkracht** één kerncijfer over kas:
**Kas na leases en rente** van het nieuwste jaar, met de verandering ten opzichte
van het vorige jaar. Eronder staat dezelfde maat als percentage van de groepswinst
over de gekozen vijf of tien jaar. Dit kerncijfer vervangt de twee huidige:
operationele kasstroom / groepswinst en de vrije kasstroom volgens Morningstar.

In **Van winst naar kas** loopt de grafiek **Wat blijft over?** door tot deze maat:
operationele kasstroom − bruto investeringen − resterende leasebetalingen
− resterende betaalde leningrente. De tussenstand na investeringen blijft zichtbaar
in grafiek en tabel, met het label **vóór leasebetalingen**. In de waterval staat
elke naam direct onder de nullijn bij de eigen staaf. De som staat daar los onder.

Ontbreken de resterende leasebetalingen of de leningrente, dan blijft de hoofdmaat open.
Het kerncijfer toont dan de tussenstand na investeringen, met in tekst welk deel
ontbreekt en waarom. De belegger ziet zo zonder kleur dat het bedrag te hoog kan zijn.

**Waarop het berust.** De groepswinst is een bedrag na huur en rente. Een eerlijke
vergelijking met kas trekt dezelfde betalingen af, waar ze ook in het kasstroomoverzicht
staan. Zo meet dezelfde maat in de EU en de VS hetzelfde. Het
[rekenkader](../../../docs/theorie/ondernemingen/rekenkader.md) rekent al zo:
`Cash_FCF = CFO − Capex − Leaseaflossing`.

## Bewezen oplossing

**De standaard volstaat niet zonder aanpassing.** Vrije kasstroom is geen IFRS-begrip.
De gangbare definitie, ook van [Morningstar](https://www.morningstar.com/investing-terms/free-cash-flow),
is operationele kasstroom min investeringen. Die definitie veronderstelt dat huur en
betaalde rente in de operationele kasstroom zitten. Onder US GAAP is dat voor operationele
leases zo. Onder IFRS 16 staan leasebetalingen onder financiering.

**De IFRS Foundation geeft zelf de oplossing.** [The Essentials nr. 5 (februari 2019)](https://www.ifrs.org/-/media/feature/resources-for/investors/the-essentials/the-essentials-feb-2019.pdf#page=4)
noemt operationele kasstroom min investeringen voor een huurder niet vergelijkbaar.
Het beschrijft als gangbaar alternatief operationele kasstroom min investeringen min
aflossing van leaseverplichtingen (FCF2). Over de looptijd is FCF2 gelijk aan de vrije
kasstroom van een bedrijf dat dezelfde activa koopt ([p. 9](https://www.ifrs.org/-/media/feature/resources-for/investors/the-essentials/the-essentials-feb-2019.pdf#page=9)).
Per jaar kan de timing afwijken, vooral bij een snel groeiende huurder. Bij een
stabiele huurportefeuille middelt dat over de vijf of tien jaar van AIMM grotendeels uit. Ahold rapporteert zelf ook een vrije kasstroom na
leasebetalingen ([jaarverslag 2025, p. 56](https://media.aholddelhaize.com/media/um1hqw4v/annual-report-2025.pdf#page=56)).

**Betaalde rente.** De gangbare formules gaan uit van rente in de operationele kasstroom
([The Essentials, p. 11, voetnoot 3](https://www.ifrs.org/-/media/feature/resources-for/investors/the-essentials/the-essentials-feb-2019.pdf#page=11)).
IAS 7 laat de keuze vrij. Onder [IFRS 18](https://kpmg.com/us/en/articles/2026/ifrs-18-changes-statement-cash-flows.html)
moeten de meeste ondernemingen vanaf 2027 betaalde rente onder financiering zetten.
Zonder aftrek zou de vrije kasstroom van Europese ondernemingen dan stijgen,
alleen door een andere indeling.

## Afweging

**Is nabewerking nodig?** Ja. Zonder aftrek is de conclusie voor Ahold omgekeerd:
292% of 179% in plaats van 86% van de winst. Bij Amerikaanse ondernemingen ontstaat
dat verschil niet.

**Eenvoudigste generieke vorm.** Trek van de standaardmaat alleen de standaardposten af
die nog onder financiering staan: `ifrs-full:PaymentsOfLeaseLiabilitiesClassifiedAsFinancingActivities`
en `ifrs-full:InterestPaidClassifiedAsFinancingActivities`, of de US GAAP-tegenhanger
`us-gaap:FinanceLeasePrincipalPayments`. Staat een betaling al in de operationele kasstroom,
dan valt er niets af te trekken. Geen extensiebegrippen, geen regels per onderneming.
AIMM berekent dit al per jaar ([stap 06](../.archive/06-winstkwaliteit/spec.md#bewezen-oplossing)).
Deze stap verandert alleen de keuze van de hoofdmaat en de weergave.

**Afgewezen.**
- *Alleen het label aanpassen.* Dan blijft 292% het opvallendste kasgetal.
- *De vrije kasstroom van de onderneming zelf.* Dat is een eigen maat van het bedrijf,
  met een definitie per bedrijf en vaak extensiebegrippen.
- *Investeringen verhogen met nieuwe gebruiksrechten* ([The Essentials, p. 10](https://www.ifrs.org/-/media/feature/resources-for/investors/the-essentials/the-essentials-feb-2019.pdf#page=10)).
  Dat is preciezer per jaar en vraagt een extra toelichtingspost. Pas dit pas toe als
  een praktijkproef laat zien dat het de conclusie over vijf of tien jaar verandert.

Werk [Historische vrije kasstroom](../../../docs/theorie/ondernemingen/doel-en-gegevens.md#historische-vrije-kasstroom)
bij: **Kas na leases en rente** wordt de hoofdmaat voor winstkwaliteit. De vrije
kasstroom volgens Morningstar wordt de tussenstand vóór leasebetalingen.

## Afbakening

Volg de [bestaande architectuur](../../../CLAUDE.md#architectuur). Analyse kiest
de hoofdmaat en levert de status mee. Rapportage toont de opgeslagen uitkomst.
Werk na [stap 09](../09-groei-en-herinvestering/spec.md). Die stap laat de vrije
kasstroom ongewijzigd.

Buiten deze stap blijven: de ontbrekende leasebetalingen van Shell
(geen afzonderlijke XBRL-post), de uitleg van het verschil tussen operationele
kasstroom en groepswinst, en de waardering.

## Acceptatietest eigenaar

Open **Verdienkracht** na **Opnieuw ophalen**. Bedragen in miljoenen.

**Ahold Delhaize** · EUR · [ESEF 2025](https://filings.xbrl.org/724500C9GNBV20UYRX36/2025-12-28/ESEF/NL/0/aholddelhaize-2025-12-28-en.json)
en eerdere jaarverslagen.

| Boekjaar | Groepswinst | Operationele kasstroom | Bruto investeringen | Vóór leasebetalingen | Leasebetalingen | Leningrente | Kas na leases en rente | % van winst |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2021 | 2.246 | 5.468 | 2.371 | 3.097 | 1.569 | 138 | 1.390 | 62% |
| 2022 | 2.546 | 6.110 | 2.490 | 3.620 | 1.755 | 174 | 1.691 | 66% |
| 2023 | 1.874 | 6.466 | 2.434 | 4.032 | 1.815 | 226 | 1.991 | 106% |
| 2024 | 1.764 | 6.224 | 2.299 | 3.925 | 1.743 | 230 | 1.952 | 111% |
| 2025 | 2.264 | 6.989 | 2.564 | 4.425 | 1.944 | 261 | 2.220 | 98% |
| **2021–2025** | **10.694** | 31.257 | 12.158 | 19.099 | 8.826 | 1.029 | **9.244** | **86%** |

1. Het kerncijfer toont **2.220** voor 2025, 2024: 1.952 · +268 (+14%),
   en **86%** van de groepswinst over 2021–2025.
2. Bij tien jaar staat **93%** (11.195 tegenover 12.091, 2020–2025)
   met de zes meetellende jaren.
3. **Wat blijft over?** toont 6.989 − 2.564 − 1.944 − 261 = 2.220.
   De tussenstand 4.425 heet **vóór leasebetalingen**.
4. Het percentage 292% staat niet meer bij de kerncijfers.

**Shell** · USD. De leasebetalingen ontbreken. Het kerncijfer toont **23.916**
voor 2025 (42.863 − 18.947) met de tekst dat leasebetalingen en leningrente niet
zijn afgetrokken, en waarom. Er staat geen percentage na leases.

Controleer **Wat blijft over?** bij beide ondernemingen op 1280 en 375 pixels breed.
Ook bij namen van twee regels is er meer ruimte tussen de namen en de som dan
tussen de nullijn en de namen. Bij Shell staan **42.863**, **−18.947** en **23.916**
boven de bijbehorende staven.
