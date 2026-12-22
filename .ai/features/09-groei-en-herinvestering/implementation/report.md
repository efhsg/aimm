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
- `PUBLICATIEKEUZE` (77) en `ANALYSEVERSIE` (20) zijn verhoogd, zodat opgeslagen cijfers opnieuw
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
- **Test.** `test_afschrijvingen.py` bevat twee tests met de varianten uit beide reviews. Beide slagen.

## Herstel na beide reviews

De gedeelde fout: de lezer liet tabelcontext die hij niet gebruikte stil vallen en rekende door. Nu geldt op
alle routes één regel. Elke kopcel, elk voetnootmerk en elke onderdeelregel die een bedrag raakt, is
verklaard, of dat bedrag blijft open met de reden.

| Bevinding | Regel | Proef met 91 afschrijvingen en 30 leaselast |
|---|---|---|
| R1-F1, R2-F1 | Een onderdeel gelijk aan de som van zijn buren is een subtotaal en telt niet opnieuw mee. Een onbekende of niet sluitende regel laat het bedrag open. | Extra nettoregel van 9: 61. Nettoregel van 8, “Write-backs” of een los tweede verlies: open. |
| R1-F2, R2-F2 | Alle koplagen, titels en tussenkoppen blijven bewaard. Een woord dat een deel kan noemen, sluit het groepsbedrag uit. | Gebouwen 30, voertuigen 25, totaal 55: 36. Alleen “Buildings” boven de jaren, ernaast of als titel: open. |
| R1-F3, R2-F3 | Een merk telt alleen in het jaar waar het bij staat. Elk ander merk laat het bedrag open. | Merk bij 2025 met een verlies van 5: 66 in 2025, en 2024 blijft ongewijzigd. Merk bij de eenheid of achter een regel met twee jaren: open. |
| R1-F4, R2-F4 | De directe post gaat per bedrag voor. De mutatiestaat vult alleen aan wat ontbreekt. | Zie hieronder. |

- **Shell op echte tabellen.** 2024 geeft 22.703 vóór leaseaftrek, ook met “Reversals”. Een toegevoegde
  nettoregel van 3.133 laat 2025 op 16.918. Shells voetnoten bij de onderdelen verdelen alleen het bedrag
  zelf; AIMM controleert dat aan de som.
- **Directe post en mutatiestaat.** Bij gelijke bedragen telt de directe post. Bij een verschil blijft het
  bedrag open, tenzij de toelichting een bedrag aan subsidies noemt dat het verschil precies verklaart. Pas
  dan is bewezen dat groep en activa gelijk zijn en alleen de grondslag verschilt. In de nagebouwde Franse
  proef geeft 2.480 naast 2.514 met 34 subsidies en een directe leaselast van 240 een uitkomst van 2.274.
  Zonder die 34, met een ander subsidiebedrag of met een afwijkende leaselast blijft de uitkomst open.
- **Kaspost.** `AdjustmentsForDepreciationAndAmortisationExpense` telt alleen als de publicatie
  waardeverminderingen apart meldt. Shell (2021) en Airbus gebruiken haar voor bedragen met waardeverminderingen.
- **Behouden.** Bij alle 20 leveringen zijn alle bedragen gelijk gebleven, ook de kasstromen. Alleen de
  reden bij Shell 2021 is anders; dat jaar was al open.
- **Frans op echte tekst.** De Franse en Engelse tekstblokken van TotalEnergies (2023–2025) geven dezelfde
  bedragen. Voor deze proef is alleen “dollars” door “euros” vervangen, omdat “dollars” geen eenduidige
  valuta noemt.

## Wat open blijft

- **Niet beproefd:** Disney, Johnson & Johnson, Sanofi en Air Liquide. Hun leveringen ontbreken in de
  broncache.
- **Air Liquide.** Verwacht open. Het [onderzoek](../../../../docs/onderzoek/groei-en-herinvestering.md) meldt
  dat noot 4.5 vrijgevallen subsidies verrekent, maar noemt het bedrag niet. Zonder dat bedrag in de publicatie
  is de bruto grondslag niet bewezen. Ook de opbouw van de echte tabellen is niet gezien. Het gemiddelde
  verschil van 1.143,5 is dus niet bevestigd.
- **Strenge koppen.** Een publicatie met een onbekend woord in een kop blijft open, ook als het bedrag klopt.
- **Taal.** Alleen Engels en Frans. Tabellen in andere talen blijven open.
- **Shell 2019–2021.** Voor 2021 noemt geen publicatie een leaselast zonder mogelijke waardeverminderingen. Voor 2019 en 2020 ontbreekt een bruikbare tabel.
- **Ahold 2020.** Er is geen leesbare tabel over de afschrijvingen.
- **TotalEnergies.** Geen tabelregel sluit aan op het gerapporteerde totaal.
- **Nike 2023–2026.** Alleen een gecombineerd totaal is gemeld. 2017–2022 geven een grens.
- **Airbus, Heineken, ASML en Alphabet.** De bruto kasinvesteringen staan niet volledig vast.
