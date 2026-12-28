# Verslag Mijn aandelen: zoeken en lijst

## Resultaat

Mijn aandelen heeft in beide weergaven een zoekveld: typen filtert, Enter opent de bovenste treffer. Naast **Per sector** is er **Lijst**:
één regel per aandeel, te sorteren per kolom en te beperken tot een sector of industrie. De wijziging ligt alleen in Rapportage.

## Keuzes

- **Eén plek per beslissing.** [overzicht.ts](../../../../frontend/app/overzicht.ts) kiest welke aandelen er staan, in welke volgorde, en welk aandeel Enter opent.
  [aandelenstand.tsx](../../../../frontend/app/aandelenstand.tsx) levert de velden van één aandeel aan het vlak en aan de rij. De maat waarop de lijst groepeert is die van de voetregel, over alle aandelen: een filter verandert niet wat “andere maat” heet.
- **Telefoonweergave onder 1000 px.** Daar passen de kolommen niet. De lijst gebruikt dan de vlakken van Per sector, met de industrie erbij.
- **Nog niet gelezen.** Bij laden of een leesfout staat een aandeel onder zijn leesstand, zoals “Rendement niet te lezen”, tussen de maten en “Zonder rendement”.
- **Enter en Escape** werken ook als niets de focus heeft. Zo werken zij direct na terugkeer, zonder dat een telefoon haar toetsenbord opent.
- **Zoeken** negeert ook accenten en streepjes, met de regel die de dialoog al gebruikte.
- **Jaren buiten de grens** staan in het omrande vlak, zoals stap 6 van de acceptatietest zegt. In het voorbeeld staan zij eronder.

## Bewijs

Eigen testomgeving, met een kopie van de opgeslagen aandelen, uitkomsten en koersen van de live app (daar alleen gelezen). Alibaba staat daar niet meer in de lijst.
Het is in de kopie nagebootst: koers 85,29 USD, geen jaarcijfers, ophalen mislukt.

| Proef | Uitkomst |
|---|---|
| Lijst op 1280 × 800 | Dertien aandelen op naam, eind op 788 px zonder scrollen; bovenrand op één regel |
| “al” en “ne” | De vier aandelen van de bronproef, “4 van 13”, etiket “Enter” bij Alibaba en bij Netflix |
| Toetsen | Enter opent Alibaba, ook direct na terugkeer; Escape wist. Op ⋮ en op een kolomkop bedient Enter de knop. Escape in een venster laat de term staan |
| “tesla” | Melding met twee knoppen; de tweede opent Aandeel toevoegen met “tesla” ingevuld |
| Sorteren op rendement | Volgorde en groepen van de bronproef; omkeren keert alleen binnen de groepen om |
| Keuzelijst | De twaalf keuzes in volgorde; Energy geeft “2 van 13”; “netflix” in Energy noemt de keuze en biedt Alle sectoren |
| Beslissing | Shell met twee jaar buiten de grens bovenaan, Netflix met alleen “Kopen” daarna; de link opent Beslissing |
| Onthouden | Na herladen staat de lijst er nog in de gekozen volgorde |
| 390 × 844, aanraakscherm | Dertien blokken zonder zijwaartse overloop, geen “/”-hint; zoeken, keuzelijst, sortering en beslissingslink werken |
| Klikvlak van de rij | In Chromium, WebKit en Firefox opent elke cel haar eigen aandeel en blijft ⋮ een knop |
| Openen | Alleen leesverzoeken |

De beslissing bij Shell is gemaakt met de eigen rekenregels op de cijfers tot en met 2023, met een grens die 2024 en 2025 niet halen. In de browser nagebootst: een leesfout bij Netflix,
“niet geladen” voor alles, en de standen open, binnen en “Dit is de laatste bekende stand.”. Geen aandeel verdwijnt en geen reden valt weg.

Er is geen automatische test toegevoegd: elke uitkomst is zichtbaar op het scherm.

## Grenzen

- Een lange naam met het etiket “Enter” kan twee regels nodig hebben, zoals Koninklijke Ahold Delhaize.
- De live lijst telt nu twaalf aandelen. De aantallen in de acceptatietest gelden met Alibaba erbij.
