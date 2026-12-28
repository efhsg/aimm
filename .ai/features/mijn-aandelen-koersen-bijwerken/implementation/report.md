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
- **Alleen vanuit Mijn aandelen.** Het bijwerken begint als de lijst zelf in beeld is, niet bij een aandeel of een vergelijking
  ([page.tsx](../../../../frontend/app/page.tsx)).
- **De koersregel volgt de getoonde aandelen**, ook na zoeken of kiezen. De voetregel over het rendement blijft over de hele lijst gaan.
- **Hergebruik.** Is er niets nieuw en past de uitkomst bij het koersbestand, dan blijft zij staan. Anders volgt een berekening zonder opvraag.
- **De browser vraagt drie aandelen tegelijk** ([koersen.ts](../../../../frontend/app/koersen.ts)), elke notering één keer per opening.
- **Geen sprong in Per sector.** “nog geen koers” is breder dan een koers en duwde op 1280 px de boekjaren naar een eigen regel. Elk vlak
  reserveert nu ruimte voor een gewone koers; een eerste koers houdt zolang de lijst openstaat de ruimte van die tekst.

## Herstel: alleen wat na de koers is opgevraagd, bevestigt haar

De aanname die niet houdt: nabijheid in tijd bewijst dat een splitsings- of dividendreeks bij het koersbestand hoort. Eerst was dat “dezelfde dag”,
daarna “hoogstens een uur verschil”, en ten slotte “de dag vóór het ophalen staat altijd vast”. Ook dat laatste klopt niet: een later koersbestand
kan een vertraagde of gecorrigeerde slotkoers van een eerdere handelsdag bevatten. De bevestiging gaat over het koersbestand, niet over een kalenderdag. Op
`main` bleef zij verborgen, omdat Prijs koers en reeksen altijd in dezelfde ronde opvroeg.

- **Bewijs.** `loopt_achter` in [prijs.py](../../../../backend/aimm/normalisatie/prijs.py) vergelijkt alleen de volgorde. Is de reeks vóór de koers
  opgevraagd, dan bevestigt zij geen enkele dag en geeft normalisatie de reden mee. Koers / winst, het gemiddelde, beurswaarde en de verandering met
  dividend blijven dan open, in Prijs en in de vergelijking. De koers zelf blijft staan en splitsingen die de historie al noemt, blijven bekend.
- **Opnieuw ophalen.** Een reeks die achterloopt is bij de volgende gelegenheid aan de beurt, zonder wachttijd. Het uur geldt alleen nog voor een
  koers of wisselkoers waarin de nieuwste dag ontbreekt.
- **Volgorde.** `_haal_prijsbronnen` haalt eerst de koers en beslist daarna wat nog nodig is. Een gewone ronde bevestigt zichzelf dus altijd.
  Daarmee vervielen de tijdsmarge en de regel die splitsingen liet meeliften op een onvolledige koers.

`PRIJSVERSIE` is verhoogd, zodat opgeslagen uitkomsten opnieuw worden berekend.

## Bewijs

Eerste bouw, eigen testomgeving op 28 december 2026: Ahold Delhaize, Shell, Nike, Alphabet en Bank of America uit de broncache, met echte opvragen bij EODHD.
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

Herhaling van de reviewproeven. Nike met echte bestanden, een nagebootste splitsing van 2 voor 1 en een gestuurde klok:

| Proef | Uitkomst |
|---|---|
| 1. Historie drie uur ouder, nieuwe koers, aanvulling mislukt | Koers 16,65 USD direct; koers / winst open: “De splitsingshistorie is ouder dan de koers en kan een splitsing missen.” Verandering met dividend open: “De dividendreeks is ouder dan de koers en kan een dividend missen.” |
| 1. Vijf minuten later opnieuw openen | Geen koersopvraag, wel splitsingen en dividend; “Het aandeel is gesplitst op 28 december 2026 (2 voor 1).” |
| 2. Koersopvraag mislukt, historie komt binnen | Koers van 24 december blijft, koers / winst blijft 15,9 |
| 2. Koers volgt na veertig minuten, aanvulling mislukt | Koers / winst open met dezelfde reden |
| 2. Twee uur later opnieuw openen | Splitsingen opnieuw gevraagd; de reden noemt de splitsing |
| 3. Als 2, maar de late koers is een gehalveerde slotkoers van de vorige handelsdag, 24 december | Koers 16,65 USD van 24 december; koers / winst en dividend open met dezelfde redenen, geen 7,96× |
| 3. Twee uur later opnieuw openen | “Het aandeel is gesplitst op 24 december 2026 (2 voor 1).” Dividend weer beschikbaar |
| Gewone ronde van Prijs | Koers / winst 15,852, gelijk aan de eerste bouw |

Uit de vorige herstelronde, ongewijzigde schermcode:

| Proef | Uitkomst |
|---|---|
| Vergelijkadres `/?vergelijk=1&met=3` | Geen koersopvraag. Terug in de lijst worden alle drie de koersen gevraagd |
| Zoeken op “alphabet”, terwijl Nike mislukte | Alleen de dag en het tijdstip van Alphabet, zonder Nikes melding; de rendementsvoetregel blijft gelijk |

`test_alleen_een_splitsingshistorie_van_na_de_koers_bevestigt_haar` bewaakt dit voor splitsingen en dividend: een mislukte koers, een koers veertig
minuten later die niet verder reikt dan de vorige handelsdag, met mislukte aanvulling, herstel een minuut daarna en een gewone ronde van Prijs. Een gemiste splitsing is op het scherm niet te zien.

## Grenzen

- Zolang de splitsingshistorie achterloopt, kan de koerslijn in Prijs veel korter zijn; in de proeven begon zij pas bij de laatste koers. Na een
  geslaagde aanvulling loopt zij weer vanaf 1989.
- Prijs vraagt de koers nu vóór de andere bronnen op en niet meer tegelijk. Dat kost één opvraag bij EODHD extra wachttijd.
- Meldt EODHD een splitsing nog niet in een historie van na de koers, dan ziet AIMM haar pas bij de volgende verversing, zoals vóór deze stap.
- De proef had vijf aandelen, niet de twaalf van de live lijst. Toevoegen via Zoeken is niet apart gespeeld; een notering zonder koers wel.
- Een nieuw aandeel krijgt koers / winst pas als FIRDS de soort van het effect heeft geleverd, zoals nu op Prijs.
- Wie de lijst tijdens het bijwerken herlaadt, kan een lopende koersopvraag herhalen. De nieuwste levering geldt.
