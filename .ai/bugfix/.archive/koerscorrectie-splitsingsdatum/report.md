# Koerscorrectie bij een afwijkende splitsingsdatum

## Symptoom

Bij Air Liquide Parijs (AI.PA, FR0000120073) geeft Prijs op 22 december 2026 over tien jaar
+156,5% zonder dividend. De vergelijkbare koersen geven +182,2%. Met dividend blijft de
verandering ten onrechte open. Ook Alles begint met een 10% te hoge koers.
Zie de [proef van 07e](../../../features/.archive/07e-uitkering-in-de-prijs/implementation/report.md).

## Oorzaak

[Normalisatie](../../../../backend/aimm/normalisatie/koersreeks.py) beoordeelt de twee koersen
rond de gemelde splitsingsdatum. EODHD meldt 11 voor 10 op 7 oktober 2019. Daar verandert
de verhouding tussen slotkoers en gecorrigeerde koers nauwelijks. AIMM concludeert dat de
oude koersen al zijn aangepast. De reeks verandert echter twee handelsdagen later van basis.
[Air Liquide](https://www.airliquide.com/sites/airliquide.com/files/2019/11/22/interaction-magazine-november-2019-en.pdf#page=9)
bevestigt de toekenning op 9 oktober van één aandeel per tien bestaande.

Bronproef op 23 december 2026, versie a01c9db. EODHD voor AI.PA, bedragen in EUR.

| Oktober 2019 | Slotkoers | Gecorrigeerd | Slotkoers gedeeld door gecorrigeerd |
|---|---:|---:|---:|
| 4 | 127,0001 | 75,7910 | 1,675662 |
| 7 | 128,7000 | 76,8055 | 1,675661 |
| 8 | 126,5551 | 75,5254 | 1,675663 |
| 9 | 116,2000 | 76,2804 | 1,523327 |

De verhouding verandert met factor 1,10 van 8 op 9 oktober. Ook de slotkoers past daarbij.
Er is daar geen dividend. Met de drie latere toekenningen van 11 voor 10 is 8 oktober
126,5551 / 1,1⁴ = 86,4388 en 9 oktober 116,20 / 1,1³ = 87,3028.

Bij 33 noteringen uit de aandelenlijst en broncache vielen 123 gemelde splitsingen binnen
de geleverde koersreeksen. Alleen bij AI.PA vond ik binnen tien handelsdagen voor of na de
gemelde overgang een andere correctiesprong die bij de factor past. Dat is een verkenning,
geen voorgeschreven zoektermijn. Een onzekere uitkomst op de datum zelf, zoals bij ASML
op 26 november 2012, bewijst geen verschoven overgang.

## Gewenst gedrag

Breng de koers op de basis van het laatste aandeel. Gebruik één generieke beslissing
voor EU en VS op basis van de beschikbare bronnen. Behoud de gemelde gebeurtenis en maak
herleidbaar welke koersen voor de omrekening zijn gebruikt. Corrigeer precies eenmaal,
ook als de koersreeks al aangepast is. Een koersbeweging alleen bewijst geen splitsing.
Laat bij tegenstrijdig bewijs alleen de betrokken vergelijking open met de reden.

Controleer de doorwerking op koersverloop met en zonder dividend en historische waarderingen
per aandeel. Behoud bruikbare historie, de laatste koers en Verdienkracht. Werk eerder
opgeslagen uitkomsten bij zonder opnieuw te hoeven ophalen. Stop zodra de gegevens betrouwbaar
genoeg zijn voor het oordeel over kwaliteit en prijs. Geen uitzonderingen per aandeel.

## Acceptatie

1. Open Prijs voor Air Liquide Parijs. Met de reeks tot 22 december 2026 staat de slotkoers
   op 184,06 EUR. Bij 10 jaar is de koers van 22 december 2016 circa 65,2278 in plaats van
   71,7506. De verandering is +182,2% zonder en +217,4% met dividend, zonder herbelegging.
   Bij Alles vanaf 17 juni 2002 is het +585,7% zonder dividend. Controleer in de onderbouwing
   de overgang van 8 op 9 oktober. Bij een latere koers geldt de vergelijking op dezelfde
   vastgelegde peildatum in de Loop.
2. De perioden van 1, 3 en 5 jaar blijven op die peildatum zonder dividend respectievelijk
   +26,5%, +25,6% en +63,0%. Controleer dat de uitkomsten met dividend ook gelijk blijven.
3. Vergelijk voor en na met dezelfde vastgelegde invoer van de beschikbare EU- en VS-noteringen.
   Meld de dekking, andere getroffen aandelen en het effect van verschillen. Controleer ook een
   reeds verwerkte splitsing en een onzekere overgang. Hergebruik het bewijs uit de bronproef.

## Reparatie

**Oorzaak.** De gemelde datum gold overal als de dag waarop de koersreeks van basis verandert. Zonder sprong op
die dag gold de splitsing als al verwerkt, ook als de sprong later kwam.

**Herstel.** `overgangen` in [koersreeks.py](../../../../backend/aimm/normalisatie/koersreeks.py) bepaalt eenmaal per
splitsing de eerste koersdag op de nieuwe basis. Koersverloop, dividend, historie en analyse gebruiken die `datum`;
wijkt de melding af, dan blijft zij bewaard als `gemeld`.

- Een splitsing die op de gemelde datum niet zichtbaar is, verschuift alleen naar een dag binnen 31 dagen waarop de
  correctie van EODHD tot op de afronding met de factor verandert, zonder dividend of andere splitsing. De bestaande toets
  beslist daarna of ook de koers past. Zo niet, dan begint de lijn bij die overgang, met de reden.
- Eén overgang onderbouwt één omrekening. Passen meer sprongen bij een melding of meer meldingen bij een koersdag,
  dan begint de lijn daar, met de reden. Een letterlijk herhaalde bronregel telt eenmaal.
- `PRIJSVERSIE` 18 werkt opgeslagen uitkomsten bij. De tabel onder de koersgrafiek toont beide datums en de gebruikte koersen.

**Bewijs**, 23 december 2026, met koersen tot en met 22 december. Voor (965b214) en na rekenen op dezelfde eenmalig
vastgelegde invoer.

| Air Liquide Parijs | Begin voor | Begin na | Zonder dividend voor → na | Met dividend voor → na |
|---|---:|---:|---|---|
| Alles, vanaf 17 juni 2002 | 29,5286 | 26,8441 | +523,3% → +585,7% | open → +729,3% |
| 10 jaar | 71,7506 | 65,2278 | +156,5% → +182,2% | open → +217,4% |
| 5 jaar | 112,9527 | gelijk | +63,0% | +75,0% |
| 3 jaar | 146,5785 | gelijk | +25,6% | +31,7% |
| 1 jaar | 145,4545 | gelijk | +26,5% | +28,9% |

- **Scherm.** Alle vijf perioden tonen deze waarden. De onderbouwing toont 8 oktober 2019 126,5551 → 86,4388 en
  9 oktober 116,20 → 87,3028, met de melding van 7 oktober.
- **Dekking.** 33 noteringen (18 EU en Londen, 15 VS), de volledige uitkomst van Prijs inclusief historische waarderingen. Alleen AI.PA
  verschilt, en daar alleen het koersverloop en de splitsingsdatum. De andere 32 zijn gelijk.
- **Al verwerkt en onzeker.** Ahold Delhaize 2007, 2014 en 2016 en ASML 2007 blijven verwerkt; ASML 26 november 2012 blijft onzeker.
- **Kunstmatig verschoven meldingen** (2 en 7 dagen eerder en later) op de echte reeksen: 201 van 208 komen op de juiste
  koersdag uit. De overige 7 betreffen Heineken 2001 en TotalEnergies 2006, waar de overgang op een ex-dividenddag valt.
- **Dubbele melding bij AI.PA.** Dezelfde regel tweemaal geeft 65,2278. Met een tweede melding op 8 oktober begint de lijn op
  9 oktober 2019, met de reden. De perioden van 1, 3 en 5 jaar blijven gelijk.
- **Bijwerken.** Na een herstart stonden alle 32 opgeslagen uitkomsten op versie 18; bij de drie nagekeken aandelen was de ophaaltijd ongewijzigd.
- **Controles.** 261 backendtests, typecontrole, architectuur en opslagcontrole (35 leveringen) zijn groen. Eén nieuwe test
  met twee gevallen bewaakt de verschoven overgang en de dubbele melding.

**Grenzen.** Valt een verschoven overgang samen met een dividend, dan herkent AIMM haar niet. Bij een factor boven circa 1,2
begint de lijn dan meestal later, met de reden; bij een kleinere factor kan de lijn onopgemerkt afwijken, al toetst AIMM de verandering
met dividend apart. Dit kwam in de 33 reeksen niet voor. Is een gemelde splitsing aan het eind van de reeks nog niet
zichtbaar, dan geldt zij als verwerkt tot de overgang in de koersen staat.

### Herstel R1-F1: tweede melding op de overgangsdag zelf

**Gevolg.** Met een tweede melding van 11 voor 10 op 9 oktober bleef de koerslijn goed, maar rekende AIMM een oudere winst
per aandeel tweemaal om. De belegger zag dan een te lage historische verdienste en een te hoge koers / winst.

**Oorzaak.** De zoekregel sloeg een sprong over zodra een andere melding die dag al noemde. Juist die sprong was betwist.
De melding van 7 oktober gold daardoor als al verwerkt in de koers, maar telde nog wel mee voor de winst.

**Herstel.** In `overgangen` telt de zichtbare overgang van een andere melding met dezelfde factor nu als passend, ook op een
ex-dividenddag. Beide meldingen zijn dan `meerduidig`. De omrekening van de jaarwinst voor de laatste twaalf maanden in
[historie.py](../../../../backend/aimm/normalisatie/historie.py) keek niet naar die status en blijft nu ook open.

**Bewijs**, 23 december 2026, vóór (f2c7461) en na dit herstel, met de echte koersen van AI.PA. De winst van 11 EUR over
2018 en het tussentijdse bericht zijn proefinvoer.

| Extra melding 11 voor 10 | Winst 11 voor → na | Omrekeningen in twaalf maanden voor → na | Begin koerslijn na |
|---|---|---|---|
| geen, of 7 oktober herhaald | 10 → 10 | 1 → 1 | 17 juni 2002 |
| 8 of 11 oktober | open → open | 2 → open | 9 oktober 2019 |
| 9 oktober, ook met dividend die dag | 9,09 → open | 2 → open | 9 oktober 2019 |

- De volledige uitkomst van Prijs is voor en na gelijk bij de 32 aandelen in de testomgeving. SHEL.LSE deed in deze herhaling niet mee.
- 262 backendtests, typecontrole, architectuur en opslagcontrole (35 leveringen) zijn groen. De bestaande test kreeg dit geval erbij.

**Grens.** Een dubbele melding die meer dan 31 dagen van de overgang ligt of een andere factor noemt, herkent AIMM niet als dubbel.

<!-- promptmanager-loop-run-trace run=728 -->
### Runspoor AIMM #133

Dit runspoor vat het opgeslagen bewijs van AIMM #133 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #133
- Keten: `Bugfix`
- Branch: `delivery/run-728-koerscorrectie-splitsingsdatum` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `1639d9fdd1b2`, spec `f8bf3a6d8b2d`

#### Release

- Releasecommit: `f22f3b764dcf`
- Mergecommit: `204f155088c1`
- Gedeployde commit: `204f155088c1`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `1639d9fdd1b2`, spec `f8bf3a6d8b2d`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `1639d9fdd1b2`, spec `f8bf3a6d8b2d`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `1639d9fdd1b2`, spec `f8bf3a6d8b2d`
- Eerdere controlerondes: 1

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `e93d97282370`, spec `f8bf3a6d8b2d`, bevindingen: 3
  - hoog: Bij een tweede melding van 11 voor 10 op de werkelijke overgangsdag 9 oktober naast die van 7 oktober sluit 'bezet' de gedeelde sprong uit van de ambiguïteitscontrole, waardoor de historische winst per aandeel in mijn proef met de echte AI.PA-koersen tweemaal wordt omgerekend van 11 naar 9,09 in pl…
  - hoog: Bij twee passende correctiesprongen waarvan één op de gemelde datum valt, slaat de vroege terugkeer de gevraagde controle op meerduidigheid over, waardoor mijn proef met slotkoersen 121, 110, 110 en 100 en een constante gecorrigeerde koers een schijnbaar betrouwbare daling van 9,1% toont terwijl de…
  - middel: Wanneer de gecorrigeerde koers ontbreekt, accepteert 'verwerkt' een passende slotkoersbeweging op de gemelde datum als voldoende bewijs voor omrekening, waardoor een gewone koersdaling van 121 naar 110 bij een melding van 11 voor 10 in mijn proef volledig verdwijnt zonder onzekerheidsmelding.
  - Tegelijk met de controles (item #12578): controles green in 63 s, review in 62 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `1639d9fdd1b2`, spec `f8bf3a6d8b2d`, bevindingen: 1
  - middel: Bij de dubbele melding van 7 en 9 oktober blijft de winstvergelijking terecht open, maar de koers/winstgrafiek presenteert beide meerduidige meldingen als twee vaststaande splitsingen van 11 voor 10, waardoor de belegger de verandering van de winst per aandeel verkeerd kan verklaren.
  - Tegelijk met de controles (item #12585): controles green in 60 s, review in 70 s

#### Acceptatieproeven

- Versie `f22f3b764dcf`: AKKOORD

#### Eigenaarsbesluiten

- 2026-12-23 13:43:40: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
