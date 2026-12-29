# Uitkering en kas, Vereiste groei en Prijs door de jaren op het cijfercontract

**Status:** accepted · [roadmap](../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
derde stap op het contract uit [Eén vorm voor een getoond cijfer](../.archive/een-vorm-voor-een-cijfer/spec.md),
na [Koers en jaarwinst](../.archive/koers-en-jaarwinst-op-het-cijfercontract/spec.md) ·
schermen volgens [design.md](../../../docs/ontwerp/design.md)

## Resultaat

**Zegt elke plek hetzelfde over wat het bedrijf uitkeert, welke groei de koers vraagt en hoe duur het aandeel eerder
was, en blijft zichtbaar wat de bron onzeker laat?**

De kaarten **Uitkering en kas**, **Vereiste groei** en **Prijs door de jaren** op Prijs stellen hun cijfers nu zelf
samen uit losse velden van de uitkomst. Zij schrijven namen, voegen redenen samen, vertalen een toets naar woorden
en kiezen welke bedragen meetellen in kas min uitkering. De cijferlijst van het gesprek leest de kaarten uit.

Straks levert Analyse elk cijfer van deze kaarten in de vorm uit [cijfer.py](../../../backend/aimm/analyse/cijfer.py),
zoals bij Herinvestering en Koers en jaarwinst. Kaart, grafiek, cijferpakket, gesprek en openingsvraag lezen dat ene
cijfer. Ook de uitkering, de kas en het uitgekeerde deel over de periode en een open regel bij Vereiste groei
vallen onder deze afspraak en de proef in twee richtingen. De telling in de bronproef omvat ze niet.

De kaarten, alle bedragen en statussen blijven gelijk. In de tekst die ik kopieer en die de specialist krijgt, en in
de cijferlijst van het gesprek lees ik ook de redenen, voorbehouden en toetsen van de kaart die daar nu ontbreken.
De cijferlijst toont voortaan ook de periodecijfers van Uitkering en kas en elke open regel van Vereiste groei
met hun toelichtingen. De reden van een open cijfer staat vooraan, vóór de cijfers waaruit het volgt.

Dit berust op de [bronproef](bronproef.md), met de toets aan de vier criteria voor een betrouwbare prijsanalyse.
De proef vond 555 cijfers in 13 soorten bij de elf ondernemingen met deze kaarten.

## Wat ik zie

- **De drie kaarten blijven gelijk**: bedragen, grenswoorden, `≈`, statussen, de som over de periode, de tabel met
  eisen, de band met laagste, middelste en hoogste, de leeszinnen en de redenen. Ook op 375 pixels breed.
- **De cijferlijst behoudt alle bestaande cijfers per aandeel.** Alleen de periodecijfers en open groeiregels
  van de kaart komen erbij, elk eenmaal.
- **Een cijfer dat ook op Prijsmaatstaven staat, zegt daar hetzelfde** als nu: waarde, grens, status en merk.
- **De openingsvraag behoudt de selectie van de startversie.** De genoemde waarden, grenzen en statussen
  komen overeen met de kaart.
- **Zonder kleur leesbaar.** Periode, eenheid, grens, status en reden staan in woorden.

## Afspraken

- **Analyse is eigenaar van elk cijfer op deze kaarten.** De kaart kiest indeling, volgorde, grafiekvorm en
  afronding. Zij schrijft geen naam, formule, status, reden, toets of voorbehoud. Zij volgt Analyse voor de jaren
  in de periodesom en voor de bedragen die per jaar meetellen in kas min uitkering.
- **De vorm van lus #310 geldt.** Een regel met meer bedragen noemt ze apart, elk met zijn eigen kenmerk; laagste,
  middelste en hoogste zijn drie cijfers. Twee cijfers met dezelfde naam en periode verschillen in `basis`. Past de
  vorm niet, zoals bij de rendementseis of de toets tegen de rente, dan breidt de bouwer de vorm uit en meldt hij
  het. De kaart vult niets aan.
- **Eén cijfer, één eigenaar, ook op twee kaarten.** Betaald dividend, inkoop, uitgekeerd, kas na leases en rente en
  het uitgekeerde deel van de kas staan ook op Prijsmaatstaven. Analyse levert ze eenmaal. Prijsmaatstaven mag ze in
  deze stap blijven tonen zoals nu; haar eigen cijfers volgen in de volgende stap.
- **De kas is die van Verdienkracht**, met haar voorbehouden. Deze kaarten formuleren die niet opnieuw.
- **De bron staat bij het cijfer.** De schermcode van deze kaarten noemt geen bron bij naam. Ik lees dezelfde namen
  als nu, uit de herkomst die Analyse meegeeft: de koersbron, de rentebron en het jaarverslag.
- **Wat de bron onzeker laat, blijft zichtbaar en hoort bij het cijfer**: een bovengrens voor dividend, een kas die
  alleen een grens is, een jaar dat buiten de som blijft, een verlies waardoor koers / winst niet zinvol is, twee
  versies van een verslag met een ander bedrag, en een aantal aandelen zonder peildatum. Niets wordt overschreven of
  weggelaten.
- **Redenen en voorbehouden overnemen (akkoord Erwin, 29 december 2026).** Een reden, voorbehoud of toets die de
  kaart toont, lees ik ook in de pakkettekst en de cijferlijst bij het cijfer waar hij over gaat. Het bouwverslag noemt
  elke toevoeging met aandeel, periode en tekst.
- **Het schattingsmerk van Analyse geldt overal (akkoord Erwin, 29 december 2026).** Waar de uitkomst een cijfer als
  geschat merkt, toont elke lezer `≈`, of in Bekijk bedragen het woord "geschat" zoals nu.
- **Een getal of status wijzigt niet.** Legt de proef een verschil tussen twee plekken bloot, dan wijzigt de bouwer
  niets, meldt hij het met aandeel, periode en bedrag, en beslist Erwin. Bij verlies toont de kaart nu "niet zinvol"
  en de cijferlijst "open"; dat blijft in deze stap zo.
- **Opgeslagen gegevens kunnen ouder zijn dan de lezer.** Is een bronbestand bij de versieovergang onleesbaar, dan
  rekent Prijs met de opgeslagen jaarcijfers en breekt hij niet af op een veld dat daar nog ontbreekt.
- **Bewijs met de proef in twee richtingen**, over kaart, cijferpakket, cijferlijst en openingsvraag:
  - *weg*: haal naam, formule, status, reden, toets, voorbehoud en bron uit de uitkomst; dan toont geen lezer ze nog,
    op vaste uitleg na;
  - *erbij*: geef dezelfde kenmerken elk een herkenbare tekst in de uitkomst. Controleer die tekst waar de
    startversie het kenmerk toont en waar deze stap het toevoegt. Zo lees ik de gewijzigde toets letterlijk op
    de kaart, in de pakkettekst, in de cijferlijst en waar de openingsvraag de toets al noemt. Ook de uitleg
    bij een geschatte of begrensde kas volgt de gewijzigde tekst van Analyse.
- Er komt geen regel per onderneming of per bron, en geen nieuwe test tenzij een ernstig risico anders onopgemerkt
  blijft. De bouwer beslist welke bewerking nodig is.

## Bronproef

De volledige [bronproef](bronproef.md) van 29 december 2026 leest de twaalf aandelen in de app.
Correctie bij `inSom` in die proef. Analyse bepaalt in `_periode` al welke jaren meetellen, apart staan of
uitgesloten zijn. De kaart kiest met `inSom` tussen de som en losse delen. Met `uitgekeerd` kiest zij daarmee
ook welke bedragen de controle op kas min uitkering gebruikt. Die keuze maakt Analyse al in `_verschil`.

| Vraag | Uitkomst |
|---|---|
| Hoeveel cijfers telde de proef? | 555: Uitkering en kas 330 in 6 soorten, Vereiste groei 93 in 5, Prijs door de jaren 132 in 2. Bank of America heeft deze kaarten niet. |
| Welke gevallen hadden de eerste twee kaarten niet? | twee cijfers met dezelfde naam en periode, drie waarden in één regel, een cijfer bij een rendementseis, een toets naast de waarde, een cijfer op twee kaarten, een som met uitgesloten jaren |
| Hoe volledig zijn de velden? | dividend 48 van 55 (15 een bovengrens), kas 49 van 55 (14 een grens), uitgekeerd deel van de kas 35 van 55, koers / winst aan een jaareinde 103 van 110 |
| Zegt de startversie op twee kaarten iets anders over hetzelfde cijfer? | Nee: 54 keer hetzelfde begrip en dezelfde periode op Uitkering en kas en Prijsmaatstaven, met gelijke waarde, status en merk. |
| Waar staat de reden van een open cijfer nu? | In de cijferlijst als laatste regel. Bij Micron over 2025 na twintig regels over de onderliggende cijfers. |

## Acceptatietest eigenaar

Vergelijk de startversie (`main` bij de start van de bouw) en de nieuwe versie per proef op dezelfde leveringen uit de
gedeelde broncache en dezelfde vastgelegde koersen, wisselkoersen en rente per notering.

1. Open **Prijs** van Ahold Delhaize (`AD.AS`), kaart Uitkering en kas. Over 2025 staat er: betaald dividend
   1.070 miljoen EUR, betaalde inkoop 1.008, uitgekeerd 2.078, kas na leases en rente 2.378 en uitgekeerd deel van de
   kas 87,38%. Over 2021 is kas min uitkering −416 miljoen EUR en het uitgekeerde deel 129,01%. De som over de periode
   en haar leeszin zijn gelijk aan de startversie.
2. Een grens en een open cijfer: bij Micron (`MU.US`) over 2025 is de kas "hoogstens 1.668 miljoen USD" en het
   uitgekeerde deel van de kas open, met de reden dat van de kas alleen een bovengrens vaststaat. Die reden staat op
   de kaart, in de pakkettekst en vooraan bij het cijfer in de cijferlijst.
3. Een post die het verslag niet meldt: bij Netflix (`NFLX.US`) is het betaalde dividend in alle vijf jaren open met
   de reden van de startversie. Bij Sligro (`SLIGR.AS`) blijft het jaar zonder verwerkt jaarverslag open, met
   dezelfde zin.
4. Kaart Vereiste groei van Ahold Delhaize: bij een eis van 8% op de kas over 2025 staat 0,4% en op de gemiddelde kas
   over 2021–2025 1,6%; bij 10% op de gemiddelde kas 3,5% met "overschrijding onzeker". De eigen groei is 0,2% per
   jaar voor de groepswinst en 3,6% voor de winst per aandeel. Het deel van de koers zonder groei is ≈ 86% en draagt
   `≈` op de kaart, in de pakkettekst en in de cijferlijst.
5. Kaart Prijs door de jaren van Ahold Delhaize: eind 2025 is koers / winst 13,8 op de winst over 2025 en 18,3 op die
   over 2024, met slotkoers 34,57 EUR van 24 december 2025. Laagste, middelste en hoogste zijn 10,57, 13,83 en 16,60
   op de winst van het jaar zelf en 10,24, 16,18 en 23,18 op die van het jaar ervoor. In de cijferlijst zijn dat twee
   regels die ik aan hun grondslag uit elkaar houd.
6. Verlies: bij Shell (`SHELL.AS`) blijft het jaareinde met verlies per aandeel zonder koers / winst, met dezelfde
   reden en dezelfde weergave als op de startversie. Bij TotalEnergies (`TTE.PA`) blijft het jaar met twee versies
   van het jaarverslag open met dezelfde reden.
7. Een bank: **Prijs** van Bank of America (`BAC.US`) toont deze drie kaarten niet en is verder gelijk aan de
   startversie.
8. Kopieer het cijferpakket van **Prijs** van Ahold Delhaize, Micron en Sligro over 5 en 10 jaar. Vergelijk met de
   startversie de volledige tekst voor kopiëren en voor de specialist en daarnaast de cijferlijst per cijfer, met
   getal, grens, status, merk en toelichting. Controleer in de cijferlijst ook de toevoegingen tegen de kaart
   van de startversie. Elk periodecijfer dat de kaart toont (uitkering, kas, uitgekeerd deel) staat er eenmaal
   met de bijbehorende toelichting. Bij de som lees ik waarom jaren buiten de som blijven. Elke open
   groeiregel staat er eenmaal met de reden vooraan. Kies zo nodig uit de elf ondernemingen een aandeel
   met een open regel bij Vereiste groei.
   Verder verschillen pakkettekst en cijferlijst van de startversie alleen in redenen, voorbehouden en toetsen
   die de kaart al toont. Op Prijsmaatstaven wijzigt geen getal, grens, status of merk.
9. Open een gesprek bij Ahold Delhaize met elk van de drie kaarten. Vergelijk de selectie in elke openingsvraag
   met de startversie en de genoemde waarden, grenzen en statussen met de kaart.
10. Op 375 pixels breed zien de drie kaarten van Ahold Delhaize en Sligro eruit als op de startversie.
11. De proef in twee richtingen slaagt bij Ahold Delhaize, Micron, Sligro en Shell op alle drie de kaarten. Wijzig
    bij een jaar met een kasgrens in de proefuitkomst alleen de keuze van de meetellende uitkeringsbedragen.
    Controleer dat de kaart en de controle op kas min uitkering die keuze volgen bij gelijkblijvende grenzen.
    Het bouwverslag noemt per richting het aantal getoetste cijfers.
12. Het bouwverslag toont de ingevulde vorm voor: het uitgekeerde deel van de kas bij een bovengrens, een vereiste
    groei bij een eis met haar toets, en laagste, middelste en hoogste op beide grondslagen.

## Buiten deze stap

- **Prijsmaatstaven**, met het aantal aandelen, de beurswaarde, de winst over twaalf maanden en de kaart voor een
  bank. Dat is de volgende stap. Daar hoort ook de vertakking op de bronnaam bij het aantal aandelen. De laatste
  koers / winst en die over twaalf maanden in de grafiek van Prijs door de jaren horen ook daar: zij blijven in deze
  stap zoals nu en vallen buiten de proef in twee richtingen.
- **De tien overige kaarten op Verdienkracht.** Elk in een eigen stap of groep, met dezelfde meting en proef.
- **Bewaking door de architectuurcontrole.** In een eigen stap buiten een bouwlus.
- **Het verschil tussen "niet zinvol", het streepje en "open" bij verlies.** Dat wijzigt een status en vraagt een
  apart besluit van Erwin.
- **Een eigen rendementseis en een langere historie.** Zie de bronproef, "Wat bewust niet wordt vastgelegd".
- **Waardering en Beslissing.** Die kaarten vult de belegger zelf in.
