# "Uitkomsten ongewijzigd" terwijl een kaart andere bedragen toont

**Status:** klaar voor de bugfixlus · [roadmap](../../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
gevonden op 30 december 2026 bij de architectuuraudit op `9b27ec2`

## Symptoom

Na **Opnieuw ophalen** zegt Verdienkracht "Bijgewerkt: … uitkomsten gewijzigd" met een lijst, of "Opnieuw opgehaald:
uitkomsten ongewijzigd". Die tweede zin kan onjuist zijn.

Nagespeeld met de schermcode van `9b27ec2` en de opgeslagen uitkomsten van twaalf aandelen, over 10 jaar. In een
kopie zijn de bedragen van één onderdeel van de analyse gewijzigd:

| Aandeel | Gewijzigd onderdeel | Kaart die anders is | Melding |
|---|---|---|---|
| TotalEnergies, Nike | Weerbaarheid | Weerbaarheid | "uitkomsten ongewijzigd" |
| Alle elf ondernemingen | Kasstroom per jaar | Winst en kas | "uitkomsten ongewijzigd" |
| Alle elf ondernemingen | Brug van winst naar kas | Brug van winst naar kas | "uitkomsten ongewijzigd" |
| Alle elf ondernemingen | Kerncijfers | Kerncijfers, Jaarcijfers en marge | "uitkomsten ongewijzigd" |

Ook de vangnetzin "De onderliggende gegevens zijn wel gewijzigd" ontbreekt in deze gevallen. In gewoon gebruik wijzigen bij de
onderste drie meestal ook de jaarcijfers, en dan staat die zin er wel. Weerbaarheid staat los van de
jaarcijfers in de uitkomst: wijzigen alleen de verplichtingen of de rente daar, dan leest de belegger niets.

Een echte verversing met dit gevolg is niet gezien.

## Oorzaak

Het scherm houdt een eigen lijst bij van wat als uitkomst telt
([index.tsx](../../../../frontend/app/verdienkracht/index.tsx), `uitkomsten` en `vergelijk`). Wat niet op die lijst staat, telt niet als
wijziging. Elke kaart die er later bij kwam, moest daar apart worden ingevuld, en dat is niet steeds gebeurd. Het vangnet vergelijkt alleen
`jaren`, terwijl meer onderdelen van de analyse daarbuiten staan.

De zin "ongewijzigd" volgt dus uit een onvolledige lijst. Zij hoort te volgen uit de vergelijking van alles wat de belegger ziet.

## Gewenst gedrag

- **Zegt AIMM dat de uitkomsten ongewijzigd zijn, dan toont geen enkele kaart van Verdienkracht iets anders dan vóór het ophalen.**
  Dat geldt voor bedragen, statussen, redenen en voorbehouden, in de gekozen periode van 5 of 10 jaar.
- **Een nieuw onderdeel van de analyse telt vanzelf mee,** zonder dat iemand een lijst bijwerkt.
- **Is er iets gewijzigd wat niet in de lijst met verschillen staat, dan leest de belegger dat er meer is gewijzigd** en op welke
  kaart. De kop zegt dan niet "ongewijzigd". Een uitgebreidere lijst met verschillen is niet nodig.
- **Alleen een andere ophaaldatum of een ander versienummer is geen wijziging.** Is alleen de herkomst of een ander onderliggend gegeven gewijzigd en blijven
  de kaarten gelijk, dan blijft de melding zoals nu: ongewijzigd, met de zin over de onderliggende gegevens.
- De bestaande lijst met verschillen, met haar aantallen en volgorde, blijft gelijk.
- Buiten dit herstel: de melding over een nieuw jaarverslag en het tabblad Prijs.

## Acceptatie

Gebruik opgeslagen uitkomsten van echte aandelen en wijzig alleen een kopie. Vergelijk steeds de melding met de getoonde kaarten van vóór en na.

1. **Niets gewijzigd.** Dezelfde uitkomst met alleen een nieuwe ophaaldatum: "Opnieuw opgehaald: uitkomsten ongewijzigd", zonder
   verdere zin.
2. **Alleen Weerbaarheid.** Wijzig bij TotalEnergies alleen de totale verplichtingen van het laatste boekjaar in Weerbaarheid. De startversie zegt
   "uitkomsten ongewijzigd". De nieuwe versie zegt dat er iets is gewijzigd en noemt Weerbaarheid.
3. **Elk onderdeel.** Wijzig bij Shell om de beurt elk onderdeel van de analyse dat een kaart van Verdienkracht voedt. Verandert een
   kaart, dan staat er nooit "ongewijzigd". Neem ook een geval waarin alleen een reden of voorbehoud wijzigt en een waarin een bedrag openvalt.
4. **Andere opbouw.** Herhaal stap 1 en één wijziging voor Bank of America.
5. **Alleen buiten de periode.** Wijzig bij Shell een bedrag van een boekjaar dat alleen bij 10 jaar in beeld is. Bij 5 jaar staat er
   "ongewijzigd", bij 10 jaar niet.
6. **Bestaande lijst.** Wijzig de marge van één jaar. Aantal, volgorde en tekst van de lijst zijn gelijk aan de startversie.
7. De melding past op 375 px breed zonder horizontaal schuiven.

## Reparatie

**Oorzaak.** De kop volgde uit de lijst met verschillen. Die lijst is een keuze uit de uitkomsten, geen volledig beeld.

**Herstel.**

- [index.tsx](../../../../frontend/app/verdienkracht/index.tsx): `vergelijk` geeft elke kaart weer met de cijfers van vóór en na en vergelijkt
  het resultaat. De kaarten komen uit `verdienkrachtkaarten`, dezelfde functie die het scherm vult. Een nieuw onderdeel telt dus mee zodra
  een kaart het toont. Het voorbehoud onder de kaarten telt ook mee, zonder bron en bewijs.
- [tekstvorm.tsx](../../../../frontend/app/tekstvorm.tsx): `getoond` bepaalt wat zichtbaar is: tekst, beschrijving en vorm, ook uitgeklapt.
  Links en verborgen kenmerken vallen weg. Maten tellen in hele pixels, zodat een verschil onder de afronding geen wijziging is.
- [winstbrug.tsx](../../../../frontend/app/verdienkracht/winstbrug.tsx): deze kaart toont één boekjaar tegelijk. Voor de vergelijking geeft zij
  elk jaar van de periode weer. Het scherm is gelijk gebleven.
- De zin over de onderliggende gegevens kijkt nu naar de hele uitkomst binnen de periode, behalve ophaalmoment, versienummers en de stand
  van het jaarverslag.

| Situatie | Melding |
|---|---|
| Kaart anders, lijst leeg | "Bijgewerkt: uitkomsten gewijzigd" en "Er is iets gewijzigd op: Weerbaarheid." |
| Kaart anders, lijst gevuld | Kop en lijst als voorheen, met "Niet elke wijziging staat in deze lijst. Er is iets gewijzigd op: …" |
| Kaarten gelijk, gegevens anders | "ongewijzigd", met de bestaande zin |
| Alleen ophaaldatum of versienummer | "ongewijzigd", zonder zin |

**Bewijs.** Opgeslagen uitkomsten van twaalf aandelen, gewijzigd in een kopie. Start- en nieuwe versie kregen dezelfde invoer.

| Acceptatie | Uitkomst |
|---|---|
| 1 en 4, niets gewijzigd | Alle twaalf, bij 5 en 10 jaar: ongewijzigd, zonder zin |
| 2, TotalEnergies | Startversie "ongewijzigd", nu "Er is iets gewijzigd op: Weerbaarheid." |
| 3, Shell | Zie hieronder. Ook een zin bij een ouder jaar in de winstbrug, een vervallen marge en een waarschuwing geven nu een melding |
| 4, Bank of America | Kostenratio en alleen een voorbehoud: beide gemeld bij Jaarcijfers en marge |
| 5, Shell 2019 | Bij 5 jaar ongewijzigd, bij 10 jaar Winst en kas |
| 6, marge 2024 | Lijst gelijk aan de startversie. Ook gelijk bij vier wijzigingen met een vervallen bedrag |
| 7, 375 px | Echte ophaalroute van het scherm in Chromium met nagebootste API: de melding past, ook met alle elf kaarten |

Voor stap 3 is bij Shell per soort veld de waarde gewijzigd, bij 10 jaar en op twee breedtes. Alle 583 soorten zijn geprobeerd;
enkele nepwaarden waren niet weer te geven en tellen niet mee.
Eerst bleven twee gevallen in de minigrafiek van Kerncijfers ongemeld, omdat alleen de vorm wijzigde. Daarom tellen maten nu mee; de
herhaling met dat veld geeft Kerncijfers. De hele reeks is daarna niet herhaald. TypeScript en de architectuurcontrole zijn groen.

**Routes.** De melding wordt op één plek gemaakt, na **Opnieuw ophalen**. Beide perioden, beide modellen (onderneming en bank) en een wissel
van periode na het ophalen lopen langs dezelfde vergelijking. Prijs en de vergelijking van twee aandelen gebruiken haar niet.

**Grenzen.**

- Bij een gevulde lijst staat er niet welke wijziging op een kaart buiten de lijst valt. Staat alles al in de lijst, dan verschijnt de zin ook.
- Een gewijzigde verwijzing die een kaart onder Bekijk bedragen toont, telt als wijziging van die kaart.
- Technische herkomstvelden van Shell zijn niet per veld getoetst.
- De vergelijking duurde in de proef 0,3 tot 0,6 seconde, eenmaal na het ophalen en opnieuw bij een andere periode.
- Een blijvende test is niet toegevoegd: de frontend heeft geen testopzet en de vaste lijst die de fout gaf, beslist niet meer.

### Herstel van R1-F1

**Oorzaak.** De zin "Niet elke wijziging staat in deze lijst" verscheen zodra een kaart anders was. Een gewijzigde kaart bewijst niet dat
de lijst iets mist: ook een volledig vermelde wijziging verandert haar kaart.

**Herstel.** Die zin is vervallen in [index.tsx](../../../../frontend/app/verdienkracht/index.tsx). Onder een gevulde lijst staat nu alleen
"Er is iets gewijzigd op: …", met elke gewijzigde kaart. Dat is altijd waar en zegt niets over de volledigheid van de lijst. De vergelijking
van de kaarten, de kop en de lijst zijn gelijk gebleven. Dit vervangt de regel "Kaart anders, lijst gevuld" en de eerste grens hierboven.

**Afweging.** Eerst is geprobeerd te berekenen welke wijzigingen de lijst al noemt. Dat vroeg een tweede vergelijking naast die van de
kaarten. Na bijsturing van de loopmonitor is dat verwijderd: de naam van de kaart geeft de belegger genoeg om te zien waar meer speelt.

**Bewijs.** Opgeslagen uitkomsten, gewijzigd in een kopie, steeds bij 5 en 10 jaar. De lijst is overal gelijk aan de startversie.

| Wijziging | Zin na de kop en de lijst |
|---|---|
| Bank of America, niets | Geen |
| Bank of America, alleen kostenratio 2024 van 63,12% naar 64,07% (R1-F1) | Er is iets gewijzigd op: Jaarcijfers en marge. |
| Shell, marge 2024 | Er is iets gewijzigd op: Kerncijfers, Jaarcijfers en marge, Rendement op kapitaal. |
| Shell, marge 2024 en verplichtingen in Weerbaarheid | Dezelfde kaarten, met Weerbaarheid |
| TotalEnergies, alleen verplichtingen, lege lijst | Er is iets gewijzigd op: Weerbaarheid. |

TypeScript is groen. De zin is korter dan in de eerdere proef op 375 px, dus die is niet herhaald.

**Grens.** Bij een gevulde lijst zegt AIMM niet letterlijk dat er meer is gewijzigd dan de lijst noemt. De belegger ziet dat aan een genoemde
kaart die niet bij de lijst past. Staat zo'n extra wijziging op een kaart die ook door de lijst verandert, dan valt zij niet apart op.

### Herstel van R2-F1

**Oorzaak.** R1-F1 en R2-F1 hebben dezelfde oorzaak: de melding wist wel dát een kaart anders was, maar niet of de lijst dat al verklaarde.
Eerst beweerde zij altijd dat de lijst iets miste, daarna zei zij het nooit. Geen vaste zin is in beide gevallen juist.

**Herstel.**

- [genoemd.ts](../../../../frontend/app/verdienkracht/genoemd.ts) maakt de eerdere stand met alleen de wijzigingen die de lijst noemt. Een
  wijziging hoort daarbij als de lijst zelf erdoor verandert; er is geen tweede lijst om bij te houden. Een bedrag staat op meer plaatsen in de
  uitkomst: dezelfde overgang van getal naar getal geldt overal als dezelfde wijziging.
- [index.tsx](../../../../frontend/app/verdienkracht/index.tsx) vergelijkt de kaarten van die stand met de nieuwe. Wat nog verschilt, noemt de
  lijst niet: "Er is meer gewijzigd dan deze lijst noemt, op: …". Verschilt er niets meer, dan staat er geen zin. Bij een lege lijst blijft
  het "Er is iets gewijzigd op: …".
- [notatie.ts](../../../../frontend/app/verdienkracht/notatie.ts) maakt per aantal decimalen één opmaker in plaats van één per getal. Zonder dat
  duurde een herziening van alle bedragen in de proef 6 tot 9 seconden.

Dit vervangt de zin, de afweging en de grens onder R1-F1. Het wijkt af van stuurbericht #229; dat is tijdens deze stap ingetrokken (#231).

**Bewijs.** Opgeslagen uitkomsten, gewijzigd in een kopie. De lijst is overal gelijk aan de startversie.

| Wijziging | Zin na de lijst |
|---|---|
| Bank of America, kostenratio 2024 van 63,12% naar 64,07%, 5 en 10 jaar (R1-F1) | Geen |
| Daarnaast kosten 2023 van 65.845 naar 66.845 miljoen USD, 5 en 10 jaar (R2-F1) | Meer gewijzigd, op: Jaarcijfers en marge |
| Bank of America, kostenratio en een voorbehoud | Meer gewijzigd, op: Jaarcijfers en marge |
| Shell, marge 2024, 5 en 10 jaar | Geen |
| Shell, marge 2024 en verplichtingen in Weerbaarheid, 5 en 10 jaar | Meer gewijzigd, op: Weerbaarheid |
| Shell, operationele kasstroom en de verhouding op dezelfde kaart | Meer gewijzigd, op: Winst en kas |
| Shell, Nike en TotalEnergies, 28 keer één maat uit de lijst met al haar kopieën | Geen |
| Shell zonder het oudste boekjaar; Shell met alle bedragen 3% hoger | Meer gewijzigd, met de geraakte kaarten |

Zonder wijziging blijft het "ongewijzigd" en TotalEnergies met alleen andere verplichtingen noemt Weerbaarheid. De kaarten van vier aandelen zijn bij 5 en 10 jaar
gelijk aan de startversie, op een intern volgnummer na. TypeScript en de architectuurcontrole zijn groen. Een hele weergave met vergelijking duurt in
de proef 0,9 seconde bij één wijziging en 1 tot 1,5 seconde als alles wijzigt, tegen ruim 0,5 seconde zonder wijziging. De proef op 375 px is niet herhaald: de zin
staat in dezelfde alinea en breekt af zoals de eerder getoetste.

**Grenzen.**

- Verandert een ander bedrag toevallig van precies hetzelfde getal naar precies hetzelfde getal, dan geldt het als genoemd.
- Een tekst telt alleen als genoemd waar de lijst haar zelf leest. Valt een bedrag open, dan is de nieuwe reden op een kaart dus "meer gewijzigd".

### Herstel van R3-F1

**Oorzaak.** R3-F1 en R2-F1 delen een aanname: verspringen twee getallen gelijk, dan is het dezelfde wijziging. Dat bewijst niets. Het
ging mis bij een ander boekjaar, en kon ook misgaan bij een ander begrip, een andere eenheid en bij leeg naar nul.

**Herstel.** In [genoemd.ts](../../../../frontend/app/verdienkracht/genoemd.ts) geldt een wijziging alleen als genoemd wanneer de uitkomst zelf
zegt dat het om hetzelfde gegeven gaat: hetzelfde boekjaar, dezelfde plaats in de jaarrij (`herkomst.pad`) of anders hetzelfde begrip met
dezelfde eenheid, én dezelfde overgang. Bronbedragen en grafiekpunten horen alleen bij het cijfer waar zij rechtstreeks onder staan. Blijft
het onzeker, dan staat er dat er meer is gewijzigd. Dit vervangt de regel over gelijke overgangen en de eerste grens onder R2-F1.

**Bewijs.** Kopieën van opgeslagen uitkomsten. De lijst is overal gelijk aan de startversie.

| Wijziging | Meer gewijzigd, op |
|---|---|
| Shell, dividend 2024 van 0 naar 1 miljoen, op alle plaatsen, 5 en 10 jaar | Geen zin |
| Daarnaast dividend 2023 op de kaart van 0 naar 1 miljoen, 5 en 10 jaar (R3-F1) | Winst en kas |
| Shell, ander begrip in hetzelfde jaar: ontvangen rente op de kaart, 5 en 10 jaar | Winst en kas |
| Shell, betaalde rente en de rente in Weerbaarheid, zelfde jaar en overgang | Weerbaarheid |
| Shell, dividend en ontvangen rente op de kaart, beide van leeg naar een bedrag | Winst en kas |
| Shell, alleen dividend 2024 van leeg naar nul | Geen zin |
| Nike, kostprijs per 100 en de kostprijs in de kostensplitsing, beide van 50 naar 60 | Jaarcijfers en marge |
| Bank of America, alleen kostenratio 2024, 5 en 10 jaar (R1-F1) | Geen zin |
| Bank of America, ook kosten 2023, 5 en 10 jaar (R2-F1) | Jaarcijfers en marge |
| Shell, marge 2024, 5 en 10 jaar | Geen zin |
| Shell, marge 2024 en verplichtingen in Weerbaarheid, 5 en 10 jaar | Weerbaarheid |

Ook is bij Shell, Nike en TotalEnergies 28 keer één maat uit de lijst gewijzigd, samen met elk gelijk getal in de uitkomst. In zestien gevallen
blijft de zin weg. In de andere twaalf wijzigt ook een plek met een andere of geen naam, zoals "Winst voor aandeelhouders" naast "Groepswinst", en
staat de zin er. Zonder wijziging blijft het "ongewijzigd". TypeScript en de architectuurcontrole zijn groen.

**Grens.** De zin kan eenmaal te veel verschijnen als alleen groepswinst, kas na leases en rente, of bruto investeringen wijzigt. De
minigrafiek op Kerncijfers en de kaart Herinvestering tonen die bedragen zonder aan te geven welk gegeven het is. Bij een echte wijziging
veranderen daar meestal ook de verhouding of het verschil. Een gemiste wijziging is erger dan een melding te veel.

<!-- promptmanager-loop-run-trace run=927 -->
### Runspoor AIMM #332

Dit runspoor vat het opgeslagen bewijs van AIMM #332 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #332
- Keten: `Bugfix`
- Branch: `delivery/run-927-uitkomsten-ten-onrechte-ongewijzigd` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `3ec49ce9cb4f`, spec `e7f7761b2a22`

#### Release

- Automatisch geaccepteerd op 2026-12-30 16:52:11 na een positieve acceptatieproef (item #16037).
- Releasecommit: `7f5bb2ed7a25`
- Mergecommit: `41e3f9aa071e`
- Gedeployde commit: `41e3f9aa071e`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `3ec49ce9cb4f`, spec `e7f7761b2a22`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `3ec49ce9cb4f`, spec `e7f7761b2a22`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `3ec49ce9cb4f`, spec `e7f7761b2a22`
- Eerdere controlerondes: 3

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `f152fa69613c`, spec `e7f7761b2a22`, bevindingen: 2
  - hoog: Bij Bank of America (SEC-publicatie 0000070858-26-000157) gaf een kopie met uitsluitend de kostenratio van 2024 gewijzigd van 63,12% naar 64,07% bij beide perioden de juiste volledige lijst én de onjuiste waarschuwing ‘Niet elke wijziging staat in deze lijst’, doordat elke gewijzigde kaart als bewi…
  - middel: Ook wanneer uitsluitend de ophaaldatum verandert, bouwt de vergelijking alle kaarten inclusief uitgeklapte bronverantwoording en alle winstbrugjaren tweemaal synchroon op naast de gewone schermweergave, terwijl een voorafgaande gelijkheidscontrole van de volledige invoer zonder uitgesloten metadata…
  - Tegelijk met de controles (item #16011): controles green in 146 s, review in 245 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `8d415fcf5ac9`, spec `e7f7761b2a22`, bevindingen: 1
  - hoog: Bij Bank of America (SEC 0000070858-26-000157) geeft een kopie met alleen de gewijzigde kostenratio van 2024 bij 5 en 10 jaar exact dezelfde melding als een kopie waarin ook de getoonde kosten van 2023 van 65.845 naar 66.845 miljoen USD veranderen, waardoor de belegger uit ‘1 uitkomst gewijzigd’ en…
  - Tegelijk met de controles (item #16018): controles green in 230 s, review in 115 s
- Reviewronde 3: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `4479c0cedeb2`, spec `e7f7761b2a22`, bevindingen: 2
  - hoog: Bij Shell (ESEF 21380068P1DRHMJ8KU70-2025-12-31-ESEF-GB-0) verdwijnt bij beide perioden de afzonderlijk aantoonbare waarschuwing voor gewijzigd ontvangen dividend op Winst en kas in 2023 zodra de lijst dezelfde overgang van nul naar één miljoen USD voor 2024 noemt, doordat de vergelijking gelijke g…
  - hoog: Bij Shell (ESEF 21380068P1DRHMJ8KU70-2025-12-31-ESEF-GB-0) geeft het verwijderen van uitsluitend de schattingsmarkering bij de leasebetalingen van 2025 de volledige lijstregel ‘5.261 USD (afgeleid uit toelichting · geschat)’ naar ‘5.261 USD (afgeleid uit toelichting)’ én de onjuiste waarschuwing da…
  - Tegelijk met de controles (item #16025): controles green in 385 s, review in 420 s
- Reviewronde 4: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `3ec49ce9cb4f`, spec `e7f7761b2a22`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #16032): controles green in 421 s, review in 464 s

#### Acceptatieproeven

- Versie `7f5bb2ed7a25`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
