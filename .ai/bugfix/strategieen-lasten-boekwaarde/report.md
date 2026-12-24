# Scheid de bronkeuzes voor afschrijvingen en boekwaarde

## Symptoom

Bij vergelijkbare afschrijvingen en boekwaarde voor gewone aandeelhouders staan de keuzes voor ESEF en SEC tussen de gedeelde berekeningen. Wie een presentatiewijze wijzigt, moet ook de regels van de andere doorgronden. Een verkeerd bedrag is hiermee niet aangetoond. Het risico is dat een bronwijziging ongemerkt doorwerkt in Verdienkracht of Prijs bij een andere grondslag.

## Oorzaak

In `normalisatie/ondernemingen/afschrijvingen.py` staan zowel de keuze van de route als de specifieke bewijslast voor beide routes. In `normalisatie/boekwaarde.py` staan selectie en uitleg van bronfeiten naast het gedeelde aansluiten van de rekenstaat. Voor de kasopgave zijn zulke verschillen al geïsoleerd.

## Gewenst gedrag

Geef per onderwerp de afwijkende beslissingen over bronbewijs en presentatie een eigen, vervangbare strategie achter een kleine gemeenschappelijke interface. Laat de bestaande publieke aanroepen intact. Gebruik het voorbeeld van de kasopgave waar dat past. Eenvoudige functies volstaan. Laat gedeelde economische beslissingen en berekeningen op één plek. Vermijd extra lagen, een algemeen raamwerk en kunstmatige symmetrie tussen ongelijke bronnen.

Behoud de keuze op grond van de verslaggeving, de voorrang van passende standaardbedragen in XBRL en de bestaande begrenzing van toegestane toelichtingen. Geen nieuwe financiële regels, bronnen, tabelvormen of uitzonderingen per onderneming. Geen wijziging van opgeslagen gegevens of extra herberekening voor deze herschikking.

## Acceptatie

- Laat aan beide onderwerpen zien waar een afwijkende presentatiewijze kan veranderen zonder de andere strategie of de gedeelde berekening aan te passen. Controleer de bestaande architectuurgrenzen.
- Vergelijk op dezelfde opgeslagen selectie en het register voor en na. Normalisatie, Verdienkracht en Prijs behouden bedragen, grenzen, redenen en herkomst, ook bij ontbrekend of tegenstrijdig bewijs. Betrek beide grondslagen en de verschillende financiële modellen. Gebruik de bestaande proeven voor de relevante risico’s, inclusief de aansluiting op bronprecisie. Geen tests op bestandsindeling.
