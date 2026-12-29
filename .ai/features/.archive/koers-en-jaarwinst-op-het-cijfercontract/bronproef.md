# Bronproef: de kaart Koers en jaarwinst op het cijfercontract

29 december 2026, op `e4f9f35` (live). De proef leest alleen: de opgeslagen uitkomst van Prijs en het antwoord van
`/api/gesprekspakket` voor de twaalf aandelen in de app, over 5 en 10 jaar.

## Wat de kaart nu toont

De kaart staat in [koersgrafiek.tsx](../../../../frontend/app/koersgrafiek.tsx) en
[koerswinst.tsx](../../../../frontend/app/koerswinst.tsx). Zij leest `verloop` uit de uitkomst van Prijs:
dagkoersen, vijf perioden (1, 3, 5, 10 jaar en alles), dividenden, splitsingen en per boekjaar de winst per
aandeel met de dag waarop zij bekend werd. De openingsvraag stelt haar tekst apart samen in
[dialoog/kaartcijfers.ts](../../../../frontend/app/dialoog/kaartcijfers.ts).

Het cijferpakket bevat voor de twaalf aandelen 7.449 cijfers over 5 jaar en 9.710 over 10 jaar. Daarvan zijn er in
beide 2.538 van deze kaart: de kaart toont altijd alle vijf perioden.

| Soort cijfer | Aantal | Waarvan open | Voorbeeld, Ahold Delhaize over 1 jaar tenzij genoemd |
|---|---|---|---|
| Dividend per aandeel op een dag | 1.184 | 0 | 0,73 EUR · ex-datum 10 april 2026 |
| Verwaterde winst per aandeel per boekjaar | 424 | 55 | 1,89 EUR · telt vanaf 26 februari 2025: gepubliceerd · gerapporteerd |
| Koers / winst eind boekjaar | 295 | 0 | 18,29 op winst 2024 · 13,83 op winst 2025 · 28 december 2025 · berekend |
| Slotkoers aan het begin, aan het einde | 59, 59 | 0 | 34,70 EUR · 29 december 2025 |
| Koersverandering zonder dividend | 59 | 0 | +4,44% · Geen splitsing toegepast in deze periode. · (einde ÷ begin − 1) × 100% · berekend |
| Koersverandering met dividend | 59 | 5 | +8,01% · dividend samen 1,24 EUR · … zonder herbelegging · berekend |
| Winst per aandeel aan het begin, aan het einde | 59, 59 | 21, 0 | 1,89 EUR · winst 2024 op 29 december 2025 · gerapporteerd |
| Verandering winst per aandeel | 59 | 21 | +32,28%; bij Shell over 5 jaar "van verlies naar winst" |
| Koers / winst aan het begin, aan het einde | 59, 59 | 26, 10 | 14,50 · 36,24 EUR ÷ 2,50 EUR · 29 december 2026 · berekend |
| Verandering koers / winst | 59 | 30 | −21,04% |
| Samen de koersfactor | 29 | 0 | 1,0444 · 1,3228 × 0,7896 · berekend |
| Winst per aandeel in de koersvaluta, begin en einde | 6, 10 | 0, 10 | Shell: 2,15 EUR · ÷ wisselkoers 1,17674 USD per EUR op 29 december 2025 · berekend |

De dagpunten van de grafiek staan niet in deze lijst. De uitkomst bevat ze wel: bij Ahold Delhaize 1.225 dagen met
koers / winst, bij Bank of America 3.733, waarvan 502 "niet zinvol".

## Wat de kaart nu zelf beslist

- De formules bij een verandering en bij de koersfactor staan als vaste tekst in de schermcode.
- Het voorbehoud "Het begin van deze notering is niet bevestigd" kiest de kaart op de soort van het begin. De
  uitleg erbij kiest zij per redencode.
- De bron staat bij naam in de schermcode: EODHD op 6 regels, ESMA FIRDS op 8.
- De openingsvraag stelt de veranderingen opnieuw samen uit dezelfde velden.
- Een herziene winst toont alleen de bedragenlijst van de kaart. Bij Bank of America zijn er twee: 2016 (gemeld 1,50
  USD, het verslag over 2017 noemt 1,49) en 2024 (gemeld 3,21, het verslag over 2025 noemt 3,19). In het cijferpakket
  staat de herziening niet.

## Waarom een cijfer open is

| Reden | Aantal |
|---|---|
| Op de begindag was nog geen jaarverslag aantoonbaar bekend | 72 |
| Het jaarverslag staat bij de SEC zonder XBRL | 40 |
| De wisselkoers van die dag ontbreekt | 24 |
| Het SEC-verslag was er al, maar de winst die telt komt uit ESEF en was toen nog niet aantoonbaar bekend | 17 |
| Er is verlies per aandeel; koers / winst is dan niet zinvol | 10 |
| Het jaarverslag meldt geen verwaterde winst per aandeel als XBRL-bedrag | 10 |
| De dividendreeks is ouder dan de koers en kan een dividend missen | 5 |

Shell en TotalEnergies hebben de meeste open cijfers, 46 en 47. Hun winst staat in USD en de koers in EUR. Op de
meetdag ontbrak de wisselkoers van 29 december; daardoor is koers / winst aan het einde in alle vijf perioden open.

## Vergelijking tussen plekken op de startversie

845 bedragen met dezelfde soort, waarde en valuta vergeleken tussen de regels van de kaart: geen enkel bedrag heeft
op twee plekken een andere status. De kaart draagt nergens een schattingsmerk.

## Toets aan de vier criteria

De maatstaf is een betrouwbare prijsanalyse, niet volledigheid.

| Criterium | Oordeel | Reden |
|---|---|---|
| 1. Permanent | deels | De uitkomst wordt bij elk gebruik opnieuw berekend en de prijsbronnen verversen volgens één regel, zonder handwerk. De bewaking van het contract is wel handwerk: de vergelijking met de startversie draait per stap en niets houdt een omgezette kaart daarna vast. |
| 2. Generiek | deels | De vorm kent geen kaart, rekenmodel of bron, en een bank past er zonder uitzondering in. Maar de kaart noemt EODHD en ESMA FIRDS bij naam, en Analyse schrijft op de route van deze kaart één reden met een bronnaam erin. |
| 3. Robuust | voldoet, met één gat | De uitkomst overschrijft niets: een open cijfer houdt zijn reden, een herziene winst houdt beide bedragen, een al verwerkte splitsing en een onbevestigd begin zijn gemerkt. Het gat: een herziening en het voorbehoud bij het begin bereiken niet elke lezer. |
| 4. Voldoende | voldoet voor de laatste jaren, deels voor lange perioden | Zie de tabel hieronder. |

**Aanpassing bij 1.** De bewaking door de architectuurcontrole komt naar voren: na deze stap voor de kaarten die het
contract gebruiken, niet pas na alle zestien. Dat is een wijziging van een beschermd bestand en loopt daarom buiten een
bouwlus, met een besluit van Erwin. Niet beoordeeld: of de controle TypeScript kan lezen. Daarvoor is nodig hoe
`scripts/architectuur/regels.toml` de schermcode nu benadert.

**Aanpassing bij 2.** In deze stap staat de bron in de herkomst van het cijfer en noemt de kaart haar niet meer zelf.
De vertakking op de bronnaam bij het aantal aandelen ([prijs.py](../../../../backend/aimm/analyse/prijs.py)) hoort bij
de kaart Prijsmaatstaven en blijft daar staan tot die stap.

**Aanpassing bij 3.** Een voorbehoud, reden of herziening hoort bij het cijfer en bereikt elke lezer. Dat is de ene
soort zichtbare verbetering in de spec, te beslissen door Erwin.

**Velden voor de prijsanalyse op deze kaart**

| Doel | Veld | Bron | Volledig bij de twaalf aandelen | Betrouwbaarheid |
|---|---|---|---|---|
| Wat deed de koers? | slotkoers per dag | EODHD | 59 van 59 perioden; Sligro heeft er 4 omdat de reeks korter is | splitsingen zijn verwerkt en gemerkt; het begin van de notering toetst AIMM aan ESMA FIRDS |
| Wat deed de koers met dividend? | dividend per aandeel met ex-datum | EODHD | 54 van 59; 5 open bij Nike | niet getoetst aan XBRL; zonder herbelegging; de uitkomst telt bij Shell 1 onbevestigd dividend op 86, en wat de kaart daarmee doet is niet nagelezen |
| Welke winst stond onder de koers? | verwaterde winst per aandeel per boekjaar | XBRL: ESEF of SEC | 369 van 424 | telt pas vanaf de dag dat het verslag aantoonbaar bekend was; herzieningen blijven zichtbaar |
| Hoe duur was het aandeel? | koers / winst aan begin en einde | berekend uit beide | begin 33 van 59, einde 49 van 59 | open zodra een van beide ontbreekt of de wisselkoers van die dag |
| Waar kwam de koersverandering vandaan? | verandering van winst en van koers / winst | berekend | 38 en 29 van 59 | alleen als beide kanten vaststaan |

## Wat bewust niet wordt vastgelegd

- **Winst van vóór het eerste XBRL-jaarverslag**, behalve waar stap 07l een SEC-verslag van dezelfde onderneming
  toestaat. Een langere reeks verandert de prijsanalyse van nu niet.
- **Elk dagpunt als volledig cijfer** met eigen formule en bronposten. De reeks draagt dat eenmaal; per dag volstaan
  dag, waarde en reden.
- **Dividend uit XBRL.** De ex-datum per notering staat niet in een jaarverslag, en het dividend dient hier alleen de
  koersverandering.

## Aannames en risico's voor de prijsanalyse

- **De dag waarop winst bekend werd.** Bij een ESEF-verslag is dat soms de dag van registratie; de publicatiedag is
  dan onzeker. Koers / winst rond die dag kan een winst gebruiken die de markt eerder of later kende.
- **Een nieuwe koersdag zonder wisselkoers** maakt koers / winst aan het einde open bij Shell en TotalEnergies. De
  kaart Prijsmaatstaven valt dan terug op de vorige dag, deze kaart niet. Dat verschil bestaat op de startversie en
  valt buiten deze stap.
- **Dividend en splitsing komen van één leverancier.** Een gemiste splitsing zet de winst per aandeel op de verkeerde
  aandelenbasis. AIMM merkt wat de bron al verwerkte, maar toetst de reeks niet aan een tweede bron.
- **Een herziene winst.** Het eerst gemelde bedrag telt. Wie alleen het cijferpakket leest, ziet de herziening nu niet.
- **De meting is van één dag.** Aantallen verschuiven met elke nieuwe slotkoers; de verhoudingen niet.
