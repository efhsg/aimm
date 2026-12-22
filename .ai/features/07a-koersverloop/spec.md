# Stap 07a — Koersverloop

**Status:** concept

## Resultaat

**Hoe verliep de koers van mijn notering en hoeveel keer de jaarwinst betaalde ik op de laatste dag waarvoor ik dat kan uitrekenen?**

Op **Prijs** zie ik eerst de koersgrafiek met de laatste slotkoers, datum en
valuta, ook als koers / winst of beurswaarde ontbreekt. Daaronder staan de
tegels van [stap 07](../.archive/07-huidige-prijs/spec.md). Bij Shell Amsterdam
kan ik op 22 december 2026 drie verschillende conclusies controleren.

- De koers eindigde op **45,68 EUR op 22 december**.
- **Laatst berekenbaar op 21 december · 15,9 keer de winst van 2025**.
  Voor 22 december ontbreekt nog de wisselkoers.
- Het jaarverslag bevestigt één klasse gewone aandelen. Bij het geleverde
  aantal is de beurswaarde op 22 december **255.983 miljoen EUR**.
  De peildatum van het aantal is onbekend. Latere wijzigingen kunnen ontbreken.

De drie uitkomsten hebben elk hun eigen datum, bron en eventuele beperking.
Een oudere verhouding vervangt nergens de nieuwste koers. Deze stap geeft
geen oordeel over de hoogte van de prijs.

## Koersgrafiek

Volg de [huisstijl](../../../docs/ontwerp/design.md#4-grafieken). Toon de lijn
direct, ook op een telefoon. Ik kies **Alles, 10, 5, 3 of 1 jaar**. Begin met
één jaar tot en met de laatste slotkoers. Alles begint bij de eerste beschikbare
koers van de gekozen notering. Vermeld het werkelijke begin en einde, beide
koersen en de procentuele verandering zonder dividend. Een punt toont op
aanwijzen of aanraken zijn datum en koers. De periodekeuze verandert de tegels
en de periode op Verdienkracht niet.

Gebruik de dagelijkse EODHD-slotkoersen van de gekozen notering, ook vóór de
laatste 30 dagen. Houd eenheid en valuta gelijk binnen de lijn. Gebruik in
Londen dezelfde omzetting van pence naar ponden als in 07. Rond pas bij weergave.
De eerste handelsdag binnen de periode geeft de beginwaarde. Reken met
(eindwaarde / beginwaarde − 1) × 100%. Bij één punt blijft de verandering open.
Meld een kortere beschikbare reeks of een mislukte verversing. Behoud de
bruikbare koersen, ook zonder jaarcijfers. Bij banken en verzekeraars verandert
de begrenzing van de berekeningen van 07 niet.

Gebruik de slotkoers zonder dividendcorrectie. Maak oudere koersen vergelijkbaar
met de laatste koers door alleen nog niet verwerkte splitsingen toe te passen.
Bij tien nieuwe aandelen voor één oud aandeel wordt de oude koers gedeeld door
tien. De koers op de splitsingsdag staat al op de nieuwe basis. Controleer de
geleverde basis aan weerszijden van een echte splitsing. Bij onzekerheid over
splitsingen of continuïteit van de notering toon ik alleen het vergelijkbare
deel met de reden. Verbind geen verschillende effecten op grond van een ticker.
Onder **Bekijk bedragen** kan ik begin, einde en splitsingsfactoren narekenen.

## Laatst berekenbare koers / winst

Als uitsluitend de dagwisselkoers ontbreekt, gebruik dan de meest recente
eerdere handelsdag met een slotkoers én wisselkoers van diezelfde dag waarvoor
dezelfde jaarwinst bruikbaar was. Zoek onafhankelijk van de grafiekperiode.
De publicatie moet toen al beschikbaar zijn geweest. Gebruik bij onzekerheid
alleen een datum waarop dat aantoonbaar zo was. Alle controles van 07 op
effect, eenheid, winst en splitsingen blijven gelden. Een verlies, certificaat
of onzekere aandelenbasis mag zo niet alsnog een verhouding krijgen.

Toon direct de rekendatum, het winstjaar en waarom de nieuwste dag ontbreekt.
Toon onder **Bekijk bedragen** beide gebruikte koersen, hun gemeenschappelijke
datum en de ongeronde winst per aandeel uit de publicatie. Toon de verhouding
overal met één decimaal. Zonder geldig paar blijft ze open met reden. Zodra de
dagwisselkoers bij opnieuw openen beschikbaar is, vervalt de terugval. Gebruik
een eerdere wisselkoers nooit bij de nieuwste koers of beurswaarde.

## Bewijs voor de beurswaarde

Beoordeel ook expliciete verklaringen over de verhandelde aandelen in het
volledige, opgeslagen ESEF-jaarverslag. Een actuele verklaring van de uitgevende
onderneming dat er slechts één klasse uitstaat, gekoppeld aan de gekozen gewone
aandelen, kan ook buiten de kapitaalnoot uitsluitsel geven. Gebruik die tekst
uitsluitend voor de soort. De aantallen en alle overige controles blijven die
van 07. Behoud ook de bewezen gevallen uit ESEF en SEC.

Toon bij **Herkomst** de publicatie, vindplaats, relevante verklaring, koppeling aan
de notering, bron van het aantal en controle- of peildatum. Onderscheid meerdere
noteringen van meerdere klassen. Een historische fusie van klassen, 100% gewone
aandelen, één CFI-code of twee overeenkomende aantallen bewijzen op zichzelf
geen enkele klasse. Bij tegenstrijdig, onvolledig of niet automatisch te koppelen
bewijs blijft de beurswaarde open met uitleg. Geen handwerk per onderneming.

## Bronproef

Op 22 december 2026 bevatte de opgeslagen EODHD-levering van SHELL.AS 22
slotkoersen van 23 november tot en met 22 december. De eerste was 42,83 EUR,
de laatste 45,675 EUR. Zonder splitsing in dit tijdvak is de stijging **6,6%**.
Dit is een controlevenster binnen de grafiek, geen volledig jaar.
EURUSD.FOREX eindigde op 21 december. Op die dag geven 44,62 EUR × 1,07044 USD
per EUR / 3,00 USD uit voortgezette activiteiten **15,9**. De dag erna is
alleen de slotkoers nieuwer. Zie ook de [bronproef van 07](../.archive/07-huidige-prijs/spec.md#bronproef).

In de Londense levering van Shell in selectie `loop-65` staat in het Nederlandse
ESEF-pakket over 2025, `reports/shel-2025-12-31-en.xhtml`, onder *Nature of
trading market* de zin “The Company has one single class of ordinary shares”.
Daarna noemt Shell Amsterdam en Londen als markten voor diezelfde aandelen en
New York voor certificaten. Noot 27 alleen geeft dit uitsluitsel niet.
Met de Amsterdamse levering is 45,675 × 5.604.436.725 afgerond **255.983 miljoen
EUR**, gecontroleerd tegen 5.651.300.000 per 30 september 2026. Bij een gedeelde
Londense levering reken ik met het werkelijk gebruikte aantal uit die levering.

## Acceptatietest eigenaar

1. Open Shell Amsterdam op **Prijs**, ook op een telefoon. Ik zie meteen de
   grafiek en de laatste koers. Wissel van één jaar naar Alles. Controleer
   begin- en eindkoers en reken de verandering na. De tegels blijven gelijk.
2. Controleer de datum van koers / winst en beide koersen via **Bekijk bedragen**.
   Bij een ontbrekende dagwisselkoers zie ik de laatste geldige dag met uitleg.
3. Volg de beurswaarde naar de verklaring over één klasse, het aantal en de
   controledatum. Reken met de ongeronde slotkoers en het volledige aantal.

**Proef in de Loop.** Herhaal de bronproef met de vaste invoer, onafhankelijk
van nieuwere leveringen. Voeg voor 22 december als proef 1,07000 USD per EUR
toe. Dan wordt de verhouding **16,3** op 22 december. Laat alle passende
wisselkoersen weg. Alleen koers / winst valt weg. Laat alleen het bewijs voor
één klasse weg. Alleen de beurswaarde valt weg. Controleer dat Shell New York
wel een eigen koerslijn krijgt en beide berekeningen openlaat. Bij een
onderneming met twee klassen blijft de beurswaarde ook bij gelijke aantallen open.

Toon met Netflix rond de splitsing van tien voor één in november 2025 de
geleverde en getoonde koersen en de factor. Controleer dat de grafiek geen
kunstmatige daling van 90% of dubbele correctie bevat. Verander de grafiekperiode
zonder de financiële bronlevering opnieuw op te halen.

De historische waarderingsvergelijking en het kasrendement blijven bij
[07b](../07b-prijs-in-perspectief/spec.md).
