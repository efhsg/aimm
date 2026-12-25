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
| 3 · Shell | Kostprijs open: "geen afzonderlijke kostprijs als XBRL-bedrag". Twaalf passages uit het Nederlandse verslag 2025, waaronder p. 126 over concurrentierisico. |
| 3 · SEC | Apple: geen passage, met de reden dat de levering Item 1 en 1A niet bevat. Cijfers en gesprek blijven bruikbaar. |
| 4 · Zonder brutowinst | Netflix 2025: 23.275.329.000 / 45.183.036.000 = 51,51. LVMH 2020–2024 zonder bedrijfsresultaat: 35,54 tot 32,97. Berekend met de code op de cache; Netflix zit niet in de standaardlijst van de testomgeving en is dus niet op het scherm bekeken. |
| 5 · Roadmap | Tekstblokken alleen voor Duiding in 08; voor 12 blijft de keuze open. |

De backendtests slagen buiten de databasetests, die zonder database worden overgeslagen (355 geslaagd, 16 overgeslagen). De architectuurcontrole geeft geen schendingen.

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
| R1-F2 | De link wijst naar de eerste regel van de passage zelf. Zonder pagina en kop noemt de plaats haar eerste woorden. | TotalEnergies: de passage over 5.500 afspraken opent op haar eigen alinea. |
| R1-F3 | Alleen `published` uit het register telt als publicatiedatum. Een indiening met datum gaat voor. Anders staat er dat de datum onbekend is, op het scherm en in de opdracht. | Shell gebruikt de Nederlandse indiening van 12 maart 2026. TotalEnergies gebruikt de Engelstalige Britse, met onbekende datum. |
| R1-F4 | Volgt op een hele zin een regel met een kleine letter, dan begint een nieuwe tekst met onbekende kop. Een passage bestaat uit hele zinnen. | Ahold p. 42: de geplakte tekst onder *We hear you!* is weg. P. 27 eindigt op een hele zin. De vindplaatsen op p. 27 en p. 68 zijn gelijk gebleven. |

Het scherm en de opdracht zeggen nu ook dat het jaar bij het verslag hoort, en dat een passage een ander jaar of één onderdeel kan beschrijven.
Blijkt periode of reikwijdte niet uit de tekst, dan moet de specialist haar openlaten. Ahold en Shell zijn in de app bekeken. TotalEnergies zit niet
in de lijst van de testomgeving; de onbekende datum is daar dus alleen in de gegevens gecontroleerd. De versie van de vastgelegde jaarcijfers is
verhoogd, zodat oude passages niet blijven staan.

## Wat niet is aangetoond

- **Een echte beurt via de browser.** De testomgeving heeft geen aanmelding bij Codex. De monitor meldt (bericht #130) wel een echte, geïsoleerde
  beurt met de Sectorkenner over Ahold, vóór dit herstel: ruim een miljoen Premium-abonnees als gebruik, 80% als ambitie, p. 68 als concurrentiedruk en
  prijszettingsmacht open. Alle verwijzingen zaten in de selectie. Die beurt is niet herhaald met de aangepaste opdracht.

## Resterende risico's

- De selectie werkt met een algemene woordenlijst, hoogstens zes passages per onderwerp. Er zit soms een zwakke passage bij, zoals p. 237 bij Ahold.
  Het scherm noemt de selectie onvolledig.
- Breken twee kolommen allebei af op een hele zin, dan ziet de lezer de overgang niet. De tekst eromheen en de link maken dat controleerbaar.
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
