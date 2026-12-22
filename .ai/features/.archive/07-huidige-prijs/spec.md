# Stap 07 — Huidige prijs

**Status:** accepted

## Resultaat

**Hoeveel keer de jaarwinst per aandeel betaal ik vandaag?**

Deze stap vult het tabblad **Prijs** uit [stap 06b](../06b-navigatie-per-aandeel/spec.md)
en vervangt daar "Nog niet berekend". Bij een reguliere onderneming zie ik:

1. **Koers / winst** als hoofdgetal, met het boekjaar van de winst.
2. **Koers**: de laatste slotkoers van mijn beursnotering, met datum en valuta.
3. **Winst per aandeel** van dat boekjaar en van het jaar ervoor.
   Zo zie ik of ik met een uitzonderlijk jaar vergelijk.
4. **Beurswaarde** met het aantal aandelen en de peil- of controledatum.
   Kan AIMM niet automatisch vaststellen dat alleen de gekozen soort uitstaat
   of faalt een andere controle van het aantal, dan blijft de beurswaarde
   open met de reden. Dat verandert op zichzelf niets aan koers / winst.

Onder **Bekijk bedragen** volg ik via **Herkomst** de winst per aandeel naar de publicatie.
Daar staan ook de bron van de koers, het aantal aandelen en een eventuele wisselkoers.

Het oordeel of die prijs aantrekkelijk is volgt in stap 14. Er staat daarom
geen "laag", "hoog" of kleuroordeel bij.

## Uitgangspunt

[Prijs](../../../../frontend/app/aandeel.tsx) toont al "Nog niet berekend".
[Stap 09m](../../../../backend/aimm/analyse/verwachting.py) bepaalt bij het bekijken
of de jaarcijfers nog actueel zijn. Prijs gebruikt diezelfde stand van vandaag.
Die hoort niet in de opgeslagen analyse-uitkomst.

[Ophalen](../../../../backend/aimm/ophalen/eodhd.py) kan al slotkoersen opvragen.
De [applicatie](../../../../backend/aimm/app.py) bewaart nu alleen de analyse
Verdienkracht. De koers van de gekozen notering en de winst per aandeel uit de
opgeslagen publicatie komen op **Prijs** bij elkaar.

## Weergave

Volg het [ontwerp van AIMM](../../../../docs/ontwerp/design.md), vooral de
[opbouw van een tegel](../../../../docs/ontwerp/design.md#opbouw-van-een-tegel) en
[onzekerheid](../../../../docs/ontwerp/design.md#6-onzekerheid). Het
[canvas](https://claude.ai/artifact/XnGnafvYJYenryHNtWsKbG) toont de schermen. Het koersverloop
daarop hoort bij [stap 07a](../../../../docs/roadmap.md#eerst-de-winst-toetsen-en-de-prijs-zichtbaar-maken).
Bij verschil geldt deze spec. De kop, de tabbladen en Verdienkracht veranderen niet.

### Pagina Prijs

Drie tegels met Shell Amsterdam als voorbeeld bij de levering voor `SHELL.AS`.
Het voorbeeld veronderstelt dat AIMM automatisch kan vaststellen dat alleen
gewone aandelen uitstaan.

| Regel van de tegel | Koers / winst | Winst per aandeel | Beurswaarde |
|---|---|---|---|
| Periode | winst 2025 | 2025 | Controle met kwartaalcijfer van 30 september 2026 |
| Getal | **15,9** | **3,00** USD | **250.070** miljoen EUR |
| Vergelijking | Koers 44,62 EUR op 21 december 2026, tegenover 2,80 EUR winst per aandeel | In 2024 2,53 USD | 44,62 EUR × 5.604.436.725 aandelen |
| Status | Alleen een voorbehoud, zoals "Winst uit voortgezette activiteiten" | Hetzelfde voorbehoud | Peildatum onbekend. Latere inkoop, intrekking of uitgifte kan ontbreken |

Daaronder staat **Bekijk bedragen**, ingeklapt. De tabel volgt de berekening: koers, winst
per aandeel van beide jaren, wisselkoers, winst in de valuta van de koers, koers / winst,
aantal aandelen en beurswaarde. Er is geen grafiek en geen periodekeuze.

Bij een bank of verzekeraar meldt Prijs dat deze stap alleen reguliere ondernemingen dekt.

### Notatie

Het ontwerp legt nog geen notatie per aandeel vast. Voor deze stap geldt:

- Koers en winst per aandeel hebben twee decimalen en de valutacode erachter.
  Een koers met meer decimalen in de bron behoudt die onder **Bekijk bedragen**.
- Koers / winst heeft één decimaal en geen eenheid.
- Bij Shell in Londen blijft in de kop **noteert in GBX** staan. De tegel toont
  37,23 GBP en **Bekijk bedragen** toont ook de oorspronkelijke 3.722,5 GBX.
  Reken met 37,225 GBP. De winst per aandeel blijft zichtbaar in USD.
- De koersdatum staat voluit. De beurswaarde staat in miljoenen, zoals andere bedragen.

## Methode

**Winst per aandeel.** Neem de verwaterde winst per aandeel over het laatste
boekjaar rechtstreeks uit de ESEF- of SEC/XBRL-publicatie
(`DilutedEarningsLossPerShare`, `EarningsPerShareDiluted`). Reken haar niet zelf uit.
Meldt een publicatie alleen de winst per aandeel uit voortgezette activiteiten,
zoals Shell, gebruik dan die en zeg dat erbij. Neem het vorige jaar uit dezelfde
publicatie, zodat beide jaren op dezelfde basis staan. Gebruik per jaar alleen
een bedrag dat voor alle soorten geldt of aantoonbaar bij de gekozen soort hoort.

**Koers.** Gebruik de slotkoers van de gekozen notering, zonder correctie voor dividend.
Londen noteert in pence: 3.722,5 GBX is 37,225 GBP. Bij het openen van Prijs haalt de applicatie
een nieuwe koers op als de bewaarde koers niet van vandaag is opgehaald.
Mislukt dat, dan blijft de vorige koers staan, met haar datum en de melding.
De jaarcijfers worden daarvoor niet opnieuw opgehaald.

**Wisselkoers.** Zijn koers en winst in verschillende valuta, reken dan de winst om
naar de valuta van de koers. Gebruik de wisselkoers van de koersdatum en toon die.
Ontbreekt die dag, dan blijft koers / winst open.

**Eenheid en soort.** Gebruik de CFI-code uit ESMA FIRDS voor de ISIN van
de gekozen notering. De eerste twee letters onderscheiden onder meer gewone
aandelen (`ES`), preferente aandelen (`EP`) en certificaten (`ED`).
[Ophalen](../../../../backend/aimm/ophalen/esef.py) bevraagt FIRDS nu alleen
als terugval voor de LEI. Ook bij een bekende LEI moet de soort van het
gekozen effect herkenbaar zijn. De code zegt niet hoeveel soorten de
onderneming heeft.

**Beurswaarde.** Vermenigvuldig de koers met het aantal uitstaande aandelen
uit de levering. Doe dit alleen als AIMM automatisch uit een publieke bron kan vaststellen dat
uitsluitend de gekozen soort uitstaat. De CFI-code en de vergelijking van
aantallen volstaan daarvoor niet.

- Bij SEC geldt het laatste `dei:EntityCommonStockSharesOutstanding` met
  een peildatum tot en met de koersdatum. Gebruik geen deel van het totaal.
- Gebruik anders [EODHD](https://eodhd.com/financial-academy/financial-faq/fundamentals-glossary-common-stock)
  `SharesStats.SharesOutstanding`. Vergelijk dit met het nieuwste gedateerde
  `commonStockSharesOutstanding` in `Financials.Balance_Sheet.quarterly`.
  Liggen de aantallen dicht bij elkaar en is er sindsdien geen splitsing
  geweest, dan slaagt de aantallencontrole. Toon de kwartaaldatum als controledatum.
  Meld dat de peildatum onbekend is en dat inkoop, intrekking of uitgifte
  na de controledatum mogelijk ontbreekt. Onder **Herkomst**
  zie ik beide aantallen en de ophaaldatum. Het kwartaalcijfer kan een
  gemiddelde of verwaterd aantal zijn en dient alleen ter controle.
  Beide cijfers komen van EODHD, dus de controle is niet onafhankelijk.

De koers hoort bij de notering, de winst per aandeel bij de onderneming en de aandelensoort.
Gebruik de [gedeelde jaarcijfers](../../../../CLAUDE.md#architectuur) van die
onderneming. Normalisatie voegt de winst per aandeel uit de opgeslagen
publicatie toe. De applicatie kan die levering opnieuw laten verwerken
zonder de jaarstukken op te halen. Prijs krijgt een eigen analyse-uitkomst.
De bestaande jaarcijfers en uitkomsten van Verdienkracht blijven gelijk.

## Wanneer een uitkomst open blijft

Onder **Herkomst** kan ik nagaan welke eenheid ik op mijn beurs verhandel.
Gegevens van een andere notering in de gedeelde levering bewijzen dat niet.
Bij twijfel zie ik de reden en blijven de koers en alle zelfstandig bruikbare
bedragen zichtbaar, met hun eigen eenheid.

| Situatie | Wat ik zie |
|---|---|
| Verlies of nul winst | Het verlies of de nulwinst per aandeel. Koers / winst is dan niet zinvol |
| 09m meldt een waarschijnlijk nieuw verslag of een ontbrekend boekjaar | Bij koers / winst dezelfde waarschuwing als op Verdienkracht |
| Certificaat (ADR) of niet vast te stellen dat ik één aandeel verhandel | Koers / winst en beurswaarde open |
| Splitsing in de controleperiode van de winst | Koers / winst open, met de splitsingsdatum |
| Splitsing in de controleperiode van het aantal | Beurswaarde open, met de splitsingsdatum |
| Meer soorten aandelen of onzeker hoeveel soorten uitstaan, een onvolledig aantal of een ontbrekend of te sterk afwijkend controlecijfer bij EODHD | Beurswaarde open. Koers / winst kan blijven staan als de winst bij mijn soort past |

Controleer voor beide berekeningen afzonderlijk of de aandelenbasis gelijk is
gebleven tot en met de koersdatum, ook bij een koers die nieuwer is dan de levering.

- **Winst per aandeel.** Controleer vanaf publicatie. Is de publicatiedatum
  onzeker, controleer dan vanaf het boekjaareinde. Bij ESEF is
  [`date_added`](../../../../backend/aimm/normalisatie/lezers/esef.py) alleen de registratiedatum.
- **Aantal.** Controleer bij SEC na de peildatum van het aantal en bij
  EODHD na de datum van het kwartaalcijfer.

Ontbreekt voor een berekening uitsluitsel, laat die open met de reden.
[EODHD](https://eodhd.com/financial-apis-blog/new-api-economic-financial-calendar-feed)
biedt de splitsingshistorie apart van de jaarcijfers aan.

## Bronproef

Gedaan op 22 december 2026 met de slotkoersen van 21 december.
De proef met 20 leveringen en vier aandelen in de app is aangevuld met de hieronder gelinkte publicaties.

- Alle tien reguliere ondernemingen in de broncache melden een verwaterde winst
  per aandeel als los XBRL-bedrag. Er is geen tekstherkenning nodig.
- **CFI per ISIN.** Erwin vond in FIRDS `ES` bij Shell Amsterdam, Ahold,
  Sligro, ASML, TotalEnergies, Heineken, Netflix en het gewone aandeel
  Volkswagen. Shell New York (`US7802593050`) en Novo Nordisk (`US6701002056`)
  gaven `ED`, Volkswagen preferent (`DE0007664039`) gaf `EP`. Of FIRDS alle
  Amerikaanse aandelen dekt is niet getoetst.
- **Automatisch beschikbaar in ESEF.** De JSON-publicaties in de broncache bevatten
  alle drie `ifrs-full:DisclosureOfIssuedCapitalExplanatory`. Ahold 2025
  noemt expliciet 100% gewone aandelen. Shell 2025 toont het verloop van het
  gewone aandelenkapitaal. Sligro 2024 noemt gelijke stem- en dividendrechten
  zonder de soort te benoemen. Hetzelfde tekstblok vinden bewijst dus nog
  niet automatisch dat alleen de gekozen soort uitstaat. Volkswagen ontbrak
  in de selectie. De volgende publicaties zijn handmatig geraadpleegd.
- **Eén soort in Amsterdam.** [Shell 2025](https://www.shell.com/investors/results-and-reporting/annual-report/_jcr_content/root/main/section_2113846431/link_list/links/item6.stream/1773292256746/543dfa9bd532f695e4cc282b0e19080eb2e61f00/additional-information-ar25.pdf#page=2)
  meldt één soort gewone aandelen. Bij [Ahold Delhaize, noot 21](https://media.aholddelhaize.com/media/xiknotj4/financial-statements-and-sustainability-notes.pdf#page=35)
  bestond op 28 december 2025 het volledige geplaatste kapitaal uit gewone
  aandelen. Er stonden geen preferente aandelen uit.
  [Sligro](https://www.sligrofoodgroup.nl/sites/default/files/pdf/aandeelhoudersvergadering/2026/Mededeling%20aantal%20geplaatste%20aandelen%20en%20stemrechten%20Sligro%20Food%20Group%20N.V..pdf)
  meldde op 15 april 2026 uitsluitend gewone aandelen. Na de
  [intrekking op 21 augustus](https://sligrofoodgroup.nl/nl/aandeleninkoopprogramma)
  waren er nog 42.308.257 uitgegeven. Dat is minder dan het EODHD-aantal
  hieronder. De twee gelijke cijfers bevestigen dus niet dat dit aantal in december nog klopt.
- **Aantallen in de broncache** (opgave van de eigenaar). De Amsterdamse
  leveringen bevatten de volgende EODHD-aantallen en kwartaalcijfers.

  | Levering | SharesOutstanding | Kwartaalcijfer | Controledatum | Verschil |
  |---|---:|---:|---|---:|
  | Shell (`SHELL.AS`) | 5.604.436.725 | 5.651.300.000 | 30 september 2026 | 0,8% |
  | Ahold Delhaize | 873.011.999 | 881.000.000 | 30 september 2026 | 0,9% |
  | Sligro | 44.016.815 | 44.016.815 | 30 juni 2026 | 0,0% |

  De Londense levering van Shell bevat afgerond 5.602 miljoen aandelen.
  Bij ASML was de vergelijking in miljoenen 385 tegenover 384 en bij
  TotalEnergies 2.180 tegenover 2.258. Bij alle tien reguliere Europese
  ondernemingen bleef het verschil binnen 3,5%. De bouwer kiest de marge
  die deze gevallen doorlaat en Nike (1.204 tegenover 1.487) en Alphabet
  (5.888 tegenover 12.368) afwijst. Die laatste twee illustreren het risico
  van een deel van het totaal. Bij SEC blijft het SEC-aantal bepalend.
  Bij Nike en Alphabet blijft de beurswaarde open wegens meerdere soorten.
- **[Volkswagen 2025](https://annualreport2025.volkswagen-group.com/notes/income-statement-disclosures/earnings-per-share.html)**
  meldt verwaterd 13,29 EUR per gewoon aandeel en 13,35 EUR per preferent aandeel.
  Zonder koppeling aan de soort blijven de bijbehorende winst per aandeel en
  koers / winst open. De beurswaarde blijft wegens de twee soorten ook open
  als de aantallen overeenkomen. De EODHD-aantallen zijn hier niet onderzocht.
- **SEC-voorblad.** [Netflix](https://www.sec.gov/Archives/edgar/data/1065280/000106528026000291/R1.htm)
  meldt voor NFLX op Nasdaq gewoon aandeel en op 30 september 2026 één
  totaal van 4.106.325.903 uitstaande aandelen. De
  [balans](https://www.sec.gov/Archives/edgar/data/1065280/000106528026000291/nflx-20260930.htm)
  bevestigt dat totaal voor de enige uitstaande soort. Bij 63,07 USD is dat
  258.986 miljoen USD. [Shell](https://www.sec.gov/Archives/edgar/data/1306965/000162828026017024/R1.htm)
  vermeldt voor SHEL op de NYSE een certificaat voor twee gewone aandelen.
- **Splitsing.** Netflix splitste op 17 november 2025 tien voor één. De publicatie over
  2025 meldt 2024 als 1,98. De oude publicatie meldt 19,83. Daarom komt het vorige
  jaar uit dezelfde publicatie.
- **Niet beproefd:** een Amerikaans certificaat met jaarcijfers in AIMM en een verlies
  in het laatste boekjaar.

## Acceptatietest eigenaar

Open de vier aandelen in **Mijn aandelen** en kies **Prijs**. Controleer de winst
per aandeel voor het genoemde boekjaar. Reken koers / winst na met de ongeronde
koers en zo nodig de wisselkoers uit **Bekijk bedragen**.
Bij de slotkoersen en wisselkoers van 21 december 2026 verwacht ik bij alle vier
de aandelen de koers / winst uit de tabel. Bij een nieuwere slotkoers verwacht
ik eveneens koers / winst als de benodigde wisselkoers van de koersdatum beschikbaar
is. Ontbreekt die wisselkoers, dan blijft koers / winst open met de reden en zie
ik de gedateerde koers en de winst per aandeel in hun eigen valuta.
Controleer de CFI-code onder **Herkomst**. Ontbreekt automatisch bewijs dat alleen de gekozen soort
uitstaat, dan blijft de beurswaarde open en zie ik waarom.

Met dat bewijs verwacht ik bij de slotkoersen van 21 december 2026 en de
aantallen uit de bronproef de beurswaarden in de tabel. Controleer de bron
van het bewijs onder **Herkomst**. Reken de beurswaarde na met de getoonde
koers en het volledige aantal uit de gebruikte levering. Dat geldt
ook bij een nieuwere koers of als Shell Amsterdam de Londense levering deelt.
Bij Shell en Ahold zie ik 30 september 2026 als controledatum, bij Sligro
30 juni 2026. Bij Netflix zie ik de peildatum 30 september 2026.

| Aandeel | Koers | Winst per aandeel (jaar ervoor) | Koers / winst | Beurswaarde bij bewijs van één soort, miljoen |
|---|---:|---:|---:|---:|
| Ahold Delhaize · Amsterdam | 35,70 EUR | 2025: 2,50 EUR (1,89) | 14,3 | 31.167 EUR |
| Shell · Amsterdam | 44,62 EUR | 2025: 3,00 USD (2,53) | 15,9 | 250.070 EUR |
| Sligro · Amsterdam | 9,13 EUR | 2024: 0,54 EUR (0,14) | 16,9 | 402 EUR |
| Netflix · VS | 63,07 USD | 2025: 2,53 USD (1,98) | 24,9 | 258.986 USD |

1. **Shell.** De wisselkoers van 21 december is 1,07044 USD per EUR. De winst is
   dan 2,80 EUR per aandeel. Ik zie dat het om voortgezette activiteiten gaat.
2. **Sligro.** Bij de cijfers tot 2024 zie ik voor 2025 dezelfde waarschuwing als op Verdienkracht.
   Als AIMM een beurswaarde toont, zie ik dat wijzigingen na 30 juni kunnen ontbreken.
   De 402 miljoen EUR toetst alleen de berekening met de levering.
   Zonder latere uitgifte is bij 9,13 EUR na de intrekking hoogstens
   42.308.257 × 9,13 EUR ≈ 386 miljoen EUR mogelijk.
3. **Netflix.** Het vorige jaar is 1,98 en niet 19,83.
4. Kies bij Shell **10 jaar** op Verdienkracht. Noteer **Opgehaald op** en het
   verschil over 2025 in **Investeert het bedrijf meer dan vervanging vraagt?**.
   Open **Prijs** opnieuw.
   Controleer de datum van de laatste slotkoers en ga terug naar Verdienkracht.
   De periode, de ophaaltijd, het verschil en de aanduiding **afgeleid uit tabel**
   zijn gelijk gebleven.
5. Bekijk Prijs op een telefoon. Koersdatum, valuta en boekjaar blijven leesbaar.

**Proef in de Loop.** De [standaardselectie](../../../../README.md#de-broncache-koppelen)
bevat de jaarstukken van Shell bij de Londense notering. Gebruik die notering
voor de proef in pence. De selectie bevat geen reeks slotkoersen. Reken met de
volgende vaste slotkoersen van 21 december 2026 zonder ze op te halen.

| Aandeel | Koers | Winst per aandeel | Verwacht |
|---|---:|---:|---|
| Shell · Londen | 3.722,5 GBX, 1,27725 USD per GBP | 2025: 3,00 USD | 15,8 |
| TotalEnergies | 77,95 EUR, 1,07044 USD per EUR | 2025: 5,78 USD | 14,4 |
| Apple | 342,01 USD | 2026: 8,98 USD | 38,1 |
| Nike | 32,39 USD | 2026: 2,10 USD | 15,4, beurswaarde open |
| Alphabet | 290,16 USD | 2025: 10,81 USD | 26,8, beurswaarde open |
| Genuine Parts | 116,85 USD | 2025: 0,47 USD (6,47) | 248,6; het vorige jaar laat zien dat 2025 uitzonderlijk is |

Bij Shell levert 37,225 × 1,27725 / 3,00 afgerond **15,8** op. Wie eerst
afrondt op 37,23 GBP komt op **15,9**. Controleer ook dat bij
[ING en NN](../06b-navigatie-per-aandeel/spec.md#proef-in-de-loop) de melding
op Prijs staat en hun eigen maatstaven op Verdienkracht behouden blijven.

Controleer vóór acceptatie dat AIMM bij de vier aandelen en **Shell · New York**
de CFI-code automatisch uit FIRDS haalt voor de ISIN van de gekozen notering.
Wijs het gebruikte veld aan bij **Herkomst**. Gebruik voor beide Shell-noteringen
dezelfde Londense jaarstukken. In Amsterdam verwacht ik **15,9** bij de genoemde
invoer. In New York blijven beide berekeningen open wegens het certificaat.
Een handmatig ingevoerde of onbekende eenheid volstaat voor deze proef niet.
Laat voor elk van de vier aandelen zien welke publieke bron AIMM automatisch
heeft geraadpleegd en waarom die wel of niet bewijst dat alleen de gekozen
soort uitstaat. Gebruik waar mogelijk **Herkomst**. Handmatig vastgelegd
bewijs per onderneming volstaat niet.

Beproef Volkswagen met gelijke EODHD-aantallen als aangepaste invoer.
De beurswaarde blijft open wegens de twee soorten.

Gebruik voor Shell Amsterdam als aangepaste proefinvoer de aantallen van
`SHELL.AS` uit de bronproef en de koers van 44,62 EUR. Met bronbewijs dat
alleen gewone aandelen uitstaan toont de tegel **250.070 miljoen EUR**,
30 september 2026 als controledatum en de melding over de onbekende peildatum
en mogelijke latere wijzigingen. Laat alleen dat bewijs weg. De beurswaarde
blijft dan open met die reden. Koers / winst is in beide gevallen **15,9**.

Gebruik voor de vaste koersen vastgelegde brongegevens over de eenheid en
splitsingen tot en met de koersdatum. Beproef met aangepaste invoer een verlies,
een mislukte koersopvraag en een splitsing na publicatie en na het ophalen van
het aantal. Bij een levering van vóór de splitsing en een koers erna zie ik
de koers en de gepubliceerde winst per aandeel. Koers / winst en beurswaarde
blijven open met de splitsingsdatum, of met de reden als de splitsingshistorie
niet tot de koersdatum reikt.
Laat bij ESEF de publicatiedatum weg en zet de splitsing na het boekjaareinde
maar vóór registratie. Koers / winst blijft open. Een EODHD-aantal met een passend kwartaalcijfer van
na de splitsing blijft bruikbaar voor de beurswaarde.

## Buiten deze stap

- Winst over de laatste vier kwartalen en verwachte winst. Europese kwartaalcijfers
  staan niet in ESEF. Hierdoor kan koers / winst afwijken van andere sites:
  zij gebruiken vaak de laatste twaalf maanden.
- Het koersverloop met periodekeuze. Dat volgt in
  [stap 07a](../../../../docs/roadmap.md#eerst-de-winst-toetsen-en-de-prijs-zichtbaar-maken).
- Dividendrendement, ondernemingswaarde en een oordeel over de prijs.
- Banken en verzekeraars.
- Beurswaarde bij meer soorten aandelen en de omrekening van certificaten.
