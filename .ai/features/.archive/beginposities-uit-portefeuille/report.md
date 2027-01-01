# Verslag beginposities uit een portefeuilleoverzicht

## Resultaat

**CSV importeren** leest één portefeuilleoverzicht van DEGIRO of ING, los of samen met de gewone exports. Per aandeel staat er een beginpositie met datum,
dat de stand aansluit op de boekingen, of wat niet is overgenomen. Bij DEGIRO vult de belegger de dag eenmaal in, ING noemt haar zelf.

## Keuzes

- **Normalisatie** leest posities: [degiro.py](../../../../backend/aimm/normalisatie/lezers/degiro.py) en [ing.py](../../../../backend/aimm/normalisatie/lezers/ing.py). Koers en waarde gaan niet mee.
  Van ING wordt alleen de tabel gelezen, niet de persoonlijke regels erboven. Het rekeningnummer is dus ook geen rekeningkenmerk; de belegger bevestigt de rekening.
- **Analyse beslist** in `_met_beginstand` ([bronimport.py](../../../../backend/aimm/analyse/bronimport.py)). Zij beoordeelt eerst de transacties zonder het overzicht.
  Komen de boekingen dan al op de stand uit, ook door aankopen uit dezelfde import, dan blijft de historie gelden. Anders volgt een beginpositie via de bestaande regel voor handmatige beginposities.
- **Geen onterechte nul.** Een onleesbaar of dubbel genoemd aantal laat de stand open. Transacties van dat aandeel wachten, tenzij een boeking tot en met de begindag of een beginpositie de stand bewijst.
- **Niet overgenomen standen** worden niet bewaard. Bevestigen vraagt er een vinkje voor; opnieuw aanbieden kan altijd.
- Een handmatige beginpositie in dezelfde import gaat voor het overzicht.
- Twee beginbestanden, een ontbrekende dag of een dag na de peildatum of vandaag houden de import tegen bij Bestanden.

## Bewijs van de eerste bouw

Backendversies: `cd backend; sha256sum aimm/analyse/{__init__,bronimport}.py aimm/app.py aimm/normalisatie/{__init__,lezers/{degiro,ing}}.py | sha256sum`.
De proeven in dit deel zijn op `b584d5212b0d375b`. Daarna wijzigde alleen de tekst bij een al bestaande latere beginpositie (`43eb2e8f2ca43cd7`).

**Echte overzichten, door de monitor** via `controleer_import` en `bevestig_import`, teruggedraaid. Alle zes overzichten van eind 2024, 2025 en 2026 gaven per ISIN exact de juiste aantallen in voorstel en opslag.
Samen met de drie DEGIRO- of zes ING-exports klopten alle bewezen standen van eind 2025 en 2026, in beide volgordes. Alleen verwachte overboekingen bleven onzeker. Herimport gaf nul nieuwe boekingen. Dit is geen browserproef.

**Browser, fictieve boekingen**, Chromium op de eigen testomgeving:

| Proef | Uitkomst |
|---|---|
| Acceptatie 1, DEGIRO: ASML 5, Ahold 3, Shell 10 en een kasregel, met verkoop van 2 ASML in 2025 | Zonder dag, en met peildatum 30 juni 2024, gaat de import niet verder. Daarna begin 5 en 3, eind 2025 3 en 3. Shell sluit aan |
| Na opslag | 3, 3 en 10 stuks. Shell heeft één boeking en is in bezit vanaf 1 maart 2024. Elke beginpositie noemt bestand en regel |
| Herimport | Drie keer “sluit aan”, geen nieuwe gegevens |
| Acceptatie 2, ING op 390 px: `1.250` en een gelijknamige regel met streepjes | Eén beginpositie van 1.250 op 31 december 2024. Niets schuift zijwaarts. Na annuleren bestaat er geen ING-rekening |
| Na opslag opnieuw, met `1.300` | 1.250 blijft staan; het scherm noemt beide aantallen |

Geen van beide proeven opende vanzelf transacties.

**In Analyse nagerekend:** `1.500` bij DEGIRO (de waarde van de positie beslist, anders open), dubbel ISIN, fout ISIN, aandeel zonder notering, een latere beginpositie, een afwijkende historie en handmatige invoer ernaast. Het oordeel over `1.500` is bij het herstel strenger geworden.
Dit vond de verkeerde datum bij een latere beginpositie; die is hersteld en opnieuw getoetst.

`test_bronimport.py`, `test_bezit.py` en `test_aandelen.py` slagen (17), net als de typecontrole en de architectuurcontrole. De volledige testreeks is niet gedraaid.
Er zijn twee tests bij: voor een dubbele of onterechte beginstand, en voor het ING-recht en de persoonlijke kopgegevens.

## Herstel van R1-F1 tot en met R1-F5

Bij F1, F2 en F3 was de aanname dezelfde: **een aanwezig of gelijk getal bewijst de stand.** Bij F4 en F5 nam een andere module dan de eigenaar de beslissing.

| Aanname | Waar zij besliste | Wat er nu geldt |
|---|---|---|
| **F1.** Elke stukkenboeking bewijst ook de stand ervóór | De bescherming bij een onduidelijke stand, en de tekst “Volgens je boekingen waren het er toen …”. Ook een geweigerde handmatige beginpositie schakelde de bescherming uit | `_bewijst` in Analyse: alleen een boeking tot en met de begindag of een beginpositie telt. Anders blijft de stand open en is de beginpositie op te geven |
| **F2.** Een eenduidig geschreven aantal klopt | `_stukken` bij DEGIRO keek alleen bij `1.500` naar de waarde, en viel zonder passende waarde terug op het aantal | Aantal maal slotkoers moet altijd op de lokale waarde uitkomen, binnen de afronding. De eurowaarde telt niet mee, want een andere valuta vraagt een wisselkoers. Ontbreekt koers of waarde, dan is er geen tegenspraak |
| **F3.** Gelijke boekingen sluiten aan, ook met een open mutatie | De vergelijking en de tekst bij een afwijkende stand | `stand_op_dag` beoordeelt de open regels mee, zoals bij de eindstand. Staat er nog een open, dan blijven historie en vraag staan en komt er geen beginpositie bij. Een regel die al in een beginpositie zit, telt niet als open |
| **F4.** De applicatie koos de datum | `app.py` | `begindag` in Analyse bepaalt de dag en haar herkomst, ook voor het scherm. De applicatie geeft beide datums door |
| **F5.** Bevestiging nodig betekent geen rekening in het bestand | De melding bij Bestanden | “Bevestig per bestand bij welke rekening het hoort.” |

Bewijs op backendversie `94c0350b673ad49f`, zelfde opdracht als hierboven, met fictieve regels in de indeling van de bronproef.

| Browserproef | Uitkomst |
|---|---|
| DEGIRO, Ahold met `vijf` stuks en een al geboekte koop in maart 2025 | Stand onbekend eind 2024, met “Beginpositie opgeven” |
| DEGIRO, Alphabet met 50 × 30 en lokale waarde 150 | Niet overgenomen, stand onbekend |
| DEGIRO, ASML met 5 gekocht, een onverklaarde afboeking van 2 en 5 in het overzicht | Stand onbekend, geen groene bevestiging. De melding noemt de open bronregel |
| DEGIRO, Shell met 10 gekocht op 1 maart 2024 en 10 in het overzicht | 10 stuks, sluit aan |
| ING op 390 px: Shell 10 met een recht ernaast, en Ahold met `1.25` | Shell sluit aan, zonder verdubbeling. Ahold blijft open. Niets schuift zijwaarts |

In Analyse en Normalisatie nagerekend, voor beide brokers waar het beide raakt: F1 ook met peildatum eind 2025, met een goede en een geweigerde handmatige beginpositie, en met een eerdere koop die wel bewijst.
Bij DEGIRO bleven een afgeronde koers (333 × 1,01 = 335,66), een bedrag in USD met een andere eurowaarde en `1.500` met passende waarde geldig.
`test_bronimport.py`, `test_bezit.py` en `test_aandelen.py` slagen (17), net als de webbouw met typecontrole en de architectuurcontrole. F1, F2 en F3 staan in de bestaande test voor een onterechte beginstand.

De monitor herhaalde op deze versie de volledige bronproef met alle zes echte overzichten, inclusief de waardecontrole bij DEGIRO. Alle aantallen klopten per ISIN in voorstel en opslag, ook samen met de exports en bij herimport.

## Herstel van R2-F1

R1-F3 kwam terug in een andere vorm. De aanname was: **de begincontrole kan zelf bepalen welke bronregels een stand onzeker maken.** Zij stelde een eigen lijst samen (`open_regels`) met alleen de datum van de regel.
De eindcontrole behoudt ook de koppeling met een splitsing of overboeking. Verplaatst de belegger die boeking naar vóór de begindag, dan telt ook een latere bronregel.

| Plek waar de aanname besliste | Wat er nu geldt |
|---|---|
| “Sluit aan”, de keuze om de historie te laten staan en de tekst bij een afwijkende stand, alle in `_met_beginstand` | `stukregels` in `_Voorstel` levert één lijst voor de stand op de begindag en op de peildatum. `open_regels` is vervallen |
| Of een koppeling blijft staan, alleen in de eindcontrole bepaald | `koppeling` in `_Voorstel`, ook voor wat Opslag bewaart. De regels zijn niet gewijzigd |
| De melding noemde een bronregel “tot en met die dag” | “Een bronregel die deze stand kan raken, staat nog open” |

Bewijs op backendversie `cefe73b484216552`, zelfde opdracht als hierboven, in de browser met fictieve boekingen.

| Proef | Uitkomst |
|---|---|
| Heineken: 5 gekocht in maart 2025, splitsing 2 voor 1 op 6 januari 2026 met gekoppelde bronregels. Overzicht met 5 op 31 december 2025 | 5 stuks, sluit aan |
| Splitsing gecorrigeerd naar 24 december 2025. Overzicht met 10, en ook met 5 | Beide keren stand onbekend, geen groene bevestiging, geen nieuwe boeking |
| R1-F3: ASML met 5 gekocht, een onverklaarde afboeking van 2 en 5 in het overzicht | Stand onbekend, geen groene bevestiging, geen nieuwe boeking |
| Acceptatie 1, DEGIRO, op een nieuwe rekening | Begin 5 en 3, eind 2025 3 en 3. Shell sluit aan met 10 en houdt alleen de koop van 1 maart 2024. Herimport: niets nieuws |
| Acceptatie 2, ING op 390 px, op een nieuwe rekening | Eén beginpositie van 1.250 met herkomst. Annuleren bewaart niets. Met 1.300 blijft 1.250 staan en staan beide aantallen er |

De bestaande test voor een onterechte beginstand bevat nu ook de verplaatste splitsing. Zij faalt op de vorige Analyse met de gemelde groene bevestiging en slaagt op het herstel.
`test_bronimport.py`, `test_bezit.py` en `test_aandelen.py` slagen (17), net als de architectuurcontrole. De volledige testreeks en de bronproef met de echte overzichten zijn op deze versie niet gedraaid.

## Open

- Noemt DEGIRO de slotkoers in een andere eenheid dan de lokale waarde, zoals pence en ponden, dan blijft zo'n regel zichtbaar open. In de drie echte overzichten komt dat niet voor.
- De controle op de waarde geldt niet voor ING: dat overzicht noemt de valuta van de koers niet.
- Slaat de belegger de import op zonder de onbekende stand aan te vullen, dan toont Mijn aandelen de stand volgens zijn boekingen. Een niet overgenomen stand wordt niet bewaard.

- ING-regels met een ander type dan Aandelen worden niet overgenomen en staan als open punt in beeld. De bronproef kent alleen Aandelen.
- Verwijdert de belegger een ingelezen beginpositie en biedt hij het overzicht opnieuw aan, dan stelt AIMM haar weer voor. Een verwijderde transactie blijft wel weg.
- De bestandsnaam staat bij de boeking, zoals bij andere imports. Bevat die een rekeningnummer, dan staat dat daar ook.
- In de testomgeving staan nog fictieve rekeningen bij DEGIRO en ING: Proef, Herstel, Acceptatie, Splitsing en Ronde 3. Gebruik voor een nieuwe proef een andere rekeningnaam.
