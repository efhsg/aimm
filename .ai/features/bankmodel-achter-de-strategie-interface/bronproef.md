# Bronproef: het bankmodel achter de strategie-interface

30 december 2026, op `6ea63ef` (live). De proef leest alleen: de code van
[banken.py](../../../backend/aimm/normalisatie/banken.py) en de vaste lijst `loop-65` uit de gedeelde broncache,
genormaliseerd zonder netwerk en zonder database. Daarbij is geteld welke afleiding elke bank gebruikt.

## Wat het bankmodel nu doet

`banken.py` (319 regels) bepaalt voor een bank de inkomsten, de bedrijfskosten en het resultaat vóór belasting. Voor
een Amerikaanse bank komen de bedragen uit SEC/XBRL met de koppeltabel. Voor een Europese bank bewijzen de
rekenrelaties van de publicatie welk totaal past (`_passend`), en waar een passend kostentotaal ontbreekt, leidt
`_afleiding` de kosten af uit twee posten. Die functie heeft twee takken, elk voor een eigen presentatiewijze. Beide
staan als voorwaarden onder elkaar in dezelfde functie, met één naam in de herkomst: `kosten_volgens_verankering`.

De architectuur vraagt strategieën per presentatiewijze achter één interface. Ondernemingen hebben die
([strategieen](../../../backend/aimm/normalisatie/ondernemingen/strategieen/__init__.py), vijf modules), de
boekwaarde, de kas en de afschrijvingen ook. Het bankmodel niet, en de architectuurcontrole eist het daar niet:
`regels.toml` noemt alleen `normalisatie/ondernemingen/strategieen` als verplicht.

## De banken in de gedeelde broncache

De lijst `loop-65` (SHA-256 `6ff48256…cbdcd`) heeft twintig leveringen: tien ondernemingen, vijf banken en vijf
verzekeraars.

| Bank | Bron | Boekjaren | Inkomsten | Bedrijfskosten |
|---|---|---|---|---|
| ING (`INGA.AS`) | ESEF | 7 | passend totaal `Revenue` | afgeleid: `OperatingExpense` − de eigen post voor de toevoeging aan de kredietvoorziening |
| ABN AMRO (`ABN.AS`) | ESEF | 6 | passend totaal `RevenueAndOperatingIncome` | passend totaal `OperatingExpense` |
| Nordea (`NDA-FI.HE`) | ESEF | 7 | passend totaal `RevenueAndOperatingIncome` | passend totaal `OperatingExpense` |
| Santander (`SAN.MC`) | ESEF | 8 | passend totaal `GrossProfit` | afgeleid: `AdministrativeExpense` + `DepreciationAndAmortisationExpense` |
| Bank of America (`BAC.US`) | SEC | 19 | koppeltabel | koppeltabel |

Bij ING geven drie van de twaalf gelezen staten geen passend totaal en geen afleiding; die jaren houden hun reden.
Alleen Bank of America staat in de app van de belegger.

Er zijn dus drie presentatiewijzen bij vier Europese banken: het kostentotaal staat er rechtstreeks, het bevat de
kredietlast, of het ontbreekt en beheerskosten en afschrijvingen staan los.

## Toets aan de vier criteria

De maatstaf is een betrouwbare kwaliteits- en prijsanalyse. Deze stap wijzigt geen bedrag.

| Criterium | Oordeel nu | Reden |
|---|---|---|
| 1. Permanent | deels | De opbouw rust op afspraak. De architectuurcontrole bewaakt de strategiemap van ondernemingen, niet die van banken. |
| 2. Generiek | deels | Een bank met een vierde presentatiewijze vraagt een wijziging binnen `_afleiding`, tussen de voorwaarden van de andere twee. Bij ondernemingen is dat een nieuw bestand. |
| 3. Robuust | voldoet, met één kanttekening | Wat niet eenduidig te bewijzen is, blijft open met zijn reden. De kanttekening: `banken.py` vangt vier soorten fouten en meldt dan "geen bruikbare jaarcijfers", ook als de oorzaak een fout in de code is. |
| 4. Voldoende | niet van toepassing | De stap voegt geen veld toe. |

**Aanpassing bij 1 en 2.** Elke presentatiewijze wordt een eigen strategie met één ingang. Na de oplevering voegt de
monitor de map toe aan de verplichte strategiemappen van de architectuurcontrole.

## Wat bewust niet wordt gedaan

- **De foutafhandeling aanscherpen.** Een smallere vangst maakt van een nette reden een foutpagina voor de belegger
  zodra een levering een onverwachte vorm heeft. Dat vraagt een eigen afweging en een eigen proef.
- **Verzekeraars.** Het model is 65 regels en kent geen afleiding per presentatiewijze.
- **De SEC-route van een bank.** Die gebruikt de koppeltabel en heeft geen presentatiewijzen.
- **Een andere naam in de herkomst.** De reeks noemt nu één strategie, `kosten_volgens_verankering`. Een naam per
  strategie wijzigt de opgeslagen reeks en wat de belegger bij de herkomst leest.

## Aannames en risico's

- **Vier Europese banken is weinig.** De vergelijking bewijst dat deze vier gelijk blijven, niet dat elke denkbare
  bank dat doet. De voorwaarden zelf wijzigen daarom niet; alleen hun plek.
- **De volgorde van de strategieën** bepaalt de uitkomst als er meer dan één past. Nu sluiten de takken elkaar uit
  door hun voorwaarden; de bouwer toont dat dit zo blijft.
- **Geen van de Europese banken staat in de app.** Een fout zou de belegger pas zien als hij zo'n bank toevoegt. De
  vergelijking op de vaste lijst is daarom het enige bewijs.
