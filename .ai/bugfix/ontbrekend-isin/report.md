# Verdienkracht blokkeert SEC-jaarcijfers bij ontbrekend tweede ISIN

## Symptoom

Registreer JPMorgan Chase (JPM.US) en open Verdienkracht. AIMM meldt
‘Het ISIN ontbreekt of wijkt af bij EODHD.’ Bank of America (BAC.US)
geeft dezelfde melding.

## Oorzaak

Sinds 03a behandelt normalisatie een ontbrekend ISIN in Fundamentals als
tegenspraak met de registratie. Daardoor valt de CIK weg vóór de SEC-opvraag.
Op 17 december 2026 leverde EODHD voor beide primaire noteringen het ISIN
bij zoeken en een leeg General.ISIN bij Fundamentals.

| Notering en PrimaryTicker | ISIN bij zoeken | General.Code | General.CIK |
|---|---|---|---|
| JPM.US | US46625H1005 | JPM | 0000019617 |
| BAC.US | US0605051046 | BAC | 0000070858 |

## Gewenst gedrag

Een ontbrekend tweede ISIN verhindert het gebruik van de CIK niet wanneer
de levering de geregistreerde notering eenduidig bevestigt. Dit geldt ook
bij normalisatie van bewaarde leveringen. Bij twijfel of strijdige gegevens
blijven ondernemingen gescheiden en ziet de belegger waarom.

## Acceptatie

1. Kies voor JPM.US en BAC.US **Opnieuw ophalen**, ook als de eerdere fout
   al is opgeslagen. Zie je bij beschikbare SEC-jaarcijfers voor elke bank
   de eigen kostenratio en onderliggende bedragen?
2. Controleer met dezelfde levering een afwijkend ISIN, en daarna een ontbrekend
   ISIN zonder bevestigde notering. Blijven de cijfers van een andere onderneming
   buiten beeld en eerder betrouwbare cijfers behouden?
