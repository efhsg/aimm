# Bouwverslag 08 · Klant en concurrentie

## Resultaat

Verdienkracht heeft direct onder de jaarcijfers de kaart **Klant en concurrentie**. Zij toont de kostprijs per 100 omzet per boekjaar,
met verloop, beide bedragen en Herkomst. Ontbreekt een eenduidige kostprijs, dan is alleen die maat open, met de reden.

Via **Bespreek deze kaart** gaan passages over klanten en concurrentie uit het nieuwste opgeslagen jaarverslag mee. De belegger leest ze vooraf
met pagina, kop, omliggende tekst en link. Een antwoord verwijst per waarneming naar een passage, die ook na heropenen te controleren is.

## Bewijs

Alles komt uit de gedeelde broncache, zonder nieuwe bronopvraag.

| Punt | Uitkomst |
|---|---|
| 1 · Ahold Delhaize | 2021 72,64 · 2022 73,22 · 2023 73,12 · 2024 73,36 · 2025 73,46. Bekeken in de app op 1500 px; Shell en Apple ook op 390 px, zonder horizontale verschuiving. |
| 2 · Vindplaatsen | *Growing loyalty through personalization*, p. 27 (blad 28), met 80% als doel voor 2028 en ruim een miljoen abonnees op Albert Heijn Premium. *Competitive environment › Risk trend*, p. 68 (blad 69). Beide staan volledig in beeld vóór verzending en letterlijk in de modelinvoer. |
| 2 · Beurt | Nagespeeld met de echte Codex-software en een nagebootste modeldienst (`scripts/proef_dialoog.sh`): links naar passages openen de tekst, ook na herladen. Een verzonnen vindplaats wordt als zodanig gemeld. |
| 3 · Shell | Kostprijs open: "geen afzonderlijke kostprijs als XBRL-bedrag". Elf passages uit het Nederlandse verslag 2025, waaronder p. 126 over concurrentierisico. |
| 3 · SEC | Apple: geen passage, met de reden dat de levering Item 1 en 1A niet bevat. Cijfers en gesprek blijven bruikbaar. |
| 4 · Zonder brutowinst | Netflix 2025: 23.275.329.000 / 45.183.036.000 = 51,51. LVMH 2020–2024 zonder bedrijfsresultaat: 35,54 tot 32,97. Berekend met de code op de cache; Netflix zit niet in de standaardlijst van de testomgeving en is dus niet op het scherm bekeken. |
| 5 · Roadmap | Tekstblokken alleen voor Duiding in 08; voor 12 blijft de keuze open. |

De backendtests slagen buiten de databasetests, die zonder database worden overgeslagen (357 geslaagd, 16 overgeslagen). De architectuurcontrole geeft geen schendingen.

## Herstel na review: herkomst die niet was vastgesteld

De onjuiste aanname was: *wat voor de houder van een tekst geldt, geldt voor de passage*. Zij besliste op vier plekken:

| Plek | Houder | Wat daardoor zonder bewijs vaststond |
|---|---|---|
| `lezers/verslagtekst.py` · tekstblokken (R1-F1) | de 10-K | boekjaar en reikwijdte: hele groep |
| idem · anker en kop (R1-F2) | de sectie | de plaats van de passage |
| `normalisatie/verslagtekst.py` · datum (R1-F3) | de opname in het register | de publicatiedatum |
| `lezers/verslagtekst.py` · secties (R1-F4) | dezelfde kop | dat regels één doorlopende tekst vormen |

Wat nu geldt, telkens getoetst op de opgeslagen leveringen:

| Bevinding | Herstel | Uitkomst |
|---|---|---|
| R1-F1 | Een tekstblok telt alleen als zijn eigen context over de hele groep en precies de periode van het voorblad gaat. Andere blokken vallen weg. Tussenkoppen in een blok blijven bij de passage staan. | Kleine regressietest met blokken over een ander jaar, een segment, beide en zonder context: alleen het blok over de groep en het boekjaar blijft. Apple gebruikt 65 van 66 blokken, Alphabet 83 van 85, Walmart 77 van 81, UnitedHealth 71 van 77, Nike 67 van 67. Geen van de vijf geeft een passage; de reden noemt deze aantallen. |
| R1-F2 | De link wijst naar de eerste regel van de passage zelf. Zonder pagina en kop noemt de plaats haar eerste woorden. | De link van een passage van TotalEnergies wijst naar haar eigen alinea. De passage over 5.500 afspraken is na de tweede review vervallen, zie hieronder. |
| R1-F3 | Alleen `published` uit het register telt als publicatiedatum. Een indiening met datum gaat voor. Anders staat er dat de datum onbekend is, op het scherm en in de opdracht. | Shell gebruikt de Nederlandse indiening van 12 maart 2026. TotalEnergies gebruikt de Engelstalige Britse, met onbekende datum. |
| R1-F4 | Volgt op een hele zin een regel met een kleine letter, dan begint een nieuwe tekst met onbekende kop. Een passage bestaat uit hele zinnen. | Ahold p. 42: de geplakte tekst onder *We hear you!* is weg. P. 27 eindigt op een hele zin. De vindplaatsen op p. 27 en p. 68 zijn gelijk gebleven. |

Het scherm en de opdracht zeggen nu ook dat het jaar bij het verslag hoort, en dat een passage een ander jaar of één onderdeel kan beschrijven.
Blijkt periode of reikwijdte niet uit de tekst, dan moet de specialist haar openlaten. Ahold en Shell zijn in de app bekeken. TotalEnergies zit niet
in de lijst van de testomgeving; de onbekende datum is daar dus alleen in de gegevens gecontroleerd. De versie van de vastgelegde jaarcijfers is
verhoogd, zodat oude passages niet blijven staan.

## Herstel na de tweede review: samenhang die niet was vastgesteld

De onjuiste aanname was: *opmaak en leestekens bewijzen dat tekst bij elkaar hoort*. Zij besliste in `lezers/verslagtekst.py` op deze plekken:

| Plek | Wat daardoor zonder bewijs vaststond |
|---|---|
| Lettergrootte als kop (R2-F1) | Een lettergrootte in een onbekende eenheid (`vw`) telde als pixels. De koppen die het verslag zelf markeert (`h1` tot `h6`) telden niet. Zo bleef een oude kop gelden. |
| Vette of grote regel als kop (R2-F1) | Ook een regel die midden in een zin doorloopt in de tekst, werd de vindplaats. |
| Regels samenvoegen vóór het splitsen in zinnen (R2-F2) | Tabelcellen, losse cijfers en bijschriften vormden samen met de volgende alinea een "hele zin". |
| Punt als zinseinde (R2-F2) | "No. 4" werd na "No." gesplitst. |
| Verwijsteken bij een getal (R2-F2) | Het getal ging mee zonder de voetnoot die het uitlegt. |

Wat nu geldt:

| Bevinding | Herstel | Uitkomst op de opgeslagen leveringen |
|---|---|---|
| R2-F1 | Markeert het verslag zijn koppen zelf, dan gelden alleen die. Anders wijst de opmaak ze aan, alleen in vergelijkbare eenheden. Loopt een "kop" door in een regel met een kleine letter, dan is de kop onbekend en wijst de pagina of het begin van de tekst de plaats aan. | TotalEnergies: geen passage staat nog onder *Trading's crude oil…*. De gemarkeerde kop bij p_2137366 is nu *2.6 Marketing & Services segment*. Ahold p. 38 en ASML p. 64 tonen geen halve zin meer als kop. |
| R2-F2 | Een zin over meer regels telt alleen als elke overgang vaststaat: zelfde letter, woorden, en een kleine letter of een volle regel. Zonder vaste bladen loopt geen zin over een blok heen. Een passage en haar omliggende tekst bestaan alleen uit aaneengesloten hele zinnen. Een zin met een getal en een verwijsteken valt af, net als een voetnoot. | Ahold p. 43 begint bij "This acceleration was driven by our omnichannel strategy", zonder 13,3%. TotalEnergies: de cijfertegels bij p_2137366 (oude passage 7) zijn geen passage meer. Ahold p. 27 (loyaliteit) en p. 68 (concurrentiedruk) zijn gelijk gebleven. |

Eén regressietest dekt cijfertegels, een kop in een onvergelijkbare eenheid en een getal met verwijsteken. De selectie van Ahold is in de app bekeken.
De regels gelden voor elk verslag; ook Heineken, ASML, LVMH, Sligro, Air Liquide, Iberdrola en Airbus zijn vergeleken met de vorige versie.

De prijs is een kleinere selectie. Bij TotalEnergies vallen twee bruikbare passages weg: 5.500 afspraken met 90% tevredenheid (een lijst zonder hele zinnen)
en de prijs voor klantenservice (een getal met voetnoot). Er staan nu ook enkele zwakke passages tussen, zoals die over sancties en sociale dialoog.

## Herstel na de derde review: grenzen in de opmaak die verdwenen

De onjuiste aanname was: *wat in het bestand naast elkaar staat, is één doorlopende tekst*. De grens tussen twee elementen verdween bij het
lezen, waarna geen latere controle haar nog kon zien. Zij besliste in `lezers/verslagtekst.py` op deze plekken:

| Plek | Wat daardoor zonder bewijs vaststond |
|---|---|
| Stukken binnen een regel samenvoegen (R3-F1) | "950" met een verhoogde 1 werd het getal 9501; bij een andere letter "950 1". |
| Losse regels op een vast blad samenvoegen | Een cijfer in een eigen vak liep door in de zin. |
| Losse cijferregels weglaten als paginanummer | Een verwijsteken of een echt getal verdween spoorloos uit een zin. |
| Verwijstekens herkennen in de samengevoegde tekst | Alleen haakjes en een sterretje telden, geen verhoogd teken. |

Wat nu geldt (R3-F1): de lezer bewaart de grens als niet vaststaat dat de tekst eroverheen doorloopt, en een zin met zo'n grens komt in geen
passage of omliggende tekst. Dat geldt bij een cijfer dat zonder spatie vastzit aan de tekst van een ander element, en bij een los teken dat op een
getal volgt of kleiner of verschoven naast zijn buur staat. Alleen het bekende nummer van het blad valt nog weg als paginanummer. De regel kijkt
naar het verschil met de tekst ernaast, niet naar namen van opmaak. SEC-tekstblokken gaan door dezelfde lezer.

| Invoer, "van 800 naar …" | Vóór | Nu |
|---|---|---|
| 950 met `sup`, met een verschoven klasse of met een onbekende klasse | "9501" | geen passage |
| 950¹ als teken | "950¹" zonder toelichting | geen passage |
| 950 met de 1 in een eigen vak op een vast blad | "950", teken verdwenen | geen passage |
| 950 in een gewoon element | "950" | "950" |

Een regressietest dekt deze gevallen. Op de opgeslagen leveringen zijn Ahold p. 27 en p. 68 gelijk gebleven. Bij acht vergeleken verslagen
verschuift een deel van de andere passages. Ahold p. 43 is korter, Shell p. 3 en p. 5 ook. Er vallen ook zinnen weg waarin de omzetter een getal
zelf over elementen verdeelde, zoals "20|25". CO₂ blijft leesbaar.

## Wat niet is aangetoond

- **Een echte beurt via de browser.** De testomgeving heeft geen aanmelding bij Codex. De monitor meldt (bericht #130) wel een echte, geïsoleerde
  beurt met de Sectorkenner over Ahold, vóór dit herstel: ruim een miljoen Premium-abonnees als gebruik, 80% als ambitie, p. 68 als concurrentiedruk en
  prijszettingsmacht open. Alle verwijzingen zaten in de selectie. Die beurt is niet herhaald met de aangepaste opdracht.

## Resterende risico's

- De selectie werkt met een algemene woordenlijst, hoogstens zes passages per onderwerp. Er zit soms een zwakke passage bij, zoals p. 237 bij Ahold.
  Het scherm noemt de selectie onvolledig.
- Breken twee kolommen allebei af op een hele zin, dan ziet de lezer de overgang niet. De tekst eromheen en de link maken dat controleerbaar.
- Staat een voetnootcijfer in de bron als gewone tekst, zonder eigen element of teken, dan is het niet van een getal te onderscheiden. Dat geldt
  ook voor een los cijfer met spaties achter een woord, als de opmaak die het verschuift onbekend is.
- Een vette tabelkop kan nog als kop bij een passage staan, zoals bij Ahold p. 237.
- Een tekstblok over de hele groep en het boekjaar kan in zijn tekst een ander jaar noemen. AIMM leidt dat niet af, maar zegt het erbij.
- De onderzochte SEC-leveringen geven geen passages. Daar steunt het gesprek op de cijfers.
- Het lezen van het verslag maakt het verwerken van een Europese levering merkbaar langer.

## Keuzes

- Zonder brutowinst telt alleen een begrip dat volgens de taxonomie de volledige kostprijs omvat en dat het verslag van de omzet aftrekt.
  UnitedHealth en Ford blijven daarom open, met de gemelde post erbij.
- Passages gaan alleen mee als deze kaart bij de vraag hoort. Ze staan niet in de analyse-uitkomst of het kopieerbare cijferpakket.
- Elke regel verslagtekst krijgt een citaatteken en de opdracht noemt haar bronmateriaal, geen aanwijzing.
- De vraag `/klant` is toegevoegd aan de opdrachten in de editor.
- Meegenomen herstel: in nieuwe Chromium viel de pagina om bij het sluiten van *Gebruikte cijfers*. De oorzaak stond al in `bewijs.tsx`.
