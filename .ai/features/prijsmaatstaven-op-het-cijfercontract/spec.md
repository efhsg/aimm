# Prijsmaatstaven op het cijfercontract

**Status:** concept · [roadmap](../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
vierde stap op het contract uit [Eén vorm voor een getoond cijfer](../.archive/een-vorm-voor-een-cijfer/spec.md) ·
schermen volgens [design.md](../../../docs/ontwerp/design.md)

## Resultaat

**Zegt elke plek hetzelfde over koers / winst, beurswaarde en rendement op de koers, en lees ik overal waar het
aantal aandelen vandaan komt en hoe zeker het is?**

De kaart **Prijsmaatstaven** op Prijs stelt haar cijfers nu zelf samen: de tegels, de formules, de uitleg bij `≈` en
de herkomst van het aantal aandelen. Analyse en de kaart kiezen daarbij allebei op de naam van één leverancier.

Straks levert Analyse elk cijfer van deze kaart in de vorm uit [cijfer.py](../../../backend/aimm/analyse/cijfer.py),
ook de cijfers van een bank. Normalisatie levert het aantal aandelen in één vorm, wat de bron ook is. Analyse beslist
op de eigenschappen van dat gegeven en de kaart noemt geen bron meer bij naam.

De kaart, alle bedragen en statussen blijven gelijk. In de tekst die ik kopieer en die de specialist krijgt, en in
de cijferlijst van het gesprek lees ik ook de uitleg, redenen en herkomst van de kaart die daar nu ontbreken.

Daarmee staat heel Prijs op het contract. Dit berust op de [bronproef](bronproef.md), met de toets aan de vier
criteria voor een betrouwbare prijsanalyse: 396 cijfers in 36 soorten bij twaalf aandelen.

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
  geen naam, formule, status, reden, uitleg of voorbehoud.
- **De vorm van de eerdere stappen geldt.** Een tegel met meer waarden noemt ze apart, elk met zijn eigen kenmerk. Past
  de vorm niet, zoals bij een controlecijfer of een tussentijdse periode, dan breidt de bouwer de vorm uit en meldt
  hij het.
- **Het aantal aandelen heeft één vorm, wat de bron ook is.** Normalisatie levert begrip, waarde, peildatum of de
  reden waarom die ontbreekt, eenheid, bron en de controlecijfers die erbij horen. Dat volgt de regel uit `CLAUDE.md`:
  een gegeven uit een andere bron wordt genormaliseerd naar het XBRL-voorbeeld en de bron blijft herkenbaar.
- **Analyse beslist op eigenschappen, niet op een naam.** Of een aantal een peildatum heeft, of een controlecijfer het
  toetst en of het bij dit effect hoort, staat in het gegeven. Een reden noemt de bron uit het gegeven. In
  `backend/aimm/analyse` en in de schermcode van deze kaart staat daarna geen naam van een leverancier meer in
  uitvoerbare code of als vaste tekst.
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
  rekent Prijs met de opgeslagen gegevens en breekt hij niet af op een veld dat daar nog ontbreekt.
- **De architectuurcontrole volgt.** De bouwer haalt `prijstabel.tsx` uit de lijst `nog_zelf` in
  `scripts/architectuur/regels.toml` en wijzigt in `scripts/architectuur` verder niets. Dat bestand is beschermd: de
  lus vraagt daarvoor een besluit van de eigenaar.
- **Bewijs met de proef in twee richtingen**, over kaart, cijferpakket, cijferlijst en openingsvraag:
  - *weg*: haal naam, formule, status, reden, uitleg, voorbehoud en bron uit de uitkomst; dan toont geen lezer ze
    nog, op vaste uitleg na;
  - *erbij*: geef dezelfde kenmerken een herkenbare tekst; dan staat elk kenmerk overal waar de startversie het
    toont.
  De proef mislukt bij een bouw die alleen de cijferlijst uit de uitkomst vult en de kaart haar zinnen laat houden.
- **Bewijs voor de bron**: geef in een proefkopie van de gegevens het aantal aandelen van Ahold Delhaize een andere
  bronnaam. Kaart, pakkettekst en cijferlijst noemen dan die naam, en alle bedragen, statussen en redenen blijven
  gelijk. De proef mislukt bij een bouw die ergens nog op de oude naam kiest.
- Er komt geen regel per onderneming of per bron, en geen nieuwe test tenzij een ernstig risico anders onopgemerkt
  blijft. De bouwer beslist welke bewerking nodig is.

## Bronproef

De volledige [bronproef](bronproef.md) van 30 december 2026 leest de twaalf aandelen in de app.

| Vraag | Uitkomst |
|---|---|
| Hoeveel cijfers telde de proef? | 396 in 36 soorten; zeven soorten alleen bij een bank. |
| Welke gevallen hadden de eerdere kaarten niet? | een cijfer uit een andere bron dan de publicatie, controlecijfers, een tegel met meer waarden, een tussentijdse periode, een terugval op een eerdere dag, een bank |
| Waar staat de bron bij naam? | In Analyse: één vertakking en acht redenen. In de schermcode: op 23 regels. |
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
   gerapporteerd, en het kwartaalcijfer als informatie, zoals op de startversie.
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
8. De proef in twee richtingen slaagt bij Ahold Delhaize, Alphabet, Netflix, Shell en Bank of America. Het
   bouwverslag noemt per richting het aantal getoetste cijfers.
9. De bronproef uit de afspraken slaagt bij Ahold Delhaize. Een zoekopdracht naar de naam van de koersleverancier in
   `backend/aimm/analyse` en in de schermcode van Prijs geeft geen uitvoerbare code of vaste tekst meer; het
   bouwverslag noemt het zoekpatroon en wat er overblijft in commentaar.
10. Open een gesprek bij Ahold Delhaize met de kaart Prijsmaatstaven. De openingsvraag noemt dezelfde selectie van
    cijfers als op de startversie, met dezelfde waarde, grens en status als op de kaart.
11. Op 375 pixels breed ziet de kaart van Ahold Delhaize en van Bank of America eruit als op de startversie.
12. `sh scripts/architectuur.sh` slaagt met `prijstabel.tsx` uit de lijst `nog_zelf`.
13. Het bouwverslag toont de ingevulde vorm voor: het aantal aandelen van de koersleverancier met zijn controlecijfers,
    het kasrendement met beide waarden, een tussentijdse winst met haar publicatie en koers / boekwaarde van de bank.

## Buiten deze stap

- **Een totaal uit aantallen per soort** en **een tweede bron voor het aantal aandelen.** Zie de bronproef.
- **Het verschil met Koers en jaarwinst op een dag zonder wisselkoers.** Dat wijzigt een status en vraagt een besluit
  van Erwin.
- **De bronnaam in Opslag.** Dat staat apart op de roadmap.
- **De kaarten op Verdienkracht.** Elk in een eigen groep; Winst en kas en de kasbrug zijn de eerste.
- **Waardering en Beslissing.** Die kaarten vult de belegger zelf in.
