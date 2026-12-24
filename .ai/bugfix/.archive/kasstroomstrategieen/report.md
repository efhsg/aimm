# Scheid de presentatiewijzen bij de normalisatie van kasstromen

## Symptoom

Een wijziging aan de uitleg van één kasstroomstaat kan de uitkomst voor
een andere verslaggevingsgrondslag veranderen. In
[kasposten.py](../../../../backend/aimm/normalisatie/ondernemingen/kasposten.py)
vermengt `_kas` het vastleggen van bedragen, bewijs en grenzen met keuzes voor
IFRS en US GAAP bij rente, leases, ontvangsten en investeringen.
[kasstroom.py](../../../../backend/aimm/normalisatie/ondernemingen/kasstroom.py)
kent ook interne details van die keuzes. Het gaat om onderhoudsrisico.
Er is geen onjuist bedrag aangetoond.

## Gewenst gedrag

Een wijziging die alleen één presentatiewijze raakt, kan bij die strategie
plaatsvinden. De gedeelde verwerking hoeft niet te weten welke bijzondere
regel bij een andere opstelling hoort. Gebruik het bestaande voorbeeld van
[bedrijfsresultaat](../../../../backend/aimm/normalisatie/ondernemingen/bedrijfsresultaat.py)
waar dat helpt. Houd de ingang klein en laat de gegevens bepalen welke
strategie past. Een functie volstaat. Kies de eenvoudigste verdeling die
de verschillende beslissingen werkelijk scheidt.

- Eén eigenaar voor elke inhoudelijke keuze. Deel gelijk bewijs en gelijke
  bewerkingen. Voorkom dat dezelfde vertakking in een andere module, een
  verzameling vlaggen of dubbele strategieën terugkomt. Beperk de ingreep
  tot de kasstroomnormalisatie van ondernemingen en haar directe aanroepers.
- XBRL blijft leidend. De bestaande tabellen, relatiebewijzen, voorkeur voor
  rechtstreeks gerapporteerde bedragen en grenzen bij onzekerheid blijven
  gelden. Geen nieuwe financiële regels, bronnen, tekstblokroute,
  uitzonderingen per bedrijf, opslagwijziging of framework.
- De aanroepers van Normalisatie krijgen dezelfde gegevens, ook voor de
  prijsanalyse, schermen en de specialistopdracht uit D2.

## Bronproef en acceptatie

Deze voorbeelden zijn controlegevallen en bepalen geen regel.

- Bij Shell Amsterdam blijft de leaseaflossing in de kasstroomstaat voor
  2025 open. De aanvulling uit de toelichting blijft 5.261 miljoen USD
  (7.127 aan leasebetalingen min 1.866 aan rentelast op leases), met de
  markeringen ‘afgeleid uit toelichting’ en ‘geschat’.
- Bij Alphabet is de aflossing van financiële leases in 2025 1.988 miljoen USD.
- Bij Sligro zijn de bruto investeringen in 2024 minstens 52 miljoen EUR.
  De kas na leases en rente blijft open omdat een niet ingedeelde post
  ook ontvangen rente kan bevatten.

Vergelijk vóór en na op dezelfde opgeslagen invoer. Toon dat beide
presentatiewijzen, een ontbrekende post en de ondergrens hun bedragen,
namen, onzekerheid, periode, valuta en herkomst behouden. Gebruik
`vergelijk.sh` en bestaande proeven. Neem ook de opgeslagen levering van
Sligro via Opslag mee in de vergelijking. De standaardlijst `loop-65`
bevat Sligro niet. Laat voor een Amerikaanse en Europese
onderneming ook zien dat het kasrendement en de uitkering in Prijs
gelijk blijven bij dezelfde opgeslagen koersgegevens. Gebruik daarvoor
beschikbare gegevens, zonder externe bronvraag. Laat kort zien waar een
wijziging voor één presentatie nu thuishoort en welke dubbele logica is
verdwenen. Houd de bestaande architectuurcontrole intact.

## Reparatie

### Oorzaak

`_kas` nam in één functie de keuzes voor IFRS en US GAAP, en deelde begrippensets van
beide grondslagen. `kasstroom.py` herhaalde een deel: het herkende zelf de gecombineerde
IFRS-aankoop en toetste zelf de Amerikaanse nettowinst.

### Verdeling

| Wijziging | Eén plek |
|---|---|
| Rente, leases, ontvangsten, verankering of gecombineerde aankoop onder IFRS | [ifrs.py](../../../../backend/aimm/normalisatie/ondernemingen/kas/strategieen/ifrs.py) |
| Rente in de bedrijfsvoering, bedrijfsmiddelen, saldo van beleggingen of nettowinst als groepswinst onder US GAAP | [us_gaap.py](../../../../backend/aimm/normalisatie/ondernemingen/kas/strategieen/us_gaap.py) |
| Bedrag vastleggen, rekenstaat controleren, ondergrens en herkomst | [kasposten.py](../../../../backend/aimm/normalisatie/ondernemingen/kasposten.py) |
| Keuze van de strategie en tussen publicaties | [kasstroom.py](../../../../backend/aimm/normalisatie/ondernemingen/kasstroom.py) |

Elke strategie is één functie `<naam>(opgave)`. De grondslag van de publicatie kiest haar, op
dezelfde manier als voorheen. De bestaande regel A2 verbiedt vanzelf dat de twee elkaar
importeren, omdat de map `strategieen` heet. De controle zelf is niet gewijzigd.

Verdwenen dubbele logica:

- de herkenning van de gecombineerde aankoop in `kasstroom.py`; de IFRS-strategie legt haar vast;
- de toets op de nettowinst in `kasstroom.py`; die staat nu bij US GAAP;
- het aanvullen van posten uit de SEC-bijlage en de keuze van de kastotalen, die ook in
  `uitkering.py` stonden; beide gebruiken nu dezelfde functie;
- de gemengde begrippensets van IFRS en US GAAP. Elke strategie geeft haar eigen set mee.

Koppeltabellen, financiële regels en opslag zijn niet gewijzigd.

### Bewijs

Alle vergelijkingen zetten `ef4f2ce` naast de werkmap, op dezelfde invoer uit de broncache, zonder netwerk.

| Proef | Uitkomst |
|---|---|
| `vergelijk.sh ef4f2ce` met `loop-65` | 20 ondernemingen, 140 van 140 onderdelen gelijk |
| Alle 17 leveringen in het register via Opslag, met onder meer Sligro en Shell Amsterdam | 119 van 119 onderdelen gelijk |
| Prijs voor de ondernemingen in dat register, met vaste koersinvoer | Kasrendement en uitkering gelijk |
| 11.520 verstoorde kasopgaven uit dezelfde leveringen: posten weg, hernoemd, tegenstrijdig, omgekeerd of anders verankerd | Alle uitkomsten gelijk, 2.967 verschillende |
| Acht gerichte gevallen voor takken die daarin ontbraken, zoals één aankoop onder twee namen | Gelijk |
| `check.sh` en `architectuur.sh` | 279 tests geslaagd, geen schendingen |

De vergelijking dekt bedragen, namen, redenen, grenzen, periode, valuta en herkomst. De controlegevallen:

- Shell Amsterdam 2025: 5.261 miljoen USD, ‘afgeleid uit toelichting’ en ‘geschat’. Kasrendement
  op 16.507 miljoen USD kas.
- Alphabet 2025: 1.988 miljoen USD ‘Aflossing van financiële leases’. Kasrendement op hoogstens
  71.278 miljoen USD kas.
- Sligro 2024: investeringen minstens 52 miljoen EUR. De kas na leases en rente blijft open, want
  een niet ingedeelde post kan ook ontvangen rente bevatten.

De routes naar deze regels zijn `kasopgaven` voor de jaarcijfers, `uitkering` voor Prijs, en
`leasebetalingen` en `afschrijvingen`, die de kasopgave aanvullen. Alle vier zitten in de vergelijking.

### Monitorbewijs op echte koersgegevens

Dit bewijs komt van de monitor en is in deze stap niet herhaald. Op een kopie is de complete
prijsuitkomst vóór en na vergeleken, met de in `main` opgeslagen `Prijzen.gegevens` van
22 december 2026 en de opnieuw genormaliseerde registerleveringen. Alles was gelijk.

| Onderneming | Kasrendement | Uitkeringsrendement |
|---|---|---|
| Shell Amsterdam | 6,169057% | ≈ 8,353098% |
| Netflix | 3,644446% | minstens 3,515832% |

Ook negen leveringen, inclusief Sligro, gaven gelijke normalisatie en analyse.

### Grenzen

- De opgeslagen koersen staan in de database van de app, niet in de broncache. De proef voor Prijs
  gebruikt daarom voor beide versies dezelfde vaste invoer: koers 44,62, EUR/USD 1,07044, geen splitsingen.
  Dat toont gelijkheid, maar is geen actueel kasrendement. Het monitorbewijs hierboven dekt echte koersgegevens.
- Schermen en de opdracht uit D2 zijn niet geopend. Zij gebruiken de jaarcijfers en analyse die gelijk bleven.
- Er is geen test toegevoegd. De bestaande tests en de vergelijking dekken het risico.

<!-- promptmanager-loop-run-trace run=751 -->
### Runspoor AIMM #156

Dit runspoor vat het opgeslagen bewijs van AIMM #156 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #156
- Keten: `Bugfix`
- Branch: `delivery/run-751-kasstroomstrategieen` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `c7ed8a3439d8`, spec `6d633f5605b1`

#### Release

- Releasecommit: `ca9d808012da`
- Mergecommit: `c144ebb95a96`
- Gedeployde commit: `c144ebb95a96`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `c7ed8a3439d8`, spec `6d633f5605b1`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `c7ed8a3439d8`, spec `6d633f5605b1`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `c7ed8a3439d8`, spec `6d633f5605b1`
- Eerdere controlerondes: 0

#### Hoofdbranch

- Hoofdbranch `ebbebdd2cff1` samengevoegd vóór de review: merge `3edea1d0eb4a`
- Controles op het samengevoegde resultaat (item #12922): uitkomst green
- Hoofdbranch `1b3e3c58f1fa` samengevoegd na de acceptatie: merge `ca9d808012da`
- Controles op het samengevoegde resultaat (item #12929): overgenomen van item #12922, de hoofdbranch bracht alleen Markdown

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 7, gecontroleerde versie inhoud `c7ed8a3439d8`, spec `6d633f5605b1`, bevindingen: 1
  - middel: De Amerikaanse vervanging van groepswinst door nettowinst blijft verdeeld over de strategie en de gedeelde verwerking, die zelf het nulvereiste voor minderheidsbelang en de financiële uitleg kent, terwijl de strategie de aansluiting nu ook controleert bij rechtstreeks beschikbare groepswinst (36 va…
  - Tegelijk met de controles (item #12922): controles green in 72 s, review in 84 s

#### Acceptatieproeven

- Versie `3edea1d0eb4a`: geen gevraagde controles

#### Eigenaarsbesluiten

- 2026-12-24 01:57:16: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
