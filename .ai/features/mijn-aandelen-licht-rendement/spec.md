# Mijn aandelen: licht rendement met uitleg bij aanwijzen

**Status:** accepted · op de [roadmap](../../../docs/roadmap.md) · vervolg op
[Mijn aandelen: de reden bij het rendement](../.archive/mijn-aandelen-reden-bij-rendement/spec.md)

## Resultaat

**Zie ik in één blik welk rendement een opmerking heeft, zonder dat de lijst onrustig wordt?**
Een rendement met een opmerking staat licht en niet vet. Wijs ik het aan, dan lees ik wat er
aan de hand is. Ook op de telefoon en met het toetsenbord lees ik achter ⋮ dezelfde uitleg van
Analyse naast de bestaande informatie. De regel onder het rendement vervalt en elke rij is weer even hoog.

```
Gem. rendement
28,8%  2021–2025      Alphabet: donker en vet, geen opmerking
11,3%  2021–2025      Shell: licht, niet vet, stippellijn eronder
 └ aanwijzen:  Met deelnemingen 12,4%
               Het afgeleide bedrijfsresultaat laat alle baten buiten de
               netto-omzet weg, ook een resultaat uit deelnemingen. …
               Meer achter ⋮.
```

Sinds [AIMM #301](../.archive/mijn-aandelen-reden-bij-rendement/report.md) staat onder zes van de
twaalf rendementen een regel. Die rijen zijn 58 px hoog, de andere 44. Vijf grijze regels en één
oranje trekken het oog door de hele lijst. Erwin vindt dat nog steeds rommelig (29 december
2026) en koos voor een licht getal met de uitleg bij aanwijzen.

Wat Analyse sinds #301 levert, blijft: welke regel geldt, het rendement met deelnemingen en de
tabel achter ⋮. Deze stap wijzigt alleen waar en hoe het overzicht dat toont, en vraagt Analyse
om bij de regel haar uitleg te leveren. Volg het
[ontwerp](../../../docs/ontwerp/design.md#mijn-aandelen) en werk daarin de paragraaf Mijn
aandelen bij.

## Schermontwerp

De voorbeelden staan op het [canvas](https://claude.ai/artifact/QyetMmqTnmB3TsM6xo13ZV#artboard-LichtLijst)
en in de repository. De aandelen en getallen zijn die van de live app op 29 december 2026.

- [Lijst](../../../docs/ontwerp/mijn-aandelen-licht-rendement/lijst.html): alle twaalf op naam.
- [Shell aangewezen](../../../docs/ontwerp/mijn-aandelen-licht-rendement/aangewezen.html): de
  uitleg onder het getal.
- [De uitleg per soort](../../../docs/ontwerp/mijn-aandelen-licht-rendement/uitleg.html): Shell,
  TotalEnergies, Bank of America en Nike.
- [Telefoon](../../../docs/ontwerp/mijn-aandelen-licht-rendement/telefoon.html): de laatste vijf
  blokken en de voet.

De voorbeelden zijn schetsen in een ander lettertype dan de app. Bij een verschil met de
afspraken hieronder gelden de afspraken.

## Afspraken

- **Geen regel onder het rendement.** In de lijst, in Per sector en op de telefoon. Een rij of
  blok is even hoog als vóór AIMM #301: 44 px voor een rij zonder melding onder de naam.
- **Licht rendement.** Geeft Analyse een regel bij het gemiddelde, dan staat het percentage in
  `--text-2` en niet vet. Zonder regel staat het zoals nu, in `--text` en vet. Het verschil in
  dikte maakt de status ook zonder kleur zichtbaar.
- **Stippellijn.** Waar het apparaat kan aanwijzen, staat onder een licht rendement een
  stippellijn. Zij zegt dat er uitleg is. Op een aanraakscherm ontbreekt zij.
- **Uitleg bij aanwijzen.** Wijs ik een licht rendement aan, dan verschijnt bij het getal een
  kaartje. In de lijst en in Per sector. Het verdwijnt als ik het getal verlaat of Esc druk. Het
  valt altijd volledig binnen het venster en wordt niet afgesneden door de rand van de lijst.
- **Wat het kaartje zegt.**
  1. De kop: de regel van Analyse zoals zij nu onder het rendement staat, met het percentage
     als dat erbij hoort. Zegt Analyse dat het getal niet zonder meer te vergelijken is, dan
     staat de kop in `--warn`.
  2. De uitleg van Analyse, in `--text-2`.
  3. De vaste slotzin “Meer achter ⋮.”
- **De uitleg komt van Analyse.** Bij elke regel levert Analyse de uitleg: de reden die de regel
  bepaalt, in de woorden die zij al achter ⋮ levert, met de jaren erbij als zij niet voor alle
  meegetelde jaren geldt. Bepalen meer voorbehouden de regel, zoals bij “Met voorbehoud”, dan
  staan zij elk op een eigen regel. Twee regels krijgen een eigen, vollere uitleg:
  - `Afgeleid volgens AIMM` en `Deels afgeleid volgens AIMM`: “De publicatie noemt geen passend
    bedrijfsresultaat. AIMM leidt het af uit de winststaat; de herkomst per jaar staat op
    Verdienkracht.” Bij “Deels” begint zij met de jaren.
  - De afwijkende maat: de volledige naam van de maat, daarna “De gewone maat in je lijst is
    ⟨de gewone maat⟩. De getallen zijn niet zonder meer te vergelijken.”
- **Rapportage kiest niet.** Zij toont de kop en de uitleg die Analyse levert en zoekt niet zelf
  de passende tekst bij een regel.
- **Klikken blijft openen.** Een klik op het rendement opent Verdienkracht, zoals de rest van de
  rij of het blok.
- **Toetsenbord en schermlezer.** Het rendement is geen extra stop voor Tab, zoals de staafjes.
  Met het toetsenbord staat alles achter ⋮. Een schermlezer leest bij een licht rendement de kop
  van het kaartje na het percentage.
- **Aanraakscherm.** Geen kaartje. Het getal is licht en niet vet; de uitleg staat achter ⋮.
- **Uitleg van de kolommen.** De zin over de regel onder een rendement wordt: “Licht rendement:
  er hoort een opmerking bij. Wijs het getal aan of open ⋮.”
- **Wat blijft.** De volgorde van voorrang en de teksten van de regel, het rendement met
  deelnemingen, de bestaande informatie achter ⋮, sorteren en de groep “Andere maat”, de melding onder de naam
  zoals bij Sligro, koers / winst met de staafjes, de koersregel, en alles buiten Mijn aandelen.

## Wat voorgaat als eisen botsen

- **Rust gaat voor zichtbaarheid van de reden** (keuze Erwin, 29 december 2026). De afspraken
  Plaats, Hoogte en Gewicht uit de vorige spec vervallen. “Met deelnemingen 12,4%” staat niet
  meer in de lijst; ik lees het bij aanwijzen en achter ⋮.
- **Status zonder kleur gaat voor een gelijk lettergewicht.** Een licht rendement is daarom ook
  niet vet.
- **Geen extra Tab-stops gaat voor uitleg bij focus.** De uitleg is met het toetsenbord
  bereikbaar via ⋮.
- **Leesbaarheid gaat voor licht.** Het lichte getal houdt een contrast van minstens 4,5 : 1 op
  de achtergrond van de rij, ook onder de muis en in de donkere weergave.

## Grenzen

- De melding onder de naam, zoals “2025 ontbreekt in de jaarcijfers.” bij Sligro, blijft staan.
  Zij gaat over ontbrekende jaarcijfers, niet over het rendement.
- Bank of America valt in de lijst niet meer op door oranje. De andere maat staat in de kop van
  het kaartje, achter ⋮ en in de eigen groep bij sorteren op rendement.
- Vul achter ⋮ alleen aan wat van de uitleg van Analyse nog ontbreekt. Bij een afwijkende maat
  lees ik ook de gewone maat en de waarschuwing over vergelijkbaarheid. Bepaalt een gehele of
  gedeeltelijke afleiding de regel, dan komt de vollere uitleg naast de bestaande toelichting.
- De pijltjestoetsen uit [Mijn aandelen: pijltjestoetsen](../mijn-aandelen-pijltjestoetsen/spec.md)
  tonen het kaartje niet.
- Het overzicht wordt niet trager: de uitleg komt mee in het antwoord dat de standen al geeft.

## Bronproef

Op 29 december 2026 in de live app, na AIMM #301.

**Wat Analyse nu per aandeel levert** in `kwaliteit.cijfer`: `regel` met `tekst`, bij deelnemingen
een `waarde` en bij een afwijkende maat of een ander voorbehoud `let_op`; `voorbehoud` met per
reden de `tekst` en de `jaren`; `met_deelnemingen` met het gemiddelde, de zin over de belasting
en de jaren. Rapportage toont de regel in `Reden` ([aandelenstand.tsx](../../../frontend/app/aandelenstand.tsx)).
De uitleg bij de regel bestaat nog niet als eigen veld.

| Aandeel | Gem. rendement | Regel van Analyse | Uitleg straks |
|---|---|---|---|
| Alphabet, ASML, Ahold Delhaize, Micron, Netflix, Sligro | 28,8% · 36,1% · 10,1% · 21,5% · 21,2% · 4,4% | geen | geen; donker en vet |
| Shell | 11,3% | Met deelnemingen 12,4% | de reden over alle baten buiten de netto-omzet |
| TotalEnergies | 15,3% | Met deelnemingen 16,1% | de reden over deelnemingen |
| Walt Disney | 5,7% | Met deelnemingen 6,1% | de reden over deelnemingen |
| Nike | 18,9% | Afgeleid volgens AIMM | de vollere uitleg over de afleiding |
| Genuine Parts | 14,7% | Afgeleid volgens AIMM | de vollere uitleg over de afleiding |
| Bank of America | 12,2% | Rendement op eigen vermogen, `let_op` | de volledige maat en de gewone maat |

De redenen zoals Analyse ze nu achter ⋮ levert:

- Shell: “Het afgeleide bedrijfsresultaat laat alle baten buiten de netto-omzet weg, ook een
  resultaat uit deelnemingen. Het aangewende kapitaal kan die deelnemingen wel bevatten. De ROCE
  is daardoor beperkt vergelijkbaar met die van een bedrijf dat dezelfde activiteiten zelf
  uitvoert.”
- TotalEnergies en Walt Disney: “Het afgeleide bedrijfsresultaat laat het resultaat uit
  deelnemingen weg. Het aangewende kapitaal kan die deelnemingen wel bevatten. De ROCE is
  daardoor beperkt vergelijkbaar met die van een bedrijf dat dezelfde activiteiten zelf
  uitvoert.”
- Nike en Genuine Parts: “Het bedrijfsresultaat is afgeleid volgens AIMM.”

Die laatste zin herhaalt de kop. De vollere uitleg berust op de afspraak in
[09g](../.archive/09g-bedrijfsresultaat/spec.md): een passend gerapporteerd bedrijfsresultaat gaat
voor, dus een afgeleid resultaat betekent dat de publicatie er geen noemt.

**Hoogtes nu, gemeten in de live app.** Lijst op 1280 × 800: zes rijen met een regel en de rij
van Sligro zijn 58 px, de andere vijf 44 px. Per sector: een blok met een regel is 84 of 85 px,
zonder 64 of 65 px. Telefoon op 375 × 812: met een regel 104 px, zonder 84 of 85 px; Bank of
America en Sligro 124 px.

**Contrast.** `--text-2` (#4d6c79) geeft op wit 5,6 : 1 en op `--elevated` 5,4 : 1. `--text` geeft
op wit 12,9 : 1.

**Proefpagina's.** Op de proefpagina van de lijst is elke rij 44 px en die van Sligro 58 px, zonder
schuifbalk opzij op 1280 px. Het kaartje is 320 px breed. Op de telefoon zijn de blokken 84 px en
dat van Sligro 123 px.

## Acceptatietest eigenaar

1. Open Mijn aandelen op 1280 × 800 in Lijst, op naam. Onder geen enkel rendement staat een
   regel. Nu staat die er bij zes aandelen. Elke rij is 44 px hoog, alleen die van Sligro 58.
   Zes rendementen zijn licht en niet vet, met een stippellijn: Bank of America 12,2%, Genuine
   Parts 14,7%, Nike 18,9%, Shell 11,3%, TotalEnergies 15,3% en Walt Disney 5,7%. De andere zes
   zijn donker en vet.
2. Wijs 11,3% bij Shell aan. Ik lees de kop “Met deelnemingen 12,4%”, de reden van Shell uit de
   bronproef en “Meer achter ⋮.” Ga met de muis weg: het kaartje verdwijnt. Klik op 11,3%:
   Verdienkracht van Shell opent.
3. Wijs 12,2% bij Bank of America aan. De kop “Rendement op eigen vermogen” is oranje. Eronder:
   “Rendement op eigen vermogen vóór belasting. De gewone maat in je lijst is rendement op
   aangewend kapitaal (ROCE). De getallen zijn niet zonder meer te vergelijken.” Dit klopt ook
   bij gelijke aantallen, zoals in de lijst met alleen Airbus en Bank of America uit
   [AIMM #301](../.archive/mijn-aandelen-reden-bij-rendement/report.md).
4. Wijs 18,9% bij Nike aan. De kop is “Afgeleid volgens AIMM”. Eronder: “De publicatie noemt
   geen passend bedrijfsresultaat. AIMM leidt het af uit de winststaat; de herkomst per jaar
   staat op Verdienkracht.”
5. Wijs 28,8% bij Alphabet aan. Er verschijnt niets.
6. Wijs 5,7% bij Walt Disney aan, de onderste rij. Het kaartje is volledig leesbaar en loopt
   niet onder de rand van de lijst of het venster door. Herhaal dit in een venster van
   1000 × 500.
7. Open ⋮ bij Shell. De tekst en de tabel zijn als vóór deze stap. Sorteer op Gem. rendement: de
   volgorde is als vóór deze stap, met Bank of America in de groep “Andere maat”.
8. Open Per sector op 1280 × 800. Een blok zonder melding is 64 of 65 px hoog, zoals vóór AIMM
   #301. De zes rendementen zijn licht en niet vet. Wijs 11,3% bij Shell aan: hetzelfde kaartje.
9. Open het overzicht op 375 × 812. De blokken zijn even hoog als vóór AIMM #301. De zes
   rendementen zijn licht en niet vet, zonder stippellijn. Tik op een blok: Verdienkracht opent
   en er verschijnt geen kaartje. Achter ⋮ staat de uitleg voluit. Bij Bank of America lees ik
   naast de formule en grondslag de gewone maat en de waarschuwing uit stap 3. Bij Nike lees ik
   “Het bedrijfsresultaat is afgeleid volgens AIMM.” en de uitleg uit stap 4.
10. Open “Uitleg van de kolommen”. Ik lees: “Licht rendement: er hoort een opmerking bij. Wijs
    het getal aan of open ⋮.”
11. Ga met Tab door de lijst. Het aantal stops per rij is als vóór deze stap. Open ⋮ met het
    toetsenbord bij Bank of America en Nike. Ik lees dezelfde uitleg als in stap 9.
12. Voor wat ik niet zelf kan oproepen volstaat een browserproef van de bouwer op 1280 × 800,
    met ondernemingen uit de gedeelde broncache.
    - Voeg bij Shell in een kopie de waarschuwing over een ongecontroleerde herziening toe. De
      kop is oranje “Met voorbehoud”; eronder staat die waarschuwing, en achter ⋮ blijft de
      tabel met 12,4%.
    - Laat bij Walt Disney in een kopie voor 2025 het bewijs van uitsluiting weg. De kop is
      “Deels zonder deelnemingen” en de uitleg noemt 2022–2024 en 2026.
    - In de donkere weergave is het lichte getal leesbaar en van een vet getal te onderscheiden.
    - Een schermlezer leest bij Shell “11,3%” gevolgd door de kop van het kaartje.
    - De bouwer meet het lezen van de standen op main en op zijn versie om en om, in dezelfde
      minuten en met evenveel aandelen. De nieuwe versie is niet merkbaar trager.
