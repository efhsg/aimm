# Rapportage schrijft zelf wat de analyse-uitkomst al levert

## Symptoom

Afwijking van de [Architectuur](../../../../CLAUDE.md#architectuur). De afspraak: "Rapportage toont de
opgeslagen analyse-uitkomst in gedeelde grafieken en tabellen met de betekenis en eenheden uit de
analyse."

De architectuuraudits van 28 en 29 december 2026 vonden de klasse "Rapportage legt betekenis vast".
Een inventaris van `frontend/app` op `main` (`7034c71`) telde 52 gevallen in 31 bestanden. Er is geen
fout bedrag gevonden en niets afwijkends op het scherm gezien.

Dit rapport is **deel 1** van het herstel: de gevallen waarin de analyse-uitkomst de naam, formule,
status of het voorbehoud al bevat en het scherm die toch zelf schrijft of afleidt. Deel 2 volgt apart:
wat het scherm zelf uitrekent, indeelt, per model kiest of uit tekst afleidt.

Voorbeelden, nagelezen in de code:

| Schermcode | Wat zij zelf schrijft of afleidt | Waar de uitkomst het al levert |
|---|---|---|
| [vergelijking.tsx](../../../../frontend/app/vergelijking.tsx) | plakt bij een bank "vóór belasting" achter de naam van de maat | `RENDEMENT` in [banken.py](../../../../backend/aimm/analyse/banken.py) |
| [rendement.tsx](../../../../frontend/app/verdienkracht/rendement.tsx) | stelt de titel "Rendement op … vóór belasting" samen als de kaart geen titel heeft | dezelfde naam in de uitkomst |
| [rapport.tsx](../../../../frontend/app/verdienkracht/rapport.tsx) | de formule van de operationele marge als vaste zin | `uitleg` in [ondernemingen.py](../../../../backend/aimm/analyse/ondernemingen.py) |
| [kerncijfers.tsx](../../../../frontend/app/verdienkracht/kerncijfers.tsx) | de namen "Operationele marge" en "Rendement op aangewend kapitaal" | `maat` en de maten van het kapitaal |
| [winstkwaliteit.tsx](../../../../frontend/app/verdienkracht/winstkwaliteit.tsx) | de staaf "Rente en dividend" | "Saldo van rente en dividend" in [kasstroom.py](../../../../backend/aimm/analyse/kasstroom.py) |
| [herinvestering.tsx](../../../../frontend/app/verdienkracht/herinvestering.tsx) | een eigen lijst met "gerapporteerd" en "geschat uit afschrijvingen" | `status` in [herinvestering.py](../../../../backend/aimm/analyse/herinvestering.py) |
| [index.tsx](../../../../frontend/app/verdienkracht/index.tsx) | een eigen voorbehoud voor een eerder opgeslagen uitkomst | `voorbehoud` per periode in de kerncijfers |
| [vergelijking.tsx](../../../../frontend/app/vergelijking.tsx) | de maatstaven per rekenmodel | `toetscijfers` geeft per model naam en formule |
| [dialoog/cijfers.tsx](../../../../frontend/app/dialoog/cijfers.tsx) | leest uit de schermtekst of een cijfer geschat is | de markering en status per cijfer in de uitkomst |

## Oorzaak

Analyse levert getallen en codes, en bij een deel van de maten ook naam, formule of uitleg. Elke kaart
heeft eigen woordenlijsten en zinnen. Waar de uitkomst het gegeven later ook ging leveren, bleef de
tekst in de kaart staan. Een eerder herstel
([rapportage-beslist-zelf](../rapportage-beslist-zelf/report.md)) behandelde vijf gevallen en
liet de rest staan. De architectuurcontrole ziet `frontend/app` niet.

## Gevolg

Een naam, formule of voorbehoud kan in Analyse wijzigen en op het scherm blijven staan. De belegger
leest dan een andere formule dan waarmee is gerekend. Het cijferpakket van de dialoog leest het scherm
terug, dus dezelfde tekst wordt ook invoer voor het model.

## Gewenst gedrag

Geen bedrag wijzigt. De bouwer kiest de bewerking.

1. **Het scherm leest wat de uitkomst al levert.** Bevat de opgeslagen uitkomst de naam, formule,
   status of het voorbehoud, dan toont het scherm die en schrijft het geen eigen versie. Dat geldt voor
   de voorbeelden hierboven en voor elk verwant geval dat de bouwer vindt.
2. **Geen nieuw veld.** Levert de uitkomst het gegeven niet, dan hoort het geval bij deel 2. Meld het
   in het bouwrapport en laat het staan.
3. **Vaste uitleg mag blijven.** `CLAUDE.md` staat vaste uitleg in Rapportage toe zolang zij niet
   afhangt van cijfers, rekenmodel, grondslag of brontekst. Verplaats zulke tekst niet.
4. **Zichtbare wijzigingen alleen waar de naam nu verschilt.** Bekend is één geval: de staaf
   "Rente en dividend" krijgt de naam uit de uitkomst. Noem elk ander geval in het bouwrapport. Op
   375 pixels breed breekt een naam alleen tussen woorden af.
5. **Het cijferpakket blijft gelijk**, op dezelfde gewijzigde namen na.

De klasse van dit deel is weg als de schermcode geen naam, formule, status of voorbehoud meer bevat
die de opgeslagen uitkomst voor dezelfde maat ook levert.

## Acceptatie

Te bewijzen met de twaalf aandelen in de app en de leveringen in de gedeelde broncache.

1. Open **Verdienkracht** van Ahold Delhaize (`AD.AS`). De tegels, de titel van de rendementskaart en
   de formule onder de marge tonen dezelfde tekst als op de startversie.
2. In de kaswaterval van Ahold Delhaize heet de staaf "Saldo van rente en dividend". Het bedrag is
   gelijk aan de startversie. Op 375 pixels breed loopt niets over.
3. Het lastigste geval, een bank: open **Verdienkracht** van Bank of America (`BAC.US`). De
   rendementskaart heet "Rendement op eigen vermogen vóór belasting", zoals op de startversie.
4. Vergelijk Bank of America met Ahold Delhaize. Namen, maatstaven en de melding over andere
   maatstaven zijn gelijk aan de startversie.
5. Open de herinvestering van Shell (`SHELL.AS`). `≈` en "geschat uit afschrijvingen" staan bij
   dezelfde jaren als op de startversie.
6. Kopieer het cijferpakket van **Verdienkracht** van Ahold Delhaize. Het is gelijk aan dat van de
   startversie, op de naam van de staaf uit stap 2 na.

## Reparatie

### Oorzaak van wat het scherm zelf schreef

- De kaarten hielden eigen teksten aan voor gegevens die de uitkomst ook levert.
- Bij een bank zat de oorzaak in Analyse. `RENDEMENT` in [banken.py](../../../../backend/aimm/analyse/banken.py)
  noemt de maat "Rendement op eigen vermogen vóór belasting", maar `met_rendement` stelde voor de kaart zelf
  "Rendement op eigen vermogen" samen. Rapportage plakte "vóór belasting" er op twee plekken weer aan.
- De dialoog las de status "geschat" uit het teken `≈` in de schermtekst, omdat het cijferkenmerk die status niet droeg.

### Wat is hersteld

| Plek | Bron nu |
|---|---|
| Naam van het rendement in Analyse | elk rekenmodel geeft `RENDEMENT[0]` mee aan `met_rendement`; geen nieuw veld. `ANALYSEVERSIE` gaat van 42 naar 43, zodat opgeslagen uitkomsten uit de bewaarde jaarcijfers opnieuw worden berekend |
| Tegels, titel van de rendementskaart, vergelijking en gespreksvragen | `maat` en `kapitaal.maten`; eenheden uit dezelfde maten |
| Formule onder de marge en bij het rendement | `uitleg` en de formule in de herkomst |
| Omzet, bedrijfsresultaat en totale inkomsten | `kapitaal.inkomsten` en `kapitaal.teller` |
| Groepswinst, operationele kasstroom, kas na leases en rente, saldo van rente en dividend | `winstkwaliteit.regels`, ook in de kasbrug, de tegels, de vergelijking en de dialoog |
| Voorbehoud bij een oudere uitkomst | `kapitaal.voorbehoud` van die uitkomst zelf |
| Schattingsstatus in de dialoog | een kenmerk `geschat` per cijfer, gezet uit de markering, grens of status van de uitkomst |

De gedeelde namen staan in [namen.ts](../../../../frontend/app/verdienkracht/namen.ts). Alleen verwijzingen
die vóór deze wijziging bij een beurt zijn bewaard, missen het kenmerk `geschat`. Daarvoor blijft de tekst gelden.

### Bericht van de monitor

De monitor beproefde een kopie van 02:53 en vond twee fouten.

1. **Bank zonder "vóór belasting".** Klopte voor die kopie. De naam komt nu uit `RENDEMENT`. Een uitkomst van
   versie 42 bevat nog de korte naam. Een proef die zo'n uitkomst rechtstreeks aan het scherm geeft, zonder
   herberekening, toont die dus ook. In de app rekent `werk_bij` haar eerst opnieuw door.
2. **Verloren schattingsstatus.** Klopte voor die kopie. Het aantal aandelen, de groei daaruit, rente en
   rentedekking kregen het kenmerk. De eigen telling vond daarna nog één soort: winst per aandeel die op een
   geschat aantal rust (Ahold Delhaize 2,50 EUR, Shell 3,00 USD). Ook die is hersteld.

### Bewijs

- **Zelfde proef als de monitor.** Zes aandelen (AD, ASML, BAC, NFLX, SHELL, TTE) over 5 en 10 jaar door
  `gesprekspakket` van beide versies, met voor BAC de nieuwe naam in de uitkomst. Alle 7.030 cijfers zijn per
  veld gelijk, met 234 keer geschat in beide. In de pakketten wijkt alleen de naam van de staaf af.
- **Alle twaalf aandelen en vijftien bewaarde gespreksbases**, over 5 en 10 jaar. Bij alle 24.686 cijfers is het
  kenmerk `geschat` gelijk aan wat de startversie uit de tekst afleidde. De schermtekst verschilt alleen zoals hieronder.
- **Rekenvergelijking** met `scripts/vergelijk.sh 89d49b2` op 20 ondernemingen uit de broncache, waaronder banken
  en verzekeraars. Geen bedrag en geen jaarcijfer wijzigt. Alleen het versienummer verschilt, en bij de vijf banken de naam.
- **Controles.** 485 backendtests, de typecontrole, de architectuurcontrole en de opslagcontrole (37 leveringen) slagen.
  Er is geen test toegevoegd.
- **Browser**, eigen testomgeving met Ahold Delhaize, Bank of America en Shell. Op 375 pixels wordt geen van de drie
  pagina's breder dan het scherm. De staaf van Ahold Delhaize toont −103 en breekt af als "Saldo van rente en / dividend".
  De kaart van Bank of America heet "Rendement op eigen vermogen vóór belasting". Bank of America naast Ahold Delhaize geeft
  de melding over andere maatstaven. Ahold Delhaize naast Shell toont de namen uit de uitkomst.
- **Niet beproefd.** Twee banken naast elkaar en een verzekeraar op het scherm. De twaalf aandelen bevatten één bank en
  geen verzekeraar.

### Zichtbare wijzigingen

- De staaf in de kaswaterval heet "Saldo van rente en dividend", ook in het cijferpakket.
- Bij een bank staat "vóór belasting" nu ook bij de losse grafiek, in de tabelkop, bij de herkomst en in de uitleg
  van een trendbreuk. In het cijferpakket van een bank wijzigt daardoor één tussenkop.
- Een ouder gesprek over Shell toont het bewaarde voorbehoud met zijn jaren (2021–2025) in plaats van
  "voor welke jaren is niet bekend".
- De melding na verversen noemt "Netto-omzet in miljoenen" in plaats van "Omzet in miljoenen".

### Blijft open voor deel 2

De opgeslagen uitkomst levert dit niet, of niet als vaste definitie:

- **Herinvestering.** Anders dan de tabel hierboven zegt, bevat `status` alleen "afgeleid uit tabel". De woorden
  "gerapporteerd" en "geschat uit afschrijvingen" staan niet in de uitkomst. De lijst in `verschilgrafiek.tsx` blijft daarom staan.
- **Maatstaven per rekenmodel in de vergelijking.** `toetscijfers` staat niet in de opgeslagen uitkomst van
  Verdienkracht en ook niet in het antwoord aan dit scherm. De namen komen nu uit de uitkomst, de keuze per model niet.
- **Formules van kostprijs per 100 omzet en van het verschil bij herinvestering.** De uitkomst geeft ze alleen bij
  een berekend jaar. Bij Shell, TotalEnergies en Disney ontbreekt die van de kostprijs. Lezen zou de uitleg daar laten
  verdwijnen. Deze vaste uitleg hangt niet af van cijfers of rekenmodel en is ongewijzigd.
- **Namen zonder tegenhanger in de uitkomst** (gecorrigeerd onder "Tweede herstelronde"): groei, aandeelhouders, weerbaarheid, winstbrug, prijsmaatstaven,
  kostprijs, brutowinst, netto rentebaten en overige baten. Ook de korte grafieklabels Rendement, Marge en Omloop blijven.

### Tweede herstelronde: R1-F1, R1-F2 en R1-F3

**R1-F2 · dezelfde maat had op andere kaarten nog een eigen naam.** De eerste ronde zocht per kaart, niet per maat.
Daardoor stond hierboven ten onrechte dat groei, winstbrug en weerbaarheid geen naam in de uitkomst hebben. Voor
omzet, bedrijfsresultaat, groepswinst en kas na leases en rente is die er wel.

- `postnamen` in [namen.ts](../../../../frontend/app/verdienkracht/namen.ts) leest de eerste drie uit `kapitaal.inkomsten`, `kapitaal.teller`
  en `winstkwaliteit.regels`. Groei, winstbrug, weerbaarheid, de vergelijking en de gespreksvragen gebruiken haar nu.
- Prijs, uitkering en vereiste groei schreven "Kas na leases en rente" en "Groepswinst" ook zelf. Hun cijfers
  verwijzen op die naam naar de kaarten van Verdienkracht. Zij krijgen nu de uitkomst waarop de prijs rust en lezen de naam daaruit.

**R1-F3 · lege rijkoppen in de vergelijking.** Zonder jaarcijfers levert de uitkomst geen namen. Heeft geen van beide
aandelen jaarcijfers, dan toont de vergelijking nu alleen de kolomkoppen met de reden, en geen tabel. Heeft één aandeel ze wel, dan
komen de namen daarvandaan en staat bij het andere "Ontbreekt" met de reden.
De monitor noemde Sligro als het echte geval. De opgeslagen uitkomst van Sligro bevat wel zes boekjaren en alle namen,
met open bedragen. Sligro naast Ahold Delhaize is gelijk aan de startversie, op "Netto-omzet" na. Het geval zonder
jaarcijfers is daarom nagebootst uit de vorm die `analyseer` dan teruggeeft.

**R1-F1 · een vastgelegd gesprek over een bank.** Niet hersteld, op aanwijzing van de monitor. Een basis die
vóór versie 43 is vastgelegd, toont in de titel "Rendement op eigen vermogen", zonder "vóór belasting". De formule eronder
noemt "resultaat vóór belasting" wel. Dit geval bestaat nu niet: de vijftien opgeslagen bases gaan over ondernemingen.
Opgeslagen appdata is volgens het besluit van de eigenaar van 22 december, zoals de monitor het meldt, vervangbaar en vraagt geen terugvalroute.

**Bewijs van deze ronde**, tegen het scherm van `main` op `867b38c`:

- Twaalf aandelen en vijftien bases, over 5 en 10 jaar. In het pakket en de schermtekst van ondernemingen verschilt alleen de staaf
  "Saldo van rente en dividend", plus het eerder genoemde voorbehoud in één oud gesprek over Shell. De cijfers van de
  aandelen, met hun verwijzingen, schattingsstatus en gespreksvragen, zijn gelijk.
- Bank of America met de nieuwe naam: de titel is gelijk aan de startversie. Alleen de naam van de bankmaat per jaar wijzigt.
- **Naamproef.** In een kopie van de uitkomst van Ahold Delhaize kregen alle namen een andere tekst. Alle kaartlabels,
  verwijzingen en gespreksvragen volgden. De oude woorden bleven alleen staan in herkomst en formules die uit de uitkomst komen,
  in kaartvragen en in lopende uitleg.
- Vergelijking: negen paren, waaronder twee banken, bank naast onderneming en vier paren met een aandeel zonder jaarcijfers. De typecontrole en
  de architectuurcontrole slagen. Analyse is in deze ronde niet gewijzigd.

**Zichtbaar anders door deze ronde:** de vergelijking noemt de eerste groeimaat "Netto-omzet" in plaats van "Omzet", zoals de
groeikaart al deed. Zonder jaarcijfers bij beide aandelen vervalt de tabel met alleen "Ontbreekt".

**Eveneens zichtbaar, uit de eerste ronde:** de bankmaat per jaar heet in de tabel, de herkomst en het cijferpakket
"Rendement op eigen vermogen vóór belasting".

**Blijft open voor deel 2, gecorrigeerd:** winst per aandeel, winstbelasting, deelnemingen, overig, rente en de verhoudingen op de
weerbaarheidskaart, de maten van aandeelhouders en prijs, kostprijs, brutowinst, netto rentebaten en overige baten. Een deel
daarvan noemt de uitkomst alleen als invoer van een berekend jaar. De waardering onder Beslissing schrijft "Operationele
marge" zelf; zij rust op een eigen uitkomst die geen naam levert.

### Derde herstelronde: R2-F1 en R2-F2

**Gedeelde oorzaak.** De vorige rondes zetten labels om, en telden een naam midden in een zin als vaste uitleg. Dat was onjuist:
een zin met een cijfer, jaar of status hangt af van de uitkomst. Bovendien is steeds per kaart gezocht, niet per maat.
Daarom zijn nu alle zinnen, titels, formules, schermlezerteksten en gespreksvragen bij dezelfde maten nagelopen.

**R2-F1 · de naam van de kasmaat.** De tegel met het uitkeringsrendement, de uitkeringskaart en de gespreksvraag lezen "kas na leases en rente"
uit `winstkwaliteit.regels`. Hetzelfde geldt voor de formule van het kasrendement en voor de zinnen op de kaarten van groei, winstbrug,
winst en kas, kasbrug, herinvestering, weerbaarheid, klant en aandeelhouder, en voor de bronverantwoording.
Zonder jaarcijfers is er geen naam. De gespreksvraag bij Uitkering en kas zegt dan "de kas", met "open" als uitkomst.

**R2-F2 · de status van het gemiddelde verschil.** De gespreksvraag over herinvestering leest `status.verschil` van de periode en verzamelt
geen jaarstatussen meer. Hetzelfde patroon zat in de vraag over groei: "afgeleid" komt nu uit `groei.afgeleid` van de reeks.

**Correctie op de tweede ronde.** De uitspraken daar dat de gespreksvragen gelijk zijn en in de naamproef volgden, hadden geen bewijs.
De proef vulde de cijfers niet in de vraag in. Zij is hersteld en opnieuw gedaan. Ook "in lopende uitleg" gold daar ten onrechte als reden om oude woorden te laten staan.

**Bewijs van deze ronde**, tegen het scherm van `main`:

- **Gespreksvragen.** Alle kaarten van twaalf aandelen en vijftien bases, over 5 en 10 jaar: 918 ingevulde vragen. Bij ondernemingen wijzigt alleen
  de naam in de vraag over herinvestering, zie hieronder. Alle bedragen en statussen zijn gelijk, ook "afgeleid uit tabel" bij Ahold Delhaize en Shell.
  Bij Bank of America wijzigen alleen vragen met "open" over kaarten die het scherm bij een bank niet toont.
- **Scherm en cijferpakket.** Dezelfde aandelen en bases. Er verschilt niets buiten wat de vorige rondes al noemen: de staaf
  "Saldo van rente en dividend", het voorbehoud in één oud gesprek over Shell en de naam in een uitkomst van Bank of America van vóór versie 43.
- **Naamproef.** Een kopie van de uitkomst van Ahold Delhaize kreeg andere namen en een andere status voor herinvestering. Tegel, kaarten en
  ingevulde vragen volgen. Oude woorden blijven alleen in tekst uit de uitkomst zelf en in de vaste teksten hieronder.
- **Vergelijking.** Alle 104 groeicellen van dertien uitkomsten zijn gelijk. De vergelijkingspagina als geheel is deze ronde niet opnieuw opgebouwd.
- De typecontrole en de architectuurcontrole slagen. De backend is niet gewijzigd en niet opnieuw getest. Er is geen browserproef gedaan.

**Zichtbaar anders door deze ronde:** de gespreksvraag over herinvestering noemt "bruto kasinvesteringen" in plaats van "investeringen", zoals de uitkomst.

**Blijft zelf geschreven:**

- Vaste tekst: de kaartnaam "Van bedrijfsresultaat naar groepswinst" in de keuzelijst van een gesprek, de uitleg over het vergelijken van rendementen,
  de methodebeschrijving in de bronverantwoording en de korte uitleg dat de vervangingsbehoefte is geschat uit de afschrijvingen.
- Voor deel 2: het teken `≈` bij herinvestering en de status per jaar die bij "Resultaat" op andere kaarten hoort. De uitkomst levert die niet voor de hele maat.
- "Aandelenbeloning" in de kaszin. De uitkomst noemt haar "Aandelenbeloning (toelichting)"; overnemen zou het cijferpakket verder wijzigen dan de acceptatie toestaat.

### Vierde herstelronde: R3-F1 en R3-F2

**Gedeelde oorzaak.** Drie aannames lieten steeds een deel van dezelfde fout staan:

- Een naam in een lopende zin, titel of korte vorm gold als vaste uitleg.
- Ontbrak een formule in één geval, zoals de kostprijs bij Shell, dan bleef de eigen tekst overal staan.
- Het cijferpakket zou helemaal gelijk moeten blijven. De acceptatie staat gewijzigde namen juist toe.

**Aanpak.** Elke tekst in de uitkomsten van Ahold Delhaize, Disney, Bank of America en Shell kreeg in een kopie een merkteken.
Wat zonder merkteken op het scherm komt, schrijft de schermcode zelf. Daarnaast zijn 119 namen en 23 formules uit
de uitkomsten in de broncode opgezocht, ook als korte vorm. De vier vondsten uit het bericht van de monitor zaten daarin.

**R3-F1 · namen.** Groei, marge, kostprijs, kaswaterval, kasbrug, winstbrug, rendement, prijs, vereiste groei, bronverantwoording en
vergelijking lezen de namen nu uit de uitkomst, ook in zinnen, legenda's en schermlezerteksten. Sommige namen
staan alleen in de invoer van een berekening. `invoernaam` in [namen.ts](../../../../frontend/app/verdienkracht/namen.ts) leest ze daar.

**R3-F2 · formules.** `formuleVan` in hetzelfde bestand leest de formule van het laatste berekende jaar. Dat geldt voor de kostprijs, het
verschil bij herinvestering en de kas na leases en rente. Alleen als geen enkel jaar is berekend, blijft de bestaande uitleg staan.

**Correctie op eerdere rondes.** De eerste ronde liet beide formules staan, en de derde liet "Aandelenbeloning" staan.
De redenen daarvoor klopten niet; beide zijn nu hersteld.

**Bewijs van deze ronde**, tegen het scherm van `main` (`e94f1da`):

- **Pakket en scherm.** Twaalf aandelen en vijftien gespreksbases, over 5 en 10 jaar: 224 bestanden met 18.570 cijfers, waarvan 558
  geschat. Alle getallen en alle schattingsstatussen zijn gelijk, op één bekend geval na: het voorbehoud met jaartallen in
  één oud gesprek over Shell. De naam "per 100 netto-omzet" staat nu ook in een open gespreksvraag bij Bank of America. Het scherm
  toont die kaart bij een bank niet. Overige tekst verschilt alleen in de namen hieronder.
- **Merkproef.** Verwijzingen tussen cijfers volgen de gewijzigde naam. Bij Ahold Delhaize over 5 jaar zijn het er 5.879 met en zonder merkteken;
  op `main` braken er 504. Over 10 jaar telt de gemerkte kopie er 6.197 en de gewone 6.195. Dat verschil van twee is niet verklaard.
- **Browser, 375 px.** De pagina's van Ahold Delhaize, Shell en Bank of America blijven 375 px breed. De nieuwe namen op de kostprijskaart en
  kasbrug breken niet binnen een woord. Lange postnamen uit XBRL worden afgekapt met een beletselteken, zoals voorheen.
  De laatste wijziging, de omzetnaam in de rekenwijze van het bedrijfsresultaat, is daarna niet in de browser bekeken.
- De typecontrole en de architectuurcontrole slagen. De backend is niet gewijzigd en niet opnieuw getest. Er zijn geen tests toegevoegd.

**Zichtbaar anders door deze ronde:**

| Was | Is |
|---|---|
| "omzet" in titel, streeplijn, conclusie en voorbehoud van groei | "netto-omzet" |
| "Omzet in miljoenen", "Omzetgroei" bij de marge en "Omzet" in de bronverantwoording | "Netto-omzet …", "Groei van de netto-omzet" |
| "marge" in zinnen op de margekaart | "operationele marge" |
| "Kostprijs per 100 omzet", "Kosten per 100 omzet" | "… per 100 netto-omzet" |
| "Aandelenbeloning" in de kaswaterval en bij het kasrendement | "Aandelenbeloning (toelichting)" |
| "Operationele kas min winst", "Meer operationele kas dan winst" | "Operationele kasstroom min groepswinst", "Meer operationele kasstroom dan groepswinst" |
| eigen definitie van kas na leases en rente | de formules uit de uitkomst |
| eigen formules van kostprijs en herinvesteringsverschil | de formules uit de uitkomst |
| rendement in de uitleg zonder volledige naam | "Rendement op aangewend kapitaal = …" |
| uitleg bij `≈` en voorbehoud bij herinvestering | met "geschatte vervangingsbehoefte", de naam uit de uitkomst |

**Buiten het scherm gezien.** De analyse zelf schrijft in één breuktekst nog "kostprijs per 100 omzet". Die tekst komt in de huidige opgeslagen
uitkomsten niet voor.

**Wat de schermcode nog zelf schrijft.** De lijst telt 43 regels: 25 waarvoor de uitkomst niets levert, 14 waarvoor zij alleen een code
levert en 4 met vaste uitleg. Een regel bundelt plekken met dezelfde tekst en dezelfde reden. Paden zijn vanaf `frontend/app`; een bestand zonder
map na een puntkomma staat in dezelfde map als het vorige, behalve de prijsbestanden, die direct in `frontend/app` staan.

| # | Bestand | Wat er staat | Waarom het blijft |
|---|---|---|---|
| 1 | verdienkracht/groei.tsx:18; kapitaalallocatie.tsx:95,133; index.tsx:197 | naam "Winst per aandeel" | Deel 2: uitkomst levert het niet |
| 2 | verdienkracht/rapport.tsx:40,68,69 | namen "Brutowinst", "Netto rentebaten", "Overige baten" | Deel 2: uitkomst levert het niet |
| 3 | verdienkracht/rapport.tsx:138-148 | "Blijft over", "Overige kosten per saldo", "Sluit niet aan" | Deel 2: uitkomst levert het niet |
| 4 | verdienkracht/winstbrug.tsx:34,52,115 | naam "Overig" en "berekende rest" | Deel 2: uitkomst levert het niet |
| 5 | verdienkracht/winstbrug.tsx:37-38,225 | "Rentelasten" of "Financieringslasten". De uitkomst noemt de post alleen "Rente" en geeft de soort als code | Deel 2: uitkomst levert het niet |
| 6 | verdienkracht/winstbrug.tsx:29 | samengestelde naam "… per 100 …"; beide delen komen uit de uitkomst, de samenstelling niet | Deel 2: uitkomst levert het niet |
| 7 | verdienkracht/rendement.tsx:52-66 | "Voortgezette activiteiten · groep min afgestoten activiteiten", "Activa voortgezette activiteiten" | Deel 2: uitkomst levert het niet |
| 8 | verdienkracht/rendement.tsx:98,100,142,147,293,303 | "Gemiddelde", de korte grafieklabels Rendement, Marge en Omloop, en "Rendement = marge × omloop / 100" | Deel 2: uitkomst levert het niet |
| 9 | verdienkracht/rendement.tsx:120 | zin dat rendementen van banken en ondernemingen niet vergelijkbaar zijn, gekozen op rekenmodel | Deel 2: uitkomst levert het niet |
| 10 | verdienkracht/verschilgrafiek.tsx:11; herinvestering.tsx:57,58,69,89 | "gerapporteerd", "geschat uit afschrijvingen", `≈` en "geschat". De uitkomst kent hier alleen "afgeleid uit tabel" | Deel 2: uitkomst levert het niet |
| 11 | verdienkracht/herinvestering.tsx:70,85,90 | definitie van de geschatte vervangingsbehoefte en het voorbehoud dat vervanging meer kan kosten | Deel 2: uitkomst levert het niet |
| 12 | verdienkracht/weerbaarheid.tsx:90,95,229,407; index.tsx:206; dialoog/kaartcijfers.ts, `weerbaarheid` | namen "Resultaat gedeeld door rente", "Kas gedeeld door wat binnen een jaar vervalt", "Rente", "Kas" en verwante | Deel 2: uitkomst levert het niet |
| 13 | verdienkracht/weerbaarheid.tsx:76-81,364,396 | reden van een grens, uitgeschreven per code, en de zin over leaserente onder US GAAP | Deel 2: uitkomst levert het niet |
| 14 | verdienkracht/kapitaalallocatie.tsx:64-69,91,148,283-285,301-318 | "Mijn deel per aandeel", "Aantal aandelen", "Inkoop als deel van de winst" met hun formules | Deel 2: uitkomst levert het niet |
| 15 | prijs.tsx:235-260,299,354,384-456,477-554; prijstabel.tsx:77; aandelenstand.tsx:240,281 | "Koers / winst", "Beurswaarde", "Kasrendement", "Verwaterde winst per aandeel" en hun formules | Deel 2: uitkomst levert het niet |
| 16 | boekwaarde.tsx:67-87,113-168 | "Koers / boekwaarde", "Rendement op boekwaarde", "Rendement op de koers", "Boekwaarde" en hun formules | Deel 2: uitkomst levert het niet |
| 17 | uitkering.tsx:38,54,63,99,100,279-312 | "Uitkeringsrendement", "Kas min uitkering", "Uitgekeerd deel van de kas" en het voorbehoud over minderheidsaandeelhouders | Deel 2: uitkomst levert het niet |
| 18 | koerswinst.tsx:248,393-419; koersgrafiek.tsx:102-126; prijshistorie.tsx:85,177; winstschaal.tsx:46 | rijen en schermlezerteksten bij koers, dividend en koers / winst | Deel 2: uitkomst levert het niet |
| 19 | vereistegroei.tsx:49-51,114,137,153,167,185 | "Vereiste groei", "Eigen groei per jaar" en hun formules | Deel 2: uitkomst levert het niet |
| 20 | vergelijking.tsx:147-159 | dezelfde prijsnamen in de vergelijking | Deel 2: uitkomst levert het niet |
| 21 | vergelijking.tsx:29,49 | naam van het rekenmodel en de zin over IFRS en US GAAP | Deel 2: uitkomst levert het niet |
| 22 | waardering/, alle namen: model.ts:13-37; invoer.tsx:54-81; positie.tsx:63-99; prijsgrenzen.tsx:187; uitkomst.tsx:38-58,111,178-181,219-222,246,266,289-314 | "Operationele marge", "Omzet", "Investeringen" en de andere aannames. De waardering is een eigen uitkomst zonder namen | Deel 2: uitkomst levert het niet |
| 23 | verdienkracht/klant.tsx:15; rapport.tsx:64; rendement.tsx:28-29; winstbrug.tsx:35-36 | terugvalnamen "Kostprijs", "Bedrijfskosten", "Beginstand", "Eindstand", "Totale activa", "Kortlopende verplichtingen", "Eigen vermogen", "Deelnemingen", "Winstbelasting". Zij verschijnen alleen als geen enkel jaar een berekening heeft | Deel 2: uitkomst levert het niet |
| 24 | verdienkracht/herinvestering.tsx:44; winstkwaliteit.tsx:33; klant.tsx, uitleg | terugvalformules voor hetzelfde geval, zoals de kostprijs bij Shell en de kas bij Sligro | Deel 2: uitkomst levert het niet |
| 25 | prijs.tsx:322 | voorbehoud bij het kasrendement over de hele groep; alleen de naam van de aandelenbeloning komt uit de uitkomst | Deel 2: uitkomst levert het niet |
| 26 | verdienkracht/bronverantwoording.tsx:56; groei.tsx:71; kasbrug.tsx:22; kerncijfers.tsx:97; notatie.ts:94; rapport.tsx:33; weerbaarheid.tsx:394,395,445; winstbrug.tsx:54,67,114,193,250; dialoog/kaartcijfers.ts:28 | "afgeleid volgens AIMM", vertaald uit de statuscode `afgeleid` | Deel 2: uitkomst levert een code, geen tekst |
| 27 | verdienkracht/herkomst.tsx:23; winstbrug.tsx:53-54; kapitaalallocatie.tsx:305,318; weerbaarheid.tsx:464; boekwaarde.tsx:131,147,150; prijs.tsx:522; prijstabel.tsx:176; uitkering.tsx:293; vereistegroei.tsx:68; vergelijking.tsx:173 | "gerapporteerd", "opgeteld uit …", "afgeleid uit meerdere posten", "afgeleid uit tabel", afgeleid uit het aantal bronposten | Deel 2: uitkomst levert een code, geen tekst |
| 28 | prijs.tsx, boekwaarde.tsx, uitkering.tsx, koerswinst.tsx, weerbaarheid.tsx:451,458: elke `status="berekend"` | status "berekend" | Deel 2: uitkomst levert een code, geen tekst |
| 29 | verdienkracht/groei.tsx:95,96,114,144; kerncijfers.tsx:86,115,226; kapitaalallocatie.tsx:145; rapport.tsx:49,155; vereistegroei.tsx:67; dialoog/kaartcijfers.ts:55 | "beperkt vergelijkbaar", uit een lengte of breuk | Deel 2: uitkomst levert een code, geen tekst |
| 30 | verdienkracht/groei.tsx:102,135; vereistegroei.tsx:42,66; uitkering.tsx:75,156; kasmaat.ts:56,58; weerbaarheid.tsx:15,43 | `≈` en de zin over schatting of afronding, uit een markering | Deel 2: uitkomst levert een code, geen tekst |
| 31 | verdienkracht/bronverantwoording.tsx:36; rendement.tsx:110; dialoog/kaartcijfers.ts:32,42,73,77,85 | "met voorbehoud" als korte verwijzing; de tekst zelf komt uit de uitkomst | Deel 2: uitkomst levert een code, geen tekst |
| 32 | verdienkracht/kasmaat.ts:4-8,27,32-34,71,81; winstkwaliteit.tsx:152 | "Meer kas dan winst" en de reden van een open conclusie, uit een code | Deel 2: uitkomst levert een code, geen tekst |
| 33 | vereistegroei.tsx:27 | oordeel "Meer dan de rente" en verwante, uit een code | Deel 2: uitkomst levert een code, geen tekst |
| 34 | verdienkracht/winstbrug.tsx:14; groei.tsx, vergelijking van `basis`; vereistegroei.tsx:69 | "Voortgezette activiteiten" als waarde waarop de code vergelijkt | Deel 2: uitkomst levert een code, geen tekst |
| 35 | prijs.tsx:273,390,411,415,529; boekwaarde.tsx:93,157; koerswinst.tsx:363,394; vereistegroei.tsx:117; dialoog/kaartcijfers.ts:178 | "voortgezette activiteiten" uit een ja/nee-veld van de prijsuitkomst | Deel 2: uitkomst levert een code, geen tekst |
| 36 | verdienkracht/bronverantwoording.tsx:58-75 | rekenwijze van het bedrijfsresultaat per methodecode, zoals "Brutowinst − operationele lasten"; de omzetnaam erin komt uit de uitkomst | Deel 2: uitkomst levert een code, geen tekst |
| 37 | verdienkracht/winstbrug.tsx:180-187; groei.tsx:208 | zinnen over welke activiteiten een bedrag omvat, uit de waarde van `basis` | Deel 2: uitkomst levert een code, geen tekst |
| 38 | prijs.tsx:350; koersgrafiek.tsx:62; dialoog/kaartcijfers.ts, `prijshistorie` | voorbehoud "Het begin van deze notering is niet bevestigd", uit de code `onbevestigd` | Deel 2: uitkomst levert een code, geen tekst |
| 39 | verdienkracht/rendement.tsx:373-374 | inleiding en slotzin rond de beperking; jaren en uitleg komen uit de uitkomst | Deel 2: uitkomst levert een code, geen tekst |
| 40 | dialoog/kaarten.tsx:8-24 | kaartnamen in de keuzelijst, zoals "Groei van omzet tot winst". Er is daar nog geen uitkomst geladen | Vaste uitleg |
| 41 | verdienkracht/groei.tsx:202,245; kapitaalallocatie.tsx:234 | wat tussen omzet en winst ligt, de uitleg van groei en van de streeplijn | Vaste uitleg |
| 42 | verdienkracht/winstkwaliteit.tsx:58-62; weerbaarheid.tsx:400-402; klant.tsx, "Let op" | leesuitleg en "Let op"; de namen erin komen uit de uitkomst | Vaste uitleg |
| 43 | verdienkracht/kasbrug.tsx:52,78 | "Dit verklaart de cijfers, niet de oorzaken" en "vóór investeringen, leases en rente" | Vaste uitleg |

### Vijfde herstelronde: R4-F1

**Oorzaak.** De vierde ronde zocht namen, en formules met `−`, `/` of `×`. Een bewerking die in woorden een naam vormt, "X min Y", viel daarbuiten.
Zij stond op zes plekken in de kasbrug en ontbrak daardoor ook in de lijst. De namen kwamen al uit de uitkomst, de bewerking niet.

**Herstel.** [kasbrug.tsx](../../../../frontend/app/verdienkracht/kasbrug.tsx) leest nu `kas.herkomst.verschil.formule`. Legenda, slotregel, jaarbeeld,
schermlezertekst en cijferpakket tonen die. De eigen samenstelling is weg. De uitkomst noemt dit bedrag ook "Verschil vóór investeringen".
De kaart toont de formule, omdat die zegt welke twee bedragen worden vergeleken.

**De klasse, nu vanuit de uitkomst.** Alle berekeningen in de opgeslagen uitkomsten van de twaalf aandelen zijn opgesomd: zeventien velden met een
formule en elke naam in hun invoer. Per veld is nagegaan wat het scherm bij dezelfde maat schrijft.

| Formule in de uitkomst | Op het scherm |
|---|---|
| kas: verschil | hersteld in deze ronde |
| kapitaal: gemiddeld | formule kwam al uit de uitkomst; de naam "Gemiddeld aangewend kapitaal" was samengesteld en "Gemiddelde" een verkorting. Hersteld in deze ronde |
| kas: vrij, na investeringen, saldo van rente en dividend | uit de uitkomst |
| kostprijs per 100, herinvestering: verschil | uit de uitkomst |
| kapitaal: begin, eind, rendement, marge, omloop | uit de uitkomst, in uitleg of herkomst |
| marge, kostenratio | uit de uitkomst |
| winstbrug: overig, per 100 | formule alleen in de herkomst, uit de uitkomst. De naam levert zij niet, zie regel 4 en 6 van de lijst |
| kasbrug: afgeleide post | uit de uitkomst |

**Bewijs van deze ronde**, tegen het scherm van `main` (`e94f1da`):

- **Pakket en scherm.** Twaalf aandelen en vijftien gespreksbases, over 5 en 10 jaar: 216 bestanden met 17.629 cijfers, waarvan 558 geschat. Alle
  getallen en schattingsstatussen zijn gelijk. De enige twee afwijkingen zijn die uit de vierde ronde: een oud gesprek over Shell en een open vraag bij Bank of America.
  Tegenover de versie vóór deze ronde wijzigen in dezelfde uitvoer alleen de twee namen hieronder.
- **Merkproef.** In een gemerkte uitkomst van Ahold Delhaize volgen alle plekken in de kasbrug de formule. "Kasstroom min groepswinst" komt niet meer voor.
- **Browser, 375 px.** Ahold Delhaize, Shell en Bank of America blijven 375 px breed. In de kasbrug van Ahold Delhaize past "Operationele kasstroom − groepswinst" op één regel.
- De typecontrole en de architectuurcontrole slagen. De backend is niet gewijzigd en niet opnieuw getest. Er zijn geen tests toegevoegd.

**Zichtbaar anders door deze ronde:**

| Was | Is |
|---|---|
| "Operationele kasstroom min groepswinst" (op `main` "Operationele kas min winst") | "Operationele kasstroom − groepswinst" |
| kolom "Gemiddelde" op de rendementskaart | "Gemiddeld aangewend kapitaal", bij een bank "Gemiddeld eigen vermogen" |

**Aanvulling op de lijst van de vierde ronde.** Met deze vier regels telt de lijst er 47. Regel 7 krijgt een andere reden. In regel 8 vervalt "Gemiddelde".
Regel 23 krijgt er de terugvalnaam "Gemiddeld …" bij (`rendement.tsx:29`). Door deze wijziging staan de genoemde plekken in `rendement.tsx` vanaf regel 29 één regel lager. De plekken
in regel 43 staan nu op `kasbrug.tsx:54,78`.

| # | Bestand | Wat er staat | Waarom het blijft |
|---|---|---|---|
| 7 | verdienkracht/rendement.tsx:53-67 | "groep min afgestoten activiteiten" en "Groep − afgestoten activiteiten" | Deel 2: uitkomst levert een code, geen tekst (`groep_min_afgestoten`) |
| 44 | verdienkracht/kasbrug.tsx:84,134,135,248 | "Meer", "Minder" of "Evenveel" operationele kasstroom dan groepswinst, uit het teken van het bedrag; de namen komen uit de uitkomst | Deel 2: uitkomst levert het niet |
| 45 | verdienkracht/namen.ts:16; kerncijfers.tsx:130-131,156; winstkwaliteit.tsx:135 | "Kas na leases en rente / groepswinst" en "Som van de kas gedeeld door de som van …"; de uitkomst geeft hier alleen het getal | Deel 2: uitkomst levert het niet |
| 46 | verdienkracht/kerncijfers.tsx:135,157; kasbrug.tsx:42 | "kas" en "winst" als korte woorden in een bijschrift, schermlezertekst en kaartvraag | Deel 2: uitkomst levert het niet (geen korte naam) |
| 47 | verdienkracht/herinvestering.tsx:58,67-68 | zin dat het bedrijf meer of minder investeerde dan het afschreef, uit het teken van het bedrag | Deel 2: uitkomst levert het niet |

**Eerder al aanwezig, niet hersteld.** Bij Sligro en bij Micron over 5 jaar bevat het voorbehoud van de tegel met kas en winst "miljoenen undefined", omdat er geen vergelijkbare jaren zijn.
Dat staat ook op `main` en valt buiten dit rapport.

### Zesde herstelronde: R5-F1

**Oorzaak.** De tweede en derde ronde namen aan dat een kaart een naam uit elke uitkomst mag halen die haar levert. De kaarten van Prijs lazen daardoor
"Kas na leases en rente", "Niet in te delen ontvangsten", "Aandelenbeloning" en "Groepswinst" uit Verdienkracht. Dat is een ander antwoord van de server.
Komt het niet of later, dan is de prijs er wel en ontbreken de namen.

**Regel nu.** Een kaart leest een naam, formule, status of voorbehoud alleen uit de uitkomst die zij zelf toont. Dit vervangt wat de tweede, derde en vierde ronde
over Prijs, uitkering en vereiste groei schrijven.

**Herstel.** De opgeslagen prijs levert deze namen niet. De kaarten van Prijs, hun gespreksvragen en de uitleg bij het kasrendement in de vergelijking hebben de tekst van de
startversie terug. Zij krijgen de uitkomst van Verdienkracht niet meer mee. De schattingsstatus per cijfer blijft, want die komt uit de prijs zelf.
Een gespreksvraag over een kaart van Verdienkracht zonder jaarcijfers zegt nu "de jaarcijfers: open". Zij had lege namen en eenmaal "undefined".

**Bewijs van deze ronde**, tegen het scherm van `main` (`e94f1da`):

- **De proef van de review.** Opgeslagen prijs zonder Verdienkracht, voor alle twaalf aandelen. Vóór dit herstel crasht de vereiste groei bij Ahold Delhaize, Disney, Genuine Parts en Shell. Nu
  crasht geen kaart, staat er geen "undefined" en is de tekst van de kaarten van Prijs gelijk aan `main`. Dat geldt ook bij een uitkomst zonder boekjaren, nagebootst voor Ahold Delhaize, Shell en Bank of America.
- **Browser, 375 px.** Prijs van Ahold Delhaize met een gewone lezing, een mislukte lezing en een lezing die blijft wachten: alle kaarten staan er, zonder paginafout, 375 px breed.
- **Pakket en scherm.** Twaalf aandelen en vijftien gespreksbases, over 5 en 10 jaar: 17.629 cijfers, waarvan 558 geschat. Alle getallen en schattingsstatussen zijn gelijk, op de twee
  afwijkingen uit de vierde ronde na. De kaarten van Prijs zijn in alle gevallen gelijk aan `main`, op de vastgelegde schattingsstatus na.
- De typecontrole en de architectuurcontrole slagen. De backend is niet gewijzigd en niet opnieuw getest. Er zijn geen tests toegevoegd.

**Vervallen zichtbare wijziging:** bij Prijs en in de uitleg bij het kasrendement staat weer "Aandelenbeloning" in plaats van "Aandelenbeloning (toelichting)".

**Aanvulling op de lijst.** Met deze vier regels telt de lijst er 51. In regel 25 staat nu de hele tekst vast. De genoemde plekken in `prijs.tsx` staan vanaf regel 152 drie tot vier regels hoger, die in
`vereistegroei.tsx` vanaf regel 27 één tot twee.

| # | Bestand | Wat er staat | Waarom het blijft |
|---|---|---|---|
| 48 | prijs.tsx:441,446,452; uitkering.tsx:60,61,131,191,275,281; vereistegroei.tsx:49,165; dialoog/kaartcijfers.ts:144 | "Kas na leases en rente", ook als verwijzing naar de kaart in Verdienkracht | Deel 2: uitkomst van Prijs levert het niet |
| 49 | vereistegroei.tsx:43,179 | "niet in te delen ontvangsten" | Deel 2: uitkomst van Prijs levert het niet |
| 50 | vereistegroei.tsx:27 | "Groepswinst" en "Winst per aandeel" | Deel 2: uitkomst van Prijs levert het niet |
| 51 | prijs.tsx:318; vergelijking.tsx:148 | "Aandelenbeloning is er niet van afgetrokken" | Deel 2: uitkomst van Prijs levert het niet |

**Gevolg voor deel 2.** De verwijzing van een prijs naar zijn kasbedrag loopt op naam. Wijzigt Analyse de naam "Kas na leases en rente", dan breekt die verwijzing, zoals op `main`.

### Zevende herstelronde: A1-F1

**Oorzaak.** De bevinding klopt. De namen kwamen uit lijsten van de uitkomst die ook een naam konden missen. Elke kaart loste dat zelf op: soms met een leeg woord, soms met de
aanname dat de naam er is. Bij een ontbrekende naam gaf dat een paginafout of "undefined". Dezelfde aanname zat in de namen van herinvestering, resultaat, inkomsten, rendement en marge.

**Herstel op één plek.** `verdienkracht/namen.ts` geeft voor elke naam die een kaart zelf gebruikt altijd een tekst. Levert de uitkomst haar niet, dan staat er "Onbenoemd bedrag" of
"Onbenoemde maat". Het bedrag blijft staan en zichtbaar is wat ontbreekt. De tekst geeft geen eigen definitie van het bedrag, dus Rapportage kiest niet alsnog zelf een naam.
Winst en kas, herinvestering, kasbrug, rendement, kerncijfers, gespreksvragen en de vergelijking na verversen lezen nu daar.

**Dezelfde tegenproef**, met steeds één naam uit de uitkomst verwijderd:

| Weggelaten bij Ahold Delhaize 2021–2025 | Vóór dit herstel | Nu |
|---|---|---|
| `groepswinst` | paginafout, geen cijferpakket | pagina en cijferpakket openen: "Kas na leases en rente / onbenoemd bedrag" |
| `vrij` | "undefined / groepswinst" | "Onbenoemd bedrag / groepswinst" |

- **Browser, 375 px.** Beide gevallen, en ook zonder de naam van de vervanging of de marge: geen paginafout, geen "undefined", 375 px breed en het cijferpakket opent. Zonder `groepswinst`
  of `vrij` staan alle getallen die eerst op de pagina en in het pakket stonden er nog.
- **Alle namen.** Bij Ahold Delhaize, Shell, Disney, Bank of America en Sligro over 5 en 10 jaar en bij Nike en TotalEnergies over 5 jaar is telkens één regel van winst en kas, één regel van herinvestering,
  één kapitaalmaat of de naam van resultaat of inkomsten weggelaten. In 232 weergaven, waarvan 12 ongewijzigd, crasht niets en komt er geen "undefined" bij.
  De startversie crasht in deze proef zonder de naam van de leases of van het resultaat.
- **Grens.** Een detailtabel toont één rij per regel van de uitkomst. Ontbreekt de regel, dan ontbreekt ook die rij, net als op de startversie. Daardoor kan in het pakket een detailbedrag wegvallen, zoals bij
  de vervanging. Over 5 jaar is voor de zeven aandelen nagegaan dat er geen bedrag meer wegvalt dan op de startversie, voor zover die niet crasht. Een kapitaalmaat zonder regel heeft ook geen eenheid.
- **Echte gegevens ongewijzigd.** Twaalf aandelen en vijftien gespreksbases over 5 en 10 jaar: scherm en pakket zijn letterlijk gelijk aan de versie vóór deze ronde. Alleen gespreksvragen bij Bank of America over
  kaarten die een bank niet heeft, noemen nu "onbenoemd bedrag" in plaats van een lege naam of "undefined". Tegenover `main` (`e94f1da`) zijn de 17.629 cijfers en 558 schattingsstatussen gelijk,
  op de eerder beschreven afwijking in het oude gesprek over Shell na.
- De typecontrole en de architectuurcontrole slagen. De backend is niet gewijzigd en niet opnieuw getest. Er zijn geen tests toegevoegd.

**Zichtbaar anders door deze ronde:** niets bij de huidige gegevens.

**Aanvulling op de lijst.** Met deze regel telt de lijst er 52. De regelnummers van eerdere plekken in de gewijzigde bestanden kunnen enkele regels verschoven zijn.

| # | Bestand | Wat er staat | Waarom het blijft |
|---|---|---|---|
| 52 | verdienkracht/namen.ts:8,11 | "Onbenoemd bedrag" en "Onbenoemde maat" | Vaste uitleg: staat er alleen als de uitkomst een naam mist |

**Eerder al aanwezig, niet hersteld.** Het "miljoenen undefined" bij Sligro en bij Micron over 5 jaar uit de vijfde ronde staat er nog, net als op `main`. Daar ontbreekt een valuta en geen naam.

### Achtste herstelronde: R7-F2

**Oorzaak.** De bevinding klopt. De zevende ronde vulde een naam alleen aan als de hele regel ontbrak, en alleen voor kaarten die de naam bij `namen.ts` opvragen. Blijft de regel staan met een
lege naam, dan overschreef die lege naam de vervangtekst. Kaarten die de regels zelf doorlopen, kregen hem ook rechtstreeks. De gedeelde aanname was dat elke lezer een ontbrekende naam zelf opvangt.

**Herstel op één plek.** Elke weergave van Verdienkracht krijgt de uitkomst via `overPeriode` in `verdienkracht/index.tsx`. Daar zet `metNamen` uit `namen.ts` nu eerst een tekst op elke lege naam: bij de regels van
winst en kas en van herinvestering, bij de maten, de posten, de titel en de basis van kapitaal, en bij de marge. Geen kaart hoeft daarna nog op een lege naam te letten.
Twee namen worden ingevuld op de ene plek die ze toont: de posten van een berekening in `herkomst.tsx` en de kop van de kaswaterval in `winstkwaliteit.tsx`. De aanvulling uit de zevende ronde blijft nodig voor een regel die helemaal ontbreekt.

**Routes die hierlangs lopen:** de kaarten van Verdienkracht, de vergelijking na verversen, het vergelijken van aandelen, het cijferpakket, `/api/gesprekspakket`, de openingsvraag bij een kaart en de vastgelegde cijfers bij een gesprek.

**Dezelfde tegenproef**, nu met de regel behouden en alleen de naam leeg, over de code die ook `/api/gesprekspakket` gebruikt:

| Lege naam bij Ahold Delhaize 2021–2025 | Vóór dit herstel | Nu |
|---|---|---|
| `groepswinst` | `klein(null)`, geen cijferpakket | cijferpakket met "Kas na leases en rente / onbenoemd bedrag" |
| `operationeel`, `investeringen`, `na_investeringen`, `leases`, `saldo_rente`, `vrij`, de drie van herinvestering, `omloop` | crash | naam vervangen, bedragen aanwezig |
| `rente`, `beloning` en de overige | cijfers van die regel vielen weg | naam vervangen, bedragen aanwezig |

- **Alle twaalf aandelen, 5 jaar.** Telkens is één naam van winst en kas, herinvestering of kapitaal of de naam van de marge leeggemaakt, bij vijf aandelen ook helemaal weggelaten en ook in de berekeningen.
  Ahold Delhaize en Shell ook over 10 jaar. In 594 gevallen crasht niets. Eenmaal stond er nog "undefined", in de kop van de kaswaterval bij Sligro zonder titel. Die is hersteld en opnieuw beproefd.
- **Getallen.** Bij Ahold Delhaize zijn alle getallen op het scherm en in het pakket gelijk met een lege naam voor `groepswinst` of `vrij`. Wat verder in de telling verschilt, zijn cijfers in een naam zelf ("per 100"), dubbele uitleg en de
  verwijzing van een prijs naar zijn kasbedrag. Die loopt op naam, zie de zesde ronde.
- **Browser, 375 px.** Pagina en cijferpakket van Ahold Delhaize openen met een lege naam voor `groepswinst`, `vrij`, `operationeel`, de vervanging of het rendement. Er is geen paginafout en geen "undefined" of "null", er ontbreekt geen getal en
  de pagina blijft 375 px breed.
- **Echte gegevens ongewijzigd.** Twaalf aandelen en vijftien gespreksbases over 5 en 10 jaar: scherm, pakket, cijfers en gespreksvragen zijn letterlijk gelijk aan de versie vóór deze ronde. De vergelijking met `main` uit de zevende ronde
  geldt daardoor nog en is niet herhaald.
- De typecontrole en de architectuurcontrole slagen. De backend is niet gewijzigd en niet opnieuw getest. Er zijn geen tests toegevoegd.

**Correctie op de zevende ronde.** De grens dat een detailrij wegvalt, geldt alleen als de hele regel ontbreekt. Is alleen de naam leeg, dan blijft de rij staan.

**Zichtbaar anders door deze ronde:** niets bij de huidige gegevens. De lijst blijft 52 regels tellen. In regel 52 staan de teksten nu op `verdienkracht/namen.ts:8-9`; zij worden ook gebruikt in `herkomst.tsx` en `winstkwaliteit.tsx`.

### Negende herstelronde: R8-F1

**Oorzaak.** De bevinding klopt. De kaswaterval leest per jaar een kop, de naam van de aftrek en de naam van de uitkomst uit `kas.na_aankopen`. `metNamen` kende die plek niet. In de achtste ronde was alleen de kop
in de kaart zelf opgevangen. De proeven van de zevende en achtste ronde zochten velden die "naam" of "titel" heten en liepen de lijsten met namen langs. Een naam onder een ander veld, zoals `aftrek`, viel daar buiten.

**Herstel.** `metNamen` in `verdienkracht/namen.ts` vult nu ook deze drie namen in, voor elk getoond jaar. De losse opvang van de kop in `winstkwaliteit.tsx` is vervallen. Alle routes van de achtste ronde
lopen hierlangs, omdat `overPeriode` eerst de jaren kiest en dan de namen aanvult.

**Dezelfde tegenproef**, via dezelfde code als `/api/gesprekspakket`: bij Ahold Delhaize, Shell, Disney, Nike en Sligro over 5 jaar ontbreekt alleen `aftrek`, leeg of helemaal weg. Vóór dit herstel crasht het pakket in
alle tien gevallen, nu in geen. Dat geldt ook voor de naam en de kop, en bij Bank of America. In de browser op 375 px openen pagina en cijferpakket van Ahold Delhaize zonder `aftrek`, zonder `naam` en met een lege naam voor `groepswinst`.
Er is geen paginafout, geen "undefined", er ontbreekt geen getal en de pagina blijft 375 px breed.

**Elke tekst in plaats van gekozen namen.** Om niet weer een plek te missen, is elke soort tekst in de opgeslagen uitkomst van Ahold Delhaize, Disney, Sligro en Bank of America over 5 jaar één voor één leeggemaakt, ook codes, valuta's en redenen. Alleen de
feiten uit het verslag zijn overgeslagen. Dat zijn 1.176 gevallen, op de startversie (`e94f1da`) en op deze versie:

| Startversie | Deze versie | Gevallen |
|---|---|---|
| goed | goed | 1.044 |
| crash of "undefined" | goed | 22 |
| crash of "undefined" | hetzelfde | 110 |
| goed | crash of "undefined" | 0 |

- **Wat in die 110 gevallen ontbreekt, is geen naam van een bedrag of maat.** Het zijn valuta's en eenheden, codes die een keuze sturen (zoals een status, een richting of het veld van een maat), redenen, de omschrijving van de grondslag en verwijzingen naar bewijs.
  Daarvoor is een vervangtekst hier niet de oplossing: een bedrag zonder valuta of een code zonder waarde is een fout in de uitkomst zelf. Het gedrag is gelijk aan de startversie en is niet gewijzigd.
- **Grens.** Bij de andere acht aandelen is deze volledige proef niet gedaan. Zij kijkt naar crashes en "undefined", niet naar een plek die leeg blijft.
- **Echte gegevens ongewijzigd.** Twaalf aandelen en vijftien gespreksbases over 5 en 10 jaar: scherm, pakket, cijfers en gespreksvragen zijn letterlijk gelijk aan de versie vóór deze ronde.
- De typecontrole en de architectuurcontrole slagen. De backend is niet gewijzigd en niet opnieuw getest. Er zijn geen tests toegevoegd.

**Zichtbaar anders door deze ronde:** niets bij de huidige gegevens. De lijst blijft 52 regels tellen. In regel 52 vervalt `winstkwaliteit.tsx`.

<!-- promptmanager-loop-run-trace run=888 -->
### Runspoor AIMM #293

Dit runspoor vat het opgeslagen bewijs van AIMM #293 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #293
- Keten: `Bugfix`
- Branch: `delivery/run-888-rapportage-leest-wat-analyse-levert` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `d00e6ba5b187`, spec `c2227316e84d`

#### Release

- Releasecommit: `0725fa86a4b0`
- Mergecommit: `a25f00626d51`
- Gedeployde commit: `a25f00626d51`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run:
  - 2026-12-29 05:17:06: PromptManager wees af de release: Release — Expected: De reparatie houdt stand bij de gemelde gevallen en het tegenvoorbeeld uit de review. Stuurbericht #205, punt 3, legt vast: 'Geen enkele kaart mag crashen of undefined tonen als een andere lezing mislukt of een naam ontbreekt.' Observed: De gemelde gevallen kloppen op echte gege…

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `d00e6ba5b187`, spec `c2227316e84d`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `d00e6ba5b187`, spec `c2227316e84d`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `d00e6ba5b187`, spec `c2227316e84d`
- Eerdere controlerondes: 8

#### Hoofdbranch

- Hoofdbranch `867b38c3cf97` samengevoegd vóór de review: merge `425380f6dbe1`
- Controles op het samengevoegde resultaat (item #15173): uitkomst green
- Hoofdbranch `d1b3a187691b` samengevoegd vóór de review: merge `bad3e6888fdc`
- Controles op het samengevoegde resultaat (item #15190): uitkomst green
- Hoofdbranch `e94f1da8908b` samengevoegd vóór de review: merge `71f926484fd5`
- Controles op het samengevoegde resultaat (item #15202): uitkomst green
- Hoofdbranch `71256bc472ab` samengevoegd vóór de review: merge `6dd210d1fecc`
- Controles op het samengevoegde resultaat (item #15280): uitkomst green
- Hoofdbranch `f1d476737af0` samengevoegd vóór de review: merge `0725fa86a4b0`
- Controles op het samengevoegde resultaat (item #15289): uitkomst green

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `9e37f8b92d73`, spec `c2227316e84d`, bevindingen: 3
  - hoog: Met de echte jaarcijfers van BAC.US en de analysecode van de startversie reproduceerde ik via gesprekspakket de kop ‘Rendement op eigen vermogen’ zonder ‘vóór belasting’, omdat vastgelegde gespreksbases buiten de herberekening door werk\_bij blijven, waardoor de belegger het rendement anders kan int…
  - hoog: Bij Ahold Delhaize over 2025 verschijnen hetzelfde bedrijfsresultaat van 3.542 miljoen EUR en dezelfde groepswinst van 2.264 miljoen EUR op meerdere kaarten onder zelfstandig vastgelegde namen, hoewel kapitaal.teller en winstkwaliteit.regels die namen leveren, zodat de gedeelde oorzaak uit het rapp…
  - middel: Als alleen een ondernemingsuitkomst met een bekende modelkeuze maar zonder bruikbare jaarcijfers beschikbaar is, maakt de vergelijking twee lege rijkoppen en ‘undefined / ’ doordat de nieuwe naamhelpers ontbrekende definities als lege teksten behandelen, terwijl de startversie de ontbrekende maatst…
  - Tegelijk met de controles (item #15173): controles green in 339 s, review in 189 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `80176bf087b9`, spec `c2227316e84d`, bevindingen: 2
  - hoog: Bij Ahold Delhaize gebruiken de prijstegel voor 2025 (87,4%) en de gespreksvraag over de periode (100,4%) nog letterlijk ‘kas na leases en rente’, hoewel winstkwaliteit.regels die naam levert en de uitkeringskaart hem al leest, zodat een gewijzigde kasdefinitie op dezelfde gebruikersroute verschill…
  - hoog: Voor Ahold Delhaize over 2021–2025 en Shell over 2022–2025 bevat de opgeslagen periode al status.verschil ‘afgeleid uit tabel’, maar de openingsvraag doorloopt opnieuw de boekjaren en verzamelt hun statussen, waardoor de dialoog zelfstandig blijft bepalen welk voorbehoud bij het gemiddelde hoort en…
  - Tegelijk met de controles (item #15190): controles green in 359 s, review in 69 s
- Reviewronde 3: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `5c8ac5dad2f5`, spec `c2227316e84d`, bevindingen: 2
  - hoog: Bij Ahold Delhaize noemt de opgeslagen analyse de groei van 22,2% over 2021–2025 ‘Netto-omzet’ en de beloning van 70 miljoen EUR in 2025 ‘Aandelenbeloning (toelichting)’, maar de groeiconclusie en kaswaterval schrijven zelf ‘omzet’ en ‘Aandelenbeloning’, waardoor deze teksten en het cijferpakket bi…
  - hoog: De opgeslagen analyse van Ahold Delhaize levert voor alle jaren 2021–2025 de volledige formules voor kostprijs per 100 omzet en het herinvesteringsverschil, maar beide kaarten schrijven de bewerkingen opnieuw uit, waardoor de belegger na een formulewijziging een andere uitleg kan lezen dan bij Herk…
  - Tegelijk met de controles (item #15202): controles green in 275 s, review in 66 s
- Reviewronde 4: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `b7cceffda9b1`, spec `c2227316e84d`, bevindingen: 2
  - hoog: Bij Ahold Delhaize komt het verschil van 4.725 miljoen EUR in 2025 rechtstreeks uit kas.bedragen.verschil, maar de kasbrug en het cijferpakket stellen ‘Operationele kasstroom min groepswinst’ opnieuw samen terwijl kas.herkomst.verschil.formule de bewerking al levert, waardoor dezelfde dubbele defin…
  - hoog: De tienjaarskaart van Shell gebruikt voor alle jaren de nieuwste kasformule met aftrek van leasebetalingen, hoewel de ESEF-publicaties over 2021 en 2022 voor 2019 en 2020 respectievelijk 15.469 en 13.947 miljoen USD zonder die aftrek opleveren, waardoor de algemene formule ondanks het afzonderlijke…
  - Tegelijk met de controles (item #15220): controles green in 265 s, review in 314 s
- Reviewronde 5: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `753d786d848e`, spec `c2227316e84d`, bevindingen: 1
  - hoog: Met de opgeslagen prijs van Ahold Delhaize over 2025 en een nagebootste mislukte lezing van Verdienkracht crasht de kaart Vereiste groei op 'klein(undefined)' bij de 138 miljoen EUR aan niet in te delen ontvangsten, terwijl ook de uitkeringskaart haar kasnaam verliest en het voorbehoud over aandele…
  - Tegelijk met de controles (item #15244): controles green in 140 s, review in 84 s
- Reviewronde 6: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `bea1cf372016`, spec `c2227316e84d`, bevindingen: 1
  - hoog: De prijskaarten werken weer zelfstandig, maar bij de opgeslagen uitkomst van Ahold Delhaize over 2021–2025 met uitsluitend een nagebootste ontbrekende naam voor groepswinst crasht het cijferpakket op klein(undefined), en zonder de naam voor vrije kas verschijnt ‘undefined / groepswinst’, doordat de…
  - Tegelijk met de controles (item #15252): controles green in 127 s, review in 128 s
- Reviewronde 7: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `ce3d80222513`, spec `c2227316e84d`, bevindingen: 2
  - hoog: Bij de opgeslagen cijfers van Ahold Delhaize over 2021–2025 met alleen kapitaal.teller weggelaten verliezen zowel omzet als bedrijfsresultaat hun naam, waardoor het cijferpakket de resultaatgroei van 6,7% ten onrechte onderbouwt met de omzet van 75.601 en 92.352 miljoen EUR in plaats van het bedrij…
  - hoog: Bij Ahold Delhaize geeft \[pad weggelaten\] nog HTTP 422 door klein(null) of klein(undefined) wanneer de regel groepswinst behouden blijft maar alleen haar naam ontbreekt, omdat de regel de terugvaltekst overschrijft en de kaart ook rechtstreeks uit de regels leest, een variant die de eerdere triage …
  - Tegelijk met de controles (item #15262): controles green in 140 s, review in 92 s
- Reviewronde 8: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `af611d97386a`, spec `c2227316e84d`, bevindingen: 1
  - hoog: Met de opgeslagen uitkomst van Ahold Delhaize over 2021–2025 geeft \[pad weggelaten\] opnieuw HTTP 422 door klein(undefined) zodra alleen kas.na\_aankopen.aftrek ontbreekt, omdat de kaswaterval deze naam buiten de gezamenlijke naamcontrole leest, waardoor de belegger ondanks beschikbare bedragen het p…
  - Tegelijk met de controles (item #15280): controles green in 203 s, review in 79 s
- Reviewronde 9: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `d00e6ba5b187`, spec `c2227316e84d`, bevindingen: 1
  - middel: Om alleen de boekjaren van een gesprek te tonen laat bestek via overPeriode alle namenlijsten en nu ook de kaswaterval van elk geselecteerd jaar kopiëren en aanvullen, terwijl rechtstreeks selecteren van de boekjaren hetzelfde resultaat geeft zonder deze extra verwerking of gevolgen voor het belegg…
  - Tegelijk met de controles (item #15289): controles green in 154 s, review in 86 s

#### Acceptatieproeven

- Versie `5bd5308815dd`: AFKEUREN
- Versie `0725fa86a4b0`: AFKEUREN

#### Eigenaarsbesluiten

- 2026-12-29 13:27:31: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
