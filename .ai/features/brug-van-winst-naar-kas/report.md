# Verslag bouw — Waarom wordt de winst wel of niet kas?

## Resultaat

Op **Verdienkracht** staat bij een reguliere onderneming, direct onder **Wordt de winst ook kas?**, de kaart
**Waardoor verschilt de kas van de winst?**: het antwoord, de posten, het beeld per jaar en **Bekijk bedragen** met
**Herkomst** per bedrag. Zonder uitsplitsing heet zij **Van winst naar operationele kasstroom** en noemt zij de reden.
Het cijferpakket, en daarmee de opdracht voor een specialist, bevat dezelfde regels als tekst.

| Beslissing | Plek |
|---|---|
| Posten, teken, startpunt, publicatie en de reden zonder brug | `backend/aimm/normalisatie/ondernemingen/kasbrug.py` |
| Begrippen van de directe methode en de winst waarmee een staat kan beginnen | groep `kasbrug` in `backend/aimm/normalisatie/tabellen/` |
| Keuze van het label | `kies_label` in `backend/aimm/normalisatie/lezers/xbrl.py` |
| Ophalen van labels: `_lab.xml` per SEC-indiening, `IFRS-labels <datum>` per ESEF-taxonomie | `backend/aimm/ophalen/sec.py`, `backend/aimm/ophalen/esef.py` |
| Afgeleide regel, rangorde, sommen, verhouding en overgeslagen jaren | `backend/aimm/analyse/kasbrug.py` |
| Weergave | `frontend/app/verdienkracht/kasbrug.tsx`, `frontend/app/kasbrug.module.css` |

`PUBLICATIEKEUZE` is 122 en `ANALYSEVERSIE` 30, zodat opgeslagen uitkomsten opnieuw worden berekend.

## Aannames die niet klopten

| Aanname | Waar zij besliste | Nu |
|---|---|---|
| Sluiten de onderste posten op de operationele kasstroom, dan klopt de uitsplitsing | `_uit_staat` in `kasbrug.py`, dat elk gemeld tussentotaal vóór de controle weggooide | Elk gemeld tussentotaal moet binnen de bestaande afrondingsmarge aansluiten op de posten die ervoor in de plaats komen. Anders blijft het jaar open. Een tussentotaal zonder gemeld bedrag houdt niets tegen, zoals voorheen |
| Een negatief rekengewicht betekent minder kas | alleen de toelichting onder **Herkomst**; het bedrag en de staaf rekenden al met gewicht maal gemeld bedrag | De toelichting noemt het rekengewicht, het teken van het gemelde bedrag en het effect op de kas afzonderlijk |

## Bewijs

**De app in de worktree**, in de browser op 1280 en 375 px breed. Alleen Netflix is beproefd na een volledige
**Opnieuw ophalen**. Shell en Sligro staan er met de levering uit de gedeelde broncache.

| Proef | Uitkomst op het scherm |
|---|---|
| Netflix, vijf jaar | 34.709 / −7.505 / 27.204, 78,4%. De zes regels hebben de namen en bedragen uit de acceptatietest. 2021: +13.268, −17.991, −4.724; 2025: +17.368, −18.200, −832. Dertien posten onder **Bekijk bedragen**; **Herkomst** toont begrip, bedrag en verslag |
| Netflix, tien jaar | −20.491, 50,4%, −137.615, +110.719, Overige posten (11) +2.192; 2016: −1.661. Op 375 px staan de bedragen verticaal onder ’16 tot ’25 |
| Shell (Amsterdam), vijf jaar | +147.479, 225,2%, "Verschil met winst vóór belasting" +69.169 △, regel 2 +128.911, Overige posten (9) −11.173; 2025: +24.744 met "1 +11.637". Op 375 px passen de vijf kolommen. Standaardposten tonen de naam van het begrip |
| Sligro, vijf jaar | 89 / +314 / 403 over 2021–2024, 452,8%, gestreept vak en "Niet uitgesplitst." met de reden |
| Cijferpakket van Netflix en Shell | Dezelfde regels en bedragen als tekst |

**Europese namen**, buiten het scherm: de opgeslagen leveringen van negen ondernemingen met een brug, waaronder Shell, zijn
genormaliseerd met de echte labelbestanden van de IFRS-taxonomie erbij. Elke post kreeg een naam. Bij Shell is regel 2
"Adjustments for depreciation and amortisation expense and impairment loss (reversal of impairment loss) recognised in profit or loss".

**Alle 35 leveringen** uit de lijst `loop-65` en het register, vóór en na de wijziging genormaliseerd en geanalyseerd: geen
bestaand veld verschilt. Alleen de brug en de versienummers kwamen erbij.

**Tussentotalen.** Tegenvoorbeeld: winst 100 en kas 70, met afschrijvingen +60 onder een gemeld tussentotaal van +20 en
debiteuren −90 onder een gemeld tussentotaal van −50. Het totaal sluit, de tussentotalen niet: het jaar blijft nu open. Zonder
de twee gemelde tussentotalen blijft de brug bestaan. In de 35 opgeslagen leveringen valt geen enkel jaar af en verandert geen
bedrag, ook niet bij Heineken; alleen de tekst van de reden bij Ford 2009 en 2010 noemt nu ook het tussentotaal.

**Herkomst.** Netflix 2025, `us-gaap:OtherNoncashIncomeExpense`: gemeld −577.451.000 met rekengewicht −1, in de brug
+577.451.000. De toelichting eindigt met "Het gemelde bedrag is negatief, dus het effect op de kas is positief: meer kas dan winst."

**Controles:** 308 backendtests, de typecontrole van het scherm en de architectuurcontrole (nul schendingen) slagen.
Nieuw is `backend/tests/test_kasbrug.py`: het minteken van een tussentotaal, een uitsplitsing die niet sluit,
een gemeld tussentotaal dat niet op zijn onderdelen sluit, een eigen
begrip met en zonder verankering, en de keuze van de nieuwste publicatie met dezelfde bedragen.

## Wat de brongegevens lieten zien

- **Heineken** heeft een brug over 2022–2025: groepswinst 8.739, operationele kasstroom 19.441, verschil +10.702 miljoen EUR.
  Het verslag over 2024 begint voor 2023 bij een tussentotaal, het verslag over 2023 zelf bij de groepswinst. AIMM loopt de
  verslagen met dezelfde winst en kas daarom van nieuw naar oud af en neemt het eerste met een brug. Sluit een verslag niet of
  spreekt het zichzelf tegen, dan blijft het jaar open. Van de 35 leveringen veranderde hierdoor alleen Heineken. 2021 blijft
  open: daar begint geen verslag bij een winst.
- **LVMH** krijgt over alle vijf jaar een brug. Het begint in 2020 en 2021 bij het bedrijfsresultaat en daarna bij een eigen
  begrip dat het pakket aan een winst verankert. Dat geeft twee afgeleide regels, die allebei bovenaan staan.
- **NextEra** (alle jaren) en de oudste jaren van enkele andere Amerikaanse ondernemingen hebben in de opgeslagen levering
  geen rekenrelaties. Die jaren blijven open met die reden.
- **Ford** 2009 en 2010 sluiten niet en blijven open.

## Keuzes naast de schets

- **Bekijk bedragen** toont de volledige bedragen, zoals de andere tabellen, en niet de afgeronde bedragen uit de schets.
- Op een telefoon staat "Kas min winst" onder de kolommen in plaats van ernaast. Anders overlapten de bedragen van Shell op 375 px.
- Vergelijkt de kaart erboven in geen enkel jaar winst en operationele kasstroom, dan ontbreekt de nieuwe kaart. De reden
  staat dan op de kaart erboven.

## Resterende risico's

- **Shell na Opnieuw ophalen is op het scherm niet bewezen.** Het ophalen slaagde twee keer, maar de kaart toonde daarna nog
  de namen van de begrippen. Beide nieuwe leveringen misten jaarverslagen van het trage ESEF-register en de oudere, volledige
  levering bleef in gebruik. Of dat de hele oorzaak is, is niet vastgesteld. Stap 5 van de acceptatietest staat voor de namen nog open.
- Een eerder opgehaalde levering toont tot **Opnieuw ophalen** bij Europese standaardposten en Amerikaanse eigen posten
  de naam van het begrip. Mislukt alleen het ophalen van labels, dan blijft dat zo zonder melding; de bedragen veranderen niet.
- Netflix toevoegen via **Zoeken** lukte in de proef niet: EODHD gaf geen ISIN bij de notering. Voor de proef is de notering
  rechtstreeks in de testdatabase gezet.
- Bij Sligro met tien jaar schuift de pagina op 375 px opzij door een label in de bestaande kaart over de aandeelhouder,
  niet door de nieuwe kaart. Niet aangepast.
