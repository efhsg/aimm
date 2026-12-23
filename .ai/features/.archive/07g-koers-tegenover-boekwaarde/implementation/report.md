# Stap 07g — Koers tegenover boekwaarde bij banken en verzekeraars: verslag

## Resultaat

Bij een bank of verzekeraar toont **Prijs** drie tegels: koers / boekwaarde, rendement op boekwaarde en koers / winst. **Bekijk bedragen**
volgt de berekening met **Herkomst** per bedrag. Bank of America is volledig te berekenen. Bij ING en NN Group staat alleen koers / winst vast:
hun XBRL bewijst niet dat er één soort aandelen is en niet dat het hele eigen vermogen van gewone aandeelhouders is.

| Beslissing | Plaats |
|---|---|
| Welk eigen vermogen en welke winst aan gewone aandeelhouders toekomen, met grens en reden | `backend/aimm/normalisatie/boekwaarde.py`, aangeroepen door het model van banken en dat van verzekeraars |
| Welke standaardbegrippen gewoon, preferent of immaterieel zijn | groep `gedeeld.boekwaarde` in beide koppeltabellen |
| Winst per aandeel, aantal en soort | `backend/aimm/normalisatie/per_aandeel.py`, verplaatst uit het model van ondernemingen |
| Welk 10-K met bijlagen bij de levering hoort | `bijlagen` in `backend/aimm/normalisatie/__init__.py` |
| Verhoudingen, "minstens", "hoogstens" en open | `backend/aimm/analyse/boekwaarde.py` |
| Beurswaarde, rekendag en wanneer preferente aandelen het bewijs van één soort niet breken | `_boekwaarde` in `backend/aimm/analyse/prijs.py` |
| Tegels en bedragen | `frontend/app/boekwaarde.tsx`; gedeelde rijen en bronnen in `prijstabel.tsx` |

Elk bedrag staat op eigen bewijs. Een ontbrekend of tegenstrijdig bedrag opent alleen de uitkomsten die ervan afhangen.

README, [ontwerp](../../../../../docs/ontwerp/design.md) en roadmap zijn bijgewerkt.

## Bewijs

**Vastgelegde koersen van 21 december 2026**, met leveringen uit de broncache en de los opgehaalde 10-K-bijlagen, zonder netwerk.
Bedragen in miljoenen:

| Onderneming | Boekwaarde | Winst | Koers / boekwaarde | Zonder goodwill e.d. | Rendement | Op de koers | Koers / winst |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bank of America | 303.243 − 25.992 = 277.251 | 29.055 | 1,2 | 1,6 | 10,5% | 9,0% | 12,3 |
| Progressive | 30.323 | 11.308 | open | niet gemeld | 37,3% | open | 11,7 |
| ING | hoogstens 49.698 | hoogstens 6.327 | open | open | open | open | 12,6 |
| NN Group | hoogstens 19.078 | hoogstens 1.188 | open | open | open | open | 19,5 |

Met een in de proef aangenomen bewijs van één soort aandelen wordt koers / boekwaarde bij Progressive 4,3, bij ING minstens 1,5 en bij NN Group minstens 1,1.

**Alleen een bewezen stand gaat af, en één keer.** Soort en bedrag volgen uit een standaardbegrip dat zelf de stand op de balansdatum meldt: een post in
de rekenrelaties van het totaal, of bij SEC de standaardkolom voor preferente aandelen. Beide kunnen hetzelfde instrument melden; daarom telt alleen
de volledigste. Een naam, een gelijk bedrag of een mutatie zoals een uitgifte zegt niet wat er op de balansdatum in een post zit.

- **Bank of America 2025**: de standaardkolom `us-gaap:PreferredStockMember` van `StockholdersEquity` meldt 25.992. De onderdelen buiten de gewone
  standaardbegrippen zijn samen ook 25.992. Er blijft dus niets onbekends over en 277.251 staat vast.
- **Een uitgifte in een eigen kolom** (vermogen 100, waarvan die kolom 20; beurswaarde 120): geen aftrek en koers / boekwaarde minstens 1,2. Dat geldt als van
  een uitgifte van 10 maar 2 in de kolom staat, en als de uitgifte is afgelost en de 20 uit een overboeking komt.
- **Een aparte reserve van hetzelfde bedrag** (100 = 60 gewoon + 20 preferent + 20 onbekend): één aftrek, boekwaarde hoogstens 80
  en bij beurswaarde 120 minstens 1,5.

**De ESEF-proef van de aftrek staat open.** HSBC zit niet in de broncache. Vervanger is ABN AMRO 2025 (`abn-2025-12-31-1-en`), in miljoenen EUR:

- Bewezen is de opname: 3.233 telt via een rekenrelatie (+1) mee in `EquityAttributableToOwnersOfParent` van 27.040.
- Niet bewezen is de soort van het hele eindsaldo. De kolom loopt van 3.475 + 751 − 1.000 + 7 naar 3.233. De +7 is een overboeking of andere mutatie, en van de
  1.987 aan het begin van 2024 meldt het verslag de herkomst niet. Welk deel met de 1.000 is afgelost, staat er ook niet in.
- AIMM toont daarom hoogstens 27.040 met de reden. Met bewezen soort zou het 23.807 zijn. Nodig is een standaardbegrip voor de soort, met de stand op de balansdatum.

Ook Sampo 2025 blijft zonder aftrek, op hoogstens 8.092.

**Grensgevallen op echte leveringen**

| Geval | Uitkomst |
|---|---|
| NN Group met een toegevoegd tegenstrijdig eigen vermogen van 15.000, vooraan en achteraan gelezen | Beide keren blijft de boekwaarde open met de tegenspraak als reden. De winst blijft hoogstens 1.188 |
| NN Group met een toegevoegde tegenstrijdige winst, beide volgordes | Alleen de winst gaat open. De boekwaarde blijft hoogstens 19.078 |
| Santander, dat geen eigen vermogen van de aandeelhouders als bedrag meldt | De winst van hoogstens 14.101 blijft staan. Het rendement op de koers blijft open door de controle op het aantal aandelen |
| Bank of America zonder `_cal.xml` en `.xsd` | Boekwaarde hoogstens 277.251, met de melding dat bijlagen ontbreken en de link naar **Opnieuw ophalen** |

**Ontbrekend XBRL-bewijs**

| Onderneming | Wat ontbreekt |
|---|---|
| Progressive | Een aantal van nul preferente aandelen op of na het verslageinde. De boekwaarde staat wel vast: elk onderdeel is een standaardbegrip voor gewone aandeelhouders |
| ING | Eén soort aandelen; de soort achter het eigen begrip voor kapitaal en agio samen (17.147); de vergoeding op andere instrumenten |
| NN Group | Eén soort aandelen; een uitsplitsing van 19.078 in rekenrelaties; de soort van de mutatie van −86. De leningen van 1.984 staan buiten 19.078 en zijn niet afgetrokken |
| Santander | Het eigen vermogen van de aandeelhouders zelf als bedrag. Koers / boekwaarde en rendement op boekwaarde blijven open |

- **Echte app.** Bank of America toonde eerst de melding en de link. Na **Opnieuw ophalen** voor Bank of America en Progressive kwamen de bijlagen mee.
  Met de live koers van 22 december 2026 (46,53 USD) staat er 1,2 · 10,5% · 12,2. Bank of America, ING, NN Group en Progressive passen op 390 px.
  Met in de browser weggelaten boekwaarde toont Bank of America nog steeds 9,0% op de koers, de winst en koers / winst.
- **Verder gelijk.** Alle reguliere ondernemingen onder de 32 noteringen in de broncache geven dezelfde uitkomst van Prijs als de startversie. Verdienkracht is bij alle 32
  gelijk. Buiten de vergelijking vallen versienummers en de vermelde tabelregel.
- **Wisselkoers.** Nagebootst met een notering in GBP: zonder wisselkoers van de laatste dag geldt de laatste dag met beide koersen.
- **Controles.** `check.sh` met 235 tests en typecheck, `architectuur.sh` zonder schendingen en `opslagcontrole.sh` met 33 van 33 leveringen zijn groen.

Vier nieuwe tests bewaken de aftrek, tegenstrijdige feiten in elke leesvolgorde, de richting van de grenzen en het rendement op de koers zonder
boekwaarde. Een fout in de eerste drie geeft een aannemelijk maar verkeerd getal.

## Keuzes

- **`IssuedCapital` bewijst geen gewoon aandelenkapitaal.** IFRS kent daarvoor `IssuedCapitalOrdinaryShares`. Het algemene begrip telt alleen als
  07 één soort aandelen bewijst. Daardoor blijven de Europese banken en verzekeraars uit de broncache "hoogstens". Wil Erwin hier meer uitkomsten,
  dan is het toestaan van tekst uit het jaarverslag als bewijs voor deze stap de eenvoudigste weg.
- **De −86 van NN Group is niet afgetrokken.** De verankering zegt "andere uitkering aan eigenaren", niet waarop. De spec noemt hiervoor hoogstens 1.188.
- **De winst van de moedermaatschappij is zonder gemelde vergoeding altijd "hoogstens".** Een begin- en eindbalans zonder andere instrumenten sluit
  niet uit dat er in het jaar een is afgelost. De spec staat bewijs via het verloop over het hele jaar toe. Geen levering in de broncache
  biedt dat, dus die route is niet gebouwd. Een rechtstreeks bedrag voor gewone aandeelhouders staat wel vast.

## Resterende risico's

- Europese banken melden andere instrumenten vaak in een eigen begrip, zoals ABN AMRO en Sampo. De boekwaarde blijft dan een juiste, maar ruime
  bovengrens. De werkelijke koers / boekwaarde kan duidelijk hoger liggen dan het getoonde "minstens".
- Amerikaanse banken die `AdditionalPaidInCapital` zonder soort melden, blijven bij preferente aandelen "hoogstens".
- Er is geen architectuurconflict gevonden.

<!-- promptmanager-loop-run-trace run=724 -->
## Runspoor AIMM #129

Dit runspoor vat het opgeslagen bewijs van AIMM #129 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #129
- Keten: `Implementation`
- Branch: `delivery/run-724-07g-koers-tegenover-boekwaarde` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `5689be783833`, spec `0b7a6d26c2ef`

### Release

- Releasecommit: `3f1fcfb9e3ed`
- Mergecommit: `29e740336420`
- Gedeployde commit: `29e740336420`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `5689be783833`, spec `0b7a6d26c2ef`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `5689be783833`, spec `0b7a6d26c2ef`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `5689be783833`, spec `0b7a6d26c2ef`
- Eerdere controlerondes: 3

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `c618a365bc1b`, spec `0b7a6d26c2ef`, bevindingen: 5
  - hoog: Een gelijk bedrag geldt als bewijs voor preferent kapitaal, waardoor mijn sluitende SEC-proef met 100 eigen vermogen, 60 gewoon kapitaal, 20 preferent kapitaal en een afzonderlijke reserve van eveneens 20 hetzelfde preferente feit tweemaal aftrekt en bij beurswaarde 120 en winst 8 ten onrechte exac…
  - hoog: De boekwaarde gebruikt de eerste vindplaats als financieel bedrag en negeert afwijkende herhalingen, waardoor ik met een extra tegenstrijdig balansfeit in de echte NN-levering van 2025 uitsluitend door de volgorde te wisselen hoogstens 15.000 of 19.078 miljoen EUR kreeg, zodat een foutieve tagging …
  - hoog: De controle op uitsluitend gewoon vermogen gaf in mijn proef al True voor twee onuitgesplitste aandeelhouderstotalen aan het begin en einde zonder enige jaarmutatie, waardoor een gedurende het jaar afgelost instrument met een coupon bij een sluitende gewone eindbalans ongemerkt de volledige moederw…
  - middel: Het ontbreken van aandeelhoudersvermogen wist ook de zelfstandig rapporteerbare winst en blokkeert het rendement op de koers, zoals bij Santander 2025 waar het echte XBRL-feit ProfitLossAttributableToOwnersOfParent van 14.101 miljoen EUR uit Bekijk bedragen verdwijnt en de analyse voor alle vier ui…
  - middel: De herstelmelding controleert uitsluitend de aanwezigheid van \_htm.xml, waardoor een gedeeltelijk geslaagde SEC-ophaling met voorblad maar zonder rekenrelaties in \_cal.xml of .xsd de belegger geen verwijzing naar Opnieuw ophalen geeft en de ontbrekende aftrek als een gebrek van het verslag kan over…
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `52a9ae790851`, spec `0b7a6d26c2ef`, bevindingen: 1
  - hoog: De nieuwe kolomcontrole negeert de totale uitgifte en behandelt ontbrekende mutaties van aandelenkapitaal en agio als nul, waardoor mijn proef met een gedeeltelijk getagde gewone aandelenuitgifte van 10 waarvan 2 in een afzonderlijke reserve staat die hele reserve van 20 zonder bewezen instrumentso…
  - Tegelijk met de controles (item #12497): controles green in 43 s, review in 65 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `c2d802b39e6b`, spec `0b7a6d26c2ef`, bevindingen: 1
  - hoog: Een bewezen uitgifte in een vergelijkingsjaar blijft de volledige eindstand van dezelfde kolom rechtvaardigen, zelfs toen in mijn sluitende proef de uitgifte van 10 uit 2024 in 2025 volledig was afgelost en de resterende 20 uitsluitend uit een overboeking van ingehouden winst kwam, waardoor een ver…
  - Tegelijk met de controles (item #12504): controles green in 41 s, review in 61 s
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `5689be783833`, spec `0b7a6d26c2ef`, bevindingen: geen bevindingen

### Acceptatieproeven

- Versie `3f1fcfb9e3ed`: ONVOLLEDIG

### Eigenaarsbesluiten

- 2026-12-23 11:49:15: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
