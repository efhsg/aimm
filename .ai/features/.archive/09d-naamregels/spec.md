# Stap 09d — Naamregels

**Status:** accepted

**Voorwaarde.** [09c](../09c-koppeltabellen/spec.md) staat op `main`. De uitvoer van
`sh scripts/architectuur.sh` op de startcommit is de nulmeting van deze stap: 93 meldingen, A3 17 en A4 76.

## Resultaat

**Telt elk bedrag alleen via een standaardbegrip, de verankering of de rekenrelaties, en blijft
het anders open met de reden?**

De belegger ziet in Verdienkracht de geaccepteerde uitkomsten van de bronproeven. Waar AIMM een
bedrag nu op naam of op positie indeelt en de publicatie dat niet onderbouwt, blijft het bedrag
open met de reden. Onafhankelijk onderbouwde bedragen en maten blijven staan.

**Wat de normalisatie daarna doet.** De code beslist nergens meer op naam. Dat volgt uit
CLAUDE.md, *Bewaakte opbouw van de normalisatie*:

- **Een staat herkennen** is structuur. Bij ESEF en SEC wijzen standaardkoppen uit de koppeltabel
  de mogelijke resultatenrekeningen, balansen en kasstroomoverzichten aan. Onderscheid de
  geconsolideerde staat van toelichtingen en enkelvoudige staten met structureel bewijs zoals
  dimensies of rekenrelaties uit de opgeslagen publicatie. Zoek geen woorden in rolnamen of titels.
  Blijft de keuze onzeker, dan blijven alleen bedragen die die keuze vereisen open met de reden.
- **De betekenis van een post** volgt uit een standaardbegrip in de koppeltabel, uit de ESEF-verankering
  of uit de rekenrelaties van de publicatie. Positie in de presentatie bewijst geen betekenis.
  Is een extensie smaller dan het standaardbegrip waaraan ze is verankerd, dan kan ze binnen een
  door rekenrelaties bevestigd totaal dezelfde indeling krijgen als dat begrip (operationeel of
  daarbuiten). Een breder of smaller anker alleen bewijst nooit
  het gevraagde totaal. Omvat een post volgens de ankers beide kanten van de operationele grens,
  dan blokkeert die gemengde post de afleiding. Zonder voldoende bewijs blijft het bedrag open.
- **Omzet van reguliere ondernemingen.** Een rechtstreeks gerapporteerd standaardbegrip voor
  bedrijfsomzet uit de koppeltabel geldt als netto-omzet exclusief afgedragen accijnzen volgens
  [Doel en gegevens](../../../../docs/theorie/ondernemingen/doel-en-gegevens.md), tenzij de
  geconsolideerde staat daarover twijfel oproept. Twijfel ontstaat bij een accijnspost, aanwijzingen
  voor omzet inclusief belasting of een onverklaard verschil met kostprijs en brutowinst.
  Een algemene belastinglast alleen wekt geen twijfel. Dat verandert als de rekenrelaties tonen
  dat een belastingpost is opgenomen in de omzet volgens het standaardbegrip of daarvan wordt
  afgetrokken, ook als die post alleen aan de algemene belastinglast is verankerd. Bij twijfel telt alleen een
  gerapporteerd nettobedrag dat de rekenrelaties bevestigen. Anders blijft de omzet open met de reden.
- **Een afleiding** volgt de [generieke beslisregel](../../../../docs/onderzoek/bedrijfsresultaat-xbrl.md#generieke-beslisregel-voor-normalisatie)
  van AIMM. Ook na het vervallen van een uitsluitingsregel levert een afgewezen afbakening geen
  bedrag op. Strategieën per presentatiewijze delen één interface volgens CLAUDE.md.
- **De koppeltabellen** volgen de begrippen uit het rekenkader en *Doel en gegevens* per model.
  Leg elk standaardbegrip één keer per AIMM-begrip vast. Groepen voor afleidingen en controles
  verwijzen naar die koppeling. Controleer bij SEC per publicatie ook voor assen en leden de
  naamruimte en lokale naam tegen de tabel. Een gelijknamige extensie is geen standaardbegrip.
- **Een begrip dat geen analyse gebruikt, vervalt.** Welke begrippen een analyse gebruikt, staat in
  het rekenkader en in *Doel en gegevens* per model (zie CLAUDE.md). Een begrip dat alleen een afleiding
  of controle nodig heeft, blijft.

**Wat de controle daarna meldt.** `sh scripts/architectuur.sh` geeft status 0. Alle vijf regels
melden 0 en geen regel is onvolledig.

**Vóór de bouw.** Controleer of de opgeslagen leveringen voor alle bronproeven beschikbaar zijn,
ook voor GPC. Leg per proef de werkelijke uitkomst op de startcommit vast en toets aan de publicatie
hoe de tabel hieronder zonder naamregels haalbaar is. Controleer bij Apple en GPC ook de balanskeuze
en bij Shell waarom de vermengde baten geen bedrijfsresultaat toelaten. Noteer in het bouwverslag
bij welke ondernemingen en boekjaren in de proefset de naamtoetsen op accijnzen op de startcommit
de omzet bepalen of open laten. Verifieer de bron van
Hoffman, *Fundamental Accounting Concepts*, en vermeld vindplaats en bevinding in het bouwverslag.
Ontbrekende proefgegevens leveren geen bewijs. Blijkt een vereiste uitkomst alleen op naam haalbaar,
stop dan vóór de bouw en leg het conflict met bronbewijs aan Erwin voor.

**Bouwverslag.** De bouwer legt in `.ai/features/.archive/09d-naamregels/implementation/report.md` het bewijs
vast, en alleen Markdown in de featuremap:

- Breid `scripts/vergelijk.py` uit met GPC en laat het voor dezelfde leveringen van startcommit en
  nieuwe versie elk verschil in jaarcijfers en analyse tonen per onderneming, levering, boekjaar en
  veld, inclusief toegevoegde en verdwenen waarden. Geef oud en nieuw bedrag of **open**.
  Vul in het verslag elk verschil aan met reden en bronbewijs uit de publicatie. Toon overgangen
  van **open** naar bedrag apart met de beslisstap die het bedrag rechtvaardigt.
- Per bronproef de voorcontrole en de uiteindelijke AIMM-uitkomst met tabelregel, strategie of
  reden voor **open**.
- De naamtoetsen buiten het bereik van A3 en A4 en hun afhandeling, inclusief deeltekst met
  `in` en gelijkheid op alleen de lokale naam.
- De vervallen begrippen, elk met de analyse die het niet gebruikt.

**Bronproeven.** De tabel bepaalt de vereiste uitkomsten, ook als de startcommit afwijkt.

| Onderneming | Boekjaar | Uitkomst | Bron |
|---|---|---|---|
| Shell | 2025 | Bedrijfsresultaat, marge en ROCE **open** met uitleg. Omzet **266.886**, omloop **91,95**. | [bedrijfsresultaat-xbrl](../bedrijfsresultaat-xbrl/spec.md#acceptatietest-eigenaar) |
| GPC | 2025 | Bedrijfsresultaat **960,651** afgeleid, marge **3,95%**, ROCE **8,83%**, omloop **223,29**. | idem |
| Ahold Delhaize | 2025 | Bedrijfsresultaat **3.542**, langs twee routes. | [bronproef](../../../../docs/onderzoek/bedrijfsresultaat-xbrl.md#ahold-delhaize-2025--eur--het-subtotaal-langs-twee-kanten-controleren) |
| Apple | 2025 | Bedrijfsresultaat **133.050**, rechtstreeks gerapporteerd. | [bronproef](../../../../docs/onderzoek/bedrijfsresultaat-xbrl.md#verenigde-staten--boekjaar-2025--usd) |
| ING | 2025 | Kostenratio **54,63%** (12.583 / 23.035). | [03c](../03c-afgeleide-bankcijfers/spec.md) |
| NN Group | 2025 | Opbrengsten **11.517**, verzekeringsresultaat **1.369**. | [verzekeraars](../../../../docs/theorie/verzekeraars/rekenkader.md#europese-bronproef) |

De proefset is die van 09b, plus GPC. Sampo en Tryg hebben in AIMM geen jaarcijfers en bewijzen
hier niets. Voor Progressive en Travelers toont AIMM geen schaderatio; het verschillenoverzicht dekt ze.

**Wat niet verandert.** Ophalen, opslag, analyse en rapportage. `scripts/check.sh` en de controle
blijven ongewijzigd; de blokkerende aanroep komt na deze stap.

## Bewezen oplossing

- **De beslisregel van AIMM zelf.** [Bedrijfsresultaat uit XBRL](../../../../docs/onderzoek/bedrijfsresultaat-xbrl.md#generieke-beslisregel-voor-normalisatie)
  legt vast wanneer een bedrag direct, als eigen subtotaal, afgeleid of open is. Deze stap past hem
  toe zonder naamregels.
- **Verankering.** De ESEF-verordening ([2019/815, bijlage IV](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A02019R0815-20260407))
  verankert extensies in de primaire staten in de IFRS-taxonomie. Een breder of smaller anker
  bewijst geen gelijkheid ([ESMA-handboek, 1.4](https://www.esma.europa.eu/sites/default/files/library/esma32-60-254_esef_reporting_manual.pdf#page=20)).
- **Rekenrelaties.** [XBRL Calculations 1.1](https://www.xbrl.org/guidance/adopting-calc1-1/) bepaalt
  hoe totalen en afronding sluiten.

## Acceptatietest eigenaar

1. **De controle.** `sh scripts/architectuur.sh` geeft status 0. Alle vijf regels melden 0.
   Controleer in het verslag ook hoe de toetsen op `Interest` in `bedrijfsresultaat.py`,
   `Depreciation` in `banken.py` en lokale namen van SEC-assen en -leden zijn opgelost.
2. **De bronproeven.** Vergelijk de startwaarden en het bronbewijs met de eindwaarden. Die
   voldoen aan de tabel. Het verslag vermeldt ook de uitkomst van de broncontrole van Hoffman.
   Open bij Shell en GPC Verdienkracht: Shell toont het bedrijfsresultaat open met uitleg, GPC toont
   het als afgeleid. Controleer voor de genoteerde accijnsgevallen ook bij gelijke uitkomsten
   aan de publicatie waarom het standaardbegrip volstaat, welke rekenrelaties het nettobedrag
   bevestigen of waarom de omzet **open** blijft. Het vervallen van een naamtoets neemt
   een aanwijzing voor inbegrepen accijnzen op zichzelf niet weg.
3. **De verschillen.** Vergelijk het verslag met de veldverschillen van `scripts/vergelijk.py`
   inclusief GPC. Elk verschil heeft een reden en bronbewijs. Controleer drie verschillen
   tegen de publicatie of alle verschillen als er minder zijn. Neem een overgang van **open**
   naar bedrag en de bijbehorende beslisstap mee als die overgang voorkomt.
4. **De tabellen.** Binnen een model staat geen standaardbegrip twee keer bij hetzelfde AIMM-begrip.
   Controleer dat groepen de koppeling voor nettowinst met `us-gaap:NetIncomeLoss` hergebruiken.
   Het bouwverslag noemt de vervallen begrippen met de reden.
5. **Geen gedragswijziging elders.** `sh scripts/check.sh` slaagt. De diff wijzigt onder
   `backend/aimm` alleen `normalisatie`, en niets in `frontend` of `scripts/architectuur`.
