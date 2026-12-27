# Van bedrijfsresultaat naar groepswinst

## Resultaat

Op **Verdienkracht** staat bij een reguliere onderneming onder de groeikaart de kaart
“Waardoor verschilt de groepswinst van het bedrijfsresultaat?”. Zij toont begin- en eindjaar van de
groeikaart naast elkaar: bedrijfsresultaat, het saldo “Rente, deelnemingen en overig”, winstbelasting en
groepswinst. Eén zin noemt de grootste oorzaak van het verschil. Een aftrek is gearceerd en heeft een min.

- **Bekijk bedragen** toont alle jaren van de periode, met **Herkomst** per bedrag.
- De groeikaart verwijst naar de nieuwe kaart.
- **Bespreek**, het cijferpakket en de openingsvraag bevatten de bedragen als tekst, met jaar, eenheid en status.
- Bestaande leveringen tonen de kaart na herberekening, zonder nieuwe opvraag.

## Waar elke beslissing staat

| Beslissing | Plek |
|---|---|
| Welk belastingbedrag geldt en welke publicaties het bevestigen | [winstbelasting.py](../../../../backend/aimm/normalisatie/ondernemingen/winstbelasting.py), met de bestaande koppeltabellen |
| Teken, saldo, vergelijking en oorzaak | [winstbrug.py](../../../../backend/aimm/analyse/winstbrug.py) |
| Beeld en woorden | [winstbrug.tsx](../../../../frontend/app/verdienkracht/winstbrug.tsx) |

Het saldo blijft open als geen publicatie bedrijfsresultaat, belasting en groepswinst samen bevestigt.
Anders zou een herziening als “overig” meetellen. Er zijn geen regels per onderneming.

## Bewijs

Alle proeven gebruikten de gedeelde broncache, zonder bronvraag.

**Bedragen op het scherm.** In de testomgeving, vijf jaar tenzij anders vermeld; bedragen in miljoenen.
De bedragen zijn gelijk aan die in de spec.

| Onderneming | Jaren | Wat de kaart zegt |
|---|---|---|
| Shell | 2021, 2025 | Winst daalde terwijl het resultaat steeg, vooral door het lagere saldo (−5.372; belasting −2.438 USD) |
| Shell, tien jaar | 2019, 2025 | Winst steeg minder, vooral door de hogere belasting |
| Alphabet | 2021, 2025 | Winst steeg meer, door het hogere saldo |
| ASML | 2021, 2025 | Winst steeg minder, door de hogere belasting (−1.098,6; saldo +166,9 EUR) |
| Ahold Delhaize | 2021, 2025 | Winst steeg minder, vooral door het lagere saldo |
| TotalEnergies | 2021, 2025 | Winst daalde meer, door het lagere saldo |
| Sligro | 2021, 2024 | Winst steeg minder, door het lagere saldo |
| Disney | 2022, 2026 | Vergelijking open door een andere winstbasis; belastingbate 2025 +1.428 USD; 52 tegenover 53 weken vermeld |
| Micron | 2022, 2026 | 2022 volledig; saldo en groepswinst 2023–2026 open met de bestaande reden |
| Bank of America | – | Geen kaart |

Bij Ahold Delhaize 2025 noemt **Herkomst** `ifrs-full:IncomeTaxExpenseContinuingOperations`,
EUR 649.000.000, met publicatie en datum. In het pakket van Shell staat de belasting over 2025 als
−11.637 miljoen USD. Op een telefoonbreedte van 390 pixels schuift de pagina niet zijwaarts
(Shell, ASML, Disney en Micron).

**Controlejaren vóór 2021.** Uitkomst van de analyse, in miljoenen; de belasting staat als bijdrage aan
de winst, dus met het omgekeerde teken van het verslag. Belasting en groepswinst zijn gelijk aan de
opgegeven controlebedragen, behalve bij Sligro.

| Onderneming, 2020 | Resultaat | Saldo | Belasting | Groepswinst |
|---|---:|---:|---:|---:|
| Shell, USD | −25.530 | −1.437 | +5.433 (bate) | −21.534 |
| TotalEnergies, USD | −5.584 | −1.434 | −318 | −7.336 |
| Ahold Delhaize, EUR | 2.191 | −463 | −331 | 1.397 |
| ASML, EUR | 4.243,8 | +53,7 | −600,7 | 3.696,8 |
| Alphabet, USD | 41.224 | +6.858 | −7.813 | 40.269 |
| Sligro, EUR | open | open | open | open |

Bij Sligro ontbreekt boekjaar 2020 al in de jaarcijfers van AIMM. De controlebedragen −8 en −70 staan
daarom niet op de kaart. De kaart meldt de reden; de oorzaak daarvan is hier niet onderzocht.

**Optelling.** Voor de nieuwste levering van elke reguliere onderneming in het register tellen in elk
volledig jaar de drie bijdragen exact op tot de groepswinst (131 boekjaren).

**Bestaande cijfers.** De versie op `df6176e` en deze versie geven dezelfde genormaliseerde gegevens en
analyse, op de nieuwe velden en versienummers na. Dat geldt voor de twintig leveringen van de
standaardlijst (`sh scripts/vergelijk.sh df6176e`) en apart voor Netflix, Disney, Micron en Sligro.
De vergelijking betreft de gegevens; de overige kaarten zijn niet beeld voor beeld vergeleken.

**Melding na verversen (R1-F1).** De vergelijking na **Opnieuw ophalen** gebruikt een eigen lijst van maten in
`uitkomsten()`. De foute aanname was dat groepswinst en marge samen elke wijziging op de nieuwe kaart dekken. Een
verschuiving tussen belasting en overig laat beide gelijk, terwijl de oorzaak kan omslaan. De aanname werkte alleen
in die lijst; het gesprek en het cijferpakket gebruiken de winstbrug al rechtstreeks. De lijst neemt nu belasting en saldo per boekjaar
over uit `bijdragen()` in `winstbrug.tsx`, met de tekst van de kaart. De berekeningen zijn niet gewijzigd.

Proef in de testomgeving op Ahold Delhaize, met een in de browser nagebootste verversing zonder bronvraag. De
gewijzigde uitkomst komt uit de echte analyse, met alleen het genormaliseerde belastingbedrag aangepast.

| Verversing | Melding | Oorzaakzin |
|---|---|---|
| Gelijke uitkomst | “uitkomsten ongewijzigd” | blijft “vooral door het lagere saldo …” |
| Belasting 2025 van 649 naar 849 miljoen EUR, groepswinst gelijk | 2 gewijzigd: belasting −649 → −849, saldo −629 → −429 | wordt “door de hogere belasting” |
| Belasting 2024 van 481 naar 481,1 miljoen EUR | alleen 2024 gewijzigd, twee uitkomsten | blijft gelijk |

De laatste regel toont dat een extra decimaal in één jaar andere jaren niet als gewijzigd meldt.

**Test.** Eén nieuwe test, [test_winstbrug.py](../../../../backend/tests/test_winstbrug.py), bewaakt dat een
niet samen bevestigd saldo openblijft en dat een bate optelt. Zonder die regel faalt hij.

## Resterende risico's

- **Herzien belastingbedrag.** De broncache bevat geen jaar met twee verschillende belastingbedragen. Alleen
  de test dekt een herziening, geen echte publicatie.
- **Twee valuta's in één vergelijking.** Ook dit komt in de beproefde leveringen niet voor. De code laat de
  vergelijking dan open en zet de andere valuta alleen in tekst.
- **Verschillend vastgesteld resultaat.** Is het bedrijfsresultaat in het ene jaar gerapporteerd en in het
  andere afgeleid, dan kan een deel van het saldo daaruit komen. De kaart meldt dit dan als beperkt
  vergelijkbaar. Ook dit geval kwam in de beproefde leveringen niet voor.

Er is geen strijdigheid met de architectuur gevonden.
