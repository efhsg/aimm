# Stap 09 — Verslag van de bouw

## Resultaat

Bij reguliere ondernemingen staat in **Verdienkracht** onder **Van winst naar kas** de tabel
**Groei en herinvestering**: bruto kasinvesteringen, geschatte vervangingsbehoefte en verschil,
per jaar en gemiddeld over de volledige jaren binnen vijf of tien boekjaren. Open jaren noemen
hun reden. **Bekijk bedragen** toont per bedrag de publicatie, tabelregel, kolom, schaal,
voetnoot en berekening.

- **Normalisatie** leest de afschrijvingen: een directe XBRL-post of een tabel in een
  XBRL-tekstblok die aansluit op het gerapporteerde XBRL-totaal.
- **Analyse** bepaalt het verschil, de grenzen en de gemiddelden. Rapportage toont die uitkomst.
- `PUBLICATIEKEUZE` (75) en `ANALYSEVERSIE` (20) zijn verhoogd, zodat opgeslagen cijfers opnieuw
  worden berekend.

## Bewijs

Berekend met de opgeslagen leveringen, zonder bronvraag. Bedragen in miljoenen.

| Onderneming | Vergelijkbare afschrijvingen 2023 / 2024 / 2025 | Verschil 2023 / 2024 / 2025 | Gemiddeld verschil, vijf jaar |
|---|---:|---:|---:|
| Shell, USD | 18.367 / 17.702 / 16.918 | 4.626 / 1.899 / 2.029 | 3.252 (2022–2025) |
| Ahold Delhaize, EUR | 2.133 / 2.144 / 2.186 | 301 / 155 / 378 | 338 (2021–2025) |
| Apple, USD | hoogstens 8.500 / 8.200 / 8.000 | minstens 2.459 / 1.247 / 4.715 | — |

De jaarbedragen zijn gelijk aan die in de spec. Over alleen 2023–2025 is het gemiddelde verschil
2.851 bij Shell en 278 bij Ahold. Het scherm toont meer meetellende jaren en dus een ander gemiddelde.

- **Bestaande cijfers.** Bij alle 20 leveringen van `loop-65` veranderde geen bestaand bedrag, ook
  de vrije kasstroom niet. Er kwamen alleen velden bij.
- **Scherm.** Shell, Ahold, Apple, Nike, TotalEnergies en Airbus zijn bekeken met vijf en tien jaar,
  Shell en Apple ook op 380 pixels breed. Er waren geen fouten in de browserconsole.
- **Controles.** De architectuurcontrole vond geen schendingen, `opslagcontrole.sh` verwerkte 20 van
  de 20 leveringen en de TypeScript-controle was foutloos. `check.sh` is in deze stap niet gedraaid.
- **Test.** `test_afschrijvingen.py` bewaakt de twee stille fouten uit de spec: het verkeerde jaar en
  meegetelde bijzondere verliezen. Deze test is los uitgevoerd en slaagt.

## Wat open blijft

- **Niet beproefd:** Disney, Johnson & Johnson, Sanofi en Air Liquide. Hun leveringen ontbreken in de
  broncache.
- **Taal.** De tabellezer kent alleen Engelse woorden. Franse publicaties, zoals die van Air Liquide,
  geven daarom naar verwachting een open schatting. De controletabel voor Air Liquide in de
  praktijkproef wordt dan niet gehaald.
- **Shell 2019–2021.** In 2021 kan de leaselast bijzondere waardeverminderingen bevatten zonder
  gekoppeld bedrag. Voor 2019 en 2020 ontbreekt een bruikbare tabel.
- **Ahold 2020.** Er is geen leesbare tabel over de afschrijvingen.
- **TotalEnergies.** Geen tabelregel sluit aan op het gerapporteerde totaal.
- **Nike 2023–2026.** Alleen een gecombineerd totaal is gemeld. 2017–2022 geven een grens.
- **Airbus, Heineken, ASML en Alphabet.** De bruto kasinvesteringen staan niet volledig vast.
- **IFRS-begrip niet gebruikt.** `AdjustmentsForDepreciationAndAmortisationExpense` telt niet als
  directe bron. Shell (2021) en Airbus gebruiken het voor bedragen met bijzondere waardeverminderingen.

De testomgeving van deze worktree bevat de zes ondernemingen uit de schermproef.
