# Verdienkracht verbergt bewaarde cijfers als bijwerken mislukt

**Status** · Concept · [Roadmap](../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
Veiligheidsproef van 30 december 2026 op `3df12a4` (AI-run 31768).

## Symptoom

Ik open Ahold Delhaize in **Verdienkracht**. Na een opslagfout blijft er staan
“Geen verbinding. We proberen het opnieuw.” De kaart Herinvestering ontbreekt.
Ik kan daardoor niet meer beoordelen hoeveel Ahold in 2025 boven de geschatte vervangingsbehoefte investeerde.

Vóór de fout en na herstel zag ik over 2021–2025 gemiddeld ≈ 338 miljoen EUR per jaar meer.
Voor 2025 zag ik 2.564 miljoen EUR gerapporteerde investeringen, ≈ 2.186 miljoen EUR vervangingsbehoefte
en ≈ 378 miljoen EUR verschil. De laatste twee bedragen zijn schattingen.
De [eerdere bronproef](../../features/.archive/een-vorm-voor-een-cijfer/report.md#L55) bevestigt die bedragen en status.

### Bewijs en reproductie

De fout is nagebootst in een eigen testomgeving met echte leveringen uit de alleen-lezen broncache.
Of dit live is gebeurd, is onbekend. De proef bootst de [opslagfout uit AIMM #79](../../features/.archive/06a-kas-na-leases/implementation/report.md#L68) na.

1. [Zet Ahold en Nike klaar](../../../README.md#ondernemingen-klaarzetten) uit `loop-65` met
   `sh scripts/klaarzetten.sh AD.AS NKE.US`. Ahold is levering 2 op de lijst (13 bestanden), Nike 16 (54 bestanden).
   Open beide aandelen over vijf jaar en bewaar de uitgangsstand.
2. Laat AIMM de bewaarde levering opnieuw verwerken door in het proefproces `PUBLICATIEKEUZE` van 164
   naar 165 te zetten en na het eerste herstel terug naar 164. Verander alleen in het
   proefproces bij Ahold 2025 het teken van bronfeit `f-329` onder `kas.herkomst.overige_ontvangsten.feiten`
   van het gehele getal `1` in `Decimal(1)`. Doe dit vlak vóór het bewaren, bij de overgang naar 165
   alleen in de jaarcijfers en bij de terugkeer naar 164 alleen in de analyse-uitkomst.
3. Houd de fout actief bij het openen in een nieuw browservenster. Open ook Nike. Neem de fout weg en open
   Ahold opnieuw. De proef hergebruikte bij herhaalde pogingen de normalisatie van dezelfde invoer en versie.

| Plaats van de fout | Wat in PostgreSQL bleef staan bij Ahold |
|---|---|
| [Jaarcijfers](../../../backend/aimm/opslag.py#L1470) | De vorige reeks en analyse, beide met publicatiekeuze 164. Na herstel gingen beide naar 165. |
| [Analyse](../../../backend/aimm/opslag.py#L1483) | Bij terugkeer naar 164 was de reeks al opgeslagen met 164. De analyse hoorde nog bij 165. |

In beide gevallen gaf openen (`POST` op `/api/v1/aandelen/1/verdienkracht?code=AD.AS` in deze proef)
drie keer achtereen HTTP 500. De server meldde `TypeError: Object of type Decimal is not JSON serializable`.
Alleen lezen (`GET`) gaf HTTP 200, de vorige analyse met het geschatte verschil van 378 miljoen EUR
en de status `gereed` zonder waarschuwing. Nike bleef bruikbaar. Na herstel kwamen de bedragen, schattingsmerken
en bronverwijzingen terug. Er is geen gegevensverlies of verkeerd getoond bedrag aangetoond.

## Oorzaak

De applicatie maakt het tonen van een bewaarde analyse afhankelijk van het slagen van de volgende verwerking.
[Bij openen](../../../backend/aimm/app.py#L482) voert ze eerst `werk_bij` uit. Een opslagfout breekt het
verzoek af voordat de applicatie de bewaarde uitkomst leest. [Rapportage](../../../frontend/app/verdienkracht/jaarcijfers.ts#L53)
behandelt de serverfout als een weggevallen verbinding en [blijft het openen herhalen](../../../frontend/app/verdienkracht/jaarcijfers.ts#L86).

De [leesroute](../../../backend/aimm/app.py#L437) kan de eerdere analyse nog leveren, maar meldt de mislukte
herverwerking niet. Bovendien bewaart [`werk_bij`](../../../backend/aimm/app.py#L305) de reeks vóór de analyse.
Een geslaagde lezing bewijst dus niet dat beide bij elkaar horen. In de proef bleven de bedragen gelijk,
waardoor het verschil in versie alleen in de opgeslagen gegevens te zien was.

[Vergelijking](../../../frontend/app/vergelijking.tsx#L62) leest alleen.
[Prijs](../../../backend/aimm/app.py#L641) werkt via dezelfde verwerking de jaarcijfers bij.
De [koppeling op ophaaltijd](../../../backend/aimm/analyse/prijs.py#L49) onderscheidt de twee versies
van dezelfde levering niet. Dit volgt uit de code. De proef hierboven toont het effect op deze schermen niet aan.

## Gewenst gedrag

- Mislukt het bewaren van jaarcijfers of analyse bij het bijwerken, dan toont Verdienkracht bij openen de
  laatste betrouwbare analyse met haar eigen bedragen, eenheden, schattingsmerken en herkomst.
  Waar die analyse als actuele stand verschijnt, ook bij alleen lezen, ziet de belegger dat bijwerken
  mislukte, tot welk boekjaar de cijfers lopen en wanneer ze zijn opgehaald.
- De applicatie bepaalt welke bewaarde uitkomst nog bruikbaar is en volgt daarbij het
  [oordeel van Analyse over leesbaarheid](../../../backend/aimm/analyse/__init__.py#L51).
  Cijfers en bewijs blijven per versie bij elkaar. Ook op Prijs moet een uitkomst die op jaarcijfers
  rust dezelfde versie daarvan gebruiken als de getoonde analyse van Verdienkracht.
  Ontbreekt een leesbare uitkomst of staat de samenhang niet vast, dan blijven alleen de afhankelijke
  bedragen open met de reden. Rapportage meldt de mislukte verwerking zonder verbindingsmelding of
  eindeloze nieuwe pogingen.
- Andere aandelen blijven bruikbaar. Zodra bijwerken bij opnieuw openen slaagt, verdwijnt de waarschuwing
  voor deze fout. Bestaande voorbehouden bij de cijfers blijven gelden.
- De financiële berekeningen, de zelfstandige opslag per stap en de vaste controles van de lus blijven buiten dit herstel.

## Acceptatie

1. Voer de proef hierboven uit. Open Ahold tijdens **elk van beide fouten** in een nieuw venster.
   De kaart toont de drie bedragen van 2025 met de juiste schattingsmerken. De melding noemt de mislukte
   verwerking, boekjaar 2025 en de oorspronkelijke ophaaldatum van 20 december 2026. Het scherm komt tot rust.
2. Controleer bij de analysefout dat de eerdere analyse herkenbaar blijft als de reeks al is bijgewerkt.
   Vergelijk versie en herkomst met de direct vóór die fout bewaarde analyse (publicatiekeuze 165).
   Lees Ahold en Nike in Vergelijking zonder herverwerking. De waarschuwing blijft bij Ahold zichtbaar.
   Open ook Prijs bij Ahold. Er is geen verbindingsmelding. Controleer dat uitkomsten op basis van
   jaarcijfers bij publicatiekeuze 165 horen of met reden open blijven. De ophaaltijd alleen bewijst dit niet.
   Open bij beide fouten ook Nike. De cijfers over 2022–2026 blijven gelijk en Nike krijgt geen waarschuwing over Ahold.
3. Neem na elke fout de verstoring weg. Open Ahold opnieuw zonder nieuwe bronopvraag. De waarschuwing verdwijnt,
   de analyse hoort bij de bijgewerkte reeks en bedragen, schattingsmerken en bronverwijzingen kloppen weer.
4. Laat het bewaren bij de eerste verwerking van dezelfde Ahold-levering in een lege proefomgeving mislukken.
   De belegger ziet waarom de bedragen open blijven. Er verschijnt geen bedrag uit een andere levering
   of onderneming. Neem de fout weg en open opnieuw. De cijfers verschijnen zonder nieuwe bronopvraag
   en de waarschuwing verdwijnt.
5. Controleer eenmalig dat bij een opslagfout ook een bewaarde analyse van vóór de leesbaarheidsgrens
   van Analyse geen bedragen oplevert en dat de belegger ziet waarom.
