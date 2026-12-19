# Stap 09b — Lezers

**Status:** draft

**Voorwaarde.** [09a](../.archive/09a-architectuurbewaking/spec.md) staat op `main`. De controle meldt
ook `subn` en elke aanroep na `from re import …`. `index`, `rindex` en `count` blijven reviewwerk,
net als `in`: in `normalisatie` gaan ze alleen over posities in lijsten. De uitvoer van
`sh scripts/architectuur.sh` op de startcommit is de nulmeting van deze stap.

## Resultaat

**Lezen alle bronbestanden op één plek, zonder dat een uitkomst verandert?**

In Verdienkracht ziet de belegger precies dezelfde cijfers als vóór deze stap. Alleen de plek
waar de code bronbestanden leest, verandert.

- Alle code die een opgeslagen bronbestand ontleedt, staat in `normalisatie/lezers/`. Dat geldt
  voor ESEF, SEC, EODHD, GLEIF en FIRDS.
- Een lezer levert feiten en relaties in gestructureerde vorm, en alleen wat de huidige code
  gebruikt. Denk aan het begrip met voorvoegsel en naam apart, periode, eenheid, dimensies,
  presentatie- en rekenrelaties, de rol en of een begrip een kop is. CIK, ISIN en LEI komen op
  vorm gecontroleerd uit de lezer.
- Buiten `lezers/` ontleedt `normalisatie` geen tekst meer. Eigen AIMM-tekst, zoals uitleg,
  sleutels en referenties, wordt gestructureerde gegevens met exacte vergelijking.
- Een naamregel die bepaalt wát een post of staat betekent, blijft in de modelcode staan.
  Die regels vervangt 09c door koppeltabellen en strategieën.

| Verhuist in deze stap naar `lezers/` | Blijft voor 09c in de modelcode |
|---|---|
| Een begrip splitsen in voorvoegsel en naam | Op naam herkennen dat een post accijns, rente of niet-operationeel is |
| Herkennen dat een begrip een kop is (`…Abstract`) | Op de naam van een rol kiezen welke staat telt (`summary`, `segment`, `parenthetical`) |
| Een rol-URI, periode, eenheid of bestandsnaam ontleden | Een begripsnaam afleiden uit een andere naam |
| CIK, ISIN en LEI op vorm controleren | Begripsnamen in lijsten en voorwaarden |

Modelkeuze en de vergelijking tussen bronnen blijven buiten `lezers/` en gebruiken alleen exacte
vergelijking. De modelcode is `normalisatie/ondernemingen/`, `normalisatie/banken.py` en
`normalisatie/verzekeraars.py`. Staat code uit stap 09 al op `main`, dan geldt dit ook daarvoor.

**Wat de controle daarna meldt.**

- A1, A2 en A5 melden 0.
- A4 meldt alleen nog in de modelcode, en elke melding daar is een naamregel uit de rechterkolom.
- A3 meldt niets in `normalisatie/lezers/`. Begripsnamen uit de huidige leescode verhuizen naar de
  modelcode en tellen daar mee voor 09c.
- De uitvoer op de commit waarmee 09b op `main` komt, is de nulmeting van 09c. Er wordt geen
  bestand opgeslagen.

**Gelijke uitkomsten.** Voor elke onderneming in de proefset geven model, identificatie,
jaarcijfers en analyse exact dezelfde JSON als op de startcommit. Dat omvat lege waarden,
toelichtingen en bronverwijzingen. De vergelijking gebruikt de SHA-256 van JSON met gesorteerde
sleutels. Een onderneming waarvan de levering ontbreekt, telt niet als gelijk.

| Grondslag | Ondernemingen | Banken | Verzekeraars |
|---|---|---|---|
| IFRS (ESEF) | Shell, Ahold Delhaize, Heineken, TotalEnergies, ASML, Airbus | ING, ABN AMRO, Nordea, Santander | NN Group, Sampo, Tryg |
| US GAAP (SEC) | Apple, Alphabet, Nike | Bank of America | Travelers, Progressive |

Het hulpmiddel voor deze vergelijking staat onder `scripts/` en draait in het api-image. Beide
versies verwerken dezelfde opgeslagen leveringen. 09c gebruikt het hulpmiddel opnieuw om
verschillen per onderneming en jaar te tonen.

**Wat niet verandert.** De publieke ingang van `normalisatie`, wat opslag bewaart, ophalen,
analyse en rapportage. Bestaande tests blijven groen en mogen naar de nieuwe plek van de code
verwijzen. `scripts/check.sh` blijft ongewijzigd, dus de controle blokkeert nog niets.

## Bewezen oplossing

- **Gedrag vastleggen vóór het herstructureren.** Michael Feathers noemt dit een
  *characterization test* (*Working Effectively with Legacy Code*, 2004, hoofdstuk 13). AIMM deed
  dat al in de [ESEF-praktijkproef](../../../docs/onderzoek/esef-praktijkproef.md): per onderneming
  de SHA-256 van de genormaliseerde reeks en de analyse. Deze stap hergebruikt die meetwijze.
- **Feiten in de vorm van het OIM.** Het [Open Information Model, § 3.2](https://www.xbrl.org/Specification/oim/REC-2021-10-13/oim-REC-2021-10-13.html)
  beschrijft een feit met begrip, entiteit, periode, eenheid en dimensies. xBRL-JSON volgt die
  vorm al. De lezers leveren dezelfde onderdelen. AIMM neemt de vorm over, niet een bibliotheek
  als Arelle: de huidige leescode werkt al, en een andere parser kan uitkomsten veranderen.
- **Waarom eerst de lezers.** Ontleden van een bronformaat heeft geen financiële betekenis. Het
  kan dus verhuizen met exact gelijke uitkomsten. Naamregels vervangen door verankering en
  rekenrelaties kan een bedrag laten verschuiven of open laten vallen. Dat vraagt bronbewijs per
  verschil en hoort daarom in 09c.

## Acceptatietest eigenaar

1. **De controle.** Draai `sh scripts/architectuur.sh`.
   - A1, A2 en A5 melden 0. Geen regel is onvolledig.
   - A4 meldt niets buiten de modelcode.
   - A3 meldt niets in `normalisatie/lezers/`.
   - Bekijk vijf A4-meldingen in de modelcode. Elke melding bepaalt op naam wat een post of staat
     betekent.
2. **Gelijke uitkomsten.** Draai het vergelijkingshulpmiddel op de proefset.
   - Elke onderneming staat op **gelijk** voor model, identificatie, jaarcijfers en analyse.
   - Er ontbreekt geen onderneming.
3. **Verdienkracht.** Open Shell, ING en NN Group, en Apple, Bank of America en Progressive.
   Elk laat Verdienkracht met cijfers en bronverwijzingen zien.
4. **Geen gedragswijziging elders.** `sh scripts/check.sh` slaagt. De diff wijzigt onder
   `backend/aimm` alleen `normalisatie`, en niets in `frontend`.
