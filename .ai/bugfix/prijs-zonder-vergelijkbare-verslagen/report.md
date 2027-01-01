# Prijs valt uit bij een ISIN-wissel zonder vergelijkbare winst

## Symptoom

Open punt uit AIMM #359. Op 6eb4e3b8 in de eigen testomgeving met
`sh scripts/klaarzetten.sh SAMPO.HE` (loop-65 nr. 12, Sampo Oyj A).
De stappen van Mijn aandelen via _werk_prijskern_bij voor achtereenvolgens
de koers, de overige bronnen buiten FIRDS en ten slotte alleen FIRDS
geven eerst de slotkoers van 30 december 2026 (10,57 EUR) en bewaren
ook dividend en splitsingen. Bij FIRDS mislukt de aanvulling. De
achtergrondtaak logt een TypeError. Ook rechtstreeks openen via
_werk_prijs_bij reproduceert die fout. De aanvulling wordt niet bewaard.

## Oorzaak

FIRDS toont op 2 oktober 2023 de overgang van FI0009003305 naar
FI4000552500. Normalisatie begrenst de reeks op die dag. In wissel._weeg
staat geen_verslag zowel voor een ontbrekend bruikbaar verslag vóór de
wissel als voor het ontbreken van een bruikbaar vergelijkingspaar.
De wissel bevat dan geen voor, na of winst. Analyse behandelt in
koersverantwoording._wisselreden de resterende redenen als een bewezen
vergelijkbare winst zonder bevestiging van één-op-één-omruil.
Bij deze invoer leest gelijk() het boekjaar uit None. Daardoor breekt
de hele berekening af bij het opstellen van de uitleg in koerskaart.
De bestaande proeven in test_prijs.py voor geen_verslag controleren
de keuze van Normalisatie, maar lieten deze uitval in Analyse door.

## Gewenst gedrag

Analyse verklaart de grens bij een ISIN-wissel met het bewijs dat
Normalisatie levert. Zonder bruikbare vergelijking van de winst per
aandeel blijft duidelijk waarom de oudere koersen niet meetellen.
De uitleg veronderstelt geen gelijke winst of omruilverhouding.
De koersaanvulling en Prijs blijven bruikbaar, ook als het bewijs
onvolledig is. De bestaande selectie van vergelijkbare koersen en
de onderbouwde uitleg bij een bewezen overgang blijven intact.

## Acceptatie

Herhaal in de testomgeving de genoemde route voor Sampo met de
FIRDS-gegevens. Controleer dat de aanvulling bewaard blijft en Prijs
ook bij heropenen de laatst geleverde koers toont. Bij de volledige
historie begint de lijn op 2 oktober 2023 met de reden voor de grens.
Controleer ook de andere kant van de keuze bij Shell Amsterdam uit
de broncache. De bewezen overgang op 31 januari 2022 laat de lijn
met de bestaande onderbouwing doorlopen over die datum.
