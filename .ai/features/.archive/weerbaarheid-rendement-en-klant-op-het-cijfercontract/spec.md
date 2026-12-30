# Weerbaarheid, Rendement op kapitaal en Klant en concurrentie op het cijfercontract

**Status:** gebouwd op 30 december 2026 · [roadmap](../../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
tweede groep van Verdienkracht op het contract uit
[Eén vorm voor een getoond cijfer](../een-vorm-voor-een-cijfer/spec.md),
na [Winst en kas](../../winst-en-kas-op-het-cijfercontract/spec.md) ·
schermen volgens [design.md](../../../../docs/ontwerp/design.md)

## Resultaat

**Zegt elke lezer van deze drie kaarten hetzelfde over hoeveel het bedrijf op zijn kapitaal verdient, of het een klap
aankan en wat er van elke 100 omzet naar de kostprijs gaat, met de twijfel erbij?**

De kaarten **Weerbaarheid**, **Rendement op kapitaal** en **Klant en concurrentie** op Verdienkracht stellen hun cijfers en
zinnen nu zelf samen. Analyse kiest al het krapste jaar en geeft het oordeel over de kas. Weerbaarheid schrijft zelf
de zinnen daarover, over de stel-berekening en over waarom iets een grens is. De cijferlijst van het gesprek leest de kaarten uit.

Straks levert Analyse elk cijfer van deze kaarten in de vorm uit [cijfer.py](../../../../backend/aimm/analyse/cijfer.py). Kaart,
grafiek, cijferpakket, gesprek en openingsvraag lezen dat ene cijfer, ook bij een bank.

De kaarten, alle bedragen en statussen blijven gelijk. In de tekst die ik kopieer en die de specialist krijgt, en in de
cijferlijst van het gesprek lees ik ook de oordelen, redenen en voorbehouden van de kaart die daar nu ontbreken. Elk open
cijfer heeft daar een reden; nu missen 19 cijfers die.

Dit berust op de [bronproef](bronproef.md), met de toets aan de vier criteria: 1.289 cijfers over 5 jaar.

## Wat ik zie

- **De drie kaarten blijven gelijk**: openingszinnen, grafieken, tabellen, grenswoorden, bereiken, oordelen, `≈`, statussen,
  de stel-berekening, de ontleding en de bronposten met hun rol. Ook op 375 pixels breed en ook bij Bank of America.
- **Weerbaarheid toont altijd alle beschikbare jaren tot tien**; de andere twee volgen mijn keuze voor de periode, zoals nu.
- **De cijferlijst van het gesprek behoudt alle cijfers van nu.** Erbij komen alleen cijfers en oordelen die de kaart al
  toont en die er nu niet in staan, elk eenmaal met zijn toelichting.
- **Een open cijfer staat overal als "open" met zijn reden**, ook de drie gemiddelde kapitalen die nu in de cijferlijst als
  "— EUR" of "— USD" staan.
- **De openingsvraag bij elke kaart noemt dezelfde selectie** als op de startversie, met dezelfde waarde, grens en status als
  op de kaart.
- **Zonder kleur leesbaar.** Grens, bereik, oordeel, status en reden staan in woorden.

## Afspraken

- **Analyse is eigenaar van elk cijfer en elk oordeel op deze kaarten.** De kaart kiest indeling, volgorde, grafiekvorm en
  afronding. Analyse levert naam, formule, grens, bereik, status, oordeel, reden, voorbehoud, bron en rol van een bronpost.
  Ook het oordeel of de rentebalk en de kasbalk een tekort tonen komt van Analyse. Alleen vaste uitleg mag de kaart zelf schrijven.
  Dat zijn zinnen en koppen die onafhankelijk zijn van cijfers, rekenmodel, grondslag en brontekst.
  Gelijke redenen over jaren of cijfers mag zij op één regel zetten, zolang elke reden, elk
  cijfer en elk jaar uit de uitkomst komt.
- **De vorm van de eerdere stappen geldt.** Past zij niet, zoals bij een bereik met twee grenzen, een oordeel over een hele
  reeks, de stel-berekening of een balansstand met onderdelen, dan breidt de bouwer de vorm uit en meldt hij het.
- **Een bereik is één cijfer met twee grenzen en een oordeel.** Geen lezer toont één van beide grenzen zonder de andere, of
  het bereik zonder "onzeker" als Analyse dat zegt.
- **De stel-berekening is geen verwachting.** De zin die dat zegt en de jaren waaruit de daling komt, horen bij het cijfer.
- **Wat de kaart toont en niet in de cijferlijst staat, komt erin** (besluit 30 december 2026 onder het mandaat van Erwin,
  zoals bij Uitkering en kas): het krapste jaar, de stel-berekening, de ontleding van het rendement en elk ander cijfer
  dat alleen in een zin of grafiek staat. Het oordeel over de kas nu blijft bij de kasdekking van het laatste jaar staan.
  Het bouwverslag noemt elke toevoeging.
- **Elk open cijfer heeft een reden uit de uitkomst.** Bij Disney, Shell en TotalEnergies geldt de reden van de maat ook voor
  de kostprijs zelf. Ontbreekt een boekjaar, dan zegt elk cijfer van dat jaar dat. De kaart verzint geen reden.
- **Wat de bron onzeker laat, blijft zichtbaar en hoort bij het cijfer**: een rente die alleen als saldo of als totale
  financieringslasten bekend is, een balans die tussen verslagen verschilt, een post die financiering kan bevatten en een
  ontbrekende kostprijs. Niets wordt overschreven of weggelaten.
- **Redenen en voorbehouden overnemen (akkoord Erwin, 29 december 2026).** Wat de kaart toont, lees ik ook in de pakkettekst
  en de cijferlijst bij het cijfer waar het over gaat, de reden van een open cijfer vooraan.
- **Het schattingsmerk van Analyse geldt overal (akkoord Erwin, 29 december 2026)**, met `≈` of in Bekijk bedragen het woord
  "geschat" zoals nu.
- **"Verlies" bij de rentedekking blijft "verlies".** Het besluit over "niet zinvol" gaat over verhoudingen die Analyse zo
  noemt; hier zegt Analyse al wat er aan de hand is.
- **Een getal of status wijzigt niet.** Legt de proef een verschil tussen twee plekken bloot, dan wijzigt de bouwer niets,
  meldt hij het met aandeel, boekjaar en bedrag, en beslist Erwin.
- **Gedeelde woorden houden één eigenaar.** De tegels op Kerncijfers, de vergelijking en Waardering lezen nu woorden van
  deze kaarten. Zij tonen na deze stap dezelfde tekst. Een hulpfunctie mag voor hen blijven bestaan tot hun eigen stap.
- **Opgeslagen gegevens kunnen ouder zijn dan de lezer.** Is een bronbestand bij de versieovergang onleesbaar, dan toont AIMM
  de opgeslagen cijfers of de bestaande melding en breekt de pagina niet af.
- **De architectuurcontrole volgt.** De bouwer haalt `verdienkracht/weerbaarheid.tsx` uit de lijst `nog_zelf` in
  `scripts/architectuur/regels.toml` en wijzigt in `scripts/architectuur` verder niets. `bronverantwoording.tsx` blijft in de
  lijst, omdat Jaarcijfers en marge het nog gebruikt. Rendement en Klant benoemen hun cijfers daar niet meer via. Het
  bestand is beschermd: de lus vraagt daarvoor een besluit van de eigenaar.
- **Bewijs met de proef in drie richtingen**, over kaart, grafiek met haar beschrijving, cijferpakket, cijferlijst en
  openingsvraag:
  - *weg*: haal naam, formule, grens, bereik, status, oordeel, reden, voorbehoud, bron, rol van een bronpost, zin en kop
    uit de uitkomst. Geen lezer toont ze nog. Alleen vaste uitleg mag blijven.
  - *erbij*: geef dezelfde kenmerken herkenbare teksten of waarden. Elk kenmerk verschijnt overal waar de startversie
    het toont en waar deze stap het toevoegt.
  - *keuze*: wijzig bij gelijke bedragen wat Analyse zegt over het krapste jaar, de kas nu en een tekort bij de rente.
    De arcering van de rentebalk en de kasbalk volgt het oordeel. Wijzig bij Rendement of de ontleding vast te stellen is en bij
    Bank of America in plaats daarvan de reden waarom gemiddeld eigen vermogen en rendement over 2023 en 2024 open zijn.
    Wijzig bij Klant het voorbehoud van een jaar. Elke lezer volgt de keuze waar hij die toont.

  Beproef bij *weg* en *erbij* ook de openingszin over het krapste jaar, de uitleg over operationele leases onder
  US GAAP en de waarschuwing dat rendement op kapitaal en rendement op eigen vermogen van banken niet vergelijkbaar zijn.
- Er komt geen regel per onderneming of per bron, en geen nieuwe test tenzij een ernstig risico anders onopgemerkt blijft.
  De bouwer beslist welke bewerking nodig is.

## Bronproef

De volledige [bronproef](bronproef.md) van 30 december 2026 leest de twaalf aandelen in de app op `28efbfc`.

| Vraag | Uitkomst |
|---|---|
| Hoeveel cijfers telde de proef? | 1.289 over 5 jaar: Weerbaarheid 644 in 7 soorten, Rendement 480 in 14, Klant 165 in 3. |
| Welke gevallen hadden de eerdere kaarten niet? | een bereik met twee grenzen, een oordeel naast een verhouding, een oordeel over de hele reeks, een stel-berekening, een balansstand met onderdelen, een ontleding, bronposten met een rol |
| Wat beslist de kaart nu zelf? | Weerbaarheid schrijft zinnen, namen en koppen en bepaalt of de rentebalk en de kasbalk een tekort tonen. Rendement schrijft de zinnen bij de ontleding en de waarschuwing bij banken. Klant schrijft de zin bij een open maat. |
| Hoe volledig zijn de velden? | rendement 53 van 55 en bij de bank 3 van 5; rentedekking 75 van 92; kasdekking 82 van 92, waarvan 70 een bereik; kostprijs per 100 omzet 39 van 55 |
| Wat ontbreekt nu? | 19 open cijfers hebben in de cijferlijst geen reden: 17 bij Klant, 2 bij Rendement. |

## Acceptatietest eigenaar

Vergelijk de startversie (`main` bij de start van de bouw) en de nieuwe versie per proef op dezelfde leveringen uit de
gedeelde broncache. Elke versie rekent Verdienkracht zelf opnieuw uit de opgeslagen jaarcijfers.

1. Open **Verdienkracht** van Ahold Delhaize (`AD.AS`), kaart Weerbaarheid. De openingszinnen zeggen dat het resultaat in
   het krapste jaar, 2024, 3,7 keer de rente was en nu 4,3 keer, en dat onzeker is of de kas volstaat: minstens 0,29 keer.
   Over 2025 staan er resultaat 3.542, rente 815, kas 3.605, hoogstens 12.591 binnen een jaar en 4.577 tot 27.901 miljoen
   EUR in totaal. De stel-berekening herhaalt de daling van 2022 naar 2024.
2. Een bereik en een open rente: bij Nike (`NKE.US`) over 2026 vervalt 2.478 tot 7.952 miljoen USD binnen een jaar en dekt de
   kas dat 1,14 tot 3,64 keer, met oordeel overschot. De rente en de dekking zijn open, omdat het verslag alleen een saldo
   meldt. Beide grenzen, het oordeel en die reden staan op de kaart, in de pakkettekst en in de cijferlijst.
3. Een grens en verlies: bij ASML (`ASML.AS`) is de rentedekking over 2025 minstens 102 keer met dezelfde uitleg. Bij Shell
   (`SHELL.AS`) staat over 2020 "verlies", en is 2020 het verliesjaar in de openingszin.
4. Kaart Rendement op kapitaal van Ahold Delhaize over 2025: beginstand 34.446,0, eindstand 32.295,0 en gemiddeld 33.370,5
   miljoen EUR, rendement 10,61%, marge 3,84% en omzet 276,75 per 100 kapitaal. De grafiek en de ontleding over 5 en 10
   jaar zijn gelijk aan de startversie.
5. Een bank: bij Bank of America (`BAC.US`) staan over 2021 gemiddeld eigen vermogen 271.495,0 miljoen USD en rendement
   12,51%. Over 2023 en 2024 zijn het gemiddelde en het rendement open met dezelfde reden. Weerbaarheid en Klant ontbreken
   daar, zoals op de startversie.
6. Kaart Klant en concurrentie van Ahold Delhaize over 2025: omzet 92.352, kostprijs 67.838 miljoen EUR en 73,46 per 100. Bij
   Disney (`DIS.US`), Shell en TotalEnergies (`TTE.PA`) zijn de kostprijs en de maat open. De reden staat in de cijferlijst
   en in de pakkettekst bij allebei.
7. Een ontbrekend boekjaar: bij Sligro (`SLIGR.AS`) staat bij elk cijfer van 2020 op Rendement en Klant dat het boekjaar
   ontbreekt. Geen enkel open cijfer van deze drie kaarten heeft bij een van de twaalf aandelen een lege toelichting.
8. Kopieer het cijferpakket van **Verdienkracht** van Ahold Delhaize, Nike, Shell, Sligro en Bank of America over 5 en 10
   jaar. Vergelijk met de startversie de tekst voor kopiëren en voor de specialist en daarnaast de cijferlijst per cijfer,
   met getal, grens, bereik, status, merk en toelichting. Elk bestaand cijfer houdt getal, grens, bereik, status en merk.
   Alleen de weergave "— EUR" of "— USD" wordt "open". De toelichting behoudt haar inhoud en mag alleen worden aangevuld
   met de afgesproken redenen, oordelen en voorbehouden. Bij een open cijfer staat de reden vooraan.
   Vanuit de kaarten gerekend staat elk oordeel, de stel-berekening, de ontleding en elk cijfer dat alleen in een
   zin of grafiek staat precies eenmaal in de cijferlijst. Op de andere kaarten wijzigt geen getal, grens, status of merk.
9. De tegels op Kerncijfers, de vergelijking van twee aandelen en Waardering tonen dezelfde tekst als op de startversie.
10. Open een gesprek bij Ahold Delhaize met elk van de drie kaarten. De openingsvraag noemt dezelfde selectie van cijfers.
11. Op 375 pixels breed zien de drie kaarten van Ahold Delhaize en Rendement van Bank of America eruit als op de startversie.
12. De proef in drie richtingen slaagt bij Ahold Delhaize, Nike, ASML, Shell en Sligro, en voor Rendement bij Bank of
    America. Het bouwverslag noemt per richting het aantal getoetste cijfers en de zinnen die na *weg* overblijven.
13. `sh scripts/architectuur.sh` slaagt met `verdienkracht/weerbaarheid.tsx` uit de lijst `nog_zelf`.
14. Het bouwverslag toont de ingevulde vorm voor: een kasdekking met bereik en oordeel, het krapste jaar, de stel-berekening,
    een eindstand met zijn onderdelen en de ontleding van het rendement.

## Buiten deze stap

- **Kerncijfers, Groei van omzet tot winst, Van bedrijfsresultaat naar groepswinst, Aandelen en winst per aandeel en
  Jaarcijfers en marge.** Dat is de derde en laatste groep.
- **De sluitzin bij een som** uit `verdienkracht/optelsom.tsx`. Die blijft volgens [design.md](../../../../docs/ontwerp/design.md)
  bij dat gedeelde onderdeel en telt niet mee in de richting *weg*.
- **Een kostprijs die de publicatie niet meldt** en **een splitsing van handelsschulden.** Zie de bronproef.
- **De tekst uit het jaarverslag** die bij Klant en concurrentie met het gesprek meegaat. Die hoort bij Duiding.
- **Waardering en Beslissing.** Die kaarten vult de belegger zelf in.
