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

- **Normalisatie** (`per_aandeel.py`, `_soorten`): de som van het voorblad, elk later totaal op een balans en de gewone winst per
  aandeel per soort, elk met peildatum en bronfeit. Het gewogen verwaterde aantal is dat van de gemiddelde winst. De begrippen
  staan in de koppeltabel voor US GAAP. Het bewijs voor één soort aandelen en de boekwaarde zijn niet gewijzigd.
- **Analyse** (`prijs.py`, `_alle_soorten`): kiest het nieuwste aantal tot en met de koersdatum en beslist met de drie controles.
  Het voorbehoud over preferent dividend gebruikt de bestaande vorm voor een betaling die nog van de kas af moet.
- **Weergave**: `prijskaart.py` levert de tekst van Herkomst in de bestaande vorm. De code in `frontend/app` is niet gewijzigd.

## Herstel na de review

**Aanname die niet klopte:** elke controle mag zelf de bron kiezen waaruit zij een feit leest. Companyfacts bevat alleen feiten zonder
uitsplitsing en de instantie bevat beide. De aanname besliste op drie plaatsen:

| Plaats | Was | Is |
|---|---|---|
| Gewogen verwaterd aantal (R1-F1) | uit de instantie, naast de lezing uit Companyfacts voor de gemiddelde winst | `vul_verwaterd` neemt het vastgestelde aantal van `aandeelhouders.py` over, voor hetzelfde 10-K en boekjaar |
| Gewone winst per aandeel zonder uitsplitsing | uit de instantie | uit Companyfacts; alleen de bedragen per soort komen uit de instantie |
| Preferente aandelen (R1-F2) | alleen uit Companyfacts | ook de series uit het laatste 10-K |

Een serie telt alleen als haar begrip geen totaal boven nul op dezelfde dag en geen later totaal heeft. AIMM toont elke serie apart en telt
ze niet op, dus is er geen dubbeltelling. Dit raakt alleen ondernemingen met meer soorten gewone aandelen; het bewijs dat banken
gebruiken, leest de series niet.

Nagebootst op het 10-K van Nike, bij 32,47 USD:

| Preferente aandelen in het 10-K | Beurswaarde | Herkomst | Voorbehoud bij kasrendement en vereiste groei |
|---|---:|---|---|
| geen (echt verslag) | 48.169 mln USD | geen vermelding | geen |
| één serie van 20 mln | 48.169 mln USD | Series A: 20.000.000 per 31 mei 2026 | beide |
| series van 12 en 8 mln | 48.169 mln USD | beide series apart | beide |
| dezelfde series en een totaal van 20 mln | 48.169 mln USD | alleen het totaal | beide |
| serie van 20 mln, later totaal nul | 48.169 mln USD | geen vermelding | geen |

Bij Nike gebruiken de beurswaardecontrole en de gemiddelde winst hetzelfde feit: 1.481.000.000 uit `0000320187-26-000088`.
Meldt Companyfacts twee verschillende aantallen, dan gebruikt geen van beide het gemelde aantal en blijft de beurswaarde open.

## Bewijs

- **Bestaande uitkomsten.** Bij de eerste bouw zijn 21 ondernemingen uit de broncache vergeleken met startcommit `39f52e17`, bij
  gelijke koers: alleen Alphabet, Nike en Ford verschilden. Na het herstel zijn 14 van de andere 18 opnieuw vergeleken, ook Shell,
  Disney, Netflix en Bank of America. Prijs en jaarcijfers zijn daar volledig gelijk. Alphabet, Nike en Ford houden de bedragen en
  uitslagen van de eerste bouw.
- **Nagebootst op het 10-K van Nike:**

| Wijziging | Beurswaarde |
|---|---|
| Soort A 1,90 en soort B 2,10 USD | open: de gewone winst per aandeel verschilt per soort, met de bedragen |
| Beide soorten 2,10 USD | 48,2 miljard USD |
| Winst per aandeel alleen voor soort B uitgesplitst | open: niet gemeld voor soort A |
| Geen gewone winst per aandeel | open met die reden |
| Geen gewogen verwaterd aantal, of twee verschillende | open: niet eenduidig gemeld |
| Voorblad uitgesplitst naar rechtspersoon | open: die aantallen worden niet opgeteld |

- **Scherm** (eerste bouw; het herstel wijzigt de weergave niet). Op 375 pixels zijn bij Nike beide soorten en de peildatum in Herkomst te lezen, zonder horizontaal schuiven.
- **Tests.** `test_soorten_met_een_andere_winst_per_aandeel_krijgen_geen_gezamenlijke_beurswaarde` bewaakt punt 3 van de
  acceptatietest. De backendtests slagen (532) en de architectuurcontrole vindt geen schendingen.
- **Niet apart bekeken.** Cijferpakket, dialoog en vergelijking lezen dezelfde uitkomst van Analyse; hun schermen zijn niet geopend.

## Grenzen

- Preferente series komen alleen uit het laatste 10-K. Geeft een onderneming daarna een serie uit en meldt haar 10-Q geen totaal, dan
  ontbreekt het voorbehoud tot het volgende 10-K: de levering bevat geen instanties van 10-Q's.
- Komt de winst per aandeel van het laatste jaar uit een ander dossier dan het laatste 10-K, zoals bij een aanvulling (10-K/A), dan
  blijft de beurswaarde open.
- Een verslag dat de winst per aandeel voor slechts een deel van de soorten uitsplitst, blijft open, ook als het daarnaast één
  totaal meldt.
- De naam "soort A" volgt voor de weergave uit de naam van het XBRL-lid. Bij Ford heet de gewone soort daardoor "Common Stock".
