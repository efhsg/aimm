# Bedrijfsresultaat afleiden uit XBRL

**Status:** accepted

## Resultaat

In **Verdienkracht → Bekijk bedragen** zie ik per boekjaar of het
[bedrijfsresultaat](../../../../docs/theorie/ondernemingen/doel-en-gegevens.md#benodigde-gegevens)
is gerapporteerd, afgeleid of onbekend. Ik kan de afleiding narekenen met de
bronposten, publicatie, periode en valuta. Bij twijfel zie ik de reden.
Omzet, balans en zelfstandig berekenbare maten blijven beschikbaar.

## Afbakening

Alleen de normalisatie van reguliere ondernemingen kiest per publicatie en
boekjaar een strategie op grond van de verslagstructuur (Strategy pattern).
Twee functies met dezelfde uitvoer volstaan. Geen selectie op onderneming,
ticker of beurs.

1. **Gerapporteerd.** Gebruik het passende standaardfeit
   `ifrs-full:ProfitLossFromOperatingActivities` of `us-gaap:OperatingIncomeLoss`.
   Behoud ook nul en verlies. Bij tegenstrijdig bewijs blijft het resultaat open.
2. **Afgeleid.** Alleen bij afwezigheid van het standaardfeit mag AIMM
   **brutowinst − operationele lasten** gebruiken. De XBRL-presentatie en
   rekenrelaties van dezelfde geconsolideerde resultatenrekening moeten deze
   indeling volledig bevestigen. Controleer met **winst vóór belasting − netto
   niet-operationeel resultaat**, met het teken uit XBRL. Gebruik dezelfde
   periode, dimensies, valuta en schaal. Alleen een eenduidige aansluiting
   binnen de bronprecisie volstaat. Bij ontbrekend bewijs blijft de maat open.

Volg de [onafhankelijke stappen](../../../../CLAUDE.md#architectuur). Ophalen levert
uit dezelfde SEC-indiening de presentatie- en rekenbestanden en de XBRL-feiten
(ook ondernemingsspecifieke) met context, dimensies, eenheid en bronprecisie.
Alleen normalisatie selecteert en beoordeelt de feiten en relaties en bewaart
de keuze en onderbouwing bij de jaarcijfers. Analyse gebruikt de bestaande formules
op de herlezen reeks. Rapportage toont de opgeslagen uitkomst.

## Acceptatietest eigenaar

Open na **Opnieuw ophalen** de bedragen voor 2025 in miljoenen USD.

1. **[Genuine Parts Company (GPC)](https://www.sec.gov/Archives/edgar/data/40987/000004098726000003/R5.htm).**
   De [XBRL-relaties](https://www.sec.gov/Archives/edgar/data/40987/000004098726000003/0000040987-26-000003-index.htm)
   onderbouwen **afgeleid**. Beide routes geven 960,651 uit
   8.940,698 − 7.980,047 en 52,168 − (−908,483). Controleer marge **3,95%**,
   ROCE **8,83%** en ongewijzigde omloop **223,29**.
2. **[Shell](https://filings.xbrl.org/21380068P1DRHMJ8KU70/2025-12-31/ESEF/NL/0/shel-2025-12-31-en.json).**
   De rekenstaat bevat rente in de lasten en voegt rente en overige baten
   samen. De operationele grens is onzeker. Bedrijfsresultaat, marge en ROCE
   blijven open met uitleg. Omzet **266.886** en omloop **91,95** blijven staan.
