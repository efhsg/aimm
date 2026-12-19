# Stap 09c — Koppeltabellen

**Status:** draft

**Voorwaarde.** [09b](../.archive/09b-lezers/spec.md) staat op `main`. A5 van de controle toont bij
elke melding het regelnummer van de gemelde sleutel of waarde zelf, ook als dezelfde naam eerder in
het bestand voorkomt. Die aanpassing staat vóór de start op `main`, buiten de Loop, omdat de controle
beschermd is. De uitvoer van `sh scripts/architectuur.sh` op de startcommit is de nulmeting van deze stap.

## Resultaat

**Staan de standaardbegrippen in tabellen, zonder dat een uitkomst verandert?**

In Verdienkracht ziet de belegger precies dezelfde cijfers als vóór deze stap. Alleen de plek
waar staat welk standaardbegrip bij welk AIMM-begrip hoort, verandert.

- Per verslaggevingsgrondslag is er één JSON-bestand in `normalisatie/tabellen/`: één voor IFRS
  en één voor US GAAP. Elk bestand heeft een groep per model (`ondernemingen`, `banken`,
  `verzekeraars`) en een groep `gedeeld` voor wat de modellen met dezelfde betekenis delen.
- Een tabelregel koppelt een AIMM-begrip aan standaardbegrippen, voluit als `prefix:Begrip` en in
  de volgorde waarin de code ze nu probeert. Een verzameling zonder volgorde, zoals een lijst van
  kostenposten, blijft een verzameling.
- Een begrip dat de code nu exact vergelijkt, verhuist naar een tabel. Dat geldt voor lijsten,
  verzamelingen, woordenboeken en gelijkheidstoetsen. De code leest het begrip daarna uit de tabel.
  Vult de code een losse naam aan met een vast voorvoegsel, zoals `"us-gaap:" + tag` in
  `banken.py`, dan komt het begrip voluit in de tabel.
- Een begrip in een patroon, een voorvoegseltoets of een deeltekstvergelijking blijft staan.
  Ook een vergelijking op alleen de naam, zonder voorvoegsel, blijft staan: die treft ook
  extensiebegrippen. Dat zijn naamregels. 09d vervangt ze door verankering, rekenrelaties of strategieën.
- Deze stap voegt geen begrip toe en laat er geen weg. Elk begrip in de tabellen stond op de
  startcommit al in de code.

**Wat de controle daarna meldt.**

- A1, A2 en A5 melden 0. Geen regel is onvolledig.
- A3 meldt alleen nog begripsnamen in naamregels: in een patroon, een voorvoegseltoets of een
  deeltekstvergelijking.
- A4 meldt niet meer dan op de startcommit.
- De uitvoer op de commit waarmee 09c op `main` komt, is de nulmeting van 09d. Er wordt geen
  bestand opgeslagen.

**Gelijke uitkomsten.** Het vergelijkingshulpmiddel uit 09b rekent met de startcommit als
referentie dezelfde proefset van 19 ondernemingen door, met de leveringen zoals in
[09b](../.archive/09b-lezers/spec.md#resultaat). Elke onderneming staat op **gelijk**
voor model, identificatie, jaarcijfers, analyse en de keuze van bronnen en bijlagen. Sampo en
Tryg hebben in AIMM nu geen jaarcijfers. Ze tonen dus gelijk leeg. Voor de Europese verzekeraars
bewijst daarom alleen NN Group de tabellen.

**Wat niet verandert.** De publieke ingang van `normalisatie`, de lezers, wat opslag bewaart,
ophalen, analyse en rapportage. `scripts/check.sh` blijft ongewijzigd; de controle blokkeert pas na 09d.

## Bewezen oplossing

- **Koppeltabellen als gegevens.** [edgartools](https://edgartools.readthedocs.io/en/latest/xbrl/concepts/standardization/)
  legt de koppeling van XBRL-begrippen aan standaardbegrippen vast in JSON-tabellen, los van de code.
  AIMM neemt die vorm over. De keuze voor JSON volgt edgartools; A5 staat JSON en TOML toe.
- **Gedrag vastleggen vóór het herstructureren.** Dezelfde karakteriseringsvergelijking als in
  [09b](../.archive/09b-lezers/spec.md#bewezen-oplossing): per onderneming de SHA-256 van JSON met
  gesorteerde sleutels.
- **Waarom eerst de tabellen.** Een exact vergeleken begrip verplaatsen verandert geen uitkomst.
  Een naamregel vervangen kan een bedrag laten verschuiven of open laten vallen. Dat vraagt
  bronbewijs per verschil en hoort daarom in 09d.

## Acceptatietest eigenaar

1. **De controle.** Draai `sh scripts/architectuur.sh`.
   - A1, A2 en A5 melden 0. Geen regel is onvolledig.
   - A4 meldt niet meer dan op de startcommit.
   - Bekijk vijf A3-meldingen. Elk staat in een patroon, een voorvoegseltoets of een
     deeltekstvergelijking.
2. **De tabellen.** Open `normalisatie/tabellen/`.
   - Er is één bestand voor IFRS en één voor US GAAP, elk met de groepen `ondernemingen`,
     `banken`, `verzekeraars` en `gedeeld`.
   - Elke begripsnaam in de tabellen kwam op de startcommit voor in de code.
   - Bij de omzet van ondernemingen staan de standaardbegrippen in dezelfde volgorde als
     op de startcommit in `bedrijfsresultaat.py`.
3. **Gelijke uitkomsten.** Draai het vergelijkingshulpmiddel met de startcommit als referentie.
   Alle 19 ondernemingen staan op **gelijk**. Er ontbreekt er geen.
4. **Verdienkracht.** Open Shell, ING en NN Group, en Apple, Bank of America en Progressive.
   Elk laat Verdienkracht met cijfers en bronverwijzingen zien.
5. **Geen gedragswijziging elders.** `sh scripts/check.sh` slaagt. De diff wijzigt onder
   `backend/aimm` alleen `normalisatie`, en niets in `frontend` of `scripts`.
