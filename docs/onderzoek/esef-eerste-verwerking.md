# Eerste verwerking van grote ESEF-pakketten

Praktijkproef op 19 december 2026 met versie 5791a0a als uitgangspunt.

## Onderzoek en keuze

[Arelle](https://github.com/Arelle/Arelle/blob/master/arelle/plugin/streamingExtensions.py) verwerkt XML stapsgewijs. AIMM gebruikte al iterparse. De [gerichte parser van lxml](https://lxml.de/parsing.html#the-target-parser-interface) en het [XMLParser-protocol van Python](https://docs.python.org/3/library/xml.etree.elementtree.html#xmlparser-objects) laten zien hoe een lezer gebeurtenissen meteen kan verwerken. AIMM gebruikt dit protocol met de bestaande standaardbibliotheek. De lezer bewaart tekst binnen rijen en gepositioneerde cellen en leest door tot het einde van het document. Een afgebroken rapport levert geen gedeeltelijke bevestiging op.

De belangrijkste winst komt van het gelijktijdig verwerken van onafhankelijke pakketten met [InterpreterPoolExecutor](https://docs.python.org/3/library/concurrent.futures.html#interpreterpoolexecutor). De eerste proef kopieerde hele pakketten en gebruikte op de piek circa 1,4 GiB. De definitieve versie deelt de oorspronkelijke bytes via [alleen-lezen geheugenvensters](https://docs.python.org/3/library/concurrent.interpreters.html#sharing-objects). Iedere lezer heeft een eigen positie in het ZIP-bestand. De pool heeft maximaal vijf werkers en gebruikt hoogstens het door Python gemelde aantal beschikbare processoren.

De kasregels vragen alleen aanvullend bewijs voor onzekere uitgaven. Alleen wanneer dat bewijs iets toevoegt, beoordeelt AIMM de betrokken kasopgaven opnieuw. Kleine pakketten onder 1 MiB, een los pakket en niet-overdraagbare gegevens verwerkt AIMM lokaal. Bij uitval van een werker gebruikt AIMM dezelfde lokale tabelcontrole. De bronkeuze en de sleutel voor hergebruik blijven ongewijzigd.

## Controle

Gebruik dezelfde opgeslagen levering per onderneming voor beide versies. Meet normalisatie vanaf het laden van de levering in het geheugen, met een lege tabelcache. Vergelijk de volledige geserialiseerde jaarcijfers en analyse, inclusief ontbrekende bedragen, toelichtingen en bronnen. Vergelijk daarnaast per ESEF-publicatie de tabelregels met kolommen, perioden, eenheden en gekoppelde feiten in oorspronkelijke volgorde.

Bij Ahold Delhaize (vijf pakketten) kostte de oorspronkelijke normalisatie 13,8 seconden. Drie nieuwe processen deden er 6,10, 6,33 en 6,42 seconden over. Het piekgeheugen van het proces nam toe van circa 519 naar 603 MiB. Een aparte eerste API-aanvraag, inclusief lokaal laden en opslaan, kostte 6,37 seconden. Netwerkverkeer naar de bron valt buiten deze metingen.

De controle omvatte Ahold Delhaize, Shell, Airbus, ASML, Sanofi, Alphabet en Apple. Alle 67 genormaliseerde jaren en 54 analysejaren kwamen overeen. De afzonderlijke tabelproef op 31 ESEF-pakketten gaf dezelfde 177.746 regels. Alleen Ahold had in deze selectie extra tabelbewijs nodig voor de kasuitgaven. De snelheidswinst is dus geen gemiddelde voor alle ondernemingen.
