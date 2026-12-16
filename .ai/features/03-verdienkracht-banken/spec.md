# Stap 3 — Verdienkracht van banken

**Status:** concept

## Resultaat

**Hoeveel van elke 100 aan inkomsten besteedt de bank aan haar bedrijfsvoering?**
In **Verdienkracht** ziet de belegger de [kostenratio](../../../docs/theorie/banken/rekenkader.md)
over maximaal vijf opeenvolgende boekjaren. Een lagere ratio betekent minder
kosten per 100 aan inkomsten. Wat resteert is nog geen winst.

Bij een bank vervangt de kostenratio de operationele marge en de kostenverdeling.
Toon per jaar één staaf vanaf nul. De tabel toont de netto rentebaten, overige
baten, totale inkomsten, bedrijfskosten en ratio. Bedragen, valuta, boekjaar,
SEC-publicatie en ophaalmoment maken de uitkomst controleerbaar.
Bij een ontbrekende ratio staat de reden in de tabel en blijft de staaf weg.

## Welke banken?

Het [bronnenonderzoek](bronnenonderzoek.md) ondersteunt de kostenratio voor
banken met bruikbare US GAAP-jaarcijfers bij de SEC. De beschikbaarheid van
deze gegevens bepaalt de dekking, ongeacht de gekozen beursnotering.

Bij een bank zonder SEC-identificatie of geschikte jaarcijfers ziet de belegger
wat ontbreekt en waarom AIMM de kostenratio niet kan bepalen. De volledige
verdeling per 100, inclusief kredietlast en winst, blijft buiten deze stap.
Voor reguliere ondernemingen en verzekeraars verandert het gedrag niet.

## Van bron naar uitkomst

Gebruik de [bestaande architectuur](../../../CLAUDE.md#architectuur).
Normalisatie herkent een bank aan de bestaande EODHD-classificatie en neemt
de CIK uit dezelfde levering over. Ook een al opgeslagen bank krijgt bij
openen de mogelijkheid om met de bestaande ophaalknop SEC-cijfers te laden.
Gebruik daarvoor de [SEC-koppeling](../../../backend/aimm/koppelingen/sec.py).
Bewaar de bronleveringen bij de notering. Heropenen en herberekenen werken
lokaal. Een mislukte verversing laat de vorige reeks en ophaaltijd intact.

Neem voor elk boekjaar de laatste 10-K die dat volledige jaar rapporteert,
inclusief herziene vergelijkingscijfers. Gebruik voor dezelfde groep, periode,
publicatie en valuta de US GAAP-posten `InterestIncomeExpenseNet`,
`NoninterestIncome` en `NoninterestExpense`. De eerste twee vormen samen
de inkomsten. De derde geeft de bedrijfskosten. Bij ontbrekende of tegenstrijdige
bedragen blijft de betreffende waarde onbekend. Vul geen gaten met EODHD.

De bankanalyse berekent de ratio uit de lokaal bewaarde
[jaarbedragen](../../../docs/theorie/banken/doel-en-gegevens.md).
Rond pas op het scherm af. De grafiek en tabel tonen dezelfde opgeslagen uitkomst.

## Rekenproef

Gebruik de [jaarbedragen van Bank of America](bronnenonderzoek.md#welke-bron-kan-aimm-automatisch-gebruiken)
in één kleine proef. Met de verslagen tot en met 2025 levert 2021–2025
**67,03%, 64,71%, 64,07%, 63,12% en 61,65%** op. Neem voor 2024 ook de
eerdere publicatie op met 56.060 miljoen USD netto rentebaten en 45.827 miljoen
overige baten. De herziene cijfers voorkomen dat de grafiek voor 2024
ten onrechte 65,57% toont.

## Acceptatietest eigenaar

1. Open Bank of America vanuit Mijn aandelen, ook als je eerder de uitsluiting zag.
   Kun je de jaarcijfers ophalen en zien hoe de kostenratio zich ontwikkelt?
2. Kun je voor 2025 de 61,65% herleiden tot de drie bedragen en de publicatie?
   Open het aandeel opnieuw. Blijven de cijfers en het ophaalmoment behouden?
3. Open ING of Deutsche Bank. Is bij ontbrekende brongegevens duidelijk waarom
   je geen ratio ziet? Blijven de cijfers van de vorige bank weg?
4. Open een reguliere onderneming. Zie je nog de vertrouwde marge en kostenverdeling?
