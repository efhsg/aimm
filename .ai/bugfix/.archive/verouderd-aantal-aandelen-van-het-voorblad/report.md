# Een aantal aandelen van elf jaar oud staat als het aantal van nu

**Status:** concept · [roadmap](../../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
gevonden op 30 december 2026 bij de meting voor de kaart Prijsmaatstaven · akkoord Erwin op 30 december · lus #324
is gestopt omdat dit rapport de oudere koers onnauwkeurig beschreef; die zin is hieronder verbeterd

## Symptoom

Open **Prijs** van Nike (`NKE.US`), kaart Prijsmaatstaven. Daar staat:

> Aantal aandelen · 855.351.589 · per 17 juli 2015 · gerapporteerd

Het controlecijfer op dezelfde kaart is 1.487.100.000 per 30 november 2026 en het jaarcijfer 1.482.900.000 per
31 mei 2026. Het getoonde aantal komt van het voorblad van een verslag uit 2015. De toelichting zegt terecht: "Meer dan één soort aandelen; het voorblad van het laatste 10-K meldt
het aantal per soort aandelen." De beurswaarde is daarom open, dus er hangt nu geen bedrag van af. Maar het aantal
zelf staat er met de status "gerapporteerd", en het cijferpakket geeft het zo aan de specialist.

Bij Alphabet (`GOOGL.US`) is de toestand dezelfde en de uitkomst juist: het aantal is open met de reden "Het
SEC-voorblad meldt geen totaal aantal aandelen tot en met de koersdatum." Het verschil: Alphabet meldde nooit één
totaal, Nike tot 2015 wel. Bij de andere tien aandelen is de peildatum van 2025 of 2026.

## Oorzaak

Normalisatie leest van het SEC-voorblad de laatste vier totalen zonder uitsplitsing en geeft ze als opgaven mee
([per_aandeel.py](../../../../backend/aimm/normalisatie/per_aandeel.py), `_voorblad`). Zij stelt in dezelfde functie
vast dat het voorblad van het laatste 10-K het aantal per soort meldt, en ook of het nieuwste verslag nog een totaal
heeft. Die vaststellingen gaan alleen naar het bewijs voor één soort aandelen. De opgaven zelf blijven staan, hoe
oud ook.

Analyse kiest daarna de nieuwste opgave tot en met de koersdatum
([prijs.py](../../../../backend/aimm/analyse/prijs.py), `_aantal`). Zij weet niet dat die reeks is gestopt.

De soort: een gegeven uit een eerdere publicatie blijft gelden nadat de onderneming het is gaan uitsplitsen of niet
meer meldt. Niemand beslist dat het is vervallen.

De gestopte lus #324 vond een route die past: Normalisatie geeft bij de opgaven mee vanaf welke dag zij niet meer
tellen en waarom, en Analyse volgt dat. De bouwer mag een andere route kiezen.

## Gewenst gedrag

- **Een totaal van het voorblad telt alleen zolang de onderneming het nog meldt.** Meldt het voorblad van het laatste
  10-K het aantal per soort, of heeft het nieuwste verslag geen totaal meer, dan is het aantal aandelen open, met die
  reden. Normalisatie beslist dat: zij leest het voorblad.
- **Bij Nike is het aantal aandelen open**, zoals bij Alphabet, met de reden dat het voorblad het aantal per soort
  meldt. De controlecijfers blijven zichtbaar zoals nu. De beurswaarde blijft open met dezelfde reden als nu.
- **De reeks eindigt met het eerste verslag waarvan het voorblad geen totaal meer meldt.** Ligt de koersdatum vóór
  dat verslag, dan telt het laatste totaal tot en met die dag, zoals nu. Ligt zij erna, dan is het aantal open, ook
  als zij vóór het nieuwste voorblad ligt. Bij Nike eindigde de reeks in 2015: een koers van 30 september 2026 geeft
  dus ook een open aantal. Dit gaat voor op "zoals nu".
- **Er komt geen leeftijdsgrens.** Een grens in dagen of jaren beslist niet of de reeks is gestopt.
- **Bij de andere elf aandelen wijzigt geen cijfer.**
- Buiten dit herstel: het aantal aandelen per soort optellen tot een totaal. Dat is een nieuwe afleiding en hoort bij
  de stap voor Prijsmaatstaven.

## Acceptatie

Beproef op een proefdatabase met de leveringen uit de gedeelde broncache.

1. **Prijs** van Nike, kaart Prijsmaatstaven: het aantal aandelen is open met de reden dat het voorblad van het
   laatste 10-K het aantal per soort meldt. Het getal 855.351.589 staat nergens meer als aantal van nu: niet op de
   kaart, niet in de pakkettekst en niet in de cijferlijst. De controlecijfers en de open beurswaarde zijn gelijk aan
   de startversie (`main` bij de start van de bouw).
2. Alphabet is gelijk aan de startversie.
3. De andere tien aandelen: elk cijfer op Verdienkracht en Prijs is gelijk aan de startversie, ook het aantal
   aandelen met zijn peildatum bij Netflix, Disney, Bank of America, Micron en Genuine Parts.
4. Nagebootst in de proefdatabase, op een aandeel met één totaal op het voorblad: haal het totaal uit het nieuwste
   verslag terwijl het verslag ervoor het nog heeft. Het aantal is open met de reden dat het nieuwste voorblad geen
   totaal meldt, ook al is het vorige totaal maar één kwartaal oud. Een bouw met een leeftijdsgrens zakt hierop.
5. De tegenproef: zet bij datzelfde aandeel de koersdatum vóór het eerste verslag zonder totaal. Het aantal is het
   laatste totaal tot en met die dag, zoals op de startversie.
6. Een oudere koers na het einde van de reeks: zet bij Nike de koersdatum op 30 september 2026, vóór het nieuwste
   voorblad van 2 oktober 2026. Het aantal blijft open en 855.351.589 keert niet terug. Hetzelfde geldt voor elk
   ander aandeel in de gedeelde broncache waarvan de reeks eerder eindigde, zoals Ford.
7. Het bouwverslag noemt per stap het aandeel, de getoonde tekst vóór en na en de reden.

## Reparatie

**Oorzaak.** Normalisatie wist dat Nike per soort is gaan melden, maar gaf dat niet mee bij de oude totalen. Analyse koos
daardoor het nieuwste totaal tot en met de koersdatum, hoe lang de reeks ook was gestopt.

**Herstel.**

- Normalisatie ([per_aandeel.py](../../../../backend/aimm/normalisatie/per_aandeel.py), `_voorblad`) geeft een gestopt totaal
  `vervalt` mee: de indieningsdag van het eerste latere verslag zonder totaal, met de reden. Meldt het laatste 10-K per soort,
  dan geldt het totaal uiterlijk tot dat 10-K, ook als een later verslag weer een totaal noemt. De redenen zijn dezelfde
  zinnen als bij het bewijs voor één soort aandelen.
- Analyse ([prijs.py](../../../../backend/aimm/analyse/prijs.py), `_aantal`) laat het aantal open zodra de koersdatum op of na die
  dag ligt.
- Er is geen leeftijdsgrens. `PUBLICATIEKEUZE` (165) en `PRIJSVERSIE` (42) zijn verhoogd, zodat opgeslagen uitkomsten
  opnieuw worden berekend.
- Eén regressietest met vier gevallen in `test_prijs.py`: vóór en op de dag van het eerste verslag zonder totaal, en vóór en na
  een 10-K per soort.

Een onderbreking, waarna een later verslag weer een totaal meldt, volgt dezelfde regel. Een koers in dat gat geeft een open aantal met "Het
SEC-voorblad meldde op de koersdatum geen totaal aantal aandelen meer."

**Bewijs.** Proefdatabase met dertien aandelen uit de gedeelde broncache: de twaalf uit de app en Ford. Startversie `a552f66`
en de nieuwe versie rekenden op dezelfde leveringen en dezelfde opgeslagen prijsbestanden, met een koers van 29 december 2026.

| Stap | Aandeel en koersdatum | Aantal vóór | Aantal na en reden |
|---|---|---|---|
| 1 | Nike, 29 dec 2026 | 855.351.589, per 17 juli 2015, gerapporteerd | open: "Het voorblad van het laatste 10-K meldt het aantal per soort aandelen." |
| 2 | Alphabet, 29 dec 2026 | open: "Het SEC-voorblad meldt geen totaal aantal aandelen tot en met de koersdatum." | gelijk |
| 3 | Netflix | 4.106.325.903, per 30 sep 2026 | gelijk |
| 3 | Disney | 1.708.029.668, per 11 nov 2026 | gelijk |
| 3 | Bank of America | 6.900.209.006, per 29 okt 2026 | gelijk |
| 3 | Micron | 1.130.655.076, per 10 dec 2026 | gelijk |
| 3 | Genuine Parts | 137.864.682, per 16 okt 2026 | gelijk |
| 3 | ASML | 385.400.000, per 31 dec 2025 | gelijk |
| 3 | TotalEnergies | 2.142.883.014, per 31 dec 2025 | gelijk |
| 3 | Ahold Delhaize | 873.011.999, EODHD zonder peildatum | gelijk |
| 3 | Shell | 5.598.377.696, EODHD zonder peildatum | gelijk |
| 3 | Sligro | 44.016.815, EODHD zonder peildatum | gelijk |
| 4 | Genuine Parts zonder totaal in het 10-Q van 20 okt 2026; 29 dec 2026 | 137.859.758, per 17 juli 2026 | open: "Het voorblad van het nieuwste SEC-verslag meldt geen totaal aantal aandelen." |
| 5 | Hetzelfde, 19 okt 2026 | 137.859.758, per 17 juli 2026 | gelijk |
| 6 | Nike, 30 sep 2026 | 855.351.589, per 17 juli 2015 | open, reden als stap 1 |
| 6 | Ford, 30 sep en 29 dec 2026 | 3.727.332.952, per 28 apr 2011 | open, reden als stap 1 |

- Stap 1 tot en met 3: veld voor veld vergeleken over de hele opgeslagen uitkomst van Prijs en Verdienkracht. Bij Nike en Ford
  wijzigt alleen het aantal met zijn peildatum, status en bronfeit. Bij de andere elf verschillen alleen de versienummers.
- Stap 1 in de browser: 855.351.589 staat niet meer op Prijs, in de pakkettekst of in het cijferscherm van het gesprek. De reden bij de
  beurswaarde is gelijk.
- Stap 4 tot en met 6 zijn doorgerekend met de code van de app op de levering en prijsbestanden uit de proefdatabase, met een
  ingekorte koersreeks en bij stap 4 en 5 een aangepast SEC-bestand. Deze uitkomsten zijn niet opgeslagen of in het scherm bekeken.
- Tegenproeven: Nike op 14 augustus 2015 en Ford op 1 juli 2011 houden hun laatste totaal. Micron zonder het totaal van
  9 oktober 2026 is op 2 november open en heeft op 29 december weer het totaal van 10 december.
- `check.sh` (504 tests), `architectuur.sh` en `opslagcontrole.sh` (37 leveringen) zijn groen.

**Routes.** Het aantal wordt alleen in `_aantal` gekozen; kaart, pakkettekst, gesprek en waardering volgen die uitkomst.
Alle zestien SEC-leveringen van vijftien ondernemingen in de broncache zijn met de nieuwe regel gelezen. Alleen bij Nike en Ford is de reeks gestopt.
Alphabet meldde nooit een totaal. ESEF en EODHD kennen geen reeks van het voorblad en wijzigen niet.

**Afwijking van de beschrijving.** De controlecijfers 1.487.100.000 en 1.482.900.000 staan in de opgeslagen uitkomst van Nike, vóór en na
gelijk. Het scherm toonde ze op de startversie al niet. Dat is niet gewijzigd.

**Grens.** De regel ziet alleen verslagen die in het SEC-bestand Companyfacts staan. Een nieuwer verslag dat daar nog ontbreekt, beëindigt de reeks niet.

<!-- promptmanager-loop-run-trace run=920 -->
### Runspoor AIMM #325

Dit runspoor vat het opgeslagen bewijs van AIMM #325 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #325
- Keten: `Bugfix`
- Branch: `delivery/run-920-verouderd-aantal-aandelen-van-het-voorblad` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `d21df9729305`, spec `0689c9a49fae`

#### Release

- Automatisch geaccepteerd op 2026-12-30 05:18:51 na een positieve acceptatieproef (item #15905).
- Releasecommit: `1245bb0a10fb`
- Mergecommit: `3aeb51ab7ad3`
- Gedeployde commit: `3aeb51ab7ad3`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run:
  - 2026-12-30 04:47:58: PromptManager accepteerde de release

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `d21df9729305`, spec `0689c9a49fae`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `d21df9729305`, spec `0689c9a49fae`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `d21df9729305`, spec `0689c9a49fae`
- Eerdere controlerondes: 2

#### Hoofdbranch

- Hoofdbranch `532e74d6680d` samengevoegd na de acceptatie: merge `4d9a52acb19d`
- Controles op het samengevoegde resultaat (item #15886): uitkomst invalid
- Hoofdbranch `78e8e47a53ce` samengevoegd vóór de review: merge `1245bb0a10fb`
- Controles op het samengevoegde resultaat (item #15897): uitkomst green

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `040a92b51f7b`, spec `0689c9a49fae`, bevindingen: 1
  - hoog: Bij een nagebootste leesfout tijdens de overgang van publicatiekeuze 164 naar 165 rekent Prijs met de oude Nike-reeks zonder vervaldatum en presenteert zowel de kaart als de gespreksbasis opnieuw 855.351.589 als gerapporteerd, zonder foutmelding bij Prijs, waardoor de belegger en specialist dit ach…
  - Tegelijk met de controles (item #15864): controles green in 299 s, review in 139 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `d21df9729305`, spec `0689c9a49fae`, bevindingen: 1
  - middel: Bij de nagebootste onderbreking in Microns echte 10-K van 9 oktober 2026 krijgt een koers van 11 december alweer 1.130.655.076 aandelen uit het pas op 18 december ingediende 10-Q, doordat de hervatting de peildatum volgt terwijl het vervallen de indieningsdatum volgt, waardoor de belegger bij een h…
  - Tegelijk met de controles (item #15897): controles green in 255 s, review in 99 s

#### Acceptatieproeven

- Versie `1515dccd103c`: AKKOORD
- Versie `1245bb0a10fb`: AKKOORD

#### Eigenaarsbesluiten

- 2026-12-30 05:05:46: beschermde paden geaccepteerd: `scripts/architectuur/voorbeelden/schoon/backend/aimm/normalisatie/banken.py`

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
