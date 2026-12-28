# Verslag: koersen bijwerken vanuit Mijn aandelen

## Resultaat

Mijn aandelen werkt bij het openen, en na een andere beursnotering, elke koers bij die volgens de ophaalregel van Prijs aan de beurt is.
De opgeslagen koers staat er meteen en verandert ter plaatse. Onder de aandelen staat van welke dagen de slotkoersen zijn en wanneer de
oudste is opgehaald. Een koers die niet lukt, houdt haar oude waarde met een signaal onder de naam en de reden achter ⋮.

## Keuzes

- **Eén ophaalregel.** `_aan_de_beurt` in [app.py](../../../../backend/aimm/app.py) beslist voor Prijs, voor het bijwerken en voor de telling.
  `GET …/standen` noemt per notering of een koersopvraag nodig is.
- **Eerst de koers, dan de rest.** `POST …/{id}/koers` haalt alleen de koers op, bewaart de uitkomst van Prijs en antwoordt. Daarna volgen
  splitsingen, dividend, wisselkoers en rente, en als laatste ESMA FIRDS in een eigen rij van twee. FIRDS was tijdens de proef onbereikbaar en
  kostte tot 42 seconden per bestand; koers en splitsingen wachten daar niet op.
- **Splitsingen horen bij de koers.** Of splitsingen en dividend aan de beurt zijn, beslist het koersbestand van vóór de opvraag, zoals bij Prijs.
  Anders lijkt een splitsingshistorie van eerder die dag actueel naast een nieuwe koers.
- **Hergebruik.** Is er niets nieuw en past de uitkomst bij het koersbestand, dan blijft zij staan. Anders volgt een berekening zonder opvraag.
- **De browser vraagt drie aandelen tegelijk** ([koersen.ts](../../../../frontend/app/koersen.ts)), elke notering één keer per opening.
- **Geen sprong in Per sector.** “nog geen koers” is breder dan een koers en duwde op 1280 px de boekjaren naar een eigen regel. Elk vlak
  reserveert nu ruimte voor een gewone koers; een eerste koers houdt zolang de lijst openstaat de ruimte van die tekst.

## Bewijs

Eigen testomgeving op 28 december 2026: Ahold Delhaize, Shell, Nike, Alphabet en Bank of America uit de broncache, met echte opvragen bij EODHD.
Ophaaltijden zijn in de testdatabase teruggezet. De bronfout is een noteringscode die EODHD niet kent.
Rijhoogten en teksten zijn per beeld in Chromium vastgelegd.

| Proef | Uitkomst |
|---|---|
| Lijst, 1280 px, alles aan de beurt | “Koersen bijwerken: 0 van 5.” tot “4 van 5.”, daarna “bijgewerkt vandaag om 18:41.” Alleen de twee rijen met een foutmelding werden hoger |
| Bronfout met oudere koers | Koers blijft; “Koers van 22 december niet bijgewerkt.”; achter ⋮ “Bijwerken mislukt: EODHD gaf HTTP 404.” |
| Bronfout zonder koers | “Koers ophalen mislukt.”; de koersregel eindigt met “2 koersen niet bijgewerkt.” |
| Herladen | Alleen de twee mislukte koersen tellen: “0 van 2.” |
| Eén koers van een halfuur oud | De telling loopt tot 4; de koersregel houdt het oudste tijdstip, 18:13 |
| Per sector op 1280 px en lijst op 390 px | Geen enkel vlak verandert van hoogte, ook niet bij een eerste koers |
| Uitkomst van Prijs ontbreekt, bestand van vandaag | De koers verschijnt zonder telling, met haar eigen ophaalmoment |
| Shell van Londen naar Amsterdam en terug | 45,81 EUR na “0 van 1.”; terug direct 38,36 GBP met hetzelfde ophaalmoment, zonder telling |
| Prijs van Alphabet | 292,91 USD, slotkoers 24 december 2026, gelijk aan de lijst |
| FIRDS onbereikbaar | Koersen en splitsingen binnen enkele seconden bewaard; koers / winst blijft staan bij Ahold, Alphabet en Shell |

`test_na_een_apart_ververste_koers_volgen_ook_de_splitsingen_van_eerder_die_dag` bewaakt de splitsingen: een gemiste splitsing is op het scherm
niet te zien. Zonder de regel over het vorige koersbestand faalt de test.

## Grenzen

- De proef had vijf aandelen, niet de twaalf van de live lijst. Toevoegen via Zoeken is niet apart gespeeld; een notering zonder koers wel.
- Een nieuw aandeel krijgt koers / winst pas als FIRDS de soort van het effect heeft geleverd, zoals nu op Prijs.
- Wie de lijst tijdens het bijwerken herlaadt, kan een lopende koersopvraag herhalen. De nieuwste levering geldt.
