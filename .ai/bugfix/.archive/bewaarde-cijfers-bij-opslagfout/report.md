# Verdienkracht verbergt bewaarde cijfers als bijwerken mislukt

**Status** · Concept · [Roadmap](../../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
Veiligheidsproef van 30 december 2026 op `3df12a4` (AI-run 31768).

## Symptoom

Ik open Ahold Delhaize in **Verdienkracht**. Na een opslagfout blijft er staan
“Geen verbinding. We proberen het opnieuw.” De kaart Herinvestering ontbreekt.
Ik kan daardoor niet meer beoordelen hoeveel Ahold in 2025 boven de geschatte vervangingsbehoefte investeerde.

Vóór de fout en na herstel zag ik over 2021–2025 gemiddeld ≈ 338 miljoen EUR per jaar meer.
Voor 2025 zag ik 2.564 miljoen EUR gerapporteerde investeringen, ≈ 2.186 miljoen EUR vervangingsbehoefte
en ≈ 378 miljoen EUR verschil. De laatste twee bedragen zijn schattingen.
De [eerdere bronproef](../../../features/.archive/een-vorm-voor-een-cijfer/report.md#L55) bevestigt die bedragen en status.

### Bewijs en reproductie

De fout is nagebootst in een eigen testomgeving met echte leveringen uit de alleen-lezen broncache.
Of dit live is gebeurd, is onbekend. De proef bootst de [opslagfout uit AIMM #79](../../../features/.archive/06a-kas-na-leases/implementation/report.md#L68) na.

1. [Zet Ahold en Nike klaar](../../../../README.md#ondernemingen-klaarzetten) uit `loop-65` met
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
| [Jaarcijfers](../../../../backend/aimm/opslag.py#L1470) | De vorige reeks en analyse, beide met publicatiekeuze 164. Na herstel gingen beide naar 165. |
| [Analyse](../../../../backend/aimm/opslag.py#L1483) | Bij terugkeer naar 164 was de reeks al opgeslagen met 164. De analyse hoorde nog bij 165. |

In beide gevallen gaf openen (`POST` op `/api/v1/aandelen/1/verdienkracht?code=AD.AS` in deze proef)
drie keer achtereen HTTP 500. De server meldde `TypeError: Object of type Decimal is not JSON serializable`.
Alleen lezen (`GET`) gaf HTTP 200, de vorige analyse met het geschatte verschil van 378 miljoen EUR
en de status `gereed` zonder waarschuwing. Nike bleef bruikbaar. Na herstel kwamen de bedragen, schattingsmerken
en bronverwijzingen terug. Er is geen gegevensverlies of verkeerd getoond bedrag aangetoond.

## Oorzaak

De applicatie maakt het tonen van een bewaarde analyse afhankelijk van het slagen van de volgende verwerking.
[Bij openen](../../../../backend/aimm/app.py#L482) voert ze eerst `werk_bij` uit. Een opslagfout breekt het
verzoek af voordat de applicatie de bewaarde uitkomst leest. [Rapportage](../../../../frontend/app/verdienkracht/jaarcijfers.ts#L53)
behandelt de serverfout als een weggevallen verbinding en [blijft het openen herhalen](../../../../frontend/app/verdienkracht/jaarcijfers.ts#L86).

De [leesroute](../../../../backend/aimm/app.py#L437) kan de eerdere analyse nog leveren, maar meldt de mislukte
herverwerking niet. Bovendien bewaart [`werk_bij`](../../../../backend/aimm/app.py#L305) de reeks vóór de analyse.
Een geslaagde lezing bewijst dus niet dat beide bij elkaar horen. In de proef bleven de bedragen gelijk,
waardoor het verschil in versie alleen in de opgeslagen gegevens te zien was.

[Vergelijking](../../../../frontend/app/vergelijking.tsx#L62) leest alleen.
[Prijs](../../../../backend/aimm/app.py#L641) werkt via dezelfde verwerking de jaarcijfers bij.
De [koppeling op ophaaltijd](../../../../backend/aimm/analyse/prijs.py#L49) onderscheidt de twee versies
van dezelfde levering niet. Dit volgt uit de code. De proef hierboven toont het effect op deze schermen niet aan.

## Gewenst gedrag

- Mislukt het bewaren van jaarcijfers of analyse bij het bijwerken, dan toont Verdienkracht bij openen de
  laatste betrouwbare analyse met haar eigen bedragen, eenheden, schattingsmerken en herkomst.
  Waar die analyse als actuele stand verschijnt, ook bij alleen lezen, ziet de belegger dat bijwerken
  mislukte, tot welk boekjaar de cijfers lopen en wanneer ze zijn opgehaald.
- De applicatie bepaalt welke bewaarde uitkomst nog bruikbaar is en volgt daarbij het
  [oordeel van Analyse over leesbaarheid](../../../../backend/aimm/analyse/__init__.py#L51).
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

## Reparatie

**Oorzaak.** Drie keuzes samen maakten de fout mogelijk:

1. Tonen hing af van het slagen van de volgende verwerking, en niets legde een mislukking vast.
2. Prijs herkende jaarcijfers alleen aan hun ophaaltijd. Twee verwerkingen van dezelfde levering leken daardoor gelijk.
3. Het scherm brak openen na 10 seconden af en noemde dat een verbindingsfout. Ahold opnieuw verwerken duurde in de proef
   35 tot ruim 100 seconden. Alleen de HTTP 500 herstellen liet “Geen verbinding” bij een jaarcijferfout dus terugkomen.

**Herstel, per eigenaar.**

- **Applicatie.** Mislukt een stap van `werk_bij`, dan vervalt alleen die stap en legt Opslag dat onder dezelfde vergrendeling vast.
  De volgende geslaagde doorloop wist het. `_bewaarde_analyse` is de enige leesplek voor schermen en volgt `analyse.leesbaar`.
  `_prijsbasis` geeft Prijs alleen jaarcijfers van dezelfde verwerking als de getoonde analyse.
- **Opslag.** Een nieuwe kolom `ondernemingen.bijwerken_mislukt`, die bij de start vanzelf wordt toegevoegd.
- **Analyse.** Het kenmerk van jaarcijfers bestaat uit ophaaltijd en publicatiekeuze, ook in de grondslag van een nieuwe berekening.
- **Normalisatie.** Een levering waarvan de keuze door de opslagfout nog openstaat, heet niet langer afgekeurd.
- **Rapportage.** Het scherm toont eerst wat is opgeslagen en wacht daarna tot vijf minuten op het bijwerken, net als de server.
  Zonder cijfers heet de melding “Jaarcijfers laden mislukt”, want ophalen hoeft niet de oorzaak te zijn.

**Bewijs.** Beide fouten zijn nagebootst zoals onder Symptoom, met de echte leveringen van Ahold en Nike uit `loop-65`
en echte koersen. De haak zat alleen in de testcontainer. Na de eerste keer hergebruikte zij de normalisatie.

| Proef | Uitkomst bij Ahold |
|---|---|
| Jaarcijferfout (164 → 165), browser | ≈ 338, 2.564, ≈ 2.186 en ≈ 378 miljoen EUR blijven staan. De melding noemt de mislukte verwerking, 2025 en 20 december 2026. Reeks, analyse en prijs op 164. |
| Dezelfde verwerking zonder hergebruik, browser | Na 3, 14 en 30 seconden staan de cijfers er, zonder verbindingsmelding. |
| Analysefout (165 → 164), browser | Reeks 164; analyse en prijs 165. Dezelfde bedragen en melding, koers / winst 14,5. |
| Analysefout met een nieuwer koersbestand (ophaaltijd verschoven), browser | De koers van 36,24 EUR staat er. Wat op jaarcijfers rust, is open met de reden, ook in Vergelijking. |
| Fout weg, opnieuw geopend, API | Waarschuwing weg en reeks en analyse gelijk. De hele analyse is op de publicatiekeuze na identiek aan de uitgangsstand. |
| Eerste verwerking in een lege omgeving, browser | Geen bedragen, wel de reden. Log: “hergebruikt, opgevraagd: geen”. Na herstel dezelfde analyse. |
| Analyse van vóór de leesbaarheidsgrens, browser | Geen bedragen, wel de reden, ook bij alleen lezen. |
| Keuze wisselt naar een andere levering, analyse mislukt, API | De analyse van de vorige levering blijft gelden, met waarschuwing. |

Bij beide fouten kwam het scherm tot rust: na het openen volgden geen nieuwe verzoeken. Nike hield 2022–2026 en kreeg geen waarschuwing.

**Nagelopen routes.** In de browser: Verdienkracht, Prijs, Vergelijking, Beslissing (analysefout) en Mijn aandelen, en het openen van een
nieuw aandeel met een levering uit de cache. Alleen in de code: bijwerken na de start, het wisselen van notering, de economische waarde, het
cijferpakket, de dialoog en Opnieuw ophalen met een verwerkingsfout. Past verslagtekst niet bij de analyse, dan gaat zij niet mee in een gesprek.
Andere ondernemingen dan Ahold kregen de fout niet; de regel kent geen uitzondering per onderneming of model.

**Controles.** Alle 501 backendtests, de typecontrole en de architectuurcontrole slagen op de eindversie. Eén nieuwe test bewaakt dat een
opslagfout de vorige analyse met waarschuwing laat staan en Prijs geen verwerkingen mengt.

**Keuzes en grenzen.**

- Alleen openen, ophalen of een herstart probeert het bijwerken opnieuw. Prijs en de koersen in Mijn aandelen doen dat na een mislukking
  niet, want elke poging kan minuten kosten.
- Duurt verwerken lang, dan ziet de belegger tot de uitslag “Cijfers controleren…” bij de bewaarde cijfers. De waarschuwing staat er
  dan al als een eerdere poging mislukte.
- Bij een analysefout bestaan de oude jaarcijfers niet meer. De prijs die erop rust, blijft daarom staan tot er een nieuwer koersbestand is.
- Open: kan de database helemaal niet schrijven of is zij onbereikbaar, dan mislukt ook het lezen, omdat dat het aandeel vergrendelt.
  Mislukt het bewaren van Prijs zelf, dan meldt dat tabblad nog “Geen verbinding met AIMM.” Beide vallen buiten deze opdracht.
- Een berekening die vóór dit herstel is bewaard, kent haar publicatiekeuze niet. Alleen als de grondslag van nu niet te laden is, kan er
  staan dat zij op eerdere jaarcijfers rust. Haar bedragen veranderen niet.

### Herstel van R1-F1 en R1-F2

**Oorzaak.** Beide keer gold een plaatsvervangend teken als bewijs. Een doorloop zonder fout gold als “alles verwerkt”, ook als een leesfout
het mislukte werk oversloeg. Een lopende opvraag gold als “niets mis”. En een prijs zonder jaarcijfers gold als een prijs met verkeerde
jaarcijfers, waardoor ook de koers verdween die er niet van afhangt.

**Herstel, per eigenaar.**

- **Applicatie.** Een doorloop wist de mislukking alleen als geen leesfout de getoonde jaarcijfers of Prijs raakt. Daarvoor gebruikt zij de
  bestaande regels van Normalisatie. Tijdens een opvraag blijft de verwerkingsmelding staan, ook in het antwoord op Opnieuw ophalen.
- **Analyse.** Een prijs die geen jaarcijfers gebruikt, past naast elke analyse. Een prijs op andere jaarcijfers past nog steeds niet.
  Zonder jaarcijfers onder de prijs volgt geen economische waarde. De reden luidt nu “Er zijn geen bruikbare jaarcijfers met …”,
  want “nog geen” klopte hier niet.
- **Rapportage.** De klik op Opnieuw ophalen en de statuscontrole wissen de melding niet meer. Mijn aandelen toont haar ook tijdens het ophalen.
  De aparte tekst in Vergelijking uit het eerste herstel is vervallen: de reden komt nu uit Analyse.

**Bewijs.** Dezelfde nabootsing met de levering van Ahold. De publicatiekeuze liep daarbij op van 165 tot en met 169. De leesfout en de
ophaalactie zijn nagebootst; die laatste wachtte tien seconden en leverde dezelfde levering, zonder echte bronvraag.

| Proef | Uitkomst bij Ahold |
|---|---|
| Jaarcijferfout, daarna openen met een onleesbare bron, daarna alleen de leesbaarheid hersteld, API | Lezen geeft nog steeds `mislukt` met de waarschuwing bij de oude analyse. |
| Opnieuw ophalen na een jaarcijferfout, browser | De waarschuwing staat er vóór en tijdens het ophalen, naast “Nieuwe cijfers ophalen…”, ook in Mijn aandelen. |
| Hetzelfde, het verwerken slaagt, browser | De waarschuwing verdwijnt pas na afloop, samen met de nieuwe verwerking. |
| Analysefout met een nieuwer koersbestand, browser | Prijs toont de koersgrafiek met +4,4% over een jaar en +8,0% met dividend. Koers / winst en de rest die jaarcijfers vraagt, zijn open met de reden. |
| Dezelfde toestand, andere routes | Het cijferpakket bevat het koersverloop. Een gesprek legt de cijfers van het scherm vast (200). De economische waarde meldt dat een prijs met jaarcijfers ontbreekt. |
| Fout weg, opnieuw geopend, API | Analyse en prijs rusten weer op dezelfde verwerking, zonder waarschuwing. |

**Controles.** Alle 501 backendtests en de architectuurcontrole slagen op de eindversie, de typecontrole op de laatste schermcode. De bestaande
test bewaakt nu ook dat een leesfout en een lopende opvraag de waarschuwing niet wissen. De redenteksten bij kas, winstgroei en uitkering
zijn na de browserproef aangepast; die zijn daarna niet opnieuw in de browser bekeken.

**Grenzen.** Blijft een bron die ertoe doet onleesbaar, dan blijft ook de waarschuwing over de eerdere mislukking staan, met de leesfout erbij.
Een bronleesfout zonder eerdere opslagfout zet de waarschuwing niet. Een al bewaarde prijs zonder jaarcijfers houdt de oude redentekst tot hij
opnieuw wordt berekend. In de vergelijking is de prijskolom in deze toestand niet apart nagelezen.

<!-- promptmanager-loop-run-trace run=918 -->
### Runspoor AIMM #323

Dit runspoor vat het opgeslagen bewijs van AIMM #323 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #323
- Keten: `Bugfix`
- Branch: `delivery/run-918-bewaarde-cijfers-bij-opslagfout` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `abe73cee4e18`, spec `ab7f3ce8f74b`

#### Release

- Releasecommit: `baee0afddb9d`
- Mergecommit: `4be21f1bf4db`
- Gedeployde commit: `4be21f1bf4db`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `abe73cee4e18`, spec `ab7f3ce8f74b`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `abe73cee4e18`, spec `ab7f3ce8f74b`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `abe73cee4e18`, spec `ab7f3ce8f74b`
- Eerdere controlerondes: 1

#### Hoofdbranch

- Hoofdbranch `086e7d083133` samengevoegd vóór de review: merge `0ac93e15f833`
- Controles op het samengevoegde resultaat (item #15804): uitkomst green
- Hoofdbranch `240dfa203771` samengevoegd vóór de review: merge `f428b1ae86a6`
- Controles op het samengevoegde resultaat (item #15828): uitkomst green
- Hoofdbranch `a552f663927c` samengevoegd na de acceptatie: merge `baee0afddb9d`
- Controles op het samengevoegde resultaat (item #15873): overgenomen van item #15828, de hoofdbranch bracht alleen Markdown

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `3a3953698b9f`, spec `ab7f3ce8f74b`, bevindingen: 3
  - hoog: Na een opslagfout wist '\_werk\_stap\_bij' de fout ook wanneer een tijdelijke bronleesfout de herverwerking overslaat, waardoor mijn simulatie na herstel van alleen de leesbaarheid bij GET 'gereed' zonder waarschuwing gaf voor de oude analyse, terwijl ook een lopende ophaalactie de waarschuwing al ond…
  - hoog: Bij de beschreven analysefout met een nieuwer koersbestand berekent Analyse zonder jaarcijfers nog het koersverloop en de koersveranderingen, maar Rapportage laat wegens het afwijkende jaarcijferkenmerk de hele koersgrafiek weg en toont alleen de slotkoers, zodat de belegger ook de onafhankelijke k…
  - middel: Na een mislukte eerste verwerking of expliciete verversing sluit 'verzamel' de opvraag af en start het scherm na de statuscontrole opnieuw een POST die dezelfde mislukte verwerking nogmaals uitvoert, waardoor de belegger bij een aanhoudende jaarcijferfout zonder nieuwe handeling nogmaals minuten ka…
  - Tegelijk met de controles (item #15804): controles green in 328 s, review in 98 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `abe73cee4e18`, spec `ab7f3ce8f74b`, bevindingen: 1
  - middel: Bij rechtstreeks openen van Prijs kan de eerste lezing de prijsopvraag al starten terwijl Verdienkracht nog verwerkt, waardoor Prijs de foutstatus vóór de vergrendeling controleert en na een inmiddels mislukte opslag dezelfde minutenlange verwerking opnieuw uitvoert.
  - Tegelijk met de controles (item #15828): controles green in 502 s, review in 123 s

#### Acceptatieproeven

- Versie `f428b1ae86a6`: AKKOORD

#### Eigenaarsbesluiten

- 2026-12-30 04:37:51: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
