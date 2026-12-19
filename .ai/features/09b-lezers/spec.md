# Stap 09b — Lezers

**Status:** accepted

**Voorwaarde.** [09a](../.archive/09a-architectuurbewaking/spec.md) staat op `main`. De controle meldt
ook `subn` en elke aanroep na `from re import …`. `index`, `rindex` en `count` blijven reviewwerk,
net als `in` en het nemen van deelreeksen. De uitvoer van
`sh scripts/architectuur.sh` op de startcommit is de nulmeting van deze stap.

## Resultaat

**Lezen alle bronbestanden op één plek, zonder dat een uitkomst verandert?**

In Verdienkracht ziet de belegger precies dezelfde cijfers als vóór deze stap. Alleen de plek
waar en hoe normalisatie tekst ontleedt, verandert.

- Alle code die een opgeslagen bronbestand ontleedt, staat in `normalisatie/lezers/`. Dat geldt
  voor ESEF, SEC, EODHD, GLEIF en FIRDS. Lezers ontleden ook de ISIN en de
  noteringscode uit het verzoek en de opgeslagen AIMM-sleutel.
- Een lezer levert feiten en relaties in gestructureerde vorm, en alleen wat de huidige code
  gebruikt. Denk aan het begrip met voorvoegsel en naam apart, periode, eenheid, dimensies,
  presentatie- en rekenrelaties, de rol en of een begrip een kop is. CIK, ISIN en LEI komen op
  vorm gecontroleerd uit de lezer.
- Buiten `lezers/` bouwt `normalisatie` uitleg, sleutels en bronverwijzingen op uit
  gestructureerde gegevens en vergelijkt die gegevens exact. Alleen de onderstaande
  betekenisregels mogen daar tot 09c nog tekst bewerken of ontleden.
  Bij `controleer_koppeling` blijft de bescherming van opgeslagen sleutels gelijk. Een eerdere
  `ISIN:…` mag wijzigen. Een andere sleutel na `CIK:…` of `LEI:…` wordt geweigerd, behalve
  bij de bestaande bevestigde overgang van CIK naar LEI.
- De modelcode bepaalt tot 09c wat een post of staat betekent op grond van een naam of
  verslagtekst. Die regels vervangt 09c door koppeltabellen en strategieën.

| Hoort in `lezers/` | Hoort tot 09c in de modelcode |
|---|---|
| Een begrip splitsen in voorvoegsel en naam | Op naam herkennen dat een post accijns, rente of niet-operationeel is |
| Herkennen dat een begrip een kop is (`…Abstract`) | Op de naam van een rol kiezen welke staat telt (`summary`, `segment`, `parenthetical`) |
| Een rol-URI ontleden en het laatste paddeel leveren | Namen voor een betekenisregel vergelijkbaar maken, bijvoorbeeld door hoofdletters of scheidingstekens te negeren |
| Een periode, eenheid of bestandsnaam ontleden | Een begripsnaam afleiden uit een andere naam |
| CIK, ISIN en LEI op vorm controleren | Begripsnamen in lijsten en voorwaarden |
| De tekst van een kop of tabelregel leveren | Uit de titel afleiden dat een aankoop bruto kasinvesteringen betreft |

Modelkeuze en de vergelijking tussen bronnen blijven buiten `lezers/` en gebruiken alleen exacte
vergelijking. De modelcode is `normalisatie/ondernemingen/`, `normalisatie/banken.py` en
`normalisatie/verzekeraars.py`. Betekenisregels die voor meerdere modellen hetzelfde zijn,
staan één keer in `normalisatie/gedeeld.py`. Ook dat bestand telt als modelcode voor 09b.
Dit geldt onder meer voor de rolfilters en de koppeling van koppen aan begrippen in
`groepsstaten` en `_jaarstaten`. Staat code uit stap 09 al op `main`, dan geldt dit ook daarvoor.

**Wat de controle daarna meldt.**

- A1, A2 en A5 melden 0.
- A4 meldt alleen nog in de modelcode, en elke melding daar betreft een betekenisregel uit de rechterkolom.
- A3 meldt niets in `normalisatie/lezers/`. Begripsnamen uit de huidige leescode verhuizen naar de
  modelcode en tellen daar mee voor 09c.
- De uitvoer op de commit waarmee 09b op `main` komt, is de nulmeting van 09c. Er wordt geen
  bestand opgeslagen.

**Gelijke uitkomsten.** Voor elke onderneming in de proefset geven model, identificatie,
jaarcijfers en analyse exact dezelfde JSON als op de startcommit. Dat omvat lege waarden,
toelichtingen en bronverwijzingen. Vergelijk ook de exacte uitkomsten van
`identificatiebronnen`, `aanvullende_bronnen` en `bijlagen`, inclusief de gekozen dossiers.
Speel daarvoor met de opgeslagen bestanden de stappen van `app.verzamel` na met alleen
de bestanden die per stap beschikbaar waren. De vergelijking gebruikt de SHA-256 van JSON met gesorteerde
sleutels. Bij een ontbrekende levering toont het hulpmiddel per onderneming **ontbreekt**
met de reden. Dat telt niet als gelijk.

| Grondslag | Ondernemingen | Banken | Verzekeraars |
|---|---|---|---|
| IFRS (ESEF) | Shell, Ahold Delhaize, Heineken, TotalEnergies, ASML, Airbus | ING, ABN AMRO, Nordea, Santander | NN Group, Sampo, Tryg |
| US GAAP (SEC) | Apple, Alphabet, Nike | Bank of America | Travelers, Progressive |

Gebruik in de eigen worktree de opgeslagen leveringen, zo nodig uit een
[herstelde dump met bijbehorende bronbestanden](../../../README.md#back-up-en-herstel).
Haal ontbrekende leveringen vooraf eenmaal op met AIMM op de startcommit.
Het hulpmiddel onder `scripts/` draait in het api-image. Het krijgt de referentiecommit
als invoer en rekent bij elke uitvoering beide versies door op dezelfde opgeslagen
leveringen met dezelfde ophaaltijden. In 09b toont het hulpmiddel per onderneming en onderdeel
**gelijk**, **verschil** of **ontbreekt**. Een uitsplitsing per jaar voegt 09c toe.

Eén karakteriseringstest legt de drie gevallen van `controleer_koppeling` vast die de
proefset niet dekt.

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
   - Bekijk vijf A4-meldingen in de modelcode. Elke melding betreft de betekenis van een
     naam of verslagtekst.
   - Controleer ook de diff van `lezers/` op betekenisregels die A3 mist en A4 daar niet
     controleert. De rolfilters, `TOELICHTING` en `RESULTAATKOP` staan in `gedeeld.py`
     en de duiding van bruto kasinvesteringen blijft bij `_bevestig_bruto` in de modelcode.
   - Controleer in de diff buiten `lezers/` dat tekstontleding uit eerdere A4-meldingen
     niet is vervangen door slicing, `in` op tekst, `count`, `index` of `rindex`.
2. **Gelijke uitkomsten.** Draai het vergelijkingshulpmiddel met de startcommit als referentie.
   - Elke onderneming staat op **gelijk** voor model, identificatie, jaarcijfers, analyse
     en de keuze van identificatiebronnen, aanvullende bronnen en bijlagen.
   - Alle 19 ondernemingen zijn aanwezig.
   - Draai dezelfde karakteriseringstest voor `controleer_koppeling` op de startcommit
     en op het resultaat. Beide keren slaagt de test. Een eerdere ISIN kan
     plaatsmaken voor een CIK, een onbevestigde wijziging van CIK of LEI wordt geweigerd
     en de bevestigde overgang van CIK naar LEI blijft toegestaan.
3. **Verdienkracht.** Open Shell, ING en NN Group, en Apple, Bank of America en Progressive.
   Elk laat Verdienkracht met cijfers en bronverwijzingen zien.
4. **Geen gedragswijziging elders.** `sh scripts/check.sh` slaagt. De diff wijzigt onder
   `backend/aimm` alleen `normalisatie`, en niets in `frontend`.
