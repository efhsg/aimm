# Stap 3a — Eén financiële gegevensbasis per onderneming

**Status:** concept

## Resultaat

Als ik een andere beursnotering van hetzelfde aandeel kies, zie ik in
**Verdienkracht** meteen dezelfde jaarcijfers, verslagvaluta, bron en
ophaaltijd. Ook na een herstart kan ik de bedragen en de uitkomst zonder
bronverbinding raadplegen. Alleen **Opnieuw ophalen** ververst de cijfers.
Bij onvolledige dekking zie ik welke cijfers bruikbaar zijn en waarom andere ontbreken.

Dit vervangt de afspraak uit stap 02 om bij een noteringswissel een aparte
reeks op te halen.

## Wat verandert

Maak de jaarreeks onafhankelijk van Verdienkracht volgens de
[architectuur](../../../CLAUDE.md#architectuur). Normalisatie bepaalt uit de
bronidentificatie welke onderneming rapporteert. Aandelen van dezelfde
onderneming delen haar cijfers zodra de identiteit vaststaat. Een ISIN identificeert het
aandeel. Een gelijke naam of ticker bewijst geen gedeelde onderneming.
Bij twijfel blijven de gegevens gescheiden. Het verwijderen van één aandeel
laat de cijfers van de overige aandelen intact.

Bewaar de onbewerkte levering, de genormaliseerde jaarreeks en de uitkomst
afzonderlijk. Behoud per bedrag de periode, valuta, schaal en verwijzing naar
de bronposten, ook bij een afleiding.

Verdienkracht rekent alleen met de bewaarde jaarreeks. Opnieuw berekenen
vereist geen nieuwe normalisatie. Opnieuw tonen vereist geen berekening.
Een herstart wist geen van beide. Na verversen horen de getoonde uitkomst
en de bedragen bij dezelfde levering. Mislukt de verversing, dan blijft
de vorige bruikbare combinatie met haar oorspronkelijke ophaaltijd staan.

## Overgang

Behoud de bestaande bronbestanden zonder nieuwe bronoproep. Neem per onderneming
de meest recente bruikbare, eenduidig gekoppelde XBRL-reeks als geheel over.
EODHD blijft bruikbaar voor identificatie. Neem jaarcijfers uit EODHD en
daarop gebaseerde uitkomsten niet over in de gedeelde gegevensbasis.

Beperk 03a tot de bestaande begrippen en berekeningen van Verdienkracht.
Nieuwe bronkoppelingen vallen buiten deze stap.

## Acceptatietest eigenaar

1. Open Bank of America met bewaarde SEC/XBRL-cijfers. Zijn kostenratio,
   bedragen, publicatie en ophaaltijd na de overgang gelijk? Open ook Ahold
   met alleen EODHD-gegevens. Zie je waarom de marge ontbreekt?
2. Kies voor een aandeel met XBRL-cijfers een andere beursnotering. Open Verdienkracht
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
