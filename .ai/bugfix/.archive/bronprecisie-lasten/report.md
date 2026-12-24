# Nauwkeurigheid van afschrijvingen en leaselasten uit de bron

## Symptoom

Bij de aansluiting op een mutatiestaat kan AIMM een tegenspraak wegmiddelen.
Op 074ceef accepteert de vergelijking in
[afschrijvingen](../../../../backend/aimm/normalisatie/ondernemingen/afschrijvingen.py)
1.240.000 tegenover 1.000.000 bij een stap van één in de staat, ook als het
rechtstreekse feit tot op de eenheid is gerapporteerd. De eindnullen geven
het feit onterecht een half miljoen speling. Dit is een tegenproef. Een
verkeerd beleggersoordeel bij een echte publicatie is nog niet aangetoond.

## Oorzaak

De ESEF-lezer levert de gerapporteerde nauwkeurigheid. De kasopgave kent de
marges per feit. Bij selectie voor de vergelijkbare afschrijvingen verdwijnt
die informatie. De vergelijking schat de nauwkeurigheid van het andere
bedrag uit deelbaarheid door machten van tien. Dat raakt zowel afschrijvingen
als de jaarlast op gebruiksrechten, ook bij bedragen uit toegestane tabellen.

## Gewenst gedrag

- Vergelijk met de precisie die hoort bij de werkelijk gebruikte bronposten
  van dezelfde publicatie, periode, eenheid en groep. Gebruik bij XBRL de
  opgegeven nauwkeurigheid. Hergebruik de aanwezige berekening van de marge
  waar de betekenis gelijk is. Exacte feiten krijgen geen extra ruimte.
  Ga bij tabellen uit van de bewezen schaal en weergegeven precisie.
  Onbekende precisie en eindnullen rechtvaardigen geen extra marge.
- Direct bewijs houdt voorrang. Ontbrekend bewijs mag worden aangevuld.
  Bij een materiële tegenspraak blijft alleen de afhankelijke uitkomst open
  met herkomst en reden. Een mutatiestaat volstaat dan alleen als die de
  tegenspraak aantoonbaar oplost. Voor hetzelfde boekjaar en dezelfde groep
  gaat een volledige, sluitende publicatie voor als die volgens de bestaande
  [publicatievolgorde](../../../../backend/aimm/normalisatie/publicaties.py)
  aantoonbaar later is. Een eerdere publicatie of een publicatie met
  onzekere volgorde heft de tegenspraak niet op.
- Beperk het werk tot de aansluiting van deze lasten en dezelfde fout waar
  die bij aansluitingen in Normalisatie aantoonbaar terugkeert.
  Geen nieuwe tabelvormen, teksttoestemmingen of
  uitzonderingen per onderneming. Geen uitbreiding van de bronopvraag.
  Geef de voorkeur aan de kleinste oplossing die voor kwaliteit en prijs volstaat.

## Acceptatie

1. Toon met dezelfde bedragen maar verschillende bronprecisie dat de afwijking
   bij nauwkeurige rapportage wordt ontdekt en een door beide bronnen verklaarde
   afronding blijft toegestaan. Laat zien dat dezelfde regel geldt voor de
   leaselast en dat nullen, ook bij nul zelf, de marge niet bepalen.
   Toon dat bij een onverklaarde tegenspraak in de nieuwste publicatie de
   vervangingsbehoefte en het verschil met de investeringen openblijven met
   reden, ook als de mutatiestaat of een eerdere publicatie een bedrag biedt.
   De vaststaande investeringen blijven zichtbaar. Keer voor dezelfde groep
   en hetzelfde boekjaar de publicatievolgorde om en toon dat beide uitkomsten
   dan volgen uit de aantoonbaar latere, volledige en sluitende publicatie.
   Behoud het bestaande bewijs voor sluitende tabellen en tegenstrijdige posten.
   Breid alleen de kleinste relevante proef uit.
2. Vergelijk op de opgeslagen selectie en het register normalisatie en gevolgen
   voor Verdienkracht en Prijs. Verklaar iedere gewijzigde beleggersuitkomst
   vanuit de bron, inclusief eventuele grenzen. Controleer bij Shell en Ahold
   het verschil tussen investeringen en vervanging met zijn tabelvoorbehoud.
   Geen verandering op echte invoer is een geldige uitkomst van deze correctie.
3. Laat zien dat ook bestaande opgeslagen reeksen de correctie bij de gebruikelijke
   herberekening krijgen. Gebruik bij acceptatie het bewijs van dezelfde versie.

## Reparatie

**Oorzaak.** De selectie voor de vergelijkbare afschrijvingen gaf alleen bedragen door. De vergelijking
schatte de marge daarna uit eindnullen, en gaf de leaselast ook de marge van de immateriële staat.
Daarnaast telde een tegenspraak als ontbrekend bewijs. De mutatiestaat of een eerdere publicatie kon
haar daardoor vervangen.

**Herstel**, in [afschrijvingen](../../../../backend/aimm/normalisatie/ondernemingen/afschrijvingen.py):

- Elk bedrag houdt de marge van zijn eigen bron: bij XBRL de opgegeven nauwkeurigheid, bij tabellen en
  voetnoten een halve gedrukte eenheid per opgetelde regel. Zonder opgave is de marge nul.
- De bestaande vergelijking van twee afrondingen uit de banktoelichting staat nu als `zelfde_bedrag` in
  [xbrl](../../../../backend/aimm/normalisatie/lezers/xbrl.py). Beide gebruiken haar. Twee even grof
  afgeronde bedragen die een volle stap verschillen, spreken elkaar tegen.
- Een tegenspraak is geen ontbrekend bewijs meer. Alleen een aantoonbaar latere, volledige en sluitende
  publicatie heft haar op. Anders blijft de vervangingsbehoefte open met reden en bronbedragen.
- `PUBLICATIEKEUZE` is 109, zodat opgeslagen reeksen opnieuw worden berekend.

**Routes.** Dezelfde regel geldt voor de directe posten, de tabel met afschrijvingen, de leasetabel met
voetnootcorrectie, de mutatiestaat als tegenproef en als aanvulling, twee verschillende mutatiestaten en
twee waarden voor hetzelfde XBRL-begrip. US GAAP kent deze aansluiting niet. In de overige aansluitingen
van Normalisatie is geen marge uit eindnullen gevonden.

**Bewijs**

| Proef | Uitkomst |
|---|---|
| `test_afschrijvingen.py`: zelfde bedragen met andere precisie, leaselast, nul, publicatievolgorde | Slaagt. Op de oude code zakken de twee uitgebreide proeven |
| `check.sh` met database en TypeScript, `architectuur.sh` | 284 tests geslaagd, geen schendingen |
| `vergelijk.sh 26e6b96` op `loop-65` | 20 leveringen, alleen `publicatiekeuze` verschilt, 0 overige verschillen. De exitstatus is daardoor 1 |
| Eigen vergelijking op `loop-65` en het hele register | 35 leveringen, jaarcijfers en analyse van Verdienkracht gelijk |
| Opgeslagen reeksen van Shell en Ahold met versie 108 en een fout bedrag, daarna `werk_bij` | Beide reeksen en analyses zijn weer gelijk aan een nieuwe berekening |

Shell houdt over 2025 een verschil van 2.029 miljoen dollar (2024: 1.899) en Ahold van 378 miljoen euro
(2024: 155), beide met de status "afgeleid uit tabel". Geen enkele beleggersuitkomst wijzigt. Prijs
rekent met dezelfde, ongewijzigde jaarcijfers en is niet apart doorgerekend.

De proef door de hele keten gebruikt de echte levering van Shell met toegevoegde feiten en staten voor 2024:

| Toegevoegd (miljoen dollar) | Oud | Nieuw |
|---|---|---|
| Twee leaselasten in een verslag over 2025, met of zonder mutatiestaat | Verschil 1.899 | Open met reden, investeringen 19.601 zichtbaar |
| Dezelfde tegenspraak in een verslag over 2024 | Verschil 1.899 | Verschil 1.899 uit het latere verslag |
| Leaselast 5.000 op honderd miljoen nauwkeurig, staat 5.001 | Niet gemeten | Toegestaan |
| Leaselast 5.000 op een miljoen nauwkeurig of exact, staat 5.001 | Niet gemeten | Open met reden |

**Grenzen**

- In de broncache bereikt geen publicatie de vergelijking met een mutatiestaat zo dat een uitkomst wijzigt.
  Het herstel rust daar op nagebouwde en aangepaste invoer.
- Meldt een publicatie hetzelfde begrip met twee waarden, dan blijft het bedrag open, ook als afronding dat
  zou kunnen verklaren. De lezer bewaart per begrip alleen de kleinste marge. In de cache komt dit bij deze
  begrippen niet voor.
- Een directe post gaat nog steeds voor op een tabel in dezelfde publicatie. AIMM vergelijkt die twee niet.
- Tussen publicaties met een onzekere volgorde blijft gelijkheid exact, zoals voorheen. Dat kan een
  bedrag openlaten, maar verbergt geen tegenspraak.

### Vervolg op R1-F1 tot en met R1-F5

**Oorzaak.** Twee keuzes maakten de vijf fouten mogelijk. De precisie ging nog verloren vóór de
vergelijking: per rij de kleinste eenheid, per XBRL-begrip de kleinste marge. En onvolledig bewijs werd
beoordeeld vóór het bruikbare bewijs, zodat het een tegenspraak kon wissen.

**Herstel**

- Elke cel en elk feit houdt de eigen marge tot de vergelijking, ook binnen de optelling van tabellen en
  mutatiestaten. Een streepje geeft geen marge. Herhaalde feiten gaan door de bestaande `beste_feit`.
- Eerst worden de bruikbare bedragen onderling en met de staat vergeleken. Pas daarna houdt een
  onbruikbare regel het bedrag open.
- Twee tegenstrijdige mutatiestaten laten het bedrag open, ook naast directe posten.
- Een totaal met "of which" sluit binnen de afronding aan op het XBRL-totaal. Een groter verschil is een
  tegenspraak en geen ontbrekend bewijs.
- `PUBLICATIEKEUZE` is 110. Dit vervangt 109 hierboven. Ook de grens over twee waarden voor hetzelfde
  begrip vervalt: afronding die het verschil verklaart, is nu toegestaan.

**Reproductie** (vervanging in miljoenen, zelfde invoer op beide versies)

| Bevinding | Vorige bouw | Nu |
|---|---|---|
| F1: twee sluitende staten tegenover directe posten | 1.900 | Open |
| F2: leaselasten 30 en 40 met een onverklaarde voetnoot ernaast, eerdere publicatie volledig | 70 | Open met reden |
| F3: tabel 100, XBRL exact 100,2 | Open | 60 |
| F3: tabel 120, XBRL 100, eerdere publicatie volledig | 70 | Open met reden |
| F4: ander jaar gedrukt als 80 of 80,0 | 70 of open | 70 in beide gevallen |
| F5: leaselast 240 en 239,7, elk met eigen afronding | Open | 2.200,3 |
| F5: leaselast 240 en 220 | Open | Open |

F5 is ook door de ESEF-lezer gehaald met herhaalde feiten in de verslagen van Shell over 2025: 5.200 op
honderd miljoen en 5.248 op een miljoen nauwkeurig geeft 16.918, 5.000 en 5.248 op een miljoen blijft open.

**Controle.** `check.sh` met database: 284 tests geslaagd. Daarna is alleen de proef voor F1 verbeterd,
omdat haar tweede staat niet sloot; `test_afschrijvingen.py` slaagt opnieuw. `architectuur.sh` geeft geen
schendingen. Op `loop-65` en het register zijn jaarcijfers en Verdienkracht van alle 35 leveringen gelijk
aan startversie 26e6b96. Opgeslagen reeksen van Shell en Ahold met versie 109 en een fout bedrag zijn na
`werk_bij` weer juist: 16.918 en 2.186.

**Resterende grenzen**

- Melden twee verschillende XBRL-begrippen elk een ander totaal met waardeverminderingen, dan geldt dat
  als ontbrekend totaal. Een mutatiestaat of eerdere publicatie mag dan nog aanvullen.
- Sluit een tabel aan op het XBRL-totaal, dan beslist die. Een andere tabel met een afwijkend totaal
  houdt het bedrag dan niet open.
- Een regel met "of which" die ongemerkt een deel van de groep betreft, kan een bedrag onnodig openlaten.
- Een subtotaal van waardeverminderingen moet nog exact kloppen. Anders blijft het bedrag open.

### Vervolg op R2-F1 tot en met R2-F3

**Oorzaak.** De code koos eerst een bron op voorrang en vergeleek pas daarna. Bewijs dat bij die keuze
afviel, kon geen tegenspraak meer geven. De eerdere stap herstelde dat per geval en niet in de volgorde.
De herkomst zocht een feit alleen op begrip en periode en toonde daardoor altijd de eerste herhaling.

**Herstel**

- Alle bruikbare jaarlasten uit de toelichting op leases worden vergeleken voordat de uitdrukkelijke regel
  voorgaat. Een onleesbare regel verdringt ze niet meer.
- Alle waarden, begrippen en "of which"-totalen voor het groepstotaal worden vergeleken voordat een tabel
  telt. Een aansluitende tabel verbergt een ander groepstotaal niet meer.
- Mutatiestaten worden vergeleken voordat hun volledigheid telt.
- De herkomst toont de herhaling die het gebruikte bedrag noemt, met haar eigen id en link.
- `PUBLICATIEKEUZE` is 111.

Dit vervangt de eerste twee resterende grenzen hierboven.

**Reproductie** (miljoenen; de eerdere publicatie is volledig en geeft 70)

| Invoer in de nieuwste publicatie | Vorige bouw | Nu |
|---|---|---|
| Leasetabellen 30 en 40, onleesbare uitdrukkelijke regel 35 | 70 | Open met reden |
| Uitdrukkelijke regel 30, leasetabel 40 | 70 | Open met reden |
| Alleen de onleesbare regel 35, dus ontbrekend bewijs | 70 | 70 |
| Eén XBRL-begrip met 100 en 120 | 70 | Open met reden |
| Twee XBRL-begrippen voor het totaal, 100 en 120 | 70 | Open met reden |
| Tabellen met 100 en 120 naast XBRL 100 | 60 | Open met reden |
| Twee strijdige materiële staten zonder immateriële staat | Open, andere reden | Open met deze reden |

Door de ESEF-lezer, met toegevoegde feiten in de verslagen van Shell over 2025: leaselasten van 5.200 op
honderd miljoen en 5.248 op een miljoen geven 16.918, en de herkomst toont het feit van 5.248. Bij 5.000 en
5.248 blijft de vervanging open en toont de herkomst beide feiten. De investeringen blijven zichtbaar.

**Controle**

`check.sh` met database: 285 tests geslaagd, inclusief de eerdere gevallen F1 tot en met F5.
`architectuur.sh`: geen schendingen. Op `loop-65` en het hele register zijn jaarcijfers, herkomst en
Verdienkracht van alle 35 leveringen per veld gelijk aan startversie 26e6b96. Prijs is niet apart
doorgerekend; zij gebruikt dezelfde jaarcijfers. Opgeslagen reeksen van Shell en Ahold met versie 110 en
een fout bedrag zijn na `werk_bij` weer juist. Het verschil over 2025 is 2.029 miljoen dollar en 378
miljoen euro, beide "afgeleid uit tabel".

**Resterende grenzen**

- Een directe XBRL-post voor de afschrijvingen of de leaselast gaat voor op een toelichtingstabel in dezelfde
  publicatie. AIMM vergelijkt haar wel met de mutatiestaten, niet met die tabel.
- Een regel in een leasetabel of met "of which" die ongemerkt een deel van de groep betreft, kan een bedrag
  onnodig openlaten.
- Een subtotaal van waardeverminderingen moet exact kloppen. Tussen publicaties met een onzekere volgorde
  geldt ook exacte gelijkheid. In beide gevallen blijft het bedrag anders open.

### Vervolg op R3-F1

**Oorzaak.** De margevergelijking was ook gebruikt voor een andere vraag: is de directe post misschien het
totaal met waardeverminderingen onder een andere naam? Bij een aansluiting laat afronding een bedrag toe.
Hier zorgde zij juist dat een geldig bedrag afviel, waarna een eerdere publicatie het vervangende bedrag gaf.

**Herstel.** Alleen exact hetzelfde bedrag wekt die twijfel, zoals in de startversie. `PUBLICATIEKEUZE`
is 112. De andere plaatsen met de margevergelijking toetsen wel een aansluiting: herhaalde bedragen, een
tabel met het XBRL-totaal en een bedrag met de mutatiestaat. Die zijn niet gewijzigd.

**Reproductie** (miljoenen; leaselast 30, de eerdere publicatie geeft 80)

| Invoer in de nieuwste publicatie | Startversie | Vorige bouw | Nu |
|---|---|---|---|
| Directe post 99,8, totaal 100 op hele miljoenen, waardevermindering 0,2 | 69,8 | 80 | 69,8 |
| Dezelfde bedragen, met de kaspost als directe post | 69,8 | 80 | 69,8 |
| Directe post gelijk aan het totaal van 100 | 80 | 80 | 80 |

**Controle.** `check.sh` met database: 285 tests geslaagd, met dit geval in de bestaande proef voor de
directe post. `architectuur.sh`: geen schendingen. Op `loop-65` en het hele register zijn jaarcijfers en
Verdienkracht van alle 35 leveringen gelijk aan startversie 26e6b96. Opgeslagen reeksen van Shell en Ahold
met versie 111 en een fout bedrag zijn na `werk_bij` weer juist, met een verschil over 2025 van 2.029 miljoen
dollar en 378 miljoen euro, beide "afgeleid uit tabel".

**Grens.** Zijn een directe post en het totaal hetzelfde bedrag met een andere afronding, dan geldt de post
als afzonderlijk. Zo werkte de startversie ook. In de broncache wijzigt hierdoor geen uitkomst.

<!-- promptmanager-loop-run-trace run=759 -->
### Runspoor AIMM #164

Dit runspoor vat het opgeslagen bewijs van AIMM #164 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #164
- Keten: `Bugfix`
- Branch: `delivery/run-759-bronprecisie-lasten` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `3fbda238097a`, spec `95f9a60e78ac`

#### Release

- Automatisch geaccepteerd op 2026-12-24 04:52:33 na een positieve acceptatieproef (item #13036).
- Releasecommit: `702e9ce24b19`
- Mergecommit: `818479c1e579`
- Gedeployde commit: `818479c1e579`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `3fbda238097a`, spec `95f9a60e78ac`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `3fbda238097a`, spec `95f9a60e78ac`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `3fbda238097a`, spec `95f9a60e78ac`
- Eerdere controlerondes: 3

#### Hoofdbranch

- Hoofdbranch `77a4b46b5e54` samengevoegd vóór de review: merge `de8e86f4b36d`
- Controles op het samengevoegde resultaat (item #13002): uitkomst green
- Hoofdbranch `760aeb326a57` samengevoegd vóór de review: merge `e13929532ea8`
- Controles op het samengevoegde resultaat (item #13010): uitkomst green
- Hoofdbranch `c0b9e5e49d5e` samengevoegd vóór de review: merge `cbf57dd7c84c`
- Controles op het samengevoegde resultaat (item #13020): uitkomst green

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 5, gecontroleerde versie inhoud `7e2a8daffe82`, spec `95f9a60e78ac`, bevindingen: 5
  - hoog: Twee sluitende mutatiestaten die elk afzonderlijk de directe posten tegenspreken, schakelen samen de tegenproef uit doordat 'strijd' alleen bij ontbrekend bewijs meetelt, waardoor mijn proef alsnog 1.900 miljoen vervanging toont terwijl beide staten 2.274,3 miljoen onderbouwen.
  - hoog: Een extra leaseregel met een onverklaarde voetnoot veroorzaakt al vóór de vergelijking een gewone '\_Open', waardoor twee leesbare tegenstrijdige jaarlasten van 30 en 40 miljoen in de nieuwste publicatie hun bescherming verliezen en de belegger alsnog 70 miljoen vervanging uit de eerdere publicatie …
  - hoog: Bij een uitsplitsing met ‘of which’ blijft exacte gelijkheid verplicht en geldt een afwijking als ontbrekend bewijs, waardoor een afgerond tabeltotaal van 100 tegenover exact 100,2 miljoen onterecht afvalt en bij een materieel verschil van 120 tegenover 100 miljoen een eerdere publicatie alsnog de …
  - hoog: De kleinste gedrukte eenheid van de hele rij bepaalt nog steeds de marge van de gekozen cel, waardoor in mijn proef uitsluitend het wijzigen van de weergave van 2024 van 80 naar 80,0 de verklaarbare aansluiting van 2025 laat omslaan van 70 miljoen vervanging naar open.
  - hoog: Bij herhaalde XBRL-feiten verdwijnt de marge per afzonderlijke waarde en behandelt '\_direct' elk waardeverschil als tegenspraak, zodat ook een op miljoenen afgeronde 240 en een op honderdduizenden afgeronde 239,7 miljoen de vervanging blokkeren hoewel de bestaande 'beste\_feit'-regel deze opgaven ve…
  - Tegelijk met de controles (item #13002): controles green in 67 s, review in 75 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `471f08d2cc86`, spec `95f9a60e78ac`, bevindingen: 3
  - hoog: Bij herhaalde XBRL-feiten kiest de berekening terecht 239,7 miljoen maar toont de herkomst het eerste feit van 240 miljoen, waardoor de belegger de vervanging niet kan narekenen en bij strijdige feiten van 220 en 240 miljoen zelfs tweemaal 240 miljoen als bewijs ziet.
  - hoog: Een onleesbare expliciete leaseregel van 35 miljoen met voetnoot verdringt vóór de vergelijking twee bruikbare jaarlasten van 30 en 40 miljoen uit bestaande leasetabellen, waardoor mijn proef alsnog 70 miljoen vervanging uit de eerdere publicatie toont.
  - hoog: Een materiële tegenspraak over het groepstotaal verdwijnt nog bij de selectie van afschrijvingen, waardoor mijn proef met twee exacte waarden van 100 en 120 miljoen voor hetzelfde XBRL-begrip 70 miljoen vervanging uit een eerdere publicatie toont en mijn proef met beide ‘of which’-totalen naast XBR…
  - Tegelijk met de controles (item #13010): controles green in 71 s, review in 70 s
- Reviewronde 3: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `f5ed2cb7380a`, spec `95f9a60e78ac`, bevindingen: 3
  - hoog: De nieuwe margevergelijking verwerpt een directe afschrijving van 99,8 miljoen zodra het totaal inclusief de afzonderlijk gemelde waardevermindering van 0,2 miljoen op hele miljoenen is afgerond naar 100, waardoor mijn proef bij 30 miljoen leaselast terugvalt op 80 miljoen vervanging uit de eerdere…
  - hoog: Twee ‘of which’-groepstotalen van 99,6 en 100,4 miljoen worden uitsluitend tegen het afgeronde XBRL-totaal van 100 miljoen getoetst, waardoor hun onderlinge tegenspraak verdwijnt na aftrek van dezelfde afgeronde waardevermindering van 10 miljoen en alleen de tabelvolgorde beslist of de belegger 59,…
  - middel: De selectie van leaseregels berekent dezelfde bedragen, voetnootcorrecties en herkomst opnieuw voor de voorkeursregels en vergelijkt die opnieuw met '\_eens', terwijl de eerste beoordeling per kandidaat ook voor de uiteindelijke selectie bruikbaar is.
  - Tegelijk met de controles (item #13020): controles green in 79 s, review in 84 s
- Reviewronde 4: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `3fbda238097a`, spec `95f9a60e78ac`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #13030): controles green in 68 s, review in 40 s

#### Acceptatieproeven

- Versie `702e9ce24b19`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
