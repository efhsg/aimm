# Winstkwaliteit verliest vergelijkbare jaren bij de publicatiekeuze en bruto-investeringen

## Symptoom

Na **Opnieuw ophalen** bij Ahold Delhaize in aimm-dev op 18 december 2026
(`f0bb13a3`) tellen bij vijf én tien jaar alleen 2024 en 2025 mee.
De belegger ziet 4.172 miljoen euro vrije kasstroom op 4.028 miljoen winst.
Over de volledige vijf jaar is de verhouding 86,4% in plaats van 103,6%.

## Oorzaak

- [De kasopgave](../../../../backend/aimm/normalisatie/ondernemingen/kasstroom.py#L174) vereist één
  kandidaat. Voor 2021–2023 ontbreekt in het ESEF-register bij minstens één
  verslag de publicatiedatum. De twee opgaven per jaar hebben dezelfde periode,
  valuta en zes bronbedragen. Toch verdwijnen alle bedragen.
- [De controle van bruto-investeringen](../../../../backend/aimm/normalisatie/ondernemingen/kasstroom.py#L72)
  verwacht een specifieke formulering met ‘gross’. Zo staat voor 2020 in
  **Bekijk bedragen** wel 2.659 miljoen, maar blijft de aftrek open.
  Het [jaarverslag 2021](https://media.aholddelhaize.com/media/fq2gzntx/strategic-report-annual-report-2021.pdf#page=105)
  bevestigt dat bedrag als totale kasinvestering. In de verslagen 2021–2023
  koppelt ‘cash capital expenditure’ de aankoopregel aan ‘Total cash CapEx’.

## Gewenst gedrag

1. Hergebruik de [publicatiekeuze per bedrag](../../../../backend/aimm/normalisatie/xbrl.py#L412).
   Bij onzekere volgorde blijft een gelijk bedrag met dezelfde betekenis, groep,
   activiteiten, periode en valuta bruikbaar met de bronverwijzingen. Verzin geen
   publicatiedatum. Laat bij strijdigheid alleen de betwiste post en afhankelijke
   uitkomsten open met reden. Combineer geen onverenigbare opgaven.
2. Gebruik de bruto kasuitgaven voor materiële en immateriële activa één keer,
   zonder overnames of verrekening van verkoopopbrengsten. Aanvaard een XBRL-bedrag
   als het verslag dit totaal eenduidig bevestigt, ook bij een andere benaming.
   Een overeenkomend getal of een tagnaam alleen volstaat niet. Bij twijfel over
   volledigheid blijven de bronbedragen en onderbouwde tussenstanden zichtbaar.

Beide keuzes horen in normalisatie. Behoud de [onafhankelijke modules](../../../../CLAUDE.md#architectuur)
en de [historische kasstroomberekening](../../../../docs/theorie/ondernemingen/doel-en-gegevens.md#historische-vrije-kasstroom).
Geen nieuwe bronnen, uitzonderingen per onderneming of wijzigingen aan projecties.

## Acceptatie

Open Ahold Delhaize (AD, Amsterdam) in **Verdienkracht** en kies **Opnieuw ophalen**.
Controleer **Van winst naar kas** en **Bekijk bedragen** tegen de vijf ESEF-verslagen
2021–2025 inclusief vergelijkende cijfers. Bedragen in miljoenen euro.

| Jaar | Groepswinst | Operationele kas | Bruto-investeringen | Leases | Leningrente | Vrije kas AIMM |
|---|---:|---:|---:|---:|---:|---:|
| 2020 | 1.397 | 6.343 | 2.659 | 1.584 | 149 | 1.951 |
| 2021 | 2.246 | 5.468 | 2.371 | 1.569 | 138 | 1.390 |
| 2022 | 2.546 | 6.110 | 2.490 | 1.755 | 174 | 1.691 |
| 2023 | 1.874 | 6.466 | 2.434 | 1.815 | 226 | 1.991 |
| 2024 | 1.764 | 6.224 | 2.299 | 1.743 | 230 | 1.952 |
| 2025 | 2.264 | 6.989 | 2.564 | 1.944 | 261 | 2.220 |

- **5 jaar** omvat 2021–2025 met 10.694 winst en 9.244 vrije kasstroom.
- **10 jaar** omvat de zes beschikbare jaren 2020–2025 met 12.091 winst en
  11.195 vrije kasstroom. Na heropenen blijven bedragen en herkomst gelijk.
- Hergebruik de bestaande proef met een onzekere softwarebetaling. Een onbewezen
  uitsplitsing laat de vrije kasstroom open. Bij bevestiging van de volledige
  uitgaven resteert 2.220 en telt de softwarebetaling één keer mee.
- Beoordeel beide opgaven uit de softwareproef samen voor 2025, met dezelfde
  periode, valuta en bronbedragen. Beide kunnen de laatste publicatie zijn.
  Slechts één bevestigt via de uitsplitsing dat de bruto-investeringen 2.564
  bedragen. Behoud de gelijke bronbedragen met verwijzingen naar beide opgaven
  en het verschil van 4.725 tussen operationele kas en winst. Laat de
  bruto-investeringen, afhankelijke tussenstanden en vrije kasstroom open met
  als reden dat de volledige uitgaven bij onzekere publicatievolgorde niet
  vaststaan. Het jaar telt in geen van beide vergelijkingen mee.

## Reparatie

De keuze voor één kasopgave verwierp ook gelijke bedragen. Normalisatie gebruikt
nu dezelfde selectie van mogelijke laatste publicaties als de andere jaarbedragen.
Zij controleert de uitsplitsingen per verslag en vergelijkt de bronposten en de
onderbouwde aftrek afzonderlijk. Gelijke posten behouden de verwijzingen zonder
een publicatiedatum in te vullen. De verhoogde normalisatieversie zorgt dat eerder
bewaarde cijfers opnieuw uit de lokale bronnen worden opgebouwd.

Het verslag over 2021 gebruikt naast elkaar geplaatste cellen in plaats van
HTML-tabelrijen. De lezer herkent die cellen binnen hetzelfde bovenliggende
element op dezelfde hoogte en in oplopende kolomvolgorde. Voor 2021–2023 koppelt
de aankoopomschrijving bij het XBRL-feit via ‘cash capital expenditure’ aan
‘Total cash CapEx’. De uitgaven en het totaal moeten voor dezelfde jaarkolommen
overeenkomen. Het XBRL-feit levert het bedrag.

Met de vijf opgehaalde ESEF-pakketten van Ahold Delhaize kwamen alle 36 bedragen
voor 2020–2025 overeen met de tabel. De analyse gaf in miljoenen euro 9.244 vrije
kas op 10.694 winst voor vijf jaar en 11.195 op 12.091 voor de zes beschikbare
jaren. Na bewaren en teruglezen via een nieuwe PostgreSQL-verbinding waren de
kasopgaven inclusief bronnen gelijk. Deze proef liep via de backend.

Alle 13 tests in `backend/tests/test_verdienkracht.py` slaagden. In de uitgebreide
softwareproef resteerde bij bevestiging 2.220. Met één van twee mogelijke laatste
opgaven die de uitsplitsing bevestigt, bleven beide verwijzingen, de bronbedragen
en het verschil van 4.725 zichtbaar. De aftrek en de vrije kas bleven open en
beide vergelijkingen sloten 2025 uit. Bij alleen een winstconflict bleef de vrije
kas beschikbaar.

### Deelopgaven en jaarkolommen

De eerdere selectie miste een leasebetaling zodra de publicatie geen operationele
kasstroom vermeldde. Ook kon een losse vergelijkende post al bij het verzamelen
van jaarperioden wegvallen. Normalisatie bewaart die deelopgaven voor bestaande
boekjaren en kiest per gemelde kaspost de mogelijke laatste publicaties.
Een deelopgave kan een aftrek tegenspreken. De aftrekken in de berekening moeten
samen met de operationele kasstroom in een opgave bevestigd zijn.

De vergelijking van afgedrukte bedragen liet de jaarkoppen buiten beschouwing.
De tabellezer geeft nu het boekjaar per kolom door. Zonder kop kan een XBRL-feit
alleen binnen dezelfde tabel en kolom een eenduidig jaar onderbouwen. De
aankoopregel en het investeringstotaal worden op jaar én bedrag getoetst aan
de XBRL-periode. De normalisatieversie is verhoogd naar 45.

De 15 tests in `test_esef.py` en `test_verdienkracht.py` slaagden. Bij 2.044
tegenover 1.944 aan leases bleef 4.425 na investeringen zichtbaar, zowel met
als zonder winst in de deelopgave. De leaseaftrek en vrije kas bleven open en
beide vergelijkingen sloten het jaar uit. Bij herhaling van 1.944 bleef 2.220
vrije kas beschikbaar. Een totaal van 2.564 voor 2024 bevestigde de aankoop van
2025 bij geen van beide benamingen. Met de juiste jaarkoppen resteerde 2.220.

Een nieuwe backendproef met de vijf ESEF-pakketten van Ahold Delhaize gaf alle
36 bedragen uit de tabel en respectievelijk 9.244 en 11.195 miljoen euro vrije
kasstroom voor de twee vergelijkingen.

### Herhaalde operationele kasstroom en gewijzigde kolomkoppen

Een deelopgave zonder winst gaf een afwijking die ook de gezamenlijke bevestiging
in een volledige opgave ongeldig maakte. Normalisatie kiest de groepswinst nu
eenmaal voor de kasopgaven samen. Minstens één kasopgave moet de winst bevestigen.
Elke andere vermelde winst in de kasopgaven moet daarmee overeenkomen.

Een onbekende kolomkop kon het jaar van de vorige kop overnemen. De tabellezer
vervangt bij een nieuwe kop de kolomindeling en laat onduidelijke jaren open.
Hij herkent ook jaartallen met ‘(restated)’ en controleert bij weekjaren met
een uitgeschreven einddatum die datum tegen het XBRL-feit. De normalisatieversie
is verhoogd naar 46.

Beide fouten zijn in de softwareproef gereproduceerd. Bij een losse herhaling
van 6.989 bleven het verschil van 4.725 en de vrije kas van 2.220 beschikbaar
in beide vergelijkingen. Bij 6.990 bleven de operationele kas en de afhankelijke
bedragen open. Na een kop van 2025 kon ‘2024 (restated)’ het investeringstotaal
voor 2025 niet bevestigen. Dat gold ook voor een dubbelzinnige kop, een kop
zonder jaar en een afwijkende einddatum. ‘2025 (restated)’ bevestigde het wel.

Alle 15 tests in `test_esef.py` en `test_verdienkracht.py` slaagden. De backend
gaf met de vijf opnieuw opgehaalde ESEF-pakketten van Ahold Delhaize alle 36
bedragen uit de tabel. De vrije kas bedroeg 9.244 miljoen euro over vijf jaar
en 11.195 miljoen euro over de zes beschikbare jaren.

### Tekst in bedragkolommen en herkomst van losse aankopen

Een nieuwe kop in gewone tabelcellen kon het vorige jaar overnemen als zowel
de titel als het kolomopschrift veranderde. De tabellezer behandelt een regel
met tekst in de bedragkolommen ook zonder kopmarkering als een nieuwe indeling.
Een onbekende periode kan daardoor geen totaal bevestigen.

Bij verschillende uitsplitsingen hield de bronweergave alleen de posten over
die in elke opgave stonden. Normalisatie controleert nu per aankoop de bedragen
in de opgaven die de post melden en vermeldt de bijbehorende bronnen. De
volledigheid van de aftrek blijft afzonderlijk beoordeeld. De normalisatieversie
is verhoogd naar 47.

Beide fouten zijn in de softwareproef gereproduceerd. Na een kop voor 2025
lieten gewone cellen met ‘Comparative figures’ en ‘Prior year’ of ‘Vorig
boekjaar’ de aftrek en vrije kas open. Bij een losse herhaling van 2.200
bleven zowel de aankoop als de softwarebetaling van 364 zichtbaar. Bij een
afwijkende aankoop van 2.300 bleef alleen de onbetwiste 364 met haar eigen
bron zichtbaar. In beide gevallen bleef het verschil van 4.725 staan en
telde 2025 in geen van beide vergelijkingen mee.

Alle 15 tests in `test_esef.py` en `test_verdienkracht.py` slaagden. De
backendproef met de vijf opnieuw opgehaalde ESEF-pakketten van Ahold Delhaize
kwam voor alle 36 bedragen overeen met de tabel. De vrije kas bedroeg 9.244
miljoen euro over vijf jaar en 11.195 miljoen over de zes beschikbare jaren.

### Boekjaar, valuta en schaal van de bevestiging

De tabellezer sloeg een kop over alle kolommen over en vergeleek alleen de
periode en het afgedrukte getal. Een kolomoverstijgende of onduidelijke kop
beëindigt nu de eerdere indeling. Voor bevestiging moet de tabel zelf het
boekjaar, de valuta en de schaal tonen die bij het gekoppelde XBRL-feit horen.
De normalisatieversie is verhoogd naar 48. De bestaande softwareproef vermeldt
nu expliciet 2025 en EUR voor haar ongeschaalde bedragen.

De gerichte backendproef gaf vóór de wijziging ten onrechte 2.220 miljoen
vrije kas bij een kop over beide kolommen voor 2024, bij USD in plaats van EUR
en bij duizenden in plaats van miljoenen. Na de wijziging bleef 2025 telkens
buiten beide vergelijkingen. De aankoop van 2.564 miljoen en het verschil van
4.725 miljoen bleven zichtbaar. Met de juiste kop resteerde 2.220 miljoen.

Alle 15 tests in `test_esef.py` en `test_verdienkracht.py` slaagden. Bij de
vijf opnieuw opgehaalde ESEF-pakketten van Ahold Delhaize kwamen alle 36
bedragen overeen met de tabel. De backend berekende 9.244 miljoen euro vrije
kas op 10.694 miljoen winst over 2021–2025 en 11.195 op 12.091 over 2020–2025.

### Controle van vaste tabelcellen na R5-F1

De lezer verwerkte de cellen in bestandsvolgorde en sloeg een kop over de volle
breedte over. Normalisatieversie 49 leest vaste rijen van boven naar beneden
en koppelt elke waarde aan de kolom op dezelfde horizontale positie. Een
sectiekop verbreekt de eerdere indeling. Het XBRL-feit blijft de bron van
het bedrag. De controle gebruikt geen ondernemingsnamen of extra kopteksten.

Op 18 december 2026 slaagden de gerichte onafhankelijke review en
`sh scripts/check.sh` met 21 tests. De regressieproef controleert een ander
jaar, valuta, schaal en kolompositie. Alle 36 bedragen uit de vijf ESEF-pakketten
kwamen overeen met de acceptatietabel. De browserproef in de werkmap gaf na
**Opnieuw ophalen** 9.244 miljoen euro vrije kasstroom over vijf jaar en
11.195 miljoen over de zes beschikbare jaren. Na heropenen bleven bedragen
en bronverwijzingen gelijk.
