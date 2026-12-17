# Stap 3a — Eén financiële gegevensbasis per onderneming

**Status:** accepted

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
[architectuur](../../../../CLAUDE.md#architectuur). Normalisatie bepaalt uit de
bronidentificatie welke onderneming rapporteert. Aandelen van dezelfde
onderneming delen haar cijfers zodra de identiteit vaststaat. Een ISIN identificeert het
aandeel. Een gelijke naam of ticker bewijst geen gedeelde onderneming.
Bij twijfel blijven de gegevens gescheiden. De eerste identificatie van een
nieuw aandeel ververst de bestaande jaarreeks van de onderneming niet.
Het verwijderen van één aandeel laat de cijfers van de overige aandelen intact.

Bewaar de onbewerkte levering, de genormaliseerde jaarreeks en de uitkomst
afzonderlijk. Behoud per bedrag de periode, valuta, schaal en verwijzing naar
de bronposten, ook bij een afleiding.

Verdienkracht rekent alleen met de bewaarde jaarreeks. Opnieuw berekenen
vereist geen nieuwe normalisatie. Opnieuw tonen vereist geen berekening.
Een herstart wist geen van beide. Na verversen horen de getoonde uitkomst
en de bedragen bij dezelfde levering. Mislukt de verversing, dan blijft
de vorige bruikbare combinatie met haar oorspronkelijke ophaaltijd staan.

Bij overgang en verversing geldt per onderneming dezelfde keuze. Kies uit
de eenduidig gekoppelde XBRL-reeksen de meest recent opgehaalde reeks waarmee
Verdienkracht voor minstens één boekjaar de maat kan berekenen. Kan dat met
geen enkele reeks, toon dan de meest recente reeks met minstens één bruikbaar
bedrag en leg uit waarom de maat ontbreekt. Neem de gekozen reeks als geheel.
Een verversing die de laatste berekenbare uitkomst zou laten vervallen of
geen bruikbaar bedrag oplevert, geldt als mislukt.

## Overgang

Behoud de bestaande bronbestanden zonder nieuwe bronoproep.
EODHD blijft bruikbaar voor identificatie. Neem jaarcijfers uit EODHD en
daarop gebaseerde uitkomsten niet over in de gedeelde gegevensbasis.

Beperk 03a tot de bestaande begrippen en berekeningen van Verdienkracht.
Nieuwe bronkoppelingen vallen buiten deze stap.

## Acceptatietest eigenaar

1. Open Bank of America met een bewaarde SEC/XBRL-reeks met kostenratio
   en een nieuwere met alleen bedrijfskosten. Blijven na de overgang de
   kostenratio, bedragen, publicatie en ophaaltijd van de eerdere reeks staan?
   Zie je bij een bank met alleen bedrijfskosten het bedrag en de reden
   waarom de kostenratio ontbreekt? Open ook Ahold
   met alleen EODHD-gegevens. Zie je waarom de marge ontbreekt?
2. Kies voor een aandeel met XBRL-cijfers een andere beursnotering. Open Verdienkracht
   zonder toegang tot de jaarverslagen. Is de notering gewijzigd en blijft
   de jaarreeks in de oorspronkelijke verslagvaluta zichtbaar?
3. Gebruik twee aandelen met verschillende ISIN’s waarvan de bewaarde
   bronidentificatie al aantoont dat ze bij dezelfde bank horen. Ververs
   via het ene aandeel met een levering die de kostenratio zichtbaar
   verandert. Zie je via het andere dezelfde nieuwe bedragen en uitkomst
   zonder tweede ophaalactie?
4. Ververs met alleen bedrijfskosten. Herstart AIMM en open beide
   aandelen zonder bronverbinding. Zijn de bedragen, kostenratio en
   ophaaltijd uit stap 3 behouden? Blijven de gegevens van een andere onderneming
   ongewijzigd?
5. Verwijder het aandeel waarmee je in stap 3 succesvol hebt ververst.
   Zie je via het andere aandeel zonder bronverbinding nog dezelfde
   bedragen, kostenratio, bron en ophaaltijd als in stap 3?
