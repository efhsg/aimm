# Bouwverslag 09f · Van bruto kasinvesteringen naar vrije kasstroom

Startcommit `e8e79b3` (spec SHA-256 `327af1e0…`). Werkmap `delivery/run-657-09f-bruto-kasinvesteringen`.
Dit verslag beschrijft alleen wat deze bouwstap deed en mat.

## Uitkomst in het kort

- `sh scripts/check.sh`: geslaagd (52 backendtests, frontend-typecontrole).
- `sh scripts/architectuur.sh`: A1–A5 0, "geen schendingen".
- `normalisatie.PUBLICATIEKEUZE` is 67 (was 66). Bestaande reeksen en analyses worden bij openen
  opnieuw berekend uit de opgeslagen leveringen.
- De diff raakt onder `backend/aimm` alleen `normalisatie`. Analyse en rapportage tonen het herstelde
  bedrag zonder wijziging; de tussenstand voor alleen materiële aankopen bestond al.

## Oorzaak

In `normalisatie/ondernemingen/kasposten.py` blokkeerde elke niet-ingedeelde post in de
investeringsstaat het totaal ("De overige investeringskasstromen zijn niet uitgesplitst").
Bij Ahold betrof dat in alle zes jaren drie soorten posten, met de echte publicaties nagegaan:

| Post | Gewicht | Waarom het geen aankoop van bedrijfsmiddelen is |
|---|---:|---|
| `ifrs-full:OtherInflowsOutflowsOfCashClassifiedAsInvestingActivities` | +1 | Algemeen overig saldo (−61 in 2025). |
| `aholddelhaize:LeasePaymentsReceivedOnLeaseReceivables` | +1 | Volgens de ESEF-verankering smaller dan het algemene overige saldo. |
| `ifrs-full:CashFlowsFromUsedInDecreaseIncreaseInShorttermDepositsAndInvestments` | +1 | Mutatie in kortlopende deposito's en beleggingen (2020–2024). |

## Wijziging

Eén plek, `_investeringen` in `kasposten.py`, plus één tabelregel:

1. Het algemene overige saldo telt niet mee en blokkeert niet, onder IFRS
   (`overig_investeringssaldo`) net als al onder US GAAP (`overige_investeringen`).
   De aparte blokkade op een niet-uitgesplitst IFRS-saldo vervalt. De bestaande uitleg
   "Overige investeringskasstromen zijn niet meegeteld." verschijnt nu ook onder IFRS.
2. Een extensiebegrip dat volgens de verankering **alleen** onder dat algemene saldo valt,
   en zelf geen delen heeft, hoort bij dat saldo. Geen naamregel.
3. `ifrs.json` → `kasposten.overige_aankopen` krijgt
   `ifrs-full:CashFlowsFromUsedInDecreaseIncreaseInShorttermDepositsAndInvestments`
   (financiële beleggingen, geen bedrijfsmiddelen; taxonomiedefinitie).
4. Wat het totaal wél onzeker maakt, blijft onzeker: een onverankerd eigen begrip in de
   investeringsstaat (zoals Alphabets gemengde post van 1.592), een eigen begrip dat ook aan een
   aankoopbegrip is verankerd, en een afzonderlijk gemelde, verankerde betaling die niet aantoonbaar
   in het totaal zit (de softwarebetaling van 364). De redentekst luidt nu
   "Een andere investeringskasstroom kan aankopen van bedrijfsmiddelen bevatten".

## Tests

In `test_bruto_investeringen_onder_een_kassaldo` vervallen de verwachtingen die alleen op een
algemeen restsaldo berustten (een niet-gekoppelde post naast een ongesplitst saldo, en het geval
2.564 met −61). Dat laatste geval is nu een positieve proef met de Ahold-opbouw: 4.425 vrij en
2.220 na leases en rente. Een variant met extra verankering aan de aankoop blijft open.
Het risico van de softwarebetaling en het eigen saldo blijft getoetst; alleen de vaste redentekst
in de hulpcontrole is losgelaten.

## Bronproef in de eigen worktree

Ahold Delhaize (`AD.AS`, levering 1) en Alphabet (`GOOG.US`, levering 2) opgehaald via AIMM zelf.
Browserproef via `metBrowser` op **Verdienkracht → Van winst naar kas**:

| Proef | Uitkomst |
|---|---|
| Ahold 5 jaar | Operationeel 31.257 tegenover 10.694 (292,3%). Vrij 19.099, na leases en rente 9.244 (2021–2025). |
| Ahold 10 jaar | Zes jaren 2020–2025. Vrij 22.783, na leases en rente 11.195 tegenover 12.091. |
| Ahold 2025 herkomst | Bruto investeringen 2.564 uit f-317, `ifrs-full:PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities`; 6.989 − 2.564 = 4.425; 4.425 − 1.944 − 261 = 2.220. |
| Ahold jaarbedragen | Gelijk aan de tabel *Jaarbedragen Ahold* in de bronproef. |
| Alphabet 2025 | Tussenstand: 164.713 − 91.447 = 73.266. Bruto investeringen open met de tussenstanduitleg. |

## Onzeker

- Alleen Ahold en Alphabet zijn opnieuw genormaliseerd. Bij andere IFRS-ondernemingen kan een
  open totaal nu een bedrag worden als alleen het algemene overige saldo, een daaronder verankerd
  eigen begrip of de depositomutatie het blokkeerde. Overige onbekende standaardbegrippen blokkeren
  zoals voorheen.
- De onderzoeksnotitie verwijst nog naar regelnummers in de oude test.
