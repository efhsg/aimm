# Keuzeveld voor bewaarde berekeningen steekt uit op een telefoon

## Symptoom

Bij de [schermproef van stap 16](../../../features/.archive/16-positiegrootte/report.md)
op 375 px stak het veld ‘Bewaarde berekening’ van stap 14 met de naam
‘Proef AD.AS’ 7 px uit. De kaart voor positiegrootte zelf past.

## Reproductie en mogelijke oorzaak

Open Ahold Delhaize op Prijs en bewaar een berekening als ‘Proef AD.AS’.
Heropen haar op 375 CSS-pixels breed. Meet het keuzeveld in de kop van
‘Is de koers verdedigbaar?’ ten opzichte van de kaart en de pagina.
Het veld bevat datum en naam. Controleer de beschikbare breedte van de
knoppengroep en het veld samen in `frontend/app/waardering/index.tsx` en
`waardering.module.css`. De precieze oorzaak is nog niet vastgesteld.

## Gewenst gedrag

Herhaal met de genoemde naam en een langere naam op een telefoon.
Het keuzeveld en de knoppen passen zonder horizontaal schuiven. Ik kan
berekeningen onderscheiden, openen en bewaren. Controleer dit ook op desktop.

## Acceptatie

1. Herhaal de proef op 375 CSS-pixels met ‘Proef AD.AS’ en een langere naam.
   Controleer na openen en wisselen dat veld en knoppen binnen de kaart blijven
   en de pagina niet horizontaal schuift.
2. Bewaar en heropen twee berekeningen met een lang gelijk begin en een verschillend
   einde. Controleer dat ik de bedoelde berekening kan herkennen en kiezen.
3. Controleer dezelfde handelingen op desktop.

## Reparatie

**Oorzaak.** Het keuzeveld had al een maximum van 100% van de knoppengroep, maar de groep
zelf mocht als flexonderdeel van de kaartkop niet smaller worden dan haar inhoud. Een keuzelijst
is zo breed als haar langste optie. Eén lange naam maakte het veld dus te breed bij elke
geopende berekening, ook bij een korte naam.

**Herstel**, alleen in `frontend/app/waardering/waardering.module.css`:

- `.knoppen` mag krimpen (`min-width: 0`). Het bestaande maximum van het veld werkt nu.
- Alinea's in `.kaart` breken een lang woord af. Een naam zonder spaties liet anders ook
  Beslissing horizontaal schuiven.

**Proef** in Chromium met Ahold Delhaize uit de broncache. Vier bewaarde berekeningen: ‘Proef AD.AS’,
twee namen van ruim 90 tekens die alleen in het laatste woord verschillen, en 100 tekens zonder spatie.
Elke berekening is op elke breedte via het veld geopend.

| Route | Breedte | Voor | Na |
|---|---|---|---|
| Prijs, keuzeveld, na openen en wisselen | 375 px | 770 px buiten de kopruimte, pagina schuift 725 px | precies passend, pagina schuift niet |
| Idem | 320 px | 825 px en 780 px; ook ‘Bewaar’ steekt uit | past, pagina schuift niet |
| Prijs, met een niet-bewaarde wijziging | 320 en 375 px | gelijk aan hierboven | past |
| Prijs, bewaren op de telefoon | 375 px | niet gemeten | bewaard, gekozen in het veld, pagina schuift niet |
| Beslissing, berekening kiezen, naam zonder spaties | 320 en 375 px | pagina schuift 537 en 482 px | schuift niet |
| Beslissing, vastgelegd besluit met die naam | 375 px | niet gemeten | schuift niet |
| Prijs en Beslissing | 1280 px | past | dezelfde maten |

De knoppen van de kaarten voor rendement en positiegrootte gebruiken dezelfde groep en passen op alle drie de breedten.

**Herkennen.** Het gesloten veld kapt op een telefoon een lange naam af. Direct onder de kop staat
de volledige naam van de geopende berekening; bij de twee bijna gelijke namen is het verschil daar te lezen.

**Grens van het bewijs.** De uitgeklapte lijst tekent het besturingssysteem van de telefoon. Haar opties bevatten
datum, tijd en de volledige naam, maar hoe iOS of Android een zeer lange optie toont, is hier niet geproefd.
De 7 px uit de melding is niet apart nagemeten met alleen ‘Proef AD.AS’ in de lijst; de proef had langere namen erbij.
Er is geen automatische test toegevoegd: de fout is op het scherm direct zichtbaar.

### Herstel van R1-F1 en stuurbericht #154

**Aanname die niet klopte.** De volledige naam na het openen zou genoeg zijn om een berekening te herkennen.
Een native keuzelijst laat de telefoon bepalen hoeveel van een optie leesbaar is. Datum en gelijk begin
staan vooraan, dus juist het verschil viel weg. Beslissing koos een berekening met net zo'n lijst.

**Herstel.** `Berekeningkeuze` in `frontend/app/waardering/bewaard.tsx` vervangt beide lijsten. De knop
klapt een lijst uit waarin elke naam voluit staat en afbreekt over meer regels. Daaronder staan bewaarmoment,
koers en horizon, met dezelfde `kenmerken` die Beslissing al gebruikte. Een vinkje en `aria-current` wijzen
de huidige keuze aan. De knop op Prijs noemt het aantal; de naam van de geopende berekening staat eronder in de kaart.
De regels voor het oude keuzeveld, met `min-width: 0` op `.knoppen`, zijn vervallen: de fout van de 7 px
kan zonder dat veld niet terugkomen. Het afbreken van lange namen in alinea's blijft.

**Proef** in Chromium met de eerdere bewaarde Ahold-berekeningen, aangevuld met twee namen van 85 A's plus B of C,
bewaard op 375 px. Gemeten op 375, 320 en 1280 px, op elke breedte met dezelfde uitkomst:

| Handeling | Uitkomst |
|---|---|
| Lijst openen op Prijs en op Beslissing | elke keuze binnen de kaart, niets afgekapt, pagina schuift niet |
| ‘voorzichtig’, ‘optimistisch’, A's plus B, A's plus C en ‘Proef AD.AS’ op Prijs kiezen | steeds de bedoelde geopend, lijst dicht, focus terug op de knop, pagina schuift niet |
| Met het toetsenbord kiezen bij niet-bewaarde invoer | de waarschuwing verschijnt eenmaal, daarna opent de gekozen berekening |
| Op Beslissing A's plus B, ‘voorzichtig’ en geen berekening kiezen | de bedoelde gekoppeld, of geen |

Na de proef zijn alleen twee ongebruikte imports verwijderd; de build met typecontrole en de architectuurcontrole slagen.

**Open.** Twee berekeningen met dezelfde naam, minuut, koers en horizon zien er in de lijst gelijk uit; de nieuwste staat boven.
Alleen een andere naam onderscheidt ze. De proef liep in Chromium, niet op een echte telefoon. De lijst is gewone
paginatekst, dus haar leesbaarheid hangt niet meer af van de keuzelijst van iOS of Android.

<!-- promptmanager-loop-run-trace run=835 -->
### Runspoor AIMM #240

Dit runspoor vat het opgeslagen bewijs van AIMM #240 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #240
- Keten: `Bugfix`
- Branch: `delivery/run-835-bewaarde-berekening-op-telefoon` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `ca00e581c83a`, spec `ef6062d956d4`

#### Release

- Automatisch geaccepteerd op 2026-12-27 02:42:11 na een positieve acceptatieproef (item #14356).
- Releasecommit: `1071ac88bc0d`
- Mergecommit: `5ecad8d41c5e`
- Gedeployde commit: `5ecad8d41c5e`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `ca00e581c83a`, spec `ef6062d956d4`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `ca00e581c83a`, spec `ef6062d956d4`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `ca00e581c83a`, spec `ef6062d956d4`
- Eerdere controlerondes: 1

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `3d13a10e2791`, spec `ef6062d956d4`, bevindingen: 1
  - hoog: Bij de twee werkelijk bewaarde Ahold-varianten ‘optimistisch’ en ‘voorzichtig’ is het gezamenlijke begin inclusief tijdstip 780 px breed en staat geen van beide namen buiten de keuzelijst, waardoor de belegger bij afgekorte opties op 375 px moet gokken welke berekening hij opent en acceptatiecriter…
  - Tegelijk met de controles (item #14344): controles green in 118 s, review in 68 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `ca00e581c83a`, spec `ef6062d956d4`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #14351): controles green in 119 s, review in 57 s

#### Acceptatieproeven

- Versie `1071ac88bc0d`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
