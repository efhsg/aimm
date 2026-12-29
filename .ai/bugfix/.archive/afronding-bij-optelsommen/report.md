# Afgeronde bedragen tellen op het scherm niet op tot hun som

## Symptoom en bronproef

AIMM rondt elk bedrag apart af voor weergave. Een som van afgeronde bedragen is dan niet altijd het
afgeronde totaal. De belegger telt de getoonde getallen op en komt 1 of 2 in het laatste cijfer anders
uit dan de som die ernaast staat. De opgeslagen bedragen sluiten wel; de tabellen onder *Bekijk
bedragen* tonen ze volledig.

Twee kaarten melden het verschil al, elk met eigen code: de rendementskaart en, sinds AIMM #282, de
[winststroom](../winststroom-afronding-en-nulpost/report.md). Dat zijn herstellingen per
kaart. De oorzaak zit op één plek: elke kaart rondt zelf af en telt zelf op.

**Gemeten op 28 december 2026** in de live app, op de twaalf aandelen, met dezelfde afronding als
het scherm.

| Kaart | Optelsom | Sluit niet | Van |
|---|---|---:|---:|
| Waardoor verschilt de kas van de winst? | groepswinst + verschil = operationele kasstroom | 0 | 21 perioden |
| | de genummerde posten = operationele kas min winst | 4 | 19 perioden |
| | per jaar: plussen + minnen = saldo | 9 | 114 jaarkolommen |
| | nieuwste jaar: posten naast de kolom = saldo | 8 | 19 perioden |
| Wat blijft over? | kasstroom − investeringen = vrije kasstroom | 4 | 58 jaren |
| Waar ging de operationele kasstroom heen? | de delen samen 100% | 4 | 11 perioden |
| Waardoor verschilt de groepswinst van het bedrijfsresultaat? | de stroom, door de bouwer geteld | 20 | 153 jaren |

Echte gevallen:

- ASML, 5 jaar, kasbrug: +13.592 − 6.904 + 5.419 − 3.080 + 2.004 + 3.522 is 14.553. Eronder staat
  *Operationele kas min winst +14.552*. Op het scherm bekeken.
- Shell, 5 jaar, *Waar ging de operationele kasstroom heen?*: 47%, 39%, 10% en 5% is samen 101.
  Op het scherm gezien.
- Netflix 2025, kasbrug: de posten naast de kolom wijken 2 miljoen af van het saldo.
- Bij de kasbrug speelt het bij Ahold Delhaize, Netflix, ASML en Genuine Parts. Shell, Alphabet,
  Nike, Disney, Micron en TotalEnergies sluiten daar overal.

De balk van 100 is nagebouwd uit de opgeslagen totalen. Bij Shell geeft dat de getallen van het
scherm; Disney en Alphabet komen in die telling op 99 en zijn niet op het scherm bekeken.

**Inventaris van de code**, door lezen en zonder de app te draaien: 32 plaatsen tonen apart
afgeronde getallen samen met hun som of verschil, naast de twee die het al melden. Negentien staan op
**Verdienkracht**, vijf op **Prijs** en acht in de waardering. Geen daarvan meldt een
afrondingsverschil. De functie `afrondingsverschil` in
[notatie.ts](../../../../frontend/app/verdienkracht/notatie.ts) rekent alleen in tienden en past dus
niet bij getallen met twee of meer decimalen.

Een tweede oorzaak is mogelijk bij de kasbrug. De bronstaat mag daar zelf binnen de afrondmarge van
het verslag afwijken ([kasbrug.py](../../../../backend/aimm/normalisatie/ondernemingen/kasbrug.py)).
Dan sluiten ook de onafgeronde bedragen niet precies. Dat is geen afronding van AIMM en is niet
gemeten.

## Gewenst gedrag

Eén regel en één gedeelde oplossing, in plaats van een herstel per kaart.

- **De regel.** Staan apart afgeronde getallen samen met hun som of verschil in één beeld, lijst of
  zin, en tellen de getoonde getallen niet op tot het getoonde totaal, dan zegt de kaart dat en
  noemt zij het verschil. De regel staat één keer in [design.md](../../../../docs/ontwerp/design.md),
  bij *Afronding*, en niet meer per vorm.
- **Eén plek die het bepaalt.** Eén gedeelde functie vergelijkt de getoonde getallen met het
  getoonde totaal, in de precisie waarin zij op het scherm staan. Zij werkt voor bedragen,
  percentages en procentpunten.
- **Hooguit één melding per kaart**, met het grootste verschil, in dezelfde zin op elke kaart.
  Geen melding per jaarkolom of per post.
- **Geen bedrag verandert** om een som te laten kloppen, en er komen geen decimalen bij. Hetzelfde
  bedrag blijft gelijk in beeld, tabel en cijferpakket.
- **De tekstvorm en het cijferpakket** krijgen dezelfde melding, zodat een specialist in de dialoog
  haar ook leest.
- **Alleen afronding heet afronding.** Sluiten de onafgeronde bedragen zelf niet aan, dan noemt de
  kaart dat een verschil in de bron en niet een afrondingsverschil.
- **De herstellingen per kaart verdwijnen.** De rendementskaart en de winststroom gebruiken de
  gedeelde oplossing en houden geen eigen berekening of eigen zin. Wat de belegger daar leest, blijft
  gelijk.

**Bereik.** De kaarten waar de getallen en hun som bij elkaar staan en hooguit één decimaal hebben:
de kasbrug, *Wat blijft over?*, *Waar ging de operationele kasstroom heen?*, de winststroom, de
rendementskaart, *Investeert het bedrijf meer dan vervanging vraagt?*, *Hoeveel blijft over van elke
100 omzet?* en op **Prijs** het uitkeringsrendement en *Draagt de kas de uitkering?* De bouwer
meldt per kaart wat hij vond.

**Buiten dit herstel**, met de reden:

- Tabellen in de waardering met twee tot zes decimalen. Het verschil is daar hooguit 0,0001 en de
  kaart toont de onafgeronde uitkomst al.
- Jaren die samen een periodetotaal vormen dat elders op de kaart staat.
- Een gemiddelde en een vermenigvuldiging, zoals rendement = marge × omloop.
- De tegels bovenaan met een verschil in procentpunt. Een melding past daar niet; de kaart eronder
  draagt haar.

Er komt geen automatische controle bij die een nieuwe kaart dwingt. De regel in `design.md` en de
gedeelde functie moeten het doen. Dat is een bekende grens.

## Acceptatie

1. Open ASML op **Verdienkracht**, 5 jaar, bij *Waardoor verschilt de kas van de winst?* Onder de
   posten staat één melding met het verschil van 1 miljoen EUR. De bedragen zijn ongewijzigd.
2. Open Shell, 5 jaar. De kasbrug heeft geen melding. Bij *Waar ging de operationele kasstroom
   heen?* staat dat de delen door afronding samen 101 zijn.
3. Open ASML, kies 2025 in de winststroom. De melding van 1 miljoen EUR staat er nog, in dezelfde
   zin als bij de kasbrug.
4. Open de rendementskaart van een onderneming waar zij nu een afrondingsverschil meldt. De
   melding en het verschil zijn gelijk gebleven.
5. Open *Cijferpakket bekijken* bij ASML. De melding van de kasbrug staat er ook.
6. De bouwer telt voor alle aandelen in de app en beide perioden per kaart hoeveel sommen niet
   sluiten en hoeveel meldingen er staan. Die aantallen zijn gelijk, en zij sluiten aan op de tabel
   hierboven of het verslag verklaart het verschil.
7. In de code staat geen eigen afrondingsberekening of eigen zin meer in `rendement.tsx` en
   `winstbrug.tsx`.

## Reparatie

**Oorzaak.** Elke kaart rondde zelf af en telde zelf op, of telde niet. Alleen de rendementskaart en de
winststroom vergeleken de getoonde getallen met hun som, elk met een eigen zin.

**Herstel.** [optelsom.tsx](../../../../frontend/app/verdienkracht/optelsom.tsx) is de enige plek die
vergelijkt en de zin schrijft. Een kaart geeft haar sommen onafgerond op; de functie rondt af zoals het
scherm en meldt één keer het grootste verschil per eenheid. Sluiten de onafgeronde getallen zelf niet,
dan heet het een verschil in de bron. `afrondingsverschil` en beide eigen zinnen zijn weg. De regel
staat één keer in [design.md](../../../../docs/ontwerp/design.md), bij *Afronding*. Scherm en tekstvorm
gebruiken dezelfde componenten, dus het cijferpakket volgt vanzelf. Geen bedrag is gewijzigd.

**Telling.** Op 29 december 2026, op de opgeslagen uitkomsten van de twaalf aandelen in de live app, over
5 en 10 jaar. Een los script telde de sommen exact na met decimale getallen. De echte componenten zijn
met dezelfde gegevens weergegeven, als scherm en als tekst.

| Kaart | Som | Sluit niet | Van |
|---|---|---:|---:|
| Kasbrug | groepswinst + verschil = kas | 0 | 21 |
| | posten = verschil | 4 | 19 |
| | per jaar: plussen + minnen | 9 | 114 |
| | nieuwste jaar: posten = saldo | 8 | 19 |
| | nieuwste jaar: posten = plussen, posten = minnen | 7 | 38 |
| Wat blijft over? (nieuwste jaar) | kasstroom − investeringen | 2 | 22 |
| | tot kas na leases en rente | 0 | 20 |
| Waar ging de kasstroom heen? | delen = 100% | 4 | 19 |
| Winststroom | per boekjaar, 10 jaar | 16 | 82 |
| Rendement | bijdragen, en begin + verandering | 7 | 30 |
| Hoeveel blijft over van elke 100 omzet? | kosten + marge = 100 | 12 | 77 |
| Meer dan vervanging? | per jaar en gemiddeld | 0 | 37 |
| Uitkeringsrendement | dividend + inkoop | 3 | 8 |
| Draagt de kas de uitkering? | kas − uitkering | 3 | 49 |

Een kaart met een som die niet sluit, heeft precies één melding, met het grootste verschil; een kaart
zonder zo'n som heeft er geen. Het zijn er: kasbrug 4 en 4 (5 en 10 jaar), winst en kas 3 en 3, marge 4 en
5, rendement 2 en 3, uitkeringsrendement 3 en uitkeringskaart 3. De winststroom meldt per gekozen jaar: 10 van de
50 jaren bij 5 jaar en 16 van de 82 bij 10 jaar. De tekstvorm heeft overal dezelfde melding, behalve de
winststroom: daar staan de bedragen onafgerond en sluiten ze.

Verschil met de tabel in *Symptoom*: de kasbrug en de balk van 100 hebben dezelfde aantallen. *Wat blijft over?*
telde daar alle boekjaren; de kaart toont de som alleen voor het nieuwste jaar. De winststroom telde daar 153
jaren van negentien ondernemingen, hier de twaalf in de app. Disney en Alphabet (10 jaar) staan ook in de
weergegeven kaart op 99%.

**Bevindingen.**

- Bij Ahold Delhaize ligt het verschil van 1 miljoen EUR in de kasbrug aan de bron: over 2025 tellen de
  onafgeronde posten op tot 4.726 en is het verschil tussen kas en winst 4.725. De kaart zegt dat nu.
- De 36 weergaven van rendement en winststroom die al een melding gaven, gaven met de vorige en de nieuwe
  code letterlijk dezelfde tekst.

**Andere publicaties.** Dezelfde telling op 36 leveringen uit de gedeelde broncache, opnieuw geanalyseerd met deze
code, geeft hetzelfde beeld: elke kaart met een som die niet sluit heeft één juiste melding, andere kaarten geen. Voor de twee
kaarten op Prijs zijn alleen de twaalf aandelen in de app geteld; de broncache bevat geen koersen.

**Browserproef** in de eigen omgeving, 5 jaar, met leveringen uit de broncache: ASML toont de melding van
1 miljoen EUR bij de kasbrug en bij 2025 in de winststroom, met ongewijzigde bedragen (+13.592 tot +14.552), en in het
cijferpakket. Shell heeft geen melding bij de kasbrug en “het verschil is 1 procentpunt; de delen zijn samen
101%” onder de balk. Typecontrole en architectuurcontrole zijn groen.

**Keuzes en grenzen.**

- De toevoeging “de delen zijn samen 101%” staat alleen bij de balk, omdat het totaal van 100 daar zelf niet
  in beeld staat. De rest van de zin is overal gelijk.
- Eén kaart kan bedragen en percentages hebben. Eén zin noemt dan het grootste verschil van elk.
- Sluiten de getoonde getallen wel maar de onafgeronde niet, dan staat er niets. Dat komt één keer voor: bij Ahold
  Delhaize, 0,001 per 100 omzet.
- Bij de kasbrug tellen de losse posten van oudere jaren niet mee in de keuze; op het scherm staan die alleen in
  een tooltip, maar het cijferpakket noemt ze. In de live gegevens had elke kaart met zo'n verschil al een
  melding die minstens even groot was.
- Er is geen automatische test bijgekomen.

### Herstel van R1-F1 en R1-F2

**Oorzaak.** De melding hing aan wat het scherm op dat moment groot in beeld had, niet aan alles wat de belegger of de
specialist kan natellen. Bij de winststroom stond zij alleen in het onderdeel voor het gekozen jaar, dat de tekstvorm niet
gebruikt. Bij de kasbrug telden alleen de losse posten van het nieuwste jaar mee, terwijl de tekstvorm die van elk jaar noemt.

**Herstel.** Dit vervangt hierboven de uitzondering voor de winststroom in de tekstvorm en de grens voor oudere jaren in de kasbrug.

- **Winststroom.** De tekstvorm toont de bedragen volledig en die sluiten. Daarom staat er eerst dat het scherm ze per
  boekjaar afrondt, en dan dezelfde zin met het verschil per jaar. Scherm en tekst gebruiken dezelfde som. ASML, 5 jaar:
  0,6 (2021), 0,8 (2022) en 1 miljoen EUR (2024–2025). Genuine Parts: onder meer 0,1 miljoen USD (2025).
- **Kasbrug.** De posten van elk getoond jaar tellen mee, tegen het saldo, de plussen en de minnen. Dat geldt ook op het
  scherm: daar staan de posten van oudere jaren bij aanwijzen. Zo blijft de melding in beide vormen gelijk.

**Bewijs.** De echte componenten, met de opgeslagen uitkomsten van de twaalf aandelen in de live app, over 5 en 10 jaar.

| Proef | Uitkomst |
|---|---|
| Winststroom, melding per jaar op het scherm en in de tekst | 26 en 26, elk met hetzelfde bedrag |
| Kasbrug, alle sommen nageteld uit de tekst van het cijferpakket | 4 en 4 kaarten sluiten niet (5 en 10 jaar); elk heeft één melding met het grootste verschil |
| ASML 2023 in de kasbrug | de posten wijken 1 miljoen EUR af; de melding noemt 1 |
| Kasbrug over elk paar boekjaren als eigen periode, met echte bedragen | 89 perioden sluiten niet, alle met de juiste melding; bij 12 zit het grootste verschil alleen bij de posten van het oudere jaar |
| Overige kaarten van Verdienkracht en Prijs | tekst en scherm hebben dezelfde melding, of beide geen |

Op de kaarten binnen het bereik is geen som gevonden die niet sluit zonder melding. De aantallen meldingen per kaart zijn gelijk aan die in de telling
hierboven. De typecontrole is groen. Voor dit herstel is geen nieuwe browserproef gedaan; de tekst komt uit dezelfde functie als het
cijferpakket.

### Samenvoegen met `main` (77293ce)

`main` bracht het herstel van het kasrendement zonder schattingsteken. Het enige conflict stond in de meldingen van de tegel
*Uitkeringsrendement* in [uitkering.tsx](../../../../frontend/app/uitkering.tsx). Beide kanten zijn behouden: de reden bij `≈` staat er
alleen als het rendement een waarde heeft, zoals op `main`, en daarna volgt de melding van dit herstel.

De typecontrole is groen. De samengevoegde tegel is weergegeven met vier bedachte gevallen: geschat en niet sluitend geeft beide
meldingen, alleen geschat of alleen niet sluitend geeft die ene, en een open rendement geeft geen van beide. De tellingen hierboven zijn
na de merge niet opnieuw gedaan, en de backendtests zijn in deze stap niet gedraaid.

<!-- promptmanager-loop-run-trace run=881 -->
### Runspoor AIMM #286

Dit runspoor vat het opgeslagen bewijs van AIMM #286 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #286
- Keten: `Bugfix`
- Branch: `delivery/run-881-afronding-bij-optelsommen` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `476279260921`, spec `1996ca0b28dc`

#### Release

- Automatisch geaccepteerd op 2026-12-29 01:09:59 na een positieve acceptatieproef (item #15058).
- Releasecommit: `4f5754a9b5a7`
- Mergecommit: `4ae2b98d47e9`
- Gedeployde commit: `4ae2b98d47e9`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `476279260921`, spec `1996ca0b28dc`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `476279260921`, spec `1996ca0b28dc`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `476279260921`, spec `1996ca0b28dc`
- Eerdere controlerondes: 1

#### Hoofdbranch

- Hoofdbranch `dd7a550da112` samengevoegd vóór de review: merge `ca1cbffe459e`
- Controles op het samengevoegde resultaat (item #15035): uitkomst green
- Conflict met hoofdbranch `77293ce1112a` vóór de review in `frontend/app/uitkering.tsx`
- Hoofdbranch `4432e0172902` samengevoegd vóór de review: merge `eb6be6e30b9a`
- Controles op het samengevoegde resultaat (item #15053): uitkomst green
- Hoofdbranch `87bb0d885b39` samengevoegd na de acceptatie: merge `4f5754a9b5a7`
- Controles op het samengevoegde resultaat (item #15062): overgenomen van item #15053, de hoofdbranch bracht alleen Markdown

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `acfc88d88d92`, spec `1996ca0b28dc`, bevindingen: 2
  - hoog: Met de opgeslagen cijfers van ASML 2025 en Genuine Parts 2025 bevestigde ik dat alleen de schermweergave de afrondingsmelding geeft, waardoor de specialist in de tekstvorm en het cijferpakket de verklaring voor het verschil van respectievelijk 1 miljoen EUR en 0,1 miljoen USD mist.
  - middel: Het cijferpakket toont de afgeronde posten van alle jaren maar de vergelijking met hun saldo en subtotalen gebeurt alleen voor het nieuwste jaar, waardoor onder meer het verschil van 1 miljoen EUR bij ASML 2023 buiten de berekening blijft, al dekt een andere som in de onderzochte gegevens hetzelfde…
  - Tegelijk met de controles (item #15035): controles green in 479 s, review in 121 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `476279260921`, spec `1996ca0b28dc`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #15053): controles green in 231 s, review in 69 s

#### Acceptatieproeven

- Versie `eb6be6e30b9a`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
