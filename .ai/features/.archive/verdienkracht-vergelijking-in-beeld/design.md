# Ontwerp — het vergelijkingspunt in beeld

Hoort bij de [spec](spec.md). Het ontwerp staat op Erwins canvas
[Verdienkracht – kerncijfers](https://claude.ai/artifact/V2DYhv9M8icUZBTweKiUXR).
Dat canvas is privé. De map [ontwerp](../../../../docs/ontwerp/verdienkracht-vergelijking-in-beeld/) bevat daarom de bron van elk
artboard als naslag voor maten, kleuren en teksten. Die bestanden zijn geen
code om over te nemen en tonen in een browser alleen hun opmaak, zonder de
canvasomgeving.

| Rij | 5 jaar | 10 jaar |
|---|---|---|
| 1 Kerncijfers | [rij1-5jaar](../../../../docs/ontwerp/verdienkracht-vergelijking-in-beeld/rij1-5jaar.html) | [rij1-10jaar](../../../../docs/ontwerp/verdienkracht-vergelijking-in-beeld/rij1-10jaar.html) |
| 2 Marge en omzet | [Shell](../../../../docs/ontwerp/verdienkracht-vergelijking-in-beeld/rij2-5jaar-shell.html) · [Ahold Delhaize](../../../../docs/ontwerp/verdienkracht-vergelijking-in-beeld/rij2-5jaar-ahold.html) | [rij2-10jaar](../../../../docs/ontwerp/verdienkracht-vergelijking-in-beeld/rij2-10jaar.html) |
| 3 Rendement | [rij3-5jaar](../../../../docs/ontwerp/verdienkracht-vergelijking-in-beeld/rij3-5jaar.html) | [rij3-10jaar](../../../../docs/ontwerp/verdienkracht-vergelijking-in-beeld/rij3-10jaar.html) |
| 4 Van winst naar kas | [rij4-5jaar](../../../../docs/ontwerp/verdienkracht-vergelijking-in-beeld/rij4-5jaar.html) | [rij4-10jaar](../../../../docs/ontwerp/verdienkracht-vergelijking-in-beeld/rij4-10jaar.html) |

## Vaste keuzes

- **Staven voor niveaus, lijnen voor verloop.** Rij 2 en rij 4 gaan over
  hoeveelheden per jaar en gebruiken staven vanaf nul. Rij 3 gaat over de
  ontwikkeling en gebruikt lijnen. Erwin heeft lijnen voor rij 2 afgewezen.
- **Het nieuwste jaar valt op** door een donkere vulling en vette cijfers.
  Eerdere jaren zijn licht. Het verschil zit in helderheid en gewicht.
- **Eén referentie per grafiek.** Het gemiddelde bij de marge, de groepswinst
  bij de kas, 100 bij de omloop. Een referentie is een streep of streeplijn in
  de tekstkleur, nooit een reekskleur.
- **Cijfers bij het beeld.** Elke staaf en elk punt draagt zijn waarde.
- **Tekst alleen voor wat het beeld openlaat.** Onder een kaart staan hooguit
  drie korte statusregels: wat open is, waar op te letten, en de definitie.
- **Zelfde jaarkolommen binnen een kaart.** Grafieken in één kaart delen hun
  jaren, zodat het oog verticaal kan vergelijken.

## Rij 1 — kerncijfers

Vier tegels en de tegel **Prijs**. Elke tegel heeft vier regels:

1. naam en periode;
2. het getal met eenheid;
3. één vergelijking in woorden, met teken;
4. één statusregel, en een link naar de kaart met het verloop.

| Tegel | Vergelijking |
|---|---|
| Operationele marge | verschil met de gemiddelde marge van de bekende jaren |
| Rendement op aangewend kapitaal | verschil met het gemiddelde rendement van de bekende jaren |
| Vrije kasstroom / groepswinst | onder, op of boven 100% bij positieve totale groepswinst |
| Vrije kasstroom | verschil met het vorige jaar |

Voor rij 1 gaan deze vergelijkingen voor op de voorbeelden op het canvas.
Noem per gemiddelde de meegetelde jaren. Toon de voorbehouden uit de
analyse in één statusregel per tegel. Bij Shell over 10 jaar zijn dat
bijvoorbeeld “Verlies in 2020 (−14,1%) en piek in 2022 (16,6%)” bij de marge,
“2019–2020 ontbreken · Piek in 2022 (20,0%)” bij het rendement en
“Met het groepsverlies van 2020” bij de kasdekking.
De vergelijking van begin- en eindjaar hoort bij de verdeling in rij 3.

**Prijs** is een gestippeld vak zonder vulling, met gewone tekstgrootte.

## Rij 2 — hoeveel blijft over van elke 100 omzet?

- **Margestaven** vanaf nul op een eigen schaal, met rasterlijnen. In de staaf
  staan onderaan de marge (vet) en het bedrijfsresultaat in miljoenen.
- **Gemiddelde** als streeplijn over alle jaren, met waarde en periode rechts.
- **Verlies** loopt vanaf dezelfde nullijn naar beneden en is gearceerd. De
  cijfers staan in een wit vakje in de staaf.
- **Kostensplitsing**, alleen als de publicatie haar geeft: per jaar een strook
  van 100 met kostprijs, overige kosten en wat overblijft, en de twee
  kostencijfers eronder.
- **Omzetstaven** in dezelfde kolommen, met de groei per jaar onder het jaar en
  de groei over de periode rechts.
- **Status:** of het bedrijfsresultaat is afgeleid of gerapporteerd.

## Rij 3 — wat verdient het bedrijf op elke 100 kapitaal?

- **Hoofdgrafiek:** rendement als dikke doorgetrokken lijn met ronde punten,
  marge als dunne stippellijn met vierkante punten, beide in procenten op één
  as. De waarde staat bij elk punt; de hoogste van de twee boven, de laagste
  onder het punt.
- **Omloop** in een kleine grafiek eronder, op dezelfde jaren, met een
  streeplijn op 100. De as begint niet bij nul; de waarden staan bij de punten.
- **Eén zin** legt het verband: ligt de omloop boven 100, dan ligt het
  rendement boven de marge.
- **Verdeling van de verandering** als balk van 100, met begin- en eindjaar in
  de kop. Levert de analyse geen verdeling, dan staat er "Niet vast te
  stellen" met haar reden.
- **Ontbrekende jaren** krijgen een grijs vlak met de reden. De lijn begint of
  stopt bij het vlak. Een lijn die wel vaststaat loopt door.
- **Status:** "Zonder externe maatstaf" en het voorbehoud uit de analyse.

## Rij 4 — van winst naar kas

- **Kop:** vrije kasstroom / groepswinst over de periode, met beide bedragen.
- **Waterval van het nieuwste jaar:** operationele kasstroom, bruto
  investeringen als gearceerde aftrekpost, vrije kasstroom. De groepswinst
  loopt als streep door deze drie staven. Daarnaast een vak **Onbekend** voor
  leases en rente, zonder hoogte die een bedrag suggereert.
- **Kas en groepswinst per jaar:** ongewijzigd ten opzichte van live. Een
  groepsverlies ligt als streep onder de nullijn, met het bedrag erbij.
- **Periode opgeteld:** één balk van 100. Vrije kasstroom en investeringen zijn
  de delen van de operationele kasstroom; de groepswinst is een streep op haar
  plek in die balk.
- **Status:** wat open is door leases en rente, en de definitie.

## Niet getekend

- Een ontbrekend jaar midden in een reeks. Bij Shell ontbreekt alleen het begin.
- Een negatieve vrije kasstroom en een negatieve operationele kasstroom.
- Een kostensplitsing die niet aansluit; live heet dat segment "Sluit niet aan".
- Tegengestelde bijdragen van marge en omloop in de verdelingsbalk.
- Het smalle scherm.

De bouwer kiest de vorm voor deze gevallen binnen de vaste keuzes hierboven.
