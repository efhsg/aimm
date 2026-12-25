# D4.3 — Vanuit het antwoord naar het bewijs: bouwrapport

## Resultaat

Een getal in een antwoord dat AIMM kan bevestigen, is onderstreept. Klik erop en de kaart links wijst dezelfde waarde aan, met
eronder **Gebruikte cijfers · Vraag N**: beide jaarbedragen met de verandering, of bij een schatting de berekening, het bereik en
het voorbehoud. **Herkomst en voorbehoud** opent de bronposten. Op een telefoon en in het vergrote venster staat het blok onder de
alinea of tabel. Escape of **Sluiten** herstelt tabblad, kaart, leesplek en focus.

Staat er links iets anders dan bij de vraag hoorde, dan verschijnt tijdelijk de vastgelegde kaart als **Cijfers bij vraag N**.
Een getal dat niet klopt, blijft leesbaar met de reden erbij.

## Waar elke beslissing staat

| Beslissing | Plaats |
|---|---|
| Welke links de specialist krijgt | `backend/aimm/duiding/verwijzing.py`, bewaard per beurt door Opslag |
| Hoe de specialist ze gebruikt | `duiding/dialoog.md`, **Cijfers aanwijzen** |
| Of getal, begrip, periode en eenheid in de tekst het cijfer niet tegenspreken | `frontend/app/dialoog/uitspraak.ts` |
| Of link, vastgelegde uitkomst en tekst samen kloppen | `controleer` in `frontend/app/dialoog/beurt.tsx` |
| Huidige of vastgelegde kaart | `frontend/app/aandeel.tsx` |
| Aanwijzen op de kaart en het bewijsblok | `frontend/app/dialoog/onderbouwing.tsx` |

Een link bestaat uit een kenmerk van de lijst en een volgnummer. Een link uit een andere lijst wijst daardoor niets aan.

## Bewijs

Chromium tegen de testomgeving van deze worktree, met echte Codex-software, de testdienst en leveringen uit de gedeelde cache
(AD.AS uit `loop-65` nr. 2). De cache is alleen gelezen.

| Punt | Uitkomst |
|---|---|
| 1 | Bewezen door de monitor met echte AIMM-Codex, zie Monitorproef. |
| 2 | Bij 1366×768 staan zin, gemarkeerde rij en beide jaarbedragen samen in beeld, bij +15,2% en +0,8%, ook vanuit de tabel. Er is telkens één getal gemarkeerd. De andere rij is op de kaart te kiezen, ook met het toetsenbord. |
| 3 | ≈ 905,6 miljoen toont meteen 2.264 / 2,50, 903,6–907,6 miljoen, **Schatting** en de aanname over vergoedingen. Escape herstelt leesplek en focus. Het overzicht telt drie doelen in leesvolgorde. |
| 4 | Bij 390×844 en vergroot staat het blok onder alinea en tabel, zonder horizontaal schuiven. Concept en rol blijven staan. **Vraag de tegenstem** zet citaat en vraag in het concept, zonder nieuwe beurt. |
| 5 | Met 10 jaar op het scherm, na **Overstappen** en na `nieuwe-versie` met herladen toont de vastgelegde kaart 2,17 en 2,50 EUR. Na sluiten staat 10 jaar er weer, met 2,90 op de proefkaart. |
| 6 | Van zeven verwijzingen openen alleen de twee goede: +15,2% en de 2,50 EUR naast een groei over 2022–2025. Fout percentage, fout jaar, foute periode, onbekend doel en inkoopprijs krijgen een reden. Een antwoord zonder verwijzingen houdt de bestaande route. |

- **Elke link.** Voor Ahold, Shell en Nike gaf een tijdelijke dienst alle links uit de opdracht terug: 357, 228 en 202. Alle 787
  zijn bevestigd. Bij Ahold en Nike openden de 45 tot 50 verspreid gekozen cijfers met markering en bewijs in beeld.
- **Prijs.** Een koers opent vanaf Verdienkracht het tabblad Prijs; Escape brengt mij terug naar dezelfde plek.
- **Stromen, stoppen, nieuwe poging.** Halve links blijven onzichtbaar. Na **Stop** zijn de complete links te controleren.
- Backendtests (314), typecontrole en architectuurcontrole slagen. Er zijn geen tests bijgekomen.

De proef legde vier fouten bloot, nu hersteld: een herhaald getal miste zijn markering op de kaart, waarden "per 100" werden
geweigerd, een dividend botste met de periode van de koersgrafiek en bij hoge tabelrijen viel het bewijs buiten beeld.

## Monitorproef met AIMM-Codex

Uitgevoerd en gemeld door de monitor in een aparte testomgeving, niet door de bouwer. Bron: AD.AS uit `loop-65` nr. 2, een nieuw
vijfjaarsgesprek zonder kaart, rol Fundamentele belegger, scherm 1366×768. Vraag: "Waarom groeide de winst per aandeel harder dan
de groepswinst? Geef beide groeipercentages en het geschatte aantal aandelen in 2025 met verwijzingen."

| Versie | Uitkomst |
|---|---|
| `ae39c21`, model gpt-6.3-astra | Eén antwoord met 15 links naar 10 unieke doelen, met alle drie de gevraagde. |
| Herstelbouw, met de gewijzigde instructie en controle | Een nieuwe beurt gaf 12 actieve links, met alle drie de gevraagde. Ook de drie links van de eerdere beurt werken nog. |

In beide proeven van de monitor opende +15,2% de bedragen 2,17 en 2,50 EUR, +0,8% 2.246 en 2.264 miljoen EUR, en ≈ 905,6 miljoen aandelen de
deling 2.264 / 2,50 met bereik 903,6–907,6 en voorbehoud, steeds met kaartmarkering naast het antwoord.

Op de versie na review 5 zijn beide bewaarde beurten heropend bij 1366×768, als kopie in de testomgeving van deze worktree en zonder
nieuwe modelaanroep. In beide openen de drie doelen hetzelfde bewijs met markering.

| Beurt | Actief eerst | Actief nu | Verklaring |
|---|---|---|---|
| Eerste | 15 van 15 | 14 van 15 | "Daalt het aantal in 2026 verder onder de geschatte ≈ 905,6 miljoen aandelen van 2025": 2026 staat vóór het getal en 2025 erna. AIMM wijst dat niet toe. Hetzelfde cijfer is elders in dit antwoord wel te openen. |
| Tweede | 12 van 13 | 12 van 13 | De dertiende zet het aantal van 2025 in een zin die alleen 2026 noemt. |

## Herstel na review 5

**Aanname:** een getal naast een eenheid is een bedrag. Daardoor viel "USD" in de kop "2025 USD" buiten de controle, en gold alleen nog de
algemene EUR-aanduiding. Dit besliste in `andereEenheid` in `frontend/app/dialoog/uitspraak.ts`, ook bij een inleidende regel.

**Nu:** in de kop van een rij of kolom telt elke eenheid, wat er ook naast staat. In de zin en de inleiding geldt een jaartal niet meer als
bedrag. Er zijn geen eenheden of woorden bijgekomen.

| 2,50 in een tabel met "Bedragen in EUR" | Uitkomst in de browser |
|---|---|
| Onder "2025 eurocenten" en "2025 USD" | Geweigerd |
| Onder "2025 EUR" | Opent 2,50 EUR, winst per aandeel 2025 |
| R4-F3: "Winst per aandeel (in eurocenten): 2,50 EUR" | Geweigerd; met "(in EUR)" bruikbaar |

Los op de controle gaven 46 nieuwe tabelgevallen de verwachte uitkomst, met en zonder EUR in de link en met de algemene eenheid in de hoek
of in een inleidende regel. De 184 eerdere uitspraken geven dezelfde uitkomst als na review 4. Beide echte antwoorden blijven op 14 en 12
actieve verwijzingen, de Claude-antwoorden op 99 van 101, en alle 787 links uit de opdracht zijn bevestigd. Backendtests (314) en
typecontrole slagen.

## Herziening na review 4

**Gedeelde aanname in alle rondes:** AIMM kan uit een vrije zin afleiden wat elk cijfer betekent. Elke ronde voegde daarvoor taalregels
toe, en elke volgende zin vond een gat. Die regels besloten in `frontend/app/dialoog/uitspraak.ts` over begrip, periode en eenheid.

**De grens nu.** AIMM controleert het weergegeven cijfer: getal, teken, schaal, eenheid en status, en of begrip, jaar en eenheid die
herkenbaar bij het getal staan de koppeling niet tegenspreken. De spec zelf is niet gewijzigd.

- Bij een getal hoort wat sinds het vorige getal staat, anders wat tot het volgende staat, anders wat bij het vorige getal hoort. Dat
  moet allemaal passen. Is er niets toe te wijzen, dan moet de hele zin passen.
- Bij een groei moeten alle jaren in de zin begin- of eindjaar zijn, ook als ze bij een ander getal staan.
- Elke eenheid in de kop van een rij of kolom moet kloppen. In de zin en de inleiding geldt dat voor elke eenheid die niet bij een ander
  bedrag staat; een jaartal is geen bedrag.
- Bedragen in een berekening ("2.264 / 2,50") krijgen geen begrip uit de zin; getal, eenheid en jaar blijven gecontroleerd.

Vervallen zijn de woordenlijsten voor vergelijkingen, "respectievelijk", "sinds" en voorzetsels, de koppeling op volgorde van
opsommingen, de aparte regel per bijzin en de samengestelde eenheid. Het bestand ging van 356 naar 278 regels.

| Bevinding | Uitkomst in de browser |
|---|---|
| R4-F1 | "Van 2022 tot 2025 steeg de winst per aandeel naar 2,50 EUR, een groei van +15,2%": de groei is geweigerd en 2,50 EUR opent. Met 2021 zijn beide bruikbaar. |
| R4-F2 | "respectievelijk +15,2% en +0,8% voor de groepswinst en de winst per aandeel": beide geweigerd. "+0,8% voor de groepswinst en +15,2% voor de winst per aandeel": beide bruikbaar. |
| R4-F3 | "Winst per aandeel (in eurocenten): 2,50 EUR": geweigerd. Met "(in EUR)" bruikbaar. |

**Afweging.** Verder repareren had voor elke zinsvorm een regel gevraagd. De grens kost bruikbare links in zinnen met meer begrippen of
jaren, en die zijn gemeten:

- Echte Ahold-antwoorden: één link minder (26 in plaats van 27 van 28).
- Vier antwoorden van een Claude-model: 99 van 101, gelijk aan de vorige versie. Alle 787 links uit de opdracht zijn bevestigd.
- Van 184 bedachte uitspraken, met alle reviewgevallen uit vier rondes, wordt geen enkele uit een review alsnog bevestigd. In zestien is
  de uitkomst anders dan vóór deze herziening. Vijftien daarvan zijn strenger. In één, "(2.264 / 2,50)" na "boven de groepswinst", zijn
  beide juiste bedragen nu bruikbaar.

Backendtests (314) en typecontrole slagen.

## Herstel na review 1

De eerste oorzaak was dat een passend getal met een geldige link volstond. Sindsdien tellen ook begrip, periode en eenheid uit de
bijzin, de zin, de tabel en de inleiding. Begrippen komen uit de vastgelegde cijfers, niet uit een eigen woordenlijst. De huidige
grens staat hierboven.

| Bevinding | Nu |
|---|---|
| R1-F1 | Een periode moet begin- én eindjaar hebben. "2022–2025: +15,2%" wordt geweigerd, ook als "2022-25", in een zin of als kolomkop. |
| R1-F2 | "2,50 cent" en "2,50" onder "2025 (USD)" worden geweigerd, ook bij CHF, "in centen", "miljoen EUR" en een inleidende regel. |
| R1-F3 | "Groei groepswinst: +15,2%" wordt geweigerd, net als verwisselde groeicijfers in één zin of opsomming. |
| R1-F4 | Aanname: alleen naast het gesprek is een schermverschil van belang. Telefoon en vergroot venster vergelijken nu ook met het scherm, met dezelfde regels, in het ene bewijsblok. |
| R1-F5 | Zie Monitorproef. |

- In de browser, met de vastgelegde Ahold-cijfers, zijn de vier foutvoorbeelden geweigerd met een reden. In hetzelfde antwoord
  openden de drie juiste doelen.
- Na een vervangende levering met dezelfde datums tonen telefoon en vergroot venster 2,50 EUR met "een andere versie van de cijfers
  of waarschuwingen, met dezelfde datums". Er is één bewijsblok, ook met de kaart open.

## Open

- **Langere modelinvoer.** De lijst met links beslaat bij Ahold ongeveer 20.000 van de 42.500 tekens.
- **Soms te streng.** Deze juiste zinnen blijven onbevestigd:
  - twee begrippen vóór één getal: "Naast de groepswinst steeg de winst per aandeel met +15,2%";
  - een opsomming: "Groepswinst en winst per aandeel groeiden met +0,8% en +15,2%";
  - een groei met één jaar in de zin: "sinds 2021 met +15,2%" of "met +15,2% naar 2,50 EUR in 2025";
  - een ander jaar vóór het getal dan erna, zoals in het eerste echte antwoord;
  - een bedrag zonder eigen eenheid in een lopende zin, zoals 2,17 in "van 2,17 naar 2,50 EUR";
  - een vertaalde bronnaam of "het effect ervan" als naam (de 2 van 101).
- **Grens van de controle.** Een omschrijving die geen begrip uit het pakket noemt, spreekt niets tegen. Een getal blijft dan
  bevestigd; het bewijsblok noemt altijd het werkelijke begrip, de periode en de eenheid.

## Afwijking

Bij tabelrijen hoger dan een half scherm staat het bewijs boven de rij in plaats van eronder. Anders zijn waarde en bewijs niet
samen te zien.

<!-- promptmanager-loop-run-trace run=779 -->
## Runspoor AIMM #184

Dit runspoor vat het opgeslagen bewijs van AIMM #184 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #184
- Keten: `Implementation`
- Branch: `delivery/run-779-d4-3-cijferverwijzingen` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `e8fce5e8eab0`, spec `18a2fc89b899`

### Release

- Automatisch geaccepteerd op 2026-12-25 10:56:51 na een positieve acceptatieproef (item #13378) en het oordeel van de Supervisor (item #13379).
- Releasecommit: `c2a1ad76dd58`
- Mergecommit: `b3ddc214ad1b`
- Gedeployde commit: `b3ddc214ad1b`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `e8fce5e8eab0`, spec `18a2fc89b899`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `e8fce5e8eab0`, spec `18a2fc89b899`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `e8fce5e8eab0`, spec `18a2fc89b899`
- Eerdere controlerondes: 5

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 5, gecontroleerde versie inhoud `05fd51754dcd`, spec `18a2fc89b899`, bevindingen: 5
  - hoog: Met de opgeslagen Ahold-verwijzing 9c61-5 accepteert de controle ‘Groei winst per aandeel 2022–2025: +15,2%’ doordat het aangrenzende eindjaar de volledige periode verdringt, terwijl de winst per aandeel vanaf 2022 juist daalde van 2,54 naar 2,50 EUR en de belegger daardoor de waarde van de inkoop …
  - hoog: De controle accepteert met Ahold-verwijzing 9c61-9 zowel ‘2,50 cent’ als een tabelcel ‘2,50’ onder ‘2025 (USD)’ doordat onbekende of afwijkende eenheden uit de kop als ontbrekend gelden, waardoor een specialist die bedragen verkort of een tabel in een andere valuta presenteert een wezenlijk verkeer…
  - hoog: Bij verwisseling van de twee groeilinks door de specialist accepteert AIMM ‘Groei groepswinst: +15,2%’ met de volledige link 9c61-5 voor winst per aandeel, omdat de controle het genoemde begrip buiten beschouwing laat en zo juist het onderscheid tussen groepsgroei van +0,8% en groei per aandeel kan…
  - middel: De kaart in de telefoonweergave en vergrote dialoog krijgt nooit de schermbasis mee, waardoor na vervanging van de levering de vergelijking met de actuele periode en de waarschuwing bij gelijke peildatums ontbreken en de belegger niet ziet waarom de vastgelegde 2,50 EUR afwijkt van de actuele 2,90 …
  - middel: De geïsoleerde Duiding-omgeving heeft geen Codex-aanmelding, waardoor de testdienst en de proef met een ander model niet kunnen bevestigen dat AIMM-Codex zonder gekozen kaart alle drie de juiste verwijzingen in hetzelfde antwoord geeft.
  - Tegelijk met de controles (item #13332): controles green in 49 s, review in 99 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `f2f21c23e5e8`, spec `18a2fc89b899`, bevindingen: 3
  - hoog: Bij ‘De groepswinst steeg met +15,2% en de winst per aandeel met +0,8%’ worden beide verwisselde Ahold-links actief doordat elk passend begrip ergens in de bijzin volstaat, waardoor de belegger de bijdrage van aandeleninkoop aan de winstgroei precies omgekeerd kan beoordelen.
  - hoog: Bij ‘De winst per aandeel bedroeg in 2021 2,17 EUR en groeide van 2022 tot 2025 met +15,2%’ blijven beide links actief doordat de periodecontrole het eerdere jaar meeneemt en het afwijkende beginjaar negeert, terwijl de werkelijke daling van 2,54 naar 2,50 EUR het oordeel over de inkoop kan verande…
  - hoog: Bij een specialist die de eenheid uitschrijft accepteert de controle zowel ‘Winst per aandeel: 2,50 eurocenten’ als 2,50 onder de tabelkop ‘2025 (eurocenten)’ doordat de onbekende woordvorm als ontbrekende eenheid geldt, waardoor een honderdmaal te lage winst per aandeel geldig lijkt bij de waarder…
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `c101378bb167`, spec `18a2fc89b899`, bevindingen: 3
  - hoog: Bij ‘De groepswinst en de winst per aandeel groeiden met respectievelijk +15,2% en slechts +0,8%’ worden beide verwisselde Ahold-links actief doordat het woord ‘slechts’ de volgordecontrole uitschakelt en vervolgens elk passend begrip volstaat, waardoor de belegger de bijdrage van aandeleninkoop om…
  - hoog: Bij ‘In de vijf jaar 2021–2025 steeg de winst per aandeel vanaf het piekjaar 2022 met +15,2%’ krijgt de volledige onderzoeksperiode voorrang op het expliciete beginjaar van de vergelijking, terwijl de gerapporteerde winst vanaf die piek daalde van 2,54 naar 2,50 EUR en de belegger daardoor de inkoo…
  - hoog: Bij ‘Winst per aandeel: 2,50 EUR-cent’ en bij 2,50 onder de tabelkop ‘2025 (EUR cent)’ blijft Ahold-link 9c61-9 actief doordat de controle de passende valutacode accepteert ondanks de eveneens herkende centaanduiding, waardoor een specialist met een samengestelde eenheid een honderdmaal te lage win…
  - Tegelijk met de controles (item #13347): controles green in 44 s, review in 78 s
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `c0ca9e709451`, spec `18a2fc89b899`, bevindingen: 3
  - hoog: Bij ‘Van 2022 tot 2025 steeg de winst per aandeel naar 2,50 EUR, een groei van +15,2%’ accepteert de herstelversie beide Ahold-links doordat het eindbedrag de periode verbruikt, terwijl de vorige versie de groeilink weigerde en de werkelijke daling vanaf 2,54 EUR het oordeel over de inkoop kan vera…
  - hoog: Bij ‘De groei bedroeg respectievelijk +15,2% en +0,8% voor de groepswinst en de winst per aandeel’ blijft de eerste verwisselde Ahold-link actief doordat de volgordecontrole alleen voorafgaande begrippen koppelt, waardoor een specialist die eerst de percentages opsomt de groepswinstgroei bijna twin…
  - hoog: Bij ‘Winst per aandeel (in eurocenten): 2,50 EUR’ blijft de Ahold-link actief doordat de valuta in de overgenomen link de controle van de uitgeschreven eenheid in de aanloop beëindigt, waardoor een specialist die een bedragenlijst in centen presenteert een honderdvoudig waarderingsverschil onbevest…
  - Tegelijk met de controles (item #13354): controles green in 46 s, review in 80 s
- Reviewronde 5: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `f03fa1808cb9`, spec `18a2fc89b899`, bevindingen: 1
  - hoog: De nieuwe controle behandelt een jaartal als bedrag en negeert daardoor de aangrenzende eenheid in een tabelkop, waardoor bij een algemene EUR-aanduiding de Ahold-link voor 2,50 EUR nu ook opent onder ‘2025 eurocenten’ of ‘2025 USD’, terwijl de vorige versie beide weigerde en een specialist die een…
- Reviewronde 6: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `e8fce5e8eab0`, spec `18a2fc89b899`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #13371): controles green in 48 s, review in 34 s

### Acceptatieproeven

- Versie `c2a1ad76dd58`: AKKOORD

### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
