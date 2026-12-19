# Verdienkracht in één oogopslag

## Scherm

Het visuele ontwerp staat op het canvas [Verdienkracht: voorstel weergave](https://claude.ai/artifact/Jup34XaE1qGT7oTJxJm2Xm),
artboard **lijnen**. Gebruik de bestaande [huisstijl](../../../frontend/app/globals.css).
Het voorbeeld gebruikt Apple, tien boekjaren, in miljoenen USD.

```text
← Mijn aandelen
Verdienkracht
Apple Inc. · AAPL · Verenigde Staten · boekjaar loopt tot eind september

Opgehaald op … · SEC 10-K · US GAAP          [5 jaar] [10 jaar] 2017–2026  [Opnieuw ophalen]

┌ Operationele marge 2026 ┐┌ Rendement op aangewend ┐┌ Kasstroom / winst ┐┌ Vrije kasstroom 2026 ┐┌ Prijs             ┐
│ 33,0%                   ││ kapitaal 2026  73,8%   ││ 105%              ││ 136,1 mld USD        ││ Nog niet berekend │
│ +1,0 pp · gem. 28,9%    ││ 2017: 23,7%            ││ 2017–2026         ││ 2025: 98,8 · +38%    ││                   │
└─────────────────────────┘└────────────────────────┘└───────────────────┘└──────────────────────┘└───────────────────┘

Waar blijft elke 100 USD omzet?                         (gestapelde staaf per jaar, ongewijzigd)
Omzet                                                    (lage staafgrafiek)

Rendement op kapitaal vóór belasting
Welke factor draagt het rendement?   rendement = marge × omloop · index, 2017 = 100
Ruim 80% van de stijging komt uit de omloop, minder dan 20% uit de marge.
311 ┤                                         ━━━━━━━ rendement
252 ┤                              ─ ─ ─ ─ ─ ─ ─ omloop
123 ┤ · · · · · · · · · · · · · · · · · · · · marge
100 ┤╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌ 2017 = 100
     2017                                  2026
━ Rendement 23,7% → 73,8%   ─ ─ Omloop 88,6 → 223,6   · · Marge 26,8% → 33,0% · gemiddeld 28,9%

Van winst naar kas                                Operationele kasstroom / groepswinst 2017–2026  105%
Wat blijft over na investeringen? 2026            Kasstroom min groepswinst
 145.097   −9.041   136.056 ┆ −13.789   122.267    ▲ 15.874 … 24.518        12.922
 ███████   ▀▀▀▀▀▀   ███████ ┆  ╌╌╌╌╌    ╎     ╎    ─────────────────────────────── 0
 kasstroom invest.  vrije   ┆  aandelen- na        ▼                  −528 (2025)
                    kasstroom   beloning           
▶ Bekijk bedragen per jaar
```

- **Kerncijfers.** Eén rij tegels die op een smal scherm doorloopt naar meerdere rijen.
  Groot getal, daaronder het vergelijkingspunt in gewone tekst. Een richting staat in tekens
  (+, −), niet alleen in kleur. De prijstegel heeft de waarschuwingsstijl.
- **Index.** Doorgetrokken lijn voor rendement, gestreepte lijn voor omloop en gestippelde
  lijn voor marge. De referentielijn op 100 is gestreept en grijs. Labels staan rechts naast
  het eindpunt. Het nieuwste jaar is vet. De schaal begint bij 0.
- **Waterval.** Bruto investeringen in de foutkleur, vrije kasstroom in de merkkleur.
  De variant na aandelenbeloning staat rechts van een stippellijn en is alleen omlijnd.
- **Verschil kasstroom en winst.** Staven vanaf één nullijn. Een positief verschil gaat
  omhoog in de merkkleur, een negatief naar beneden in de foutkleur met het getal eronder.
- **Ontbrekend jaar.** De lijn onderbreekt, de staaf krijgt een streepje en de reden staat
  eronder in gewone taal.

## Van bron naar scherm

Er komen geen nieuwe brongegevens bij. De [vijf stappen](../../../CLAUDE.md#architectuur) blijven gescheiden.

| Getal op het scherm | Bron in de analyse |
|---|---|
| Marge, rendement, omloop, omzet per jaar | bestaande uitkomst van [Verdienkracht](../.archive/02-verdienkracht/spec.md) en [Rendement op kapitaal](../.archive/04-rendement-op-kapitaal/spec.md) |
| Kasstroom, investeringen, vrije kasstroom, aandelenbeloning, totalen per periode | bestaande uitkomst van [Winstkwaliteit](../.archive/06-winstkwaliteit/spec.md) |
| Verschil met vorig jaar, gemiddelde marge, kas / winst, verandering vrije kasstroom | nieuw, per periode |
| Index per maat en bijdrage van marge en omloop | nieuw, per periode |

Analyse berekent de nieuwe waarden per periode van vijf en tien jaar, zoals bij Winstkwaliteit.
De index begint bij het eerste jaar met een waarde. De bijdrage is de verhouding tussen
`ln(marge eind / marge begin)` en `ln(rendement eind / rendement begin)`, en hetzelfde voor de omloop.
Rapportage toont die uitkomst, rondt af voor weergave en rekent niet zelf.

## Volgende stap

Het canvas toont ook wat deze stap nog niet levert. Het staat daar met het label **Voorbeeldwaarden**:

- **Waar zit het aangewend kapitaal?** Per jaar een gestapelde staaf: kas en verhandelbare
  effecten tegenover overig aangewend kapitaal. Voor Apple daalt het aandeel kas en effecten van 98% naar 58%.
- **Rendement op operationeel kapitaal.** Een lijn zonder kas en beleggingen. Voor Apple: 301% in 2017, 165% in 2026.
- **Prijskaart en vereiste marge.** Een stippellijn bij de marge en koers en waarden als punten op één schaal.

De eerste twee vragen een definitie van operationeel kapitaal in het
[rekenkader](../../../docs/theorie/ondernemingen/rekenkader.md#rendement-op-kapitaal)
en balansposten voor kas, effecten en kortlopende rentedragende schuld.
