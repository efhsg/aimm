# Verdienkracht in één oogopslag

## Scherm

Het visuele ontwerp staat op het canvas [Verdienkracht: voorstel weergave](https://claude.ai/artifact/Jup34XaE1qGT7oTJxJm2Xm),
artboard **lijnen**. Gebruik de bestaande [huisstijl](../../../../frontend/app/globals.css).
Het voorbeeld gebruikt Apple, tien boekjaren, in miljoenen USD.

```text
← Mijn aandelen
Verdienkracht
Apple Inc. · AAPL · Verenigde Staten · boekjaar loopt tot eind september

Opgehaald op … · SEC 10-K · US GAAP          [5 jaar] [10 jaar] 2017–2026  [Opnieuw ophalen]

┌ Operationele marge 2026 ┐┌ Rendement op aangewend ┐┌ Kasstroom / winst ┐┌ Vrije kasstroom 2026 ┐┌ Prijs             ┐
│ 33,0%                   ││ kapitaal 2026  73,8%   ││ 118,0%            ││ 136,1 mld USD        ││ Nog niet berekend │
│ +1,0 pp · gem. 28,9%    ││ 2017: 23,7%            ││ 2017–2026         ││ 2025: 98,8 · +38%    ││                   │
└─────────────────────────┘└────────────────────────┘└───────────────────┘└──────────────────────┘└───────────────────┘

Waar blijft elke 100 USD omzet?                         (gestapelde staaf per jaar, ongewijzigd)
Omzet                                                    (lage staafgrafiek)

Rendement op kapitaal vóór belasting
Welke factor draagt het rendement?   rendement = marge × omloop · index, 2017 = 100
De hogere omloop verklaart 81,5% van de stijging en de hogere marge 18,5%.
311 ┤                                         ━━━━━━━ rendement
252 ┤                              ─ ─ ─ ─ ─ ─ ─ omloop
123 ┤ · · · · · · · · · · · · · · · · · · · · marge
100 ┤╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌ 2017 = 100
     2017                                  2026
━ Rendement 23,7% → 73,8%   ─ ─ Omloop 88,6 → 223,6   · · Marge 26,8% → 33,0% · gemiddeld 28,9%

Van winst naar kas                                Operationele kasstroom / groepswinst 2017–2026  118,0%
                                                  1.003.289 tegenover 849.948 miljoen USD
Wat blijft over na investeringen? 2026            Kasstroom min groepswinst
 145.097   −9.041   136.056                       ▲ 15.874 … 24.518        12.922
 ███████   ▀▀▀▀▀▀   ███████                       ─────────────────────────────── 0
 kasstroom invest.  vrije kasstroom               ▼                  −528 (2025)
 Aandelenbeloning 13.789 drukt de winst zonder dezelfde kasuitgave.
▶ Bekijk bedragen per jaar
```

- **Kerncijfers.** Eén rij tegels die op een smal scherm doorloopt naar meerdere rijen.
  Groot getal, daaronder het vergelijkingspunt in gewone tekst. Een richting staat in tekens
  (+, −), niet alleen in kleur. De prijstegel heeft de waarschuwingsstijl.
  Bij een wissel van valuta of activiteiten toont de tegel voor vrije kasstroom beide
  jaarbedragen met valuta en de reden waarom de jaarverandering ontbreekt.
- **Index.** Doorgetrokken lijn voor rendement, gestreepte lijn voor omloop en gestippelde
  lijn voor marge. De referentielijn op 100 is gestreept en grijs. Labels staan rechts naast
  het eindpunt. Het nieuwste jaar is vet. De schaal omvat 100 en alle waarden, ook negatieve indices; nul alleen als een waarde eronder komt. De grafiek vult de kaartbreedte.
  Toon bij de lijnen de bestaande waarschuwingen per maat en jaar en in de zin het gevolg
  voor de uitleg van de verandering. Behoud de werkelijke waarden ook zonder index.
- **Waterval.** Bruto investeringen in de foutkleur, vrije kasstroom in de merkkleur.
  Aandelenbeloning staat als toelichting onder de waterval.
- **Verschil kasstroom en winst.** Staven vanaf één nullijn. Een positief verschil gaat
  omhoog in de merkkleur, een negatief naar beneden in de foutkleur met het getal eronder.
  Gebruik de jaren uit de operationele vergelijking. Geef bij uitgesloten jaren de reden
  in plaats van een staaf en behoud de bedragen met valuta onder **Bekijk bedragen**.
- **Ontbrekend jaar.** De lijn onderbreekt, de staaf krijgt een streepje en de reden staat
  eronder in gewone taal.

## Van bron naar scherm

Er komen geen nieuwe brongegevens bij. De [vijf stappen](../../../../CLAUDE.md#architectuur) blijven gescheiden.

| Getal op het scherm | Bron in de analyse |
|---|---|
| Marge, rendement, omloop, omzet per jaar | bestaande uitkomst van [Verdienkracht](../02-verdienkracht/spec.md) en [Rendement op kapitaal](../04-rendement-op-kapitaal/spec.md) |
| Kasstroom, investeringen, vrije kasstroom, aandelenbeloning, totalen na investeringen en na leases en rente | bestaande uitkomst van [Winstkwaliteit](../06-winstkwaliteit/spec.md) |
| Verschil met vorig jaar, gemiddelde marge, operationele kasstroom en groepswinst als totalen en verhouding, verandering vrije kasstroom | nieuw, per periode |
| Index per maat en bijdrage van marge en omloop | nieuw, per periode |

Analyse berekent de nieuwe waarden per periode van vijf en tien jaar, zoals bij Winstkwaliteit.
Gebruik voor de operationele totalen dezelfde selectie als bij Winstkwaliteit met
`operationeel` als kasmaat. Toon beide totalen, meegetelde jaren en uitsluitingen bij de vergelijking.
Volg de [voorwaarden per verhouding](spec.md#afbakening). De index is 100 maal de jaarwaarde
gedeeld door de waarde in het eerste getoonde jaar. Schuif het basisjaar nooit op.
Het aandeel per factor is `ln(factor eind / factor begin) / ln(rendement eind / rendement begin)`.
Bereken met ongeronde waarden en behoud het teken als de factoren elkaar tegenwerken.
Rapportage toont die uitkomst, rondt af voor weergave en rekent niet zelf.

## Volgende stap

Het canvas toont ook wat deze stap nog niet levert. Het staat daar met het label **Voorbeeldwaarden**:

- **Waar zit het aangewend kapitaal?** Per jaar een gestapelde staaf: kas en verhandelbare
  effecten tegenover overig aangewend kapitaal. Voor Apple daalt het aandeel kas en effecten van 98% naar 58%.
- **Rendement op operationeel kapitaal.** Een lijn zonder kas en beleggingen. Voor Apple: 301% in 2017, 165% in 2026.
- **Prijskaart en vereiste marge.** Een stippellijn bij de marge en koers en waarden als punten op één schaal.

De eerste twee vragen een definitie van operationeel kapitaal in het
[rekenkader](../../../../docs/theorie/ondernemingen/rekenkader.md#rendement-op-kapitaal)
en balansposten voor kas, effecten en kortlopende rentedragende schuld.
