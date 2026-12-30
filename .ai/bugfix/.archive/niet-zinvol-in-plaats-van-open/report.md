# Bij verlies staat "open" waar "niet zinvol" hoort

**Status:** concept · [roadmap](../../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
besluit Erwin op 30 december 2026: overal "niet zinvol", met het verliesbedrag in de reden

## Symptoom

Maakt een onderneming verlies, dan heeft koers / winst geen betekenis. Analyse zegt dat al: de uitkomst draagt
`niet_zinvol` met de reden "Over 2020 is er verlies per aandeel. Koers / winst is dan niet zinvol." Maar wat ik zie,
hangt af van de plek:

| Plek | Toont bij verlies |
|---|---|
| Grafiek op Koers en jaarwinst, Mijn aandelen, de bankkaart | "niet zinvol" |
| Tabel op Koers en jaarwinst | een streepje, met de reden |
| Cijferlijst van het gesprek en de pakkettekst | "open", met de reden |

Bij de twaalf aandelen zijn het over 5 jaar 18 cijfers in de cijferlijst:

- Koers en jaarwinst, 10: onder meer Shell (`SHELL.AS`) over 5 jaar, "Koers / winst aan het begin" op 29 december
  2021: open, "Over 2020 is er verlies per aandeel. Koers / winst is dan niet zinvol."
- Prijs door de jaren, 6: bij Sligro (`SLIGR.AS`) "Koers / winst 2020, op de winst over 2020" en "Koers / winst 2021,
  op de winst over 2020": open, "Verlies per aandeel. Koers / winst is dan niet zinvol." Ook bij Shell, Micron en
  Genuine Parts.
- Uitkering en kas, 2: bij Netflix (`NFLX.US`) "Uitgekeerd deel van de kas 2021": open, "De kas is nul of negatief.
  Een percentage is dan niet zinvol."

"Open" betekent in AIMM dat een bedrag onbekend is. Verlies is geen onbekende: het staat in het jaarverslag. De
specialist leest nu dat er een gegeven ontbreekt, terwijl vaststaat dat een waardering op winst hier niet past. En
de reden noemt het bedrag niet, zodat de omvang van het verlies bij het cijfer ontbreekt.

## Oorzaak

Analyse onderscheidt "niet zinvol" van "open", maar niet elke lezer volgt dat. De cijferlijst kent voor een cijfer
zonder getal alleen "open". De tabel op Koers en jaarwinst zet er met opzet een streepje
([koerscijfers.ts](../../../../frontend/app/koerscijfers.ts): "niet zinvol staat bij de grafiek"). De reden schrijft
Analyse op vier plekken, telkens zonder het bedrag:
[koerswinst.py](../../../../backend/aimm/analyse/koerswinst.py), [prijs.py](../../../../backend/aimm/analyse/prijs.py),
de prijshistorie en [uitkering.py](../../../../backend/aimm/analyse/uitkering.py). Alleen
[boekwaarde.py](../../../../backend/aimm/analyse/boekwaarde.py) geeft het bedrag mee.

De soort: een uitkomst in woorden die Analyse vaststelt, wordt onderweg een ontbrekend cijfer.

## Gewenst gedrag

- **Zegt Analyse dat een verhouding niet zinvol is, dan toont elke plek "niet zinvol"**: kaart, tegel, grafiek,
  tabel, Mijn aandelen, pakkettekst, cijferlijst en openingsvraag. Nergens staat dan "open" en nergens alleen een
  streepje.
- **De reden noemt het bedrag dat de verhouding zinloos maakt**, met jaar, waarde en eenheid, zoals het in het
  jaarverslag staat of is berekend. Bij koers / winst is dat de winst per aandeel, bij het uitgekeerde deel van de
  kas de kas na leases en rente, bij koers / boekwaarde de boekwaarde. Het geldt bij verlies en bij precies nul.
- **Analyse schrijft het woord en de reden.** Geen lezer leidt "niet zinvol" zelf af uit een bedrag of teken.
- **Een cijfer dat van zo'n verhouding afhangt, blijft open** met dezelfde reden, zoals de verandering van koers /
  winst en de koersfactor. Dat is echt niet te bepalen.
- **Geen getal, grens of merk wijzigt.** Een cijfer dat om een andere reden open is, blijft "open" met zijn reden.
  Laagste, middelste en hoogste op Prijs door de jaren blijven gelijk.
- **Op 375 pixels breed** mag de tabel het streepje houden als "niet zinvol" er niet past, zolang het woord met de
  reden er direct bij staat. De bouwer toetst dat.
- Buiten dit herstel: een negatieve koers / winst tonen, en het winstrendement (winst gedeeld door koers) als nieuw
  cijfer. Dat laatste is een eigen stap.

## Acceptatie

Beproef op een proefdatabase met de leveringen uit de gedeelde broncache en dezelfde vastgelegde prijsgegevens als
de startversie (`main` bij de start van de bouw).

1. **Prijs** van Shell over 5 jaar, kaart Koers en jaarwinst: "Koers / winst aan het begin" op 29 december 2021 toont
   "niet zinvol" in de grafiek, in de tabel, in de pakkettekst en in de cijferlijst. De reden noemt de winst per
   aandeel over 2020 met haar bedrag en valuta. "Verandering koers / winst" blijft open met dezelfde reden.
2. **Prijs** van Sligro, kaart Prijs door de jaren: de koers / winst over 2020 en die van 2021 op de winst over 2020
   tonen "niet zinvol" met het verliesbedrag. Laagste, middelste en hoogste zijn gelijk aan de startversie.
3. **Prijs** van Netflix, kaart Uitkering en kas: het uitgekeerde deel van de kas over 2021 toont "niet zinvol" met
   het bedrag van de kas na leases en rente.
4. Alle 18 cijfers uit het symptoom tonen in de cijferlijst over 5 jaar "niet zinvol". Het bouwverslag noemt ze elk
   met aandeel, cijfer, bedrag en reden.
5. Alle andere cijfers van de twaalf aandelen op Verdienkracht en Prijs, over 5 en 10 jaar, zijn gelijk aan de
   startversie: getal, grens, status, merk en toelichting. Een cijfer dat om een andere reden open is, blijft "open".
6. **Mijn aandelen** toont dezelfde koers / winst en dezelfde woorden als op de startversie.
7. De lezers volgen Analyse: haal in een proefkopie van de uitkomst bij één van de 18 cijfers `niet zinvol` weg en
   zet het bij een cijfer dat om een andere reden open is. Het eerste toont dan "open", het tweede "niet zinvol",
   op elke plek. Een bouw die het woord uit het teken van de winst afleidt, zakt hierop.
8. Op 375 pixels breed is de kaart Koers en jaarwinst van Shell leesbaar: "niet zinvol" staat in de tabel, of het
   streepje staat er met het woord en de reden er direct bij.

## Reparatie

### Oorzaak

Analyse wist per verhouding dat zij niet zinvol was, maar gaf dat niet overal als uitkomst door. De drie kaarten op
het cijfercontract kregen alleen een reden, of een eigen woord ("verlies", "geen winst"). Lezers zonder woord vielen
terug op "open" of een streepje. De reden noemde het verlies zonder bedrag. De tegels hadden een aparte vlag, en het
scherm schreef daar een deel van de reden zelf.

### Herstel

- `backend/aimm/analyse/nietzinvol.py` is de enige plek voor het woord en de vorm van de reden: "‹noemer› is ‹bedrag›.
  ‹Verhouding› is dan niet zinvol." Koers / winst, uitgekeerd deel van de kas, koers / boekwaarde en rendement op
  boekwaarde gebruiken haar, bij een verlies en bij precies nul. Een grens ("hoogstens") en een schatting (≈) staan
  bij het bedrag.
- De kaarten Koers en jaarwinst, Uitkering en kas en Prijs door de jaren krijgen "niet zinvol" als uitkomst in woorden.
- Kaart, tabel, pakkettekst, cijferlijst en openingsvraag tonen dat woord en die reden zoals Analyse ze levert.
- De verandering van koers / winst, de koersfactor en het deel van de koers zonder groei blijven open met dezelfde reden.
- De analyseversie gaat van 50 naar 51, zodat de app bewaarde uitkomsten opnieuw berekent.
- `docs/ontwerp/design.md` noemt de regel. De invoer van één bestaande test kreeg een datum en valuta. Er kwam geen test bij.

### De 18 cijfers

De reden luidt steeds "De winst per aandeel over ‹jaar› is ‹bedrag›. Koers / winst is dan niet zinvol." Bij het
uitgekeerde deel is dat "De kas na leases en rente over ‹jaar› is ‹bedrag›. Een percentage is dan niet zinvol."

| # | Aandeel | Cijfer | Bedrag in de reden | Cijferlijst toont |
|---|---|---|---|---|
| 1 | Sligro | Koers / winst 2021, op de winst over 2020 | winst 2020: −1,58 EUR | niet zinvol |
| 2 | Sligro | Koers / winst 2020, op de winst over 2020 | winst 2020: −1,58 EUR | niet zinvol |
| 3 | Netflix | Uitgekeerd deel van de kas 2021 | kas 2021: hoogstens −132 miljoen USD | niet zinvol |
| 4 | Shell | Koers / winst aan het begin, 29 december 2021 | winst 2020: −2,78 USD | niet zinvol |
| 5 | Shell | Verandering koers / winst 2021–2026 | winst 2020: −2,78 USD | open |
| 6 | Shell | Koers / winst 2021, op de winst over 2020 | winst 2020: −2,78 USD | niet zinvol |
| 7 | Micron | Koers / winst aan het begin, 29 december 2023 | winst 2023: −5,34 USD | niet zinvol |
| 8 | Micron | Verandering koers / winst 2023–2026 | winst 2023: −5,34 USD | open |
| 9 | Micron | Koers / winst aan het begin, 29 december 2016 | winst 2016: −0,27 USD | niet zinvol |
| 10 | Micron | Verandering koers / winst 2016–2026 | winst 2016: −0,27 USD | open |
| 11 | Micron | Uitgekeerd deel van de kas 2023 | kas 2023: hoogstens −6.226 miljoen USD | niet zinvol |
| 12 | Micron | Koers / winst 2024, op de winst over 2023 | winst 2023: −5,34 USD | niet zinvol |
| 13 | Micron | Koers / winst 2023, op de winst over 2023 | winst 2023: −5,34 USD | niet zinvol |
| 14 | Genuine Parts | Koers / winst aan het begin, 29 december 2021 | winst 2020: −0,20 USD | niet zinvol |
| 15 | Genuine Parts | Verandering koers / winst 2021–2026 | winst 2020: −0,20 USD | open |
| 16 | Genuine Parts | Koers / winst 2021, op de winst over 2020 | winst 2020: −0,20 USD | niet zinvol |
| 17 | TotalEnergies | Koers / winst aan het begin, 29 december 2021 | winst 2020: −2,90 USD | niet zinvol |
| 18 | TotalEnergies | Verandering koers / winst 2021–2026 | winst 2020: −2,90 USD | open |

Het rapport spreekt zichzelf hier tegen. Acceptatiepunt 4 vraagt "niet zinvol" bij alle 18. Het gewenste gedrag en
acceptatiepunt 1 laten de verandering van koers / winst open met dezelfde reden. De bouw volgt die laatste twee: 13
cijfers tonen "niet zinvol", 5 blijven open.

### Bewijs

- **Invoer.** Een proefdatabase met een kopie van de jaarcijfers en prijsgegevens van de twaalf aandelen in de app. De
  app haalde tijdens de schermproef nieuwe koersen op. Daarna rekenden startversie en herstel opnieuw, beide op die
  gegevens.
- **Reproductie en uitkomst.** De startversie toonde precies deze 18 cijfers als "open". In de cijferlijst over 5 en
  10 jaar wijzigen alleen deze 18. Alle andere cijfers zijn gelijk in tekst, status, merk en toelichting, ook laagste,
  middelste en hoogste. In de pakkettekst wijzigen alleen de regels die erbij horen.
- **Mijn aandelen.** De koers / winst, de gemiddelde winst en de winst over twaalf maanden die Analyse levert, zijn
  voor alle twaalf aandelen gelijk, met woorden en redenen. De code van die pagina is niet gewijzigd. Het scherm zelf is
  niet naast dat van de startversie gelegd.
- **Scherm.** Op 1280 en 375 pixels bekeken: Shell over 5 jaar, Sligro en Netflix. "Niet zinvol" past overal in de
  tabel, met de reden eronder. Geen van deze pagina's schuift op 375 pixels zijwaarts.
- **Wisselproef.** Zonder het woord toonden Shell (begin), Sligro (2020 en 2021) en Netflix (2021) "open", of een
  streepje in de tabel. Met het woord toonden de verandering bij Shell en het einde bij TotalEnergies "niet zinvol".
  Shell en Netflix zijn getoetst op het scherm, in de cijferlijst en in de pakkettekst, Sligro alleen op het scherm en
  TotalEnergies alleen in de cijferlijst en de pakkettekst. De openingsvraag is alleen in de code nagelopen.
- **Controles.** Alle 505 backendtests, de typecontrole en de architectuurcontrole slagen.

### Alle routes

| Route | Invoer | Uitkomst |
|---|---|---|
| Begin van een periode, dag in de koersgrafiek, jaareinde, uitgekeerd deel per jaar | de twaalf aandelen | de 18 cijfers hierboven |
| Zelfde routes, andere publicaties | de 13 ondernemingen uit lijst `loop-65` van de broncache zonder plek in de app, gerekend met de koersen van Sligro of Genuine Parts | verlies bij vier: Heineken −0,36 EUR, Santander −0,538 EUR, Airbus −1,45 EUR en Shell in Londen −2,78 USD, alle over 2020; elk met woord en bedrag |
| Laatste jaarwinst en winst over twaalf maanden | Nike, nagebootst verlies | "niet zinvol" met −1,50 en ≈ −1,51 USD in cijferlijst en pakkettekst |
| Gemiddelde winst | Nike, nagebootst: negatief en nul | "niet zinvol" met ≈ −3,1253 en ≈ 0,00 USD in de cijferlijst; de pakkettekst noemt ≈ −3,13 en ≈ 0,00 USD |
| Koers / boekwaarde, zonder immaterieel, rendement op boekwaarde | Bank of America, nagebootst: negatief, nul en een bovengrens | "niet zinvol" met datum en bedrag; bij een positieve bovengrens blijft het getal "minstens" |

De nagebootste gevallen zijn getoetst in cijferlijst en pakkettekst, niet op het scherm.

### Blijft open

- Gesprekken van vóór analyseversie 51 blijven leesbaar en tonen de woorden van toen. Een reden kan daar zonder bedrag
  staan. Een gesprek legt vast wat de belegger toen zag.
- Buiten de lijst `loop-65` zijn geen andere leveringen uit de broncache nagerekend.

### Aanvulling: openingsvraag en koersfactor (R1-F1, R1-F3, R1-F4)

Deze aanvulling gaat voor waar de tekst hierboven afwijkt.

**Oorzaak.** Een verandering die open is, nam mee weg wat eraan vastzat. De openingsvraag liet alles achter een open
cijfer vallen, ook "niet zinvol → 16,5" (R1-F1). Analyse leverde de koersfactor alleen als koers / winst aan beide
kanten een getal had; anders ontbrak de regel (R1-F3). De verslagtekst hierboven noemde de koersfactor "open", maar
de eerste bouw toonde haar niet. Ook schreven drie tegels hun reden nog zelf (R1-F4).

**Herstel.**

- De openingsvraag noemt bij een open verandering ook beide kanten zodra een daarvan "niet zinvol" is. De
  pakkettekst gebruikt dezelfde toets, `bijzin.inWoorden` in `koerscijfers.ts`.
- `koerskaart.py` levert de koersfactor als open cijfer als koers / winst aan een kant niet zinvol is. De reden is
  dezelfde als bij de verandering van koers / winst. Tabel en cijferlijst tonen haar.
- De tegels voor twaalf maanden, gemiddelde winst en uitkering tonen de reden van Analyse. Een klein verlies staat er
  niet meer als nul.
- De analyseversie is nu 52. Wat hierboven over versie 51 staat, geldt voor 52.

**Bewijs.** Startversie en herstel rekenden op dezelfde gegevens van de twaalf aandelen, over 5 en 10 jaar.

| Route | Uitkomst |
|---|---|
| Cijferlijst, alle cijfers | dezelfde 18 cijfers wijzigen, met de bedragen uit de tabel hierboven. Er komen vijf open koersfactoren bij. Al het andere is gelijk |
| Koersfactor | open met de verliesreden bij Shell, Genuine Parts en TotalEnergies over 5 jaar en Micron over 3 en 10 jaar |
| Openingsvraag, gelezen in de app | Shell "open, niet zinvol → 16,5", Genuine Parts "open, niet zinvol → 251,5", TotalEnergies "open, niet zinvol → 14,8", Micron over 3 en 10 jaar "open, niet zinvol → 9,6" |
| Openingsvraag zonder verlies of om een andere reden open | Shell over 1 jaar toont de getallen, Shell over 10 jaar alleen "open" |
| Wisselproef op de openingsvraag van Shell | zonder het woord bij het begin: "open". Met het woord bij de verandering: "niet zinvol, open → 16,5" |
| Tegels, nagebootst en gelezen in de pakkettekst | Nike met een klein verlies: ≈ −0,011 USD over twaalf maanden en ≈ −0,0016 USD gemiddeld. Netflix met de kas van 2021 als laatste jaar: hoogstens −132 miljoen USD |
| Tabel van Shell op 375 pixels | de regel van de koersfactor toont een streepje met de reden eronder; de pagina schuift niet zijwaarts |

Alle 505 backendtests, de typecontrole en de architectuurcontrole slagen.

**Blijft open.**

- De koersfactor is een nieuwe regel in tabel en cijferlijst, omdat het gewenste gedrag haar open wil tonen. Is koers /
  winst om een andere reden open, dan ontbreekt de koersfactor zoals op de startversie.
- De regel "Koers / winst eind boekjaar" in de tabel van Koers en jaarwinst noemt alleen de verhoudingen met een getal.
  Een jaareinde dat niet zinvol is, valt daar weg, zoals op de startversie. Op Prijs door de jaren staat het wel, met
  woord en bedrag. Acceptatiepunt 5 laat geen wijziging toe van cijfers buiten de 18.

### Aanvulling: jaareinden in Koers en jaarwinst (R2-F1)

Deze aanvulling vervangt het tweede punt onder "Blijft open" hierboven.

**Oorzaak.** Analyse gebruikte één lijst voor twee doelen: de grijze strook berekenen en de jaareinden tonen. Voor de
strook tellen alleen getallen. Daardoor verdween een jaareinde dat niet zinvol is ook uit de tabel en de cijferlijst.
De eerdere bouw zag dat, maar liet het staan met een beroep op acceptatiepunt 5.

**Herstel.** `_strook` in `koerswinst.py` bewaart elke uitkomst die niet zinvol is, met haar reden. Alleen voor de
laagste, de hoogste en het aantal jaareinden kiest zij de getallen. `koerskaart.py` geeft woord en reden door en
`koerscijfers.ts` toont ze. De analyseversie is nu 53.

**Bewijs.** Startversie en herstel rekenden op dezelfde gegevens van de twaalf aandelen, over 5 en 10 jaar. Zes
regels "Koers / winst eind boekjaar" noemen nu beide winsten, met als reden "De winst per aandeel over ‹jaar› is
‹bedrag›. Koers / winst is dan niet zinvol."

| Aandeel | Jaareinde | Startversie | Nu | Bedrag in de reden |
|---|---|---|---|---|
| Sligro | 2020 | 22,59 op winst 2019 | 22,59 op winst 2019 · niet zinvol op winst 2020 | −1,58 EUR |
| Sligro | 2021 | 47,33 op winst 2021 | niet zinvol op winst 2020 · 47,33 op winst 2021 | −1,58 EUR |
| Shell | 2021 | 8,51 op winst 2021 | niet zinvol op winst 2020 · 8,51 op winst 2021 | −2,78 USD |
| Genuine Parts | 2021 | 22,50 op winst 2021 | niet zinvol op winst 2020 · 22,50 op winst 2021 | −0,20 USD |
| Micron | 2023 | 9,02 op winst 2022 | 9,02 op winst 2022 · niet zinvol op winst 2023 | −5,34 USD |
| Micron | 2024 | 136,53 op winst 2024 | niet zinvol op winst 2023 · 136,53 op winst 2024 | −5,34 USD |

- **Wat gelijk blijft.** De strook, haar laagste en hoogste, het genoemde aantal jaareinden en elk getal in deze regels.
  Bij Shell noemt het voorbehoud nu ook dat van de winst over 2020. Buiten deze zes regels wijzigen in de cijferlijst
  alleen de 18 cijfers en de vijf open koersfactoren van hierboven.
- **Scherm.** De regel van Shell over 2021 toont op 1280 en 375 pixels het woord met de reden eronder. De pagina schuift
  niet zijwaarts.
- **Wisselproef.** Zonder het woord toont de regel van Shell "open op winst 2020 · 8,51 op winst 2021".
- **Nagebootst bij Sligro, gelezen in de cijferlijst.** Twee verliesjaren op één jaareinde, een verliesjaar zonder
  slotkoers, winst in alleen het laatste jaar en verlies in elk jaar. Elke regel toont "niet zinvol" met elk bedrag. Een
  jaareinde zonder getal telt niet mee voor de strook.
- **Controles.** Alle 505 backendtests, de typecontrole en de architectuurcontrole slagen.

**Grens.** Acceptatiepunt 5 vraagt dat alle cijfers buiten de 18 gelijk blijven. Deze zes regels wijken daar in tekst
van af, omdat het gewenste gedrag op elke plek "niet zinvol" vraagt. Geen getal wijzigt.

<!-- promptmanager-loop-run-trace run=924 -->
### Runspoor AIMM #329

Dit runspoor vat het opgeslagen bewijs van AIMM #329 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #329
- Keten: `Bugfix`
- Branch: `delivery/run-924-niet-zinvol-in-plaats-van-open` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `dc66bb9ca8be`, spec `433dae4f2e07`

#### Release

- Releasecommit: `87fb976def48`
- Mergecommit: `0c94e16c148a`
- Gedeployde commit: `0c94e16c148a`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `dc66bb9ca8be`, spec `433dae4f2e07`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `dc66bb9ca8be`, spec `433dae4f2e07`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `dc66bb9ca8be`, spec `433dae4f2e07`
- Eerdere controlerondes: 2

#### Hoofdbranch

- Hoofdbranch `4335409d9973` samengevoegd vóór de review: merge `3ad306998814`
- Controles op het samengevoegde resultaat (item #15936): uitkomst green

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `73e59433f7fe`, spec `433dae4f2e07`, bevindingen: 4
  - hoog: Bij Shell over vijf jaar levert bijzin.verhouding correct ‘niet zinvol → 16,5’, maar met() gooit die tekst weg doordat de verandering open is, waardoor de openingsvraag de specialist alleen ‘Verandering koers / winst: open’ geeft en de wisselproef op deze route faalt bij alle vijf getroffen periode…
  - hoog: De nieuwe uitzondering in noemtWaarde accepteert ook bij nieuwe gesprekken en ongeacht het cijfer ‘open’ als bevestiging van ‘niet zinvol’, ‘verlies’ of ‘geen winst’, zodat een tegenstrijdige verwijzing de bestaande controle passeert en de belegger ten onrechte bevestiging krijgt van een ontbrekend…
  - hoog: Bij Shell, Genuine Parts, TotalEnergies en beide getroffen perioden van Micron ontbreekt de koersfactor volledig in de opgeslagen kaart en daarmee in tabel en cijferlijst, hoewel het gewenste gedrag en het herstelverslag een open koersfactor met dezelfde verliesreden voorschrijven.
  - middel: De tegels voor gemiddelde winst, twaalf maanden en uitkering stellen bij de woorduitkomst nog zelf de reden uit bedragen samen, waardoor Analyse en Rapportage dezelfde uitleg onderhouden en een klein verlies door afronding op de tegel als nul kan verschijnen terwijl Analyse het verliesbedrag bewaar…
  - Tegelijk met de controles (item #15936): controles green in 229 s, review in 97 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `a773372babb5`, spec `433dae4f2e07`, bevindingen: 2
  - hoog: Bij Sligro 2020 en 2021, Shell en Genuine Parts 2021 en Micron 2023 en 2024 verwijdert \_strook de zes vastgestelde woorduitkomsten vóór de tabel en cijferlijst van Koers en jaarwinst, waardoor de belegger alleen de andere winstgrondslag ziet terwijl de bestaande getallen en bandbreedte behouden kun…
  - middel: De afronding op miljoenen maakt bij een nagebootste kas van −42.000 EUR de reden ‘−0 miljoen EUR’ en doet hetzelfde bij kleine negatieve boekwaarden, waardoor de omvang van het verlies ontbreekt en het verschil met precies nul nauwelijks zichtbaar is.
  - Tegelijk met de controles (item #15949): controles green in 334 s, review in 102 s
- Reviewronde 3: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 8, gecontroleerde versie inhoud `dc66bb9ca8be`, spec `433dae4f2e07`, bevindingen: 1
  - hoog: Bij een nagebootste ontbrekende slotkoers op de opgeslagen gegevens van Sligro, Shell en Genuine Parts over 2021 en Micron over 2024 overschrijft \_boekjaar de vastgestelde verliesuitkomst van het voorgaande winstjaar, waardoor Prijs door de jaren ‘open’ toont en het jaareinde uit Koers en jaarwinst…
  - Tegelijk met de controles (item #15959): controles green in 175 s, review in 80 s

#### Acceptatieproeven

- Versie `87fb976def48`: AFKEUREN

#### Eigenaarsbesluiten

- 2026-12-30 11:21:08: release geaccepteerd via MCP

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
