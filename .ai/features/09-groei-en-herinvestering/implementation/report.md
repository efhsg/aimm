# Stap 09 — Verslag van de bouw

## Resultaat

Bij reguliere ondernemingen staat in **Verdienkracht** onder **Van winst naar kas** de tabel
**Groei en herinvestering**: bruto kasinvesteringen, geschatte vervangingsbehoefte en verschil,
per jaar en gemiddeld over de volledige jaren binnen vijf of tien boekjaren. Open jaren noemen
hun reden. **Bekijk bedragen** toont per bedrag de publicatie, tabelregel, kolom, schaal,
voetnoot en berekening. Een bedrag dat op tabeltekst rust, heet in de tabel en onder **Bekijk bedragen**
**afgeleid uit tabel**, ook in het verschil en het gemiddelde.

- **Normalisatie** neemt een passende directe XBRL-post, of een Engelse of Franse tabel uit een
  XBRL-tekstblok die zelf boekjaar, groepstotaal en betekenis bewijst en sluit. Zij bepaalt ook de status
  “afgeleid uit tabel”. Alleen `ondernemingen/afschrijvingen.py` gebruikt de tabellezer.
- **Analyse** bepaalt het verschil, de grenzen en de gemiddelden. Rapportage toont die uitkomst.
- `PUBLICATIEKEUZE` (79) en `ANALYSEVERSIE` (21) zijn verhoogd, zodat opgeslagen cijfers opnieuw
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
- **Scherm (na het derde herstel; het vierde wijzigde scherm noch bedragen).** Shell, Ahold, Apple, Nike, TotalEnergies en Airbus zijn bekeken met vijf
  en tien jaar, Shell en Apple ook op 380 pixels breed. Shell 2022–2025 en Ahold 2021–2025 tonen “afgeleid uit
  tabel”, Apple en Nike niet. Er waren geen fouten in de browserconsole.
- **Controles.** De architectuurcontrole vond geen schendingen en `opslagcontrole.sh` verwerkte 20 van
  de 20 leveringen. `check.sh` is in deze stap niet gedraaid.
- **Test.** `test_afschrijvingen.py` bevat twee tests met de kleinste varianten uit de vier reviews. Beide slagen.

## Herstel na vier reviews

De gedeelde fout: herkenbare woorden en een sluitende som golden als bewijs voor de betekenis, en wat de lezer niet
herkende viel stil weg. Herkenning is vervangen door twee poorten. Wat een poort niet doorlaat, blijft zichtbaar
als bekend bedrag dat niet meetelt, met de kop, het merk of de tegenspraak als reden.

1. **Merken.** De lezer haalt elk voetnootmerk eerst uit alle cellen, ook achter een bedrag of in een eigen cel.
   Een merk telt alleen als het zeker bij één bedrag en één jaar hoort. Een onleesbare rij blijft een regel en
   verdwijnt nooit als tussenkop.
2. **Koppen.** Na jaar, datum, valuta en schaal blijft niets over of precies een volledige formulering. Die staan
   per taal op één plek in `TALEN`. De lijst met losse neutrale woorden is weg. Noemt een kop bijzondere
   verliezen, dan is een bewezen correctie nodig.

| Bevinding | Proef met 91 afschrijvingen en 30 leaselast |
|---|---|
| R1-F1, R2-F1, R3-F1 | Extra nettoregel van 9: 61. Nettoregel van 8, “Write-backs”, naamloze rij of los tweede verlies: open. Verlies als “10[A]”: 61 als de voetnoot het bedrag alleen verdeelt, anders open. |
| R1-F2, R2-F2, R3-F2 | Gebouwen 30, voertuigen 25, totaal 55: 36. “Buildings” of “Depreciation including impairment losses” boven, naast of tussen de regels: open. |
| R1-F3, R2-F3, R3-F3 | Merk bij 2025, ook als “2025 / [A] / 2024” in eigen cellen, met een verlies van 5: 66 in 2025, en 2024 blijft 79. Merk bij de eenheid, los in een rij of achter een regel met twee jaren: open. |
| R1-F4, R2-F4, R3-F4 | Een passende directe post gaat voor. Een mutatiestaat die haar tegenspreekt, laat het bedrag open. De subsidieafleiding is verwijderd. |

- **R4-F1, dezelfde voetnoot bij twee jaren.** Staat een merk op meer dan één plaats in de tabel, dan is niet
  bewezen bij welk bedrag of jaar de correctie hoort. “30 [A]” en “25 [A]”, of het merk bij beide jaarkoppen, met één
  verlies van 5 laat beide jaren open. Eén merk bij 2025 geeft nog steeds 66. Een voetnoot die het gedrukte bedrag
  alleen verdeelt en daarop sluit, verandert niets en blijft geldig.
- **R4-F3, afgewezen bedragen.** Een afgewezen uitsplitsing geeft het gelezen totaal en zijn onderdelen mee als
  bedragen die niet meetellen. Bij een onverklaard merk achter 10 blijven 100, 10, 1 en 30 zichtbaar, met de reden.
- **Shell.** Een eenjarige tabel met Shells bedragen voor 2025 en “3,175 [B]” geeft 16.918, ook met een nettoregel
  van 3.133. Zonder voetnoot [B], of als haar bedragen niet optellen, blijft het jaar open. De echte tabel van 2024
  geeft 22.703 vóór leaseaftrek, ook met “Reversals”.
- **Kaspost.** `AdjustmentsForDepreciationAndAmortisationExpense` telt alleen als de publicatie
  waardeverminderingen apart meldt. Shell (2021) en Airbus gebruiken haar voor bedragen met waardeverminderingen.
- **Behouden.** Bij alle 20 leveringen zijn alle bedragen gelijk gebleven. Alleen Shell 2021, dat al open was, toont
  weer de concrete reden met de bekende leaselast van 4.216.
- **Frans op echte tekst.** De Franse en Engelse tekstblokken van TotalEnergies (2023–2025) geven dezelfde
  bedragen. Voor deze proef is alleen de eenheid vervangen (“dollars” en “M$” door miljoenen
  euro), omdat die geen eenduidige valuta noemt.

## Wat open blijft

- **Niet beproefd:** Disney, Johnson & Johnson, Sanofi en Air Liquide. Hun leveringen ontbreken in de
  broncache.
- **Air Liquide.** Verwacht open: volgens het [onderzoek](../../../../docs/onderzoek/groei-en-herinvestering.md)
  verrekent de directe post vrijgevallen subsidies en de mutatiestaat niet. AIMM kiest dan geen van beide. Het
  gemiddelde verschil van 1.143,5 is een controlewaarde uit het onderzoek en is niet bevestigd.
- **R4-F2, titel boven de afschrijvingstabel.** Bekende beperking. Een onverklaarde titel, zoals “Buildings”, sluit
  de leaselast uit maar niet de afschrijvingen. Daar moet het bedrag, bij “of which” het tabeltotaal zelf en anders de
  som met de onderdelen, aansluiten op het XBRL-totaal van de groep. In een nagebouwde tabel met die titel en exact het
  groepstotaal rekent AIMM dus door (61). In de 20 leveringen is zo'n tabel niet aangetroffen. Een algemene weigering
  sluit ook gewone koppen uit, zoals “Revenue:” bij Shell. Het bedrag heet zichtbaar “afgeleid uit tabel”.
- **Strenge koppen.** Een publicatie met een andere kop dan de vaste formuleringen blijft open, ook als het bedrag klopt.
- **Taal.** Alleen Engels en Frans. Tabellen in andere talen blijven open.
- **Shell 2019–2021.** Voor 2021 noemt geen publicatie een leaselast zonder mogelijke waardeverminderingen. Voor 2019 en 2020 ontbreekt een bruikbare tabel.
- **Ahold 2020.** Er is geen leesbare tabel over de afschrijvingen.
- **TotalEnergies.** Geen tabelregel sluit aan op het gerapporteerde totaal.
- **Nike 2023–2026.** Alleen een gecombineerd totaal is gemeld. 2017–2022 geven een grens.
- **Airbus, Heineken, ASML en Alphabet.** De bruto kasinvesteringen staan niet volledig vast.
