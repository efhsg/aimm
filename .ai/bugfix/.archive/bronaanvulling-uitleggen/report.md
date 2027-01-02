# Waarom is Alles bevestigen beschikbaar bij een herimport?

## Symptoom

Bij [Portefeuille bijwerken](../../../features/.archive/portefeuille-bijwerken/spec.md)
staat bij beide brokers dat er bij de aandelen niets verandert. Toch kan ik
‘Alles bevestigen’ zonder te zien wat ik bewaar. Bij de browserproef met zes
exports voor 2026 sluiten de eindstanden aan. De alleen-lezen controle op
`fa92da84` bevestigt dat alleen op bestaande ING-geldregels de boekingsdag
en omschrijving ontbreken. De gegevens van de belegger blijven buiten de lus.

Reproductie met `ing` uit `backend/tests/test_bronimport.py` op dezelfde versie.
Gebruik `ing([("06", 1)], {"0:2": {"isin": A}}, geld=["06"])`
voor een koop Alphabet en de afrekening van 90 EUR op 6 januari 2026.
Laat in de bewaarde geldregel de velden `type_en_naam` en `boekingsdag` weg
zoals bij oudere imports. Bied dezelfde exports aan met de eerdere boekingen
en regels. Het voorstel zegt ‘Geen open vragen.’ en telt nul nieuwe boekingen,
maar `wijzigt` is waar. Na verwerking geeft herhaling terecht onwaar.

## Oorzaak

[Analyse](../../../../backend/aimm/analyse/bronimport.py) kent het verschil met
de opgeslagen regels. De beslissing om op te slaan omvat ook die regels,
terwijl [het scherm](../../../../frontend/app/bijwerken.tsx) vooral de gevolgen
voor aandelen en open vragen toont. De reden achter de knop ontbreekt.
Een ongewijzigde stand zegt niet wat er met de bron of de boekingen gebeurt.

## Gewenst gedrag

Als bevestigen alleen bestaande bronregels aanvult, zie ik vóór de knop,
zonder uitklappen, bij welke broker en rekening dat gebeurt, hoeveel regels
worden aangevuld en welke informatie erbij komt. Ik begrijp dat mijn boekingen
en aantallen gelijk blijven. Analyse baseert de uitleg voor beide brokers op
de werkelijke wijzigingen, onafhankelijk van bestand, jaartal of vaste aantallen.
Bij een gemengd voorstel blijft duidelijk welke wijziging bij welke rekening
hoort. Geef geen geruststelling over ongewijzigde boekingen als die wel
veranderen. Laat de bestaande importbeslissingen en bevestiging intact.

## Acceptatie

1. Herhaal de proef met de oudere ING-geldregel naast ongewijzigde DEGIRO-exports.
   Bij ‘Alles bevestigen’ zie ik dat ING één bestaande regel aanvult met de
   boekingsdag en omschrijving. Geen nieuwe boeking. Na bevestiging in de
   testomgeving en herhaling zijn de uitleg en de opslagknop weg.
2. Combineer dezelfde aanvulling met een nieuw dividend bij DEGIRO. Ik zie
   beide gevolgen, ook al blijven de aantallen aandelen gelijk.

## Reparatie

**Oorzaak.** `wijzigt` volgt uit het hele opslagplan: boekingen, bronregels, exportperioden en
ISIN-wissels. Het voorstel vertelde het scherm alleen wat er met aandelen en open vragen gebeurt.
Elke andere reden om op te slaan gaf dus een knop zonder uitleg.

**Herstel.** [Analyse](../../../../backend/aimm/analyse/bronimport.py) maakt in `_opslaguitleg` uit datzelfde
plan per rekening de zinnen, en vergelijkt daarvoor elke bronregel met de opgeslagen versie.
De geruststelling over boekingen verschijnt alleen als het plan geen boeking raakt, die over aantallen
alleen als ook elke stand gelijk blijft. Wat wordt opgeslagen en hoe je bevestigt, is niet gewijzigd.

**Bereik.** De uitleg staat vóór de knop, zonder uitklappen, bij Portefeuille bijwerken (per broker en
rekening) en bij CSV importeren, dat hetzelfde voorstel en dezelfde stille knop had. Zij geldt voor
DEGIRO en ING en noemt nieuwe en verhuisde boekingen, ISIN-wissels, nieuwe, aangevulde, gewijzigde en
vervallen bronregels en nieuwe exportperioden.

**Bewijs.** Invoer: een koop bij DEGIRO en een koop met afrekening bij ING, geïmporteerd via AIMM.
Daarna zijn `type_en_naam` en `boekingsdag` uit de bewaarde ING-geldregel gehaald en zijn dezelfde
exports opnieuw aangeboden. De test in [test_bijwerken.py](../../../../backend/tests/test_bijwerken.py) en een
browserproef op 1280 en 390 pixels breed gaven:

| Geval | DEGIRO | ING | Alles bevestigen |
|---|---|---|---|
| Alleen aanvulling | Hier verandert niets. | 1 bestaande bronregel wordt aangevuld met de boekingsdag en de omschrijving. Geen nieuwe boeking. Je boekingen en aantallen blijven gelijk. | Zichtbaar |
| Met nieuw dividend | 1 nieuwe boeking. 1 nieuwe bronregel wordt bewaard. De kaart toont het dividend van 5,00 USD. | Gelijk aan hierboven | Zichtbaar |
| Herhaling na bevestigen | Geen uitleg | Geen uitleg | Weg |

`sh scripts/check.sh` slaagt: 612 backendtests en de typecontrole.

**Grenzen.** De proef gebruikt nagemaakte exports met Barrick in plaats van Alphabet, niet de zes eigen
exports van de belegger. Het scherm CSV importeren is alleen met de typecontrole getoetst. De zinnen voor
verhuizingen, ISIN-wissels, gewijzigde of vervallen bronregels en exportperioden zijn niet apart beproefd.

<!-- promptmanager-loop-run-trace run=989 -->
### Runspoor AIMM #394

Dit runspoor vat het opgeslagen bewijs van AIMM #394 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #394
- Keten: `Bugfix`
- Branch: `delivery/run-989-bronaanvulling-uitleggen` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `612db0997fa0`, spec `c84bf4760364`

#### Release

- Automatisch geaccepteerd op 2027-01-02 18:15:24 na een positieve acceptatieproef (item #17261).
- Releasecommit: `c71aedead409`
- Mergecommit: `64b9bb4238a7`
- Gedeployde commit: `64b9bb4238a7`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `612db0997fa0`, spec `c84bf4760364`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `612db0997fa0`, spec `c84bf4760364`
- Opdracht `sh scripts/opslagcontrole.sh --bij-wijziging`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `612db0997fa0`, spec `c84bf4760364`
- Eerdere controlerondes: 0

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `612db0997fa0`, spec `c84bf4760364`, bevindingen: 1
  - middel: De nieuwe integratietest herhaalt de volledige browserproef en legt bovendien de exacte formulering vast, terwijl de bestaande test de gezamenlijke bevestiging al beschermt en een kleinere analyseproef met de bestaande ING-helper de ontbrekende uitleg en het risico op onterechte geruststelling kan …
  - Tegelijk met de controles (item #17256): controles green in 308 s, review in 65 s

#### Acceptatieproeven

- Versie `c71aedead409`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
