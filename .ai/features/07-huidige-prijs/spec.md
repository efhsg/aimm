# Stap 07 — Huidige prijs

**Status:** concept

## Resultaat

**Hoeveel keer de jaarwinst per aandeel betaal ik vandaag?**

Bij een reguliere onderneming vervangt een tegel in **Verdienkracht** de tekst
"Nog niet berekend". De tegel linkt naar een nieuwe kaart met de onderbouwing. Ik zie:

1. **Koers / winst** als hoofdgetal, met het boekjaar van de winst.
2. **Koers**: de laatste slotkoers van mijn beursnotering, met datum en valuta.
3. **Winst per aandeel** van dat boekjaar en van het jaar ervoor.
   Zo zie ik of ik met een uitzonderlijk jaar vergelijk.
4. **Beurswaarde**: koers maal het aantal uitstaande aandelen, met de datum van dat aantal.

In de kaart volg ik via **Herkomst** de winst per aandeel naar de publicatie. Daar staan
ook de bron van de koers, het aantal aandelen en een eventuele wisselkoers.

De tegel zegt wat ik betaal, niet of dat goedkoop of duur is. Dat oordeel volgt
in stap 14. Er staat daarom geen "laag", "hoog" of kleuroordeel bij.

## Weergave

Volg het [ontwerp van AIMM](../../../docs/ontwerp/design.md), vooral de
[opbouw van een tegel](../../../docs/ontwerp/design.md#opbouw-van-een-tegel) en
[onzekerheid](../../../docs/ontwerp/design.md#6-onzekerheid). Voorbeeld voor Shell:

| Regel van de tegel | Inhoud |
|---|---|
| Naam en periode | Koers / winst · winst 2025 |
| Getal | **15,9** |
| Vergelijking | Koers 44,62 EUR op 21 december 2026. Winst per aandeel 3,00 USD, in 2024 2,53 USD |
| Status | Alleen een voorbehoud, zoals "Winst uit voortgezette activiteiten" |
| Link | Prijs en beurswaarde › |

De kaart heet **Wat betaal ik voor dit aandeel?** Zij toont koers, winst per aandeel,
wisselkoers en beurswaarde in een tabel. Er is geen grafiek.

Het ontwerp legt nog geen notatie per aandeel vast. Voor deze stap geldt:

- Koers en winst per aandeel hebben twee decimalen en de valutacode erachter.
  Een koers met meer decimalen in de bron behoudt die in de kaart.
- Koers / winst heeft één decimaal en geen eenheid.
- Een koers in pence staat in ponden: 37,23 GBP. De kaart noemt ook 3.722,5 GBX.
- De koersdatum staat voluit. De beurswaarde staat in miljoenen, zoals andere bedragen.

## Methode

**Winst per aandeel.** Neem de verwaterde winst per aandeel over het laatste
boekjaar rechtstreeks uit de ESEF- of SEC/XBRL-publicatie
(`DilutedEarningsLossPerShare`, `EarningsPerShareDiluted`). Reken haar niet zelf uit.
Meldt een publicatie alleen de winst per aandeel uit voortgezette activiteiten,
zoals Shell, gebruik dan die en zeg dat erbij. Neem het vorige jaar uit dezelfde
publicatie, zodat beide jaren dezelfde aandelen tellen.

**Koers.** Gebruik de slotkoers van de gekozen notering, zonder correctie voor dividend.
Londen noteert in pence: 3.722,5 GBX is 37,225 GBP. Bij het openen haalt de applicatie
een nieuwe koers op als de bewaarde koers niet van vandaag is opgehaald.
Mislukt dat, dan blijft de vorige koers staan, met haar datum en de melding.
De jaarcijfers worden daarvoor niet opnieuw opgehaald.

**Wisselkoers.** Zijn koers en winst in verschillende valuta, reken dan de winst om
naar de valuta van de koers. Gebruik de wisselkoers van de koersdatum en toon die.
Ontbreekt die dag, dan blijft koers / winst open.

**Beurswaarde.** Gebruik bij SEC-publicaties het gedateerde aantal
`dei:EntityCommonStockSharesOutstanding`. Gebruik anders het aantal van EODHD.
Dat heeft geen eigen datum. Toon dan wanneer het is opgehaald.

De koers hoort bij de notering, de winst per aandeel bij de onderneming.
Normalisatie, Opslag, Analyse en Rapportage houden hun
[eigen taak](../../../CLAUDE.md#architectuur). De bestaande jaarcijfers en
uitkomsten van Verdienkracht blijven gelijk.

## Wanneer een uitkomst open blijft

Koers, koers / winst en beurswaarde staan los van elkaar. Ontbreekt er één,
dan blijven de andere staan en zie ik waarom.

| Situatie | Wat ik zie |
|---|---|
| Verlies of nul winst | Het verlies per aandeel. Koers / winst is dan niet zinvol |
| Laatste boekjaar eindigde meer dan 16 maanden vóór de koersdatum | Koers / winst met de waarschuwing dat een nieuwere jaarrekening ontbreekt |
| Aandelensplitsing na publicatie van de winst | Koers / winst open, met de datum van de splitsing |
| Mijn notering is een certificaat (ADR) | Koers / winst open: één certificaat kan meer aandelen vertegenwoordigen |
| Meer soorten aandelen, zoals bij Alphabet | Beurswaarde open: het aantal kan één soort betreffen. Koers / winst blijft staan |

**Soorten aandelen herkennen.** Deel de beurswaarde van EODHD door het aantal van
EODHD. Wijkt de uitkomst duidelijk af van de koers waarop die beurswaarde berust,
dan dekt het aantal niet alle aandelen. Geen lijst met namen van ondernemingen.

## Bronproef

Gedaan op 22 december 2026 met de slotkoersen van 21 december.
De 20 leveringen uit de broncache en de vier aandelen in de app leverden de rest.

- Alle tien reguliere ondernemingen in de broncache melden een verwaterde winst
  per aandeel als los XBRL-bedrag. Er is geen tekstherkenning nodig.
- **Aandelensoorten.** De deling hierboven geeft bij Alphabet 590 tegenover een koers
  van 282, bij Novo Nordisk 361 tegenover 273 en bij Volkswagen 158 tegenover 65.
  Ook Nike valt op. Bij de overige acht ondernemingen in de cache klopt zij.
- **`outstandingShares` van EODHD is onbruikbaar** voor de beurswaarde. Het is een
  gewogen verwaterd gemiddelde. Dat bleek ook in het
  [archief van AIMM](https://github.com/efhsg/aimm-archief).
- **Splitsing.** Netflix splitste op 17 november 2025 tien voor één. De publicatie over
  2025 meldt 2024 als 1,98. De oude publicatie meldt 19,83. Daarom komt het vorige
  jaar uit dezelfde publicatie.
- **Niet beproefd:** een Amerikaans certificaat met jaarcijfers in AIMM en een verlies
  in het laatste boekjaar.

## Acceptatietest eigenaar

Open de vier aandelen in **Mijn aandelen**. De koers verandert elke dag. Controleer
daarom de winst per aandeel exact en reken koers / winst na met de getoonde koers.
De tabel geeft de uitkomst bij de slotkoers van 21 december 2026.

| Aandeel | Koers | Winst per aandeel (jaar ervoor) | Koers / winst | Beurswaarde, miljoen |
|---|---:|---:|---:|---:|
| Ahold Delhaize · Amsterdam | 35,70 EUR | 2025: 2,50 EUR (1,89) | 14,3 | 31.167 EUR |
| Shell · Amsterdam | 44,62 EUR | 2025: 3,00 USD (2,53) | 15,9 | 250.070 EUR |
| Sligro · Amsterdam | 9,13 EUR | 2024: 0,54 EUR (0,14) | 16,9 | 402 EUR |
| Netflix · VS | 63,07 USD | 2025: 2,53 USD (1,98) | 24,9 | 258.986 USD |

1. **Shell.** De wisselkoers van 21 december is 1,07044 USD per EUR. De winst is
   dan 2,80 EUR per aandeel. Ik zie dat het om voortgezette activiteiten gaat.
2. **Sligro.** Ik zie de waarschuwing dat de jaarrekening over 2025 ontbreekt.
3. **Netflix.** Het vorige jaar is 1,98 en niet 19,83.
4. Open een aandeel nogmaals. De koersdatum klopt en **Opgehaald op** van de
   jaarcijfers is niet veranderd.
5. Bekijk de tegel en de kaart op een telefoon. Koersdatum, valuta en boekjaar blijven leesbaar.

**Proef in de Loop.** De broncache bevat geen koersen. Reken daarom met deze vaste
slotkoersen van 21 december en haal ze niet op.

| Aandeel | Koers | Winst per aandeel | Verwacht |
|---|---:|---:|---|
| Shell · Londen | 3.722,5 GBX, 1,27725 USD per GBP | 2025: 3,00 USD | 15,8 |
| TotalEnergies | 77,95 EUR, 1,07044 USD per EUR | 2025: 5,78 USD | 14,4 |
| Apple | 342,01 USD | 2026: 8,98 USD | 38,1 |
| Nike | 32,39 USD | 2026: 2,10 USD | 15,4, beurswaarde open |
| Alphabet | 290,16 USD | 2025: 10,81 USD | 26,8, beurswaarde open |
| Genuine Parts | 116,85 USD | 2025: 0,47 USD (6,47) | 248,6; het vorige jaar laat zien dat 2025 uitzonderlijk is |

Beproef met aangepaste invoer ook een verlies, een splitsing na publicatie,
een certificaat en een mislukte koersopvraag.

## Buiten deze stap

- Winst over de laatste vier kwartalen en verwachte winst. Europese kwartaalcijfers
  staan niet in ESEF. Hierdoor kan koers / winst afwijken van andere sites:
  zij gebruiken vaak de laatste twaalf maanden.
- Koersgrafiek, dividendrendement, ondernemingswaarde en een oordeel over de prijs.
- Banken en verzekeraars.
- Beurswaarde bij meer soorten aandelen en de omrekening van certificaten.
