# 15 · Persoonlijke prijsgrenzen

**Status:** accepted · [roadmap](../../../docs/roadmap.md)

## Resultaat

Welk jaarrendement volgt uit de koers en mijn verwachtingen? Op **Prijs** zie ik
bij de vier scenario’s van [14](../.archive/14-economische-waarde/spec.md) de koers,
mijn koop- en houdgrens en de modelzone naast elkaar. Ik kan van elke grens
terug naar de ontvangsten per aandeel, mijn horizon, gewichten en normen.
Werk in de roadmap ‘Pagina’s per aandeel’ bij zodat stap 15 bij Prijs staat
en Beslissing begint met stap 16.

Bij de Ahold-proef levert €36,52 over vijf jaar 3,76% per jaar op. Voor 10%
rendement mag ik in die proef €28,08 betalen. Voor 5% is dat €34,60. Bij een
10% lagere verkoopprijs resteert 1,93% per jaar. Dat verschil maakt zichtbaar
hoeveel van mijn uitkomst afhangt van wat een volgende koper wil betalen.
Het zijn uitkomsten van aannames. De proef laat onzekerheden open en geeft
geen handelingsadvies.

## Wat ik kan beoordelen

- Ik begin bij een nieuwe of bewaarde waardering, ook van vóór deze stap.
  Ik zie de vier paden zonder cijfers opnieuw in te voeren. Ik kies een horizon
  in hele jaren binnen de expliciete prognose, standaard vijf als dat past.
  De economische waarde vandaag en het prijsoordeel van 14 blijven herkenbaar
  apart en veranderen niet als ik mijn persoonlijke keuzes wijzig.
- Ik geef elk scenario een gewicht en onderbouw de kansen en hun onderlinge
  verhouding. Ik zie wat elk pad bijdraagt. Geen verzonnen kansen. Ik zie per
  jaar wat één blijvend aandeel ontvangt, inclusief de verkoop na de laatste
  uitkering. De uitkeringen uit 14 tonen de capaciteit. Ik kan onderbouwen waarom
  ik die als ontvangst gebruik en wat afwijkend dividendbeleid betekent voor
  ontvangsten en verkoop. Een losse dividendreeks vervangt het pad van 14 niet.
- Ik vergelijk de economische vervolgwaarde op mijn horizon met mijn onderbouwde
  verkoopaanname per scenario. Een verkoop tegen vervolgwaarde vraagt een bewuste
  keuze. Ik kan een afwijkende prijs toetsen, ook een lagere realisatie over
  alle vier paden. Ik zie de voor mijn koopnorm en voor quitte spelen vereiste
  gewogen verkoopprijs bij dezelfde uitkeringen. Geef bij afhankelijkheid van
  herwaardering een controleerbare vergelijking met behoud van de huidige
  waarderingsverhouding waar de gegevens dat toelaten, anders de beperking.
  Toon de referentieperiode en gebruik voor de referentie en de verkoop dezelfde
  kasstroomdefinitie volgens A.9.
- Ik zie de geldende koopnorm (standaard 10% per jaar) en houdnorm (5%).
  Ik kan deze normen aanpassen en de houdnorm expliciet uitzetten. Bij een
  afwijking zie ik mijn motivering en de vergelijking met de standaard.
  Toon de modelzone in woorden, de afstand van elke grens tot de koers en de
  grondslag, ook op een telefoon. Het gaat om nominale bedragen in de rekenvaluta
  vóór persoonlijke belastingen en kosten. Noem bij een andere beursvaluta ook
  de gebruikte wisselkoers en datum. Een omgerekende grens vandaag is geen
  voorspelling van het rendement in die andere valuta.
- Ik kan dit samen met de waardering bewaren en heropenen. Ik zie welke koers,
  periode, padversie en aannames golden. Wijzigingen rekenen door zonder het
  eerdere besluit of een ander aandeel stil te wijzigen. Een eigen verkoopprijs
  voor jaar vijf wordt niet vanzelf een prijs voor jaar drie. Bij wijziging
  van grondslag of horizon zie ik welke aannames opnieuw onderbouwing vragen.

## Rekenafspraken en grenzen

Volg het [rekenkader](../../../docs/theorie/ondernemingen/rekenkader.md) A.6 en
A.8–A.10 en het [kwaliteitskader](../../../docs/theorie/kwaliteitskader.md).
Gebruik de ongeronde paden van 14, met hun financieringsbeperkingen. Geen nieuwe
bron of wijziging van historische bedragen. Volg de [architectuur](../../../CLAUDE.md#architectuur)
en het [ontwerp](../../../docs/ontwerp/design.md). Werk het ontwerp bij.

- Bij horizon H vóór het laatste modeljaar N is de vervolgwaarde op H de som
  van de latere uitkeringen en de resterende eindwaarde, teruggerekend naar H
  met de economische eigenvermogenskosten. Bij H=N resteert alleen de eindwaarde
  per aandeel na uitkering, inclusief de correctie voor een aan te vullen buffer.
  Geen dubbele telling van uitkeringen, inkoop, verkoop of cash.
- Normaliseer vier expliciete niet-negatieve gewichten met positieve som. Neem
  per tijdstip het gewogen bedrag, tel op H de gewogen verkoop erbij. Bereken
  de jaarlijkse interne rentevoet (IRR) die de contante waarde van die reeks
  gelijkmaakt aan de positieve toetskoers. Geen gemiddelde van vier rendementen.
  Verwerk ook negatieve rendementen. Meld het als geen bruikbare rentevoet bestaat.
- De grens bij norm r is de som van diezelfde ontvangsten, elk gedeeld door
  (1 + r) tot de macht van het jaar. Afstand = grens / koers − 1. Alleen de
  toetskoers wijzigen laat de ontvangsten, verkoopaanname en grenzen gelijk.
  Gebruik ongeronde bedragen voor alle beslissingen, ook op een grens.
- De houdnorm ligt tussen nul en de koopnorm, inclusief beide. Bij een bruikbare
  IRR geldt **KOPEN** vanaf de koopnorm, **HOUDEN** vanaf de houdnorm tot de
  koopnorm, anders **VERKOPEN**. Bij uitgeschakelde houdnorm zijn houdgrens
  en modelzone niet van toepassing. De kooptoets blijft bestaan. De zone is
  een modeluitkomst. De persoonlijke beslissing komt bij 17.
- Een ongedekt financierings- of buffertekort of aangetoonde convenantschending
  op de gekozen route blokkeert beide actieve grenzen, kooptoets en zone met
  dezelfde reden, ook als een technische IRR bestaat. Laat geen gewogen pad weg.
  Behoud wat zelfstandig vaststaat.
- Ik kan de toets van relevante kredietvoorwaarden per pad met onderbouwing
  volgens A.6 vastleggen, ook bij een schending. Zonder onderbouwing blijven
  ze onbekend. Zolang op een positief gewogen pad een jaar- of tussentijdse
  toets van 14 ontbreekt of relevante kredietvoorwaarden onbekend zijn, toon
  wat openstaat en reken voor zover mogelijk voorwaardelijk door. Dit voorbehoud
  vervalt als alle toetsen voor de gebruikte ontvangsten en verkoop voldoen.
  Een blokkade gaat voor. Bij een voorwaardelijke of onbekende IRR geen
  handelingslabel. Maak de beperkingen van rekenproeven expliciet.
- In deze stap geen positiegrootte, uitvoering van een transactie of nieuw
  deskundigenoordeel. De bedrijfsmodellen buiten 14 blijven buiten deze route.

## Bronproef

Op 26 december 2026 via Opslag met AD.AS en de [vaste proefinvoer van 14](../.archive/14-economische-waarde/spec.md#bronproef)
op `8cb9586`. Omzet 92.352 en kas 3.605 miljoen EUR uit 2025 als startschattingen.
Proefkoers €36,52 op 24 december 2026, 873 miljoen aandelen. Kosten eigen vermogen
8,33784%. Onderstaande gewichten zijn uitsluitend fictieve proefinvoer uit voorbeeld 4
van A.12. Veronderstel voor deze proef jaarlijkse uitkering van alle beschikbare
ruimte boven de buffer en verkoop tegen de economische vervolgwaarde.

| Pad | Gewicht | Waarde nu | Verkoop jaar 5 | Grens bij 10% per pad |
|---|---:|---:|---:|---:|
| Negatief | 15 | €19,87 | €21,680752 | €18,576242 |
| Bescheiden tegenvaller | 25 | €26,91 | €29,924727 | €25,152060 |
| Basis | 45 | €31,87 | €35,425680 | €29,782359 |
| Positief | 15 | €40,05 | €47,745140 | €37,354389 |

Gewogen jaarlijkse uitkeringen zijn €1,7816894, €1,8266078, €1,8726687, €1,9199066
en €1,9683570. In jaar vijf komt daar €33,8366216 bij. De vereiste verkoop voor
10% bedraagt €47,429855 en voor 0% €27,150771. De koopgrens is €28,0796712,
de houdgrens €34,6049652 en de IRR 3,7584442%. De jaarstanden sluiten, de
tussentijdse ruimte en kredietvoorwaarden zijn onbekend. Toon de uitkomst als
voorwaardelijk. Bij 90% van elke verkoopwaarde worden de grenzen €25,98 en
€31,95 en de IRR 1,93%.

Bij behoud van de waarderingsverhouding uit A.9 is de referentie de kasstroom
voor aandeelhouders in prognosejaar 1 van het basispad. Cashrente en overtollige
kas zijn nul en de beloning zit volledig in de marge. De verhouding op de
peilkoers is €36,52 × 873 / 1.707,87648 ≈ 18,67. Toegepast op dezelfde kasstroom
in jaar 5 per pad geeft dit gewogen €36,74 verkoop, grenzen van €29,89 en
€36,88 en 5,23% IRR. Daarmee komt het rendement boven de houdnorm, nog steeds
onder hetzelfde financieringsvoorbehoud.

Bij verkoop na drie jaar tegen de dan geldende vervolgwaarde is de gewogen verkoop
€32,277994. De grenzen worden €28,79 en €32,85, de IRR 1,18%. De economische
waarden in de eerste kolom blijven gelijk.

De bouwer toont in het bouwverslag de onafhankelijke rekencontrole uit A.12
voorbeeld 4 met uitvoerbare financiering.
Gewogen ontvangsten €1,45, €1,45, €68,60 inclusief verkoop. Bij €58 geeft dit
€54,06 koopgrens, €61,96 houdgrens, 7,39% per jaar en **HOUDEN**.

## Acceptatietest eigenaar

1. Open op Prijs de Ahold-proef van 14, vul bovenstaande keuzes in en controleer
   de vijf ontvangsten, grenzen, IRR en beperking. Volg de bedragen tot de
   uitkering per scenario. Bekijk het ook op een telefoon en controleer de
   plaats van stap 15 in de roadmap.
2. Controleer bij behoud van de waarderingsverhouding de referentie en 5,23%
   zonder handelingslabel. Wijzig alleen de toetskoers. De verhouding, verkoop
   en grenzen blijven gelijk. Vergelijk ook de verkoop op 90% en de horizon
   van drie jaar tegen vervolgwaarde. Zet de houdnorm uit.
3. Gebruik een fictieve variant van de vijfjaarsproef met de standaardnormen
   en verkoop tegen vervolgwaarde. Vul in alle paden voor elk jaar nul
   tussentijdse kasbehoefte in. Zonder krediettoets blijft de IRR voorwaardelijk.
   Leg voor de proef vast dat de veronderstelde lening geen beperkende convenanten
   kent. Gebruik ook de ongeronde grenzen zelf als toetskoers. Verwacht
   **KOPEN** bij €28 en op de koopgrens, **HOUDEN** bij €30 en op de houdgrens
   en **VERKOPEN** bij €36,52. Controleer de blokkade bij een fictieve
   schuldlimiet van 15.000 miljoen tegenover 16.000 miljoen eind jaar 1.
   Probeer de volgende gevallen afzonderlijk vanuit de financierbare variant.
   Een ontbrekend positief gewogen pad of een som van nul geeft
   geen bruikbare gewogen uitkomst. Herhaal de eenmalige uitgave van 2.000 en
   5.500 miljoen in het basispad van 14. Beide blokkeren de actieve grenzen.
4. Bewaar en heropen. Controleer de oorspronkelijke aannames, koers en normen
   na een wijziging. Open een oude berekening van 14 zonder persoonlijke invoer.
   Geen verzonnen gewichten. Controleer Shell Amsterdam zonder passende wisselkoers
   en ING zonder deze kaart.
