# Tegenboekingen zonder ISIN bij ING

## Resultaat

Bij **CSV importeren** kan ik ook bij ING twee verder onbekende geldmutaties bij
een aandeel als tegenboekingen laten herkennen. Ik bevestig het aandeel zoals bij
de [ING-import](../.archive/mijn-aandelen-ing-csv/spec.md). Als het bewijs compleet
is, verklaart AIMM het paar vanzelf. Ik hoef geen tegenboeking te maken. Ik zie
waarom de bedragen elkaar opheffen en vind alle betrokken bronregels terug via de
details. De gewone importbevestiging bewaart de uitkomst. Herimport met overlap
geeft geen nieuwe boeking of vraag over hetzelfde bewezen paar.

## Bewijs en grenzen

De [regel voor tegenboekingen](../../bugfix/.archive/tegenboekingen-herkennen/report.md)
blijft gelden. Op één bevestigde brokerrekening moeten twee afzonderlijke
geldmutaties elkaar eenduidig en exact opheffen, met gelijke niet-lege omschrijving,
boekdag, valutadag en valuta, zonder stukken, handelsorder of onverklaarde
nevenbedragen. Lege omschrijvingen bewijzen ook bij DEGIRO geen gelijkheid.
Bij een ontbrekend bewijsstuk, tegenstrijdige gegevens of meer dan één mogelijke
partner blijven de betrokken vragen open. Herken eerst overlap.

Bij ING ontbreekt het ISIN in de export. Alleen de voor beide beleggingsregels
bevestigde zelfde aandelenklasse mag dat vervangen. Een naam, eerder voorstel
of nulbedrag per saldo bewijst dat niet. Elke beleggingsregel moet bovendien
afzonderlijk aansluiten op precies één geldregel. Nummer en Transactienummer
verbinden binnen de rekening twee weergaven van één mutatie. De twee mutaties
hebben verschillende nummers. Controleer ook type en naam in de omschrijving,
boek- en valutadag, getekend bedrag, munt en de overige afrekening. Een ontbrekende
geldkant kan later worden aangevuld. Houd de herkomst van de keuze en de bron apart.

Dit betreft uitsluitend onbekende geldmutaties bij een aandeel. Laat de bestaande
verwerking van onder meer handel, uitkeringen, belasting, kosten en ISIN-wissels
intact. Geen bestaande boekingen verwijderen. Normalisatie levert de bronfeiten,
Analyse beslist over het bewijs, Opslag bewaart na bevestiging en Rapportage toont
de uitkomst volgens het [ontwerp](../../../docs/ontwerp/design.md).

## Bronproef

Op `0c3ebf0c` eist [Analyse](../../../backend/aimm/analyse/bronimport.py)
een ISIN uit de bron en kunnen twee lege omschrijvingen gelijk gelden.
De [ING-lezer](../../../backend/aimm/normalisatie/lezers/ing.py) geeft bij een
onbekende beleggingsregel zonder stukken de waarde bij de geldcomponenten mee.
De twee [ING-indelingen](../../../docs/onderzoek/ing-csv-bronproef.md) leveren geen ISIN.

De zes gepseudonimiseerde exports zijn opnieuw vergeleken. Bij koop, verkoop en
uitbetaling sluiten de twee weergaven op nummer, naam, type, datums, waarde,
valuta en inhoudingen aan. Dat blijft zo bij overlap. Geen van de geldregels vormt
een tegengesteld paar met gelijke omschrijving, dagen en munt. Deze bron bewijst
de velden en de koppeling, geen specifieke correctiecode van ING. De positieve
gedragsproef hieronder gebruikt fictieve waarden in de bewezen kolommen. De monitor
toetst de ongewijzigde echte invoer buiten de bouwomgeving.

## Acceptatietest eigenaar

1. Neem in Beleggingen twee regels van hetzelfde aandeel en onbekend type
   ‘Kapitaalsuitkering’, zonder stukken, met verschillende nummers, dezelfde
   datums, +12 en −12 EUR Waarde en verder geen geldcomponenten. Geef in Geld de
   twee bijpassende regels met type en naam in de omschrijving. Zonder aandeelkeuze
   blijft het paar open. Bevestig dezelfde klasse bij beide. Alle vier de regels
   zijn verklaard zonder boeking, ook na bevestiging en herimport in omgekeerde
   volgorde.
2. Laat bij dezelfde gegevens een geldkant eerst weg en bied die later aan.
   Pas met het volledige bewijs sluit het paar. Kies in een nieuwe proef bij
   dezelfde naam twee verschillende klassen. Beide mutaties blijven open.
3. Herhaal de DEGIRO-proef met twee lege omschrijvingen. Alleen met de oorspronkelijke
   omschrijvingen wordt het paar afgehandeld. De afzonderlijke dividenden blijven staan.
