# Verslag Eerlijker vergelijken

## Resultaat

- **Koers / winst.** De tegel op Prijs toont twee rijen op één schaal: op de winst van het jaar zelf en op die van het jaar ervoor.
  Elke rij noemt haar jaren, laagste, hoogste en midden. Heeft één reeks minder dan drie jaren, dan noemt de tegel de reden.
- **Kas per jaar.** De tegel en de kaart tonen "Per jaar" als een meegeteld jaar iets anders zegt dan het totaal. De kaart
  noemt daar ook de open jaren; de tegel noemt die in de statusregel.
- **Rendement.** Marge, omloop en hun som staan in procentpunt, altijd in dezelfde vorm. Een afrondingsverschil staat erbij.
- **Operationele kas.** De kaart Waardoor verschilt de kas van de winst? zegt "operationele kas" in de uitkomst, de legenda en de tekst. De
  verhouding in procenten is weg.
- **Cijferpakket.** Het bevat dezelfde uitkomsten, want het gebruikt dezelfde onderdelen als het scherm.

## Keuzes

- Analyse beslist of "Per jaar" verschijnt (`_afwijkend_per_jaar`) en berekent de procentpunten (`_bijdrage`). Rapportage rondt alleen af.
- De oude aandelen en de kasverhouding zijn uit de analyse verwijderd. `ANALYSEVERSIE` is 31, zodat opgeslagen uitkomsten
  opnieuw worden berekend.
- Een eerder vastgelegd gesprek houdt zijn oude uitkomst. Daar staat bij de bijdrage dat zij niet in procentpunt is vastgelegd.
  De oude aandelen worden dus nooit als procentpunt gelezen. De regel "Per jaar" ontbreekt daar.
- Beide rijen van koers / winst staan ook op een telefoon op dezelfde schaal. De tekst staat daar boven de rij in plaats van ernaast.

## Bewijs

**Bronproef.** De 33 noteringen uit `loop-65` en het register zijn doorgerekend, waarvan 23 van reguliere ondernemingen, over vijf en tien jaar. Een aparte
telling van de oordelen per jaar gaf steeds dezelfde keuze voor wel of geen regel. Marge en omloop tellen steeds op tot de verandering.
De waarden uit de spec voor Ahold Delhaize, Disney, Shell, Netflix, Walmart, UnitedHealth en Air Liquide kwamen terug.

**Scherm.** Bekeken in de eigen testomgeving, met leveringen uit de broncache en koersen van EODHD.

| Proef | Uitkomst |
|---|---|
| Ahold Delhaize, Prijs, breed en 375 px | Middens 13,8 en 16,2 over 2021–2025, gelijk aan de zin op de historiekaart |
| Ahold Delhaize, Verdienkracht | Minder kas in 2021–2022, meer in 2023–2025. −1,5 en +0,9, samen −0,6. Meer operationele kas dan winst, +20.563 |
| Disney | 102,1%, minder kas in 2025–2026, meer in 2023–2024 |
| Shell Amsterdam, Prijs | Middens 11,9 en 11,0 over 2022–2025 |
| Shell, kas | Minder in 2022, meer in 2023–2024, open in 2021 en 2025 |
| Netflix | +8,3 en +3,9 bij +12,1, met "het verschil is 0,1 procentpunt" |
| Cijferpakket Ahold Delhaize | Bevat de uitkomsten van Prijs en Verdienkracht als tekst |
| Nagebootst: reeks met twee jaren, en een uitkomst zonder procentpunten | Eén rij met de reden, en de melding uit Keuzes |

Alle 314 backendtests, inclusief die met de database, de typecontrole en de architectuurcontrole slaagden. De bestaande test van de
bijdrage toetst nu de procentpunten.

## Herstel na review

**R1-F1. Aanname: de tekst bij een rij past altijd op één regel.** Tekst in een SVG breekt niet af. De aanname gold alleen voor de smalle
vorm in `winstschaal.tsx`. Een breed scherm zette jaren en getallen al op eigen regels. Beide vormen gebruiken nu hetzelfde blok van drie regels.

**R1-F2. Aanname: elk meegeteld jaar heeft een punt in de grafiek.** Een jaar met alleen een bovengrens telt mee zonder punt. De aanname
bepaalde in `kerncijfers.tsx` welke jaren open zijn, of dat alle jaren zijn en of de tegel ze noemt. Alle drie volgen nu uit de
meegetelde jaren. Daardoor noemt de tegel zo'n open jaar ook als "Per jaar" ontbreekt.

De proef draaide voor en na het herstel in de browser. De afwijkende gevallen zijn nagebootst op de cijfers van Ahold Delhaize.

| Geval | Voor | Na |
|---|---|---|
| Reeks 2021, 2023 en 2025, scherm van 320 px | Regel van 299 op 280 eenheden, afgekapt | Breedste regel 161 |
| Dezelfde reeks, 375 px | 287 op 293 | 156 |
| Open totaal, 2025 meer kas, 2024 alleen een bovengrens en open | 2024 niet als open jaar genoemd | "conclusie open in 2024" |
| Totaal minder kas, 2024 alleen een bovengrens en open | 2024 niet als open jaar genoemd | "conclusie open in 2024" |
| Kastegel van Ahold Delhaize, Disney, Netflix en Shell | | Tekst ongewijzigd |

De typecontrole slaagde. De backend is niet gewijzigd.

## Grenzen

- De laatste koers / winst van Ahold Delhaize is 14,6 op de koers van 24 december. De 14,5 in de spec hoort bij 23 december.
- Shell in Londen toont 10,9 in plaats van 11,0. Dat komt door de koers en wisselkoers van die notering.
- De tekst voor een specialist is niet apart bekeken. Die neemt het cijferpakket ongewijzigd over.
