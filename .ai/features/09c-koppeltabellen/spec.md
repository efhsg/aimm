# Stap 09c — Koppeltabellen

**Status:** accepted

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
- Een tabelregel vermeldt de standaardbegrippen voor een AIMM-begrip of voor het herkennen
  van de structuur van een staat, voluit als `prefix:Begrip` en in de volgorde waarin de code
  ze nu probeert. Een verzameling zonder volgorde blijft een verzameling.
- Een begrip dat de code nu exact vergelijkt, verhuist naar een tabel. Dat geldt voor lijsten,
  verzamelingen, woordenboeken en gelijkheidstoetsen. De code leest het begrip daarna uit de tabel.
  Schrijf alle varianten voluit die de code voor zo'n vergelijking uit vaste naamdelen vormt,
  ook als de code een voorvoegsel apart toevoegt of tekst vervangt.
  Ook vaste namen die de code uitsluitend binnen standaardtaxonomieën vergelijkt, komen
  in de tabel met het voorvoegsel van de bijbehorende taxonomie. Voor US GAAP-sleutels
  uit Companyfacts vormt de code de volledige naam met het bestaande `samengesteld(US_GAAP, tag)`.
  Waar de SEC-lezer voor assen en leden uit US GAAP of SRT alleen de lokale naam levert,
  vergelijkt de code die met de lokale naam uit de tabel.
- **Naamregels** blijven staan. Patronen, begin- of eindtoetsen op de naam en
  deeltekstvergelijkingen blijven naamregels, ook als ze alleen standaardbegrippen treffen.
  Alleen bij een vergelijking op alleen de naam beslist of die ook extensiebegrippen kan
  treffen. 09d vervangt de naamregels door verankering, rekenrelaties of strategieën.
- Deze stap voegt geen begrip toe en laat er geen weg. De code op de startcommit gebruikte
  elk begrip in de tabellen al.

**Wat de controle daarna meldt.**

- A1, A2 en A5 melden 0. Geen regel is onvolledig.
- A3 meldt alleen nog begripsnamen in de hierboven omschreven naamregels.
- A4 meldt niet meer dan op de startcommit.
- De uitvoer op de commit waarmee 09c op `main` komt, is de nulmeting van 09d. Er wordt geen
  bestand opgeslagen.

**Gelijke uitkomsten.** Het vergelijkingshulpmiddel uit 09b rekent met de startcommit als
referentie dezelfde proefset van 19 ondernemingen door, met de leveringen zoals in
[09b](../.archive/09b-lezers/spec.md#resultaat). Elke onderneming staat op **gelijk**
voor model, identificatie, jaarcijfers, analyse en de keuze van bronnen en bijlagen. Sampo en
Tryg hebben in AIMM nu geen jaarcijfers. Ze tonen dus gelijk leeg. Voor de Europese verzekeraars
bewijst daarom alleen NN Group de tabellen.

**Bouwverslag.** De bouwer legt in `.ai/features/09c-koppeltabellen/implementation/report.md`
het bewijs vast. Per koppeling staan daar de begrippen op de startcommit, de begrippen in de tabel
en het verschil in beide richtingen. Daarnaast staat er de vergelijkingstabel van de 19 ondernemingen.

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
   - Bekijk vijf A3-meldingen. Elke melding valt onder de naamregels uit **Resultaat**.
2. **De tabellen.** Open `normalisatie/tabellen/`.
   - Er is één bestand voor IFRS en één voor US GAAP, elk met de groepen `ondernemingen`,
     `banken`, `verzekeraars` en `gedeeld`.
   - Het bouwverslag toont per koppeling een leeg verschil in beide richtingen. Het omvat
     de varianten die de code door samenvoeging of vervanging vormt, aangevulde voorvoegsels
     en korte namen zoals `Assets` die A3 kan missen. Bij SEC-assen en -leden is `us-gaap:` of
     `srt:` gekozen volgens de brontaxonomie.
   - Controleer drie koppelingen steekproefsgewijs tegen de code op de startcommit.
   - Bij de omzet van ondernemingen staan de standaardbegrippen in dezelfde volgorde als
     op de startcommit in `bedrijfsresultaat.py`.
3. **Gelijke uitkomsten.** Draai het vergelijkingshulpmiddel met de startcommit als referentie.
   Alle 19 ondernemingen staan op **gelijk**. Er ontbreekt er geen.
4. **Verdienkracht.** Open Shell, ING en NN Group, en Apple, Bank of America en Progressive.
   Elk laat Verdienkracht met cijfers en bronverwijzingen zien.
5. **Geen gedragswijziging elders.** `sh scripts/check.sh` slaagt. De diff wijzigt onder
   `backend/aimm` alleen `normalisatie`, en niets in `frontend` of `scripts`.
