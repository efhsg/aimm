# Stap 09d — Naamregels

**Status:** draft

**Voorwaarde.** [09c](../.archive/09c-koppeltabellen/spec.md) staat op `main`. De uitvoer van
`sh scripts/architectuur.sh` op de startcommit is de nulmeting van deze stap: 93 meldingen, A3 17 en A4 76.

## Resultaat

**Telt elk bedrag alleen via een standaardbegrip, de verankering of de rekenrelaties, en blijft
het anders open met de reden?**

De belegger ziet in Verdienkracht de geaccepteerde uitkomsten van de bronproeven. Waar AIMM een
bedrag nu op naam of op positie indeelt en de publicatie dat niet onderbouwt, blijft het bedrag
open met de reden. Omzet, balans en maten die daar niet van afhangen, blijven staan.

**Wat de normalisatie daarna doet.** De code beslist nergens meer op naam. Dat volgt uit
CLAUDE.md, *Bewaakte opbouw van de normalisatie*:

- **Een staat herkennen** is structuur. Welke staat de resultatenrekening, de balans of het
  kasstroomoverzicht is, volgt uit de presentatie: bij ESEF uit standaardkoppen uit de
  koppeltabel, bij SEC uit het type in de roldefinitie (`Statement`, `Disclosure`, `Parenthetical`).
  Een lezer levert dat type. Geen code zoekt naar woorden als `summary`, `segment` of `Details`.
- **De betekenis van een post** volgt uit een standaardbegrip in de koppeltabel, uit de ESEF-verankering
  of uit de rekenrelaties van de publicatie. Een extensie die smaller is verankerd aan een
  standaardbegrip telt mee in diens categorie, maar is er niet gelijk aan. De positie van een post in de
  presentatie is geen bewijs. Ontbreekt dit bewijs, dan blijft het bedrag open.
- **Een afleiding** volgt de [generieke beslisregel](../../../docs/onderzoek/bedrijfsresultaat-xbrl.md#generieke-beslisregel-voor-normalisatie)
  van AIMM. Afleidingen per presentatiewijze, zoals naar functie of naar kostensoort, staan als
  strategieën in `strategieen/` achter één interface.
- **De koppeltabellen** zijn per AIMM-begrip geordend. Binnen een model staat elk standaardbegrip één
  keer per AIMM-begrip; nu staat bijvoorbeeld `us-gaap:NetIncomeLoss` zes keer.
- **Een begrip dat geen analyse gebruikt, vervalt.** Welke begrippen een analyse gebruikt, staat in
  het rekenkader en in *Doel en gegevens* per model (zie CLAUDE.md). Een begrip dat alleen een afleiding
  of controle nodig heeft, blijft.

**Wat de controle daarna meldt.** `sh scripts/architectuur.sh` geeft status 0. Alle vijf regels
melden 0 en geen regel is onvolledig.

**Bouwverslag.** De bouwer legt in `.ai/features/09d-naamregels/implementation/report.md` het bewijs
vast, en alleen Markdown in de featuremap:

- Per onderneming en jaar elk bedrag dat verandert of open valt: oud bedrag, nieuw bedrag of **open**,
  de reden en het bronbewijs (publicatie, begrip of rekenrelatie). Het vergelijkingshulpmiddel uit 09b
  levert die uitsplitsing per jaar, met de startcommit als referentie.
- De bronproeven hieronder, met per uitkomst de waarde in AIMM.
- De vervallen begrippen, elk met de analyse die het niet gebruikt.

**Bronproeven.** Dit zijn de geaccepteerde uitkomsten. AIMM geeft ze na deze stap nog steeds.

| Onderneming | Boekjaar | Uitkomst | Bron |
|---|---|---|---|
| Shell | 2025 | Bedrijfsresultaat, marge en ROCE **open** met uitleg. Omzet **266.886**, omloop **91,95**. | [bedrijfsresultaat-xbrl](../.archive/bedrijfsresultaat-xbrl/spec.md#acceptatietest-eigenaar) |
| GPC | 2025 | Bedrijfsresultaat **960,651** afgeleid, marge **3,95%**, ROCE **8,83%**, omloop **223,29**. | idem |
| Ahold Delhaize | 2025 | Bedrijfsresultaat **3.542**, langs twee routes. | [bronproef](../../../docs/onderzoek/bedrijfsresultaat-xbrl.md#ahold-delhaize-2025--eur--het-subtotaal-langs-twee-kanten-controleren) |
| Apple | 2025 | Bedrijfsresultaat **133.050**, rechtstreeks gerapporteerd. | [bronproef](../../../docs/onderzoek/bedrijfsresultaat-xbrl.md#verenigde-staten--boekjaar-2025--usd) |
| ING | 2025 | Kostenratio **54,63%** (12.583 / 23.035). | [03c](../.archive/03c-afgeleide-bankcijfers/spec.md) |
| NN Group | 2025 | Opbrengsten **11.517**, verzekeringsresultaat **1.369**. | [verzekeraars](../../../docs/theorie/verzekeraars/rekenkader.md#europese-bronproef) |

De proefset is die van 09b, plus GPC. Sampo en Tryg hebben in AIMM geen jaarcijfers en bewijzen
hier niets. Voor Progressive en Travelers toont AIMM geen schaderatio; het verschillenoverzicht dekt ze.

**Wat niet verandert.** Ophalen, opslag, analyse en rapportage. `scripts/check.sh` en de controle
blijven ongewijzigd; de blokkerende aanroep komt na deze stap.

## Bewezen oplossing

- **De beslisregel van AIMM zelf.** [Bedrijfsresultaat uit XBRL](../../../docs/onderzoek/bedrijfsresultaat-xbrl.md#generieke-beslisregel-voor-normalisatie)
  legt vast wanneer een bedrag direct, als eigen subtotaal, afgeleid of open is. Deze stap past hem
  toe zonder naamregels.
- **Verankering.** De ESEF-verordening ([2019/815, bijlage IV](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A02019R0815-20260407))
  verankert extensies in de primaire staten in de IFRS-taxonomie. Een breder of smaller anker
  bewijst geen gelijkheid ([ESMA-handboek, 1.4](https://www.esma.europa.eu/sites/default/files/library/esma32-60-254_esef_reporting_manual.pdf#page=20)).
- **Rekenrelaties.** [XBRL Calculations 1.1](https://www.xbrl.org/guidance/adopting-calc1-1/) bepaalt
  hoe totalen en afronding sluiten.
- **Staten herkennen bij SEC.** De EDGAR Filer Manual schrijft voor dat elke roldefinitie haar type
  noemt (`Statement`, `Disclosure`, `Schedule`, `Document`) en een staat tussen haakjes als
  `Parenthetical` markeert. Dat is structuur van het bronformaat, geen naam van een begrip.

## Acceptatietest eigenaar

1. **De controle.** `sh scripts/architectuur.sh` geeft status 0. Alle vijf regels melden 0.
2. **De bronproeven.** Het bouwverslag toont per bronproef de waarde in AIMM, gelijk aan de tabel.
   Open bij Shell en GPC Verdienkracht: Shell toont het bedrijfsresultaat open met uitleg, GPC toont
   het als afgeleid.
3. **De verschillen.** Het bouwverslag toont per onderneming en jaar elk veranderd of open bedrag,
   elk met reden en bronbewijs. Controleer drie verschillen steekproefsgewijs tegen de publicatie.
4. **De tabellen.** Binnen een model staat geen standaardbegrip twee keer bij hetzelfde AIMM-begrip.
   Het bouwverslag noemt de vervallen begrippen met de reden.
5. **Geen gedragswijziging elders.** `sh scripts/check.sh` slaagt. De diff wijzigt onder
   `backend/aimm` alleen `normalisatie`, en niets in `frontend` of `scripts/architectuur`.
