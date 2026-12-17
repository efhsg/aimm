# Stap 3a — Eén financiële gegevensbasis per onderneming

**Status:** concept

## Resultaat

Als ik een andere beursnotering van hetzelfde aandeel kies, zie ik in
**Verdienkracht** meteen dezelfde jaarcijfers, verslagvaluta, bron en
ophaaltijd. Ook na een herstart kan ik de bedragen en de uitkomst zonder
bronverbinding raadplegen. Alleen **Opnieuw ophalen** ververst de cijfers.

Dit vervangt de afspraak uit stap 02 om bij een noteringswissel een aparte
reeks op te halen.

## Wat verandert

Maak de bestaande jaarreeks van Verdienkracht beschikbaar volgens de
[architectuur](../../../CLAUDE.md#architectuur). Normalisatie bepaalt uit de
bronidentificatie welke onderneming rapporteert. Ook verschillende aandelen van die onderneming
delen haar cijfers zodra de identiteit vaststaat. Een ISIN identificeert het
aandeel. Een gelijke naam of ticker bewijst geen gedeelde onderneming.
Bij twijfel blijven de gegevens gescheiden. Het verwijderen van één aandeel
laat de cijfers van de overige aandelen intact.

Bewaar de onbewerkte levering, de genormaliseerde jaarreeks en de uitkomst
afzonderlijk. Behoud bij de bedragen de periode, valuta, schaal en herkomst,
zodat de belegger ze tot de bron kan herleiden. Verplaats bestaande gegevens
zonder nieuwe bronoproep. Neem bij meerdere leveringen de meest recente
bruikbare, eenduidig gekoppelde reeks als geheel over.

Verdienkracht rekent alleen met de bewaarde jaarreeks. Opnieuw berekenen
vereist geen nieuwe normalisatie. Opnieuw tonen vereist geen berekening.
Een herstart wist geen van beide. Na verversen horen de getoonde uitkomst
en de bedragen bij dezelfde levering. Mislukt de verversing, dan blijft
de vorige bruikbare combinatie met haar oorspronkelijke ophaaltijd staan.

## Afbakening

Gebruik alleen de bestaande begrippen en berekeningen van Verdienkracht.
De overgang van bestaande EODHD-jaarcijfers naar XBRL is afzonderlijk werk.
Behoud de werkende bronroutes en hun werkelijke bronvermelding tijdens deze
stap. Europese banken volgen in 03b. Geen nieuwe analyse of historisch archief.

## Acceptatietest eigenaar

1. Open Ahold en Bank of America met eerder bewaarde gegevens. Zijn de marge,
   kostenratio, bedragen, bronnen en ophaaltijden na de overgang gelijk?
2. Kies een andere beursnotering van hetzelfde aandeel. Open Verdienkracht
   zonder toegang tot de jaarverslagen. Is de notering gewijzigd en blijft
   de jaarreeks in de oorspronkelijke verslagvaluta zichtbaar?
3. Gebruik zo nodig twee vooraf geregistreerde aandelen van dezelfde
   onderneming in de proefomgeving. Ververs via het ene aandeel met een
   herkenbaar gewijzigde levering. Zie je via het andere dezelfde nieuwe
   bedragen en uitkomst zonder tweede ophaalactie?
4. Laat een volgende verversing mislukken. Herstart AIMM en open beide
   aandelen zonder bronverbinding. Zijn de laatste bruikbare cijfers en
   ophaaltijd behouden? Blijven de gegevens van een andere onderneming
   ongewijzigd?
