# Welk EODHD-abonnement heeft AIMM nodig?

Onderzoek van 22 december 2026 op AIMM `f5ff26f`. Prijzen en dekking zijn die dag
gelezen op eodhd.com. Er is niets gewijzigd aan code, database, abonnement of sleutel.

## Advies

**Stap over van All-in-One naar Fundamentals + EOD Historical All-World.**
Het gebruik buiten AIMM staat dat niet in de weg. Volgens de documentatie van EODHD dekt die combinatie alles wat
AIMM nu gebruikt en wat in de geaccepteerde specs staat. Geen van beide volstaat alleen.
Het bespaart €20,01 per maand.

De dekking is nog niet proefondervindelijk bewezen. Dat kan pas als All-in-One is afgelopen,
want tot dan geeft de sleutel toegang tot alles. Betaal daarom de eerste periode per maand.

## Wat AIMM gebruikt

Alle aanroepen lopen via [eodhd.py](../../backend/aimm/ophalen/eodhd.py). Er zijn vier endpoints.

| Endpoint | Functie in AIMM | Vereiste data | Stand | Fundamentals | EOD All-World | Bewijs |
|---|---|---|---|---|---|---|
| `search/{tekst}` | Aandeel zoeken en notering wijzigen | ISIN, naam, ticker, beurs, valuta, primair | Huidig | Ja | Ja | [Search][s] |
| `fundamentals/{code}` | Onderneming herkennen, rekenmodel kiezen, beurswaarde | `General` (ISIN, CIK, GICS, naam, valuta), `SharesStats.SharesOutstanding`, laatste kwartaalaantal | Huidig | **Ja** | Nee | [Fundamentals][f] |
| `eod/{code}` | Slotkoers op Prijs | `close`, laatste 30 dagen | Huidig | Nee | **Ja** | [EOD][e] |
| `eod/{paar}.FOREX` | Koers omrekenen naar de valuta van de winst | `close` op de koersdatum, laatste 30 dagen | Huidig | Nee | **Ja** | [EOD][e], [prijzen][p] |
| `splits/{code}` | Aandelenbasis controleren | Alle splitsingen vanaf 1990 | Huidig | Nee | **Ja** | [Splits][d] |
| `eod/{code}` en `.FOREX`, lange reeks | Koersgrafiek en laatst berekenbare koers / winst | Dagkoersen, hele historie van de notering | Gepland, [07a](../../.ai/features/07a-koersverloop/spec.md) | Nee | **Ja**, 30+ jaar | [Prijzen][p] |
| `eod/{code}` en `.FOREX`, boekjaareinden | Koers / winst over vijf boekjaren | Slotkoers en wisselkoers per boekjaareinde | Gepland, [07b](../../.ai/features/07b-prijs-in-perspectief/spec.md) | Nee | **Ja** | [Prijzen][p] |

- **Jaarcijfers** komen uit ESEF en SEC, niet van EODHD. De aandeelsoort en de begindatum
  van een notering komen van ESMA FIRDS, het LEI van GLEIF.
- **[09f3](../../.ai/features/.archive/09f3-vergelijking-bronproef/spec.md)** is gebouwd en voegt geen endpoint toe.
- **Nog zonder spec:** stap 08 en 10–17, zie [Toets aan de roadmap](#toets-aan-de-roadmap).
  Het [onderzoek naar de verhaalmodus](verhaalmodus.md) noemt analistenverwachtingen. In de proef
  zaten die (`Earnings.Trend`) in hetzelfde `fundamentals`-antwoord.
- **Niet gebruikt en niet gepland:** intraday, live koersen, WebSockets, technische indicatoren,
  screener, nieuws, bulk en EODHD's eigen SEC-gegevens.

### Toets aan de roadmap

Stap 08 en 10–17 van de [roadmap](../roadmap.md) hebben nog geen spec. Dit is dus een inschatting
op grond van de roadmap en de [theorie](../theorie/ondernemingen/doel-en-gegevens.md), geen vastgestelde eis.

| Stap | Waarschijnlijke gegevens | Mogelijk van EODHD | Gedekt door de combinatie |
|---|---|---|---|
| 08 Klant en concurrentie | Passages uit het jaarverslag | Niets | n.v.t. |
| 10 Weerbaarheid | Kas, schuld, leases, rente uit XBRL | Niets | n.v.t. |
| 11 Kapitaalallocatie | Kasstroom, dividend en aantallen uit XBRL | Splitsingen, eventueel dividendhistorie | Ja, EOD All-World |
| 12 Kwaliteitsoordeel | Uitkomsten van eerdere stappen | Niets | n.v.t. |
| 13 en 14 Reverse DCF en waarde | [Risicovrije rente, risicopremie, sectorbèta, kredietopslag](../theorie/ondernemingen/rekenkader.md#kapitaalkosten) | Beleidsrente, Amerikaanse staatsrente, landen- en kredietopslagen | Ja, voor wat EODHD biedt: Fundamentals |
| 15 Persoonlijke prijsgrenzen | Koers, scenario's, eventueel lange indexreeks | Koers- en indexhistorie | Ja, EOD All-World |
| 16 Positiegrootte | Koers en eigen invoer | Slotkoers | Ja, EOD All-World |
| 17 Beslissing | Eigen invoer | Niets | n.v.t. |

De [prijstabel][p] reserveert alleen sancties, handel door Amerikaanse Congresleden en EODHD's
SEC-gegevens voor All-in-One. Intraday, technische indicatoren en de screener vragen EOD+Intraday
of All-in-One. Geen roadmapstap noemt een van deze.

**Open bij stap 13.** Niet nagegaan is of EODHD een sectorbèta zonder schuld en een lange
risicovrije rente in euro levert. Zo niet, dan is een andere bron nodig, ook met All-in-One.

### Hoeveelheid

| Handeling | Kosten in API-calls |
|---|---:|
| Zoeken | 1 |
| Onderneming toevoegen of verversen | 10 |
| Prijs openen, per notering per dag | 2, of 3 met wisselkoers |

Ontbreekt de wisselkoers van de koersdatum, dan kost elke volgende opening 1 call extra.
Twintig ondernemingen op één dag verversen en openen kost hooguit ongeveer 260 calls.
Elk betaald pakket geeft [100.000 per dag][l]. De limiet telt bij combineren niet op.

## Kosten

Persoonlijk gebruik, [inclusief btw][h].

| Combinatie | Per maand | Per jaar vooruit | Dekt AIMM |
|---|---:|---:|---|
| EOD All-World | €19,99 | €199,90 | Nee, geen `fundamentals` |
| Fundamentals | €59,99 | €599,90 | Nee, geen koersen, wisselkoersen en splitsingen |
| **Fundamentals + EOD All-World** | **€79,98** | **€799,80** | **Ja** |
| Fundamentals + EOD+Intraday | €89,98 | €899,80 | Ja, met ongebruikte intraday |
| All-in-One | €99,99 | €999,90 | Ja, met veel ongebruikt |

De overstap scheelt €240,12 per jaar bij maandbetaling en €200,10 bij jaarbetaling.
Vergelijk dit met je eigen factuur. Een afwijkend tarief is hier niet nagegaan.

EODHD over combineren: ["the same API key gets access to the APIs of all purchased plans"][h].

## Verse proef

Op 22 december 2026 om 20:10 UTC rechtstreeks opgevraagd met de sleutel van AIMM, buiten de
app en haar cache om. De teller van EODHD steeg met 31 calls, precies de kosten van deze opvragen.

| Opvraag | BESI Amsterdam | Netflix VS |
|---|---|---|
| Zoeken | NL0012866412, EUR, primair | US64110L1061, USD, primair |
| `fundamentals` | GICS aanwezig, geen CIK, 79.033.649 aandelen | GICS en CIK aanwezig, **geen ISIN**, 4.106.325.903 aandelen |
| Laatste slotkoers | 137,00 op 22 december | 63,07 op 21 december (beurs nog open) |
| Volledige reeks | 7.908 dagen vanaf 8 december 1995 | 6.185 dagen vanaf 23 mei 2002 |
| Splitsingen | 2:1 in 2018 | 2:1 in 2004, 7:1 in 2015, 10:1 in 2025 |

EURUSD.FOREX gaf 9.764 dagen vanaf 2 januari 1990, tot en met 21 december 2026.

Dit bewijst dat de endpoints en gegevens bestaan. Het bewijst **niet** dat ze onder een goedkoper
pakket beschikbaar zijn. EODHD meldt bij de sleutel alleen "monthly, paid", niet welk pakket.

## Risico's

| Risico | Gevolg | Beheersing |
|---|---|---|
| Claude vraagt technische indicatoren of EODHD's SEC-gegevens op | Die opvraag wordt geweigerd | Zelf berekenen of de SEC gebruiken, zie hieronder |
| Eén van de twee abonnementen loopt af | Zonder EOD geen verse koersen, zonder Fundamentals geen nieuwe of ververste onderneming | Zelfde betaalritme |
| AIMM toont na een mislukte koersopvraag de vorige koers met een melding | Een gemiste dekking lijkt op een werkende app | Bij de controle op datum en melding letten |
| [Betalingen worden niet terugbetaald][t] | Dubbele kosten bij overlap | Laat de nieuwe pakketten aansluiten op het einde van All-in-One |
| Later toch intraday, screener of nieuws nodig | Niet gedekt | Dan opnieuw afwegen |

**Niet gevonden in de documentatie:** of een pakketwissel op een gekozen datum kan ingaan, of er
verrekening is en of de verversing per pakket verschilt. Vraag dit vooraf aan EODHD.

Gegevens die nu zijn opgehaald, [mogen na een downgrade blijven][o] voor privégebruik.

## Gebruik buiten AIMM

Getoetst op 22 december 2026 in de code onder `/opt/dev`, de lokale Claude-gesprekken en de
opgeslagen runs van PromptManager. Geen gevonden gebruik vraagt nu nog All-in-One.

| Gebruiker | Wat hij gebruikt | Gedekt door de combinatie |
|---|---|---|
| Claude-koppeling, zelfde account | Vooral `fundamentals`, dagkoersen, zoeken, nieuws en Amerikaanse staatsrente | Ja. De koppeling (MCP) zit in elk pakket |
| Claude-koppeling, eenmalig | Technische indicatoren, op 4 december | **Nee**, vraagt EOD+Intraday of All-in-One |
| Claude-koppeling, EODHD's SEC-gegevens | 15 opvragen op 8–12 december, meest voor de skill `controleer-analyse` | **Nee**, alleen All-in-One. Die skill staat niet meer in AIMM |
| Skill `ta-instap-uitstap` | Zoeken, dagkoersen, live koers, volgende cijferdatum | Ja. Live koers via EOD All-World, cijferdatum via Fundamentals |
| PromptManager, zelfde sleutel | Proeven voor AIMM: vooral `fundamentals`, dagkoersen, splitsingen, dividend | Ja |
| Oude AIMM | Dividend en splitsingen | Ja. Geen draaiende container gevonden |

Bronnen: [prijstabel][p], [live koersen](https://eodhd.com/financial-apis/live-realtime-stocks-api),
[agenda](https://eodhd.com/financial-apis/calendar-upcoming-earnings-ipos-and-splits),
[nieuws](https://eodhd.com/financial-apis/stock-market-financial-news-api),
[technische indicatoren](https://eodhd.com/financial-apis/technical-indicators-api).

Indicatoren zijn uit dagkoersen te berekenen. SEC-stukken zijn rechtstreeks en gratis bij de SEC te halen.

**Niet zichtbaar:** gebruik via claude.ai op web of telefoon, op andere apparaten en in verwijderde
gesprekken. Welk programma de 790 calls vóór de proef deed, is niet vastgesteld.

## Verificatieplan

1. **Vooraf.** Vraag EODHD schriftelijk of beide pakketten op
   dezelfde sleutel direct na All-in-One kunnen ingaan. Noteer per proefaandeel koers, datum en splitsingen.
2. **Overstappen.** Zeg All-in-One op tegen het einde van de betaalde periode. Sluit beide pakketten
   per maand af. De sleutel [verandert niet door opzeggen][o].
3. **Bevestig dat All-in-One weg is.** Vraag `intraday/BESI.AS` op. Dat moet worden geweigerd.
   Lukt het wel, dan bewijst de rest van de proef niets.
4. **Herhaal de verse proef** hierboven rechtstreeks bij EODHD.
5. **Controleer in AIMM** op een dag waarop Prijs nog niet is geopend: zoek BESI, ververs BESI en
   Netflix, en open Prijs bij beide en bij Shell Amsterdam (met wisselkoers).

**Geslaagd als alles klopt:**

- Alle opvragen uit stap 4 geven HTTP 200, `intraday` niet.
- De volledige reeksen beginnen op dezelfde datum als hierboven en de splitsingen zijn gelijk.
- Slotkoersen van vóór de overstap zijn gelijk.
- ISIN, CIK, GICS en het aantal aandelen zijn gevuld waar ze dat in deze proef ook waren.
- Prijs toont geen foutmelding en de ophaaldatum is die dag.
- De daglimiet is minstens 100.000.

**Mislukt één punt,** neem dan All-in-One opnieuw per maand en leg de afwijking voor aan EODHD.
Kies pas na een geslaagde maand eventueel voor jaarbetaling.

[p]: https://eodhd.com/pricing
[h]: https://eodhd.com/help/plans
[o]: https://eodhd.com/help/storage
[l]: https://eodhd.com/financial-apis/api-limits
[s]: https://eodhd.com/financial-apis/search-api-for-stocks-etfs-mutual-funds
[f]: https://eodhd.com/financial-apis/stock-etfs-fundamental-data-feeds
[e]: https://eodhd.com/financial-apis/api-for-historical-data-and-volumes
[d]: https://eodhd.com/financial-apis/api-splits-dividends
[t]: https://eodhd.com/financial-apis/terms-conditions
