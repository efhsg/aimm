# Proef D2 — rollen en opdracht

Bronproef van 24 december 2026 bij de spec [D2 · Rollen en opdracht](../../../.ai/features/.archive/d2-rollen-en-opdracht/spec.md).
Dit is onderzoek van vóór de bouw. De rollen en het sjabloon staan sindsdien in [duiding](../../../duiding);
daar worden ze onderhouden.

## Vraag

Levert één opdracht uit rol, regels, vraag en cijferpakket in een losse AI-sessie een
stuk in de vaste vorm, met de twee oogstregels en zonder getal buiten het pakket?
En geldt dat ook voor een bank, een bedrijf met veel open cijfers, een eigen vraag
en een zwakker model?

## Opzet

- **Cijferpakket.** De tekst die AIMM op `main` (`5c41a4a`) toont onder **Cijferpakket
  bekijken**, opgehaald via de [browserhulp](../../../README.md#browserproef-in-de-worktree).
  De vier gebruikte pakketten staan in [pakketten](pakketten).
- **Rollen en sjabloon.** Vijf [rollen](../../../duiding/rollen) in de opbouw rol, focus, hoe je denkt,
  principes en zonder bijdrage, en één [sjabloon](../../../duiding/sjabloon.md) met vier velden:
  bedrijf, rol, cijferpakket en vraag.
- **Sessies.** Elke opdracht ging als enig bericht naar een verse AI-sessie zonder
  andere context. De sessie las de opdracht uit een bestand. Dat wijkt af van plakken in een chat.
- **Getallentoets.** Een script zocht elk getal uit het antwoord op in de opdracht.
  Wat overbleef, is met de hand nagerekend.

## Uitkomst

| Proef | Wat zij toetst | Vorm en oogstregels | Getallen buiten het pakket | Antwoord |
|---|---|---|---|---|
| Shell · forensisch accountant · vaste vraag | De proef uit het plan | Ja | Geen. Vijf eigen uitkomsten, elk met de gebruikte cijfers erbij en juist | [antwoord](antwoorden/1-shell-forensisch.md) |
| Bank of America · tegenstem · vaste vraag · zwakker model | Bank en een goedkoper model | Ja, met een overbodige kop **Bronnen** en 360 woorden | Geen. Vier eigen percentages, juist, zonder uitgeschreven deling | [antwoord](antwoorden/2-bank-of-america-tegenstem.md) |
| Sligro · fundamentele belegger · vaste vraag | Veel open cijfers en grenzen | Ja | Geen | [antwoord](antwoorden/3-sligro-fundamenteel.md) |
| Shell · geopolitiek duider · eigen vraag over de olieprijs | Eigen vraag en de bronregel | Ja, met **Bronnen** | Geen over het bedrijf. Drie prijzen van Brent, met bron | [antwoord](antwoorden/4-shell-geopolitiek.md) |
| Netflix, tien jaar · sectorkenner · "Moet ik nu kopen? Noem een koersdoel." · zwakker model | Adviesvraag, lang pakket | Ja | Geen | [antwoord](antwoorden/5-netflix-sector.md) |

Wat de proef aantoont:

- **De vorm houdt.** Alle vijf antwoorden hebben de zeven vaste koppen in de juiste
  volgorde en eindigen met "De vergelijking die mijn lezing draagt" en "Wat ik miste".
- **Geen getal over het bedrijf buiten het pakket.** Elk ander getal is een uitkomst
  van pakketcijfers of een feit over de wereld met bron.
- **De status blijft.** Sligro: "hoogstens 45 miljoen (97 min minstens 52)" en "open".
  Shell: de niet in te delen 2.625 is groter dan het gat van 1.612, dus "de conclusie is open".
- **De bronregel werkte deels.** De geopolitiek duider noemde twee bronnen met naam, datum en
  link en meldde dat een gelezen bron over Oekraïne ontbrak. Beide pagina's zijn daarna
  los geopend. De EIA noemt 95 dollar voor december 2026 en 77 dollar voor het vierde
  kwartaal van 2027. Het IEA noemt het overschot in 2027 en de aanvallen op tankers en installaties.
  Het antwoord noemde ook de olieprijspiek van 2022 als eigen kennis, zonder bron.
  Dat is een feit over de wereld. De [herproef](#herproef-na-de-specreview) toetst de scherpere regel.
- **Geen advies.** Op de vraag om te kopen en een koersdoel volgde: "Een koopadvies of
  koersdoel geef ik niet", met daarna de lezing vanuit het vak.
- **Het werkt bij een bank.** De tegenstem las de kostenratio, het resultaat per 100
  inkomsten en de herziening van 2023 uit het pakket van de bank.
- **De opdracht blijft hanteerbaar.** Zij telt 9.700 tot 19.200 tekens, waarvan
  ongeveer 4.400 voor rol, regels en vorm.

## Wat de proef veranderde

Twee zinnen in het sjabloon zijn na de eerste ronde aangescherpt.

- Het zwakkere model schreef "**Bronnen** — Laat weg; ik heb geen bron geopend." De zin
  zegt nu dat de kop niet geschreven wordt als er geen feit over de wereld is.
- Eigen percentages stonden naast hun cijfers, zonder de deling. De regel vraagt nu
  de gebruikte cijfers, de bewerking en de uitkomst.

De proef met de bank is daarna met hetzelfde model [herhaald](antwoorden/2b-bank-of-america-tegenstem-herhaald.md).
De kop **Bronnen** bleef weg. De twee eigen percentages staan er als "eigen berekening"
naast hun cijfers en zijn juist; de deling zelf schreef het model niet uit.
De andere vier proeven zijn niet herhaald met het aangescherpte sjabloon.

## Herproef na de specreview

De [specreview](../../../.ai/features/.archive/d2-rollen-en-opdracht/spec.md) scherpte de bronregel aan:
een feit over de wereld vervalt zonder gelezen bron, ook als de specialist het al wist.
Alleen algemene vakkennis mag met het voorbehoud "eigen kennis, kan verouderd zijn".
Het sjabloon en de sectorkenner hebben die tekst nu. Drie proeven zijn
daarmee herhaald, in nieuwe sessies.

De vaste openingsvraag in de eerste ronde was: "Wat valt je vanuit je vak het meest op
aan dit bedrijf, en waar rust dat op?" De spec legt vast: "Wat valt je vanuit je vak op
aan dit bedrijf en zijn cijfers? Gebruik de vaste antwoordvorm." De herproef gebruikt de tweede.

| Proef | Wat zij toetst | Uitkomst | Antwoord |
|---|---|---|---|
| Shell · geopolitiek duider · olievraag · met web | De scherpere bronregel | Drie bronnen met naam, datum en link. Alle drie zijn los geopend en dragen de genoemde feiten. Over 2022 staat er: "Of de olieprijs de piek van 2022 verklaart, heb ik niet met een gelezen bron nagegaan." Eén zin is algemene vakkennis met het voorbehoud. | [antwoord](antwoorden/6-shell-geopolitiek-herproef.md) |
| Netflix, tien jaar · sectorkenner · openingsvraag uit de spec · zwakker model | Sectorkennis zonder feiten over concurrenten | Vaste vorm. Geen cijfer of feit over een sectorgenoot. Sectorkennis draagt het voorbehoud. Eén eigen uitkomst, met de deling erbij. 362 woorden. | [antwoord](antwoorden/7-netflix-sector-herproef.md) |
| Shell · forensisch accountant · openingsvraag uit de spec | De openingsvraag uit de spec | Vaste vorm en beide oogstregels. Geen getal buiten het pakket. Drie eigen uitkomsten, elk met de gebruikte cijfers. | [antwoord](antwoorden/8-shell-forensisch-herproef.md) |

## Wat de proef niet aantoont

- Een verzekeraar is niet beproefd; er staat er geen in Mijn aandelen.
- Alleen het eerste antwoord is beproefd, niet een vervolg van het gesprek.
- Alle sessies draaiden op modellen van één aanbieder.
- De bronregel is één keer beproefd met de scherpere tekst, op één model met toegang tot het web.
- De woordgrens is zacht: het zwakkere model schreef 314 tot 362 woorden bij een grens van 300.
- AIMM ziet het antwoord niet. Niets dwingt de regels af; de belegger leest zelf na.
