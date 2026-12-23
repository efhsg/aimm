# Behoud relevante bronmeldingen en onderscheid afwezigheid van leesfouten

## Symptoom

Na [#147](../.archive/broncache-lezen-en-koppelen/report.md) kan een belegger bij een
fout in een oude levering het voorbehoud bij de getoonde cijfers verliezen.
Een beheerder kan bij geweigerde toegang ten onrechte lezen dat een bestand
ontbreekt. Beide fouten zijn op `bcccb67` gereproduceerd met nagebootste fouten.

## Oorzaak en bronproef

- [melding](../../../backend/aimm/app.py) kiest met `or` tussen onafhankelijke
  redenen. Geef een oudere en een gekozen nieuwere reeks mee. De gekozen reeks
  meldt onder `onbereikbaar` het jaarverslag 2025. Zonder leesfout zie je het jaar
  en dat alleen afhankelijke uitkomsten openblijven. Met een GLEIF-leesfout
  bij de oudere levering verdwijnt die hele toelichting. Ook een nog geldige
  opvraagfout en de aanwezigheidscontrole kunnen andere informatie verdringen.
- Laat alleen in een proef de bestandscontrole (`os.stat`) van GLEIF bij
  Shell Amsterdam, levering `7012c9d6e20c`, falen met PermissionError.
  [Broncache](../../../backend/aimm/opslag.py) meldt bij controle van de levering
  ‘1 bestanden ontbreken’. De gebruikte ja/nee-vraag aan het bestandssysteem
  verliest de oorzaak. Ook bij het kiezen tussen een eigen en gedeelde cache
  kan een leesfout zo voor afwezigheid doorgaan.

## Gewenst gedrag

De belegger begrijpt welke cijfers bruikbaar blijven, welke beperking erop rust
en wat er misging. De beheerder kan de juiste bron herstellen.

- Normalisatie blijft de gegevensbasis op dezelfde manier kiezen. Behoud de
  betekenis van elk voorbehoud. Maak bij de getoonde cijfers duidelijk wat
  ontbreekt en welke uitkomsten daardoor openblijven. Is de nieuwste levering
  niet gekozen, vermeld dan ook waarom.
- Geef geldige meldingen samen door, elk bij de juiste levering of opvraag.
  Vermijd herhaling van dezelfde oorzaak via meerdere routes. Een mislukking
  elders maakt bruikbare cijfers niet ongeldig. Behoud de bestaande
  geldigheidsregels. Maak onderscheid tussen de oorzaak van een mislukte
  opvraag en wat nu nog onleesbaar is.
- Opslag onderscheidt bij het zoeken, controleren en lezen van bronbestanden
  bevestigd ontbreken van onvoldoende toegang of andere leesfouten. Houd de
  werkelijke oorzaak en beschikbare broncontext vast, ook voor een bevestiging.
  Alleen vastgestelde afwezigheid rechtvaardigt de bestaande terugval.
  Onzekerheid leidt niet tot stil overslaan, een nieuwe bronvraag of overschrijven.
  Opgeslagen cijfers blijven beschikbaar als bijwerken niet lukt.
- Los dit op bij de bestaande eigenaren. Volg het gedrag ook door de aanroepers
  die deze informatie doorgeven, tot en met de schermen en het cijferpakket.
  Geen wijziging van financiële regels, sleutelkeuze of bewaarbeleid.
  Geen extra controlelaag of nieuw meldingssysteem.

## Acceptatie

1. Herhaal de combinatieproef bij openen. Controleer het voorbehoud en de
   leesfout apart, samen en na herstel van elk van beide. Toon op de bestaande
   gebruikersroute ook het volgende zonder dubbeltelling of tegenspraak.
   - In de getoonde levering ontbreekt alleen jaarverslag 2025, in de nieuwere
     ook 2024. Het is duidelijk waarom de nieuwere afvalt, dat 2024 bruikbaar
     blijft en dat alleen uitkomsten die van 2025 afhangen openblijven.
   - Laat een verversing stranden op een leesfout. Herstel de toegang en open
     zonder nieuwe levering. De mislukte verversing en haar oorzaak blijven
     zichtbaar, zonder te suggereren dat de bron nog onleesbaar is. Controleer
     dat de opvraagfout verdwijnt zodra er een levering is opgehaald na het
     begin van die opvraag.
2. Vergelijk op dezelfde invoer aanwezig, werkelijk afwezig en geweigerde toegang.
   Controleer bij een leesfout ook de terugval tussen caches, de bevestiging
   en de route via de database. Ook met geweigerde toegang tot dat bestand
   start de app en toont ze de opgeslagen cijfers.
   De melding benoemt oorzaak, levering en bron waar bekend. Geen interne
   fout of ongewenste bronvraag. Laat de echte gedeelde cache ongemoeid.
3. Vergelijk de geraakte routes vóór en na met de bestaande proeven. Controleer
   dat bij normale invoer dezelfde leveringen en analyses beschikbaar zijn.
   Rapporteer wat de tegenproeven aantonen en welke risico’s overblijven.
   Hergebruik bestaande tests volgens [CLAUDE.md](../../../CLAUDE.md).

## Reparatie

**Oorzaak.** `melding` koos één reden waar er meer konden gelden. Opslag vroeg met `is_file`, `is_dir` en `exists`
of iets bestaat. Die geven ook bij geweigerde toegang ‘nee’, waardoor de oorzaak verdween en een terugval kon volgen.

**Herstel bij de bestaande eigenaren.**

- [Opslag](../../../backend/aimm/opslag.py) kent één bestaanscontrole. Alleen bevestigd ontbreken telt als afwezig,
  ook bij de terugval van de eigen naar de gedeelde cache en vóór het bewaren of publiceren. Elke leesfout wordt een
  `Bronfout` met levering, bron, begin van de SHA-256 en oorzaak. `gebreken` vervangt `ontbrekend`.
- [Normalisatie](../../../backend/aimm/normalisatie/__init__.py) noemt eerst wat aan de getoonde cijfers ontbreekt en
  daarna waarom de nieuwste levering is afgevallen, met alleen het verschil als dat duidelijk is. De keuze is gelijk.
- [De applicatie](../../../backend/aimm/app.py) voegt voorbehoud, opvraagfout en actuele bronfouten samen. Een
  opvraagfout staat er met haar tijdstip en in de verleden tijd; wat nu geldt, volgt na ‘Op dit moment’. Alleen
  hetzelfde bestand met dezelfde oorzaak wordt ingekort. Bij een andere oorzaak staan beide er.
- Openen start geen bronvraag voor een levering die er is maar niet te lezen is. Een onleesbare levering van vóór de
  registratie houdt de start niet tegen en gaat voor een nieuwe opvraag.
- Opruimen stopt ook bij een onzeker bestand. De beheeropdracht ziet een leesfout niet aan voor een ontbrekende koppeling.
  De schermen en het cijferpakket gebruiken dezelfde melding en zijn niet gewijzigd.

**Bewijs.** Invoer: Shell `7012c9d6e20c`, GLEIF `6f00f17620e8`. De gedeelde cache was alleen-lezen gekoppeld.

| Proef | Uitkomst |
|---|---|
| `os.stat` nagebootst: aanwezig, afwezig, geweigerd | Aanwezig: geen melding. Afwezig en geweigerd: elk de eigen oorzaak bij register, start, openen en verversen. De app start, de analyse blijft gelijk, geen bronvraag |
| Map met echte rechten gesloten in de eigen testopslag, in de browser | De cijfers en de oorzaak blijven zichtbaar. Dit bracht een resterende ‘Interne fout’ bij het opschonen vóór een opvraag aan het licht; die is hersteld en opnieuw beproefd |
| Voorbehoud en leesfout, apart, samen en na herstel van de toegang | Beide blijven naast elkaar staan, ook in het cijferpakket. Zonder voorbehoud blijft alleen de leesfout |
| Getoond mist 2025, nieuwer mist ook 2024 | ‘Daarin ontbreekt ook jaarverslag 2024 (NL). De getoonde cijfers bevatten 2024 wel.’ Alleen wat op 2025 rust, blijft open |
| Verversing strandt, toegang hersteld, opnieuw geopend | Alleen ‘De opvraag van … is mislukt’ met de oorzaak; zij vervalt bij een levering van na het begin van die opvraag |
| Eerst ontbrekend, daarna geweigerd, en omgekeerd | Beide oorzaken staan er; bij een gelijke oorzaak staat zij er eenmaal |
| Bevestiging van A in de overgangsproef, map gesloten | `Bevestiging NLPROEF09HB1 PROEFB.AS van levering 5 · EODHD …` met de oorzaak |
| Eigen map geweigerd, bestand wel in de gedeelde cache | Geen terugval en geen overschrijving |
| Opslagcontrole op `5c41a4a` en op de reparatie | 35 van 35 groen; zelfde uitvoer, op de rekentijden na |
| `check.sh` en `architectuur.sh` | 279 tests geslaagd, geen schendingen |

De bestaande meldingstest bewaakt nu ook de combinatie en de wisselende oorzaak. Er kwam geen test bij.

**Grenzen.**

- De leveringen met een ontbrekend jaarverslag zijn nagebootst op de echte reeks van Shell. Er is niets live opgehaald.
- Openen controleert of bestanden er zijn, niet of elke inhoud leesbaar is. Een bestand met alleen gesloten
  leesrechten valt daarom pas op bij bijwerken of verversen.
- De overname van leveringen van vóór de registratie bij een leesfout is niet apart beproefd.
- Een leesfout in het register stopt, net als een ontbrekend bestand voorheen, het ophalen voor elk aandeel.
- De opslagcontrole kan bij uitvoer naar een bestand een informatieregel dubbel tonen. Zonder uitvoerbuffer trad dat
  niet op. Het script is niet gewijzigd.

### Aanvulling: meer verslagen over hetzelfde boekjaar (R1-F1)

**Oorzaak.** De uitleg bij een afgevallen levering herkende een ontbrekend verslag aan soort, boekjaar en einde.
Shell publiceerde over 2021 een Brits en een Nederlands verslag. Die telden als één, waardoor het extra ontbrekende
verslag verdween en de slotzin ‘Zij bevat geen bruikbare jaarcijfers’ overbleef. De keuze telt ze wel apart.

**Herstel.** [Normalisatie](../../../backend/aimm/normalisatie/__init__.py) vergelijkt nu de hele vermelding, elk
eenmaal, net als de keuze. Mist de nieuwste levering meer bestanden, dan noemt de uitleg dus altijd minstens één
verschil. De zin dat de getoonde cijfers een jaar wel bevatten, vervalt als over dat jaar ook daar een bestand ontbreekt.

**Bewijs.** Volledige normalisatie van Shell `7012c9d6e20c`, met alleen in het geheugen weggelaten verslagen over 2021.
De nieuwere levering mist beide verslagen en bevat zes boekjaren. De keuze bleef in elk geval gelijk.

| Getoonde levering mist | Uitleg vóór | Uitleg na |
|---|---|---|
| Brits | Zij bevat geen bruikbare jaarcijfers | Daarin ontbreekt ook jaarverslag 2021 (NL) |
| Nederlands | Zij bevat geen bruikbare jaarcijfers | Daarin ontbreekt ook jaarverslag 2021 (GB) |
| Niets | Noemt beide verslagen; 2021 staat wel in de getoonde cijfers | Gelijk |

`check.sh` (279 tests) en `architectuur.sh` slagen. De bestaande meldingstest bevat nu ook dit geval. Normaliseren en
kiezen zijn niet gewijzigd, dus de opslagcontrole hierboven is niet herhaald.

**Grens.** Komt hetzelfde verslag er in het register later met een extra land bij, dan geldt het als een andere vermelding.
De uitleg noemt dan alle ontbrekende bestanden van de nieuwste levering, zonder onderscheid.

### Aanvulling: een mislukking elders is geen mislukte verversing (R2-F1, R2-F2)

**Oorzaak.** Elke meldtekst gold als fout. Een leesfout bij alleen een oudere levering gaf daardoor de status ‘mislukt’
en de kop ‘Jaarcijfers vernieuwen mislukt’, ook bij volledige en actuele cijfers. Hetzelfde gold voor een ontbrekend
bestand van de gekozen levering terwijl haar cijfers al waren bijgewerkt.

**Herstel.**

- [De applicatie](../../../backend/aimm/app.py) meldt alleen een fout bij een voorbehoud, een geldige opvraagfout of een
  onleesbare levering die de getoonde cijfers of hun actualiteit raakt: de gekozen, een nieuwere, of elke levering als
  er geen cijfers zijn. Elk ander gebrek aan een bronbestand is een `opmerking`; de status blijft dan ‘gereed’.
- De [gedeelde melding](../../../frontend/app/verslagmelding.tsx) toont die opmerking neutraal op beide tabbladen en in het
  cijferpakket, onder ‘Niet elk bronbestand is beschikbaar.’ Bron, levering en oorzaak blijven zichtbaar.
- De [beheeropdracht](../../../scripts/broncache.py) geeft rond het bewaren ook een leesfout van Opslag door als gerichte stop.
- De bestaanscontrole van Opslag telde een map op de plaats van een bronbestand als aanwezig. Dat is nu een leesfout.

**Bewijs.**

| Proef | Uitkomst |
|---|---|
| Browser: Shell met 7 boekjaren, geen reden en geen onbereikbaar verslag; alleen GLEIF van de oudere levering geweigerd via maprechten | Status ‘gereed’, geen foutmelding; op beide tabbladen en in het cijferpakket dezelfde opmerking met ‘Geen toegang’ en ‘De getoonde cijfers veranderen hierdoor niet.’ |
| Dezelfde leesfout bij een nieuwere levering | Blijft een fout (bestaande meldingstest) |
| `broncache.main` met `os.stat` geweigerd op alleen `bronnen`, en met een onleesbare map bij het opschonen | `Gestopt: De map … kon niet worden gelezen: Geen toegang`, status 1, geen bronvraag |
| Map op de plaats van een bronbestand, in de eigen en in de gedeelde cache | Controle en bewaren stoppen met ‘op deze plaats staat een map’; geen terugval |
| Opslagcontrole op `5c41a4a` en op deze versie | 35 van 35 groen; dezelfde regels, op de rekentijden na |
| `check.sh` en `architectuur.sh` | 279 tests geslaagd, geen schendingen |

De nieuwere volledige levering in de browserproef is een kopie van de echte reeks met een latere ophaaltijd. Het tabblad
Prijs haalde daarbij de gewone koersbronnen op; er is geen jaarstuk opgevraagd.
