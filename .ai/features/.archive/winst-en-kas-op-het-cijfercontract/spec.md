# Winst en kas en Brug van winst naar kas op het cijfercontract

**Status:** accepted · [roadmap](../../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
eerste groep van Verdienkracht op het contract uit
[Eén vorm voor een getoond cijfer](../een-vorm-voor-een-cijfer/spec.md) ·
schermen volgens [design.md](../../../../docs/ontwerp/design.md)

## Resultaat

**Lees ik op deze twee kaarten, in het cijferpakket en in het gesprek hetzelfde over de vraag of winst ook kas
wordt en waarom een bedrag open of begrensd is?**

De kaarten **Winst en kas** en **Brug van winst naar kas** op Verdienkracht stellen hun cijfers nu zelf samen uit
losse velden van de uitkomst. Winst en kas vertaalt de conclusie en haar reden naar woorden, schrijft de zinnen
bij een grens en stelt de status samen. De brugkaart leidt haar conclusie af uit het teken van het verschil.
De cijferlijst van het gesprek leest de kaarten uit.

Straks levert Analyse elk cijfer van deze kaarten in de vorm uit [cijfer.py](../../../../backend/aimm/analyse/cijfer.py),
zoals bij Herinvestering en de kaarten op Prijs. Kaart, grafiek, cijferpakket, gesprek en openingsvraag lezen dat
ene cijfer.

Alle bedragen en statussen blijven gelijk. Bij elke open post van de brug lees ik de reden op de kaart, in de
pakkettekst en in de cijferlijst van het gesprek. Noemt het gebruikte verslag die post voor dat jaar niet
afzonderlijk in de brug, dan lees ik dat de post daar niet apart staat en dat de brug zonder haar sluit.
In de tekst die ik kopieer en die de specialist krijgt, en in de cijferlijst lees ik ook de conclusie, de redenen
en de voorbehouden van de kaart die daar nu ontbreken.

Dit berust op de [bronproef](bronproef.md), met de toets aan de vier criteria: 1.360 cijfers over 5 jaar, in 14
soorten en in de posten van elke publicatie.

## Wat ik zie

- **Beide kaarten blijven gelijk op de uitleg bij open brugposten na.** In elke periode blijven de conclusie,
  de grafiek, de waterval per jaar, de tabel met bedragen, de grenswoorden, `≈`, de statussen, de zinnen bij een
  grens en de herkomst per post gelijk. Ook op 375 pixels breed.
- **De cijferlijst van het gesprek behoudt alle cijfers van nu.** Erbij komen alleen cijfers die de kaart al toont en
  die er nu niet in staan, elk eenmaal met zijn toelichting.
- **De openingsvraag bij elke kaart noemt dezelfde selectie van cijfers** als op de startversie, met dezelfde waarde,
  grens en status als op de kaart.
- **Zonder kleur leesbaar.** Periode, eenheid, grens, status, conclusie en reden staan in woorden.

## Afspraken

- **Analyse is eigenaar van elk cijfer op deze kaarten.** De kaart kiest indeling, volgorde, grafiekvorm en
  afronding. Zij schrijft geen naam, formule, status, conclusie, reden of voorbehoud, en zij beslist niet welk feit
  bij welk cijfer hoort of welke bedragen in een som meetellen. Ook de conclusie dat de operationele kasstroom
  minder dan, meer dan of evenveel als de groepswinst is, komt van Analyse. De kaart mag gelijke redenen groeperen
  zolang voor elk jaar en de periode duidelijk blijft welke reden Analyse geeft.
- **De vorm van de eerdere stappen geldt.** Een conclusie is een uitkomst in woorden. Past de vorm niet, zoals bij een
  totaal over de periode of een post die al in een ander bedrag zit, dan breidt de bouwer de vorm uit en meldt hij
  het.
- **Wat de kaart toont en niet in de cijferlijst staat, komt erin** (besluit 30 december 2026 onder het mandaat van
  Erwin, zoals bij Uitkering en kas): de conclusie over de periode, de totalen over de periode en elk ander cijfer
  dat de kaart nu alleen in een zin of grafiek toont. Het bouwverslag noemt elke toevoeging.
- **Een post van de brug houdt de naam van de publicatie.** Een eigen begrip van de onderneming telt alleen via de
  rekenrelaties of de verankering van de publicatie, zoals nu.
- **Wat de bron onzeker laat, blijft zichtbaar en hoort bij het cijfer**: een ontbrekende betaling waardoor de kas
  een bedrag vóór die betaling is, een bovengrens, ontvangsten die niet zijn in te delen, een winst die niet aansluit
  op de kasstroom en een post zonder afzonderlijk XBRL-bedrag. Niets wordt overschreven of weggelaten.
- **Elk open cijfer heeft een reden uit de uitkomst.** Dat geldt ook voor de 36 open posten van de brug die nu in de
  cijferlijst geen toelichting hebben. Ontbreekt de reden in de uitkomst, dan levert Analyse haar; de kaart verzint
  er geen.
- **Redenen en voorbehouden overnemen (akkoord Erwin, 29 december 2026).** Wat de kaart toont, lees ik ook in de
  pakkettekst en de cijferlijst bij het cijfer waar het over gaat, de reden van een open cijfer vooraan.
- **Het schattingsmerk van Analyse geldt overal (akkoord Erwin, 29 december 2026)**, met `≈` of in Bekijk bedragen het
  woord "geschat" zoals nu.
- **Een getal of status wijzigt niet.** Legt de proef een verschil tussen twee plekken bloot, dan wijzigt de bouwer
  niets, meldt hij het met aandeel, boekjaar en bedrag, en beslist Erwin.
- **Opgeslagen gegevens kunnen ouder zijn dan de lezer.** Is een bronbestand bij de versieovergang onleesbaar, dan
  toont AIMM de opgeslagen cijfers of de bestaande melding en breekt de pagina niet af.
- **De architectuurcontrole volgt.** De bouwer haalt `verdienkracht/winstkwaliteit.tsx` en `verdienkracht/kasbrug.tsx`
  uit de lijst `nog_zelf` in `scripts/architectuur/regels.toml` en wijzigt daar verder niets. Dat bestand is
  beschermd: de lus vraagt daarvoor een besluit van de eigenaar.
- **Bewijs met de proef in drie richtingen**, over kaart, grafiek, cijferpakket, cijferlijst en openingsvraag:
  - *weg* Haal naam, formule, status, conclusie, reden, voorbehoud en bron uit de uitkomst. Dan toont geen lezer ze
    nog, op vaste uitleg na.
  - *erbij* Geef elk kenmerk een herkenbare tekst. Die verschijnt overal waar de startversie het kenmerk toont
    én waar deze stap het toevoegt.
  - *keuze* Laat de bedragen gelijk. Wijzig bij Winst en kas in de uitkomst de conclusie met haar reden en
    welke betaling ontbreekt of welke post al in een ander bedrag zit. Wijzig bij de brug alleen de conclusie
    over de verhouding tussen operationele kasstroom en groepswinst. Elke lezer die de keuze toont, ook de
    grafiek met haar beschrijving, volgt de gewijzigde uitkomst.
  De proef mislukt bij een bouw die alleen de cijferlijst uit de uitkomst vult en de kaart haar zinnen laat houden.
- Er komt geen regel per onderneming of per bron, en geen nieuwe test tenzij een ernstig risico anders onopgemerkt
  blijft. De bouwer beslist welke bewerking nodig is.

## Bronproef

De volledige [bronproef](bronproef.md) van 30 december 2026 leest de twaalf aandelen in de app.

| Vraag | Uitkomst |
|---|---|
| Hoeveel cijfers telde de proef? | 1.360 over 5 jaar: Winst en kas 715 in 14 soorten bij 11 aandelen, de brug 645 in 98 soorten bij 9. |
| Welke gevallen hadden de eerdere kaarten niet? | een conclusie in woorden, een totaal over de periode, een post met de naam van de publicatie, een waterval per jaar, een bedrag dat al in een ander bedrag zit, een winst uit een andere publicatie |
| Wat beslist de kaart nu zelf? | Winst en kas kiest de woorden bij conclusie, reden en grens en stelt de status samen. De brugkaart kiest minder, meer of evenveel op basis van het verschil over de periode. |
| Hoe volledig zijn de velden? | operationele kasstroom 54 van 55, groepswinst 50, kas na leases en rente 49 (14 een grens); leases 29 en betaalde rente 44 van 55 |
| Wat ontbreekt nu? | 36 open posten van de brug hebben in de cijferlijst geen reden. De kaart toont daar alleen `—`. |

De [brugtabel](../../../../backend/aimm/analyse/kasbrug.py) bevat alleen jaren met een sluitende brug. Bij een
verslagpost kan een streepje dus betekenen dat het gebruikte verslag die post voor dat jaar niet afzonderlijk
in de brug noemt. De brug sluit dan zonder die post. De bronproef heeft de 36 gevallen niet afzonderlijk getoetst.

[Analyse](../../../../backend/aimm/analyse/kasstroom.py) geeft bij begrensde bruto investeringen “minstens” en
bij de bijbehorende kas na leases en rente “hoogstens”. Hogere investeringen laten minder kas over.

De telling omvat alleen de bestaande cijferlijst. Bij [Sligro](../brug-van-winst-naar-kas/report.md)
toont de brug zonder tabel wel de groepswinst, het verschil en de operationele kasstroom (89 / +314 / 403
miljoen EUR over 2021–2024).

## Acceptatietest eigenaar

Vergelijk de startversie (`main` bij de start van de bouw) en de nieuwe versie per proef op dezelfde leveringen uit de
gedeelde broncache. Elke versie rekent Verdienkracht zelf opnieuw uit de opgeslagen jaarcijfers.

1. Open **Verdienkracht** van Ahold Delhaize (`AD.AS`), kaart Winst en kas, over 5 jaar. Over 2021 staan er groepswinst
   2.246, operationele kasstroom 5.468, bruto investeringen 2.371, vrije kasstroom volgens Morningstar 3.097,
   leasebetalingen 1.569 en kas na leases en rente 1.434 miljoen EUR, met dezelfde status als op de startversie. De
   conclusie, de grafiek en de waterval van het laatste jaar zijn gelijk.
2. Bij ASML (`ASML.AS`) hebben de bruto investeringen een ondergrens (“minstens”) en de kas na leases en rente
   een bovengrens (“hoogstens”), beide met dezelfde toelichting als op de startversie. De leasebetaling en de
   betaalde rente blijven open met hun reden. Die redenen staan op de kaart, in de pakkettekst en vooraan bij
   het cijfer in de cijferlijst.
3. Een winst die niet aansluit: bij Micron (`MU.US`) blijven de groepswinst en het verschil open in dezelfde jaren,
   met dezelfde reden als op de startversie.
4. Geen afzonderlijke post: bij Shell (`SHELL.AS`) blijven dezelfde bedragen open met "Geen afzonderlijke XBRL-post".
5. Kaart Brug van winst naar kas van Ahold Delhaize: over 2021 staan er groepswinst 2.246, de post voor
   afschrijvingen en bijzondere waardeverminderingen +3.068 en operationele kasstroom 5.468 miljoen EUR, met de namen
   van de publicatie en dezelfde totalen over de periode.
6. Controleer de 36 open brugposten uit de bronproef over 5 jaar bij ASML, Genuine Parts (`GPC.US`) en Nike
   (`NKE.US`). Voor elke post en elk betrokken jaar klopt de reden op de kaart, in de pakkettekst en in de
   cijferlijst met de gebruikte brug. Waar het verslag de post dat jaar niet afzonderlijk in de brug noemt,
   staat op alle drie de plekken ook dat de brug zonder die post sluit. Het bouwverslag noemt per onderneming
   de reden en waar zij vandaan komt.
7. Een onderneming zonder brug en een bank: bij een aandeel zonder de kaart Brug van winst naar kas en bij Bank of
   America (`BAC.US`) is Verdienkracht gelijk aan de startversie.
8. Kopieer het cijferpakket van **Verdienkracht** van Ahold Delhaize, ASML, Micron en Shell over 5 en 10 jaar.
   Vergelijk met de startversie de volledige tekst voor kopiëren en voor de specialist en daarnaast de cijferlijst
   per cijfer, met getal, grens, status, merk en toelichting. Elk bestaand cijfer houdt getal, grens, status en merk.
   Erbij komen alleen cijfers en toelichtingen die de kaart op de startversie al toont en de redenen bij open
   brugposten in de gekozen periode.
   Op de andere kaarten wijzigt geen getal, grens, status of merk.
   Vergelijk ook beide kaarten met de cijferlijst. Controleer per kaart of de periodeconclusie, elk periodetotaal
   en elk ander cijfer uit alleen een zin of grafiek precies eenmaal met toelichting in de lijst staan. Controleer ook de
   percentages en de reden bij een open conclusie. Doe deze controle bij Sligro over 5 jaar ook voor de brug
   zonder tabel, inclusief de drie bedragen en de reden voor “Niet uitgesplitst”.
9. Open een gesprek bij Ahold Delhaize met elk van beide kaarten. De openingsvraag noemt dezelfde selectie van cijfers
   als op de startversie.
10. Op 375 pixels breed zien beide kaarten van Ahold Delhaize en ASML eruit als op de startversie, met als enige
    toevoeging de uitleg bij open brugposten.
11. De proef in drie richtingen slaagt bij Ahold Delhaize, ASML, Micron en Shell op beide kaarten. Het bouwverslag
    noemt per richting het aantal getoetste cijfers.
12. `sh scripts/architectuur.sh` slaagt met beide schermbestanden uit de lijst `nog_zelf`.
13. Het bouwverslag toont de ingevulde vorm voor: de conclusie over de periode, een kas na leases en rente als
    bovengrens met een ontbrekende betaling, een totaal over de periode en een post van de brug.

## Buiten deze stap

- **De sluitzin bij een som** ("Door afronding …", "Door een verschil in de bron …") uit `verdienkracht/optelsom.tsx`.
  Die blijft volgens [design.md](../../../../docs/ontwerp/design.md) bij dat gedeelde onderdeel en telt niet mee in de
  richting *weg*. Welke posten in de sommen van deze kaarten tellen, bepaalt Analyse.
- **Weerbaarheid, Rendement op kapitaal, Klant en concurrentie** en **de vijf kaarten over groei en winst.** Elk in een
  eigen groep, met dezelfde meting en proef.
- **Kerncijfers.** De tegels verwoorden de conclusie en de reden voorlopig zelf via `kasmaat.ts`. De functie
  `begrenzing` uit de bronproef hoort bij die tegels. Winst en kas groepeert zelf de jaren per reden in
  `winstkwaliteit.tsx`.
- **Prijsmaatstaven.** Die stap staat apart; zij deelt de kas na leases en rente met deze kaarten en leest hetzelfde
  cijfer.
- **Een Nederlandse naam voor elke post van de brug** en **het groeideel van de investeringen.** Zie de bronproef.
- **Waardering en Beslissing.** Die kaarten vult de belegger zelf in.
