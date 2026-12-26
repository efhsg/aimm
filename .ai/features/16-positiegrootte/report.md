# Bouwverslag 16 · Positiegrootte

## Resultaat

Op **Prijs** staat onder "Welk rendement geeft deze koers mij?" de kaart "Hoe groot mag mijn belang zijn als het tegenzit?". De belegger kiest een stresspad en ziet
het huidige belang naast beide grenzen, de maximale positie, de grens die beslist, de ruimte of het teveel en het verlies op de portefeuille. Daaronder staat de
optelling van uitkeringen en verkoop tot het verlies per aandeel. De kaart deelt de berekening en **Bewaar** met 14 en 15.

## Waar de beslissingen staan

| Beslissing | Plaats |
|---|---|
| Verlies, maximum, bindende grens, ruimte, status, geldigheid van de stresskeuze en van de normen | `analyse/positie.py` |
| Ontvangsten, verkoop, blokkade en voorbehoud per pad | `analyse/prijsgrenzen.py`; geeft de redenen nu ook per pad, ook bij gewicht nul |
| Vorm van de invoer; positie bij een oude berekening | `app.py` |
| Tonen en invullen | `frontend/app/waardering/positie.tsx` |

## Bewijs

Geproefd in de app van de worktree met AD.AS uit de broncache, koers €36,52 en de invoer van 14 en 15. De uitgangsberekening had de vorm van vóór deze stap.

| Proef | Uitkomst |
|---|---|
| Oude berekening openen | geen stresspad gekozen, maximum open met reden |
| Negatief, €8, belang 8% | verlies €21,774433 en 59,62%; maximum 6,71%; 1,29 procentpunt te veel; 4,77% van de portefeuille; voorwaardelijk |
| Negatief, vervolgwaarde | 10%, 2 procentpunt ruimte |
| Negatief, €0 | 4,91%, 3,09 procentpunt te veel |
| Basis | geen verlies, 10%, 2 procentpunt ruimte; de tekst van het antwoord van 15 bleef gelijk |
| Belang 6,71% bij €8 | "minder dan 0,01 procentpunt te veel", met 6,708785% erbij |
| Belang 0%, leeg en −1% | 6,71 procentpunt ruimte; geen vergelijking; afgewezen met reden |
| Budget 0% | basis houdt 10%; negatief wordt 0%. Budget 101% is afgewezen en laat het maximum open |
| Basis, belang 10% | precies geen ruimte |
| Verkoopprijs leeg | open, geen nul |
| Kasbehoefte nul en onderbouwd geen kredietvoorwaarden | geen voorbehoud meer |
| Alleen negatief 3.800 in jaar 1 | geblokkeerd met 195,00 miljoen tekort; basis rekent door |
| Bewaren en herladen | zelfde antwoord |
| Horizon 5 naar 3 | open; toont 5 → 3 jaar en €8 → open. Terug naar 5: weer de oude uitkomst |
| Marge van negatief 3,1 naar 3% | toont wat er veranderde en vraagt herbeoordeling, ook na een wijziging in de tekst; pas de knop bevestigt |
| Shell Londen zonder wisselkoers, belang 12% | verlies open met reden; wel 2 procentpunt boven de concentratiegrens |
| ING | geen van de drie kaarten |
| 375 px | de kaart past zonder schuiven |

`backend/tests/test_positie.py` bewaakt de bronproef, precies gelijke grenzen, een blokkade van alleen het eigen pad en verouderde of ongeldige invoer,
ook een gewijzigde aanname die de uitkeringen gelijk laat.
De architectuurcontrole vond geen schendingen.

## Hersteld na de review

**De aanname die niet klopte:** een samenvatting zou genoeg zeggen over wat erachter zit.

| Bevinding | Waar de aanname besliste | Nu |
|---|---|---|
| R1-F1 | `_moment` in `positie.py` bewaarde van het pad alleen een versiecode en het uitkeringstotaal; `positie.tsx` had dus niets anders te tonen | `grondslag` in `prijsgrenzen.py` staat naast de versiecode en omvat dezelfde gegevens. De stresskeuze bewaart haar. Analyse vergelijkt per veld; de kaart toont naam, oud en nieuw |
| R1-F2 | `positie.tsx` rondde voor de waarschuwing met `toFixed` en voor het scherm met de Nederlandse notatie | De waarschuwing vergelijkt het getoonde getal zelf met het onafgeronde. Zij geldt ook voor de resterende ruimte, het maximum bij de standaard en de uitgeschreven grens door verliesbudget. Die drie hadden geen waarschuwing |

| Proef in de app, Ahold | Uitkomst |
|---|---|
| Negatief met €8, bewaard; eindgroei 2 naar 1%, bewaard en heropend | "Duurzame groei van de winst: 2% → 1%"; het maximum blijft 6,71% |
| Daarna ook kas 3.700 en marktpremie 5% | elk met oud en nieuw, en uitkeringen 6,75 → 6,85 EUR; na de knop is de vraag weg |
| Basis, concentratiegrens 6,715% | 6,72%, "naar boven afgerond", met 6,715% erbij |
| Zelfde grens, belang 4,72% | 2,00 procentpunt ruimte, "naar boven afgerond van 1,995" |
| Concentratiegrens 6,714% | 6,71%, terecht zonder waarschuwing |
| Budget 3% | maximum bij de standaard 6,71%, "naar boven afgerond van 6,708785" |
| De vier rijen van de bronproef en het tekort van 195,00 miljoen | gelijk aan hierboven |

## Keuzes

- De rekening gaat in breuken: een verlies van een derde geeft bij 4% budget precies 12%.
- Een stresskeuze onthoudt horizon, padversie met de aannames erachter, verkoopwijze, verkoopprijs en uitkeringen. Elk pad houdt zijn eigen onderbouwing. Een andere toetskoers maakt haar niet verouderd.
- Alleen een ontbrekende of verouderde stresskeuze of haar onderbouwing maakt de uitkomst voorwaardelijk. Ontbreekt de onderbouwing van het pad of de verkoop, of is die
  van de verkoop verouderd, dan staat dat in beeld zonder de status te wijzigen, zoals bij 15.
- Is het pad geblokkeerd maar het verlies te berekenen, dan heet dat verlies technisch en niet bruikbaar.
- Afwijkende grenzen vragen een motivering en tonen het maximum bij de standaard, volgens A.1 van het rekenkader.

## Wat open blijft

- Geldt één krediettoets voor alle paden, dan vraagt een wijziging in één pad ook bij de andere bevestiging. Dat is de regel van 15. In stap 3 staat basis na de
  kasbehoefte bij negatief daarom op voorwaardelijk tot de toets is bevestigd.
- Bij 375 px steekt het keuzeveld "Bewaarde berekening" van kaart 14 er 7 px uit bij de naam "Proef AD.AS". Dat veld is hier niet gewijzigd.
- Het geval waarin convenant of buffer blokkeert terwijl het verlies wel te berekenen is, is niet op het scherm geproefd.
- Kaart 15 noemt bij een verouderde aanname nog alleen "een eerdere versie van de paden", zonder oud en nieuw. Dat is haar eigen, eerder afgesproken gedrag.
- Veranderden de opgeslagen jaarcijfers, dan meldt de kaart dat zonder bedragen. Dit geval is niet op het scherm geproefd.
- De kaart zit niet in het cijferpakket of een gesprek, net als die van 14 en 15.
