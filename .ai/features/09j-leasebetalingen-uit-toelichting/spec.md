# Stap 09j — Leasebetalingen uit de toelichting

**Status:** concept

## Resultaat

**Hoeveel kas blijft bij Shell over tegenover de winst als ik ook de leases betaal?**

Meldt een onderneming haar leasebetalingen niet als eigen XBRL-post, maar wel met
een eenduidig bedrag in de toelichting op leases, dan telt **Verdienkracht** dat bedrag mee
in **Kas na leases en rente**. Het bedrag en elke uitkomst die erop rust tonen
**afgeleid uit toelichting**. Bij Shell verdwijnt daarmee "vóór leasebetalingen".

De weergave volgt het [ontwerp van AIMM](../../../docs/ontwerp/design.md), vooral
[onzekerheid](../../../docs/ontwerp/design.md#6-onzekerheid).

## Bronproef Shell

Uit de toelichtingen op leases en financieringslasten in de ESEF-verslagen over 2022–2025,
in miljoenen USD:

| | 2021 | 2022 | 2023 | 2024 | 2025 | Samen |
|---|---:|---:|---:|---:|---:|---:|
| Betaald voor leases, hoofdsom en rente | 6.777 | 6.280 | 7.512 | 6.891 | 7.127 | 34.587 |
| Rentelast op leases | 1.987 | 1.724 | 1.772 | 1.722 | 1.866 | 9.071 |
| Verschil: hoofdsom | 4.790 | 4.556 | 5.740 | 5.169 | 5.261 | 25.516 |

De kas na leases en rente over 2021–2025 daalt van 149.133 naar 123.617. Dat is 105,0% van
de groepswinst in plaats van 126,6%. In 2025 daalt zij van 21.768 naar 16.507, onder de
groepswinst van 18.119. De conclusie over 2025 blijft open zolang 2.625 aan ontvangsten
niet is in te delen.

## Methode

Gebruik in deze volgorde, steeds uit dezelfde publicatie:

1. **Directe post.** Een rechtstreeks gerapporteerde XBRL-post voor de leasebetaling gaat altijd voor.
2. **Toelichting.** Ontbreekt die post, dan telt het bedrag in de toelichting op leases als
   betekenis, boekjaar, valuta en schaal eenduidig zijn en vaststaat dat het onder de
   financieringskasstroom valt.
3. **Open.** Anders blijft de leasebetaling ontbreken, met de reden.

**Rente telt één keer.** Shells bedrag omvat ook de leaserente, en die zit ook in de betaalde
rente die AIMM al aftrekt. Trek daarom alleen de hoofdsom extra af. De rentelast op leases
benadert de betaalde leaserente; meld dat bij het bedrag. Ontbreekt die rentelast, dan toont
AIMM een ondergrens met **minstens**.

**Uitzondering voor tekst.** Tekst in een XBRL-tekstblok is geen XBRL-bedrag. Erwin staat haar
op 22 december 2026 in deze stap toe voor leasebetalingen als een eigen XBRL-post ontbreekt.
Voor de leaserente is dezelfde uitzondering nodig; dat volgt uit de aftrek hierboven.

**Plaats.** Volg de [architectuur](../../../CLAUDE.md#architectuur). Alleen Normalisatie beslist over
dit bedrag, met één regel voor alle ondernemingen. De lezer leest de tekst, de koppeltabel wijst de
toelichting aan en de modelcode kiest volgens de volgorde hierboven. Analyse rekent met de jaarcijfers,
Rapportage toont de status.

## Afbakening

- In de broncache verandert dit naar verwachting Shell en ASML. Bij ASML gaat het om 89 miljoen EUR
  in 2025. De gevonden zin zegt niet of het bedrag onder financiering valt; zonder dat bewijs
  blijft het open.
- Bij TotalEnergies en Airbus leverde de zoekproef geen bruikbare zin op. Zij blijven open.
- Ahold Delhaize en Heineken melden een directe post. Hun bedragen blijven gelijk.
- US GAAP valt buiten deze stap. Operationele leases zitten daar al in de operationele kasstroom.
- Geen regels per onderneming. Andere jaarcijfers blijven gelijk.

## Acceptatietest eigenaar

1. Open **Verdienkracht** van Shell over vijf jaar. Kas na leases en rente tegenover groepswinst
   toont ongeveer **105%**, met **afgeleid uit toelichting**.
2. Open 2025 onder **Bekijk bedragen**. De leasebetaling toont 5.261 miljoen USD als 7.127 min 1.866,
   met een link naar de publicatie.
3. Open Ahold Delhaize. De leasebetaling van 2025 blijft 1.944 miljoen EUR, zonder die markering.
