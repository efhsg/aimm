# Rapportage beslist zelf en de bewaking mist de route van de belegger

## Symptoom

Twee afwijkingen van de [Architectuur](../../../CLAUDE.md#architectuur), vastgesteld
in de architectuurreview op `main` (`7292dda`). De review las de code en draaide niets.
Er is geen fout bedrag gevonden en niets is op het scherm gezien. Het gevolg is
onderhoudsrisico: een regel kan op de ene plek wijzigen en op de andere blijven staan,
en geen controle merkt dat op.

1. **Rapportage beslist zelf.** De norm: "Rapportage toont de opgeslagen
   analyse-uitkomst […] met de betekenis en eenheden uit de analyse." Vijf regels
   staan alleen in schermcode. Een tweede scherm of een export zou ze opnieuw
   moeten bedenken.
2. **De bewaking dekt minder dan de norm belooft.** De norm: "A1 bewaakt de
   modulegrenzen. Een gedragstest bewaakt de volgorde en de uitzonderingen."
   De gedragstest toetst de route van de beheeropdracht, niet die van de belegger.
   A1 behandelt `opruimen.py` niet als applicatie.

De andere drie afwijkingen uit dezelfde review staan in
[regels-bij-hun-eigenaar](../regels-bij-hun-eigenaar/report.md).

## Oorzaak

De architectuurcontrole ziet imports en namen binnen `backend/aimm`. Een regel in
schermcode ziet zij niet. Zo'n regel belandde telkens op de plek waar het antwoord
het eerst nodig was.

**1. Rapportage**

- **Onzekerheid.** Het scherm leidt uit de naam van de bron af dat het
  uitkeringsrendement `≈` krijgt
  ([prijs.tsx](../../../frontend/app/prijs.tsx#L183),
  [uitkering.tsx](../../../frontend/app/uitkering.tsx#L64)). De analyse levert die
  markering niet mee. De uitkomst zelf is een aanvaarde keuze uit
  [07e](../../features/.archive/07e-uitkering-in-de-prijs/implementation/report.md#L94).
- **Classificatie.** Het scherm bepaalt of een jaar overschot, ondergrens of tekort is
  ([verschilgrafiek.tsx](../../../frontend/app/verdienkracht/verschilgrafiek.tsx#L41)).
  De analyse levert alleen de bedragen en grenzen
  ([herinvestering.py](../../../backend/aimm/analyse/herinvestering.py#L24)).
- **Periodesoort.** Het scherm maakt uit dagdrempels kwartaal, halfjaar of negen
  maanden, en neemt aan dat het lopende boekjaar het boekjaar plus één is
  ([twaalfmaanden.tsx](../../../frontend/app/twaalfmaanden.tsx#L28)).
- **Naam van de post.** De waterval noemt de post altijd "Leases"
  ([winstkwaliteit.tsx](../../../frontend/app/verdienkracht/winstkwaliteit.tsx#L196)).
  De analyse noemt haar "Leasebetalingen" en bij US GAAP "Aflossing van financiële
  leases" ([kasstroom.py](../../../backend/aimm/analyse/kasstroom.py#L157)).
- **Taxonomiebegrippen.** Schermcode noemt en zoekt XBRL-begrippen op naam
  ([rendement.tsx](../../../frontend/app/verdienkracht/rendement.tsx#L45), regel 45 tot 58).

**2. Bewaking**

- [De gedragstest](../../../backend/tests/test_bronlevering.py#L95) toetst `lever` met
  de adapter `Gedeeld`. De belegger volgt
  [`Verdienkracht.beschikbaar`](../../../backend/aimm/app.py#L459). Volgens de code
  stopt die route wel bij een leesfout of strijdige koppeling.
- De leescontrole staat dubbel: in [app.py](../../../backend/aimm/app.py#L449) en in
  [bronlevering.py](../../../backend/aimm/bronlevering.py#L61). Daardoor bewijst de test
  van de ene niets over de andere.
- [regels.toml](../../../scripts/architectuur/regels.toml#L13) noemt `aimm.opruimen`
  niet als applicatie, terwijl de module zichzelf zo noemt
  ([opruimen.py](../../../backend/aimm/opruimen.py#L1)).

## Gewenst gedrag

Geen bedrag, melding of schermbeeld wijzigt, op de ene uitzondering onder 1 na.
De bouwer kiest de bewerking. De twee delen zijn onafhankelijk; lever en bewijs
ze per deel.

1. **Rapportage toont, Analyse beslist.** De uitkomst van de analyse bevat de
   markering van het uitkeringsrendement, de classificatie per jaar, de naam van de
   periode met het bijbehorende boekjaar, de naam van de leasepost en de begrippen die
   het scherm toont. De schermcode leidt ze niet meer zelf af. Opgeslagen uitkomsten
   worden opnieuw berekend zonder nieuwe bronvraag.
   **Enige zichtbare wijziging:** de leasestaaf in de waterval krijgt de naam die
   de analyse al in `regels` levert, ook als het bedrag ontbreekt. Op 375 pixels
   breed mag de naam alleen tussen woorden afbreken.
   Zoek verwante gevallen in de schermcode. Eén is bekend: welke jaren een lijn verbindt
   ([kerncijfers.tsx](../../../frontend/app/verdienkracht/kerncijfers.tsx#L114)).
2. **De bewaking dekt de route van de belegger.** De leescontrole staat op één plek,
   en de gedragstest bewijst volgorde en uitzonderingen voor de route die de belegger
   gebruikt. A1 behandelt `aimm.opruimen` als applicatie. Dit rapport staat daarvoor
   uitdrukkelijk toe dat [regels.toml](../../../scripts/architectuur/regels.toml#L13)
   op die ene regel wijzigt. De andere beschermde bestanden blijven ongewijzigd.
   Voeg geen nieuwe architectuurregel toe.

## Onafhankelijke modules

| Module | Beslist na dit herstel | Kent niet |
|---|---|---|
| Analyse | markering, classificatie, periodenaam en boekjaar, naam van de leasepost, getoonde begrippen | het scherm |
| Rapportage | opmaak en plaatsing | drempels, classificaties, begripsnamen |
| Opslag | of een levering leesbaar is | welke route erom vraagt |
| Applicatie | volgorde en doorgeven | hoe een bestand wordt gecontroleerd |
| Ophalen, Normalisatie | ongewijzigd | |

## Buiten dit rapport

Deze punten uit dezelfde review vragen een besluit van Erwin of een eigen stap.

- **`≈` bij het kasrendement.** Het kasrendement rust op dezelfde beurswaarde als het
  uitkeringsrendement, maar krijgt geen `≈` bij een aantal zonder peildatum
  ([prijs.tsx](../../../frontend/app/prijs.tsx#L198)). Dat volgt
  [07b](../../features/.archive/07b-prijs-in-perspectief/spec.md#L203) en
  [07e](../../features/.archive/07e-uitkering-in-de-prijs/implementation/report.md#L94).
  Gelijktrekken is een zichtbare keuze voor Erwin.
- **Normvragen over de bewaking.**
  - Vallen prijsbronnen onder "Eerst Opslag raadplegen"?
    [`_haal_prijsbronnen`](../../../backend/aimm/app.py#L402) is een tweede plek die
    ophalen start. Zij raadpleegt eerst Opslag, maar staat niet in de A1-ingangen en
    niet in de gedragstest.
  - De Architectuur noemt `opruimen.py` niet als deel van de applicatie.
- **Bewaking buiten A1.** De gedeelde modules `noteringen.py`, `brondata.py`,
  `boekjaren.py` en `aandelensoort.py` hebben geen regel. De frontend en SQL in scripts
  vallen buiten de controle; [proef_overgang.py](../../../scripts/proef_overgang.py#L131)
  schrijft rechtstreeks in tabellen van Opslag.
- **Geen bronproef voor Prijs.** [vergelijk.py](../../../scripts/vergelijk.py#L31)
  vergelijkt Prijs niet.
- **Tests.** 95 testfuncties in 22 bestanden tegenover de eis "alleen essentiële tests".
  Veel tests lopen via private namen. Overlap die weg kan na een bronproef op dezelfde
  versie: `test_verdienkracht.py:632-657`, `test_gemelde_posten.py:45-68`,
  `test_kasinvesteringen.py:31-59` en `test_gegevensbasis.py:33-41`.

## Acceptatie

Lever het bewijs in de eigen [worktree](../../../README.md#testen-in-de-worktree), op
opgeslagen echte leveringen. `sh scripts/architectuur.sh` blijft zonder schendingen.

### A. Rapportage toont

- De vijf vindplaatsen onder Oorzaak 1 bevatten geen drempel, classificatie, vaste
  naam voor de leasepost of begripsnaam meer. Het rapport noemt de verwante gevallen die zijn
  gevonden en wat ermee is gedaan.
- [`sh scripts/vergelijk.sh <startcommit>`](../../../README.md#twee-codeversies-vergelijken):
  de jaarcijfers zijn gelijk. Naast nieuwe velden is de hogere `analyseversie`
  het enige verschil in de analyse.
- Open Verdienkracht en Prijs voor een aandeel met opgeslagen uitkomsten van vóór
  de wijziging en volledige, nog actuele bronbestanden. Beide uitkomsten zijn
  daarna opnieuw opgeslagen met de nieuwe velden, zonder nieuwe bronvraag.
- De vergelijking dekt Prijs niet. Voor Prijs geldt de proef van Erwin: bij een
  aandeel met een aantal van EODHD (Shell, Amsterdam) staat `≈` nog steeds bij het
  uitkeringsrendement met dezelfde toelichting, en bij een aandeel met een
  SEC-voorblad (Netflix) ontbreekt het. Vergelijk bij een aandeel met een
  tussentijds bericht de winst per aandeel voor dezelfde periode in twee boekjaren.
  In de tegel en onder ‘Bekijk bedragen’ zijn de periodenaam, beide boekjaren
  en het bedrag per boekjaar gelijk aan die van vóór de wijziging.
- Verdienkracht toont voor een Europese en een Amerikaanse onderneming hetzelfde
  als vóór de wijziging, op de naam van de leasestaaf na. Kies voor de Amerikaanse
  onderneming een bekende leaseaflossing onder US GAAP. Op 375 pixels breed zijn
  ‘Aflossing van financiële leases’ en het bedrag volledig leesbaar binnen de kaart
  en blijven de lengtes van de staven onderling vergelijkbaar.

### B. Bewaking

- De gedragstest "Eerst Opslag raadplegen" doorloopt de route van de belegger: Opslag
  vóór de eerste opvraag, hergebruik, uitdrukkelijk verversen, bevestigd ontbreken,
  en stoppen met oorzaak bij een leesfout en bij een onzekere koppeling.
- De leescontrole staat op één plek. De test wordt niet groter dan nodig; wat dubbel
  bewijst, vervalt.
- `regels.toml` noemt `aimm.opruimen` bij `applicatie`. De diff van de beschermde
  bestanden bevat alleen die regel.
