# Bouwverslag · Dekt de kas wat binnen een jaar vervalt?

## Resultaat

De kaart **Kan het bedrijf een klap aan?**, het cijferpakket, het gesprek en Prijs gebruiken dezelfde nieuwe grenzen.
Bedragen in miljoenen, over 2025:

| Onderneming | Kas | Binnen een jaar | Totaal, ook later | Oordeel |
|---|---:|---:|---:|---|
| Shell, USD | 30.216 | 9.128–13.799 | 75.643–84.777 | overschot, 2,19 tot 3,31 keer |
| Heineken, EUR | 4.773 | 3.088–3.708 | 19.279–20.007 | overschot, 1,29 tot 1,55 keer |
| Genuine Parts, USD | hoogstens 477 | 1.692–3.593 | 6.930–9.555 | tekort, hoogstens 0,28 keer |
| Ahold Delhaize, EUR | 3.605 | hoogstens 4.397 | 4.577–19.707 | onzeker, minstens 0,82 keer |

Eerdere jaren: Shell heeft over 2020–2024 een overschot, Ahold Delhaize over 2020 (1,02) en 2024 (1,15). Genuine Parts heeft
over 2019 en 2024 een tekort en is over 2020–2023 onzeker, met 1,69 keer als hoogste dekking in 2023. LVMH 2020 blijft 12.801–24.597, onzeker.

## Waar de beslissingen staan

| Beslissing | Plaats |
|---|---|
| Welk begrip onder welke regel valt | `handels_en_overige_schulden` in `ifrs.json`, `kas_met_geblokkeerd` in `us-gaap.json` |
| Hoe een post meetelt, en de grenzen | `met_handel` en `band` in `ondernemingen/verplichtingen.py` |
| Welke rentelast begrenst, en het kasmaximum | `_hoogste_rentelast` en `_kas` in `ondernemingen/weerbaarheid.py` |
| Dekking en oordeel | `_kasdekking` in `analyse/weerbaarheid.py` |
| Toelichting voor kaart, Herkomst en Prijs | `analyse/weerbaarheidscijfers.py`; `balansregels` ook via `waarderingsbasis.py` |

`PUBLICATIEKEUZE` is 170 en `ANALYSEVERSIE` 60. AIMM rekent opgeslagen aandelen daardoor zelf opnieuw door, zonder bronvraag.

Keuzes binnen de regels:

- Meldt een ander verslag voor dezelfde datum wel een eigen kasbedrag, dan gaat dat voor het maximum.
- Een uitsplitsing van handels- en overige schulden gaat altijd voor de rentegrens, ook als zij de bovengrens niet verlaagt.
  Alleen de rest van de post valt dan onder de rentelast. In de broncache komt zo'n uitsplitsing niet voor.
- Noemt een rekenrelatie een lening of lease in de post zonder bedrag, dan telt de hele post, net als bij een smaller anker.

## Verschillen met de spec

- **Sligro 2019 en 2021 veranderen ook.** De spec noemt alleen Shell, Heineken en Ahold Delhaize. Sligro verankert zijn overlopende
  posten in die jaren alleen aan handels- en overige schulden en meldt totale financieringslasten van 7. De bovengrens gaat van 202 naar 125
  en van 102 naar 28. Het oordeel blijft tekort. De regel gaat volgens de spec voor.
- **Genuine Parts 2019 en 2020** kregen ook een kasmaximum. De spec noemt die jaren niet.
- **Shell meldt geen leasebedrag in XBRL.** Zonder extra bewijs verscheen de gevraagde vermelding over leases in de leningen niet. Shell
  labelt vanaf het verslag over 2022 wel een toelichting op leases (`ifrs-full:DisclosureOfLeasesExplanatory`). Dat die toelichting bestaat, telt nu als
  bewijs dat er op de verslagdatum leases zijn, niet op eerdere balansdatums in hetzelfde verslag. AIMM leest haar tekst daarvoor niet en neemt er geen bedrag uit. De vermelding staat bij 2022–2025; over 2020 en 2021
  ontbreekt het bewijs. Bij de andere negen IFRS-ondernemingen verandert hierdoor niets.

## Bewijs

- **Bedragen.** Alle 33 noteringen uit de vaste lijst en het register, zonder netwerk, vergeleken met de code van vóór de bouw. Weerbaarheid verandert alleen bij
  Shell, Heineken, Ahold Delhaize, Genuine Parts en Sligro. Alle andere onderdelen van Verdienkracht zijn overal gelijk, net als rente en rentedekking.
  De vergelijking liep in delen. Na de laatste regel, over de leasetoelichting, zijn alleen de tien IFRS-ondernemingen opnieuw gedraaid.
- **Scherm**, in de testomgeving. Shell en Genuine Parts op 1100 pixels en Genuine Parts op 375 pixels, zonder zijwaarts schuiven of fouten in de browser.
  *Hoogstens* staat voluit bij de kas en de dekking. Herkomst van Shell toont 57.770 en dat daarvan hoogstens 4.671 meetelt.
- **Prijs.** Shell toont hoogstens 84.777 met de aanname bij de startschuld en in de jaarcijfers. Genuine Parts toont *hoogstens 477*; de startkas is leeg.
- **Cijferpakket.** De aanname bij Shell en het kasmaximum bij Genuine Parts staan erin.
- **Tests.** Twee kleine tests in `test_weerbaarheid.py`: de rentegrens met haar uitzonderingen, waaronder het bedachte geval van punt 7, en het
  kasmaximum dat nooit een overschot geeft. `check.sh` en `architectuur.sh` zijn groen.

## Herstel na de review

| Bevinding | Onjuiste aanname | Waar zij besliste | Herstel |
|---|---|---|---|
| R1-F1 | De rentelast die de bovengrens bepaalt, is altijd het volledige bedrag | De zin bij de post in Herkomst, ook als de post onder de rentelast blijft, en de aanname op de kaart, in het cijferpakket, het gesprek en op Prijs | Analyse gebruikt overal de grens die de rente zelf al heeft (`_rentegrens`). `balansregels` leest de aanname per jaar in plaats van haar opnieuw te kiezen |
| R1-F2 | Een leasetoelichting geldt voor elke balans in het verslag | Het leasebewijs, en daarmee de zin over leases in de leningen en een bovengrens die openvalt | Normalisatie legt de verslagdatums met een gelabelde toelichting vast (`leasedatums`). Alleen een balans op zo'n datum krijgt dit bewijs, ook als een later verslag haar levert. Leasebedragen tellen zoals eerder per balansdatum |

Proef op de broncache:

- **Sligro 2019 en 2021:** Herkomst noemt "de rentelast van dit boekjaar, hoogstens 7 miljoen EUR". De aanname noemt "het maximum van de rentelast". De grenzen zijn gelijk gebleven.
- **Shell:** de leasevermelding staat bij 2022–2025 en de bedragen zijn gelijk.
- **Vergelijkende balans:** in het verslag van Shell over 2022 krijgt de balans van 31 december 2021 geen leasebewijs meer. Met de eerdere koppeling kreeg zij dat wel.
- **Heineken en Ahold Delhaize:** bedragen, oordelen en leasevermelding zijn gelijk. De andere IFRS-ondernemingen zijn niet opnieuw gedraaid: daar
  veranderde ook het ruimere leasebewijs eerder niets.
- Het scherm is na dit herstel niet opnieuw bekeken. Alleen teksten uit Analyse zijn gewijzigd.

## Grenzen

- De zin in Herkomst bij het bedachte geval van punt 7 is niet op het scherm bekeken: geen onderneming in de broncache heeft die opbouw. De test dekt het bedrag.
- De uitkomsten van Prijs zijn niet naast die van vóór de bouw gelegd. De code voor koers, waardering en prijsgrenzen is niet gewijzigd en haar invoer
  uit Verdienkracht is gelijk, behalve de startkas bij een kasmaximum. Die was al leeg.
- De rentelast als grens blijft een aanname van AIMM. Leveranciersfinanciering staat alleen als tekst in de verslagen en telt niet mee.
