# Prijsmaatstaven op het cijfercontract

**Status:** gebouwd op 30 december 2026 · [roadmap](../../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
vierde stap op het contract uit [Eén vorm voor een getoond cijfer](../een-vorm-voor-een-cijfer/spec.md) ·
schermen volgens [design.md](../../../../docs/ontwerp/design.md)

## Resultaat

**Zegt elke plek hetzelfde over koers / winst, beurswaarde en rendement op de koers, en lees ik overal waar het
aantal aandelen vandaan komt en hoe zeker het is?**

De kaart **Prijsmaatstaven** op Prijs stelt haar cijfers nu zelf samen: de tegels, de formules, de uitleg bij `≈` en
de herkomst van het aantal aandelen. Analyse en de kaart kiezen daarbij op de bronnaam van het aantal.

Straks levert Analyse elk cijfer van deze kaart in de vorm uit [cijfer.py](../../../../backend/aimm/analyse/cijfer.py),
ook de cijfers van een bank. Normalisatie levert het aantal aandelen in één vorm, wat de bron ook is. Analyse beslist
op de eigenschappen van dat gegeven. De kaart toont de bronnamen uit de analyse-uitkomst.

De kaart, alle bedragen en statussen blijven gelijk. In de tekst die ik kopieer en die de specialist krijgt, en in
de cijferlijst van het gesprek lees ik ook de uitleg, redenen en herkomst van de kaart die daar nu ontbreken.

Daarmee staat heel Prijs op het contract. Dit berust op de [bronproef](bronproef.md), met de toets aan de vier
criteria voor een betrouwbare prijsanalyse: 36 soorten cijfers bij twaalf aandelen.

## Wat ik zie

- **De kaart Prijsmaatstaven blijft gelijk** voor een onderneming en voor een bank: de tegels, Bekijk bedragen, de
  controlecijfers bij het aantal aandelen, de omrekening naar de koersvaluta en de winst over twaalf maanden. Ook op
  375 pixels breed.
- **De cijferlijst van het gesprek behoudt op dezelfde gegevens dezelfde cijfers en aantallen per aandeel.**
- **Ik lees dezelfde bronnamen als nu**, bij het cijfer waar ze bij horen.
- **De openingsvraag bij de kaart noemt dezelfde selectie van cijfers** als op de startversie.
- **Zonder kleur leesbaar.** Peildatum, eenheid, grens, status, `≈` en reden staan in woorden of tekens.

## Afspraken

- **Analyse is eigenaar van elk cijfer op deze kaart.** De kaart kiest indeling, volgorde en afronding. Zij schrijft
  zelf geen naam, formule, status, reden, uitleg of voorbehoud bij een cijfer. Alleen vaste uitleg die losstaat
  van cijfers, rekenmodel, grondslag en brontekst mag blijven. Formules en uitleg bij `≈` komen altijd uit Analyse.
- **De vorm van de eerdere stappen geldt.** Een tegel met meer waarden noemt ze apart, elk met zijn eigen kenmerk. Past
  de vorm niet, zoals bij een controlecijfer of een tussentijdse periode, dan breidt de bouwer de vorm uit en meldt
  hij het.
- **Het aantal aandelen heeft één vorm, wat de bron ook is.** Normalisatie levert begrip, waarde, peildatum of de
  reden waarom die ontbreekt, eenheid, bron, wijze van vaststelling en de controlecijfers met hun herkomst.
  Geldt het aantal voor een specifiek effect, dan levert Normalisatie ook de bijbehorende ISIN. Volgens `CLAUDE.md`
  volgt een gegeven uit een andere bron het XBRL-voorbeeld en blijft de bron herkenbaar.
- **Analyse beslist op eigenschappen, niet op een naam.** Analyse bepaalt per notering of het aantal bij het effect
  hoort en of een controlecijfer het aantal toetst of alleen informatie geeft. Voor de onafhankelijkheid vergelijkt
  Analyse de herkomst van beide cijfers. Komen ze van dezelfde leverancier, dan is de controle niet onafhankelijk.
  Ook in redenen komt de bronnaam uit de gegevens.
  In `backend/aimm/analyse` en in de schermcode van Prijsmaatstaven staat de naam van de koersleverancier nergens
  in uitvoerbare code of vaste tekst. Voor de herkomst op deze kaart geldt dat ook voor ESMA FIRDS als bron van
  de verhandelde eenheid. De storingsmelding van Prijs en Waardering vallen buiten de kaart.
- **Een controlecijfer is bewijs bij het cijfer**, geen eigen cijfer in de cijferlijst. Het staat in de herkomst.
- **Wat de bron onzeker laat, blijft zichtbaar en hoort bij het cijfer**: een aantal zonder peildatum, een controle
  die niet onafhankelijk is, meer dan één soort aandelen, een wisselkoers van de dag ervoor, een winst over twaalf
  maanden die ontbreekt en een nieuwer jaarverslag dat nog niet telt. Niets wordt overschreven of weggelaten.
- **Uitleg, redenen en herkomst overnemen (akkoord Erwin, 29 december 2026).** Wat de kaart toont, lees ik ook in de
  pakkettekst en de cijferlijst bij het cijfer waar het over gaat. Het bouwverslag noemt elke toevoeging met aandeel
  en tekst.
- **Het schattingsmerk van Analyse geldt overal (akkoord Erwin, 29 december 2026)**, met `≈` of in Bekijk bedragen het
  woord "geschat" zoals nu.
- **Een getal of status wijzigt niet.** Legt de proef een verschil tussen twee plekken bloot, dan wijzigt de bouwer
  niets, meldt hij het met aandeel en bedrag, en beslist Erwin.
- **Opgeslagen gegevens kunnen ouder zijn dan de lezer.** Is een bronbestand bij de versieovergang onleesbaar, dan
  rekent Prijs met de opgeslagen gegevens. Dezelfde controles en uitkomsten blijven gelden, ook als een nieuw
  veld ontbreekt. Een ontbrekend veld geldt nooit als geslaagde controle.
- **De architectuurcontrole volgt.** De bouwer haalt `prijstabel.tsx` uit de lijst `nog_zelf` in
  `scripts/architectuur/regels.toml` en wijzigt in `scripts/architectuur` verder niets. Dat bestand is beschermd: de
  lus vraagt daarvoor een besluit van de eigenaar.
- **Bewijs met de proef in twee richtingen**, over kaart, cijferpakket, cijferlijst en openingsvraag:
  - *weg*: haal naam, formule, status, reden, uitleg, voorbehoud en bron uit de uitkomst; dan toont geen lezer ze
    nog, op vaste uitleg na;
  - *erbij*: geef dezelfde kenmerken een herkenbare tekst; dan staat elk kenmerk overal waar de startversie het
    toont.
  De proef mislukt bij een bouw die alleen de cijferlijst uit de uitkomst vult en de kaart haar zinnen laat houden.
- **Bewijs voor de bron.** Geef in een proefkopie vóór Analyse de bron van het aantal aandelen een onbekende naam,
  ook bij controlecijfers uit diezelfde bron. Waar de kaart op de startversie de bronnaam van het aantal toont,
  tonen kaart, pakkettekst en cijferlijst de nieuwe naam. Elders hoeft er geen naam bij.
  Op de naam na blijven bedragen, statussen, redenen en de rol en herkomst van de controles gelijk.
- Er komt geen regel per onderneming of per bron, en geen nieuwe test tenzij een ernstig risico anders onopgemerkt
  blijft. De bouwer beslist welke bewerking nodig is.

## Bronproef

De volledige [bronproef](bronproef.md) van 30 december 2026 leest de twaalf aandelen in de app.

| Vraag | Uitkomst |
|---|---|
| Welke telling is bruikbaar? | 396 cijfers in 36 soorten op 30 december 2026, waarvan zeven soorten alleen bij een bank. De groepen in de bronproef tellen daartoe op en de 12 open cijfers bij kas en uitkering hebben elk hun reden. De vergelijking per cijfer met de startversie beslist, niet dit aantal. |
| Welke gevallen hadden de eerdere kaarten niet? | een cijfer uit een andere bron dan de publicatie, controlecijfers, een tegel met meer waarden, een tussentijdse periode, een terugval op een eerdere dag, een bank |
| Waar staat de bron bij naam? | Analyse kiest bij het aantal op EODHD, SEC en ESEF, de kaart op EODHD en SEC. De kaart noemt ook ESMA FIRDS bij de verhandelde eenheid. |
| Waar komt het aantal aandelen vandaan? | Zes keer van het voorblad of het jaarverslag, één keer afgeleid, drie keer van de koersleverancier zonder peildatum, twee keer open. |
| Hoe volledig zijn de velden? | koers / winst 12 van 12; beurswaarde 10 van 12; winst over twaalf maanden 6 van 11; kas- en uitkeringsrendement 8 van 11 |

## Acceptatietest eigenaar

Vergelijk de startversie (`main` bij de start van de bouw) en de nieuwe versie per proef op dezelfde leveringen uit de
gedeelde broncache en dezelfde vastgelegde prijsgegevens per notering. Elke versie rekent Prijs zelf opnieuw uit.

1. Open **Prijs** van Ahold Delhaize (`AD.AS`), kaart Prijsmaatstaven. Koers, koers / winst, het aantal aandelen met
   "peildatum onbekend", de beurswaarde met `≈`, koers / gemiddelde winst, het kasrendement met het rendement op de
   gemiddelde kas en het uitkeringsrendement met dividend en inkoop zijn gelijk aan de startversie, met dezelfde
   uitleg bij `≈`.
2. Een aantal uit de publicatie: bij ASML (`ASML.AS`) staat het aantal met peildatum 31 december 2025 en status
   gerapporteerd. Bij TotalEnergies (`TTE.PA`) staat per die datum 2.142.883.014, afgeleid uit 2.206.585.543
   uitgegeven min 63.702.529 ingekochte aandelen, met de bron bij elke post. Bij beide is het kwartaalcijfer
   alleen informatief. Ook bij een verschil boven 5% blijven beurswaarde, kasrendement en uitkeringsrendement
   gelijk aan de startversie, zoals bij [TotalEnergies met 5,1% verschil](../07m-aantal-aandelen-xbrl-eerst/implementation/report.md).
3. Meer dan één soort aandelen: bij Alphabet (`GOOGL.US`) en Nike (`NKE.US`) zijn het aantal en de beurswaarde open
   met dezelfde redenen als op de startversie, en blijven kas- en uitkeringsrendement open.
4. Twaalf maanden: bij Netflix (`NFLX.US`) staan de winst over de eerste negen maanden met haar 10-Q, de winst over
   twaalf maanden en de koers / winst daarop zoals op de startversie. Bij Ahold Delhaize is de winst over twaalf
   maanden open met dezelfde reden.
5. Een andere valuta: bij Shell (`SHELL.AS`) staan de koers op de rekendatum, de wisselkoers met de dag waarop zij
   geldt, de winst per aandeel in EUR en de koppeling aan de SEC zoals op de startversie.
6. Een bank: bij Bank of America (`BAC.US`) staan eigen vermogen, boekwaarde, koers / boekwaarde met en zonder
   goodwill, rendement op boekwaarde en rendement op de koers zoals op de startversie.
7. Kopieer het cijferpakket van **Prijs** van Ahold Delhaize, Alphabet, Shell en Bank of America over 5 en 10 jaar.
   Vergelijk met de startversie de volledige tekst voor kopiëren en voor de specialist en daarnaast de cijferlijst
   per cijfer, met getal, grens, status, merk en toelichting. Elk verschil is uitleg, een reden of herkomst die de
   kaart op de startversie al toont. Op de andere kaarten van Prijs wijzigt geen getal, grens, status of merk.
8. De proef in twee richtingen slaagt bij Ahold Delhaize, TotalEnergies, Alphabet, Netflix, Shell en Bank of America.
   Het bouwverslag noemt per richting het aantal getoetste cijfers en toont welke zinnen na *weg* op de kaart
   bij een onderneming en bij een bank overblijven.
9. De hernoeming slaagt bij Ahold Delhaize (koersleverancier), ASML (ESEF) en Bank of America (SEC-voorblad).
   Zoek binnen de grenzen van de bronafspraak naar EODHD en FIRDS en naar elke keuze op de bronnaam van het
   aantal, ook via SEC of ESEF. Het bouwverslag geeft de zoekpatronen en verklaart de resterende treffers.
   Geen keuze hangt van een specifieke bronnaam af. Bij Ahold Delhaize blijft zichtbaar dat het aantal en het
   kwartaalcijfer van dezelfde leverancier komen en de controle dus niet onafhankelijk is.
10. Open een gesprek bij Ahold Delhaize met de kaart Prijsmaatstaven. De openingsvraag noemt dezelfde selectie van
    cijfers als op de startversie, met dezelfde waarde, grens en status als op de kaart.
11. Op 375 pixels breed ziet de kaart van Ahold Delhaize en van Bank of America eruit als op de startversie.
12. `sh scripts/architectuur.sh` slaagt met `prijstabel.tsx` uit de lijst `nog_zelf`.
13. Het bouwverslag toont de ingevulde vorm voor: het aantal aandelen van de koersleverancier met zijn controlecijfers,
    het kasrendement met beide waarden, een tussentijdse winst met haar publicatie en koers / boekwaarde van de bank.
14. Herhaal proef 1 met opgeslagen jaarcijfers van de startversie en een onleesbaar bronbestand dat opnieuw
    normaliseren van die jaarcijfers verhindert. Wijzig daarna in de proefkopie alleen de ISIN bij het opgeslagen
    aantal naar die van een ander effect. Net als op de startversie blijft de beurswaarde dan open met de reden
    dat het aantal bij een ander effect hoort. Kas- en uitkeringsrendement blijven open, koers / winst blijft gelijk.
    Gebruik vervolgens de ongewijzigde jaarcijfers uit proef 1. Geef vóór Analyse in een kopie van de genormaliseerde
    prijsgegevens de notering en de verhandelde eenheid beide de ISIN van hetzelfde andere effect. Laat de soort
    van de eenheid en alle overige gegevens gelijk. Dezelfde cijfers blijven open met dezelfde reden en koers / winst
    blijft gelijk.

## Buiten deze stap

- **Een totaal uit aantallen per soort** en **een tweede bron voor het aantal aandelen.** Zie de bronproef.
- **Het verschil met Koers en jaarwinst op een dag zonder wisselkoers.** Dat wijzigt een status en vraagt een besluit
  van Erwin.
- **De bronnaam in Opslag.** Dat staat apart op de roadmap.
- **De kaarten op Verdienkracht.** Elk in een eigen groep; Winst en kas en de kasbrug zijn de eerste.
- **Waardering en Beslissing.** Die kaarten vult de belegger zelf in.
