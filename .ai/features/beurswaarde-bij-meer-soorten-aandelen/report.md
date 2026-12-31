# Beurswaarde bij meer soorten aandelen: verslag van de bouw

## Uitkomst

Prijs toont de beurswaarde van alle gewone aandelen samen als het laatste 10-K meer soorten meldt en de drie controles slagen.
Gemeten in de eigen testomgeving, met de slotkoersen van 30 december 2026:

| | Aantal | Beurswaarde | Kasrendement | Controles (winst per aandeel · verwaterd · EODHD) |
|---|---:|---:|---|---|
| Alphabet, 282,05 USD | 12.294 mln per 30 september 2026, gemeld totaal | 3.467.523 mln USD | hoogstens 2,1% (2025) | 10,91 voor A, B, C en totaal · +0,5% · −0,6% |
| Nike, 32,47 USD | 1.483,5 mln per 8 juli 2026: A 281,4 en B 1.202,1 | 48.169 mln USD | 4,5% (2026), vóór aflossing van financiële leases | één bedrag, 2,10 · +0,2% · −0,2% |

Bij Alphabet noemt Herkomst 19 mln preferente aandelen per 30 september 2026. Kasrendement en vereiste groei vermelden
"vóór … eventueel preferent dividend". Ford staat niet in de app; met een proefkoers slagen daar ook alle controles
(3.989,5 mln per 6 februari 2026).

## Wat er is gebouwd

- **Normalisatie** (`per_aandeel.py`, `_soorten`): de som van het voorblad, elk later totaal op een balans, de gewone winst per
  aandeel per soort en het gewogen verwaterde aantal, elk met peildatum en bronfeit. De begrippen staan in de koppeltabel voor
  US GAAP. Het bewijs voor één soort aandelen en de boekwaarde zijn niet gewijzigd.
- **Analyse** (`prijs.py`, `_alle_soorten`): kiest het nieuwste aantal tot en met de koersdatum en beslist met de drie controles.
  Het voorbehoud over preferent dividend gebruikt de bestaande vorm voor een betaling die nog van de kas af moet.
- **Weergave**: `prijskaart.py` levert de tekst van Herkomst in de bestaande vorm. De code in `frontend/app` is niet gewijzigd.

## Bewijs

- **Bestaande uitkomsten.** Prijs en jaarcijfers van 21 ondernemingen uit de broncache, vergeleken met startcommit `39f52e17`
  bij gelijke koers. Bij 18 zijn alle bedragen, controles en redenen gelijk, ook bij Shell, Disney, Netflix en Bank of America.
  Alleen Alphabet, Nike en Ford verschillen. Bij Amerikaanse ondernemingen noemt de herkomst van het gewogen verwaterde aantal
  een andere regel in de koppeltabel, omdat die nu gedeeld is.
- **Nagebootst op het 10-K van Nike:**

| Wijziging | Beurswaarde |
|---|---|
| Soort A 1,90 en soort B 2,10 USD | open: de gewone winst per aandeel verschilt per soort, met de bedragen |
| Beide soorten 2,10 USD | 48,2 miljard USD |
| Winst per aandeel alleen voor soort B uitgesplitst | open: niet gemeld voor soort A |
| Geen gewone winst per aandeel, of twee verschillende totalen | open met die reden |
| Geen gewogen verwaterd aantal | open met die reden |
| Voorblad uitgesplitst naar rechtspersoon | open: die aantallen worden niet opgeteld |

- **Scherm.** Op 375 pixels zijn bij Nike beide soorten en de peildatum in Herkomst te lezen, zonder horizontaal schuiven.
- **Tests.** `test_soorten_met_een_andere_winst_per_aandeel_krijgen_geen_gezamenlijke_beurswaarde` bewaakt punt 3 van de
  acceptatietest. De backendtests slagen (532) en de architectuurcontrole vindt geen schendingen.
- **Niet apart bekeken.** Cijferpakket, dialoog en vergelijking lezen dezelfde uitkomst van Analyse; hun schermen zijn niet geopend.

## Grenzen

- Preferente aandelen komen uit Companyfacts, dat alleen totalen zonder uitsplitsing bevat. Meldt een verslag ze alleen per serie,
  dan ontbreekt het voorbehoud.
- Een verslag dat de winst per aandeel voor slechts een deel van de soorten uitsplitst, blijft open, ook als het daarnaast één
  totaal meldt.
- De naam "soort A" volgt voor de weergave uit de naam van het XBRL-lid. Bij Ford heet de gewone soort daardoor "Common Stock".
