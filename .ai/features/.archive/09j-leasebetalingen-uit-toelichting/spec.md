# Stap 09j — Leasebetalingen uit de toelichting

**Status:** accepted

## Resultaat

**Hoeveel kas houdt Shell over tegenover de winst als ik ook de leases betaal?**

Over 2021–2025 toont **Verdienkracht** bij Shell **105,0%** en **Meer kas dan winst**.
Nu ziet de belegger 126,6% vóór leasebetalingen. De nieuwe uitkomst is een schatting.
Shell meldt hoeveel het aan hoofdsom en rente samen betaalde. De rentelast op leases
benadert het rentedeel dat al in de betaalde rente zit.

Onder **Bekijk bedragen** kan de belegger per jaar beide bronposten en het verschil
controleren. Bij gebruik van tekst toont AIMM **afgeleid uit toelichting** bij het bedrag
en de uitkomsten die erop rusten. Benadert de rentelast de betaalde leaserente, dan krijgen
de aflossing en elke uitkomst die erop rust ook de aanduiding **geschat**, volgens het
[ontwerp](../../../../docs/ontwerp/design.md#6-onzekerheid). Dezelfde regel vervangt de opsomming
in [Doel en gegevens](../../../../docs/theorie/ondernemingen/doel-en-gegevens.md) onder **Leaserente telt één keer**.

Het voorbehoud **vóór leasebetalingen** vervalt alleen voor de jaren met een onderbouwde
aflossing. Bij Shell blijven in de tienjaarsweergave 2019 en 2020 open.

## Bronproef Shell

De vier Nederlandse ESEF-publicaties in [bronselectie `loop-65`](../../../../docs/broncache.md)
(levering 1) bevatten beide posten. Zoek in de gekoppelde XBRL-JSON onder `facts` op
`dimensions.concept`. De feit-id’s hieronder verwijzen naar de tekstblokken.
Voor 2022 staan de laatste twaalf tekens van de lange id’s vermeld.

- **Betaald** staat in `ifrs-full:DisclosureOfLeasesExplanatory`, in de zin met
  “total cash outflow in respect of leases”. Het bedrag omvat hoofdsom en rente.
- **Rentelast** staat in `ifrs-full:DisclosureOfInterestExpenseExplanatory`, in de rij
  “Interest expense related to leases”. Lees de kolom van hetzelfde boekjaar.
  Voor 2021 komen beide vergelijkende cijfers uit het verslag over 2022.

Alle bedragen zijn in miljoenen USD. De geschatte aflossing is het verschil tussen de twee posten.

| Boekjaar | ESEF | Feit betaald | Betaald | Feit rentelast | Rentelast | Geschatte aflossing |
|---|---|---|---:|---|---:|---:|
| 2021 | [2022][esef22] | `…a707fdc6d95b` | 6.777 | `…aad0a50a2539` | 1.987 | 4.790 |
| 2022 | [2022][esef22] | `…a707fdc6d95b` | 6.280 | `…aad0a50a2539` | 1.724 | 4.556 |
| 2023 | [2023][esef23] | `f-558` | 7.512 | `f-549` | 1.772 | 5.740 |
| 2024 | [2024][esef24] | `f-572` | 6.891 | `f-560` | 1.722 | 5.169 |
| 2025 | [2025][esef25] | `f-570` | 7.127 | `f-558` | 1.866 | 5.261 |
| **Samen** | | | **34.587** | | **9.071** | **25.516** |

[esef22]: https://filings.xbrl.org/21380068P1DRHMJ8KU70/2022-12-31/ESEF/NL/0/shel-2022-12-31-en.json
[esef23]: https://filings.xbrl.org/21380068P1DRHMJ8KU70/2023-12-31/ESEF/NL/0/shel-2023-12-31-en.json
[esef24]: https://filings.xbrl.org/21380068P1DRHMJ8KU70/2024-12-31/ESEF/NL/0/shel-2024-12-31-en.json
[esef25]: https://filings.xbrl.org/21380068P1DRHMJ8KU70/2025-12-31/ESEF/NL/0/shel-2025-12-31-en.json

**Waarom alleen de aflossing extra meetelt.** De verslagen over 2022 en 2023 plaatsen
de volledige leasebetaling onder financiering, ook voor het vergelijkende jaar 2021
in het verslag over 2022. De kasstroomstaat splitst daar aflossingen en betaalde
rente. In 2024 en 2025 verwijst de toelichting op leases expliciet naar beide regels. De betaalde
rente (`ifrs-full:InterestPaidClassifiedAsFinancingActivities`) bedraagt achtereenvolgens
4.014, 3.677, 4.441, 4.557 en 4.104. [Stap 06a](../06a-kas-na-leases/spec.md#bronproef)
trekt deze 20.793 al af. Een extra aftrek van de volledige leasebetaling zou de leaserente
dubbel tellen. In deze ESEF-publicaties is geen afzonderlijke leaseaflossing of betaalde
leaserente gevonden.

**Controle.** Shells [20-F over 2025](https://www.sec.gov/Archives/edgar/data/1306965/000162828026017024/shel-20251231.htm)
bevestigt de betaling van 7.127 (noot 22), de rentelast van 1.866 (noot 10) en de
4.104 betaalde rente in de kasstroomstaat (ESEF-feit `f-450`). De 20-F dient alleen als controle.
De rentelast bewijst niet hoeveel leaserente in dat jaar is betaald.

**Uitkomst.** Over vijf jaar resteert 149.133 − 25.516 = **123.617** tegenover 117.780
groepswinst. In 2025 resteert 21.768 − 5.261 = **16.507** tegenover 18.119 groepswinst.
De 2.625 aan niet in te delen ontvangsten kan het verschil van 1.612 overbruggen.
Het oordeel over dat jaar blijft open.

## Methode

Normalisatie bepaalt de extra aftrek volgens de [architectuur](../../../../CLAUDE.md#architectuur)
en [Doel en gegevens](../../../../docs/theorie/ondernemingen/doel-en-gegevens.md).
Een passend XBRL-bedrag gaat per post voor. Erwin staat op 22 december 2026 alleen voor
09j toe om bij ontbreken daarvan de leasebetaling en, onder de volgende voorwaarden,
de rentelast op leases uit een XBRL-tekstblok te gebruiken.

1. Gebruik de gerapporteerde aflossing als die beschikbaar is. Neem alleen bedragen
   mee waarvan betekenis, boekjaar, valuta, schaal en indeling onder financiering vaststaan.
2. Bevat de leasebetaling aantoonbaar rente die AIMM al aftrekt, trek dan alleen
   de betaling min de betaalde leaserente extra af. Ontbreekt de betaalde leaserente,
   dan mag de rentelast op leases als schatting dienen. Beide posten moeten uit
   dezelfde publicatie en dezelfde periode komen.
3. Bij onduidelijke overlap of ontbrekende benodigde rente blijft de aflossing open
   met de reden. Een ontbrekend bedrag telt nooit als nul.

## Afbakening

- [ASML 2025](https://filings.xbrl.org/724500Y6DUVHQD6OXN27/2025-12-31/ESEF/NL/0/asml-2025-12-31-1-en.json)
  meldt in toelichting 14 (`f-680`, rij *Total cash flows*) 88,7 miljoen EUR aan
  leasebetalingen. De kasstroomstaat voegt aflossingen op schulden en leases samen
  (`f-582`). Welk deel van de 88,7 onder financiering valt, blijft open.
- Bij TotalEnergies en Airbus blijft de aflossing open. Ahold Delhaize en Heineken
  melden een directe post. Hun bedragen blijven gelijk.
- Dezelfde regel geldt voor alle ondernemingen met Europese IFRS-verslaggeving.
  US GAAP valt buiten deze stap. Andere jaarcijfers blijven gelijk.

## Acceptatietest eigenaar

1. Open **Verdienkracht** van Shell over 2021–2025. Controleer **105,0%** en
   **Meer kas dan winst**. De tegel **Kas na leases en rente** en de waterval tonen
   voor 2025 **16.507 miljoen USD**. Controleer dat **afgeleid uit toelichting** en
   **geschat** gelden voor verhouding, oordeel, beide weergaven van het bedrag en de
   verandering sinds 2024. Controleer in **Doel en gegevens** dat de regel voor
   **geschat** alle uitkomsten omvat die op de geschatte aflossing rusten.
   Kies tien jaar en controleer **vóór leasebetalingen (2019–2020)**.
2. Volg onder **Bekijk bedragen** per jaar de twee ESEF-bronverwijzingen naar de posten
   in de tabel. Controleer voor 2025 de **geschatte** aflossing van 7.127 − 1.866 =
   **5.261 miljoen USD** en het open oordeel wegens de 2.625 aan oningedeelde ontvangsten.
3. Controleer bij Ahold Delhaize voor 2025 **1.944 miljoen EUR** zonder beide markeringen.
4. Open bij ASML **Bekijk bedragen**. **Leasebetalingen** voor 2025 blijft open
   omdat de toerekening aan financiering niet vaststaat.
