# Bouwverslag 12 · Kwaliteitsoordeel

## Resultaat

Op **Verdienkracht** staat bij een reguliere onderneming de kaart **Kwaliteitsoordeel**. Eén knop begint een gesprek met de vraag, de rol
Fundamentele belegger en de acht kaarten die het oordeel dragen: groei, aandelen, marge, klant, rendement, kas, herinvestering en weerbaarheid.
Onderneming, periode, kaarten en passages staan in beeld. Er gaat pas iets naar de specialist na **Verstuur**.

De specialist krijgt een eigen antwoordvorm: conclusie, bewijskracht, van klant naar rendement, kas en schuld, groei en aandelen, andere verklaring,
wat het oordeel verandert, wat ontbreekt. De prijs blijft buiten het oordeel. Een losse bespreking van 08 houdt haar eigen opdracht, zonder eindoordeel.

Geen nieuwe bron, berekening, tekstextractie of opslagvorm. De passages gaan alleen mee via de kaart *Klant en concurrentie*.

## Hoe het werkt

- De ingang gaat als kaart `kwaliteit` mee met de beurt. Daardoor blijft het oordeel bij vervolgvragen, overstappen, opnieuw proberen en heropenen
  herkenbaar zonder databasewijziging. De API geeft Duiding op grond daarvan `oordeel` mee.
- De regel "geen eindoordeel" stond bij de verslagtekst en zou het oordeel tegenspreken. Zij staat nu in *Klantvraag* en geldt alleen zonder oordeel.
- De knop opent een eigen gesprek. Een klaargezet, niet verstuurd oordeel over dezelfde periode komt terug in plaats van een tweede concept.
- Bij meer dan drie kaarten klappen de labels na de eerste verzending in. Op 390 px namen zij anders de leesruimte van het antwoord in.

## Bewijs

Browserproef in de testomgeving op opgeslagen leveringen, met de nagebootste modeldienst (`scripts/proef_dialoog.sh`). Die toetst de bediening
en de opdracht, niet de inhoud van een antwoord.

| Punt | Uitkomst |
|---|---|
| 1 · Ahold, 1500 px | Vijf jaar, zonder Prijs te openen: negen labels, 12 passages en de vraag staan klaar. Vóór **Verstuur** gaat er geen beurt uit. |
| 2 · Controleren, 390 px | Een cijfer (+15,2%) en een passage openen vanuit het antwoord. |
| 2 · Periode | Na 10 jaar op het scherm en herladen blijft de vervolgvraag op vijf jaar. Na **Overstappen** gaat de volgende over tien jaar, met een zichtbare grens in het gesprek. |
| 2 · Los gesprek van 08 | De opdracht bevat geen kwaliteitsoordeel en wel "geen eindoordeel". |
| 3 · Apple, 390 px | Geen passages, met de reden in de opdracht. De acht kaarten gaan mee. |
| 3 · Shell, 390 px | Elf passages, waaronder p. 126. Kostprijs open. Het verlies van 2020 staat bij de keuze voor vijf jaar in de opdracht, met de regel dat eerdere jaren op Weerbaarheid meetellen. |
| 3 · ING | De ingang ontbreekt. |

TypeScript en de architectuurcontrole slagen.

**Echte specialistbeurt.** De testomgeving heeft geen aanmelding bij Codex. De monitor deed de inhoudsproef voor punt 4 zelf tijdens de bouw en
meldde de uitkomst; de bouwer heeft het antwoord niet gezien. Opzet: Ahold via Opslag, vijf jaar zonder Prijs, de huidige `duiding.stel_op` met
`oordeel=True`, acht kaarten, de vraag uit `kaartvraag.md`, de Fundamentele belegger en `duiding.voer_uit`. Volgens de monitor:

- gebruik en alternatief met p. 33, 46 en 76;
- winst per aandeel +15,2% tegenover +0,8% groepswinst, vooral door minder aandelen;
- rendement 10,61%, kas 92,9% van de winst met een omslag na 2022;
- rente 4,3 keer gedekt, de korte schuld onzeker;
- bewijskracht apart; margeherstel versterkt het oordeel en terugval verzwakt het;
- alle 22 links bestaan.

De opdrachtteksten zijn na die melding niet gewijzigd. Wijzigen zij, dan hoort die proef opnieuw.

## Wat niet is aangetoond

- Een echte beurt over Apple of Shell. Daar is alleen gecontroleerd wat de specialist krijgt, niet hoe hij de hiaten weegt.
- Een echte beurt vanuit de browser.
- De twee vindplaatsen uit de bronproef, p. 27 en p. 68, zijn in de melding van de monitor niet genoemd. Zij gaan wel als passage mee.

## Resterende risico's

- Het oordeel is een AI-interpretatie. AIMM controleert of een cijfer en een passage bestaan, niet of de redenering klopt.
- Haalt de belegger *Klant en concurrentie* weg, dan gaat er geen verslagtekst mee en hoort de klantvraag open te blijven.
