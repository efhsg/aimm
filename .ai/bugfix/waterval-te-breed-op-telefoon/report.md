# De kaswaterval loopt op een telefoon buiten de kaart

## Symptoom

Open **Verdienkracht** voor Ahold Delhaize of Shell op een scherm van 375 pixels breed
en ga naar **Van winst naar kas**. Sinds [stap 06a](../../features/.archive/06a-kas-na-leases/spec.md)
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

In [`verdienkracht.module.css`](../../../frontend/app/verdienkracht.module.css#L450)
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
