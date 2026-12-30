# Een onleesbare levering met bewijs heet ten onrechte zonder gevolg

**Status:** concept · [roadmap](../../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
gevonden op 30 december 2026 bij het nalezen van de beslisregels in de applicatie

## Symptoom

Kan AIMM een bronbestand van een oudere levering niet lezen en is er verder geen melding over de jaarcijfers,
dan staat op elk tabblad de opmerking "Niet elk bronbestand is beschikbaar. De getoonde cijfers veranderen hierdoor niet."
([verslagmelding.tsx](../../../../frontend/app/verslagmelding.tsx)). Dat klopt voor de jaarcijfers, maar niet altijd
voor Prijs. Na een mislukte opvraag noemt de foutmelding het onleesbare bestand zonder het gevolg voor Prijs.
Bij een onleesbare gekozen of nieuwere levering ontbreekt dat gevolg ook bij de melding "De opgeslagen cijfers blijven staan."

Het geval is nagebootst en komt nu bij geen van de twaalf aandelen voor: op de live app van 30 december levert bij
geen aandeel een andere levering dan de gekozen bewijs voor Prijs. Bank of America, Alphabet en TotalEnergies hebben
wel meer dan één levering. Het doet zich voor zodra een oudere levering als enige aantoont dat een jaarverslag op
een dag bekend was, of als enige een SEC-jaarverslag van vóór ESEF las, en haar bronbestand na een nieuwe versie van
de normalisatie niet te lezen is. Dan kan een historisch winstjaar ontbreken. Ook kan Prijs de vorige jaarwinst
blijven gebruiken terwijl de koers / winst per dag vanaf de eerste bekende dag van het nieuwe verslag open hoort te staan.
In de [eerdere proef met Netflix](../oude-winst-bij-haperende-sec-bron/report.md) bleef zonder dat bewijs
de winst van 2024 meetellen tot 24 december 2026 (koers / winst 33,1). Met bewijs stond de koers / winst vanaf
23 januari 2026 open in het dagelijkse verloop. De tegel koers / winst hield de laatst gelezen jaarwinst
en vermeldde het nieuwere verslag.

## Oorzaak

De applicatie beslist zelf of een onleesbare levering de getoonde cijfers raakt
([app.py](../../../../backend/aimm/app.py), `_raakt_cijfers`): alleen de gekozen levering, een nieuwere, of elke levering
als er geen jaarcijfers zijn. "Een oudere levering doet dat niet."

Normalisatie weet meer. [`prijsreeks`](../../../../backend/aimm/normalisatie/__init__.py) vult de gekozen reeks aan met
wat andere leveringen bewijzen: jaarverslagen uit `verslagbewijs`, indieningen uit `sec_bewijs` en de nieuwste
zoekopdracht naar tussentijdse berichten. Ook een nieuwere, niet gekozen levering kan als enige een volgend
jaarverslag aantonen. Alle drie de aanvullingen slaan verouderde reeksen over. Is de gekozen
reeks zelf verouderd, dan gebruikt Prijs die reeks zonder enige aanvulling uit andere leveringen, ook als die leesbaar zijn.

De regel staat bij de verkeerde eigenaar: welke leveringen de cijfers dragen, beslist Normalisatie. De applicatie
heeft daar een eigen, smallere lezing van. Opruimen vraagt dezelfde vraag wel aan Normalisatie.

## Gewenst gedrag

- **Zegt AIMM dat de getoonde cijfers niet veranderen, dan is dat waar voor Verdienkracht en voor Prijs.**
- **Normalisatie bepaalt of de leesfout de getoonde cijfers raakt** op grond van dezelfde regels waarmee zij de
  reeks voor Prijs samenstelt. De applicatie vraagt het en beslist het niet zelf.
- **Verliest Prijs door de leesfout een aanvulling op de gekozen reeks, dan ziet de belegger welk bronbestand
  onleesbaar is en dat cijfers van Prijs kunnen ontbreken of op een ouder jaarverslag kunnen berusten.** De jaarcijfers gelden
  daardoor niet als mislukt. Zonder andere melding volstaat de bestaande opmerking met een aangepaste eerste zin.
  Staat er al een melding over de jaarcijfers, dan blijft het voorbehoud bij Prijs zichtbaar en blijven
  de bestaande melding en de opvraagstatus behouden.
- Blijkt uit de opgeslagen reeksen dat de oudere levering niets bijdraagt, dan blijft de opmerking zoals nu.
  Is de invloed op Prijs onzeker, dan volstaat hetzelfde voorbehoud als bij ontbrekend bewijs.
- **Alleen de uitleg over de gevolgen voor Prijs mag wijzigen.** Voor de twaalf aandelen in hun huidige toestand blijft alles
  gelijk.
- Buiten dit herstel: de andere bevindingen uit dezelfde lezing van de applicatie. Zij staan op de roadmap.

## Acceptatie

Gebruik echte leveringen uit de gedeelde broncache. Boots het ontbrekende bewijs en de leesfout alleen in de
proefdatabase na. Laat bijvoorbeeld een bestandsverwijzing daar naar een ontbrekend bestand wijzen.
Laat in stap 2 en 3 telkens alleen het genoemde bewijs in de gekozen reeks ontbreken en controleer eerst
dat Prijs het uit de oudere levering gebruikt.

1. De twaalf aandelen in hun huidige toestand: melding, opmerking, Verdienkracht en Prijs zijn gelijk aan de
   startversie (`main` bij de start van de bouw).
2. Neem twee bevestigde leveringen. Alleen de oudere bewijst dat het volgende jaarverslag al bekend was
   (`verslagbewijs`). Maak de oudere reeks verouderd en haar bronbestand onleesbaar. Noteer in de kaart
   "Volgde de koers de winst?" voor dezelfde koersdag vanaf de bekendmaking van dat verslag de koers / winst
   met bewijs (open) en zonder bewijs (cijfer op de vorige jaarwinst).
   De startversie zegt ten onrechte "De getoonde cijfers veranderen hierdoor niet". De nieuwe versie noemt
   het bestand en beide mogelijke gevolgen voor Prijs. Bij dezelfde invoer blijven de cijfers gelijk aan de
   startversie en blijft de opvraagstatus `gereed`.
   Leg daarna een mislukte opvraag vast. Het bestand en beide mogelijke gevolgen voor Prijs blijven zichtbaar
   naast de reden van de mislukte opvraag. De status blijft `mislukt`.
3. Herhaal de leesfout en de controle van tekst, cijfers en status zonder opvraagfout met twee bevestigde leveringen per geval.
   In het eerste geval draagt de oudere alleen `sec_bewijs` bij voor een SEC-jaarverslag van vóór ESEF dat
   alleen zij las. In het tweede geval levert de oudere alleen de zoekuitkomst
   voor tussentijdse berichten bij dezelfde jaarcijfers. De gekozen levering heeft dan de stand `niet_gezocht`.
4. Toont de opgeslagen reeks dat de oudere onleesbare levering niets bijdraagt, dan blijft de opmerking
   "De getoonde cijfers veranderen hierdoor niet". Ontbreekt die reeks en is de invloed daardoor onbekend,
   dan ziet de belegger een voorbehoud bij Prijs.
5. Herhaal de vergelijking uit stap 2 zonder opvraagfout in twee varianten. Laat eerst alleen een nieuwere,
   niet gekozen levering het volgende jaarverslag aantonen en maak die reeks verouderd en haar bronbestand
   onleesbaar. Laat daarna, met de oudere levering uit stap 2 weer leesbaar, alleen de gekozen reeks verouderd
   en haar bronbestand onleesbaar zijn. In beide gevallen blijft de melding over de jaarcijfers met haar status
   behouden en ziet de belegger ook het voorbehoud bij Prijs. Staat vast dat Prijs geen bewijs verliest,
   dan blijft de melding gelijk aan de startversie.

Het bouwverslag noemt per stap de onderneming, de leveringen en de getoonde tekst vóór en na.

## Reparatie

**Oorzaak.** `app._raakt_cijfers` besliste zelf en kende alleen de keuze van de jaarcijfers, niet de aanvullingen
die `prijsreeks` uit andere leveringen haalt.

**Herstel.** [Normalisatie](../../../../backend/aimm/normalisatie/__init__.py) beslist nu beide:

- `raakt_jaarcijfers`: de bestaande regel, ongewijzigd verhuisd uit de applicatie. Zij bepaalt de status.
- `raakt_prijs`: telt de opgeslagen, verouderde reeksen van de onleesbare leveringen weer mee en vergelijkt de uitkomst
  van `prijsreeks` met die zonder hen. Een verschil is verloren bewijs. Zo is er geen tweede lijst van beslisregels.
  Is de gekozen reeks onleesbaar, dan geldt de vergelijking met de gekozen reeks alleen. Onzeker, en dus een voorbehoud,
  is een ontbrekende reeks, een reeks in een oudere vorm of een reeks die nog geen SEC-bewijs of zoekuitkomst bewaarde.

[De applicatie](../../../../backend/aimm/app.py) vraagt het en kiest de tekst, in `opmerking` en in `melding`.
Rapportage toont die tekst zoals voorheen; daar wijzigde alleen commentaar.

**Tekst.** Opmerking, eerste zin vóór: "De getoonde cijfers veranderen hierdoor niet." Na, als Prijs bewijs mist of kan
missen: "De jaarcijfers veranderen hierdoor niet. Bij Prijs kunnen door de leesfout cijfers ontbreken of op een ouder
jaarverslag berusten." In een melding komt alleen die tweede zin erbij, na "De opgeslagen cijfers blijven staan."
Daaronder staan, zoals voorheen, de levering, de oorzaak en het bestand.

**Bewijs.** Startversie `3df12a4` en de nieuwe versie draaiden elk op een eigen kopie van dezelfde proefdatabase: de
opgeslagen gegevens van de live app van 30 december (alleen gelezen) en de gedeelde broncache. Een onleesbare levering
kreeg een oudere `publicatiekeuze` en een verwijzing naar een ontbrekend EODHD-bestand. In elk geval waren alle
cijfers en de status gelijk tussen beide versies, en gaven openen en alleen lezen dezelfde tekst. Een melding stond ook
zo in de gegevens voor Mijn aandelen.

| Stap | Onderneming en leveringen | Prijs met bewijs → zonder | Tekst na (vóór: startversie) | Status |
|---|---|---|---|---|
| 1 | Twaalf aandelen, huidige toestand | gelijk | geen opmerking of melding, in beide versies | gelijk |
| 2 | Netflix. Gekozen: 121, uit 117 zonder het 10-K van 23-01-2026. Ouder en onleesbaar: 117 | koers / winst op 23-01-2026 open → 43,4; op 24-12-2026 open → 33,1 | opmerking met voorbehoud (vóór: "veranderen hierdoor niet") | `gereed` |
| 2, mislukte opvraag | dezelfde | dezelfde | reden van de opvraag, voorbehoud en bestand (vóór: zonder voorbehoud) | `mislukt` |
| 3, `sec_bewijs` | TotalEnergies. Gekozen: 121, uit 107 met het lege SEC-bewijs van 103. Ouder en onleesbaar: 107 | dagverloop begint op 16-03-2018 → 28-03-2023 | opmerking met voorbehoud (vóór: "veranderen hierdoor niet") | `gereed` |
| 3, tussentijds | TotalEnergies. Gekozen: 121, uit 107 met `niet_gezocht` van 103. Ouder en onleesbaar: 107 | winst over twaalf maanden → "nog niet bij de SEC gezocht" | opmerking met voorbehoud (vóór: "veranderen hierdoor niet") | `gereed` |
| 4, draagt niets bij | Netflix. Gekozen: 121, gelijk aan 117. Ouder en onleesbaar: 117 | geen verlies | "De getoonde cijfers veranderen hierdoor niet." in beide versies | `gereed` |
| 4, reeks ontbreekt | dezelfde, 117 zonder reeks | onbekend | opmerking met voorbehoud (vóór: "veranderen hierdoor niet") | `gereed` |
| 5, nieuwere niet gekozen | Netflix. Gekozen: 121, ouder en zonder het 10-K. Nieuwer en onleesbaar: 117, met een nagebootst onbereikbaar rapportpakket | als stap 2 | bestaande melding met voorbehoud (vóór: zonder voorbehoud) | `mislukt` |
| 5, gekozen onleesbaar | Netflix. Gekozen en onleesbaar: 121, zonder het 10-K. Ouder en leesbaar: 117 | als stap 2 | bestaande melding met voorbehoud (vóór: zonder voorbehoud) | `mislukt` |
| 5, geen verlies | beide varianten zonder extra bewijs | geen verlies | melding gelijk aan de startversie | `mislukt` |

**Routes.** De tekst ontstaat op één plek en geldt voor openen, alleen lezen, Mijn aandelen, het cijferpakket en alle
tabbladen. De ondernemingen met meer leveringen in de live app (Alphabet, Bank of America, TotalEnergies) gaven met elke
levering om beurten als onleesbaar geen voorbehoud, en zonder de reeks van een andere levering wel, op de hele reeks
en op de kern.

`scripts/check.sh` (500 tests) en `scripts/architectuur.sh` slaagden. Eén kleine test bewaakt `raakt_prijs`:
valse zekerheid valt anders niet op.

**Grenzen.** Het voorbehoud geldt voor alle genoemde bestanden samen en wijst niet aan welk bestand het bewijs droeg. Een
nieuwere, onleesbare levering met alleen een latere zoekopdracht naar tussentijdse berichten geeft ook een voorbehoud,
want Prijs mist dan die latere controle. De teksten zijn aan de uitvoer van de API gecontroleerd, niet in een browser.

### Herstel van R1-F1: oude reeksen die bewijs nog niet vastlegden

**Oorzaak.** `raakt_prijs` nam aan dat elke verouderde reeks toont wat haar levering bewijst, met een losse controle op twee
velden. Een reeks van een eerdere versie kan bewijs missen dat de huidige versie wel uit dezelfde bestanden haalt. Losse
velden controleren volstaat niet: `zonder_winst` ontbreekt bij ESEF terecht, en een versie kan een veld ook smaller vullen.

**Herstel.** Naast `PUBLICATIEKEUZE` staat nu `BEWIJS_SINDS = 157`: vanaf die versie legt een reeks het bewijs vast zoals nu.
Ontbreekt de reeks van een onleesbare levering of is zij ouder, dan is de invloed onbekend en volgt het voorbehoud. Dat geldt
ook voor de gekozen reeks, en voor een leesbare reeks die na een nieuwe versie nog op bijwerken wacht. Dit vervangt de veldcontrole en het opvangen van leesfouten in een oudere vorm uit de eerste bouw.

**Bewijs.**

- Netflix, levering 117, met Companyfacts zonder het 10-K 0001065280-26-000034 en de indieningenlijst met dat 10-K. De
  echte code van publicatiekeuze 144 (`d068f63`) legt geen `zonder_winst` vast en kent geen verslag over 2025; herlezen
  geeft 23-01-2026. Met die reeks als oudere, onleesbare levering geeft `raakt_prijs` nu een voorbehoud. Hetzelfde geldt
  als zij de gekozen reeks is.
- Dezelfde levering in de vorm van 163: voorbehoud als zij het 10-K als enige noemt, geen voorbehoud als zij niets
  bijdraagt of als de gekozen levering de enige is. Hele reeks en kern geven steeds hetzelfde antwoord.
- De grens: versie 157 (`890fa23`) en 164 verwerkten 42 leveringen, de 20 uit `loop-65` en de 22 uit het register (deels
  dezelfde ondernemingen). Bevestiging, bekende jaarverslagen, SEC-bewijs van vóór ESEF en tussentijdse uitkomst zijn bij
  alle 42 gelijk. Twee daarvan bevatten gelezen SEC-verslagen van vóór ESEF, dertien een gevonden tussentijds bericht.
- `scripts/check.sh` (500 tests) en `scripts/architectuur.sh` slaagden. De bestaande test kreeg twee gevallen: een onleesbare
  en een nog niet bijgewerkte reeks van vóór de grens.

De twaalf aandelen staan op 164 en raken deze regel niet. De tekst en de route naar het scherm zijn niet gewijzigd; de
schermproeven hierboven zijn daarom niet herhaald.

**Grens.** Vindt een volgende versie meer of ander bewijs, dan moet `BEWIJS_SINDS` mee omhoog. Dat staat bij de constante;
geen controle dwingt het af. Een onleesbare levering van vóór 157 krijgt altijd het voorbehoud, ook als zij niets bijdraagt.

<!-- promptmanager-loop-run-trace run=914 -->
### Runspoor AIMM #319

Dit runspoor vat het opgeslagen bewijs van AIMM #319 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #319
- Keten: `Bugfix`
- Branch: `delivery/run-914-onleesbare-levering-met-bewijs` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `0973e69abe81`, spec `dddcb00d4072`

#### Release

- Automatisch geaccepteerd op 2026-12-30 01:52:39 na een positieve acceptatieproef (item #15729).
- Releasecommit: `0fcfc6a0ed05`
- Mergecommit: `ac44239d7e0a`
- Gedeployde commit: `ac44239d7e0a`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `0973e69abe81`, spec `dddcb00d4072`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `0973e69abe81`, spec `dddcb00d4072`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `0973e69abe81`, spec `dddcb00d4072`
- Eerdere controlerondes: 1

#### Hoofdbranch

- Hoofdbranch `594d5e3b308f` samengevoegd na de acceptatie: merge `0fcfc6a0ed05`
- Controles op het samengevoegde resultaat (item #15758): overgenomen van item #15721, de hoofdbranch bracht alleen Markdown

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `f07de05719fa`, spec `dddcb00d4072`, bevindingen: 2
  - hoog: De vergelijking behandelt verouderde reeksen als actueel en controleert ontbrekende bewijsvelden alleen voor 'voor\_esef' en 'tussentijds', waardoor mijn proef met Netflix’ echte 10-K 0001065280-26-000034 van 23 januari 2026 bij de opslagvorm van publicatiekeuze 144 zonder 'zonder\_winst' geen waarsc…
  - hoog: Bij alleen lezen maakt 'raakt\_prijs' ook leesbare maar nog verouderde reeksen kunstmatig actueel, waardoor in mijn Netflix-proef een tweede verouderde kopie van hetzelfde verslagbewijs het voorbehoud onderdrukte terwijl de werkelijke 'prijsreeks' beide kopieën overslaat en de belegger dus geen zeke…
  - Tegelijk met de controles (item #15714): controles green in 329 s, review in 187 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `0973e69abe81`, spec `dddcb00d4072`, bevindingen: 1
  - middel: De applicatie vraagt alle ophaaltijden vooraf afzonderlijk op, zelfs tweemaal voor een onleesbare gekozen levering, terwijl Normalisatie bij die levering of ontbrekende jaarcijfers zonder tijdvergelijking beslist en de startversie deze databasevragen oversloeg.
  - Tegelijk met de controles (item #15721): controles green in 441 s, review in 132 s

#### Acceptatieproeven

- Versie `ea0c49e850f2`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
