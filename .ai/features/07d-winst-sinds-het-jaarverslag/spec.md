# Stap 07d — Winst sinds het jaarverslag

**Status:** accepted · Na [07c](../.archive/07c-actualiteit-van-de-winst/spec.md).

## Resultaat

**Wat verdiende het bedrijf in de laatste twaalf maanden waarover het heeft gerapporteerd?**

[Stap 07c](../.archive/07c-actualiteit-van-de-winst/spec.md) laat zien hoe oud de jaarwinst onder
koers / winst is. Deze stap vervangt die leeftijd waar dat kan door een actueler cijfer.
Dient een onderneming haar tussentijdse cijfers in XBRL in bij de SEC, dan zie ik op **Prijs**
naast koers / winst op de jaarwinst ook koers / winst op de laatste twaalf maanden.

Bij Netflix betaal ik op 21 december 2026 24,9 keer de winst over 2025 van 2,53 USD.
Over de twaalf maanden tot en met 30 september 2026 is de winst ≈ 3,46 USD per aandeel.
Daarop betaal ik ≈ 18,2 keer de winst. Die winst is twee maanden oud in plaats van elf.

Bij Shell Amsterdam betaal ik 15,9 keer de winst over 2025 van 3,00 USD. Het halfjaarbericht
bij de SEC brengt de winst over de twaalf maanden tot en met 30 juni 2026 op ≈ 4,52 USD.
Daarop betaal ik ≈ 10,6 keer de winst. Die winst is vijf maanden oud in plaats van elf.

Europese jaarverslagen in ESEF kennen geen tussentijds bericht in XBRL. Ahold Delhaize en
Sligro dienen ook niets in bij de SEC. Daar blijft koers / winst op de jaarwinst staan, met de
leeftijd uit 07c en de reden erbij.

Er komt geen oordeel bij. De bouwer beslist welke bewerking de software nodig heeft.

## Europese onderneming met een bericht bij de SEC

Shell dient elk jaar een halfjaarbericht in XBRL in bij de SEC, als formulier 6-K. Het
jaarverslag komt bij AIMM uit ESEF. De [architectuur](../../../CLAUDE.md#architectuur) noemt
ESEF voor Europese verslaggeving. **Erwin stond op 22 december 2026 uitdrukkelijk toe** dat
AIMM voor deze stap het tussentijdse XBRL-bericht bij de SEC gebruikt. De jaarcijfers blijven
uit ESEF komen. De toestemming geldt alleen voor tussentijdse berichten in deze stap.

**De koppeling moet bewezen zijn.** ESEF kent de onderneming aan haar LEI, de SEC aan een
eigen nummer. Geen van beide bronnen noemt het kenmerk van de andere, en EODHD levert het
SEC-nummer niet bij een Europese notering. Een naam levert alleen een kandidaat op.
De koppeling staat pas vast als het jaarverslag bij de SEC over hetzelfde boekjaar dezelfde
bedragen meldt als het ESEF-jaarverslag, voor dezelfde begrippen en perioden, waaronder de
winst per aandeel. Wijkt een bedrag af of ontbreekt dat jaarverslag, dan gebruikt AIMM het
tussentijdse bericht niet en meldt het de reden.

## Uitgangspunt

Deze stap bouwt voort op 07 en 07c: dezelfde koers, wisselkoers, aandelensoort en keuze van
het begrip winst per aandeel. Voor het aantal aandelen gebruikt AIMM al 10-Q-gegevens
uit SEC Companyfacts. De jaarwinst en de tegels van 07 blijven gelijk. Bij een Europese
onderneming blijft de jaarwinst het bedrag uit ESEF.

## Weergave

Het [ontwerp voor Prijs na 07c–07g](../../../docs/ontwerp/prijs-07c-07g/design.md) toont deze stap
in de [schets voor Shell](../../../docs/ontwerp/prijs-07c-07g/shell.html), samen met de andere stappen.
Erwin koos daarin op 23 december 2026 de brede tegel voor koers / winst. De tekst hieronder volgt die keuze.

Volg het [ontwerp van AIMM](../../../docs/ontwerp/design.md), vooral
[Prijs](../../../docs/ontwerp/design.md#prijs) en [onzekerheid](../../../docs/ontwerp/design.md#6-onzekerheid).

**Tegel koers / winst.** Waar 07 het jaarpunt toont, blijft het staan. Deze stap voegt aan de schaal van de
brede tegel één punt toe: open, gestreept en met `≈`. Bij Netflix staat erboven `≈ 18,2` en
eronder "12 maanden t/m september 2026" met de leeftijd, "2 maanden oud".
De tegel heet dan "Koers / winst, op twee winsten". De statusregel legt `≈` één keer uit.
De band, de dag van de koers en het punt van de jaarwinst blijven zoals 07c ze toont.

**Kaart "Is deze prijs hoog voor dit bedrijf?"** Rechts staat in de kolom met de datum van
de slotkoers, zoals "21 dec 2026", een punt op de laatste twaalf maanden, met `≈`, zijn einddatum en zijn leeftijd.
Zijn beide punten zichtbaar, dan wijst een gestreepte pijl van de jaarwinst naar dit punt.

**Tegel "Verwaterde winst per aandeel".** De jaarwinst en die van het jaar ervoor blijven staan zoals nu.
Ernaast komen in een eigen vlak twee staven: de winst van het lopende boekjaar tot en met het laatste bericht en dezelfde
periode een jaar eerder. Het vlak noemt de periode, zoals "eerste halfjaar". De statusregel
noemt beide bedragen en dat ze niet op jaarbasis staan. Het zijn
twee van de drie bedragen van de optelling. Bij Shell: "eerste halfjaar 2026: 2,91 tegen 1,39 USD".
Bij Netflix: "eerste negen maanden 2026: 2,90 tegen 1,97 USD". Erwin koos dit op 23 december 2026.
De staven per boekjaar uit de schets horen bij [07f](../07f-koers-tegenover-gemiddelde-winst/spec.md).

**Zonder tussentijds bericht** ontbreekt die regel en staat in de statusregel van de tegel
koers / winst één reden, zoals
"geen tussentijdse cijfers in XBRL" of "geen bericht na het jaarverslag".

Na een geslaagde zoekopdracht bij de SEC zie ik de zoekdatum bij de twaalfmaandswinst
of de reden waarom die ontbreekt. Bij hergebruik blijft die datum staan. **Opnieuw ophalen** van de jaarcijfers
vernieuwt ook de zoekopdracht naar tussentijdse berichten.

**Bekijk bedragen** toont de drie bedragen van de optelling met hun periode, publicatie en
**Herkomst**, en daarna de som en koers / winst.

## Methode

**Bron.** Gebruik alleen XBRL-bedragen uit tussentijdse berichten bij de SEC: het 10-Q, en
het 6-K van een buitenlandse onderneming. Een bedrag uit een persbericht, een tekstblok of
van een dataleverancier telt niet. Bij een Europese onderneming geldt eerst de
[bewezen koppeling](#europese-onderneming-met-een-bericht-bij-de-sec).

**Winst van de laatste twaalf maanden.** Tel drie rechtstreeks gerapporteerde bedragen van
hetzelfde begrip als in 07 op:

    jaarwinst per aandeel van het laatste boekjaar
    + winst per aandeel van het lopende boekjaar tot en met het laatste bericht
    − winst per aandeel over dezelfde periode een jaar eerder

Neem de vergelijkende periode uit het nieuwste bericht. Zo staan beide perioden op dezelfde
aandelenbasis. Bepaal volgens [07b](../.archive/07b-prijs-in-perspectief/spec.md) welke
splitsingen al zijn verwerkt. Reken voor de som de jaarwinst zo nodig om naar de basis
van het tussentijdse bericht. Breng voor koers / winst de som en de koers op dezelfde
basis. Toon de toegepaste factor bij **Bekijk bedragen**.
Ontbreekt één van de drie bedragen, dan blijft de uitkomst open. Leid geen ontbrekend
kwartaal af uit andere posten.

**Status.** De som is een schatting en krijgt `≈`. Winst per aandeel is per periode berekend
met een eigen gemiddeld aantal aandelen en telt daardoor niet exact op.

**Wanneer.** Reken alleen als het laatste tussentijdse XBRL-bericht in de levering een periode dekt die na het
laatste boekjaar eindigt. Anders blijft de jaarwinst het enige cijfer.

**Koers / winst.** Deel de koers van 07 door de som, met dezelfde rekendatum en wisselkoers.
Beoordeel beide perioden afzonderlijk. Ook bij verlies of nul winst over het boekjaar
krijgt een positieve twaalfmaandswinst een eigen punt.

**Plaats.** Volg de [architectuur](../../../CLAUDE.md#architectuur). Normalisatie bepaalt de
drie bedragen per publicatie en periode, Analyse rekent en bewaart de uitkomst bij Prijs,
Rapportage toont. Het ophalen loopt via de applicatie en eerst via Opslag.

## Wanneer een uitkomst open blijft

| Situatie | Wat ik zie |
|---|---|
| Nog niet bij de SEC gezocht of de zoekopdracht is mislukt | De beschikbare jaarcijfers blijven zichtbaar, ook die uit ESEF. De twaalfmaandswinst blijft open met "nog niet bij de SEC gezocht" of "zoeken bij de SEC mislukt" en een verwijzing naar **Opnieuw ophalen** van de jaarcijfers |
| Na een geslaagde zoekopdracht bij de SEC geen tussentijds XBRL-bericht gevonden | Alleen de jaarwinst, met "geen tussentijdse cijfers in XBRL" |
| Europese kandidaat met een tussentijds XBRL-bericht over een periode na het boekjaar, maar het SEC-jaarverslag ontbreekt of wijkt af van ESEF | Alleen de jaarwinst, met "koppeling aan de SEC niet bevestigd" en wat ontbreekt of afwijkt |
| Wel tussentijdse XBRL-berichten, maar geen over een periode na het boekjaar | Alleen de jaarwinst, met "geen bericht na het jaarverslag" |
| Eén van de drie bedragen ontbreekt | Twaalfmaandswinst open met het ontbrekende bedrag en zijn periode |
| Perioden sluiten niet op elkaar aan | Open met de reden |
| Aandelenbasis van jaarwinst en tussentijds bericht onzeker | Open met de reden uit 07b |
| Verlies of nul winst over de twaalf maanden | Het bedrag per aandeel, zonder koers / winst over die periode |
| Koers, wisselkoers, eenheid of aansluiting op de aandelenbasis van de koers onzeker | Alleen de getroffen verhouding blijft open met de reden van 07. De vastgestelde winst blijft zichtbaar |
| Banken en verzekeraars | De melding van 07 |

## Bronproef

Gedaan op 22 december 2026 met de XBRL-gegevens van de SEC.

**Netflix.** Verwaterde winst per aandeel, `us-gaap:EarningsPerShareDiluted`
([SEC](https://data.sec.gov/api/xbrl/companyconcept/CIK0001065280/us-gaap/EarningsPerShareDiluted.json)).

| Periode | Bedrag | Publicatie |
|---|---:|---|
| 2025 | 2,53 USD | 10-K van 23 januari 2026 |
| 1 januari – 30 september 2026 | 2,90 USD | 10-Q van 21 oktober 2026 |
| 1 januari – 30 september 2025 | 1,97 USD | 10-Q van 21 oktober 2026, vergelijkend |

2,53 + 2,90 − 1,97 = **3,46 USD**. Het 10-Q van oktober 2025 meldde voor dezelfde periode
19,67 USD, van vóór de splitsing van tien voor één. Daarom komt het vergelijkende bedrag uit
het nieuwste bericht. Met de slotkoers van 63,07 USD op 21 december is koers / winst **18,2**.

[Macrotrends](https://www.macrotrends.net/stocks/charts/NFLX/netflix/eps-earnings-per-share-diluted)
publiceert voor de twaalf maanden tot en met 30 september 2026 eveneens **3,46 USD**
verwaterde winst per aandeel. Dit bedrag dient alleen ter controle.

**Walmart.** Boekjaar tot en met januari 2026: 2,73 USD. Lopend boekjaar tot en met
31 oktober 2026: 2,09 USD, een jaar eerder 2,20 USD
([SEC](https://data.sec.gov/api/xbrl/companyconcept/CIK0000104169/us-gaap/EarningsPerShareDiluted.json)).
De som is **2,62 USD**.

**Disney.** Het boekjaar loopt tot eind september en AIMM toont al de winst over 2026.
Het eerste kwartaal daarna is nog niet om. De jaarwinst van 5,63 USD blijft het enige cijfer.

**Shell.** Het [halfjaarbericht van 30 juli 2026](https://www.sec.gov/Archives/edgar/data/1306965/000162828026050763/0001628280-26-050763-index.html)
meldt in XBRL `ifrs-full:DilutedEarningsLossPerShareFromContinuingOperations`:
2,91 USD over het eerste halfjaar van 2026 en 1,39 USD een jaar eerder. Met de jaarwinst van
3,00 USD is de som 3,00 + 2,91 − 1,39 = **4,52 USD**. Op 21 december is dat
44,62 EUR × 1,07044 / 4,52 = **10,6**, tegenover 15,9 op de jaarwinst. De winst van de
aandeelhouders verdubbelde van 8.381 naar 16.515 miljoen USD.

*Waarom juni?* De [vooruitblik van 7 oktober](https://www.sec.gov/Archives/edgar/data/1306965/000117184326006483/f6k_100726.htm)
bevat verwachtingen. Het [6-K van 29 oktober](https://www.sec.gov/Archives/edgar/data/1306965/000162828026068044/0001628280-26-068044-index.htm)
bevat in bijlage 99.2 wel de negenmaandscijfers, maar de SEC vermeldt geen iXBRL of
XBRL-bestanden. Bij het halfjaarbericht is die bijlage als iXBRL gemarkeerd.

*De koppeling.* Zoeken op de ISIN GB00BP6MXD84 bij EODHD geeft vier noteringen, geen
Amerikaanse en geen SEC-nummer. Het bericht bij de SEC noemt geen LEI en geen ISIN.
Het [20-F over 2025](https://data.sec.gov/api/xbrl/companyconcept/CIK0001306965/ifrs-full/ProfitLossAttributableToOwnersOfParent.json)
meldt wel dezelfde bedragen als het ESEF-jaarverslag: 3,00 USD winst per aandeel en
17.837 miljoen USD winst van de aandeelhouders over 2025, en 16.094 over 2024.

*Let op de bron.* De verzamelde SEC-gegevens bevatten op 22 december 2026 de bedragen uit het
halfjaarbericht van 2026 nog niet, die van 2025 wel. De bedragen hierboven komen uit het
bericht zelf.

**ASML** meldt bij de SEC alleen in het jaarverslag (20-F) een winst per aandeel in XBRL.

**Een dataleverancier volstaat niet.** EODHD levert winst per aandeel per kwartaal, zonder valuta.
Voor Shell tellen de vier kwartalen van 2025 op tot 3,14 tegenover 3,00 USD in het jaarverslag.
Voor Sligro staan er 0, 0,03 en 1,3 bij kwartalen waarover Sligro niet rapporteert.

## Acceptatietest eigenaar

Open in **Mijn aandelen** de aandelen hieronder en kies **Prijs**. Bij eerder opgehaalde
jaarcijfers zonder SEC-zoekopdracht controleer ik of de jaarwinst en "nog niet bij de SEC gezocht"
zichtbaar zijn. Ik kies dan eerst **Opnieuw ophalen** van de jaarcijfers. Mislukt het zoeken,
dan blijft de jaarwinst zichtbaar met "zoeken bij de SEC mislukt" en **Opnieuw ophalen**.
Na een geslaagde zoekopdracht vergelijk ik met de tabel. De waarden gelden bij de
slotkoersen van 21 december 2026. Toont het scherm een latere datum, dan wijken koers / winst en de
leeftijd af. De winst over twaalf maanden verandert niet door een nieuwere koers.
De voorbeelden gelden voor de berichten uit de bronproef. Bij een nieuwere verslagperiode
controleer ik de som met de bedragen uit het nieuwere XBRL-bericht.

| Aandeel | Op de jaarwinst | Op de laatste twaalf maanden | Wat ik zie |
|---|---:|---:|---|
| Netflix · VS | 24,9 | ≈ 18,2 | ≈ 3,46 USD tot en met 30 september 2026, 2 maanden oud |
| Disney · VS | ongewijzigd | — | "geen bericht na het jaarverslag" |
| Ahold Delhaize · Amsterdam | 14,3 | — | "geen tussentijdse cijfers in XBRL" |
| Sligro · Amsterdam | 16,9 | — | "geen tussentijdse cijfers in XBRL" |
| Shell · Amsterdam | 15,9 | ≈ 10,6 | ≈ 4,52 USD tot en met 30 juni 2026, 5 maanden oud |

1. **Netflix.** In **Bekijk bedragen** reken ik na: 2,53 + 2,90 − 1,97 = 3,46 en
   63,07 / 3,46 = 18,2. Bij 1,97 zie ik dat het uit het 10-Q van oktober 2026 komt.
   De tegel winst per aandeel noemt "eerste negen maanden 2026: 2,90 tegen 1,97 USD".
2. **Shell.** In **Bekijk bedragen** reken ik na: 3,00 + 2,91 − 1,39 = 4,52 en
   44,62 × 1,07044 / 4,52 = 10,6. Bij 3,00 staat het ESEF-jaarverslag, bij 2,91 en 1,39 het
   halfjaarbericht bij de SEC. Ik zie waarmee de koppeling is bevestigd.
   De tegel winst per aandeel noemt "eerste halfjaar 2026: 2,91 tegen 1,39 USD".
3. Het punt van de jaarwinst, de band en de punten van 07b en 07c houden hun waarde.
4. Bij Netflix en bij de melding voor Disney zie ik de SEC-zoekdatum. Na **Opnieuw ophalen**
   van de jaarcijfers zie ik de datum van de nieuwe geslaagde zoekopdracht.
5. Bekijk Prijs op een telefoon. Beide getallen blijven leesbaar met hun datum.

**Proef in de Loop.** Reken met vastgelegde bronleveringen, zonder ze op te halen.

| Aandeel | Verwacht |
|---|---|
| Walmart | ≈ 2,62 USD tot en met 31 oktober 2026 |
| Netflix, in het 10-Q van oktober 2026 ontbreekt alleen de vergelijkende 1,97 USD | Open omdat de verwaterde winst per aandeel over 1 januari – 30 september 2025 ontbreekt |
| Shell, met een SEC-jaarverslag waarin de winst per aandeel afwijkt | Alleen 15,9, met "koppeling aan de SEC niet bevestigd" |
| Bank of America | De melding van 07 |

## Buiten deze stap

- Jaarcijfers van Europese ondernemingen uit de SEC. Die blijven uit ESEF komen.
- Halfjaarberichten zonder XBRL, ook als pdf of persbericht.
- Cijfers per kwartaal van een dataleverancier.
- Verwachte winst van analisten of van het bedrijf.
- Kas, marge of rendement over de laatste twaalf maanden. Verdienkracht blijft op jaarcijfers.
- Banken en verzekeraars.
