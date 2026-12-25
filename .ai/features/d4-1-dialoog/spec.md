# D4.1 — Meer ruimte voor de dialoog

**Status:** accepted

## Resultaat

**Kan ik een verklaring lezen naast de kaart die ik bespreek en daar meteen op doorvragen?**

Bij Ahold Delhaize zie ik op de groeikaart +15,2% per aandeel en +0,8% voor de groep.
Aan de kaart zelf zie ik dat ze bij mijn volgende vraag hoort. De fundamentele belegger
helpt me het verschil te verklaren. Ik kan diens antwoord naast de grafiek lezen,
de cijfers controleren en verder schrijven zonder het gesprek te vergroten.

## Wat verandert op het scherm

- **Lezen krijgt voorrang.** In de liveproef op 1366 × 768 bleef van 694 pixels
  paneelhoogte ongeveer 179 over voor het gesprek. Bij dezelfde venstergrootte en
  100% zoom krijgt de scrollbare berichtgeschiedenis minstens de helft van de
  binnenhoogte van het paneel. Meet bij een hervat gesprek met twee antwoorden,
  één geselecteerde kaart, gekozen rol, lege editor en ingeklapte details.
  Dit minimum geldt gewoon en vergroot, ook als het verschil tussen schermperiode
  en gespreksperiode zichtbaar is. In de gewone stand blijft de analyse ernaast bruikbaar.
- **Compacte kop en invoer.** Bedrijf, notering en periode blijven herkenbaar.
  Houd gesprekken, vergroten of terugkeren, sluiten en Toon cijfers bereikbaar.
  Breng ophaaldata, koersdetails en uitleg van de rol onder bij hun bediening.
  Een afwijkende periode of nieuwere basis blijft direct zichtbaar. Rol, selectie,
  bewerkbare vraag en Verstuur blijven samen in beeld. Een lange vraag verdringt
  de geschiedenis niet volledig. Houd de waarschuwing over AI bij het antwoord.
- **Kaart en gesprek tonen dezelfde selectie.** Op Verdienkracht en Prijs krijgt
  een geselecteerde kaart de tekst **✓ In gesprek**. Die staat voor de volgende
  beurt van het actieve gesprek. Nogmaals kiezen verwijdert de selectie, net als
  het kruisje bij de kaartnaam in de editor. Beide plekken werken direct bij.
  De kaartnaam brengt me terug naar de kaart. Een andere versie, schermperiode
  of koerskeuze krijgt geen onterechte vink. De overstapregels van D4 blijven gelden.
- **Openingsvraag invoegen** gebruikt de gekozen rol en de geselecteerde kaart
  op de gespreksbasis. Dit geldt voor elke combinatie van rol en kaart.
  Bij meerdere kaarten is de eerste in de getoonde selectie leidend.
  Voorbeeld bij de groeikaart en de fundamentele belegger “Waarom groeide
  de winst per aandeel met 15,2% en de groepswinst met 0,8%?” Bij de tegenstem
  “Wat kan de vergelijking van deze groeipercentages vertekenen?” Bij Prijs kan
  de vraag bijvoorbeeld gaan over de eigen historie van koers / winst.
  Gebruik beschikbare kaartwaarden met hun status. Ontbreken ze, vraag dan
  wat nog te beoordelen is. Zonder kaart blijft de D2-vraag beschikbaar.
  Een gedeelde vraag die de rolfocus en de kaart gebruikt volstaat.
  Vraagteksten blijven bij de [D2-inhoud](../.archive/d2-rollen-en-opdracht/spec.md#blijft-werken).
  Een nieuwe rol vraagt alleen een tekstbestand.
  Maak vóór invoegen duidelijk wanneer eerst een rol nodig is. Voeg alleen op
  verzoek in bij de cursor. Een wissel herschrijft mijn concept nooit.
- **Wat stuur ik mee?** toont eerst een korte samenvatting van rol, vraag,
  kaarten, periode, peildata, dienst en eerdere sessiecontext. Ook zonder kaart
  gaat het beschikbare cijferpakket mee. Toon dat expliciet. De volledige
  opdracht blijft uitklapbaar en gelijk aan de invoer voor die beurt.
- Op telefoon opent het gesprek groot. Ik kan lezen, typen, naar de kaart
  en terug met behoud van mijn concept. Alle acties zijn met toetsenbord bereikbaar,
  met zichtbare focus en begrijpelijke namen. Gebruik de AIMM-huisstijl.

## Grenzen

Behoud [D4](../.archive/d4-geintegreerde-dialoog/spec.md), inclusief Tiptap,
herstel en vastgelegde beurten. Openen, invoegen en voorbeeld bekijken sturen
niets naar Codex. Geen nieuwe financiële berekeningen of bronopvragen.
De [klikproef](../../../docs/ontwerp/dialoog/voorbeeld.html) geeft richting.
Opdrachten, citaten en verwijzingen naar afzonderlijke bedragen volgen in D4.2 en D4.3.

## Bronproef

Gebruik de [Ahold-proef](../../../docs/onderzoek/duiding-d4-proef.md) met AD.AS
uit de gedeelde cache, selectie `loop-65` nr. 2. In 2021–2025 liep de groepswinst
van 2.246 naar 2.264 miljoen EUR en de verwaterde winst per aandeel van 2,17 naar
2,50 EUR. Beide groeipercentages staan al op de kaart. Hergebruik de opgeslagen
uitkomsten en een bestaand gesprek of de D4-testdienst.

## Acceptatietest eigenaar

1. Open op 1366 × 768 de groeikaart voor vijf jaar. Kies Bespreek deze kaart en
   Fundamentele belegger. Controleer de vink en voeg de openingsvraag in.
   Vergelijk beide percentages met de kaart. Wissel naar Tegenstem. De tekst
   blijft staan. Maak zelf de editor leeg en voeg de andere vraag in.
2. Bekijk de samenvatting en de volledige opdracht. Verwijder de kaart vanaf
   de analyse. De selectie verdwijnt, het pakket blijft. Voeg opnieuw toe en
   verwijder vanuit de editor. Selecteer op Prijs de kaart Prijs door de jaren.
   Voeg de openingsvraag in en controleer of ze past bij Tegenstem en die kaart.
3. Hervat het gesprek met twee antwoorden en selecteer alleen de groeikaart.
   Controleer bij lege editor de halve hoogte in beide standen. Lees een
   antwoord naast de grafiek. Kies tien jaar. Het gesprek blijft zichtbaar op
   vijf jaar en de kaart van de andere periode draagt geen vink. Controleer met
   het periodeverschil in beeld opnieuw de halve hoogte in beide standen.
4. Herhaal op 390 × 844 met een concept. Ga via Toon cijfers naar de kaart en
   terug. Controleer tekst en rol. Doorloop de bediening ook met het toetsenbord.
   Geen van deze handelingen mag een nieuwe beurt hebben gestart.
