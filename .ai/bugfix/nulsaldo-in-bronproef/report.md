# De bronproef voor saldering vervangt een gemelde nul

## Symptoom en oorzaak

AIMM #212, R4-F1, versie 23b75ee. De test voor de aftrek in
`backend/tests/test_weerbaarheid.py` kiest met `or` tussen het gemelde
saldo en de som van de onderdelen. Een expliciete nul verdwijnt zo.
De huidige testgevallen gebruiken geen gemelde nul. Het risico is dat een
toekomstige proef slaagt zonder de bedoelde XBRL-invoer te gebruiken.

## Reproductie

Gebruik in de bestaande proef een lening van 41, een aftrek van 40 en
een gemeld saldo van 0 met een afrondingsmarge van 0,5. Controleer vóór
normalisatie de feiten voor het subtotaal, kort en passiva. Ze krijgen 1
in plaats van de opgegeven 0.

## Verwacht en te toetsen

Gebruik de som alleen als de opgave ontbreekt. Herhaal de proef met
gemelde nul en zonder opgave. De invoer is respectievelijk 0 en 1.
Bij invoer van de werkelijke nul geeft de productiecode al voor kort en
totaal hoogstens 1 en bij nul kas een onzeker oordeel. Behoud dit gedrag
en het bestaande geval van 40 min 40 met gemeld saldo 1. Beperk de
reparatie tot de bestaande bronproef.
