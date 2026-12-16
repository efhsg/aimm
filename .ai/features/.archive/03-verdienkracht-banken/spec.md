# Stap 3 — Verdienkracht van banken

**Status:** accepted

## Resultaat

**Hoeveel van elke 100 aan inkomsten besteedt de bank aan haar bedrijfsvoering?**
In **Verdienkracht** ziet de belegger de [kostenratio](../../../../docs/theorie/banken/rekenkader.md)
over maximaal vijf opeenvolgende boekjaren. Een lagere ratio betekent minder
kosten per 100 aan inkomsten. Wat resteert is nog geen winst.

Bij een bank vervangt de kostenratio de operationele marge en de kostenverdeling.
Toon per jaar één staaf vanaf nul. De tabel toont de netto rentebaten, overige
baten, totale inkomsten, bedrijfskosten en ratio. Bedragen, valuta, boekjaar,
SEC-publicatie en ophaalmoment maken de uitkomst controleerbaar.
Bij een ontbrekende ratio staat de reden in de tabel en blijft de staaf weg.
Verschilt de verslaggevingsgrondslag of is de vergelijkbaarheid onzeker?
Behoud de jaarratio’s en vermeld bij de grafiek tussen welke jaren dit speelt
en waarom het verschil daar geen conclusie over de efficiëntie toelaat.

## Welke banken?

Het [bronnenonderzoek](bronnenonderzoek.md) ondersteunt de kostenratio voor
banken met bruikbare US GAAP-jaarcijfers bij de SEC. De beschikbaarheid van
deze gegevens bepaalt de dekking, ongeacht de gekozen beursnotering.

Is er nog geen reeks voor deze notering? Leg uit waarom de ratio ontbreekt
als de SEC-identificatie of bruikbare jaarcijfers ontbreken.
De volledige verdeling per 100, inclusief kredietlast en winst, blijft buiten deze stap.
Voor reguliere ondernemingen en verzekeraars verandert het gedrag niet.

## Van bron naar uitkomst

Gebruik de [bestaande architectuur](../../../../CLAUDE.md#architectuur).
Normalisatie herkent een bank aan de bestaande EODHD-classificatie en neemt
de CIK uit dezelfde levering over. Ook een al opgeslagen bank krijgt bij
openen de mogelijkheid om met de bestaande ophaalknop SEC-cijfers te laden.
Gebruik daarvoor de [SEC-koppeling](../../../../backend/aimm/koppelingen/sec.py).
Bewaar de bronleveringen bij de notering. Heropenen en herberekenen werken
lokaal. Zonder bruikbare nieuwe SEC-levering is de verversing mislukt,
bijvoorbeeld als de CIK in EODHD wegvalt. Meld de reden en blijf voor die
notering de vorige reeks met het oorspronkelijke ophaalmoment tonen.

Neem voor elk boekjaar de laatste 10-K die dat volledige jaar rapporteert,
inclusief herziene vergelijkingscijfers. Gebruik voor dezelfde groep, periode,
publicatie en valuta de US GAAP-posten `InterestIncomeExpenseNet`,
`NoninterestIncome` en `NoninterestExpense`. De eerste twee vormen samen
de inkomsten. De derde geeft de bedrijfskosten. Een geldige nieuwe publicatie
telt ook als een bedrag ontbreekt of tegenstrijdig is. Laat die waarde
onbekend en vul haar niet aan uit een oudere publicatie of EODHD.

De bankanalyse berekent de ratio uit de lokaal bewaarde
[jaarbedragen](../../../../docs/theorie/banken/doel-en-gegevens.md).
Rond pas op het scherm af. De grafiek en tabel tonen dezelfde opgeslagen uitkomst.

## Rekenproef

Gebruik de [jaarbedragen van Bank of America](bronnenonderzoek.md#welke-bron-kan-aimm-automatisch-gebruiken)
in één kleine proef. Met de verslagen tot en met 2025 levert 2021–2025
**67,03%, 64,71%, 64,07%, 63,12% en 61,65%** op. Neem voor 2024 ook de
eerdere publicatie op met 56.060 miljoen USD netto rentebaten en 45.827 miljoen
overige baten. De herziene cijfers voorkomen dat de grafiek voor 2024
ten onrechte 65,57% toont. De herziening in het verslag van 2025 omvat
2023 en 2024. Bij de daling van 2022 naar 2023 moet zichtbaar zijn dat
de vergelijkbaarheid onzeker is.

Controleer eenmaal dat na het wegvallen van de CIK bij verversen van
dezelfde notering de vijf jaren en het oorspronkelijke ophaalmoment
zichtbaar blijven met de melding dat verversen mislukte.

## Acceptatietest eigenaar

1. Open Bank of America vanuit Mijn aandelen, ook als je eerder de uitsluiting zag.
   Kun je de jaarcijfers ophalen en zien hoe de kostenratio zich ontwikkelt?
2. Kun je voor een getoond boekjaar de kostenratio narekenen met de drie
   bedragen uit de vermelde publicatie?
   Open het aandeel opnieuw. Blijven de cijfers en het ophaalmoment behouden?
3. Open ING of Deutsche Bank. Is bij ontbrekende brongegevens duidelijk waarom
   je geen ratio ziet? Blijven de cijfers van de vorige bank weg?
4. Open een reguliere onderneming. Zie je nog de vertrouwde marge en kostenverdeling?
