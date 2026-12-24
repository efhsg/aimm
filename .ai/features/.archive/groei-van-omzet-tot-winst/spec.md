# Groeit de winst mee met de omzet?

**Status:** accepted

## Resultaat

**Groeit de winst mee met de omzet, en komt die groei bij mij als aandeelhouder aan?**

Op **Verdienkracht** zie ik bij een reguliere onderneming in één kaart hoe omzet,
bedrijfsresultaat, groepswinst en winst per aandeel over de gekozen periode groeiden.
Ik zie in één oogopslag welke reeks achterblijft bij de omzet en welke harder gaat.
Per reeks zie ik ook het verloop per jaar, zodat één begin- of eindjaar mijn oordeel niet bepaalt.

De vier reeksen komen uit de bestaande jaarverslagen. Ook zonder opgeslagen prijs
kan ik de verwaterde winst per aandeel over vijf en tien jaar vergelijken en bij
**Herkomst** nagaan hoe de bedragen op dezelfde aandelenbasis komen.
De vraag komt uit de [eerste ronde van D3](../../../../docs/onderzoek/duiding-oogst/ronde-1/README.md):
bij vijf bedrijven zetten specialisten deze reeksen zelf naast elkaar.

De [schets](../../../../docs/ontwerp/groei-naast-elkaar/ahold-en-shell-5jaar.html) toont een
voorstel voor de kaart met de cijfers van Ahold Delhaize en Shell. Zij volgt het
[ontwerp](../../../../docs/ontwerp/design.md). Erwin koos deze vorm op 24 december 2026.

## Wat ik zie

- **De groei over de periode.** Van het beginjaar naar het eindjaar, voor de vier
  reeksen op één schaal, met de groei van de omzet als vergelijkingspunt. Bij elke
  groei staan beide bedragen met hun jaar, eenheid en status.
- **Het verloop per jaar.** Een positief beginbedrag staat op 100. Zonder zo'n
  beginbedrag zie ik de bekende jaarbedragen met hun eenheid. Voor elk jaar dat
  onvergelijkbaar is met het beginjaar zie ik het bedrag en de reden
  zonder index. Een ontbrekend jaar blijft open.
- **Wat vaststaat** in één zin, en wat de kaart niet bewijst. Tussen bedrijfsresultaat
  en groepswinst staan rente, belasting en overige posten. Voor de winst per aandeel
  spelen ook het aantal aandelen en het deel van minderheden mee. AIMM toont die posten
  nog niet, maar noemt een verschil in winstbasis tussen beide winstreeksen.
- **Bekijk bedragen** en **Herkomst** werken zoals bij de andere kaarten.
- De kaart volgt de keuze voor vijf of tien jaar.
- Het cijferpakket en de opdracht voor een specialist bevatten dezelfde uitkomsten als tekst.

## Wat de groei betrouwbaar houdt

- **Zelfde jaren.** Het beginjaar is het eerste boekjaar van de periode met een bekende
  omzet, het eindjaar het laatste. Alle vier de reeksen gebruiken die twee jaren.
  Mist een reeks een van beide bedragen, dan blijft haar groei open met de werkelijke
  reden. Een niet bewaard bedrag betekent niet dat het verslag ontbreekt.
  De andere reeksen blijven staan.
- **Geen percentage vanaf of naar verlies.** Is het bedrag in het begin- of eindjaar
  nul of negatief, dan toont de kaart beide bedragen en zegt zij wat er gebeurde,
  zonder percentage. Een verliesjaar tussenin blijft zichtbaar in het verloop.
- **De status erft.** Rust een bedrag op een afleiding of schatting, dan draagt de
  groei die status. Een grens geeft geen groeicijfer. Kan de afronding in het verslag
  de groei merkbaar veranderen, dan krijgt zij hetzelfde `≈`-voorbehoud dat **Prijs**
  daarvoor al gebruikt.
- **Vergelijkbaar.** Bij verschillende valuta of binnen een winstreeks een wissel
  tussen de hele groep en voortgezette activiteiten blijven de bedragen zichtbaar
  en de vergelijking open met reden. Bij een wissel tussen gerapporteerd en afgeleid
  bedrijfsresultaat blijft de groei staan met het bestaande voorbehoud “beperkt
  vergelijkbaar” omdat andere baten en lasten kunnen meetellen.
- **Winst per aandeel.** De kaart gebruikt en noemt dezelfde winstbasis als **Prijs**.
  De vergelijking is onafhankelijk van koersen en notering. Vergelijk
  alleen bedragen voor dezelfde soort aandelen op een gelijke aandelenbasis die
  uit de jaarverslagen blijkt. Blijft die basis onzeker, dan blijft alleen de
  betrokken vergelijking open met de reden.
- **Geen uitzondering per onderneming.** Dezelfde regels gelden voor publicaties in de EU en de VS.

## Boekjaar van 53 weken

Overal waar AIMM de groei van een boekjaar toont, krijgt een jaar dat een week langer
of korter is dan het vergeleken jaar het voorbehoud "beperkt vergelijkbaar", met beide
lengtes. Bij periodegroei gaat het om begin- en eindjaar, bij jaargroei om het
boekjaar en zijn voorganger. Dit geldt ook voor de bestaande omzetgroei en de
groei van **Kas na leases en rente**. De lengte volgt uit de begin-
en einddatum in de jaarcijfers. AIMM rekent de groei niet om naar gelijke weken.

## Afbakening

Analyse berekent en bewaart de groei, de vergelijkbaarheid en de status volgens de
[architectuur](../../../../CLAUDE.md#architectuur). Rapportage toont de opgeslagen uitkomst.
Bestaande cijfers blijven gelijk.

Alleen reguliere ondernemingen. Bij Bank of America groeiden de inkomsten over
2021–2025 met 26,9% en het resultaat vóór belasting met 10,9%; banken en verzekeraars
volgen apart, met hun eigen reeksen.

Geen brug van bedrijfsresultaat naar groepswinst. Geen aantallen aandelen, inkoop of
verwatering; dat is stap 11. Geen uitleg bij de twee aandelenaantallen op de tegel van
een bank. Geen oordeel of de groei goed of slecht is, geen verwachting en geen
vergelijking met andere bedrijven.

## Bronproef

De reeksen hieronder komen uit de cijferpakketten die AIMM op 24 december 2026 op
`main` toont, over vijf jaar, voor de acht ondernemingen in Mijn aandelen.
De percentages zijn voorbeelden uit de pakketten. Reken met de genormaliseerde
bedragen en rond alleen af voor weergave.

| Onderneming | Periode | Omzet | Bedrijfsresultaat | Groepswinst | Winst per aandeel | Wat dit geval toetst |
|---|---|---:|---:|---:|---:|---|
| Ahold Delhaize | 2021 → 2025 | +22,2% | +6,7% | +0,8% | +15,2% | De winst per aandeel groeit harder dan de groepswinst, maar minder hard dan de omzet |
| Shell | 2021 → 2025 | +2,1% | +23,8% | −12,2% | +16,7% | Een daling; bedrijfsresultaat afgeleid; winst per aandeel uit voortgezette activiteiten |
| Alphabet | 2021 → 2025 | +56,4% | +63,9% | +73,8% | +92,7% | Elke trede groeit harder dan de vorige |
| Netflix | 2021 → 2025 | +52,1% | +115,1% | +114,6% | +125,1% | De winst groeit ruim twee keer zo hard als de omzet |
| Disney | 2022 → 2026 | +23,7% | +130,2% | open | +227,3% | 2026 telt 53 weken; bedrijfsresultaat afgeleid |
| ASML | 2021 → 2025 | +75,5% | +71,1% | +66,5% | +75,7% | Geen opgeslagen prijs; de winst per aandeel ontbreekt daardoor in het pakket |
| Sligro | 2021 → 2024 | +52,3% | +72,0% | +20,0% | +20,0% | Omzet 2020 is open, dus het beginjaar is 2021; 2025 ontbreekt |
| Micron | 2022 → 2026 | +333,0% | +923,9% | open | +859,1% | Verlies in 2023; groepswinst 2023–2026 is open in de jaarcijfers; 2026 telt 53 weken |

De bedragen achter Ahold Delhaize, in miljoenen EUR: omzet 75.601 en 92.352,
bedrijfsresultaat 3.320 en 3.542, groepswinst 2.246 en 2.264. De winst per aandeel is 2,17 en 2,50 EUR.
Het verloop van het bedrijfsresultaat met 2021 als 100: 100, 113, 86, 84 en 107.
Daaraan zie ik dat 2025 onder 2022 ligt, wat de groei van +6,7% alleen niet toont.

Bij Netflix bewaart [Normalisatie](../../../../backend/aimm/normalisatie/per_aandeel.py)
nu alleen de laatste zes jaarverslagen voor de winst per aandeel. De
[historie op Prijs](../../../../backend/aimm/normalisatie/historie.py) gebruikt de notering.
Benut ook de oudere XBRL-bedragen uit dezelfde bron voor de gekozen periode.
De [10-K over 2025](https://www.sec.gov/Archives/edgar/data/1065280/000106528026000034/nflx-20251231.htm)
bevestigt de splitsing van tien voor één. De [bronproef van Prijs](../07f-koers-tegenover-gemiddelde-winst/spec.md)
laat zien dat 11,24 USD over 2021 daarmee 1,124 USD wordt. Naar 2,53 USD in 2025
is dat +125,1%. Over [2016](https://www.sec.gov/Archives/edgar/data/1065280/000162828018000941/q4nflx201710ka.htm)
wordt 0,43 USD op diezelfde basis 0,043 USD.

Bij ASML melden de opgeslagen ESEF-verslagen onder IFRS een verwaterde winst per aandeel
van 14,95 EUR over 2021 en 26,26 EUR over 2025. Dat is +75,7%. De verslagen over 2022
en 2023 herhalen 14,95 EUR voor 2021; de aandelenbasis is dus gelijk gebleven.

Bij [Sligro](../../../../docs/onderzoek/duiding-d2-proef/pakketten/sligro-5-jaar.md)
geven 1.898 naar 2.890, 25 naar 43 en 20 naar 24 miljoen EUR de percentages
in de tabel. Per aandeel geeft 0,45 naar 0,54 EUR eveneens +20,0%. Zulke kleine,
afgeronde bedragen laten ruimte: 20 naar 24 miljoen kan tussen ongeveer +15% en +26% liggen.

Bij Disney loopt boekjaar 2026 van 28 september 2025 tot en met 3 oktober 2026 en
boekjaar 2025 van 29 september 2024 tot en met 27 september 2025. AIMM toont nu
+8,4% omzetgroei over 2026 zonder voorbehoud. Bij Micron loopt 2026 van 29 augustus
2025 tot en met 3 september 2026.

Bij Shell over tien jaar is het bedrijfsresultaat van 2020 een verlies van 25.530 miljoen USD.
Dat jaar ligt tussen begin en eind en blijft zichtbaar in het verloop.

Een begin- of eindjaar met verlies en een periode met twee valuta's zijn
niet beproefd. De regels daarvoor rusten op de
[principes](../../../../CLAUDE.md#principes), niet op een voorbeeld uit de broncache.

## Acceptatietest eigenaar

1. Open Ahold Delhaize op **Verdienkracht**, vijf jaar. De kaart toont +22,2%, +6,7%,
   +0,8% en +15,2% van 2021 naar 2025. Onder **Bekijk bedragen** staan de bedragen
   uit de bronproef. Kies tien jaar. Alle vier de reeksen volgen hetzelfde nieuwe beginjaar.
2. Open Shell en Disney. Bij Shell staat de groepswinst als daling van 12,2% en het
   bedrijfsresultaat als afgeleid. Bij Disney staat “beperkt vergelijkbaar” bij
   +23,7% (2022 telt 52 weken, 2026 telt er 53) en bij +8,4% (2025 telt 52 weken,
   2026 telt er 53). Waar de tegel **Kas na leases en rente** groei over diezelfde
   twee opeenvolgende jaren toont, staat hetzelfde voorbehoud.
3. Open Micron, Sligro en ASML. Een reeks die de jaarcijfers openlaten, blijft open
   met haar reden. Bij Sligro loopt de groei van 2021 naar 2024; de groei van
   groepswinst en winst per aandeel mag daar een `≈` dragen. Bij ASML zie ik zonder
   opgeslagen prijs +75,7% per aandeel, van 14,95 naar 26,26 EUR, met de herkomst van beide bedragen.
4. Open Netflix. De winst per aandeel groeit over vijf jaar met +125,1%. Kies tien
   jaar. Alle vier de reeksen lopen van 2016 naar 2025. De groei per aandeel is
   +5.783,7%, zo nodig met `≈`. Controleer bij **Herkomst** de beginbedragen en de splitsing uit de bronproef.
5. Open het cijferpakket van Ahold Delhaize. De vier percentages en hun bedragen staan in de tekst.
