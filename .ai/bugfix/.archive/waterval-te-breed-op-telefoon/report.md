# De kaswaterval loopt op een telefoon buiten de kaart

## Symptoom

Open **Verdienkracht** voor Ahold Delhaize of Shell op een scherm van 375 pixels breed
en ga naar **Van winst naar kas**. Sinds [stap 06a](../../../features/.archive/06a-kas-na-leases/spec.md)
heeft de waterval zes stappen. Op `main` (`d98a37a`) is de waterval 47 tot 50 pixels
breder dan zijn kaart. De laatste stap, **Kas na leases en rente**, valt half buiten
beeld. Juist die staaf geeft de uitkomst. Haar naam staat in één smalle kolom van
vijf regels ("Kas / na / leases / en / rente").

| Onderneming | Breedte van de waterval | Ruimte in de kaart |
|---|---|---|
| Ahold Delhaize | 335 px | 288 px |
| Shell | 338 px | 288 px |

Gemeten in de browser van de Claude-app (Chromium) op de live app, viewport 375 × 812.

## Oorzaak

In [`verdienkracht.module.css`](../../../../frontend/app/verdienkracht.module.css#L450)
krijgt elke stap `flex: 1 1 0`, maar houdt de standaard `min-width: auto`. Een stap
wordt daardoor nooit smaller dan zijn langste woord. "Operationele" en "investeringen"
duwen hun stap tot 72 en 75 pixels. De zes stappen passen dan niet meer.

De regel `hyphens: auto` moet die woorden afbreken. Dat werkt alleen in een browser
met een Nederlands afbreekwoordenboek. De schermproeven in de Loop hadden dat wel
("Opera-tionele"). Deze browser heeft het niet. Het resultaat hangt dus af van de
browser van de belegger.

## Gewenst gedrag

- Bij schermbreedtes van 360 tot en met 480 pixels past de waterval binnen zijn kaart, met of zonder Nederlandse woordafbreking door de browser.
- Bij elke stap blijven de naam en het bedrag of de status volledig leesbaar. De laatste staaf en haar bedrag staan geheel in beeld.
- In elke browser breken stapnamen alleen tussen woorden of met een zichtbaar afbreekstreepje.
- Op 1280 pixels verandert niets.

## Acceptatie

Open **Verdienkracht** voor Ahold Delhaize en Shell op 375 pixels breed,
in een browser zonder Nederlandse woordafbreking (zoals het browserpaneel van de Claude-app).
Controleer bij beide watervallen dat namen, bedragen en statussen elkaar nergens
overlappen en volledig in beeld staan. Breekt een woord in een stapnaam af, dan
staat aan het einde van de regel een zichtbaar afbreekstreepje.

1. **Ahold Delhaize 2025** — De waterval toont 6.989, −2.564, 4.425, −1.944, −103 en 2.378
   binnen de kaart.
2. **Shell 2025** — De stap Leases toont "Ontbreekt" en de laatste staaf 21.768, beide binnen de kaart.
3. **1280 pixels** — Beide watervallen zien er hetzelfde uit als op `main` bij `d98a37a`.

## Reparatie

**Oorzaak.** Zes staande stappen passen niet in een kaart van 270 tot 390 pixels, ook niet
met woordafbreking. Een kolom is dan 45 tot 65 pixels breed. Bij 12 pixels is een bedrag als
"−18.947" al 51 pixels breed, "investeringen" 77 pixels en het vak "Ontbreekt" 57 pixels.
`min-width: auto` en `hyphens: auto` verschoven alleen wáár het misging: de waterval
liep buiten de kaart, of een tekst liep buiten zijn kolom. Daarnaast hield de
gridkolom van `.kaskaart` minstens `18rem` (288 px) breed, terwijl de kaart bij 360 px
maar 270 px en bij 375 px maar 285 px biedt.

**Herstel** (alleen rapportage, `frontend/app`):
- `.kaskaart` gebruikt `minmax(min(18rem, 100%), 1fr)`. Een kolom is nooit breder dan de kaart.
- `Waterval` meet zijn breedte met de bestaande `useBreedte`. Een staande stap heeft
  92 pixels nodig: het langste woord bij 14 pixels (88) en een vak "Ontbreekt" op 76% van
  de kolom. Is er minder ruimte, dan staat elke stap op een eigen regel: naam, bedrag of
  status, en een liggende staaf op dezelfde schaal met nullijn en winststreep. Namen breken
  alleen tussen woorden, want elk woord past in de naamkolom van 6,5rem. Het legendateken
  van de groepswinst staat dan rechtop. Daarmee vervallen de telefoonregels voor zes
  staande kolommen.
- `useBreedte` meet nu vóór de eerste weergave (`useLayoutEffect`). Anders toont een
  telefoon eerst de staande waterval met de standaardbreedte.
- Op 1280 pixels (97 pixels per stap) blijft de staande waterval ongewijzigd.

**Bewijs.** De invoer zijn de analyses van startcommit `c3aa424` uit de gedeelde
broncache (`AIMM_REKENUITVOER=1 sh scripts/vergelijk.sh c3aa424`, lijst `loop-65`, alles
gelijk). Het gaat om Ahold Delhaize, Shell, TotalEnergies, Apple en Nike, de ondernemingen
met een waterval van zes stappen. Ze zijn via `page.route` getoond in de eigen worktree
(Playwright-Chromium). Gemeten is op 360, 375, 480 en 1280 pixels, zowel met de
woordafbreking van de browser als met `*{hyphens:manual !important}` (geen
Nederlandse afbreking). Per waterval is gemeten: `scrollWidth` tegen `clientWidth` van de
lijst, of een tekst breder is dan zijn vak of buiten de kaart valt, of teksten elkaar
overlappen en of een woord zonder afbreekstreepje over twee regels breekt.
- Vóór het herstel, zonder afbreking: 335 tot 347 pixels in een kaart van 288. "Ontbreekt",
  "Al verwerkt" en bedragen liepen buiten hun vak. Met afbreking liepen bedragen als
  "−18.947" en "136.056" nog steeds buiten hun kolom.
- Na het herstel: alle 40 metingen zonder afwijking. De lijst is precies zo breed als de kaart
  (270, 285 en 390 pixels). Op 375 pixels toont Ahold Delhaize 6.989, −2.564, 4.425, −1.944, −103 en
  2.378. Shell toont bij Leases "Ontbreekt" en als laatste staaf 21.768. Op 1280 pixels is
  de positie en maat van elk element in beide watervallen gelijk aan de startversie.
- `next build` met TypeScript slaagt. `sh scripts/architectuur.sh`: geen schendingen.

**Grenzen.** Het ophalen is niet opnieuw doorlopen. De drempel van 92 pixels berust op
de huidige stapnamen en het lettertype Inter. Een veel langere stapnaam vraagt een nieuwe
meting. Breedtes tussen 481 en 1279 pixels zijn niet afzonderlijk gemeten. Daar kiest
dezelfde breedteregel de vorm. Andere browsers dan Chromium zijn niet geprobeerd.

### Herstel R1-F1: meting na verversing

**Oorzaak.** `useBreedte` zocht het element eenmalig, bij de eerste weergave
(`useRef` met een effect zonder afhankelijkheden). `Waterval` houdt de grafiek terug
zolang de kasstand onbekend is. Vervangt **Opnieuw ophalen** die stand door een volledige
waterval, dan verschijnt het element pas later en start er geen meting. De breedte blijft
dan op de standaard van 600 pixels, de staande vorm blijft gekozen en de waterval
loopt opnieuw buiten de kaart. Dezelfde aanname gold voor `Kasjaren` (de svg verschijnt
pas als er bedragen zijn).

**Herstel.** In `useBreedte` (`frontend/app/verdienkracht/grafieken.tsx`) is de ref een
callback die het element als state bewaart. De meting hangt van dat element af en start
dus opnieuw zodra het verschijnt of wisselt. Dat geldt voor alle drie de gebruikers van
de hook. De gebruikers zelf zijn niet gewijzigd.

**Bewijs.** Een Chromium-proef met de Ahold-analyse uit dezelfde broncache-uitvoer.
De eerste opvraag geeft voor 2025 de kasstand `onbekend`. Na een klik op **Opnieuw
ophalen** volgt de volledige analyse. Gemeten zonder woordafbreking
(`*{hyphens:manual !important}`):
- Vóór dit herstel: 375 pixels → staande waterval, 336 pixels in 285 pixels.
- Na dit herstel: 375 pixels → liggende waterval, 285 pixels in 285 pixels. Op 1280
  pixels blijft de waterval staand en past hij (585 in 585).
- De eerdere proef (5 ondernemingen × 360, 375, 480 en 1280 pixels, met en zonder
  afbreking) is herhaald. Geen van de 40 metingen wijkt af en op 1280 pixels is de
  geometrie gelijk aan de startversie. `next build` met TypeScript slaagt.
  `sh scripts/architectuur.sh`: geen schendingen.

**Grenzen.** De verversing is gesimuleerd met `page.route`. Het ophalen zelf is niet
doorlopen. `Kasjaren` en de grafiek in `rendement.tsx` zijn na deze wijziging alleen via de
build gecontroleerd, niet afzonderlijk gemeten na een verversing.

<!-- promptmanager-loop-run-trace run=676 -->
### Runspoor AIMM #81

Dit runspoor vat het opgeslagen bewijs van AIMM #81 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #81
- Keten: `Bugfix`
- Branch: `delivery/run-676-waterval-te-breed-op-telefoon` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `bf6d82efff3f`, spec `c89ae83d79c8`

#### Release

- Releasecommit: `4457d68d2bcc`
- Mergecommit: `eb4c433ec85b`
- Gedeployde commit: `eb4c433ec85b`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `bf6d82efff3f`, spec `c89ae83d79c8`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `bf6d82efff3f`, spec `c89ae83d79c8`
- Eerdere controlerondes: 1

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `ad2abf935a0c`, spec `c89ae83d79c8`, bevindingen: 2
  - hoog: Als ‘Opnieuw ophalen’ een onbekende kasstand vervangt door een volledige waterval, blijft de breedtemeting achterwege doordat het eenmalige effect aanvankelijk geen element vindt; in een Chromium-proef met gesimuleerde verversing en de Ahold-bedragen op 375 px zonder woordafbreking mat ik 336 px bi…
  - laag: Ook voor de liggende waterval berekent iedere weergave de verticale labelposities, kopruimte en vrije ruimte voor statusvakken, terwijl uitsluitend de staande variant die resultaten gebruikt.
  - Tegelijk met de controles (item #11776): controles green in 24 s, review in 65 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `bf6d82efff3f`, spec `c89ae83d79c8`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #11783): controles green in 23 s, review in 18 s

#### Acceptatieproeven

- Versie `4457d68d2bcc`: ONVOLLEDIG

#### Eigenaarsbesluiten

- 2026-12-22 00:23:36: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
