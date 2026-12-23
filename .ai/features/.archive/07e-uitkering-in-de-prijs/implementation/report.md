# Stap 07e — Uitkering in de prijs: verslag

## Resultaat

**Prijs** toont bij reguliere ondernemingen de tegel Uitkeringsrendement en de kaart "Draagt de kas de uitkering?". De koersgrafiek noemt ook de
verandering met dividend, ook bij banken en verzekeraars. **Bekijk bedragen** geeft per bedrag de **Herkomst**.

| Beslissing | Plaats |
|---|---|
| Welk bedrag dividend of inkoop is, met grens, reden of bewezen nul | `backend/aimm/normalisatie/ondernemingen/uitkering.py` |
| Welke standaardbegrippen dat zijn en welke posten een uitkering uitsluiten | groep `ondernemingen.uitkering` in beide koppeltabellen |
| Dividend per aandeel op de aandelenbasis van de koerslijn, en of de reeks volledig is | `_dividend`, `_onbevestigd`, `_weggevallen` en `controleer` in `backend/aimm/normalisatie/prijs.py`; bron `div` in `backend/aimm/ophalen/eodhd.py` |
| Rendement, deel van de kas, verschil per jaar en over de periode, met grenzen en of een overschot of tekort bewezen is | `backend/aimm/analyse/uitkering.py` |
| Beurswaarde op de rekendag, gedeeld met het kasrendement; verandering met dividend | `backend/aimm/analyse/prijs.py` |
| Tegel, kaart en bedragen | `frontend/app/uitkering.tsx`; de koersregel in `koersgrafiek.tsx` |

README, [ontwerp](../../../../../docs/ontwerp/design.md) en roadmap zijn bijgewerkt.

## Bewijs

**Schermproef** in de testomgeving op 23 december 2026, met slotkoersen van 22 december 2026, op 1240 en 390 px breed, in miljoenen:

| Aandeel | Rendement | Dividend · inkoop | Van de kas | Koers zonder · met dividend |
|---|---:|---|---:|---|
| Shell · Amsterdam | ≈ 8,2% | 3,1% · 5,1% | ≈ 135% | +47,3% · +51,6% |
| Ahold Delhaize | open, reden uit 07 | 1.070 · 1.008 EUR | 87% | +3,7% · +7,2% |
| Sligro (2024) | open | hoogstens 13 EUR · open | open | −5,7% · −1,6% |
| Netflix | minstens 3,5% | open · 3,5% | minstens 96% | −32,2% · geen dividend |

- **Shell wijkt af van de ≈ 8,4% in de spec door de rekendag.** De spec rekent met 21 december. Inmiddels is ook de wisselkoers van 22 december bekend.
  Beurswaarde: 255.880 miljoen EUR × 1,07025 USD. De streeplijnen staan daardoor op ≈ 6,0% en ≈ 9,0%. De proef is niet op de koersen van 21 december herhaald.
- **Kaart Shell**: ≈ +8.581 · ≈ +12.645 · ≈ +131 · ≈ +5.193 · ≈ −5.844; ≈ 83% over 2021–2025, 102.911 van ≈ 123.617.
- **Kaart Ahold**: +133 in 2024 en +300 in 2025. De eerdere jaren, in de spec niet nagegaan, geven −416, −191 en +130. Over 2021–2025 is het 100%: 9.984 van 9.940.
- **Kaart Netflix**: 2025 is hoogstens +334, minstens 86% over 2022–2025. 2021 staat apart met kas hoogstens −132 en 600 inkoop. In 2022 is de inkoop
  gemeld als nul en het dividend open; het verschil is daar hoogstens +1.619.

**Wat een grens wel en niet bewijst**, in miljoenen, uit de opgeslagen leveringen en op het scherm:

| Onderneming | Uitkomst |
|---|---|
| Ford 2025 | kas hoogstens 12.332, uitgekeerd 2.989, verschil hoogstens +9.343; geen percentage, ook niet over de periode. 2022 is een bewezen tekort (hoogstens −2.589) |
| Iberdrola 2025 | kas hoogstens 3.536, uitgekeerd 4.292: bewezen tekort (hoogstens −756), geen percentage |
| Apple | 2026 is een bewezen overschot (minstens +33.945), net als 2022 en 2023. 2024 en 2025 (minstens −1.376 en −7.365) bewijzen geen van beide |

**Geconstrueerde proeven**

- Gecombineerde post voor aankoop en verkoop van eigen aandelen met saldo nul, 30 dividend en 80 kas: de inkoop is open en het verschil hoogstens +50, zonder bewezen overschot.
- Lege of ingekorte dividendlevering bij de echte koersen van Shell: AIMM weigert de verversing en houdt de vorige reeks. Als allereerste levering
  blijft de verandering met dividend open. De volledige reeks geeft 1,34765 EUR en +51,6%. Netflix houdt "geen dividend in deze periode".
- Onleesbaar dividendbedrag bij Shell: ook een eerste levering wordt geweigerd. Staat zo'n bestand al opgeslagen, dan blijft alleen de verandering met dividend
  open; +47,3%, koers / winst 16,3, kasrendement 6,0% en uitkeringsrendement 8,2% blijven staan.
- Sligro met de echte koersen en een nagebootste eerste levering. De koers zonder dividend blijft −5,7%:

  | Levering over één jaar | Met dividend |
  |---|---|
  | volledig: 0,10 en 0,30 EUR | −1,6% |
  | tweemaal 0,30 EUR, zonder 0,10 EUR | open, ook over 3, 5 en 10 jaar (zou +0,4% zijn) |
  | 0,10 en tweemaal 0,30 EUR | open |

- Koersreeks met 2 EUR dividend op de derde dag:

  | Koers | Levering | Met dividend |
  |---|---|---|
  | 20 → 18 | 0,50 en 1,50 EUR op dezelfde ex-datum | 0% |
  | 20 → 18 | alleen 1,75, alleen 0,50 of niets | open: niet bevestigd dat de reeks klopt |
  | 20 → 18 | zonder een van beide betalingen, als verversing | geweigerd; de vorige reeks blijft |
  | 20 → 18 → 20 → 18, tweemaal 2 EUR op verschillende ex-datums | de tweede dubbel, zonder de eerste | open, ook al klopt de verhouding op de eerste dag |
  | 20 → 16 → 14, geen gecorrigeerde koers bij 16 | volledig, 2 EUR | −20%, de uitkomst van (14 + 2) / 20 − 1 |
  | 20 → 16 → 14, geen gecorrigeerde koers op de eerste of laatste dag | volledig, 2 EUR | open: niet te toetsen |

**Bestaande uitkomsten gelijk.** Bij 32 ondernemingen zijn alle bestaande uitkomsten van Verdienkracht en Prijs gelijk aan die van de startversie `e8b6d22`,
op dezelfde bronbestanden. Alleen de versiekenmerken verschillen.

**Dividendreeks.** Bij 46 noteringen klopt het bedrag van EODHD met het oorspronkelijke bedrag en de splitsingen. Op de dag van een splitsing zelf
(4 dividenden) is de basis van het oorspronkelijke bedrag dubbelzinnig; AIMM aanvaardt dan beide lezingen.

**Waar koers en dividendreeks van elkaar afwijken.** EODHD verlaagt alle gecorrigeerde koersen vóór een ex-datum met dividend ÷ slotkoers van de dag ervoor.
AIMM toetst per begindag of de genoemde dividenden precies die verlaging geven, naar beide kanten. Bij 33 noteringen, vanaf elke begindag:

| Oorzaak | Omvang | Gevolg |
|---|---|---|
| Afronding: koers op vier decimalen, omgerekend dividend op vijf | verklaart bij 29 noteringen elke afwijking, en bij de andere vier elke afwijking buiten de dagen hieronder | geen; dit is de enige marge |
| Dividend in de koers op een andere dag dan in de reeks | Sampo 4,0% (1 en 23 april 2026), LVMH 1,4% (30 november en 1 december 2026) | open voor een begin op 14 en 1 koersdagen ertussen |
| Afwijkende correctie bij EODHD | Shell 0,09%, 9–11 november 2026 | open voor een begin op die drie dagen |
| Bestaande fout in de koerslijn | Air Liquide 9,1%, vóór 9 oktober 2019 | open over 10 jaar en alles (zie risico's) |

De verandering met dividend over 1, 3, 5 en 10 jaar en alles is bij alle noteringen gelijk aan die van de vorige, eenzijdige toets.

**Controles.** Backendtests: 255 geslaagd, 4 overgeslagen: de databasetests, want de proef draaide zonder testdatabase. De architectuurcontrole is groen. Typecontrole en opslagcontrole (34 leveringen) waren groen vóór de laatste wijzigingen in de dividendtoets en zijn daarna niet herhaald.
Nieuw is `backend/tests/test_uitkering.py`, voor fouten die anders stil blijven: een ontbrekende post die nul wordt, een grens die
te veel bewijst en een onvolledige of dubbele dividendreeks die als juist telt.

## Keuzes

- **`≈` bij het rendement.** De spec geeft Shell `≈ 8,4%`, maar zegt ook dat een geschatte kas alleen de vergelijking met de kas raakt. `≈` staat daarom
  bij het totaal als het aantal aandelen geen peildatum heeft, met die reden in de statusregel. Bij Netflix is de peildatum bekend en ontbreekt `≈`.
- **Amerikaans dividend is hoogstens.** `PaymentsOfDividends` kan ook dividend aan minderheidsaandeelhouders of preferente aandelen bevatten.
  Apple krijgt zo hoogstens 15.721 miljoen USD dividend en hoogstens 75% van de kas over 2026.
- **Dividend aan minderheidsaandeelhouders als eigen post.** Telt die in de financieringskasstroom los mee naast het totaal, zoals bij Iberdrola, dan bevat het totaal hem niet.
- **Saldo nul.** Een overige of gecombineerde post van nul bewijst niets: een betaling en een ontvangst kunnen erin wegvallen. Alleen de aard van een post sluit een uitkering uit.
- **Bekende nul als minimum.** Een gemelde inkoop van nul is een bekend bedrag en geeft bij open dividend "minstens 0". Daarom telt Netflix 2022 mee en blijft
  minstens 86% over 2022–2025 staan. Zonder dat jaar zou het minstens 92% over 2023–2025 zijn; de spec noemt beide.
- **Dekking van de dividendreeks.** Twee gescheiden vragen. Mist een verversing een eerdere betaling (minder betalingen op een ex-datum én samen een lager bedrag),
  dan blijft de vorige reeks staan; een ex-datum mag tot een maand verschuiven. Of de reeks klopt, volgt per periode uit de gecorrigeerde koers.
  Verklaren de genoemde dividenden die niet, te laag of te hoog, dan blijft de verandering met dividend open. Een afwijking die langer dan een maand duurt, houdt ook elk eerder begin open:
  een dubbele en een ontbrekende betaling kunnen elkaar daar opheffen. Een kortere afwijking raakt alleen een begin op die dagen. Betalingen op dezelfde ex-datum tellen elk mee.
- **Kas met alleen een bovengrens.** De grens bewijst geen positieve kas. Het percentage blijft dan open; het verschil en de bedragen blijven staan (Ford, Iberdrola).
- **Grenzen die elkaar tegenwerken.** Bij Alphabet 2025 hebben kas en dividend elk alleen een bovengrens. De verhouding is open; het verschil is hoogstens
  de kas min de inkoop die vaststaat.

## Resterende risico's

- Bij Airbus, Heineken, LVMH en Sligro blijft de inkoop open: zij kan volgens het verslag in een gecombineerde of andere financieringspost zitten.
- **Bestaande fout in de koerslijn van Air Liquide (07a), niet door deze stap.** EODHD dateert de bonusaandelen van 2019 (11 voor 10) op 7 oktober, maar de koers daalt pas op
  9 oktober. AIMM ziet de splitsing daardoor als al verwerkt en houdt oudere koersen 10% te hoog. De verandering over 10 jaar en alles is te laag. Met dividend staat die nu open.
  Een eenvoudig herstel hoort bij de beslissing over splitsingen in `koersreeks.py`.
- Is op de ex-datum zelf de gecorrigeerde koers nog niet bijgewerkt en ontbreekt het dividend ook in de reeks, dan merkt AIMM dat pas bij de volgende verversing.
- Noemt de reeks een dividend al voordat EODHD de oudere koersen heeft verlaagd, of andersom, dan staat de verandering met dividend tot de volgende bijgewerkte levering open.
- Heffen een ontbrekende en een dubbele betaling elkaar binnen een maand op, als hetzelfde deel van de koers, dan merkt AIMM dat niet. Het verschil in de uitkomst is dan klein.
- Trekt EODHD een eerder dividend terecht in, dan blijft AIMM de nieuwe levering weigeren. De verandering met dividend wordt dan open, met een melding.
- De gecorrigeerde koers en de dividendreeks komen beide van EODHD; ontbreekt een dividend in allebei, dan merkt AIMM dat niet.
- Het dividend per aandeel komt alleen van EODHD. De spec bevestigde één bedrag onafhankelijk.
- Een mislukte dividendopvraag is niet in de browser nagespeeld.

<!-- promptmanager-loop-run-trace run=726 -->
## Runspoor AIMM #131

Dit runspoor vat het opgeslagen bewijs van AIMM #131 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #131
- Keten: `Implementation`
- Branch: `delivery/run-726-07e-uitkering-in-de-prijs` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `47d2ed931438`, spec `35027d1b3593`

### Release

- Releasecommit: `ea07dcb9e6e1`
- Mergecommit: `d7ba8c96f865`
- Gedeployde commit: `d7ba8c96f865`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `47d2ed931438`, spec `35027d1b3593`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `47d2ed931438`, spec `35027d1b3593`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `47d2ed931438`, spec `35027d1b3593`
- Eerdere controlerondes: 4

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `802b76034d5c`, spec `35027d1b3593`, bevindingen: 4
  - hoog: De nulregel negeert iedere financieringspost met saldo nul, waardoor bijvoorbeeld een gecombineerde aankoop en verkoop van eigen aandelen van elk 100 miljoen bij 30 miljoen dividend en 80 miljoen kas ten onrechte een bewezen overschot van 50 miljoen oplevert terwijl er werkelijk een tekort van 50 m…
  - hoog: Een lege of ingekorte succesvolle dividendlevering mag een eerder volledige reeks vervangen en krijgt de ophaaldatum als bewijs van dekking, waardoor een nagebootste lege verversing bij de werkelijke Shell-koersen de bekende 1,34765 EUR dividend en +51,6% vervangt door ‘geen dividend in deze period…
  - hoog: Bij een onbewezen positieve kas toont AIMM toch een percentage met de toevoeging ‘als die positief is’, zoals minstens 24,2% bij Ford 2025 en minstens 121,4% bij Iberdrola 2025, terwijl de geaccepteerde grensregel de verhouding bij een onzekere positieve noemer uitdrukkelijk open laat en alleen het…
  - hoog: Rapportage bepaalt opnieuw welke verschillen een tekort bewijzen en noemt iedere overige grens onbewezen, waardoor Apple 2026 met minstens 33.945 miljoen USD overschot onder de legenda ‘geen bewezen overschot of tekort’ valt, in strijd met zowel de betekenis van de ondergrens als ‘Eén eigenaar per …
  - Tegelijk met de controles (item #12536): controles green in 53 s, review in 100 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `7cfe373e365b`, spec `35027d1b3593`, bevindingen: 2
  - hoog: De verversingscontrole telt unieke ex-datums en de koerscontrole accepteert elke betaling op die datum, waardoor in een gereproduceerde levering met een regulier dividend van 0,50 EUR en een bijzonder dividend van 1,50 EUR op dezelfde ex-datum het wegvallen van het bijzondere dividend ongemerkt het…
  - middel: Bij een ontbrekende gecorrigeerde dagkoers meldt AIMM ten onrechte dat de gecorrigeerde koers een ontbrekend dividend aanwijst, ook in een gereproduceerd geval waarin de volledige betaling van 2 EUR op de genoemde ex-datum aanwezig is, waardoor de belegger een onjuiste verklaring krijgt voor het op…
  - Tegelijk met de controles (item #12543): controles green in 62 s, review in 65 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `7040f7e38847`, spec `35027d1b3593`, bevindingen: 3
  - hoog: Bij een eerste levering accepteert de marge van 15% een ontbrekend regulier dividend van 0,25 EUR naast een bijzonder dividend van 1,75 EUR op dezelfde ex-datum, waardoor de gereproduceerde koersdaling van 20 naar 18 EUR een rendement van −1,25% toont terwijl de volledige uitkering het verlies comp…
  - middel: Bij een ontbrekende gecorrigeerde koers vlak vóór de ex-datum gebruikt de controle een oudere slotkoers voor de dividendberekening, waardoor bij een koersverloop van 20 via 16 naar 14 EUR en een volledig geleverd dividend van 2 EUR de belegger opnieuw ten onrechte leest dat de dividendreeks onvolle…
  - hoog: Zonder eerdere levering slaat de gewijzigde verversingscontrole het lezen van de dividendbron over, waardoor een gereproduceerde EODHD-regel met een ontbrekend bedrag de controle passeert en vervolgens de volledige berekening van Prijs afbreekt, zodat ook de beschikbare koersverandering en waarderi…
  - Tegelijk met de controles (item #12550): controles green in 62 s, review in 55 s
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `28a261aa1cde`, spec `35027d1b3593`, bevindingen: 1
  - hoog: De nieuwe controle over de hele periode laat een dubbele betaling een ontbrekende betaling op een andere ex-datum verhullen, waardoor een nagebootste eerste levering van Sligro met het interimdividend van 0,30 EUR tweemaal en zonder het slotdividend van 0,10 EUR bij de werkelijke koersen een winst …
  - Tegelijk met de controles (item #12557): controles green in 62 s, review in 166 s
- Reviewronde 5: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `47d2ed931438`, spec `35027d1b3593`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #12564): controles green in 61 s, review in 78 s

### Acceptatieproeven

- Versie `ea07dcb9e6e1`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-23 13:11:59: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
