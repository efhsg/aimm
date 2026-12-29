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
- **Namen zonder tegenhanger in de uitkomst:** groei, aandeelhouders, weerbaarheid, winstbrug, prijsmaatstaven,
  kostprijs, brutowinst, netto rentebaten en overige baten. Ook de korte grafieklabels Rendement, Marge en Omloop blijven.
