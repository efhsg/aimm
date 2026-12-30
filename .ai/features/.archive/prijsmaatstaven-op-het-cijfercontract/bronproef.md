# Bronproef: de kaart Prijsmaatstaven op het cijfercontract

30 december 2026, op `b2682ab` (live), met Uitkering en kas, Vereiste groei en Prijs door de jaren op het contract
(lus #317) en het herstelde aantal aandelen van Nike (lus #325). De proef leest alleen: de opgeslagen uitkomst van Prijs en het antwoord van `/api/gesprekspakket` voor de
twaalf aandelen in de app, op een wegwerpkopie van de database.

## Wat de kaart nu toont

Prijsmaatstaven is de eerste kaart op Prijs: de tegels met koers / winst, kasrendement en uitkeringsrendement, en
daaronder Bekijk bedragen. Bij een bank staan er boekwaarde en rendement op boekwaarde in plaats van kas. De
schermcode staat in [prijs.tsx](../../../../frontend/app/prijs.tsx) (575 regels),
[prijstabel.tsx](../../../../frontend/app/prijstabel.tsx), [boekwaarde.tsx](../../../../frontend/app/boekwaarde.tsx),
[gemiddeldewinst.tsx](../../../../frontend/app/gemiddeldewinst.tsx) en
[twaalfmaanden.tsx](../../../../frontend/app/twaalfmaanden.tsx).

De kaart heeft 396 cijfers in 36 soorten bij twaalf aandelen.

| Groep | Soorten | Cijfers | Open | Merk `≈` | Voorbeeld |
|---|---|---|---|---|---|
| Koers, koers / winst | 2 | 24 | 0 | 0 | Ahold Delhaize: 36,24 EUR · slotkoers 29 december 2026; koers / winst 14,5 |
| Aantal aandelen, beurswaarde | 3 | 33 | 4 | 6 | 873.011.999 · peildatum onbekend; ≈ 31.637,955 miljoen EUR · berekend · geschat |
| Winst per aandeel per boekjaar, winst voor gewone aandeelhouders, winst per aandeel van het laatste aantal, gemiddeld aantal | 4 | 178 | 0 | 103 | 2,50 EUR · gerapporteerd; ≈ 2.264 miljoen EUR ÷ ≈ 905.600.000 aandelen |
| Gemiddelde winst, winst tegenover het gemiddelde, koers / gemiddelde winst | 3 | 33 | 0 | 33 | ≈ 2,3617 EUR; ≈ +5,9%; ≈ 15,3 |
| Twaalf maanden: tussentijdse winst, winst over twaalf maanden, koers / winst daarop | 5 | 29 | 5 | 12 | Netflix: 2,90 USD · 10-Q van 21 oktober 2026 · 1 januari t/m 30 september 2026; ≈ 18,7 |
| Kas en uitkering van het laatste jaar, kasrendement, uitkeringsrendement | 8 | 85 | 12 | 7 | ≈ 7,52% · ≈ 6,28% met de gemiddelde kas; ≈ 6,57% · dividend 3,38% · inkoop 3,19% |
| Omrekening: koers op de rekendatum, wisselkoers, winst in koersvaluta, koppeling aan de SEC | 4 | 7 | 0 | 0 | Shell: 1,06727 USD per EUR · die van 29 december 2026 ontbreekt nog; 2,8109 EUR; Bevestigd · 20-F over 2025 |
| Bank: eigen vermogen, niet voor gewone aandeelhouders, boekwaarde, goodwill, koers / boekwaarde, rendementen | 7 | 7 | 0 | 0 | Bank of America: 277.251 miljoen USD; 1,18 · 1,58 zonder goodwill; 10,48% |

Vijf soorten staan ook op Uitkering en kas en komen daar sinds lus #317 uit het contract.

## Gevallen die de eerdere kaarten niet hadden

- **Een cijfer uit een andere bron dan de publicatie.** Het aantal aandelen komt bij zes aandelen van het
  SEC-voorblad of het jaarverslag, bij TotalEnergies uit uitgegeven min ingekochte aandelen en bij drie aandelen van
  de koersleverancier, omdat het verslag het niet in XBRL meldt. Dat laatste aantal heeft geen peildatum. Bij Alphabet
  en Nike is het open: het voorblad meldt het aantal per soort.
- **Controlecijfers naast het cijfer.** Het kwartaalcijfer en het jaarcijfer van de leverancier, het aantal nagerekend
  uit winst en winst per aandeel, en het verschil in procenten. Zij zijn bewijs, geen eigen cijfer van de belegger.
- **Een tegel met twee of drie waarden**: kasrendement met het rendement op de gemiddelde kas, uitkeringsrendement
  met dividend en inkoop, koers / boekwaarde met en zonder goodwill.
- **Een tussentijdse periode** met een eigen publicatie: eerste kwartaal, halfjaar of negen maanden.
- **Een terugval op een eerdere dag**: de wisselkoers van de koersdag ontbreekt en die van de dag ervoor telt, met
  de koers van die dag.
- **Een uitkomst in woorden**: "Koppeling aan de SEC: Bevestigd".
- **Een ander rekenmodel**: de bank heeft zeven eigen soorten.

## Wat de kaart en Analyse nu zelf beslissen

- **Analyse vertakt op de naam van de bron.** [`_aantal`](../../../../backend/aimm/analyse/prijs.py) kiest zijn regel met
  `aantal["bron"] != "EODHD"`, en acht redenen in dat bestand noemen de leverancier bij naam.
- **De kaart vertakt ook op die naam** (`aantal.bron === "EODHD"`) en schrijft de uitleg erbij: welk veld van de
  leverancier het is, dat AIMM het begrip toewees en dat de controle niet onafhankelijk is. De leverancier staat op 15
  regels in `prijstabel.tsx`, 4 in `prijs.tsx` en 4 in `boekwaarde.tsx`; ESMA FIRDS op 4.
- **De kaart schrijft de formules** van de tegels en van de bank, 15 regels met een reken- of deelteken in `prijs.tsx`
  en 7 in `boekwaarde.tsx`.
- **De kaart schrijft de uitleg bij `≈`**: "het aantal aandelen heeft geen peildatum".
- De cijferlijst van het gesprek leest de kaart uit, via `cijfer(…)` in `prijstabel.tsx`.

## Waarom een cijfer open is

| Soort | Reden | Aantal | Bij |
|---|---|---|---|
| Winst per aandeel over twaalf maanden | geen tussentijdse cijfers in XBRL; geen bericht na het jaarverslag | 5 | Ahold Delhaize, Sligro, Disney en twee andere |
| Aantal aandelen | het voorblad meldt het aantal per soort | 2 | Alphabet, Nike |
| Beurswaarde | er is meer dan één soort aandelen | 2 | Alphabet, Nike |
| Kasrendement, uitkeringsrendement, uitgekeerd deel van de kas | de beurswaarde, de kas of een deel van de uitkering is open, of van de kas staat alleen een grens vast | 9 | Sligro, Alphabet, Nike, Micron |
| Betaald dividend, betaalde inkoop, uitgekeerd | het verslag meldt geen afzonderlijke post voor dividend (Netflix) of voor inkoop (Sligro); zonder inkoop geen som | 3 | Netflix, Sligro |

## Toets aan de vier criteria

De maatstaf is een betrouwbare prijsanalyse, niet volledigheid.

| Criterium | Oordeel | Reden |
|---|---|---|
| 1. Permanent | deels | De uitkomst wordt bij elk gebruik opnieuw berekend. `prijstabel.tsx` staat nog in de lijst van regel A6 met schermen die een cijfer zelf benoemen; na deze stap kan het eraf. |
| 2. Generiek | voldoet niet | Analyse en de kaart vertakken op de naam van één leverancier. Een tweede bron voor het aantal aandelen, of een andere koersleverancier, vraagt een wijziging in Analyse en in de schermcode. |
| 3. Robuust | voldoet, met één gat | Een aantal zonder peildatum is gemerkt en werkt door in `≈`; een afwijking van het controlecijfer maakt het aantal open. Het gat: de uitleg bij `≈` en de herkomst van het aantal staan alleen op de kaart. |
| 4. Voldoende | voldoet voor koers / winst, deels voor kas- en uitkeringsrendement | Zie de tabel. |

**Aanpassing bij 2.** Normalisatie levert het aantal aandelen in één vorm, wat de bron ook is: begrip, waarde,
peildatum of de reden waarom die ontbreekt, bron en controlecijfers. Analyse beslist op die eigenschappen en noemt
de bron uit het gegeven. De kaart noemt geen bron.

**Aanpassing bij 3.** Uitleg, reden en herkomst horen bij het cijfer en bereiken elke lezer.

**Velden voor de prijsanalyse op deze kaart**

| Doel | Veld | Bron | Volledig bij twaalf aandelen | Betrouwbaarheid |
|---|---|---|---|---|
| Hoe duur is het aandeel op de laatste winst? | koers / winst | slotkoers; verwaterde winst per aandeel uit XBRL | 12 van 12 | de winst is die van het laatste jaarverslag; een nieuwer verslag staat erbij genoemd |
| En op een gemiddelde? | koers / gemiddelde winst | vijf boekjaren winst per aandeel, op de aandelenbasis van nu | 11 van 11 | altijd `≈`: oudere jaren zijn omgerekend met een nagerekend aantal |
| En op de laatste twaalf maanden? | winst over twaalf maanden | tussentijdse berichten uit SEC/XBRL | 6 van 11 | alleen waar XBRL tussentijdse cijfers heeft |
| Wat is het bedrijf waard op de beurs? | aantal aandelen × koers | XBRL waar het verslag het meldt, anders de koersleverancier | 10 van 12 | `≈` zonder peildatum; open bij meer dan één soort aandelen |
| Wat levert de kas op de koers? | kasrendement | kas van Verdienkracht ÷ beurswaarde | 8 van 11 | erft de grens van de kas en het merk van de beurswaarde |
| Wat keert het bedrijf uit op de koers? | uitkeringsrendement | betaald dividend en inkoop ÷ beurswaarde | 8 van 11 | idem |
| Bank: hoe duur tegenover de boekwaarde? | koers / boekwaarde, rendement op boekwaarde | balans uit XBRL | 1 van 1 | met en zonder goodwill |

## Wat bewust niet wordt vastgelegd

- **Een totaal uit aantallen per soort.** Bij Alphabet en Nike blijft de beurswaarde open. Optellen vraagt per soort
  een koers of het bewijs van gelijke rechten; dat is een eigen stap.
- **Een peildatum bij het aantal van de koersleverancier.** De bron geeft er geen. Het merk `≈` zegt dat.
- **Een tweede bron voor het aantal aandelen.** De vorm maakt haar mogelijk; toevoegen verandert de analyse van nu
  niet.

## Aannames en risico's voor de prijsanalyse

- **Het aantal aandelen van de leverancier wordt getoetst aan cijfers van dezelfde leverancier.** De kaart zegt dat
  de controle niet onafhankelijk is. Die zin moet de specialist ook bereiken.
- **Een dag zonder wisselkoers.** Deze kaart valt terug op de dag ervoor, Koers en jaarwinst laat koers / winst dan
  open. Dat verschil bestaat op de startversie en vraagt een besluit van Erwin.
- **De gemiddelde winst** rust op een nagerekend aantal aandelen per jaar. Een fout daarin verschuift koers /
  gemiddelde winst, niet koers / winst.
- **De meting is van één dag.** De rendementen verschuiven met elke slotkoers.
