# Stap 09 — Verslag van de bouw

## Resultaat

Bij reguliere ondernemingen staat in **Verdienkracht** onder **Van winst naar kas** de tabel
**Groei en herinvestering**: bruto kasinvesteringen, geschatte vervangingsbehoefte en verschil,
per jaar en gemiddeld over de volledige jaren binnen vijf of tien boekjaren. Open jaren noemen
hun reden. **Bekijk bedragen** toont per bedrag de publicatie, tabelregel, kolom, schaal,
voetnoot en berekening.

- **Normalisatie** neemt een passende directe XBRL-post, of een Engelse of Franse tabel uit een
  XBRL-tekstblok die zelf boekjaar, groepstotaal en betekenis bewijst en sluit.
- **Analyse** bepaalt het verschil, de grenzen en de gemiddelden. Rapportage toont die uitkomst.
- `PUBLICATIEKEUZE` (76) en `ANALYSEVERSIE` (20) zijn verhoogd, zodat opgeslagen cijfers opnieuw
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
- **Scherm (vóór het herstel; het scherm is daarna niet gewijzigd).** Shell, Ahold, Apple, Nike, TotalEnergies en Airbus zijn bekeken met vijf en tien jaar,
  Shell en Apple ook op 380 pixels breed. Er waren geen fouten in de browserconsole.
- **Controles.** De architectuurcontrole vond geen schendingen en `opslagcontrole.sh` verwerkte 20 van
  de 20 leveringen. `check.sh` is in deze stap niet gedraaid.
- **Test.** `test_afschrijvingen.py` bevat twee tests voor de leesfouten hieronder. Beide slagen.

## Herstel van R1-F1 t/m R1-F4

De gedeelde fout: een herkenbaar label of een eerste kolom gold als bewijs voor de betekenis van een
bedrag. Nu moet de tabel die betekenis zelf aantonen. Anders blijft alleen het afhankelijke bedrag open.

| Bevinding | Nu | Proef |
|---|---|---|
| R1-F1 | Ook een kale “Reversals” telt als onderdeel. De opsomming eindigt alleen bij een herkende andere post, zoals rente of belasting, of bij het einde van de tabel. | Shells echte tabel voor 2024 geeft 22.703, ook met “Reversals”. Met “Write-backs” of “Other items” blijft het bedrag open. |
| R1-F2 | Kolommen zonder eigen kop rechts van een jaar horen bij dat jaar. Alleen een sluitend totaal of een kolom zonder deelnaam is een groepsbedrag. | Gebouwen 30, voertuigen 25, totaal 55: aftrek 55. Zonder kolom Total blijft het open. |
| R1-F3 | Een voetnoot telt alleen bij het jaar van haar bedrag. Bij een regel met meer jaren en één merk achter de tekst blijven die jaren open. | Leaselasten 30 en 25 met één voetnoot: beide jaren open. In een tabel met één jaar telt de voetnoot mee. |
| R1-F4 | Directe posten voor afschrijvingen en leaselast gaan voor. Franse tabellen en mutatiestaten worden gelezen. | De totalen van Air Liquide 2024 in een nagebouwde Franse staat geven 2.274,3. |

- **Directe post.** Hij telt niet als hij gelijk is aan het totaal met waardeverminderingen. De kasstroompost
  `AdjustmentsForDepreciationAndAmortisationExpense` telt alleen als de publicatie waardeverminderingen
  apart meldt. Shell (2021) en Airbus gebruiken haar voor bedragen met waardeverminderingen.
- **Mutatiestaat.** Hij telt alleen met een eigen kolom voor waardeverminderingen, een eigen regel voor
  gebruiksrechten en optellingen die in elke richting sluiten. Wijkt een directe post af, dan gaat de
  bruto last uit de staat voor. De directe post blijft zichtbaar als bedrag dat niet meetelt.
- **Behouden.** Bij alle 20 leveringen zijn alle bedragen en redenen van vóór het herstel gelijk gebleven,
  ook de kasstromen.
- **Frans op echte tekst.** De Franse en Engelse tekstblokken van TotalEnergies (2023–2025) geven dezelfde
  bedragen. Voor deze proef is alleen “dollars” door “euros” vervangen, omdat “dollars” geen eenduidige
  valuta noemt.

## Wat open blijft

- **Niet beproefd:** Disney, Johnson & Johnson, Sanofi en Air Liquide. Hun leveringen ontbreken in de
  broncache.
- **Air Liquide.** De opbouw van de echte tabellen en hun XBRL-begrip zijn niet gezien. De proef gebruikt de
  kolomnaam en totalen uit het [onderzoek](../../../../docs/onderzoek/groei-en-herinvestering.md); de rest is
  nagebouwd. Het gemiddelde verschil van 1.143,5 is dus niet bevestigd op de publicatie. Wijkt de opbouw af,
  dan blijft de schatting open.
- **Taal.** Alleen Engels en Frans. Tabellen in andere talen blijven open.
- **Shell 2019–2021.** In 2021 kan de leaselast bijzondere waardeverminderingen bevatten zonder
  gekoppeld bedrag. Voor 2019 en 2020 ontbreekt een bruikbare tabel.
- **Ahold 2020.** Er is geen leesbare tabel over de afschrijvingen.
- **TotalEnergies.** Geen tabelregel sluit aan op het gerapporteerde totaal.
- **Nike 2023–2026.** Alleen een gecombineerd totaal is gemeld. 2017–2022 geven een grens.
- **Airbus, Heineken, ASML en Alphabet.** De bruto kasinvesteringen staan niet volledig vast.
