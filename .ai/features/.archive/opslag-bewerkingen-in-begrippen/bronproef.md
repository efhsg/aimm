# Bronproef: waar is de tabelindeling van Opslag de afspraak?

29 december 2026, code op `80d9ce8`, live app op dezelfde dag. De proef leest alleen.

## De drie plekken

**1. De tabel `opvragen` in de applicatie.** [app.py](../../../../backend/aimm/app.py) maakt de tabel aan, voegt
kolommen toe en leest en schrijft haar zelf, op 13 regels:

| Wat de applicatie doet | Waar |
|---|---|
| tabel aanmaken en uitbreiden; een lopende ophaalactie na een herstart als onderbroken merken | bij de start |
| alle standen lezen voor Mijn aandelen | `lees_standen` |
| de stand van één notering lezen, met hoe lang zij loopt | bij Verdienkracht en bij het starten |
| een ophaalactie beginnen en een klik erbij schrijven | bij verversen |
| afsluiten met fout en verslagbericht | na het ophalen |
| vergeten bij het verwijderen van een aandeel | bij verwijderen |

De live app heeft 12 standen, geen enkele met een fout.

**2. `Waarderingen.lijst` in Opslag.** [opslag.py](../../../../backend/aimm/opslag.py) leest voor de lijst zes
velden met een pad in SQL: `naam`, `soort`, `start.koers` en `start.koersdatum` uit de invoer, `koersvaluta` uit de
grondslag en `persoonlijk.horizon` uit de uitkomst of anders de invoer. Hernoemt Analyse een van die velden, dan
toont de lijst een leeg vak zonder fout. De live app heeft nu geen bewaarde berekeningen en geen besluiten.

**3. `vul_kernen` en `_KERNEN`.** Bij elke start loopt Opslag vijf tabellen langs en maakt per rij de kern
opnieuw. De applicatie geeft daarvoor een lijst mee van tabelnaam naar functie: `leveringen`, `uitkomsten`,
`prijsgegevens`, `prijzen` en `prijsbronnen`. Elke schrijfactie geeft de kern al zelf mee; het vullen is er voor
rijen van een eerdere versie. De architectuuraudit van 29 december stelt dat elke rij nu een kern heeft en dat een
hogere versie de rij al opnieuw laat berekenen. Dat is hier niet nagemeten; de bouwer toetst het.

## Wat de architectuurcontrole nu ziet

[controle.py](../../../../scripts/architectuur/controle.py) leest met `ast` wie SQL uitvoert en of Opslag in SQL een
veld uit een uitkomst leest. [regels.toml](../../../../scripts/architectuur/regels.toml) staat twee uitzonderingen toe:

```toml
eigen_tabellen = { "aimm.app" = ["opvragen"] }
bekende_velden = ["Waarderingen.lijst"]
```

Het derde punt ziet de controle niet: in `_KERNEN` staat geen SQL, alleen tabelnamen als sleutel.

## Toets aan de vier criteria

De maatstaf is een betrouwbare kwaliteits- en prijsanalyse. Deze stap wijzigt geen veld van een analyse.

| Criterium | Oordeel | Reden |
|---|---|---|
| 1. Permanent | voldoet na deze stap | Zonder de twee uitzonderingen bewaakt de controle dit bij elke controle en release, zonder handwerk. Nu doet zij dat niet voor deze plekken. |
| 2. Generiek | deels, na deze stap voldoet | Een nieuwe analyse of een hernoemd veld mag Opslag niet raken. Nu breekt een hernoemd veld de lijst met berekeningen stil. |
| 3. Robuust | deels | Een mislukte ophaalactie laat de gegevens staan en meldt de oorzaak. Maar een rij waarvan de kern niet te maken is, meldt dat alleen in het log, en een hernoemd veld geeft een leeg vak. |
| 4. Voldoende | niet van toepassing | Geen analyseveld wijzigt. De stand van een ophaalactie en de samenvatting van een berekening zijn geen invoer van een analyse. |

**Aanpassing bij 3.** De spec eist dat een rij zonder samenvatting of kern blijft staan en zichtbaar onvolledig is,
niet leeg of weg.

## Wat bewust niet wordt vastgelegd

- **Een geschiedenis van ophaalacties.** Alleen de laatste stand per notering telt voor wat de belegger ziet.
- **Een algemeen zoekmechanisme in Opslag.** De eigenaar geeft mee wat nodig is; meer kolommen of indexen zijn er
  niet nodig bij twaalf aandelen.

## Aannames en risico's

- **De gedragstest van het ophalen** bewaakt de volgorde en de uitzonderingen van een ophaalactie. Verhuist de
  stand naar Opslag, dan moet zij dezelfde route blijven toetsen.
- **Een bewaarde berekening is invoer van de belegger.** Er zijn er nu geen in de live app, dus het geval "bestaande
  rij krijgt een samenvatting" is alleen in de testomgeving te beproeven.
- **Geen gevolg voor de prijs- of kwaliteitsanalyse.** Het risico is andersom: een fout in deze stap kan een stand
  of een lijst verkeerd tonen. Daarom vergelijkt de proef de schermen en het cijferpakket met de startversie.
