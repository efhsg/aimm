# Kas blijft "vóór aflossing van financiële leases" terwijl het verslag bewijst dat die er niet zijn

## Symptoom

Bij Netflix (NFLX, Verenigde Staten) meldt AIMM op de jaarcijfers van 22 december 2026 over
elk boekjaar 2021–2025: "Aflossing van financiële leases: ontbreekt". Daardoor draagt elke
uitkomst die op de kas rust het voorbehoud "vóór aflossing van financiële leases":

- **Verdienkracht.** Kas na leases en rente per jaar en over 2022–2025 (24.927 tegenover
  29.593 miljoen USD, 84,2%). Voor 2023 blijft de conclusie open, terwijl de kas (6.926) boven
  de groepswinst (5.408) ligt.
- **Prijs.** Het kasrendement (3,6% en 2,3%) en de uitkering (minstens 96% van de kas).

De belegger leest zo een onzekerheid die het verslag zelf wegneemt. In het gesprek met de
forensisch accountant van [D2](../../features/.archive/d2-rollen-en-opdracht/spec.md) werd dit
voorbehoud de hoofdbevinding.

## Oorzaak

De [US GAAP-strategie](../../../backend/aimm/normalisatie/ondernemingen/kas/strategieen/us_gaap.py)
zoekt alleen de rechtstreekse post `us-gaap:FinanceLeasePrincipalPayments`. Zonder die post
legt [`Opgave.neem`](../../../backend/aimm/normalisatie/ondernemingen/kasposten.py) vast:
"Geen afzonderlijke XBRL-post". De strategie onderscheidt niet of de post ontbreekt omdat het
verslag haar niet uitsplitst, of omdat de onderneming geen financiële leases heeft.

Netflix bewijst het tweede. In elk 10-K over 2019–2025 sluit de rekenrelatie van de
leasetoelichting: leasekosten (`us-gaap:LeaseCost`) = operationele leasekosten
(`OperatingLeaseCost`) + kortlopende leasekosten (`ShortTermLeaseCost`). Het verslag bevat
geen enkel standaardbegrip voor financiële leases. Onder US GAAP zijn de kosten van een
financiële lease een verplicht deel van die toelichting (ASC 842-20-50-4).

De [analyse](../../../backend/aimm/analyse/kasstroom.py) rekent al goed met wat zij krijgt:
een bekende aftrek van nul neemt het voorbehoud weg, een ontbrekende houdt het in stand.

## Bronproef

Gelezen op 24 december 2026 in de broncache: het register en de vaste lijst `loop-65`, alle
10-K's vanaf boekjaar 2019 van elf Amerikaanse ondernemingen, zonder de bank en de twee
verzekeraars. Per verslag: de
aflossingspost, elk ander standaardbegrip met `FinanceLease` in de naam en de rekenrelatie
van `LeaseCost` met haar bedragen over het boekjaar.

| Onderneming | Aflossing gemeld | Zonder aflossingspost | Uitkomst van de regel hieronder |
|---|---|---|---|
| Netflix | nooit | 2019–2025: leasekosten sluiten zonder financieel deel, geen feit over financiële leases | **bewezen nul, 2019–2025** |
| Walmart, Disney, Ford | 2020–2026, 2020–2026, 2019–2025 | — | ongewijzigd |
| Micron | 2020–2025 | 2026: verplichting uit financiële leases gemeld, geen leasekostenrelatie | open |
| Philip Morris | 2021–2025 | 2019–2020: leasekosten sluiten zonder financieel deel, maar langlopende verplichting uit financiële leases 56 miljoen USD (2019) | open |
| Alphabet | 2024–2025 | 2019–2023: leasekosten sluiten zonder financieel deel, maar verplichting uit financiële leases 2.086 (2021) en 2.142 (2022) miljoen USD | open |
| Apple | nooit | 2020–2026: verplichting uit financiële leases, 1.456 miljoen USD in 2026 | open |
| Nike | nooit | 2021–2026: alleen operationele leasebegrippen, geen totaal van leasekosten met rekenrelatie. Het verslag over 2020 meldt financiële leases onder begrippen van de oude standaard | open |
| Genuine Parts | nooit | 2019–2025: geen totaal van leasekosten met rekenrelatie. Elk verslag meldt een overnamepost onder een begrip voor capital leases van de oude standaard | open |
| UnitedHealth | nooit | 2019–2025: alleen operationele leasebegrippen, geen totaal van leasekosten met rekenrelatie | open |

Alphabet en Philip Morris zijn de tegenproef: de leasekostenrelatie alleen bewijst niets.
Een verslag kan financiële leases op de balans hebben en hun kosten buiten de tabel laten.

Nike is de tegenproef voor de omgekeerde route. Vanaf 2021 meldt Nike geen enkel begrip voor
financiële leases, maar schrijft in elke leasetoelichting: "finance leases were not a material
component of the Company's lease portfolio". Ze bestaan dus. Afwezigheid van begrippen alleen
bewijst evenmin iets.

De leasekosten van Netflix in duizenden USD, uit het verslag waaruit AIMM de kasopgave van
dat jaar neemt:

| Boekjaar | Verslag | Leasekosten | Operationeel | Kortlopend |
|---|---|---:|---:|---:|
| 2021 | 0001065280-24-000030 | 542.570 | 389.805 | 152.765 |
| 2022 | 0001065280-25-000044 | 608.428 | 413.664 | 194.764 |
| 2023 | 0001065280-26-000034 | 638.678 | 430.856 | 207.822 |
| 2024 | 0001065280-26-000034 | 665.973 | 468.282 | 197.691 |
| 2025 | 0001065280-26-000034 | 710.961 | 503.637 | 207.324 |

Het verslag over 2018 (0001065280-19-000043) meldt nog verplichtingen uit financiële leases
onder de oude standaard (28 miljoen USD). De jaren vóór 2019 blijven dus terecht open.

## Gewenst gedrag

1. **De rechtstreekse post gaat voor.** Meldt een actuele opgave
   `us-gaap:FinanceLeasePrincipalPayments`, dan verandert er niets.
2. **Ontbreekt die post, dan is de aflossing nul als de publicatie dat zelf bewijst.** Dat
   vraagt voor dezelfde publicatie, periode en groep alle drie:
   - de rekenrelatie van `us-gaap:LeaseCost` bestaat en sluit op de gemelde bedragen;
   - elk deel is een standaardbegrip voor operationele, kortlopende of variabele leasekosten
     of voor inkomsten uit onderverhuur, vastgelegd in de
     [koppeltabel](../../../backend/aimm/normalisatie/tabellen/us-gaap.json). Een financieel,
     eigen of onbekend deel is geen bewijs;
   - de publicatie meldt geen enkel standaardbegrip voor financiële leases uit de
     koppeltabel, ook niet op de balans of voor een ander jaar. Daartoe horen ook de
     begrippen van de oude standaard (capital leases) en begrippen die financiële leases
     met schuld of met operationele leases samennemen. De bouwer stelt de lijst vast uit de
     taxonomie en toetst haar op de bronproef: Nike 2020 en Genuine Parts houden het bewijs
     tegen.
3. **Anders blijft de aflossing open**, met een reden die zegt wat het bewijs tegenhoudt:
   het verslag meldt financiële leases zonder aflossing, of het licht zijn leasekosten niet
   sluitend toe.
4. **De belegger ziet het bewijs.** De regel toont 0 met de uitleg dat het verslag alleen
   operationele leases toelicht. De herkomst wijst naar de leasekosten en hun delen met hun
   bedragen. De nul is geen gerapporteerde post en staat er ook niet als zodanig.
5. De keuze hoort in de US GAAP-strategie van de normalisatie, met de begrippen in de
   koppeltabel. Analyse, opslag en rapportage volgen wat zij krijgen. Geen herkenning op
   naam, geen uitzondering per onderneming, geen nieuwe bronopvraag en geen tekst uit een
   tekstblok. IFRS kent dit onderscheid niet en verandert niet.

## Acceptatie

1. Open Netflix (NFLX) in **Verdienkracht**, vijf jaar, na de gebruikelijke herberekening.
   Bedragen in miljoenen USD.

   | Boekjaar | Aflossing financiële leases | Kas na leases en rente | Groepswinst | Kas tegenover winst |
   |---|---:|---:|---:|---|
   | 2021 | 0 | hoogstens −132 | 5.116 | minder |
   | 2022 | 0 | 1.619 | 4.492 | minder |
   | 2023 | 0 | 6.926 | 5.408 | **meer** (was: open) |
   | 2024 | 0 | 6.922 | 8.712 | minder |
   | 2025 | 0 | 9.461 | 10.981 | minder |

   Over 2022–2025 blijft het 24.927 tegenover 29.593, 84,2%, minder kas dan winst. Het
   voorbehoud "vóór aflossing van financiële leases" staat nergens meer: niet bij de kas, niet
   bij het kasrendement (3,6% en 2,3%) en niet bij de uitkering. De herkomst van de nul toont
   per jaar de drie bedragen uit de tabel hierboven. Bij tien jaar zijn ook 2019 en 2020
   bewezen nul en blijven de jaren vóór 2019 open.
2. Toon op de opgeslagen selectie en het register dat geen andere onderneming uit de
   bronproef een bewezen nul krijgt en dat de gemelde aflossingen van Walmart, Disney, Ford,
   Micron, Philip Morris en Alphabet gelijk blijven. Verklaar elke andere gewijzigde
   beleggersuitkomst vanuit de bron.
3. Bewaar de kleinste proef voor het ernstigste risico, een onterechte nul: dezelfde sluitende
   leasekosten zonder financieel deel geven nul, en blijven open zodra de publicatie één
   standaardbegrip voor financiële leases meldt (Alphabet 2021).

## Buiten deze reparatie

- **Nike, Genuine Parts en UnitedHealth** blijven open. Zonder sluitend totaal van de
  leasekosten rest alleen de afwezigheid van begrippen, en Nike laat zien dat die niets
  bewijst. Een bewezen nul zou daar onwaar zijn.
- **Apple, en Micron in 2026,** hebben financiële leases zonder afzonderlijke aflossing. Die
  blijft open.
- **Jaren vóór 2019** vallen onder de oude leasestandaard.
