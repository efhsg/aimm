# Bouwverslag 15 · Persoonlijke prijsgrenzen

## Resultaat

Op **Prijs** staat onder "Is de koers verdedigbaar?" de kaart "Welk rendement geeft deze koers mij?". De belegger ziet het jaarrendement bij de toetskoers, de eigen
koop- en houdgrens met hun afstand tot de koers, de modelzone in woorden en wat nog openstaat. Daaronder staan de bijdrage per pad, de ontvangsten per jaar tot
aan elke grens en de invloed van de verkoopprijs. De kaart deelt de berekening en **Bewaar** met 14, en verandert de economische waarde en het prijsoordeel niet.

## Waar de beslissingen staan

| Beslissing | Plaats |
|---|---|
| Weging, rendement, grenzen, zone, blokkade, voorbehoud, waarderingsverhouding, verouderde aannames | `analyse/prijsgrenzen.py` |
| Jaarpaden, financiering en economische waarde, ongewijzigd | `analyse/waardering.py` |
| Controle van de invoer; prijsgrenzen bij een oude berekening | `app.py` |
| Tonen en invullen | `frontend/app/waardering/prijsgrenzen.tsx` en `keuzes.tsx` |

## Bewijs

Gerekend in de app van de worktree met Ahold Delhaize uit de broncache en de vaste invoer van 14.

| Proef | Uitkomst |
|---|---|
| Berekening van 14 zonder persoonlijke invoer openen | vier paden en waarden staan er; geen gewichten, reden genoemd |
| Bronproef, €36,52 | 3,76%; €28,08 en €34,60; verkoop €33,84; voorwaardelijk, zonder label |
| Gewogen uitkeringen jaar 1–5 | 1,7817, 1,8266, 1,8727, 1,9199 en 1,9684 |
| Vereiste verkoop voor 10% en 0% | €47,43 en €27,15 |
| 90% van elke verkoop | €25,98, €31,95 en 1,93% |
| Waarderingsverhouding 18,67 blijft | verkoop €36,74; €29,89, €36,88 en 5,23% |
| Alleen de toetskoers naar €28 | verhouding, verkoop en grenzen gelijk; 10,07% |
| Horizon drie jaar | €28,79, €32,85 en 1,18%; de verkoopaanname vraagt bevestiging |
| Houdnorm uit | houdgrens en zone niet van toepassing, kooptoets blijft |
| Kasbehoefte nul, zonder krediettoets | voorwaardelijk |
| Met vastgelegd "geen beperkende voorwaarden" | KOPEN bij €28 en op de koopgrens, HOUDEN bij €30 en op de houdgrens, VERKOPEN bij €36,52 |
| Schuldlimiet 15.000 tegenover 16.000 | geblokkeerd met die reden |
| Eenmalig 2.000 of 5.500 in de basis | geblokkeerd: 292,12 onder de buffer, of 187,12 tekort |
| Basispad zonder omzetgroei | geen gewogen uitkomst, met reden |
| Bewaren, wijzigen, herladen | de bewaarde keuzes en uitkomst komen terug; oudere berekeningen blijven staan |
| Shell zonder wisselkoers | koersvergelijking open met reden, bedragen in USD |
| ING | geen kaart |
| 375 px | geen schuivende pagina |

Shell is geproefd op de notering in Londen (GBP); de standaardlijst van de broncache bevat Shell Amsterdam niet. De route is dezelfde: USD-cijfers en een andere beursvaluta.
De proef gebruikte een wisselkoers die in het formulier is leeggemaakt. Een som van nul is in de rekenkern getoetst, niet op het scherm.

**Onafhankelijke controle, A.12 voorbeeld 4.** De vier paden uit het rekenkader gaan met uitvoerbare financiering door dezelfde functie. Uitkomst: uitkeringen
€1,45, €1,45 en €1,60 plus €67 verkoop, samen €68,60 in jaar drie. Bij €58 volgen €54,06, €61,96, 7,39% en **HOUDEN**.

`backend/tests/test_prijsgrenzen.py` bewaakt acht risico's: een bevestiging die alleen voor haar eigen keuze geldt, de bronproef, de omslagverhouding naast een eigen prijs, een afgekeurde wisselkoers, het label op de onafgeronde grens, geen label zonder volledige toets, geen stil verdwenen
pad of oude prijs, en voorbeeld 4. Herhalen: `sh scripts/check.sh`.

## Hersteld na de review

**De aanname die niet klopte:** een ingevuld of berekend getal zou zijn geldigheid vanzelf meenemen naar een andere plek. Zij besliste hier:

| Bevinding | Waar de aanname besliste | Nu |
|---|---|---|
| R1-F1 | `keuzes.tsx`: elke bewerking legde de hele aanname vast bij het pad van dat moment. Dat gold voor krediet, verkoop, gewichten en ontvangst | Alleen een nog lege aanname wordt bij het invullen vastgelegd. Een bewerking van een verouderde aanname wist haar vastlegging; alleen de knop bevestigt. Een schending blijft gelden |
| R1-F2 | `prijsgrenzen.py`: één omslagverhouding verving elke gekozen verkoop | Eigen prijzen en andere verkoopwijzen blijven staan. De verhouding geldt alleen voor de paden met dezelfde maat, en de kaart noemt die |
| R1-F3 | `prijsgrenzen.py` en de kaart gebruikten de ruwe wisselkoers | Omrekenen kan alleen als `waardeer` de koers met haar wisselkoers en datum goedkeurde. Anders staat de grens in de rekenvaluta |
| R1-F4 | De kaart toonde het voorbehoud alleen bij de hoofdstatus "voorwaardelijk" | Analyse geeft het voorbehoud per berekende uitkomst; de kaart toont het in elke regel en ook bij een open hoofdkeuze |

| Proef in de app | Uitkomst |
|---|---|
| Ahold bij €27, limiet 16.500, schuld van 16.000 naar 17.000, daarna een punt in de toelichting | KOPEN wordt voorwaardelijk en blijft dat; de toets vraagt bevestiging |
| Daarna uitkomst 17.000; dan 16.400; dan de knop | geblokkeerd; voorwaardelijk; pas na de knop weer KOPEN |
| Eigen verkoopprijs, horizon naar drie jaar, tekst gewijzigd | de prijs telt niet mee tot de knop haar voor jaar 3 bevestigt |
| Ahold bij €27, Negatief op een eigen prijs van €5 | 17,75 keer de kasstroom in de drie andere paden, met die paden genoemd |
| Shell, koersdatum een jaar terug of zonder datum van de wisselkoers | grens in USD met de reden; op dezelfde dag weer in GBP |
| Ahold met vier gewichten, nog zonder verkoopkeuze | 3,76% en 5,23% staan er als voorwaardelijk, met de open toetsen erboven |
| Bronproef opnieuw | alle bedragen gelijk |

De aannames van Shell in deze proef zijn verzonnen; zij toetsen alleen de omrekening.

## Hersteld na de tweede review

**De aanname die niet klopte:** één invoervak zou één aanname zijn. Het vak voor verkoop en dat voor krediet bevatten meerdere keuzes, met één bevestiging en gedeelde
gegevens. Wie de ene keuze bevestigde, maakte zo ook de verborgen bedragen van de andere geldig (R2-F1). Het herstel van R1-F1 regelde alleen bewerken, niet wisselen.
Zij besliste in de vorm van de invoer (`app.py`, `model.ts`), het invullen (`keuzes.tsx`), de bevestigknop (`prijsgrenzen.tsx`) en de toets (`prijsgrenzen.py`).

Elke keuze heeft nu eigen bedragen, een eigen onderbouwing en een eigen vastlegging, bij alle paden en per pad. Wisselen toont wat bij die keuze hoort, met het jaar en
de padversie van toen. Gewichten en ontvangst kennen maar één keuze en veranderden niet.

| Wisselproef met Ahold, vier gewichten, kasbehoefte nul | Uitkomst |
|---|---|
| Koers €30, eigen prijs €40 voor jaar 5; dan jaar 3 met vervolgwaarde, bevestigd | €28,79 en HOUDEN |
| Terug naar de eigen prijs | koopgrens open: "Je verkoopprijs geldt voor jaar 5"; €40 blijft in beeld |
| Pas na de knop "Geldt voor jaar 3" | €34,59 en KOPEN; na bewaren en heropenen gelijk |
| Koers €27, limiet 16.500 getoetst bij schuld 16.000; schuld 17.000 met "Geen beperkende voorwaarden" | KOPEN op grond van die nieuwe verklaring |
| Terug naar de getoetste voorwaarden | voorwaardelijk: de toets hoort bij een eerdere versie van het pad |
| Uitkomst 17.000 ingevuld | geblokkeerd |
| Bronproef vooraf | €28,08, €34,60 en 3,76%, gelijk |

## Hersteld na de derde review

**De aanname die niet klopte:** de lijst met te bevestigen aannames zou altijd bij de invoer van nu horen. Tijdens het rekenen en bij onleesbare invoer staat de vorige
uitkomst nog in beeld. De bevestigknop in `prijsgrenzen.tsx` schreef dan in een keuze die al gewist kon zijn; `naarServer` liep daarop vast (R3-F1).

De knop is nu alleen te gebruiken als de getoonde berekening bij de invoer hoort, met dezelfde status als **Bewaar**. De bevestigknop van het prijsoordeel deed dat al.
Het formulier legt een eerste keuze tijdens het rekenen vast bij de vorige versie; die vraagt daarna gewoon bevestiging. De peilkoersknop leest alleen de invoer zelf.

Proef in de app met Ahold: een verouderde keuze wissen en dan de bevestigknop gebruiken, ook met een klik vanuit het script. Tijdens het rekenen is de server
vertraagd; de onleesbare invoer is een letter bij Horizon.

| Keuze | Tijdens het rekenen | Bij onleesbare invoer |
|---|---|---|
| Verkoop | knop uit, geen lege keuze; bewaard en heropend | knop uit, geen lege keuze; na herstel van de invoer bewaard en heropend |
| Krediet | knop uit, geen lege keuze; bewaard en heropend | knop uit, geen lege keuze; na herstel van de invoer bewaard en heropend |

De wisselproeven en de bronproef geven dezelfde uitkomsten als hierboven.

## Keuzes

- Koers en grens bepalen de zone, niet de benaderde rentevoet. Op de grens zelf is de norm dus precies gehaald.
- Financiering en krediet tellen over de hele prognose, ook na de horizon: een koper betaalt voor wat daarna komt.
- De peilkoers van de waarderingsverhouding is vastgelegd en beweegt niet mee met de toetskoers. Een knop neemt de toetskoers over.
- De kasstroom in die verhouding bevat schuldmutaties, maar geen rente op kas, teruggetelde aandelenbeloning of eenmalige uitgave.
- Een aanname onthoudt haar horizon en padversie. Een eigen prijs voor een ander jaar en een oude goede krediettoets tellen niet mee; een schending blijft gelden.
- Ontbrekende onderbouwing staat in beeld maar blokkeert het label niet. De spec koppelt het voorbehoud alleen aan financiering en krediet.

## Wat open blijft

- Dat een bewerking een oude toets niet bevestigt, zit in het scherm en is daar geproefd. Er is geen automatische test voor.
- "Geen beperkende voorwaarden" is een eigen verklaring van de belegger en geldt ook als bij de andere keuze een schending staat.
- Kiezen paden zowel de vervolgwaarde als de verhouding, dan beweegt in de omslagverhouding alleen de groep met de verhouding mee.
- De uitkomst van een kredietvoorwaarde vult de belegger zelf in; AIMM vergelijkt haar met de grens, maar niet met het pad.
- De kaart zit niet in het cijferpakket of een gesprek, net als die van 14.
- Alleen een andere koersdatum maakt aannames niet verouderd; de datum staat wel bij de uitkomst.
