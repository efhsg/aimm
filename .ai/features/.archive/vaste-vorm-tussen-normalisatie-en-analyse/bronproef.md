# Bronproef: een vaste vorm tussen Normalisatie en Analyse

29 december 2026, op `730b973` (live). De proef leest alleen: de code en, op de live app, de opgeslagen reeksen en
uitkomsten van de twaalf ondernemingen. Zij wijzigt niets.

## Wat Normalisatie nu levert

`normalisatie.normaliseer` geeft per levering één reeks. Bij de twaalf ondernemingen heeft een reeks 18 velden op het
hoogste niveau. Geen bestand beschrijft welke velden er zijn en voor wie.

| Veld van de reeks | Bij | Komt ongewijzigd in de uitkomst van Verdienkracht | Voor wie |
|---|---|---|---|
| `model`, `reden`, `bevestigd`, `opgehaald_op`, `publicatiekeuze`, `bron` | 12 | ja | stand en herkomst van de levering |
| `grondslag`, `grondslagbewijs`, `verslag` | 12 | ja | de verslaggevingsgrondslag met haar bewijs |
| `jaren` | 12 | ja | de jaarcijfers voor elke analyse |
| `onbereikbaar` | 5 | ja | bronbestanden die ontbraken |
| `per_aandeel` | 12 | nee | Prijs |
| `aandeelhouders`, `uitkering`, `weerbaarheid` | 11 | nee | onderdelen van Verdienkracht en Prijs, die zelf bewaren wat zij tonen |
| `boekwaarde` | 1 | nee | Prijs van een bank |
| `verslagtekst` | 11 | nee | Duiding |
| `verversing` | 12 | nee | Normalisatie zelf |

De twaalf reeksen zijn samen 10,6 MB, de uitkomsten van Verdienkracht 9,4 MB en de kernen 0,4 MB.

## Drie plekken waar de vorm niet vastligt

**1. Normalisatie weet wat Prijs leest.** [`normalisatie.kern`](../../../../backend/aimm/normalisatie/__init__.py) kiest
het korte deel van een reeks waarmee Mijn aandelen snel opent. De lijst `_KERN` noemt
`per_aandeel.winst`, `verslagen`, `voor_esef`, `zonder_winst` en `tussentijds`, omdat
[`analyse/prijs._herkomst`](../../../../backend/aimm/analyse/prijs.py) en de prijsbronnen ze lezen. De docstring zegt het
zelf: "Leest een van hen een ander veld, dan hoort dat hier ook." Leest Prijs later een ander veld en blijft de lijst
gelijk, dan geeft de kern een andere herkomst dan de hele reeks. Mijn aandelen toont dan geen koers / winst of een
oude. Dat faalt veilig en één regel in `test_prijs` bewaakt het. Voor de prijsgegevens noemt Analyse haar kern al
zelf (`gegevenskern`, `prijskern`); alleen voor de reeks niet.

**2. Analyse neemt de reeks over met een uitsluitlijst.**
[`analyse.analyseer`](../../../../backend/aimm/analyse/__init__.py) kopieert de hele reeks in de uitkomst, behalve zeven
velden die zij bij naam uitsluit. Een nieuw veld van Normalisatie komt dus vanzelf in de uitkomst, in het kenmerk van
die uitkomst en in wat Opslag bij een gesprek bewaart. De lijst noemt nu ook `verslagtekst` en `verversing`, die
nooit voor Analyse bedoeld waren. Elf velden komen mee.

**3. Een private naam is een interface.** In de productiecode importeren 26 regels een naam met een voorloopstreep
uit een andere module, en 8 plekken lezen er een via de modulenaam. Alle gevallen liggen binnen één module van de
architectuur: 31 binnen Normalisatie en 3 binnen Analyse. Geen enkel geval kruist de grens tussen Normalisatie en
Analyse.

| Naam | Uit | Gebruikt door |
|---|---|---|
| `_bedrag` | `ondernemingen/groepsstaat.py` | 7 modules |
| `_getal`, `_feit`, `_jaarlang`, `_jaarfeiten`, `_jaren`, `_verslag`, `_IFRS`, `_controle` | `per_aandeel.py` | 9 modules |
| `_MAANDEN`, `_MOMENT`, `_JAAR`, `_VALUTA`, `_Html`, `_op`, `_raster`, `_delen`, `_los`, `_schoon`, `_valutacode` | `lezers/toelichting.py` | `lezers/jaarverslag.py`, `lezers/banktoelichting.py` |
| `_BALANS`, `_balans`, `_kortlopend`, `_jaar`, `_herziening`, `_invoer`, `_met_bedrag`, `_presentatieregels`, `_per_soort` | modules onder `ondernemingen/` | `ondernemingen/__init__.py` en drie andere |
| `_som`, `_d`, `_json`, `_koers`, `_nl`, `_plaats` | `analyse/kasstroom.py`, `analyse/waardering.py` | `uitkering.py`, `prijsgrenzen.py`, `positie.py` |

De telling is met een zoekpatroon gemaakt; `_replace` van een namedtuple is geen private naam en telt niet mee.
De tests gebruiken daarnaast ruim dertig private namen. Die vallen buiten deze proef.

**4. De applicatie gebruikt 41 publieke namen van Normalisatie.** Geteld in `app.py`, `bronlevering.py`, `dialoog.py`,
`werkproces.py` en `opruimen.py`. Zij gaan over identiteit en koppeling, over welke bronnen nodig zijn, over
normaliseren en kiezen en over meldingen bij de keuze.

## Toets aan de vier criteria

De maatstaf is een betrouwbare kwaliteits- en prijsanalyse. Deze stap levert geen nieuw gegeven en wijzigt geen
bedrag. Zij verkleint de kans dat een latere stap er ongemerkt een wijzigt of laat verdwijnen.

| Criterium | Oordeel nu | Reden |
|---|---|---|
| 1. Permanent | deels | Plek 1 rust op één testregel en een docstring; plek 2 op een lijst die bij elk nieuw veld moet meegroeien; plek 3 bewaakt niets. |
| 2. Generiek | voldoet | Geen van de drie plekken kent een onderneming of bron. |
| 3. Robuust | deels | Een onbekend veld wordt stil overgenomen. Een vergeten veld in de kern faalt veilig maar stil: koers / winst verdwijnt zonder reden uit Mijn aandelen. |
| 4. Voldoende | niet van toepassing | De stap voegt geen veld toe en haalt er geen weg. |

**Aanpassing bij 1 en 3.** Elke lezer noemt zelf welke velden van de reeks hij nodig heeft, en Analyse neemt over wat
zij bij naam noemt. Een private naam blijft binnen haar module; na de oplevering bewaakt de architectuurcontrole dat.

## Wat bewust niet wordt gedaan

- **De 41 publieke namen terugbrengen of verdelen.** Zij vormen samen de ene ingang van Normalisatie. Een andere
  indeling verandert geen uitkomst en raakt elke aanroep in de applicatie. De winst weegt niet op tegen het risico.
- **Private namen in de tests.** Een test die een private functie aanroept, breekt bij een herindeling, maar bewaakt
  intussen wel iets. Opruimen levert de belegger niets op.
- **Een typebeschrijving van elk veld binnen `jaren`.** De modellen verschillen daar terecht. Vastleggen op het
  hoogste niveau volstaat om lekken te voorkomen.

## Aannames en risico's

- **Een hernoeming raakt veel bestanden.** Een gemiste verwijzing breekt bij het laden en bij de controles, niet
  stil. De vergelijking van alle cijferpakketten met de startversie toont of een bedrag is gewijzigd.
- **Een oudere opgeslagen reeks** kan een veld missen dat Analyse nu bij naam noemt. Dat mag de berekening niet
  afbreken: het veld is dan afwezig, zoals nu.
- **Het kenmerk van een uitkomst** is een hash over haar inhoud. Blijft de uitkomst gelijk, dan blijven eerdere
  gesprekken geldig. Verandert de vorm toch, dan kost dat de belegger de koppeling met eerdere gesprekken.
