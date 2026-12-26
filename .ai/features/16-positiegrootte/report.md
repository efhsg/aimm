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
| Marge van negatief 3,1 naar 3% | uitkeringen 6,75 → 6,35 EUR; vraagt herbeoordeling, ook na een wijziging in de tekst; pas de knop bevestigt |
| Shell Londen zonder wisselkoers, belang 12% | verlies open met reden; wel 2 procentpunt boven de concentratiegrens |
| ING | geen van de drie kaarten |
| 375 px | de kaart past zonder schuiven |

`backend/tests/test_positie.py` bewaakt de bronproef, precies gelijke grenzen, een blokkade van alleen het eigen pad en verouderde of ongeldige invoer.
De architectuurcontrole vond geen schendingen.

## Keuzes

- De rekening gaat in breuken: een verlies van een derde geeft bij 4% budget precies 12%.
- Een stresskeuze onthoudt horizon, padversie, verkoopwijze, verkoopprijs en uitkeringen. Elk pad houdt zijn eigen onderbouwing. Een andere toetskoers maakt haar niet verouderd.
- Alleen een ontbrekende of verouderde stresskeuze of haar onderbouwing maakt de uitkomst voorwaardelijk. Ontbreekt de onderbouwing van het pad of de verkoop, of is die
  van de verkoop verouderd, dan staat dat in beeld zonder de status te wijzigen, zoals bij 15.
- Is het pad geblokkeerd maar het verlies te berekenen, dan heet dat verlies technisch en niet bruikbaar.
- Afwijkende grenzen vragen een motivering en tonen het maximum bij de standaard, volgens A.1 van het rekenkader.

## Wat open blijft

- Geldt één krediettoets voor alle paden, dan vraagt een wijziging in één pad ook bij de andere bevestiging. Dat is de regel van 15. In stap 3 staat basis na de
  kasbehoefte bij negatief daarom op voorwaardelijk tot de toets is bevestigd.
- Bij 375 px steekt het keuzeveld "Bewaarde berekening" van kaart 14 er 7 px uit bij de naam "Proef AD.AS". Dat veld is hier niet gewijzigd.
- Het geval waarin convenant of buffer blokkeert terwijl het verlies wel te berekenen is, is niet op het scherm geproefd.
- De kaart zit niet in het cijferpakket of een gesprek, net als die van 14 en 15.
