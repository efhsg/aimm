# Bouwverslag · Verdienkracht — het vergelijkingspunt in beeld

Startcommit `20634c4` (spec SHA-256 `d69e15e5…`). Werkmap `delivery/run-669-verdienkracht-vergelijking-in-beeld`.
Dit verslag beschrijft alleen wat deze bouwstap deed en mat.

## Uitkomst in het kort

Analyse op `loop-65` (20 leveringen, 0 bronverzoeken), weergave bekeken op 1280 en 375 pixels.

| Acceptatiepunt | Uitkomst van de bouw |
|---|---|
| 1 · Shell 5 jaar | Tegels 10,3% · 9,5% · **137,6%** · 23.916. Marge 0,8 en rendement 1,8 procentpunt onder het gemiddelde van 11,1% en 11,3% over 2021–2025, beide met "Piek in 2022" (16,6% en 20,0%). Vijf margestaven vanaf nul, streeplijn op 11,1%, in 2025 "10,3%" en "27.582". Rendementslijn 7,3% → 9,5%, geen index. Waterval: winststreep 18.119 onder de vrije kasstroom 23.916, vak **Onbekend** voor leases en rente. |
| 2 · Shell 10 jaar | Marge 3,5 procentpunt boven 6,9% over 2019–2025, "Verlies in 2020 (−14,1%) en piek in 2022 (16,6%)". Rendement 9,5% tegenover 11,3% over 2021–2025, "2019–2020 ontbreken · Piek in 2022 (20,0%)". Kasdekking 176,5%, "met het groepsverlies van 2020". Vrije kasstroom −11.170 ten opzichte van 2024. Staaf 2020 loopt naar −14,1%. Rendementslijn begint in 2021 met grijs vlak en reden voor 2019–2020. Verdeling: "Niet vast te stellen" met de reden. Winststreep 2020 onder de nullijn met −21.534. |
| 3 · Ahold Delhaize 5 jaar | Kostensplitsing per jaar, 2025 **73,5 · 22,7**. Marge 3,8%: "Gelijk aan het gemiddelde van 3,8%". |
| 4 · Bank en verzekeraar | Zelfde codepad als vóór deze stap. In de vergelijking verschilt bij ING, ABN, Nordea, Santander, BofA, NN, Sampo, Tryg, Travelers en Progressive alleen `analyseversie` (15 → 16). |
| 5 · Bedragen | `jaarcijfers` gelijk bij alle 20 ondernemingen. In de analyse komen alleen velden bij of vervallen de index en de vorig-jaarvergelijking van marge en rendement; geen bestaand bedrag wijzigt. |

`pytest` (61 geslaagd, 2 overgeslagen zonder database), frontend-typecontrole en `sh scripts/architectuur.sh` (geen schendingen) zijn groen.

## Wat de analyse nu levert (`backend/aimm/analyse/kerncijfers.py`)

- **Marge en rendement tegenover hun gemiddelde.** Eén functie voor beide: het gemiddelde van alle bekende jaarwaarden van de periode, inclusief het nieuwste jaar, met de meegetelde jaren, het verschil, `plaats` (onder, gelijk, boven), de ontbrekende jaren en de beperkt vergelijkbare overgangen. Een verschil kleiner dan 0,1 procentpunt geldt als gelijk. Bij de kasdekking geldt alleen precies 100% als "op 100%" (R1-F3): 999,2 tegenover 1.000 geeft "onder". Met minder dan twee bekende jaren is er geen gemiddelde en volgt een reden.
- **Jaren die het gemiddelde sterk beïnvloeden.** Eén vaste regel voor beide kengetallen en alle bedrijven: een jaar valt op als het minstens drie keer zo ver van het gemiddelde ligt als de mediaan van alle afwijkingen. Daarna toetst de analyse de overige jaren opnieuw zonder dat jaar, zodat een tweede uitschieter niet achter de eerste verdwijnt (Shell 10 jaar: 2020, daarna 2022). Een jaar dat dichter bij het getoonde gemiddelde ligt dan de helft van de jaren, valt niet op. Onder vier jaren valt niets op. Soort: verlies (negatief), piek (boven het gemiddelde) of laag.
- **Kasdekking.** Vrije kasstroom / groepswinst over de jaren die winstkwaliteit al vergelijkbaar acht, met de verliesjaren en de verdeling van de operationele kasstroom (vrije kasstroom, investeringen, groepswinst per 100). Kasstroom levert daarvoor ook de totalen van operationele kasstroom en investeringen.
- **Omzetgroei** per jaar en over de periode, met reden bij ontbrekende omzet, andere valuta of niet-positieve omzet.
- **Vervallen.** De index op een basisjaar, de vorig-jaarvergelijking van de marge en de eerste-jaarvergelijking van het rendement. De ontleding van de verandering blijft.
- De vraag van de margekaart luidt "Hoeveel blijft over van elke 100 {valuta} omzet?".

De regel voor invloedrijke jaren is getoetst op alle tien ondernemingen in `loop-65`. Behalve Shell vallen alleen deze jaren op: Heineken 2021 (piek, 5 en 10 jaar) en 2020 (laag), TotalEnergies en Airbus 2020 (verlies), ASML 2019 (laag) en GPC 2020 (laag). Bij Ahold, Apple, Alphabet en Nike valt niets op. De voorwaarde over het getoonde gemiddelde kwam erbij omdat Shell 2019 (6,7%, gemiddelde 6,9%) bij 10 jaar met 2,94 krap onder de drempel bleef. De krapste overgebleven marge voor de acceptatie is Shell-rendement 2021 bij 5 jaar: 2,55 tegenover drempel 3.

## Rapportage (`frontend/app/verdienkracht`)

- **Kerncijfers.** Vier tegels met naam en periode, getal, één vergelijking, één statusregel en een link naar de kaart. De derde tegel toont vrije kasstroom / groepswinst. **Prijs** is gestippeld, zonder vulling en in gewone tekstgrootte.
- **Marge.** Staven vanaf nul op een eigen schaal met rasterlijnen. Het nieuwste jaar is donker, de eerdere jaren zijn licht. Een verlies is gearceerd naar beneden met de cijfers in een wit vak. De streeplijn toont het gemiddelde. Onder de staven staan de kostensplitsing (alleen als de publicatie die geeft) en de omzet met de groei per jaar, met de groei over de periode rechts. Het bedrijfsresultaat heeft de status afgeleid of gerapporteerd. Een bedrijfsresultaat of omzet in een andere valuta dan de kop noemt die valuta bij het bedrag (R1-F2); de omzetstaaf van zo'n jaar vervalt en de reden staat eronder.
- **Rendement.** Onder de grafiek staat alleen de definitie "Rendement = marge × omloop / 100". De rapportage trekt daaruit geen conclusie meer (R1-F1): bij verlies maakt een hoge omloop het rendement juist negatiever. Rendement als dikke lijn met ronde punten, de marge als stippellijn met vierkante punten, op één procentas. Daaronder de omloop op dezelfde jaren met een streeplijn op 100. Ontbrekende jaren staan als grijs vlak met de naam en de reden. Onder de grafiek staan de verdeling van de verandering als balk van 100 (of de reden), "Zonder maatstaf" en het voorbehoud. Bij tegengestelde bijdragen vervalt de balk en blijft de zin.
- **Van winst naar kas.** De kop toont de vrije kasstroom tegenover de groepswinst. In de waterval loopt de groepswinst als streep, met een vak **Onbekend** zolang leases en rente open zijn; staan ze vast, dan worden het stappen. De som over de periode staat als één balk van 100 met de groepswinst als streep. De winststreep in de waterval volgt dezelfde vergelijkbare jaren als de kasgrafiek (operationele kasstroom tegenover groepswinst), zodat ze ook bij een tussenstand na materiële aankopen zichtbaar blijft (R1-F4). De kasgrafiek per jaar blijft gelijk; alleen het bedrag van een groepsverlies staat er nu bij, zoals het ontwerp vraagt.
- **Bovengrens geschrapt.** Bruto investeringen houden geen rekening met opbrengsten uit verkochte activa. De vrije kasstroom is dus niet altijd een bovengrens voor wat de aandeelhouder overhoudt.

## Reproductie

- Uitkomsten: `sh scripts/vergelijk.sh 20634c4` (loop-65, 0 bronverzoeken, exit 1 door de bedoelde analyseverschillen).
- Weergave: de analyse van `loop-65` is buiten de worktree gerenderd met de componenten van deze werkmap, via `next dev` en Playwright in het e2e-image zonder netwerk. Er is geen database of ophaalbeurt gebruikt.

- Valutawisseling: variant van de Shell-analyse met 2019–2020 in GBP, gerenderd op 1280 pixels. Bij die jaren staan "22.946 GBP", "−25.530 GBP", "344.877 GBP" en "180.543 GBP"; de omzetstaven vervallen met "2019–2020: Omzet in GBP, niet op deze schaal". De jaren in USD blijven zonder achtervoegsel. Alleen de weergave is aangepast; de groeicijfers in die afbeelding komen uit de ongewijzigde analyse, die bij een echte valutawisseling zelf een reden geeft.

## Onzeker of open

- **Niet in de echte app bekeken.** De weergave is bekeken met de componenten en de opgeslagen analyse, niet via ophalen en ontgrendelen in de acceptatieomgeving.
- **Smal scherm.** Op 375 pixels lopen de margestaven over twee rijen. De rendementsgrafiek toont dan geen as en geen eindlabels; de nieuwste waarden staan in een zin eronder.
- **Gevallen buiten het ontwerp.** Volgens de vaste keuzes gekozen en niet met echte gegevens getoond: tegengestelde bijdragen, een negatieve vrije of operationele kasstroom in de periodebalk en vastgestelde leases en rente in de waterval.

<!-- promptmanager-loop-run-trace run=669 -->
## Runspoor AIMM #74

Dit runspoor vat het opgeslagen bewijs van AIMM #74 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #74
- Keten: `Implementation`
- Branch: `delivery/run-669-verdienkracht-vergelijking-in-beeld` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `336384d7fc3a`, spec `d69e15e5e6c9`

### Release

- Releasecommit: `d13ebbf8ff18`
- Mergecommit: `a5e7e4d72892`
- Gedeployde commit: `a5e7e4d72892`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `336384d7fc3a`, spec `d69e15e5e6c9`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `336384d7fc3a`, spec `d69e15e5e6c9`
- Eerdere controlerondes: 1

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `64540aec5663`, spec `d69e15e5e6c9`, bevindingen: 4
  - hoog: De rapportage voegt zelf een onjuiste financiële conclusie toe in strijd met ‘Eén eigenaar per beslissing’ uit CLAUDE.md: bij een verlieslatende onderneming met 15.000 omzet, −750 bedrijfsresultaat en 10.000 kapitaal berekent de analyse terecht een marge van −5%, een omloop van 150 en een rendement…
  - hoog: Bij een wisseling van rapportagevaluta krijgen historische bedrijfsresultaten en omzetbedragen in de nieuwe grafiek de valuta van het nieuwste jaar mee, doordat alleen de omzetstaaf wordt onderdrukt en beide bedragen zichtbaar blijven onder één gemeenschappelijke eenheid, waardoor een belegger bijv…
  - middel: De gedeelde gelijkheidsgrens van 0,1 procentpunt maakt de vergelijking soms strijdig met het getoonde getal: bij 999,2 miljoen vrije kasstroom op 1.000 miljoen groepswinst levert de analyse 99,92% met status ‘gelijk’, zodat de belegger op dezelfde tegel 99,9% en ‘Op 100%’ leest en een klein dekking…
  - middel: Wanneer alleen materiële aankopen bekend zijn, onderdrukt de waterval ook een bekende vergelijkbare groepswinst doordat zij de selectie voor volledige vrije kasstroom gebruikt, terwijl de jaargrafiek dezelfde winst wel toont via de operationele selectie en de belegger daardoor de bekende tussenstan…
  - Tegelijk met de controles (item #11660): controles green in 24 s, review in 78 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `336384d7fc3a`, spec `d69e15e5e6c9`, bevindingen: 1
  - laag: Bij 9.999 miljoen vrije kasstroom op 10.000 miljoen groepswinst bepaalt de analyse terecht dat de dekking 99,99% bedraagt, maar door afronding leest de belegger op dezelfde tegel ‘100,0%’ en ‘Onder 100%’, waardoor een klein tekort alleen uit de tekst blijkt.
  - Tegelijk met de controles (item #11669): controles green in 20 s, review in 43 s

### Acceptatieproeven

- Versie `d13ebbf8ff18`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-21 19:25:02: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
