# Stap 07d — Winst sinds het jaarverslag: verslag

## Resultaat

Op **Prijs** staat naast koers / winst op de jaarwinst ook koers / winst op de laatste twaalf maanden, als de onderneming
tussentijdse cijfers in XBRL indient bij de SEC. Anders staat er één reden, met de dag waarop de SEC is doorzocht.

| Module | Wat is toegevoegd |
|---|---|
| Ophalen | Namenlijst, indieningen en XBRL-instanties bij de SEC |
| Applicatie | De zoekopdracht na de jaarstukken, binnen de bestaande functie `lever`. Een fout wordt bewaard en houdt de jaarcijfers niet tegen |
| Normalisatie | De perioden uit het nieuwste bericht, het koppelbewijs voor een Europese onderneming ([tussentijds.py](../../../../../backend/aimm/normalisatie/ondernemingen/tussentijds.py)) en de aandelenbasis |
| Analyse | De som, koers / winst daarop, de leeftijd en de reden als iets open blijft |
| Rapportage | Het gestreepte punt in de brede tegel en in de historiekaart, het vlak met twee staven bij de winst per aandeel, en de rijen onder **Bekijk bedragen** |

Het [ontwerp](../../../../../docs/ontwerp/design.md) en de [README](../../../../../README.md) zijn bijgewerkt.

## Bewijs

Gemeten in de testomgeving van deze worktree op 23 december 2026. De nieuwste slotkoersen zijn van 22 december, dus
koers / winst wijkt bij de Amerikaanse aandelen, Ahold Delhaize en Sligro iets af van de spec (21 december).

| Aandeel | Jaarwinst | Twaalf maanden | Bron van de proef |
|---|---:|---:|---|
| Netflix | 25,0 | 2,53 + 2,90 − 1,97 = 3,46 USD; ≈ 18,3 (63,22) | Broncache |
| Walmart | 45,0 | 2,73 + 2,09 − 2,20 = 2,62 USD t/m 31 oktober 2026; ≈ 46,9 | Broncache |
| Disney | 23,5 | "geen bericht na het jaarverslag", doorzocht op 22 december | Broncache |
| Shell Amsterdam | 15,9 | 3,00 + 2,91 − 1,39 = 4,52 USD; ≈ 10,6 op 21 december | Live **Opnieuw ophalen** |
| Ahold Delhaize, Sligro | 14,4 en 17,2 | "geen tussentijdse cijfers in XBRL", doorzocht op 23 december | Live **Opnieuw ophalen** |
| Bank of America | — | De melding van 07 | Standaardlijst |

- **Vóór het ophalen** toonden Shell, Ahold Delhaize en Sligro de jaarwinst met "nog niet bij de SEC gezocht" en de link naar Verdienkracht.
- **Netflix zonder de vergelijkende 1,97** in het 10-Q van oktober: de periode 1 januari – 30 september 2025 is als ontbrekend
  vastgelegd en er komt geen som.
- **Shell met 3,05 in plaats van 3,00 in het 20-F:** "koppeling aan de SEC niet bevestigd: winst per aandeel over 2025 is 3,00 USD
  in ESEF en 3,05 USD in het 20-F". De jaarwinst blijft staan.
- **Algemeen, niet alleen Shell:** TotalEnergies wordt met dezelfde regels gekoppeld (5,06 en 2,85 USD over het eerste halfjaar;
  beide jaren gelijk in ESEF en 20-F). ASML heeft bij de SEC geen XBRL-bericht van na 2025 en krijgt "geen bericht na het jaarverslag".
- **Een ouder kwartaal telt niet ongemerkt mee.** De lijst met indieningen bepaalt welk 10-Q het nieuwste is; AIMM moet de winst
  daaruit hebben gelezen. Proeven op de vastgelegde leveringen, telkens vóór en na deze regel:

  | Proef | Zonder de regel | Met de regel |
  |---|---|---|
  | NextEra, zonder lijst met indieningen | 3,94 USD t/m maart | "zoeken bij de SEC mislukt", met Opnieuw ophalen |
  | Netflix, van het oktoberbericht alleen het voorblad in Companyfacts | 3,18 USD t/m juni | "zoeken bij de SEC mislukt"; AIMM vraagt het bericht zelf op |
  | Netflix, hetzelfde, met het opgehaalde bericht | 3,18 USD | 3,46 USD t/m september |
  | Netflix en Walmart, ongewijzigd | 3,46 en 2,62 USD | Gelijk |

- **NextEra na ophalen van het septemberbericht:** 5,55 USD. Zijn index bij de SEC verwijst naar het nummer van een mede-indiener;
  Ophalen herkende die links niet, waardoor het bericht ook na verversen zou ontbreken. Dat is hersteld.
- **Shell met hergebruik** (jaarcijfers uit levering 7, zoekopdracht uit levering 11): 4,52 USD en ≈ 10,6 blijven staan. Wijkt in levering 11
  het begrip, de periode of het bedrag af, van de winst per aandeel of van de winst voor de koppeling, dan blijft alleen de
  twaalfmaandsuitkomst open met "koppeling aan de SEC niet bevestigd". De 15,9 blijft staan.
- **Een volgende verversing van Shell** (leveringen 7 en 11 plus een nagebootste derde, een dag later). De jaarcijfers blijven steeds uit
  levering 7 komen en koers / winst op de jaarwinst blijft 15,9:

  | Derde levering | Kiest de nieuwste passende | Kiest de nieuwste, toetst daarna |
  |---|---|---|
  | Ongewijzigd | 4,52 USD | 4,52 USD, met de nieuwe zoekdatum |
  | ESEF-aandeelhouderswinst 2025 van 17.837 naar 17.839 miljoen, winst per aandeel gelijk | 4,52 USD met de oude zoekdatum | Open: "koppeling aan de SEC niet bevestigd", met de nieuwe zoekdatum |
  | Ander winstbegrip, zelfde bedrag | 4,52 USD met de oude zoekdatum | Open, dezelfde reden en de nieuwe zoekdatum |

- **Scherm** bekeken op 1280 en 390 px; de pagina loopt niet over. Verlies over twaalf maanden, een jaarverlies met een positieve
  twaalfmaandswinst en een mislukte zoekopdracht zijn bekeken met nagebootste antwoorden, omdat geen van deze aandelen dat nu heeft.
- **Controles:** `check.sh` 209 geslaagd en typecheck zonder fouten, `architectuur.sh` zonder schendingen, `opslagcontrole.sh` 33 van 33 leveringen.

Nieuwe tests dekken de risico's die ongemerkt een verkeerd getal kunnen geven: een splitsing tussen jaarverslag en bericht,
een SEC-jaarverslag dat afwijkt of ontbreekt, een ouder kwartaal terwijl het nieuwste bericht niet is gelezen, een zoekuitkomst
die bij andere jaarcijfers hoort (ook na een eerdere bevestiging), en een mislukte zoekopdracht die de jaarcijfers zou tegenhouden (in een bestaande test).

**Herhalen:** voeg de aandelen toe via **Zoeken**, open **Prijs** en kies voor de Europese aandelen eerst **Opnieuw ophalen**.

## Keuzes

- **Het koppelbewijs telt alleen winst:** winst per aandeel en winst, in elk winstbegrip dat beide jaarverslagen noemen. Alle
  gedeelde posten vergelijken zou Shell ten onrechte afwijzen: `OperatingExpense` heeft in beide verslagen een ander totaal
  (243.975 en 35.675 miljoen USD over 2025).
- **Een onvolledige verversing gooit de zoekopdracht niet weg.** Bij alle drie de live verversingen gaf het ESEF-register één
  ouder jaarrapport niet terug. AIMM houdt dan de oudere, volledige jaarcijfers. Het scherm bleef daardoor eerst "nog niet bij de
  SEC gezocht" melden. Prijs gebruikt nu de nieuwste zoekopdracht. Elke zoekuitkomst bewaart daarvoor de winstfeiten uit het jaarverslag waarop zij rust:
  begrip, periode, valuta en bedrag. De nieuwste zoekopdracht beslist altijd, ook boven die van de
  gekozen levering. Wijken haar winstfeiten af van de gebruikte jaarcijfers, dan blijft de uitkomst open en telt geen oudere bevestiging.

## Resterende risico's

- Ontbreekt bij een verversing juist het nieuwste ESEF-jaarrapport, dan blijft de twaalfmaandswinst open tot een volgende geslaagde
  verversing. Levert een verversing helemaal geen bruikbare jaarcijfers, dan is er geen nieuwe uitkomst om te toetsen; de vorige blijft
  met haar eigen zoekdatum staan, naast de melding dat vernieuwen is mislukt.
- Een oudere Amerikaanse levering zonder lijst met indieningen (Alphabet) of zonder het nieuwste bericht (NextEra) toont de
  twaalfmaandswinst pas na **Opnieuw ophalen**. Ook een terecht bedrag blijft tot dan open.
- Een Europese onderneming wordt bij de SEC op naam gevonden. Staat zij daar onder een andere naam, dan meldt AIMM "geen
  tussentijdse cijfers in XBRL" terwijl ze er wel kunnen zijn. Een verkeerde naam geeft geen verkeerd bedrag, want de koppeling moet kloppen.
- De drie live verversingen duurden 6 tot 14 minuten, tegelijk gestart. In een aparte proef kostte het zoeken bij de SEC,
  met normaliseren, 3 tot 17 seconden; de rest is het ophalen uit ESEF.
- Een echte storing bij de SEC is niet uitgelokt; het bewaren van de fout is getest met een nagebootste storing.

<!-- promptmanager-loop-run-trace run=720 -->
## Runspoor AIMM #125

Dit runspoor vat het opgeslagen bewijs van AIMM #125 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #125
- Keten: `Implementation`
- Branch: `delivery/run-720-07d-winst-sinds-het-jaarverslag` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `69a7d44dace0`, spec `0d50ca533a2b`

### Release

- Releasecommit: `669b966f8a29`
- Mergecommit: `ccbc7cda51fa`
- Gedeployde commit: `ccbc7cda51fa`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `69a7d44dace0`, spec `0d50ca533a2b`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `69a7d44dace0`, spec `0d50ca533a2b`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `69a7d44dace0`, spec `0d50ca533a2b`
- Eerdere controlerondes: 2

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `bf995ee5ad68`, spec `0d50ca533a2b`, bevindingen: 2
  - hoog: Een mislukte of onvolledige controle van de nieuwste Amerikaanse indiening kan een verouderde twaalfmaandswinst als geslaagd zoekresultaat tonen. Bij de vastgelegde levering van NextEra Energy ontbreekt het 10-Q van september in Companyfacts. Na simulatie van een storing door alleen SEC-indieningen…
  - hoog: Bij hergebruik van een oudere volledige levering vergelijkt prijsreeks uitsluitend einddatum, valuta en numerieke winst per aandeel, waardoor het SEC-koppelbewijs en de tussentijdse bedragen bij een ander winstbegrip of afwijkende ESEF-winst kunnen horen. Shell gebruikt daadwerkelijk levering 7 voo…
  - Tegelijk met de controles (item #12428): controles green in 56 s, review in 151 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `029fe87167bb`, spec `0d50ca533a2b`, bevindingen: 1
  - hoog: Een eerdere geslaagde koppeling maskeert een afwijking bij een volgende verversing doordat hergebruik eerst op gelijke jaarbasis filtert en daarna de nieuwste zoekopdracht kiest. Met de opgeslagen Shell-leveringen 7 en 11 en een gesimuleerde derde levering waarin de ESEF-aandeelhouderswinst over 20…
  - Tegelijk met de controles (item #12435): controles green in 57 s, review in 83 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `69a7d44dace0`, spec `0d50ca533a2b`, bevindingen: geen bevindingen

### Acceptatieproeven

- Versie `669b966f8a29`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-23 02:49:08: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
