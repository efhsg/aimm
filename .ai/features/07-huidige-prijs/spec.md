# Stap 07 — Huidige prijs

**Status:** concept

## Resultaat

**Hoeveel keer de jaarwinst per aandeel betaal ik vandaag?**

Deze stap vult het tabblad **Prijs** uit [stap 06b](../.archive/06b-navigatie-per-aandeel/spec.md)
en vervangt daar "Nog niet berekend". Bij een reguliere onderneming zie ik:

1. **Koers / winst** als hoofdgetal, met het boekjaar van de winst.
2. **Koers**: de laatste slotkoers van mijn beursnotering, met datum en valuta.
3. **Winst per aandeel** van dat boekjaar en van het jaar ervoor.
   Zo zie ik of ik met een uitzonderlijk jaar vergelijk.
4. **Beurswaarde**: koers maal het aantal uitstaande aandelen, met de datum van dat aantal.

Onder **Bekijk bedragen** volg ik via **Herkomst** de winst per aandeel naar de publicatie.
Daar staan ook de bron van de koers, het aantal aandelen en een eventuele wisselkoers.

Het oordeel of die prijs aantrekkelijk is volgt in stap 14. Er staat daarom
geen "laag", "hoog" of kleuroordeel bij.

## Uitgangspunt

Op `main` (`23c3cd6`) staat "Nog niet berekend" in een
[tegel op Verdienkracht](../../../frontend/app/verdienkracht/kerncijfers.tsx).
[Stap 06b](../.archive/06b-navigatie-per-aandeel/spec.md) verplaatst die tekst naar **Prijs**
en voegt de gedeelde kop en de tabbladen toe. Stap 07 bouwt daarop voort.

[Ophalen](../../../backend/aimm/ophalen/eodhd.py) kan al slotkoersen opvragen.
De [applicatie](../../../backend/aimm/app.py) bewaart nu alleen de analyse
Verdienkracht. De koers van de gekozen notering en de winst per aandeel uit de
opgeslagen publicatie komen op **Prijs** bij elkaar.

## Weergave

Volg het [ontwerp van AIMM](../../../docs/ontwerp/design.md), vooral de
[opbouw van een tegel](../../../docs/ontwerp/design.md#opbouw-van-een-tegel) en
[onzekerheid](../../../docs/ontwerp/design.md#6-onzekerheid). Het
[canvas](https://claude.ai/artifact/XnGnafvYJYenryHNtWsKbG) toont de schermen. Het koersverloop
daarop hoort bij [stap 07a](../../../docs/roadmap.md#eerst-de-winst-toetsen-en-de-prijs-zichtbaar-maken).
Bij verschil geldt deze spec. De kop, de tabbladen en Verdienkracht veranderen niet.

### Pagina Prijs

Drie tegels, met Shell als voorbeeld:

| Regel van de tegel | Koers / winst | Winst per aandeel | Beurswaarde |
|---|---|---|---|
| Periode | winst 2025 | 2025 | datum van het aantal aandelen |
| Getal | **15,9** | **3,00** USD | **250.070** miljoen EUR |
| Vergelijking | Koers 44,62 EUR op 21 december 2026, tegenover 2,80 EUR winst per aandeel | In 2024 2,53 USD | Koers maal het aantal uitstaande aandelen |
| Status | Alleen een voorbehoud, zoals "Winst uit voortgezette activiteiten" | Hetzelfde voorbehoud | Alleen een voorbehoud |

Daaronder staat **Bekijk bedragen**, ingeklapt. De tabel volgt de berekening: koers, winst
per aandeel van beide jaren, wisselkoers, winst in de valuta van de koers, koers / winst,
aantal aandelen en beurswaarde. Er is geen grafiek en geen periodekeuze.

Bij een bank of verzekeraar meldt Prijs dat deze stap alleen reguliere ondernemingen dekt.

### Notatie

Het ontwerp legt nog geen notatie per aandeel vast. Voor deze stap geldt:

- Koers en winst per aandeel hebben twee decimalen en de valutacode erachter.
  Een koers met meer decimalen in de bron behoudt die onder **Bekijk bedragen**.
- Koers / winst heeft één decimaal en geen eenheid.
- Bij Shell in Londen blijft in de kop **noteert in GBX** staan. De tegel toont
  37,23 GBP en **Bekijk bedragen** toont ook de oorspronkelijke 3.722,5 GBX.
  Reken met 37,225 GBP. De winst per aandeel blijft zichtbaar in USD.
- De koersdatum staat voluit. De beurswaarde staat in miljoenen, zoals andere bedragen.

## Methode

**Winst per aandeel.** Neem de verwaterde winst per aandeel over het laatste
boekjaar rechtstreeks uit de ESEF- of SEC/XBRL-publicatie
(`DilutedEarningsLossPerShare`, `EarningsPerShareDiluted`). Reken haar niet zelf uit.
Meldt een publicatie alleen de winst per aandeel uit voortgezette activiteiten,
zoals Shell, gebruik dan die en zeg dat erbij. Neem het vorige jaar uit dezelfde
publicatie, zodat beide jaren dezelfde aandelen tellen.

**Koers.** Gebruik de slotkoers van de gekozen notering, zonder correctie voor dividend.
Londen noteert in pence: 3.722,5 GBX is 37,225 GBP. Bij het openen van Prijs haalt de applicatie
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
Gebruik de [gedeelde jaarcijfers](../../../CLAUDE.md#architectuur) van die
onderneming. Normalisatie voegt de winst per aandeel uit de opgeslagen
publicatie toe. De applicatie kan die levering opnieuw laten verwerken
zonder de jaarstukken op te halen. Prijs krijgt een eigen analyse-uitkomst.
De bestaande jaarcijfers en uitkomsten van Verdienkracht blijven gelijk.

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

Open de vier aandelen in **Mijn aandelen** en kies **Prijs**. Controleer de winst
per aandeel voor het genoemde boekjaar. Reken koers / winst na met de ongeronde
koers en zo nodig de wisselkoers uit **Bekijk bedragen**.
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
4. Kies bij Shell **10 jaar** op Verdienkracht. Noteer **Opgehaald op** en het
   verschil over 2025 in **Groei en herinvestering**. Open **Prijs** opnieuw.
   Controleer de datum van de laatste slotkoers en ga terug naar Verdienkracht.
   De periode, de ophaaltijd, het verschil en de aanduiding **afgeleid uit tabel**
   zijn gelijk gebleven.
5. Bekijk Prijs op een telefoon. Koersdatum, valuta en boekjaar blijven leesbaar.

**Proef in de Loop.** De [standaardselectie](../../../README.md#de-broncache-koppelen)
bevat de jaarstukken van Shell bij de Londense notering. Gebruik die notering
voor de proef in pence. De selectie bevat geen reeks slotkoersen. Reken met de
volgende vaste slotkoersen van 21 december 2026 zonder ze op te halen.

| Aandeel | Koers | Winst per aandeel | Verwacht |
|---|---:|---:|---|
| Shell · Londen | 3.722,5 GBX, 1,27725 USD per GBP | 2025: 3,00 USD | 15,8 |
| TotalEnergies | 77,95 EUR, 1,07044 USD per EUR | 2025: 5,78 USD | 14,4 |
| Apple | 342,01 USD | 2026: 8,98 USD | 38,1 |
| Nike | 32,39 USD | 2026: 2,10 USD | 15,4, beurswaarde open |
| Alphabet | 290,16 USD | 2025: 10,81 USD | 26,8, beurswaarde open |
| Genuine Parts | 116,85 USD | 2025: 0,47 USD (6,47) | 248,6; het vorige jaar laat zien dat 2025 uitzonderlijk is |

Bij Shell levert 37,225 × 1,27725 / 3,00 afgerond **15,8** op. Wie eerst
afrondt op 37,23 GBP komt op **15,9**. Controleer ook dat bij
[ING en NN](../.archive/06b-navigatie-per-aandeel/spec.md#proef-in-de-loop) de melding
op Prijs staat en hun eigen maatstaven op Verdienkracht behouden blijven.

Beproef met aangepaste invoer ook een verlies, een splitsing na publicatie,
een certificaat en een mislukte koersopvraag.

## Buiten deze stap

- Winst over de laatste vier kwartalen en verwachte winst. Europese kwartaalcijfers
  staan niet in ESEF. Hierdoor kan koers / winst afwijken van andere sites:
  zij gebruiken vaak de laatste twaalf maanden.
- Het koersverloop met periodekeuze. Dat volgt in
  [stap 07a](../../../docs/roadmap.md#eerst-de-winst-toetsen-en-de-prijs-zichtbaar-maken).
- Dividendrendement, ondernemingswaarde en een oordeel over de prijs.
- Banken en verzekeraars.
- Beurswaarde bij meer soorten aandelen en de omrekening van certificaten.
