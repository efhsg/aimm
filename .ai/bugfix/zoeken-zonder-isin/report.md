# Nike en Genuine Parts zijn niet te kiezen in Mijn aandelen

## Symptoom en bronproef

Op 25 december 2026 geven naam, ticker en volledig ISIN in de live zoekdialoog
voor Nike en Genuine Parts wel de juiste Amerikaanse treffer, met “ISIN ontbreekt”.
Toevoegen is onmogelijk. AIMM ontvangt bij beide letterlijk `ISIN: null`.
De [Search API](https://eodhd.com/financial-apis/search-api-for-stocks-etfs-mutual-funds)
levert het veld alleen indien beschikbaar. AAPL en MSFT geven ook null,
AD.AS geeft NL0011794037. Bij beide probleemgevallen is General.ISIN ook
leeg in Fundamentals, zowel actueel als in de levering van 20 december.

De [ID Mapping API](https://eodhd.com/financial-apis/id-mapping-api-cusip-isin-figi-lei-cik-%E2%86%94-symbol)
geeft op symbool wel FIGI en CIK maar ook een leeg ISIN. De omgekeerde
opvraag met volledig ISIN vindt de notering wel, naast andere beurzen.
De reden bij de leverancier is onbekend. AIMM maakt de keuze nu volledig
afhankelijk van het teruggegeven veld, ook als de identiteit te bewijzen is.

## Gewenst gedrag

Laat de belegger vanuit Zoeken de juiste notering toevoegen als de koppeling
tussen het volledige ISIN en de specifieke notering ondubbelzinnig vaststaat.
Gebruik bestaande betrouwbare gegevens waar mogelijk. Laat de belegger zo nodig
een volledig ISIN aanleveren en toets dat onafhankelijk. Een zoekterm, een
gelijkende naam, een CIK of alleen een ticker bewijst de koppeling niet.
Geen uitzonderingen per aandeel. Laat bij gebrek aan bewijs of tegenspraak de
keuze dicht en geef een bruikbare uitleg. Behoud de servercontrole op de keuze.

## Acceptatie

Zoek via de gewone UI op ticker of naam en op volledig ISIN. Kan ik bij
een leeg ISIN-veld de juiste Amerikaanse notering kiezen, toevoegen en na
herladen Verdienkracht openen? Toets in de eigen werkmap met de echte bron
en de gedeelde cache, zonder de aandelen vooraf in de lijst te zetten.

| Aandeel | Notering | ISIN | Controle |
|---|---|---|---|
| Nike | NKE.US | US6541061031 | USD, CIK 320187, loop-65 nr. 16 |
| Genuine Parts | GPC.US | US3724601055 | USD, CIK 40987, loop-65 nr. 20 |

Controleer ook dat een onjuist of onvolledig ISIN, een andere notering of
een bronstoring geen onbewezen koppeling oplevert. Houd een volledige treffer
zoals AD.AS bruikbaar en controleer de gedeelde zoekroute bij beurswijziging.

## Reparatie

### Oorzaak

`normaliseer` in `backend/aimm/noteringen.py` nam alleen het ISIN uit het zoekantwoord. EODHD laat dat
veld leeg bij Amerikaanse aandelen, ook als het juiste ISIN de zoekterm was. Zonder ISIN gaf de server geen bewijs af.

### Herstel

- Is de zoekterm een volledig ISIN en mist een treffer zijn ISIN, dan vraagt de applicatie bij EODHD ID Mapping
  welke noteringen aan precies dat ISIN hangen. Alleen een genoemde noteringscode krijgt het ISIN. Daarna
  volgt de bestaande ondertekening. De servercontrole bij toevoegen en wijzigen is ongewijzigd.
- Het zoeken zelf is geen bewijs: `US654106103` geeft daar ook Nike. ID Mapping geeft voor dat onvolledige
  ISIN en voor `US6541061032` niets.
- Een notering waarbij ID Mapping ook een ander ISIN noemt, blijft dicht. Dat geldt ook buiten de beurzen van AIMM
  (`BEURSNAMEN`): EODHD hangt daar certificaten aan het ISIN van het aandeel, zoals `NKE.BA`, `GE.TO` en `GEOO34.SA`.
- Zoeken op naam of ticker toont de treffer met de uitleg om op het volledige ISIN te zoeken.
  Een storing en een niet-bevestigde koppeling hebben elk een eigen uitleg.

### Bewijs op 25 december 2026, echte bron en gedeelde cache

| Proef | Uitkomst |
|---|---|
| Gewone UI, beide aandelen vooraf niet in de lijst | Naam of ticker geeft uitleg, volledig ISIN geeft `NKE.US` en `GPC.US` in USD als keuze, met Alle beurzen en met Verenigde Staten |
| Toevoegen en herladen | Verdienkracht toont beide uit de cache (`CIK:320187`, `CIK:40987`), zonder financiële bronopvraag |
| Onvolledig of onjuist ISIN in de UI | Geen keuze |
| Beurs wijzigen bij Nike | Xetra, Frankfurt en Stuttgart te kiezen, `NKE.BA` niet; na opslaan van Xetra opent Verdienkracht |
| Alle 20 noteringen van `loop-65`, gezocht op ISIN | Alle 20 met het juiste ISIN te kiezen, waarvan 7 met een leeg ISIN-veld; `AD.AS` houdt 6 noteringen |
| Coca-Cola, buiten `loop-65` | `KO.US` te kiezen; de identificatie geeft CIK 21344 |

`test_ontbrekend_isin_alleen_na_bewijs` bewaakt met nagebootste antwoorden dat zoeken op naam, een onvolledig ISIN,
een ontbrekende of strijdige koppeling, een certificaat en een bronstoring geen keuze opleveren.
`check.sh` (315 tests en TypeScript) en `architectuur.sh` slagen.

### Grenzen

- Het bewijs komt van EODHD. ID Mapping laat het ISIN-veld bij deze aandelen zelf ook leeg; de koppeling volgt uit
  het filter op ISIN. AIMM toetst haar niet bij een tweede leverancier.
- Een Europese notering van een Amerikaans aandeel, zoals `NKE.XETRA`, is nu te kiezen. Zijn er nog geen cijfers van de
  onderneming opgeslagen, dan stopt het ophalen met “Het ISIN ontbreekt en EODHD bevestigt de notering niet.” Vastgesteld
  met de identificatie van `NKE.XETRA` en `APC.XETRA`. Ook **Opnieuw ophalen** gebruikt die identificatie. Deze
  controle hoort bij Normalisatie en is niet verruimd. Via de Amerikaanse notering slaagt de identificatie.
- Een storing van ID Mapping is nagebootst in de test, niet in de browser.
- Een volledige live ophaling van jaarstukken is niet gedaan; die route is niet gewijzigd.

### Herstel van R1-F1: tegenspraak in het zoekantwoord

**Oorzaak.** Elke rij van het zoekantwoord werd los beoordeeld. Alleen ID Mapping werd op tegenspraak getoetst.
Twee rijen voor `NKE.US` met verschillende ISIN's werden zo twee volledige keuzes, elk met een servercontrole.

**Herstel.** `normaliseer` beslist nu op één plek per noteringscode: alle rijen van het zoekantwoord en ID Mapping
moeten samen precies één ISIN noemen. Anders krijgt geen enkele rij van die notering een ISIN of ondertekening en toont
het scherm “Eenduidig ISIN ontbreekt” met uitleg. Een rij zonder ISIN naast een rij met ISIN telt ook als onzeker,
tot ID Mapping haar aanvult. Noemt het zoeken bij een volledig ISIN een treffer met een ander ISIN, dan raadpleegt
AIMM nu ook ID Mapping.

**Proef op 25 december 2026.** Het echte zoekantwoord voor Nike, met een toegevoegde rij `NKE.US` met `US3724601055`:

| Zoekantwoord | Gezocht op `US6541061031` | Gezocht op Nike |
|---|---|---|
| Echte rij zonder ISIN en strijdige rij | `NKE.US` dicht | `NKE.US` dicht |
| Alleen de strijdige rij | `NKE.US` dicht, door ID Mapping | Te kiezen onder `US3724601055`, zie de grens hieronder |

- Toevoegen en beurswijziging gebruiken dezelfde functie en dezelfde ondertekening. In de browser zijn Nike en Genuine
  Parts nog steeds te kiezen, toe te voegen en na herladen te openen. Beurswijziging toont Xetra, Frankfurt en Stuttgart.
- Alle 20 noteringen van `loop-65` blijven op ISIN te kiezen; `AD.AS` houdt 6 noteringen.
- Zestien echte zoekopdrachten op naam gaven geen dubbele noteringscode en geen tegenspraak. De fout is dus alleen
  met een nagebootste rij gezien, en de regel sluit daar geen bestaande keuze.
- `test_ontbrekend_isin_alleen_na_bewijs` bevat beide vormen van tegenspraak, ook bij een bronstoring.
  `check.sh` en `architectuur.sh` slagen.

**Grens.** Noemt EODHD bij een zoekopdracht op naam of ticker één ISIN bij een notering, zonder tweede vermelding, dan
neemt AIMM dat over, zoals bij `AD.AS`. Datzelfde geldt voor een ander ISIN in het zoekantwoord terwijl ID Mapping
niet bereikbaar is. Een fout van EODHD zelf is dan niet te zien.

### Herstel van R2-F1: ongeldig ISIN uit de bron

**Oorzaak.** AIMM toetste alleen de zoekterm op een volledig ISIN. Uit het zoekantwoord telde elke ingevulde tekst als
ISIN. Zo kon een afgekort nummer een ondertekende keuze worden.

**Herstel.** `geldig_isin` in `backend/aimm/noteringen.py` beslist nu voor elk ISIN: vorm en controlecijfer
(ISO 6166). De zoekterm gaat erdoor en `normaliseer` past haar toe op het ene ISIN dat zoeken en ID Mapping samen
noemen. Alleen een geldig ISIN komt dus in een ondertekende notering, bij toevoegen en bij beurswijziging.
Een ongeldig nummer telt als tegenspraak en niet als leeg veld. De notering blijft daarom ook dicht als ID Mapping
het gezochte ISIN wel bevestigt. Zo behandelt Normalisatie een ongeldig ISIN in de jaarcijfers ook.

**Proef op 25 december 2026.** In het echte zoekantwoord voor Nike kreeg `NKE.US` het ISIN `US654106103`:

| Gezocht op | `NKE.US` |
|---|---|
| `NKE` | Dicht, met uitleg |
| `US654106103` | Dicht, met uitleg |
| `US6541061031` | Dicht, met uitleg |

- Alle 161 ISIN's uit zestien echte zoekopdrachten op naam zijn geldig. De fout is alleen met een nagebootste rij gezien.
- Alle 20 noteringen van `loop-65` blijven op ISIN te kiezen; `AD.AS` houdt 6 noteringen.
- In de browser zijn Nike en Genuine Parts op volledig ISIN te kiezen, toe te voegen en na herladen te openen.
  Beurswijziging bij Nike houdt 3 keuzes.
- `test_ontbrekend_isin_alleen_na_bewijs` bevat een afgekort ISIN, een ISIN van 11 tekens en een fout controlecijfer,
  ook bij een bronstoring. `test_een_aandeel_met_twee_noteringen` gebruikt nu een geldig ISIN, omdat
  het verzonnen nummer terecht werd geweigerd. `check.sh` en `architectuur.sh` slagen.

**Grens.** Het controlecijfer vangt tikfouten en afkortingen. Een geldig ISIN van een ander aandeel valt alleen op als een
tweede vermelding het tegenspreekt, zoals beschreven bij R1-F1.
