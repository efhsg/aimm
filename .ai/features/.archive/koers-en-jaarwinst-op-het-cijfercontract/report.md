# Koers en jaarwinst op het cijfercontract · verslag

## Resultaat

De kaart **Koers en jaarwinst** leest elk cijfer met naam, formule, status, reden, voorbehoud en bron uit de analyse-uitkomst. Kaart, grafiek,
cijferpakket, gesprek en openingsvraag gebruiken hetzelfde cijfer. De kaart zelf is gelijk aan de startversie (`80d9ce8`), ook op 375 pixels.
In de kopieertekst en de cijferlijst staan nu ook de toelichtingen van de kaart die daar ontbraken; zie [Toevoegingen](#toevoegingen).

Bij Bank of America staat in de samenvatting "1 jaar" en in de cijferlijst dat over 2024 3,21 USD telt en dat het verslag over 2025 3,19 USD
noemt: bij de jaarwinst, de beginwinst, de veranderingen en de koers / winst die erop rusten.

## Hoe het werkt

- [koerskaart.py](../../../../backend/aimm/analyse/koerskaart.py) vult de cijfers per periode en wat een reeks deelt. Zij rekent niets uit.
  [koersverantwoording.py](../../../../backend/aimm/analyse/koersverantwoording.py) schrijft waar de koerslijn vandaan komt en waarom zij ergens begint.
- [Normalisatie](../../../../backend/aimm/normalisatie/prijs.py) noemt de bron bij koers, dividend, splitsingen en begin van de notering. De
  schermcode van deze kaart bevat geen bronnaam meer. De zin over de FIRDS-velden met haar link hoort bij dat register en staat in Analyse.
- [koerscijfers.ts](../../../../frontend/app/koerscijfers.ts) beschrijft elke regel met een bedrag eenmaal; de tabel op de kaart en de cijferlijst tonen die allebei.
- Een jaareinde noemt de handelsdag van zijn slotkoers als peildatum en daarnaast het boekjaareinde. Slotkoers, winst en onafgeronde wisselkoers
  staan er als `invoer` bij, zodat elke uitkomst na te rekenen is.
- Analyseversie 47 en prijsversie 41: uitkomsten worden opnieuw berekend en eerdere gesprekken krijgen de bestaande melding. Publicatiekeuze 164:
  de jaarcijfers worden eenmalig opnieuw uit de broncache gelezen, omdat de lezer nu de nieuwe aandelensoort meegeeft. Bij Shell duurde dat 55 seconden.

## Aannames die niet klopten

| Aanname | Waar zij besliste | Nu |
|---|---|---|
| Wat vóór het eerste " · " staat, is de hele waarde | Aanwijzen op de kaart, terugzoeken in de vastgelegde cijfers, de controle van een getal in een antwoord, de lijst met links voor de specialist, de kopie van een antwoord | Een cijfer met twee bedragen noemt ze apart (`waarden`), elk met zijn winstjaar. Beide zoekroutes vergelijken de hele waarde. Een bericht van vóór deze versie blijft vindbaar |
| Analyse kan uit het citaat aflezen wat voor aandeel het nieuwe is | De zin over de omruil bij Shell | De jaarverslaglezer geeft de nieuwe soort mee uit dezelfde herkende zin; Analyse schrijft alleen de toelichting |
| De slotkoers van een boekjaar is van de laatste dag van dat boekjaar | De peildatum van elk jaareinde en de toets of een ISIN-wissel erna kwam | Beide gebruiken de handelsdag van de koers |
| Een getal dat bij een van de twee bedragen past, is bevestigd; het jaar van het jaareinde volstaat als controle | De controle van een getal in een antwoord | Het bedrag telt alleen als het er met zijn eigen winstjaar staat, zoals "18,29 op winst 2024". Anders blijft de uitspraak onbevestigd |
| Opgeslagen jaarcijfers hebben altijd de velden van de nieuwste lezer | De zin over de omruil, als een levering niet te lezen is en de oude jaarcijfers blijven gelden | Ontbreekt de nieuwe soort, dan staat er "één nieuw aandeel" |
| Een formule of afgeronde stap volstaat als herkomst | Jaareinden, koers / winst per dag en de omrekening naar koersvaluta | De invoer staat onafgerond in de uitkomst, ook de wisselkoers van elke dag, met de bron eenmaal bij de reeks |

Bij de herkomst bleek ook dat een stap over een splitsing altijd "÷" schreef, ook als AIMM naar de aandelenbasis van ervoor terugrekent. Daar staat nu "×".

**De vorm is op vier punten uitgebreid** in [cijfer.py](../../../../backend/aimm/analyse/cijfer.py) en [herkomst.py](../../../../backend/aimm/analyse/herkomst.py):
een periode mag alleen een begin- en einddag hebben; `voorbehoud` is een lijst zinnen, ook bij Herinvestering, waar de tekst gelijk blijft; een
reeks draagt ook bron, reden en punten; de herkomst kent uitgeschreven `stappen` en `bronnen`.

## Bewijs

### Samenvoeging met `main` (`730b973`)

- Eén conflict, in de imports van [onderbouwing.tsx](../../../../frontend/app/dialoog/onderbouwing.tsx). `koersperiode` komt uit `koerscijfers.ts` (deze stap) en
  het vangnet gebruikt de gedeelde `Vang` uit `melding.tsx` (`main`). De overige bestanden zijn automatisch samengevoegd.
- De versienummers van deze stap blijven staan: analyse 47, prijs 41 en publicatiekeuze 164. `main` had 46, 40 en 163.
- De typecontrole van de frontend slaagt op het samengevoegde resultaat. De backendtests en de vergelijkingen hieronder zijn in deze stap niet opnieuw gedraaid.

### Herstel, met de opgeslagen gegevens van 29 december 2026

- **Ahold Delhaize, eind boekjaar 2025.** Kaart en gesprek noemen allebei "18,29 op winst 2024 · 13,83 op winst 2025". Van alle 152 cijfers op
  deze kaart waren er vóór het herstel 25 niet terug te vinden, alle jaareinden. Nu zijn ze in beide richtingen vindbaar, net als de 299 van Shell.
- **Uitspraken over Ahold eind 2025.** "18,29 op winst 2024" en "13,83 op winst 2025" worden bevestigd, apart en samen in één zin. Verwisseld
  ("13,83 op winst 2024", "18,29 op winst 2025"), zonder winstjaar erachter, bij een ander jaareinde of met een ander bedrag blijven zij onbevestigd.
  De specialist krijgt elk bedrag met zijn winstjaar in de linktekst.
- **Koersdag.** Peildatum 24 december 2025 (slotkoers 34,57 EUR), boekjaareinde 28 december 2025. De kaart toont nog steeds het boekjaareinde.
- **Shell, omruil.** Het jaarverslag is opnieuw gelezen uit de broncache. In de jaarcijfers kwam alleen de soort "gewoon" erbij. De zin "elk A- of
  B-aandeel één gewoon aandeel" is gelijk gebleven.
- **Shell, valuta.** Eind 2025: 31,475 EUR × 1,17566 USD per EUR ÷ 3,00 USD = 12,33. Slotkoers, wisselkoers en winst staan onafgerond in de uitkomst,
  met de link naar het jaarverslag en de bron `EURUSD.FOREX` met ophaaltijd.
- **Shell, per dag.** 29 december 2025: 31,125 EUR × 1,17674 USD per EUR ÷ 2,53 USD = 14,48. De uitkomst heeft per winstvaluta één reeks met de
  gebruikte dagwisselkoersen (bij Shell 2.241 dagen, 61 kB). Alle 77.240 dagen van 56 gevallen volgen uit de opgeslagen reeksen. Op 29 december 2026
  ontbreekt de wisselkoers nog; die dag houdt dezelfde reden.
- **Shell, oude jaarcijfers.** Met de nu opgeslagen jaarcijfers, zonder nieuwe soort, brak de berekening af met een KeyError. Nu slaagt zij, met "elk
  A- of B-aandeel één nieuw aandeel". Verder is de uitkomst gelijk.
- **Narekenen.** 521 uitkomsten aan jaareinden en 28 omrekeningen naar koersvaluta volgen exact uit hun vastgelegde invoer. De twee met een splitsing,
  Netflix 2025 en Alphabet 2022, volgen na de genoemde stap.
- **Verder gelijk.** Vóór en na het herstel zijn alle 280 kaarten per breedte (breed en op telefoonbreedte), 280 openingsvragen, 68 pakketteksten en
  27.639 cijfers letterlijk gelijk, waaronder de 2.538 van deze kaart over 5 jaar. Backendtests (499), typecontrole en architectuurcontrole slagen.
- **Niet getoetst.** Aanwijzen en terugzoeken zijn bewezen met de functies die het scherm gebruikt, op de opgemaakte kaarten; niet door te klikken in
  een draaiende app.

### Bouw

De onderstaande vergelijking met de startversie is van vóór het herstel. Beide versies zijn opnieuw berekend uit dezelfde alleen-lezen kopie van de opgeslagen gegevens van 29 december 2026: 12 aandelen en 44 nagebootste
varianten, zoals met en zonder wisselkoers op de laatste dag, elke reden voor het begin van de lijn, een splitsing, verlies en één koers.

| Vergelijking met de startversie | Uitkomst |
|---|---|
| Kaart in elke periode, breed en op telefoonbreedte | 280 kaarten per breedte, inhoud gelijk |
| Schermopname op 375 pixels, tabel open en dicht, vier aandelen in alle perioden | 40 paren, elk pixelgelijk |
| Cijfers van deze kaart over 5 jaar, 12 aandelen | 2.538, elk met dezelfde naam, periode, waarde, status en schattingsmerk; ook over 10 jaar |
| Alle kaarten samen, met varianten, over 5 en 10 jaar | 27.639 cijfers gelijk; bij andere kaarten ook elke toelichting gelijk |
| Volledige pakkettekst | 68 teksten; geen regel weg of gewijzigd, alleen toevoegingen |
| Openingsvraag | 280 gelijk, op twee namen na (zie Afwijkingen) |
| Punten in de grafiek, 12 aandelen | 84.977 dagkoersen en 30.324 dagen koers / winst gelijk; 2.267 dagen "niet zinvol" dezelfde dagen, elk nu met reden |
| Tekst bij een aangewezen dag | 2.777 dagen als steekproef, gelijk, waarvan 921 "niet zinvol" |
| Backendtests, typecontrole, architectuurcontrole | 499 geslaagd; geen fouten; geen schendingen |

De opnamen tonen de uitgevoerde HTML met de stijlbladen van het project, niet de draaiende app. In één bestaande test kreeg de proefinvoer de
verwijzing die een echt verslag altijd heeft. Er is geen test bijgekomen.

### Proef in twee richtingen

*Weg* maakt elk kenmerk leeg, *erbij* geeft elk kenmerk een merk met de plek van zijn cijfer. Getoetst zijn alle perioden van kaart, pakkettekst,
cijferlijst en openingsvraag.

| Aandeel | Cijfers, per richting | Reekspunten: koers · koers / winst · dag zonder · dividend · splitsing · jaarwinst · jaareinde |
|---|---|---|
| Ahold Delhaize | 152 | 2.676 · 1.225 · 1.451 · 18 · 0 · 5 · 10 |
| Shell | 299 | 5.490 · 1.983 · 3.507 · 86 · 0 · 24 · 9 |
| Netflix | 119 | 6.189 · 4.239 · 1.950 · 0 · 3 · 17 · 10 |
| Bank of America | 360 | 13.577 · 3.733 · 9.844 · 165 · 3 · 17 · 10 |

- **Weg:** geen naam, formule, status, reden, voorbehoud of bron van een cijfer blijft staan. Over blijven vaste uitleg en koppen, de uitkomst in
  woorden (zoals "van verlies naar winst") en de bronpost met "zoals gerapporteerd", een blok dat andere kaarten delen.
- **Erbij:** alle 930 cijfers dragen hun eigen naam, en hun eigen status waar de startversie een status toont. Zonder merken is de tekst weer
  gelijk, op twee gevolgen van de merken na: langere tekst past niet in een grafiekvak, en een reden die twee cijfers delen wordt niet meer samengevoegd.
- Een reekspunt draagt zelf dag, waarde en zo nodig een reden. De kenmerken staan eenmaal bij de reeks en zijn daar getoetst.

### De ingevulde vorm

| Geval | Inhoud |
|---|---|
| Jaareinde, Ahold Delhaize boekjaar 2025 | reeks "Koers / winst eind boekjaar", keer, slotkoers ÷ winst per aandeel, boekjaareinde 28 december 2025. Twee cijfers met peildatum 24 december 2025: "op winst 2024", 18,29 en "op winst 2025", 13,83; beide berekend. Invoer: slotkoers 34,57 EUR, winst 1,89 EUR over 2024 en 2,50 EUR over 2025, elk met de post uit het jaarverslag |
| Dividend, Ahold Delhaize | reeks "Dividend per aandeel", EUR per aandeel, ex-datum, bron EODHD met ophaaltijd. Punt: peildatum 2026-08-07, waarde 0,51 |
| Dagpunt, Shell 11 maart 2021 | "niet zinvol", reden "Over 2020 is er verlies per aandeel. Koers / winst is dan niet zinvol."; 258 dagen delen deze reden |
| Koersverandering, Ahold Delhaize 1 jaar | "Koersverandering zonder dividend", 2025-12-29 tot 2026-12-29, 4,438…%, berekend, (einde ÷ begin − 1) × 100% met de twee slotkoersen als invoer, stap "Geen splitsing toegepast in deze periode." |

## Afwijkingen

- **Twee namen in de openingsvraag** volgen nu de naam op de kaart: "verandering winst per aandeel" en "verandering koers / winst". Eerst stond er
  "verandering van de winst per aandeel" en "verandering van koers / winst". De bedragen zijn gelijk.
- **"Niet zinvol" of open.** Bij verlies op de begindag staat naast de grafiek "niet zinvol", maar in de tabel een streepje en in de cijferlijst "open",
  steeds met de reden. Dat was op de startversie ook zo en is niet gewijzigd. Het gaat om koers / winst aan het begin bij Shell, TotalEnergies en
  Genuine Parts (5 jaar, winst 2020) en Micron (3 jaar, winst 2023, en 10 jaar, winst 2016). Een bedrag is er niet. Erwin houdt deze weergave nu zo; gelijktrekken komt als vervolg op de roadmap.
- **Smal scherm.** In de twee regels met een koersverandering staan percentage en toelichting op 375 pixels in smalle kolommen naast elkaar. Dat
  was al zo en is ongewijzigd gelaten.

## Resterend

- Een antwoord dat het winstjaar anders formuleert, zoals "13,83 op de winst van 2025" of in een aparte tabelkolom, blijft onbevestigd. Dat is de
  veilige kant; AIMM herkent alleen de vastgelegde woorden.
- Bij een beurt van vóór analyseversie 47 is alleen het eerste bedrag van een jaareinde bekend. De controle van het winstjaar geldt daar niet.
- De melding dat het ophalen van een bron is mislukt en de kaart Prijsmaatstaven noemen EODHD en ESMA FIRDS nog in de schermcode. Dat valt buiten deze kaart.
- Geen conflict met de architectuur gevonden.

## Toevoegingen

### Pakkettekst

Bij elke periode staat zo nodig "Voorbehoud bij", de cijfers waarvoor het geldt en de tekst. De kopie en de tekst voor de specialist zijn dezelfde.
Bij Ahold Delhaize, ASML, Sligro, Shell en Disney stonden de toelichtingen al in de tekst.

| Aandeel | Perioden | Tekst |
|---|---|---|
| Bank of America | 1 jaar | Winst 2024: het jaarverslag over 2025 noemt 3,19 USD; 3,21 USD telt. Bij beginwinst, koers / winst aan het begin, beide veranderingen, koersfactor, leeszin en jaareinden |
| Bank of America | 3, 5, 10 jaar, Alles | dezelfde zin, bij de jaareinden |
| Genuine Parts | Alles | Splitsing 3 voor 2 op 10 april 1984: oudere koersen × 2 ÷ 3. Splitsing 3 voor 2 op 28 mei 1987: oudere koersen × 2 ÷ 3. Splitsing 3 voor 2 op 20 april 1992: oudere koersen × 2 ÷ 3. Splitsing 3 voor 2 op 15 april 1997: oudere koersen × 2 ÷ 3. |
| Bank of America | Alles | Splitsing 2 voor 1 op 21 november 1986: oudere koersen × 1 ÷ 2. Splitsing 2 voor 1 op 28 februari 1997: oudere koersen × 1 ÷ 2. Splitsing 2 voor 1 op 30 augustus 2004: oudere koersen × 1 ÷ 2. |
| Micron | Alles | Splitsing 5 voor 2 op 19 april 1994: oudere koersen × 2 ÷ 5. Splitsing 2 voor 1 op 23 mei 1995: oudere koersen × 1 ÷ 2. Splitsing 2 voor 1 op 2 mei 2000: oudere koersen × 1 ÷ 2. |
| TotalEnergies | Alles | Splitsing 4 voor 1 op 18 mei 2006: oudere koersen × 1 ÷ 4. |
| Netflix | Alles | Splitsing 2 voor 1 op 12 februari 2004: oudere koersen × 1 ÷ 2. Splitsing 7 voor 1 op 15 juli 2015: oudere koersen × 1 ÷ 7. Splitsing 10 voor 1 op 17 november 2025: oudere koersen × 1 ÷ 10. |
| Netflix | 10 jaar, 5 jaar, 3 jaar | Splitsing 10 voor 1 op 17 november 2025: oudere koersen × 1 ÷ 10. |
| Alphabet | Alles | Splitsing 1.033 voor 517 op 3 april 2014: oudere koersen × 517 ÷ 1.033. Splitsing 20 voor 1 op 18 juli 2022: oudere koersen × 1 ÷ 20. |
| Alphabet | 10 jaar, 5 jaar | Splitsing 20 voor 1 op 18 juli 2022: oudere koersen × 1 ÷ 20. |
| Nike | Alles | Splitsing 2 voor 1 op 8 oktober 1990: oudere koersen × 1 ÷ 2. Splitsing 2 voor 1 op 31 oktober 1995: oudere koersen × 1 ÷ 2. Splitsing 2 voor 1 op 24 oktober 1996: oudere koersen × 1 ÷ 2. Splitsing 2 voor 1 op 3 april 2007: oudere koersen × 1 ÷ 2. Splitsing 2 voor 1 op 26 december 2012: oudere koersen × 1 ÷ 2. Splitsing 2 voor 1 op 24 december 2015: oudere koersen × 1 ÷ 2. |

In elk van deze regels over een splitsing staan de slotkoers aan het begin, de koersveranderingen en de koers / winst die erop rusten.

### Cijferlijst

Bij 767 van de 2.538 cijfers kwam er tekst bij. "alle" is elke periode die het aandeel heeft; perioden met dezelfde dagen delen hun cijfers.

**Ahold Delhaize (`AD.AS`)**

| Perioden | Bij | Toegevoegde tekst |
|---|---|---|
| alle | Koers / winst eind boekjaar | Winst 2021: in het register sinds 16 maart 2022; de publicatiedag is onzeker. Winst 2022: in het register sinds 2 maart 2023; de publicatiedag is onzeker. Winst 2023: in het register sinds 5 maart 2024; de publicatiedag is onzeker. |
| 3 | Winst per aandeel aan het begin; Verandering winst per aandeel; Koers / winst aan het begin; Verandering koers / winst; Samen de koersfactor | Winst 2022: in het register sinds 2 maart 2023; de publicatiedag is onzeker. |
| Alles | Slotkoers aan het begin; Koersverandering zonder dividend; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst | De lijn begint op 18 juli 2016: de handel onder deze ISIN op deze beurs begon op 18 juli 2016. Oudere koersen horen bij een eerder effect en tellen niet mee. |
| alle | Winst per aandeel aan het einde; Verandering winst per aandeel; Koers / winst aan het einde; Verandering koers / winst | Winst 2025 is 12 maanden oud, gerekend van het einde van het boekjaar tot 29 december 2026. |
| 1, 3 | Samen de koersfactor | Winst 2025 is 12 maanden oud, gerekend van het einde van het boekjaar tot 29 december 2026. |

**ASML (`ASML.AS`)**

| Perioden | Bij | Toegevoegde tekst |
|---|---|---|
| alle | Koers / winst eind boekjaar | Winst 2021: in het register sinds 16 maart 2022; de publicatiedag is onzeker. Winst 2022: in het register sinds 16 februari 2023; de publicatiedag is onzeker. Winst 2023: in het register sinds 20 februari 2024; de publicatiedag is onzeker. |
| 3 | Winst per aandeel aan het begin; Verandering winst per aandeel; Koers / winst aan het begin; Verandering koers / winst; Samen de koersfactor | Winst 2022: in het register sinds 16 februari 2023; de publicatiedag is onzeker. |
| Alles | Slotkoers aan het begin; Koersverandering zonder dividend; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst | De lijn begint op 26 november 2012: de handel onder deze ISIN op deze beurs begon op 26 november 2012. Oudere koersen horen bij een eerder effect en tellen niet mee. |
| alle | Winst per aandeel aan het einde; Verandering winst per aandeel; Koers / winst aan het einde; Verandering koers / winst | Winst 2025 is 11 maanden oud, gerekend van het einde van het boekjaar tot 29 december 2026. |
| 1, 3 | Samen de koersfactor | Winst 2025 is 11 maanden oud, gerekend van het einde van het boekjaar tot 29 december 2026. |

**Genuine Parts (`GPC.US`)**

| Perioden | Bij | Toegevoegde tekst |
|---|---|---|
| alle | Slotkoers aan het begin; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst; Koers / winst eind boekjaar | Het begin van deze notering is niet bevestigd; oudere koersen kunnen bij een voorganger horen. |
| 1, 3, 10 | Samen de koersfactor | Het begin van deze notering is niet bevestigd; oudere koersen kunnen bij een voorganger horen. Winst 2025 is 11 maanden oud, gerekend van het einde van het boekjaar tot 28 december 2026. |
| Alles | Slotkoers aan het begin; Koersverandering zonder dividend; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst | Splitsing 3 voor 2 op 10 april 1984: oudere koersen × 2 ÷ 3. Splitsing 3 voor 2 op 28 mei 1987: oudere koersen × 2 ÷ 3. Splitsing 3 voor 2 op 20 april 1992: oudere koersen × 2 ÷ 3. Splitsing 3 voor 2 op 15 april 1997: oudere koersen × 2 ÷ 3. |
| alle | Winst per aandeel aan het einde; Verandering winst per aandeel; Koers / winst aan het einde; Verandering koers / winst | Winst 2025 is 11 maanden oud, gerekend van het einde van het boekjaar tot 28 december 2026. |

**Sligro (`SLIGR.AS`)**

| Perioden | Bij | Toegevoegde tekst |
|---|---|---|
| 1, 3, 5, Alles | Koers / winst eind boekjaar | Winst 2021: in het register sinds 16 maart 2022; de publicatiedag is onzeker. Winst 2022: in het register sinds 9 februari 2023; de publicatiedag is onzeker. Winst 2023: in het register sinds 20 februari 2024; de publicatiedag is onzeker. |
| 3 | Winst per aandeel aan het begin; Verandering winst per aandeel; Koers / winst aan het begin; Verandering koers / winst; Samen de koersfactor | Winst 2022: in het register sinds 9 februari 2023; de publicatiedag is onzeker. |
| Alles | Slotkoers aan het begin; Koersverandering zonder dividend; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst | De lijn begint op 16 april 2007: de handel onder deze ISIN op deze beurs begon op 16 april 2007. Oudere koersen horen bij een eerder effect en tellen niet mee. De lijn begint op 24 juli 2018. Daarvoor zit een onderbreking of een sprong die geen splitsing verklaart; oudere koersen zijn niet aantoonbaar vergelijkbaar. |
| 1, 3, 5, Alles | Winst per aandeel aan het einde; Verandering winst per aandeel; Koers / winst aan het einde; Verandering koers / winst | Winst 2024 is 23 maanden oud, gerekend van het einde van het boekjaar tot 29 december 2026. |
| 1, 3 | Samen de koersfactor | Winst 2024 is 23 maanden oud, gerekend van het einde van het boekjaar tot 29 december 2026. |
| Alles | Slotkoers aan het begin; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst | Kortere reeks: er zijn geen vergelijkbare koersen over de hele 10 jaar. |

**Bank of America (`BAC.US`)**

| Perioden | Bij | Toegevoegde tekst |
|---|---|---|
| 10, Alles | Verwaterde winst per aandeel | Winst 2016: het jaarverslag over 2017 noemt 1,49 USD; 1,50 USD telt. |
| alle | Verwaterde winst per aandeel; Koers / winst eind boekjaar | Winst 2024: het jaarverslag over 2025 noemt 3,19 USD; 3,21 USD telt. |
| 1 | Winst per aandeel aan het begin; Verandering winst per aandeel; Koers / winst aan het begin; Verandering koers / winst; Samen de koersfactor | Winst 2024: het jaarverslag over 2025 noemt 3,19 USD; 3,21 USD telt. |
| alle | Slotkoers aan het begin; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst; Koers / winst eind boekjaar | Het begin van deze notering is niet bevestigd; oudere koersen kunnen bij een voorganger horen. |
| 1, 3, 5, 10 | Samen de koersfactor | Het begin van deze notering is niet bevestigd; oudere koersen kunnen bij een voorganger horen. Winst 2025 is 11 maanden oud, gerekend van het einde van het boekjaar tot 28 december 2026. |
| Alles | Slotkoers aan het begin; Koersverandering zonder dividend; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst | Splitsing 2 voor 1 op 21 november 1986: oudere koersen × 1 ÷ 2. Splitsing 2 voor 1 op 28 februari 1997: oudere koersen × 1 ÷ 2. Splitsing 2 voor 1 op 30 augustus 2004: oudere koersen × 1 ÷ 2. |
| alle | Winst per aandeel aan het einde; Verandering winst per aandeel; Koers / winst aan het einde; Verandering koers / winst | Winst 2025 is 11 maanden oud, gerekend van het einde van het boekjaar tot 28 december 2026. |

**Micron (`MU.US`)**

| Perioden | Bij | Toegevoegde tekst |
|---|---|---|
| alle | Slotkoers aan het begin; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst; Koers / winst eind boekjaar | Het begin van deze notering is niet bevestigd; oudere koersen kunnen bij een voorganger horen. |
| 1, 5 | Samen de koersfactor | Het begin van deze notering is niet bevestigd; oudere koersen kunnen bij een voorganger horen. Winst 2026 is 3 maanden oud, gerekend van het einde van het boekjaar tot 28 december 2026. |
| Alles | Slotkoers aan het begin; Koersverandering zonder dividend; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst | Splitsing 5 voor 2 op 19 april 1994: oudere koersen × 2 ÷ 5. Splitsing 2 voor 1 op 23 mei 1995: oudere koersen × 1 ÷ 2. Splitsing 2 voor 1 op 2 mei 2000: oudere koersen × 1 ÷ 2. |
| alle | Winst per aandeel aan het einde; Verandering winst per aandeel; Koers / winst aan het einde; Verandering koers / winst | Winst 2026 is 3 maanden oud, gerekend van het einde van het boekjaar tot 28 december 2026. |

**TotalEnergies (`TTE.PA`)**

| Perioden | Bij | Toegevoegde tekst |
|---|---|---|
| 10, Alles | Verwaterde winst per aandeel | Winst 2017: uit het IFRS-jaarverslag bij de SEC, van vóór het eerste ESEF-verslag. Winst 2018: uit het IFRS-jaarverslag bij de SEC, van vóór het eerste ESEF-verslag. Winst 2019: uit het IFRS-jaarverslag bij de SEC, van vóór het eerste ESEF-verslag. |
| 5, 10, Alles | Verwaterde winst per aandeel | Winst 2020: uit het IFRS-jaarverslag bij de SEC, van vóór het eerste ESEF-verslag. Winst 2021: uit het IFRS-jaarverslag bij de SEC, van vóór het eerste ESEF-verslag. |
| 5 | Winst per aandeel aan het begin; Winst per aandeel aan het begin in EUR; Verandering winst per aandeel; Koers / winst aan het begin; Verandering koers / winst | Winst 2020: uit het IFRS-jaarverslag bij de SEC, van vóór het eerste ESEF-verslag. |
| alle | Koers / winst eind boekjaar | Winst 2021: uit het IFRS-jaarverslag bij de SEC, van vóór het eerste ESEF-verslag. Winst 2022: in het register sinds 28 maart 2023; de publicatiedag is onzeker. Winst 2023: in het register sinds 2 april 2024; de publicatiedag is onzeker. |
| 3 | Winst per aandeel aan het begin; Winst per aandeel aan het begin in EUR; Verandering winst per aandeel; Koers / winst aan het begin; Verandering koers / winst | Winst 2022: in het register sinds 28 maart 2023; de publicatiedag is onzeker. |
| Alles | Slotkoers aan het begin; Koersverandering zonder dividend; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst | De lijn begint op 25 september 2000: de handel onder deze ISIN op deze beurs begon op 25 september 2000. Oudere koersen horen bij een eerder effect en tellen niet mee. Splitsing 4 voor 1 op 18 mei 2006: oudere koersen × 1 ÷ 4. |
| alle | Winst per aandeel aan het einde; Winst per aandeel aan het einde in EUR; Verandering winst per aandeel; Koers / winst aan het einde; Verandering koers / winst | Winst 2025 is 11 maanden oud, gerekend van het einde van het boekjaar tot 29 december 2026. |
| alle | Verandering koers / winst | Op 29 december 2026 ontbreekt de wisselkoers van EUR naar USD. Koers / winst is daar onderbroken. |

**Netflix (`NFLX.US`)**

| Perioden | Bij | Toegevoegde tekst |
|---|---|---|
| alle | Slotkoers aan het begin; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst; Koers / winst eind boekjaar | Het begin van deze notering is niet bevestigd; oudere koersen kunnen bij een voorganger horen. |
| 1, 3, 5, 10 | Samen de koersfactor | Het begin van deze notering is niet bevestigd; oudere koersen kunnen bij een voorganger horen. Winst 2025 is 11 maanden oud, gerekend van het einde van het boekjaar tot 28 december 2026. |
| Alles | Slotkoers aan het begin; Koersverandering zonder dividend; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst | Splitsing 2 voor 1 op 12 februari 2004: oudere koersen × 1 ÷ 2. Splitsing 7 voor 1 op 15 juli 2015: oudere koersen × 1 ÷ 7. |
| 3, 5, 10, Alles | Slotkoers aan het begin; Koersverandering zonder dividend; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst | Splitsing 10 voor 1 op 17 november 2025: oudere koersen × 1 ÷ 10. |
| 3, 5, 10 | Samen de koersfactor | Splitsing 10 voor 1 op 17 november 2025: oudere koersen × 1 ÷ 10. |
| alle | Winst per aandeel aan het einde; Verandering winst per aandeel; Koers / winst aan het einde; Verandering koers / winst | Winst 2025 is 11 maanden oud, gerekend van het einde van het boekjaar tot 28 december 2026. |

**Shell (`SHELL.AS`)**

| Perioden | Bij | Toegevoegde tekst |
|---|---|---|
| 10, Alles | Verwaterde winst per aandeel | Winst 2017: alleen uit voortgezette activiteiten. Winst 2017: uit het IFRS-jaarverslag bij de SEC, van vóór het eerste ESEF-verslag. Winst 2018: alleen uit voortgezette activiteiten. Winst 2018: uit het IFRS-jaarverslag bij de SEC, van vóór het eerste ESEF-verslag. Winst 2019: alleen uit voortgezette activiteiten. Winst 2019: uit het IFRS-jaarverslag bij de SEC, van vóór het eerste ESEF-verslag. |
| 5, 10, Alles | Verwaterde winst per aandeel | Winst 2020: alleen uit voortgezette activiteiten. Winst 2020: uit het IFRS-jaarverslag bij de SEC, van vóór het eerste ESEF-verslag. Winst 2021: alleen uit voortgezette activiteiten. |
| 5 | Winst per aandeel aan het begin; Winst per aandeel aan het begin in EUR; Verandering winst per aandeel; Koers / winst aan het begin; Verandering koers / winst | Winst 2020: alleen uit voortgezette activiteiten. Winst 2020: uit het IFRS-jaarverslag bij de SEC, van vóór het eerste ESEF-verslag. |
| alle | Koers / winst eind boekjaar | Winst 2021: alleen uit voortgezette activiteiten. Winst 2022: alleen uit voortgezette activiteiten. Winst 2023: alleen uit voortgezette activiteiten. Winst 2021: in het register sinds 15 maart 2022; de publicatiedag is onzeker. De lijn loopt door over de ISIN-wissel van 31 januari 2022. Het jaarverslag over 2020, ingediend bij de SEC op 11 maart 2021, en het jaarverslag over 2021, goedgekeurd op 9 maart 2022, melden over 2020 dezelfde verwaterde winst per aandeel: −2,78 USD. Volgens het verslag over 2021 werd elk A- of B-aandeel één gewoon aandeel. Tot en met 28 januari 2022 handelde het aandeel op deze beurs onder ISIN GB00B03MLX29 en GB00B03MM408. Winst 2022: in het register sinds 14 maart 2023; de publicatiedag is onzeker. Winst 2023: in het register sinds 18 maart 2024; de publicatiedag is onzeker. |
| 3, 5, 10, Alles | Verwaterde winst per aandeel | Winst 2022: alleen uit voortgezette activiteiten. Winst 2023: alleen uit voortgezette activiteiten. |
| 3 | Winst per aandeel aan het begin; Winst per aandeel aan het begin in EUR; Verandering winst per aandeel; Koers / winst aan het begin; Verandering koers / winst | Winst 2022: alleen uit voortgezette activiteiten. Winst 2022: in het register sinds 14 maart 2023; de publicatiedag is onzeker. |
| alle | Verwaterde winst per aandeel; Koers / winst eind boekjaar | Winst 2024: alleen uit voortgezette activiteiten. |
| 1 | Winst per aandeel aan het begin; Winst per aandeel aan het begin in EUR; Verandering winst per aandeel; Koers / winst aan het begin; Verandering koers / winst | Winst 2024: alleen uit voortgezette activiteiten. |
| alle | Verwaterde winst per aandeel; Winst per aandeel aan het einde; Winst per aandeel aan het einde in EUR; Verandering winst per aandeel; Koers / winst aan het einde; Verandering koers / winst; Koers / winst eind boekjaar | Winst 2025: alleen uit voortgezette activiteiten. |
| 5, 10, Alles | Slotkoers aan het begin; Koersverandering zonder dividend; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst | De lijn loopt door over de ISIN-wissel van 31 januari 2022. Het jaarverslag over 2020, ingediend bij de SEC op 11 maart 2021, en het jaarverslag over 2021, goedgekeurd op 9 maart 2022, melden over 2020 dezelfde verwaterde winst per aandeel: −2,78 USD. Volgens het verslag over 2021 werd elk A- of B-aandeel één gewoon aandeel. Tot en met 28 januari 2022 handelde het aandeel op deze beurs onder ISIN GB00B03MLX29 en GB00B03MM408. |
| Alles | Slotkoers aan het begin; Koersverandering zonder dividend; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst | De lijn begint op 20 juli 2005. De handel onder ISIN GB00B03MLX29 en GB00B03MM408 op deze beurs begon op 20 juli 2005; dat koersen van een eerdere notering daarmee vergelijkbaar zijn, is niet aangetoond. |
| alle | Winst per aandeel aan het einde; Winst per aandeel aan het einde in EUR; Verandering winst per aandeel; Koers / winst aan het einde; Verandering koers / winst | Winst 2025 is 11 maanden oud, gerekend van het einde van het boekjaar tot 29 december 2026. |
| alle | Verandering koers / winst | Op 29 december 2026 ontbreekt de wisselkoers van EUR naar USD. Koers / winst is daar onderbroken. |

**Alphabet (`GOOGL.US`)**

| Perioden | Bij | Toegevoegde tekst |
|---|---|---|
| alle | Slotkoers aan het begin; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst; Koers / winst eind boekjaar | Het begin van deze notering is niet bevestigd; oudere koersen kunnen bij een voorganger horen. |
| 1, 3, 5 | Samen de koersfactor | Het begin van deze notering is niet bevestigd; oudere koersen kunnen bij een voorganger horen. Winst 2025 is 11 maanden oud, gerekend van het einde van het boekjaar tot 28 december 2026. |
| Alles | Slotkoers aan het begin; Koersverandering zonder dividend; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst | Splitsing 1.033 voor 517 op 3 april 2014: oudere koersen × 517 ÷ 1.033. |
| 5, 10, Alles | Slotkoers aan het begin; Koersverandering zonder dividend; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst | Splitsing 20 voor 1 op 18 juli 2022: oudere koersen × 1 ÷ 20. |
| 5 | Samen de koersfactor | Splitsing 20 voor 1 op 18 juli 2022: oudere koersen × 1 ÷ 20. |
| alle | Winst per aandeel aan het einde; Verandering winst per aandeel; Koers / winst aan het einde; Verandering koers / winst | Winst 2025 is 11 maanden oud, gerekend van het einde van het boekjaar tot 28 december 2026. |

**Disney (`DIS.US`)**

| Perioden | Bij | Toegevoegde tekst |
|---|---|---|
| alle | Slotkoers aan het begin; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst; Koers / winst eind boekjaar | Het begin van deze notering is niet bevestigd; oudere koersen kunnen bij een voorganger horen. |
| 1, 3, 5 | Samen de koersfactor | Het begin van deze notering is niet bevestigd; oudere koersen kunnen bij een voorganger horen. Winst 2026 is 2 maanden oud, gerekend van het einde van het boekjaar tot 28 december 2026. |
| Alles | Slotkoers aan het begin; Koersverandering zonder dividend; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst | De lijn begint op 13 juni 2007. Niet vast te stellen of de geleverde koersen de splitsing van 10.000 voor 9.865 op 13 juni 2007 al bevatten. |
| alle | Winst per aandeel aan het einde; Verandering winst per aandeel; Koers / winst aan het einde; Verandering koers / winst | Winst 2026 is 2 maanden oud, gerekend van het einde van het boekjaar tot 28 december 2026. |

**Nike (`NKE.US`)**

| Perioden | Bij | Toegevoegde tekst |
|---|---|---|
| Alles | Verwaterde winst per aandeel | Winst 2013: het jaarverslag over 2014 noemt 2,70 USD; 2,71 USD telt. |
| alle | Slotkoers aan het begin; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst; Koers / winst eind boekjaar | Het begin van deze notering is niet bevestigd; oudere koersen kunnen bij een voorganger horen. |
| 1, 3, 5, 10 | Samen de koersfactor | Het begin van deze notering is niet bevestigd; oudere koersen kunnen bij een voorganger horen. Winst 2026 is 6 maanden oud, gerekend van het einde van het boekjaar tot 28 december 2026. |
| Alles | Slotkoers aan het begin; Koersverandering zonder dividend; Koersverandering met dividend; Koers / winst aan het begin; Verandering koers / winst | Splitsing 2 voor 1 op 8 oktober 1990: oudere koersen × 1 ÷ 2. Splitsing 2 voor 1 op 31 oktober 1995: oudere koersen × 1 ÷ 2. Splitsing 2 voor 1 op 24 oktober 1996: oudere koersen × 1 ÷ 2. Splitsing 2 voor 1 op 3 april 2007: oudere koersen × 1 ÷ 2. Splitsing 2 voor 1 op 26 december 2012: oudere koersen × 1 ÷ 2. Splitsing 2 voor 1 op 24 december 2015: oudere koersen × 1 ÷ 2. |
| alle | Winst per aandeel aan het einde; Verandering winst per aandeel; Koers / winst aan het einde; Verandering koers / winst | Winst 2026 is 6 maanden oud, gerekend van het einde van het boekjaar tot 28 december 2026. |
