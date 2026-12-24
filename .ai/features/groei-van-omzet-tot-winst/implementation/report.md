# Bouwverslag: Groeit de winst mee met de omzet?

## Resultaat

**Verdienkracht** heeft bij een reguliere onderneming een nieuwe kaart, direct onder de kerncijfers. Zij toont de groei
van omzet, bedrijfsresultaat, groepswinst en verwaterde winst per aandeel over dezelfde jaren, het verloop per jaar,
**Wat vaststaat**, de grenzen, **Bekijk bedragen** en **Herkomst**. Het cijferpakket en de opdracht voor een specialist
bevatten dezelfde uitkomsten als tekst.

- **Winst per aandeel** (`normalisatie/winstreeks.py`): uit maximaal elf jaarverslagen, los van koers en notering. De
  aandelenbasis volgt uit de verslagen: een later verslag herhaalt het bedrag, of meldt met een XBRL-standaardbegrip de
  splitsing die het verschil verklaart. Anders blijft alleen die vergelijking open, met de reden. **Prijs** houdt zijn
  eigen zes verslagen.
- **Groei** (`analyse/groei.py`): één vergelijking met het beginjaar levert de groei én elk punt van het verloop. Zij
  beslist over percentage, woorden bij verlies, status, `≈`, "beperkt vergelijkbaar" en open. Rapportage toont dat.
- **Boekjaar van 53 weken**: het voorbehoud met beide lengtes staat ook bij de omzetgroei per jaar en over de periode en
  bij de tegel **Kas na leases en rente**.

## Besluit van Erwin: groepswinst Disney

De spec sprak zichzelf tegen. De tabel in de bronproef noemt +199,7%, de regel onder "Vergelijkbaar" laat een wissel
tussen voortgezette activiteiten en de hele groep open. Erwin koos de regel. De kaart toont 3.553 (2022) en 10.648 (2026)
miljoen USD, "open" en de reden. De code kent hiervoor geen uitzondering.

## Bewijs

Schermproef in de eigen testomgeving, op leveringen uit de broncache, vijf jaar:

| Onderneming | Periode | Omzet | Bedrijfsresultaat | Groepswinst | Winst per aandeel |
|---|---|---:|---:|---:|---:|
| Ahold Delhaize | 2021 → 2025 | +22,2% | +6,7% | +0,8% | +15,2% |
| Shell | 2021 → 2025 | +2,1% | +23,8% | −12,2% | +16,7% |
| Alphabet | 2021 → 2025 | +56,4% | +63,9% | +73,8% | +92,7% |
| Netflix | 2021 → 2025 | +52,1% | +115,1% | +114,6% | +125,1% |
| Disney | 2022 → 2026 | +23,7% | +130,2% | open | +227,3% |
| ASML | 2021 → 2025 | +75,5% | +71,1% | +66,5% | +75,7% |
| Sligro | 2021 → 2024 | +52,3% | ≈ +72,0% | ≈ +20,0% | ≈ +20,0% |
| Micron | 2022 → 2026 | +333,0% | +923,9% | open | +859,1% |

- Op de groepswinst van Disney na, volgens het besluit hierboven, zijn dit de percentages uit de bronproef.
- **Ahold, tien jaar**: alle reeksen beginnen in 2020. Dat jaar telt 53 weken, dus de groei is beperkt vergelijkbaar.
- **Netflix, tien jaar**: 0,43 wordt 0,043 USD; de groei is ≈ +5.783,7%. **Herkomst** toont het gemelde bedrag en de
  splitsing van 10 voor 1 uit de 10-K over 2025.
- **Disney**: "beperkt vergelijkbaar" staat bij +23,7%, bij +8,4% en in de kastegel, met 52 en 53 weken.
- **Verlies in het beginjaar**: Airbus toont over tien jaar "van verlies naar winst" met beide bedragen, zonder percentage.
- **Smal scherm** (360 px): de pagina loopt niet over; het verloop schuift binnen zijn eigen kader.
- **Bank of America** krijgt de kaart niet.
- **Bestaande cijfers**: `sh scripts/vergelijk.sh 45b8200` toont voor de twintig ondernemingen van de standaardlijst, naast
  de versienummers, alleen toevoegingen. Dat script vergelijkt jaarcijfers en Verdienkracht, niet de uitkomst van Prijs.
  Voor Prijs zijn de gebruikte verslagen gelijk en slagen de bestaande tests.
- `check.sh` (287 tests en de types), `architectuur.sh` (geen schendingen) en `opslagcontrole.sh` (35 van 35 leveringen)
  zijn groen. Daarna veranderden alleen twee stijlregels van de verlooptabel; die zijn op het smalle scherm bekeken.

`backend/tests/test_groei.py` bewaakt de aandelenbasis uit de jaarverslagen, en verlies, valuta en winstbasis in het
begin- of eindjaar.

## Wat onzeker blijft

- **Bonusaandelen onder IFRS.** AIMM kent daar geen standaardbegrip voor de verhouding. Bij Air Liquide en Iberdrola
  blijft de groei van de winst per aandeel open, met de afwijkende bedragen in de reden.
- **Alphabet, tien jaar.** Over 2016 en 2017 geven de gelezen verslagen geen verwaterde winst per aandeel als XBRL-bedrag.
  Die groei blijft open.
- **NextEra.** In geen van de tien jaren staat de netto-omzet vast; de kaart toont alleen die reden.
- **Afronding.** De eenheid voor `≈` volgt uit de nullen waarop de bedragen van een jaar eindigen. Het XBRL-kenmerk
  `decimals` is preciezer, maar staat niet in de jaarcijfers.
- **Twee valuta's.** In de doorgerekende ondernemingen kwam geen periode met twee valuta's voor. Die regel rust op de test.

De bouw gaf geen conflict met de architectuur.
