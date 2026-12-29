# Rapportage schrijft zelf wat de analyse-uitkomst al levert

## Symptoom

Afwijking van de [Architectuur](../../../CLAUDE.md#architectuur). De afspraak: "Rapportage toont de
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
| [vergelijking.tsx](../../../frontend/app/vergelijking.tsx) | plakt bij een bank "vóór belasting" achter de naam van de maat | `RENDEMENT` in [banken.py](../../../backend/aimm/analyse/banken.py) |
| [rendement.tsx](../../../frontend/app/verdienkracht/rendement.tsx) | stelt de titel "Rendement op … vóór belasting" samen als de kaart geen titel heeft | dezelfde naam in de uitkomst |
| [rapport.tsx](../../../frontend/app/verdienkracht/rapport.tsx) | de formule van de operationele marge als vaste zin | `uitleg` in [ondernemingen.py](../../../backend/aimm/analyse/ondernemingen.py) |
| [kerncijfers.tsx](../../../frontend/app/verdienkracht/kerncijfers.tsx) | de namen "Operationele marge" en "Rendement op aangewend kapitaal" | `maat` en de maten van het kapitaal |
| [winstkwaliteit.tsx](../../../frontend/app/verdienkracht/winstkwaliteit.tsx) | de staaf "Rente en dividend" | "Saldo van rente en dividend" in [kasstroom.py](../../../backend/aimm/analyse/kasstroom.py) |
| [herinvestering.tsx](../../../frontend/app/verdienkracht/herinvestering.tsx) | een eigen lijst met "gerapporteerd" en "geschat uit afschrijvingen" | `status` in [herinvestering.py](../../../backend/aimm/analyse/herinvestering.py) |
| [index.tsx](../../../frontend/app/verdienkracht/index.tsx) | een eigen voorbehoud voor een eerder opgeslagen uitkomst | `voorbehoud` per periode in de kerncijfers |
| [vergelijking.tsx](../../../frontend/app/vergelijking.tsx) | de maatstaven per rekenmodel | `toetscijfers` geeft per model naam en formule |
| [dialoog/cijfers.tsx](../../../frontend/app/dialoog/cijfers.tsx) | leest uit de schermtekst of een cijfer geschat is | de markering en status per cijfer in de uitkomst |

## Oorzaak

Analyse levert getallen en codes, en bij een deel van de maten ook naam, formule of uitleg. Elke kaart
heeft eigen woordenlijsten en zinnen. Waar de uitkomst het gegeven later ook ging leveren, bleef de
tekst in de kaart staan. Een eerder herstel
([rapportage-beslist-zelf](../.archive/rapportage-beslist-zelf/report.md)) behandelde vijf gevallen en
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
- Bij een bank zat de oorzaak in Analyse. `RENDEMENT` in [banken.py](../../../backend/aimm/analyse/banken.py)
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

De gedeelde namen staan in [namen.ts](../../../frontend/app/verdienkracht/namen.ts). Alleen verwijzingen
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

- `postnamen` in [namen.ts](../../../frontend/app/verdienkracht/namen.ts) leest de eerste drie uit `kapitaal.inkomsten`, `kapitaal.teller`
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
