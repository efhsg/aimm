# Een later verslag maakt een onzekere winststijging schijnbaar zeker

## Symptoom

Bij Prijs kan de laatste winst 0,1% boven het gemiddelde lijken te liggen terwijl afronding ook een daling toelaat.
Dit is R4-F1 van AIMM #193, versie `71ac17c`. De proef is geconstrueerd.
De acceptatieproef vond dit verschil bij geen van de 32 onderzochte ondernemingen.

## Reproductie

1. Neem drie boekjaren met 100, 100,3 en 100,3 miljoen winst voor gewone aandeelhouders.
   Het eigen verslag over 2023 meldt 100 op hele miljoenen. De afrondingsmarge is 0,5 miljoen.
   De overige winsten staan op duizenden, met een marge van 0,0005 miljoen.
2. Laat de gemelde winst per aandeel over 2023 alleen uit het verslag over 2025 komen.
   Dat vermeldt voor 2023 ook 100 miljoen, nu op duizenden. Houd periode, valuta, activiteiten en status gelijk.
3. Vergelijk welke winstbron en marge Prijs gebruikt. De vergelijking in
   [aandeelhouders.py](../../../../backend/aimm/normalisatie/ondernemingen/aandeelhouders.py)
   behandelt beide bronnen als gelijk. Daardoor kan de marge van het latere verslag blijven staan.
4. Met de latere marge geeft de [analyse](../../../../backend/aimm/analyse/gemiddeldewinst.py) +0,0998%
   zonder voorbehoud over de richting. Met de oorspronkelijke marge geeft zij bij hetzelfde percentage
   `onbeslist`. Beide afzonderlijke stappen zijn op een kopie van deze versie nagegaan.

## Oorzaak en verwacht gedrag

De bronvergelijking houdt geen rekening met de afrondingsmarge van de winst.
Bij 100,5 miljoen in 2023 ligt het gemiddelde boven de laatste winst, bij 99,5 eronder.
De belegger moet kunnen zien dat de richting onzeker blijft.

## Controle op herstel

- Gebruik voor Prijs de marge van de winst uit het eigen verslag, bij ontbreken uit het volgende verslag.
  Herkomst toont de gebruikte bron. De tegel, Bekijk bedragen en het cijferpakket geven hetzelfde voorbehoud.
- Als ook het eigen verslag op duizenden rapporteert, blijft de stijging aantoonbaar.
- Controleer de bestaande uitkomsten van Shell, Sligro en kaart 11. Het winstbedrag zelf verandert in deze proef niet.

## Reparatie

**Oorzaak.** Normalisatie legt voor Prijs een aparte winst vast (`aanvulling`) als het eigen of anders het volgende
verslag iets anders geeft dan het verslag van de winst per aandeel. `_kern` in `aandeelhouders.py` bepaalt wat "anders" is.
De afrondingsmarge hoorde daar niet bij, terwijl Prijs er wel mee rekent.

**Herstel.** `_kern` vergelijkt nu ook de marge van elke bronpost. Geeft een verslag geen nauwkeurigheid op, dan zijn twee
verslagen daarop niet te vergelijken en geldt het eigen of anders het volgende verslag. De analyse en het scherm zijn
ongewijzigd. `PUBLICATIEKEUZE` gaat naar 139, zodat opgeslagen jaarcijfers opnieuw worden genormaliseerd. De README beschrijft de regel.

**Proef.** Winsten van 100, 100,3 en 100,3 miljoen; de winst per aandeel over 2023 komt alleen uit het verslag over 2025.
De winsten doorlopen Normalisatie, de winstkeuze voor Prijs en `verschil`. Het percentage is steeds +0,0998%.

| Opgave over 2023 | Vóór: marge, bron, richting | Na: marge, bron, richting |
|---|---|---|
| Eigen verslag op miljoenen, 2025 op duizenden | 500, 2025, vast | 500.000, 2023, onbeslist |
| Eigen ontbreekt, 2024 op miljoenen, 2025 op duizenden | 500, 2025, vast | 500.000, 2024, onbeslist |
| Eigen verslag en 2025 op duizenden | 500, 2025, vast | 500, 2025, vast |
| Eigen verslag zonder opgave, 2025 op duizenden | 500, 2025, vast | 500.000, 2023, onbeslist |
| Beide zonder opgave | 500, 2025, vast | 500.000, 2023, onbeslist |

Zonder opgave volgt de marge uit de nullen waarop het bedrag eindigt, hooguit een half miljoen. Dat is voorzichtig:
een exact gemeld rond bedrag kan daardoor onzeker heten.

**Routes.**

- Alleen `boekjaren` in `aandeelhouders.py` maakt deze keuze, voor ESEF en SEC. Alleen Prijs leest `aanvulling`.
- De tegel en **Bekijk bedragen** gebruiken voor `onbeslist` dezelfde zin (`verschilzin`). Herkomst toont de bronposten van de
  gekozen winst en noemt het verslag als dat niet over het jaar zelf gaat. Dit is in de code nagegaan, niet opnieuw in het scherm of
  in een gemaakt cijferpakket.
- Kaart 11 houdt in elke proef winst en winst per aandeel uit één verslag.

**Broncache.** Alle 40 leveringen uit `loop-65` en het register zijn met de startversie en het herstel genormaliseerd en
geanalyseerd. Jaarcijfers en Verdienkracht, met kaart 11, zijn gelijk op het versienummer na. Ook de winsten en marges voor Prijs zijn
gelijk, waaronder die van Shell en Sligro (−70 miljoen over 2020, uit het verslag over 2021). Buiten Sligro raakt de vergelijking
alleen TotalEnergies, Air Liquide en LVMH; daar leveren beide routes hetzelfde verslag. De fout zelf komt in de cache dus niet voor en
het herstel is alleen met de geconstrueerde proef aangetoond.

**Controles.** `check.sh`: 391 tests geslaagd en de typecontrole schoon. `architectuur.sh`: geen schendingen.
Eén nieuwe regressietest bewaakt de eerste, tweede en een omgekeerde variant van de derde rij.

<!-- promptmanager-loop-run-trace run=802 -->
### Runspoor AIMM #207

Dit runspoor vat het opgeslagen bewijs van AIMM #207 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #207
- Keten: `Bugfix`
- Branch: `delivery/run-802-afronding-winst-uit-eigen-verslag` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `ae740442db87`, spec `7fbccfc0a866`

#### Release

- Releasecommit: `3b70d3d59931`
- Mergecommit: `ee7fd134f569`
- Gedeployde commit: `ee7fd134f569`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `ae740442db87`, spec `7fbccfc0a866`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `ae740442db87`, spec `7fbccfc0a866`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `ae740442db87`, spec `7fbccfc0a866`
- Eerdere controlerondes: 0

#### Hoofdbranch

- Hoofdbranch `e9cd83cbbe50` samengevoegd vóór de review: merge `defbb6f955d0`
- Controles op het samengevoegde resultaat (item #13784): uitkomst green
- Hoofdbranch `5c1394cb221a` samengevoegd na de acceptatie: merge `3b70d3d59931`
- Controles op het samengevoegde resultaat (item #13794): overgenomen van item #13784, de hoofdbranch bracht alleen Markdown

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `ae740442db87`, spec `7fbccfc0a866`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #13784): controles green in 94 s, review in 56 s

#### Acceptatieproeven

- Versie `defbb6f955d0`: geen gevraagde controles

#### Eigenaarsbesluiten

- 2026-12-26 03:22:58: release geaccepteerd via MCP

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
