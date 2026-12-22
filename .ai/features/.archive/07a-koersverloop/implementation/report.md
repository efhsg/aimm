# Verslag — koersverloop

## Resultaat

**Prijs** begint met de koersgrafiek: laatste slotkoers, Alles, 10, 5, 3 of 1 jaar, begin, einde en verandering zonder
dividend. Ook banken, verzekeraars en noteringen zonder jaarcijfers krijgen haar. Ontbreekt alleen de dagwisselkoers, dan
toont koers / winst de laatst berekenbare dag. De beurswaarde kan ook op verklaringen elders in het jaarverslag rusten.

| Beslissing | Waar |
|---|---|
| Begin van de notering, splitsingen en welk deel vergelijkbaar is | `normalisatie/koersreeks.py` |
| Verandering per periode en de terugval van koers / winst | `analyse/prijs.py` |
| Bewijs van één klasse in het volledige verslag | `normalisatie/lezers/jaarverslag.py` |
| Volledige koersreeks en handel per ISIN | `ophalen/eodhd.py`, `handel` in `ophalen/esef.py` |
| Scherm | `koersgrafiek.tsx`, `prijs.tsx` |

**Begin van de lijn.** De automatische bron is ESMA FIRDS, met alle aandelen en certificaten van dezelfde LEI.

1. Noemt FIRDS de beurs zelf, dan begint de lijn op haar eerste handelsdag.
2. Zo niet, dan telt of andere handelsplaatsen een eerdere ISIN op één dag door deze ISIN vervingen. Dat bewijst een
   wisseling, niet de eerste dag op deze beurs. De lijn begint daarom pas de dag erna.
3. Geeft FIRDS geen datum of geen antwoord, dan telt een voltooide vervanging van aandelen met datum uit het nieuwste
   opgeslagen jaarverslag. Die datum is geen eerste beursdag. De lijn begint daarom pas na de zeven dagen waarbinnen beurzen overgaan.
4. Ontbreekt ook die aanwijzing, dan blijft de hele reeks staan met een zichtbaar voorbehoud.

De vroegste datum over alle markten telt nooit: voor de certificaten in New York is dat 27 januari 2022, vóór de wisseling.

**Splitsingen.** Per splitsing moeten de geleverde koers én de verhouding met de gecorrigeerde koers van EODHD hetzelfde
uitwijzen: nog niet verwerkt of al verwerkt. Anders begint de lijn na de splitsing, met de reden. De opvraag loopt net als de
koersen vanaf 1900. Buiten de gedekte periode, of als EODHD's correctie zonder gemelde splitsing meer dan een factor 1,2
verspringt, begint de lijn erna. Een eerder opgeslagen splitsingsbestand telt pas vanaf 1990 als gedekt.

**Eén klasse.** Het bewijs is de verklaring over één klasse plus de kapitaaltabel op het verslageinde. Noemt het verslag
preferente of uitgestelde aandelen, dan blijft de beurswaarde open, behalve in drie vormen: ze zijn van een dochter of deelneming,
er staan er nul uit, of er is alleen een bevoegdheid tot uitgifte (`normalisatie/lezers/aandelensoort.py`). De lezer hoeft dus geen
bezit te herkennen. Een onbekende formulering levert geen bewijs op.

## Bewijs

Echte leveringen van EODHD, FIRDS en `loop-65`, op 22 december 2026:

| Notering | Lijn begint | Verandering | Grond |
|---|---|---:|---|
| Shell Amsterdam | 31 januari 2022, 22,57 EUR | +102,4% | XAMS in FIRDS |
| Shell Londen | 1 februari 2022, 19,466 GBP | +95,8% | wisseling op 26 handelsplaatsen op 31 januari |
| Shell New York | 1 februari 2022, 52,68 USD | +80,9% | wisseling op 10 handelsplaatsen op 31 januari |
| Unilever Londen | 10 december 2025 | +5,1% | wisseling op 26 handelsplaatsen op 9 december |
| ING Amsterdam | 22 juli 2016 | +166,4% | XAMS in FIRDS |
| Netflix, Apple | eerste koers | zichtbaar | met voorbehoud |

De koersen van 28 januari 2022 vallen in Londen en New York weg, en ook die van 31 januari.

- **Zonder antwoord van FIRDS** begint Shell op 7 februari 2022: Amsterdam +87,2%, Londen +84,9%, New York +71,0%. Het scherm
  noemt de vervanging op 29 januari 2022 met citaat. Zonder die passage blijft de reeks vanaf 1986 staan, met voorbehoud.
- **Splitsing buiten de dekking.** Slotkoersen 100 en 50 met tweemaal 50 gecorrigeerd geven geen daling meer: de lijn begint
  bij 50. Apple loopt met de splitsing van 1987 vanaf 1980; met een splitsingsbestand vanaf 1990 pas vanaf 26 oktober 1987.
- **Mislukte koersopvraag** bij winst in dollars: Prijs toont 3,00 USD winst per aandeel over 2025 en bij koers, wisselkoers,
  koers / winst en beurswaarde de reden.
- **Controlevenster** Shell Amsterdam, 23 november tot en met 22 december: 42,83 naar 45,675 EUR, dus +6,6%.
- **Koers / winst** Shell Amsterdam: 15,9 op 21 december (44,62 EUR, 1,07044). Met 1,07000 op 22 december: 16,3 op die dag.
  Zonder passende wisselkoersen valt alleen koers / winst weg.
- **Beurswaarde** met de Londense levering: 45,675 × 5.602.185.325 = 255.880 miljoen EUR. De spec noemt 255.983 miljoen bij
  het aantal uit de Amsterdamse levering.
- **Eén klasse** in het echte verslag van Shell: bewezen, met beide passages onder **Herkomst**. Aangepaste verslagen zonder de
  verklaring, met de tabel over 2024, met een preferente regel, met uitstaande preferente aandelen in een zin, ook
  zonder stemrecht, of met twee klassen bewijzen haar niet. Alleen een bevoegdheid om preferente aandelen uit te geven verandert niets.
  TotalEnergies blijft bewezen; Ahold, Heineken, ASML en Airbus blijven open.
- **Echte vermeldingen.** Beide pakketten van Shell over 2025 (GB en NL) noemen zulke aandelen vijftien keer: dertien keer bij
  deelnemingen, eenmaal in de legenda daarvan en eenmaal als bevoegdheid. Alle vijftien zijn verklaard; de stand is bewezen.
- **Vergelijkende proef** met de tekst van dat verslag, dezelfde verklaring en tabel en één toegevoegde zin:

  | Toegevoegde zin | Beurswaarde |
  |---|---|
  | geen | 255.880 miljoen EUR |
  | The Company has 10 million preference shares outstanding with no voting rights. | open, met reden |
  | No voting rights attach to preference shares in issue. | open, met reden |
  | The Company has 10 million preference shares, none of which were issued during the year. | open, met reden |
  | The Company has 10 million 6% cumulative preference shares. | open, met reden |
  | The subsidiary has 10 million preference shares outstanding. | 255.880 miljoen EUR |
  | ABC, a wholly owned subsidiary of the Company, has 10 million preference shares outstanding. | 255.880 miljoen EUR |
  | No preference shares are outstanding. | 255.880 miljoen EUR |
  | The Board may issue preference shares. | 255.880 miljoen EUR |
- **Netflix** bij de splitsing van tien voor één: geleverd 1.112,17 en 110,29, in de lijn 111,217 en 110,29. Met al verwerkte
  koersen volgt geen tweede deling. Zonder splitsingshistorie begint de lijn op 17 november 2025.
- **Scherm** op 1280 en 375 pixels: geen overloop, de tegels blijven gelijk en een andere periode geeft nul verzoeken.

`backend/tests/test_prijs.py` bewaakt de begindag, splitsingen, de vervanging uit het verslag, de terugval en het bewijs van één klasse.

Herhalen: `sh scripts/klaarzetten.sh SHEL.LSE INGA.AS`, wijzig Shell naar Amsterdam en open **Prijs**.

## Wat overblijft

- **Eén dag minder in Londen en New York.** Geen gebruikte bron koppelt de koers van 31 januari 2022 aan de nieuwe effecten.
- **Buiten FIRDS.** Een ISIN-wissel op een Amerikaanse beurs die geen Europese handelsplaats meldt, blijft onzichtbaar. Het
  voorbehoud staat dan in beeld, tenzij het jaarverslag een vervanging meldt.
- **Vervanging uit het jaarverslag.** Alleen het nieuwste Engelstalige ESEF-verslag telt, en niet bij banken en verzekeraars.
  Antwoordt FIRDS niet, dan vraagt een volgende keer openen het opnieuw.
- **Bewijs van één klasse blijft streng en Engelstalig.** Een andere formulering laat de beurswaarde open, ook als er niets uitstaat. Voorbeelden:
  "has not issued any preference shares", ingetrokken aandelen en een dochter die alleen bij naam wordt genoemd. Soorten met een
  andere naam, zoals prioriteitsaandelen, herkent de lezer alleen in de kapitaaltabel.
- **Kleine splitsingen.** Bij een splitsing als negen voor acht kan de gewone dagbeweging de controle vertroebelen. Dan wordt de
  lijn korter, zoals bij Air Liquide in 2002.
- **Zwaardere bestanden.** De volledige koersreeks en wisselkoersen zijn elk ongeveer 1 MB per opvraag. Zolang de
  dagwisselkoers ontbreekt, haalt elk openen die reeks opnieuw op.

<!-- promptmanager-loop-run-trace run=708 -->
## Runspoor AIMM #113

Dit runspoor vat het opgeslagen bewijs van AIMM #113 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #113
- Keten: `Implementation`
- Branch: `delivery/run-708-07a-koersverloop` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `ba532c5b2901`, spec `5f96374f00b0`

### Release

- Releasecommit: `eb2c3c2f21d3`
- Mergecommit: `500be15e9ed7`
- Gedeployde commit: `500be15e9ed7`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `ba532c5b2901`, spec `5f96374f00b0`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `ba532c5b2901`, spec `5f96374f00b0`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `ba532c5b2901`, spec `5f96374f00b0`
- Eerdere controlerondes: 3

### Hoofdbranch

- Hoofdbranch `d818a0646811` samengevoegd na de acceptatie: merge `eb2c3c2f21d3`
- Controles op het samengevoegde resultaat (item #12306): overgenomen van item #12295, de hoofdbranch bracht alleen Markdown

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 5, gecontroleerde versie inhoud `53aee908c746`, spec `5f96374f00b0`, bevindingen: 4
  - hoog: Bij een eerste mislukte FIRDS-opvraag negeert de normalisatie de beschikbare aanwijzing voor de ISIN-wisseling in Shells opgeslagen jaarverslag, waardoor ik met de echte Amsterdamse levering zonder het bestand handel onder Alles +827,7% vanaf 1986 kreeg in plaats van +102,4% vanaf 31 januari 2022 e…
  - hoog: De koersopvraag begint in 1900 en de splitsingsopvraag pas in 1990, terwijl de normalisatie alle eerdere dagen als gecontroleerd behandelt, waardoor een oudere twee-voor-één-splitsing met geleverde koersen 100 en 50 en gecorrigeerde koersen beide 50 in mijn proef een fictieve daling van 50% geeft e…
  - hoog: De lezer verwerpt een volledige tegenstrijdige zin zodra ergens een ontkenning of het woord rights staat, waardoor ik met de gewone klasse en kapitaaltabel uit de proef plus ‘The Company has 10 million preference shares outstanding with no voting rights.’ toch de stand bewezen kreeg en een belegger…
  - hoog: Als bij een onderneming met een andere winstvaluta de eerste koersopvraag mislukt, geeft \_wisselkoers alleen een reden terug en roept de nieuwe rij dag(undefined) aan, waardoor Intl.DateTimeFormat een RangeError veroorzaakt en de hele prijspagina met de nog beschikbare jaarwinst en foutmelding kan …
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `b75498f00dcb`, spec `5f96374f00b0`, bevindingen: 2
  - hoog: Met de klasseverklaring en kapitaaltabel uit de proef plus ‘No voting rights attach to preference shares in issue.’ kreeg ik opnieuw ‘bewezen’ en een beurswaarde van 255.983 miljoen EUR, doordat de ontkenning van het stemrecht ook de uitstaande preferente aandelen wegfiltert en de belegger daardoor…
  - middel: De nieuwe controle op uitstaande aandelen omzeilt de uitsluiting van dochterondernemingen, waardoor ‘The subsidiary has 10 million preference shares outstanding.’ bij verder volledig bewijs de beurswaarde laat verdwijnen met de onjuiste melding dat de uitgevende onderneming meerdere soorten aandele…
  - Tegelijk met de controles (item #12281): controles green in 63 s, review in 66 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `ca7fd86c8ff8`, spec `5f96374f00b0`, bevindingen: 3
  - hoog: Met de twee bewijzen uit de bronproef en ‘The Company has 10 million preference shares, none of which were issued during the year.’ verandert het oordeel van ‘meer’ naar ‘bewezen’ en verschijnt 255.983 miljoen EUR, doordat de lezer een jaar zonder nieuwe uitgiften verwart met het ontbreken van best…
  - hoog: Bij ‘The Company has 10 million 6% cumulative preference shares.’ herkent de nieuwe lezer door het gebruikelijke dividendpercentage de bestaande preferente klasse niet meer, waardoor mijn proef van ‘meer’ naar ‘bewezen’ ging en de belegger de waarde van de gewone aandelen als volledige beurswaarde …
  - middel: Bij de gebruikelijke vermelding met bedrijfsnaam ‘ABC, a wholly owned subsidiary of the Company, has 10 million preference shares outstanding.’ blijft het oordeel ‘meer’, waardoor de beurswaarde ondanks volledig bewijs verdwijnt en de belegger ten onrechte leest dat de moeder meerdere soorten aande…
  - Tegelijk met de controles (item #12288): controles green in 59 s, review in 71 s
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `ba532c5b2901`, spec `5f96374f00b0`, bevindingen: geen bevindingen

### Acceptatieproeven

- Versie `cbc05fdbefa8`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-22 21:30:42: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
