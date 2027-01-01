# Verslaggevingsvaluta bij parallelle bedragen

**Status:** accepted

## Resultaat

Als een onderneming dezelfde jaarrekening in twee valuta publiceert, kan de
belegger de ontwikkeling van omzet, resultaat en kasstromen in de onderbouwde
verslaggevingsvaluta volgen. Zo wordt een gewijzigde omrekening van een oud
boekjaar geen groei of herziening. Bij Samsung kan hij in 2025 de operationele
kasstroom van 85.315.148 miljoen KRW naast de omzet van 333.605.938 miljoen
KRW leggen. SSNLF.US blijft in USD genoteerd.

Normalisatie bepaalt de valuta van de geconsolideerde jaarrekening voor de
publicatie en periode. Dezelfde keuze geldt voor samenhangende jaarbedragen,
balansstanden en winst per aandeel voor Verdienkracht en Prijs. De belegger
kan de keuze herleiden tot de bron, met periode, eenheid en oorspronkelijk
XBRL-bedrag. Analyse gebruikt de opgeslagen keuze. Rapportage volgt de
bestaande weergave van cijfers en voorbehouden uit het [ontwerp](../../../../docs/ontwerp/design.md).

## Beslisgrens

Gebruik de rechtstreeks gerapporteerde valuta waar die eenduidig blijkt.
Bij parallelle opgaven kan samenhangend bewijs uit de opgeslagen bronnen
de keuze dragen. Toets daarbij dezelfde groepsposten en perioden met hun
werkelijke schaal. Een notering, de volgorde van de bedragen of een los
valutalabel van een leverancier beslist dit niet. Een leverancier mag de
keuze ondersteunen zonder de XBRL-bedragen te vervangen. Tekstblokken
tellen voor de valutakeuze niet mee.

Een herhaald vergelijkingsjaar kan bewijs leveren voor een omrekening.
Gebruik de valuta van een ander boekjaar alleen als ook het beoordeelde
jaar die keuze ondersteunt. Behoud echte herzieningen en valutawisselingen.
Is de keuze onvoldoende onderbouwd, laat dan alleen de afhankelijke
uitkomsten open met de reden. Een ontbrekende post mag niet ongemerkt
uit de parallelle valuta komen.

De bestaande voorwaarden voor onder meer vergelijkbaarheid, aandelensoort,
aandelenbasis en wisselkoers blijven gelden. De valutakeuze alleen bewijst
geen bruikbare koers-winstverhouding. Geen nieuwe bronopvraag, reconstructie
uit wisselkoersen of uitzondering per onderneming. Eventuele ontbrekende
prijsgegevens vallen buiten deze stap.

## Bronproef

Op 5026b2ed houdt jaarreeks.py de valuta apart en kan de selectie geen
omzet kiezen. Ook kasstroom.py en per_aandeel.py toetsen op meer dan één
valuta.

Registerlevering 064345292539, Samsung Electronics Co Ltd, SSNLF.US.
De ESEF-groepsfeiten voor omzet (Revenue) hebben dezelfde jaarperiode
en verschillende eenheden. In de tabel is de XBRL-schaal al verwerkt.

| Boekjaar | Verslag | Miljoen KRW | Duizend USD |
|---|---|---:|---:|
| 2021 | 2021 | 279.604.799 | 244.388.604 |
| 2021 | 2022 | 279.604.799 | 216.555.107 |
| 2022 | 2022 | 302.231.360 | 234.079.475 |
| 2022 | 2023 | 302.231.360 | 231.396.319 |
| 2024 | 2024 | 300.870.903 | 220.726.499 |
| 2024 | 2025 | 300.870.903 | 211.599.996 |
| 2025 | 2025 | 333.605.938 | 234.622.273 |

De eerdere levering 2bf83ef798d2 miste het ESEF-verslag over 2024.
De vernieuwde levering maakt de vergelijking ook voor 2024 mogelijk.

In 2022 vermeldt EODHD bij alle drie de jaarstaten USD. De omzet van
302.231.360.000.000 past exact bij KRW en bij geen van beide USD-opgaven.

Voor 2025 dragen de cijfers van dat jaar zelf de keuze voor KRW. Bij EODHD
komen het balanstotaal per 31 december (566.942.110 miljoen KRW) en de
operationele kasstroom exact overeen met de KRW-opgaven in ESEF. De
parallelle bedragen zijn 398.725.657 en 60.001.432 duizend USD. Alle drie
de jaarstaten bij EODHD noemen KRW, maar de omzet is er afgerond tot
333.605.900.000.000. In ESEF 2025
staan ook het bedrijfsresultaat van 43.601.051 miljoen KRW en de gewone
winst per aandeel (BasicEarningsLossPerShare) van 6.605 KRW naast 4,65 USD.
Dat laatste is bronbewijs voor de eenheden, geen bewijs voor de koppeling
aan de notering.

## Acceptatietest eigenaar

Gebruik een testversie met het herstel van AIMM #355 zodat een kasopgave
met alleen een reden het bewaren van de reeks niet blokkeert.

1. Open Samsung uit de genoemde levering in de testomgeving. Controleer in
   Verdienkracht de omzet en operationele kasstroom van 2025 uit Resultaat
   en volg ze terug naar het ESEF-verslag. Controleer bij Prijs dat de
   notering USD blijft en dat een gebruikte jaarwinst per aandeel uit dezelfde
   KRW-basis komt of met een concrete resterende beperking open blijft.
2. Kijk terug naar 2022. De omzet is 302.231.360 miljoen KRW ondanks het
   USD-label van EODHD. De twee USD-omrekeningen vormen geen omzetherziening.
3. Bekijk twee nagebootste varianten van dezelfde levering. Herzien de
   vergelijkende cijfers in het verslag van 2023 aantoonbaar de omzet van
   2022 in KRW, dan blijft die herziening met de eerdere waarde zichtbaar.
   Wijst een afzonderlijk XBRL-feit bij dezelfde parallelle bedragen USD aan
   als presentatievaluta voor 2025, dan is de omzet 234.622.273 duizend USD,
   ook als het vergelijkingsjaar ongewijzigd blijft.
