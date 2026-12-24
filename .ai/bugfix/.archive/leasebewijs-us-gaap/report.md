# Kas blijft "vóór aflossing van financiële leases" terwijl geen verslag financiële leases toelicht

## Symptoom

Bij Netflix (NFLX, Verenigde Staten) meldt AIMM op de jaarcijfers van 22 december 2026 over
elk boekjaar 2021–2025: "Aflossing van financiële leases: ontbreekt". Daardoor draagt elke
uitkomst die op de kas rust het voorbehoud "vóór aflossing van financiële leases":

- **Verdienkracht.** Kas na leases en rente per jaar en over 2022–2025 (24.927 tegenover
  29.593 miljoen USD, 84,2%). Voor 2023 blijft de conclusie open, terwijl de kas (6.926) boven
  de groepswinst (5.408) ligt.
- **Prijs.** Het kasrendement (3,6% en 2,3%) en de uitkering (minstens 96% van de kas).

De belegger leest zo een onzekerheid die de verslagen zelf wegnemen. In het gesprek met de
forensisch accountant van [D2](../../../features/.archive/d2-rollen-en-opdracht/spec.md) werd dit
voorbehoud de hoofdbevinding.

## Oorzaak

De [US GAAP-strategie](../../../../backend/aimm/normalisatie/ondernemingen/kas/strategieen/us_gaap.py)
zoekt alleen de rechtstreekse post `us-gaap:FinanceLeasePrincipalPayments`. Zonder die post
legt [`Opgave.neem`](../../../../backend/aimm/normalisatie/ondernemingen/kasposten.py) vast:
"Geen afzonderlijke XBRL-post". De strategie onderscheidt niet of de post ontbreekt omdat het
verslag haar niet uitsplitst, of omdat de onderneming geen financiële leases toelicht.

Bij Netflix geldt het tweede. In elk 10-K over 2019–2025 sluit de rekenrelatie van de
leasetoelichting: leasekosten (`us-gaap:LeaseCost`) = operationele leasekosten
(`OperatingLeaseCost`) + kortlopende leasekosten (`ShortTermLeaseCost`). Geen van die zeven
verslagen bevat een begrip, lid of tekst over financiële leases. Onder US GAAP zijn de kosten
van een financiële lease een verplicht deel van die toelichting (ASC 842-20-50-4).

Dezelfde vraag wordt op een tweede plek apart beslist. De
[afschrijvingen](../../../../backend/aimm/normalisatie/ondernemingen/afschrijvingen.py) maken de
vervangingsbehoefte een bovengrens zodra de jaarlast op gebruiksrechten uit financiële leases
ontbreekt.

De [analyse](../../../../backend/aimm/analyse/kasstroom.py) rekent al goed met wat zij krijgt:
een bekende aftrek van nul neemt het voorbehoud weg, een ontbrekende houdt het in stand.

## Bronproef

Gelezen op 24 december 2026 in de broncache: het register en de vaste lijst `loop-65`, alle
10-K's vanaf boekjaar 2019 van de twaalf Amerikaanse ondernemingen met het model "onderneming".
Per verslag: de aflossingspost, elk begrip voor financiële leases of capital leases en de
rekenrelatie van `LeaseCost` met haar bedragen. De kolom "nu" is wat AIMM per boekjaar
vastlegt; een later verslag meldt vaak ook eerdere jaren.

| Onderneming | Aflossing nu bekend | Nu open | Uitkomst van de regel hieronder |
|---|---|---|---|
| Netflix | — | 2019–2025: leasekosten sluiten zonder financieel deel; geen verslag noemt financiële leases | **nul, afgeleid, 2019–2025** |
| Walmart, Disney, Ford | alle jaren onder de nieuwe leasestandaard | — | ongewijzigd |
| Philip Morris | 2019–2025 | — | ongewijzigd |
| Alphabet | 2022–2025 | 2019–2021: verplichting uit financiële leases gemeld, geen aflossing | open |
| Micron | 2020–2023 | 2024–2026: het nieuwste verslag meldt de aflossing niet meer | open |
| Apple | — | 2020–2026: verplichting uit financiële leases, 1.456 miljoen USD in 2026 | open |
| Nike, Genuine Parts, UnitedHealth | — | alleen operationele leasebegrippen, geen totaal van leasekosten met rekenrelatie | open |
| NextEra | — | alleen Companyfacts, geen bijlagen met rekenrelaties | open |

Drie tegenproeven bepalen de regel:

- **Philip Morris: één verslag is niet genoeg.** In de 10-K's over 2019 en 2020 sluiten de
  leasekosten zonder financieel deel. Het verslag over 2021 (0001413329-22-000011) meldt over
  diezelfde jaren 15 en 19 miljoen USD aflossing.
- **Alphabet: de leasekosten alleen zijn niet genoeg.** In de 10-K's over 2019–2023 sluiten de
  leasekosten zonder financieel deel. Het verslag over 2022 (0001652044-23-000016) meldt een
  verplichting uit financiële leases van 2.086 (2021) en 2.142 (2022) miljoen USD.
- **Nike: afwezigheid van begrippen alleen is niet genoeg.** Vanaf 2021 meldt Nike geen enkel
  begrip voor financiële leases, maar schrijft in elke leasetoelichting: "finance leases were
  not a material component of the Company's lease portfolio". Ze bestaan dus.

De leasekosten van Netflix in duizenden USD, uit het verslag waaruit AIMM de kasopgave van
dat jaar neemt:

| Boekjaar | Verslag | Leasekosten | Operationeel | Kortlopend |
|---|---|---:|---:|---:|
| 2021 | 0001065280-24-000030 | 542.570 | 389.805 | 152.765 |
| 2022 | 0001065280-25-000044 | 608.428 | 413.664 | 194.764 |
| 2023 | 0001065280-26-000034 | 638.678 | 430.856 | 207.822 |
| 2024 | 0001065280-26-000034 | 665.973 | 468.282 | 197.691 |
| 2025 | 0001065280-26-000034 | 710.961 | 503.637 | 207.324 |

Het verslag over 2018 (0001065280-19-000043) meldt nog verplichtingen uit financiële leases
onder de oude standaard (28 miljoen USD). De jaren vóór de nieuwe leasestandaard blijven open.

## Gewenst gedrag

1. **De rechtstreekse post gaat voor.** Meldt enige publicatie over het boekjaar
   `us-gaap:FinanceLeasePrincipalPayments`, dan verandert er niets en is er geen afgeleide nul.
2. **Ontbreekt die post, dan is de aflossing nul als de verslagen geen financiële leases
   toelichten.** Dat vraagt alle drie:
   - in de publicatie van de kasopgave bestaat de rekenrelatie van `us-gaap:LeaseCost` voor
     dezelfde periode en groep, en zij sluit op de gemelde bedragen;
   - elk deel is een standaardbegrip voor operationele, kortlopende of variabele leasekosten
     of voor inkomsten uit onderverhuur, vastgelegd in de
     [koppeltabel](../../../../backend/aimm/normalisatie/tabellen/us-gaap.json). Een financieel,
     eigen of onbekend deel houdt de nul tegen;
   - geen enkele publicatie die het boekjaar meldt, bevat een standaardbegrip voor financiële
     leases van de huurder. Dat geldt ook voor een begrip op de balans, voor een ander jaar,
     als lid van een as of zonder bedrag, voor de begrippen van de oude standaard (capital
     leases) en voor begrippen die financiële leases met schuld of met operationele leases
     samennemen. Begrippen voor leasevorderingen van een verhuurder tellen niet.
3. **Anders blijft de aflossing open**, met een reden die zegt wat de nul tegenhoudt: een
   verslag meldt financiële leases zonder aflossing, of het licht zijn leasekosten niet
   sluitend toe. Een ontbrekende of onleesbare bijlage geeft open, nooit nul.
4. **De nul is een afleiding en zo staat zij er.** De regel toont 0 met de uitleg dat de
   verslagen alleen operationele leases toelichten en dat een niet-materieel bedrag niet is
   uitgesloten. De herkomst wijst naar de leasekosten en hun delen met hun bedragen. De
   markering "afgeleid uit toelichting" gaat mee naar de kas, het kasrendement en de
   uitkering, zoals bij de [leasebetaling onder IFRS](../../../../backend/aimm/normalisatie/ondernemingen/leasebetalingen.py).
   De nul is niet geschat.
5. **Eén vaststelling, twee gebruikers.** Of de verslagen financiële leases toelichten, stelt
   de normalisatie één keer vast. De aflossing en de jaarlast op gebruiksrechten bij de
   vervangingsbehoefte gebruiken dezelfde uitkomst.
6. De keuze hoort in de US GAAP-regels van de normalisatie, met de begrippen in de
   koppeltabel. Analyse, opslag en rapportage volgen wat zij krijgen. Geen herkenning op
   naam, geen uitzondering per onderneming, geen nieuwe bronopvraag en geen tekst uit een
   tekstblok. IFRS kent dit onderscheid niet en verandert niet.

Wat de bouwer aantreft: de kasopgave van één publicatie bevat de leasekosten en de
rekenrelaties van alle rollen, maar geen balansfeiten, geen feiten met een uitsplitsing en
geen andere publicaties. De derde voorwaarde vraagt dus invoer die de strategie nu niet
krijgt. Bij voortgezette activiteiten leest de [keuze van de kasopgave](../../../../backend/aimm/normalisatie/ondernemingen/kasstroom.py)
de bronposten van de leases; een nul zonder kaspost mag daar niet stuklopen of weer open raken.

## Acceptatie

1. Open Netflix (NFLX) in **Verdienkracht**, vijf jaar, na de gebruikelijke herberekening.
   Bedragen in miljoenen USD.

   | Boekjaar | Aflossing financiële leases | Kas na leases en rente | Groepswinst | Kas tegenover winst |
   |---|---:|---:|---:|---|
   | 2021 | 0 | hoogstens −132 | 5.116 | minder |
   | 2022 | 0 | 1.619 | 4.492 | minder |
   | 2023 | 0 | 6.926 | 5.408 | **meer** (was: open) |
   | 2024 | 0 | 6.922 | 8.712 | minder |
   | 2025 | 0 | 9.461 | 10.981 | minder |

   Over 2022–2025 blijft het 24.927 tegenover 29.593, 84,2%, minder kas dan winst. Het
   voorbehoud "vóór aflossing van financiële leases" staat nergens meer. In de plaats daarvan
   staat "afgeleid uit toelichting" bij de kas, het kasrendement (3,6% en 2,3%) en de
   uitkering. De herkomst van de nul toont per jaar de drie bedragen uit de tabel hierboven.
   Bij tien jaar zijn ook 2019 en 2020 nul en blijven de jaren vóór 2019 open.
2. Toon op de opgeslagen selectie en het register dat geen andere onderneming een afgeleide
   nul krijgt en dat elke nu bekende aflossing per boekjaar gelijk blijft. Verklaar elke
   andere gewijzigde beleggersuitkomst vanuit de bron, ook bij de vervangingsbehoefte.
3. Bewaar de kleinste proef voor het ernstigste risico, een onterechte nul. Dezelfde sluitende
   leasekosten zonder financieel deel geven nul. Zij blijven open zodra een andere publicatie
   over hetzelfde boekjaar de aflossing meldt (Philip Morris 2019) of één begrip voor
   financiële leases bevat (Alphabet 2021: de leasekosten uit 0001652044-24-000022, de
   verplichting uit 0001652044-23-000016).

## Buiten deze reparatie

- **Nike, Genuine Parts en UnitedHealth** blijven open. Zonder sluitend totaal van de
  leasekosten rest alleen de afwezigheid van begrippen, en Nike laat zien dat die niets zegt.
- **Apple, Alphabet 2019–2021 en Micron 2024–2026** hebben financiële leases zonder bruikbare
  aflossing. Bij Micron melden oudere verslagen 155 en 323 miljoen USD over 2024 en 2025; het
  nieuwste verslag bevestigt die niet. Dat is een bestaand, apart gemis.
- **NextEra** heeft geen bijlagen met rekenrelaties.
- **Jaren vóór de nieuwe leasestandaard**, per onderneming verschillend.

## Reparatie

### Oorzaak en herstel

De normalisatie keek alleen of de aflossing als kaspost was gemeld. Of de verslagen financiële leases
toelichten, stelde zij nergens vast. De nieuwe module
[leasetoelichting](../../../../backend/aimm/normalisatie/ondernemingen/leasetoelichting.py) doet dat één keer per
boekjaar, na de keuze van de kasopgave:

- Een gemelde aflossing gaat altijd voor, ook als het bedrag niet bruikbaar is.
- De nul vraagt sluitende leasekosten in het verslag van de kasopgave, met alleen toegestane delen, en geen
  enkel begrip voor financiële leases in enig verslag over dat boekjaar.
- Anders blijft de aflossing open. De reden noemt het verslag met het gevonden begrip, het verslag zonder
  leesbare bijlagen, of de leasekosten die niet sluiten.

De aflossing en de vervangingsbehoefte gebruiken dezelfde uitkomst. De nul ontstaat na de keuze van de
kasopgave. De toets op bronposten bij voortgezette activiteiten raakt haar daarom niet.

De [SEC-lezer](../../../../backend/aimm/normalisatie/lezers/sec.py) geeft per indiening elk gebruikt US GAAP-begrip:
van feiten (ook zonder bedrag), assen en leden, presentatie en rekenrelaties. De begrippen staan in de
[koppeltabel](../../../../backend/aimm/normalisatie/tabellen/us-gaap.json). Ik koos ze uit de presentatiebestanden
van de FASB-taxonomieën 2019 en 2026, aangevuld met de lease- en schuldonderdelen van 2022 en 2024. Begrippen van
de verhuurder staan er niet in. `DebtCurrent` wel, want de definitie omvat capital leases. `ContractualObligation`
niet: dat noemt leases alleen als voorbeeld naast inkoopverplichtingen.

De versie van de normalisatie is verhoogd, zodat opgeslagen reeksen opnieuw worden berekend. Analyse, opslag en
rapportage zijn niet gewijzigd. De theorie en het ontwerp beschrijven de nieuwe regel.

### Proef

Op de broncache van 24 december 2026, startversie `9960497` tegenover de werkmap.

- **Netflix.** 2019–2025 zijn nul, de jaren tot en met 2018 blijven open. Alle bedragen en conclusies uit de
  acceptatietabel kloppen, ook 2023 (“meer”) en 84,2% over 2022–2025. De herkomst toont per jaar de drie
  bedragen en het verslag uit de bronproef.
- **Scherm.** Netflix in de eigen testomgeving, vijf jaar. Het voorbehoud “vóór aflossing van financiële leases” staat
  niet meer in Verdienkracht en Prijs. “Afgeleid uit toelichting” staat bij de kas, het kasrendement
  (3,6% en 2,3%) en de uitkering.
- **Andere ondernemingen.** Van de twaalf Amerikaanse ondernemingen uit de bronproef krijgt alleen Netflix een
  nul. Elke bekende aflossing blijft per boekjaar gelijk. Bij de andere elf wijzigt geen bedrag en geen
  conclusie, alleen de tekst van de reden. Bij Micron verwijst daarnaast de herkomst van enkele
  financieringsposten bij het open dividend nu naar de koppeltabel.
- **Vaste lijst.** `scripts/vergelijk.sh` geeft 134 verschillen bij Apple, Alphabet, Nike en Genuine Parts. Alle
  134 zijn de reden bij een open aflossing. De Europese ondernemingen zijn gelijk.
- **Vervangingsbehoefte.** Geen onderneming in de cache wijzigt: bij Netflix is die behoefte om een andere reden
  open. Een nagebouwde invoer laat zien dat de bovengrens vervalt zodra de vaststelling geldt.
- **Regressieproef.** [test_leasetoelichting](../../../../backend/tests/test_leasetoelichting.py) gebruikt de leasekosten
  van Alphabet over 2021. Die geven nul. De aflossing blijft open bij een gemelde aflossing of één begrip in een
  ander verslag, een lid voor capital leases, een ontbrekende bijlage, een eigen deel of een onvolledige optelling.
- **Projectcontroles.** De tests en de architectuurcontrole slagen. De opslagcontrole verwerkt 35 van 35
  leveringen. Haar eerste poging liep vast door geheugengebrek naast twee andere controles; alleen gedraaid slaagde zij.

### Nagelopen routes

| Route | Uitkomst |
|---|---|
| Aflossing gemeld in een ander verslag (Philip Morris 2019 en 2020) | gemeld bedrag blijft |
| Aflossing gemeld maar niet bevestigd (Micron 2024 en 2025) of niet uitgesplitst (Disney 2020–2022) | open, zelfde reden |
| Verplichting zonder aflossing (Apple, Alphabet 2019–2021, Micron 2026) | open |
| Leasekosten sluiten niet (Nike vanaf 2021, UnitedHealth 2018 en 2019) | open |
| Geen of onleesbare bijlagen (NextEra, de oudste verslagen) | open |
| IFRS | ongewijzigd |

### Grenzen

- Genuine Parts en UnitedHealth (vanaf 2020) blijven open om een extra reden. Genuine Parts gebruikt een begrip voor
  overgenomen capital leases, UnitedHealth `DebtCurrent`. De bronproef noemde bij beide alleen operationele begrippen.
- Een financiële lease die een verslag alleen in tekst of met een eigen begrip noemt, blijft onzichtbaar als de
  leasekosten toch sluiten. Daarom zegt de uitleg dat een niet-materieel bedrag niet is uitgesloten.
- Leveren meer verslagen van dezelfde datum samen de kasopgave, dan blijft de aflossing open.
- Het lezen van alle bijlagen kost per Amerikaanse onderneming enkele seconden extra bij een herberekening.
- **Zoeken** gaf op 24 december 2026 voor Netflix geen ISIN. Voor de schermproef zette ik daarom de levering
  uit het register klaar in de testomgeving. Netflix staat daar nog.

### Samenvoeging met `main`

`main` (`35f5a8b`) bracht de bronprecisie van de afschrijvingen mee. Beide kanten breidden dezelfde aanroep van de
afschrijvingen uit: `main` met de herhaalde feiten per ESEF-publicatie, deze reparatie met de boekjaren zonder
financiële leases. De aanroep geeft nu beide mee. De eerste werkt alleen onder IFRS, de tweede alleen onder US GAAP.
`PUBLICATIEKEUZE` is 113, hoger dan aan beide kanten (109 en 112), zodat elke opgeslagen reeks opnieuw wordt berekend.

Opnieuw vastgesteld op de samengevoegde code en de broncache van 24 december 2026:

- **Vaste lijst.** Tegenover de tak vóór de samenvoeging wijzigt geen uitkomst. Tegenover `main` blijven dezelfde
  134 verschillen over.
- **Register.** De 16 gekozen leveringen, tegenover `main`: de Europese ondernemingen zijn gelijk, elke bekende
  aflossing blijft gelijk en alleen Netflix krijgt een nul, over 2019–2025. De Amerikaanse uitkomsten zijn gelijk aan
  die van de tak.
- **Projectcontroles.** De tests, de typecontrole en de architectuurcontrole slagen. De opslagcontrole verwerkt
  35 van 35 leveringen.

De schermproef is na de samenvoeging niet herhaald.

### Herstel van R1-F1 en R1-F2

**Gevolg voor de belegger.** AIMM kon zeggen dat de kas van Netflix na alle leases vaststond, terwijl een verslag een
financiële lease meldde of het bewijs ontbrak. Het voorbehoud verdween dan zonder grond.

**Oorzaak.** Beide fouten namen afwezigheid te snel aan. Alleen verslagen met jaarstromen telden mee, omdat ik de
lijst voor de keuze van de kasopgave hergebruikte. En de presentatie en de rekenbijlage werden samen getoetst, zodat
de ene een onbruikbare andere verborg.

**Herstel.**

- [leasetoelichting](../../../../backend/aimm/normalisatie/ondernemingen/leasetoelichting.py) bepaalt zelf uit
  Companyfacts welke verslagen het boekjaar melden: elk verslag met een cijfer dat binnen dat jaar eindigt, ook met
  alleen een balansstand en in elke vorm. De begrippen uit Companyfacts tellen mee naast die uit de bijlagen.
- Van elk verslag waarvan AIMM de bijlagen ophaalt, moeten die leesbaar zijn. De bestaande lijst van op te halen
  dossiers bepaalt welke dat zijn. Van kwartaalberichten haalt AIMM geen bijlagen op; daar telt een gevonden begrip
  als bewijs, en een ontbrekende bijlage niet als gat.
- De [SEC-lezer](../../../../backend/aimm/normalisatie/lezers/sec.py) toetst elke bijlage apart. De presentatie moet
  presentatierelaties met US GAAP-begrippen bevatten, de rekenbijlage rekenrelaties.
- `PUBLICATIEKEUZE` is 114, zodat opgeslagen reeksen opnieuw worden berekend.

**Proef.** De levering van Netflix uit de broncache, per geval op één punt gewijzigd en volledig genormaliseerd.
“Vóór” is `6938571`.

| Invoer | Vóór | Na |
|---|---|---|
| 10-K/A met alleen een financiële leaseverplichting van 2.086 miljoen USD op 31 december 2019, met of zonder bijlagen | 2019 nul | 2019 open |
| Dezelfde stand in een 10-Q of in een 8-K met alleen een balans | 2019 nul | 2019 open |
| 10-Q met een aflossing over het eerste halfjaar van 2019 | 2019 nul | 2019 open |
| 10-K/A met alleen een operationele leaseverplichting en leesbare bijlagen | 2019 nul | 2019 nul |
| Foutpagina als rekenbijlage of als presentatie van `0001065280-25-000044` | 2023 en 2024 nul | 2021–2024 open |
| De presentatie op de plaats van de rekenbijlage | 2023 en 2024 nul | 2021–2024 open |
| Foutpagina als instantie, of geen rekenbijlage | 2022–2024 open | 2021–2024 open |

Ook 2021 blijft bij een onbruikbare bijlage open, want dat verslag meldt de eindbalans van 2021. In elk geval noemt de
reden het verslag, en houden de andere jaren vanaf 2019 hun nul.

- **Andere publicaties.** De dertien leveringen van de twaalf Amerikaanse ondernemingen in de broncache zijn
  vergeleken met `6938571`. Alleen de redentekst bij een open aflossing wijzigt, omdat nu soms een ander verslag het
  bewijs levert. Alle bedragen en conclusies zijn gelijk. Netflix houdt zijn nul over 2019–2025.
- **Regressieproef.** Twee gevallen toegevoegd: een verslag met alleen een balansstand en een foutpagina als
  rekenbijlage. De proef met nul bevat nu ook een kwartaalbericht zonder bijlagen.
- **Projectcontroles.** De tests en de architectuurcontrole slagen. De opslagcontrole verwerkt 35 van 35 leveringen.

**Wat open blijft.**

- Van een kwartaalbericht of een andere indiening zonder opgehaalde bijlagen ziet AIMM alleen Companyfacts. Een
  financiële lease die daar alleen als uitsplitsing staat, blijft onzichtbaar. De bijlagen ophalen zou een nieuwe
  bronopvraag zijn.
- Een indiening zonder US GAAP-feiten in Companyfacts, of met strijdige grondslagen (geen in de broncache), telt
  nergens in AIMM mee en dus ook hier niet.
- `scripts/vergelijk.sh` en de schermproef zijn niet herhaald. De wijziging werkt alleen op SEC-leveringen van
  reguliere ondernemingen; die zijn hierboven vergeleken.

### Herstel van R2-F2

**Gevolg voor de belegger.** AIMM kon een kwartaalbericht met een financiële lease al in huis hebben en toch zeggen dat
de kas van Netflix over 2024 en 2025 na alle leases vaststond.

**Oorzaak.** Net als bij R1-F1 bepaalde een lijst met een ander doel welk bewijs meetelde. Eerst was dat de lijst voor
de kasopgave, daarna de lijst van op te halen jaardossiers. Een kwartaalinstantie die voor de tussentijdse winst was
opgeslagen, stond op geen van beide. AIMM haalt zo'n instantie juist op als Companyfacts achterloopt. Het bericht kan
daar dus ook geheel ontbreken.

**Herstel.** De levering zelf bepaalt nu wat meetelt:

- [leasetoelichting](../../../../backend/aimm/normalisatie/ondernemingen/leasetoelichting.py) neemt elk verslag uit
  Companyfacts en elke opgeslagen instantie mee, waarvoor die ook is opgehaald. De lijst van jaardossiers bepaalt alleen
  nog waar een ontbrekende bijlage een gat is. Een kwartaalinstantie zonder presentatie en rekenbijlage is dat niet.
- De [SEC-lezer](../../../../backend/aimm/normalisatie/lezers/sec.py) geeft naast de begrippen de einddatums van de feiten
  zonder uitsplitsing. Zo is ook zonder Companyfacts bekend welke boekjaren het bericht meldt. Uitgesplitste feiten
  tellen voor de periode niet: het 10-K van Netflix over 2018 bevat een verwachting voor maart 2019, en dat is geen
  melding over 2019. Voor de begrippen tellen assen en leden wel.
- `PUBLICATIEKEUZE` is 115.

**Proef.** De levering van Netflix uit de broncache, per geval gewijzigd en volledig genormaliseerd. “Vóór” is
`d3c6c04`. De broncache bevat nu geen enkele kwartaalinstantie en de SEC weigerde de opvraag van dit bericht. Ik bouwde
de instantie van `0001065280-26-000291` daarom op uit de 394 feiten en 11 perioden die Companyfacts ervan geeft.

| Kwartaalinstantie van `0001065280-26-000291` | Vóór | Na |
|---|---|---|
| Met `CapitalLeaseObligationsMember`; Companyfacts volledig, zonder winst per aandeel, of geheel zonder het bericht | 2019–2025 nul | 2024 en 2025 open, 2019–2023 nul |
| Ongewijzigd, of niet opgehaald | 2019–2025 nul | 2019–2025 nul |
| Foutpagina; Companyfacts kent het bericht deels | 2019–2025 nul | 2024 en 2025 open |
| Foutpagina; Companyfacts kent het bericht niet | 2019–2025 nul | alle jaren open |

- **Eerdere gevallen.** De toegevoegde 10-K/A, 10-Q en 8-K met een leaseverplichting over 2019 houden dat jaar open. Een
  onbruikbare of ontbrekende bijlage van `0001065280-25-000044` houdt 2021–2024 open.
- **Andere publicaties.** Bij de dertien leveringen van de twaalf Amerikaanse ondernemingen wijzigt geen bedrag en geen
  conclusie. Alleen bij Walmart noemt de reden in één boekjaar een ander verslag. Netflix houdt zijn nul over 2019–2025.
- **Regressieproef.** Een kwartaalinstantie die in Companyfacts ontbreekt: met een lid voor capital leases blijft de
  aflossing open, zonder dat lid blijft de nul staan.
- **Projectcontroles.** De tests en de architectuurcontrole slagen. De opslagcontrole verwerkt 35 van 35 leveringen.

**Wat open blijft.**

- Is een opgeslagen instantie onleesbaar en kent Companyfacts het bericht niet, dan is onbekend welke jaren het meldt.
  Alle afgeleide nullen blijven dan open tot de bronnen opnieuw zijn opgehaald.
- Van een kwartaalbericht waarvan de instantie niet is opgeslagen, telt alleen Companyfacts. Een lease die daar alleen
  als uitsplitsing staat, blijft onzichtbaar. Haar ophalen zou een nieuwe bronopvraag zijn.
- De schermproef en `scripts/vergelijk.sh` zijn niet herhaald.

### Herstel van R3-F1

**Gevolg voor de belegger.** AIMM kon een kwartaalbericht met een leaseschuld op 31 december 2023 in huis hebben en toch
tonen dat Netflix over 2023 meer kas dan winst had, zonder voorbehoud.

**Oorzaak.** Bij R2-F2 wilde ik één verwachting voor maart 2019 weren en sloot ik daarvoor elk uitgesplitst feit uit.
Dat kenmerk zegt niets over verwachting of melding. Zo viel ook een echte balansstand weg. Bij alle drie de bevindingen
bepaalde een te ruim kenmerk welk bewijs afviel, en leek wat afviel daarna afwezig.

**Herstel.** Deze regel vervangt het filter op uitsplitsing uit “Herstel van R2-F2”:

- Een verslag meldt een boekjaar als een van zijn feiten daarin eindigt, uitgesplitst of niet. Alleen een datum na de
  indiening valt af, want daarover kan een verslag nog niets melden. Is de indieningsdatum onbekend, dan valt niets af.
- Ook de datum van een eigen post telt, omdat een standaardlid zoals `CapitalLeaseObligationsMember` daarbij kan staan.
  Het begrip zelf blijft een standaardbegrip. Alleen de datums van het voorblad tellen niet.
- `PUBLICATIEKEUZE` is 116.

**Proef.** De levering van Netflix uit de broncache, volledig genormaliseerd. De kwartaalinstantie van
`0001065280-26-000291` is opgebouwd uit de feiten die Companyfacts ervan geeft, zoals bij R2-F2. “Vóór” is `721235c`.

| Toegevoegd | Open vóór | Open na |
|---|---|---|
| Schuld van 2.086 miljoen USD met `CapitalLeaseObligationsMember` op 31 december 2023, in een standaardpost of een eigen post, met of zonder het bericht in Companyfacts | 2024, 2025 | 2023, 2024, 2025 |
| Dezelfde schuld op 30 september 2026 | 2024, 2025 | 2024, 2025 |
| Kwartaalinstantie zonder die schuld | geen | geen |
| Foutpagina als kwartaalinstantie | 2024, 2025 | 2024, 2025 |
| 10-K/A, 10-Q of 8-K met alleen een leaseverplichting eind 2019 | 2019 | 2019 |
| Rekenbijlage van `0001065280-25-000044` is een foutpagina of ontbreekt | 2021–2024 | 2021–2024 |

De tabel noemt de jaren vanaf 2019. 2024 en 2025 zijn ook open omdat het bericht hun eindbalans meldt en ergens een
begrip voor financiële leases gebruikt.

- **De verwachting zelf.** In de achttien opgeslagen jaarverslagen van Netflix liggen alleen twee datums na de indiening:
  31 maart 2013 en 31 maart 2019. Netflix houdt zijn nul over 2019–2025.
- **Andere publicaties.** Bij de dertien leveringen van de twaalf Amerikaanse ondernemingen wijzigt geen bedrag en geen
  conclusie. Bij tien ondernemingen noemt de reden bij een open aflossing in enkele jaren een ander verslag.
- **Regressieproef.** Een uitgesplitste schuld op de balansdatum houdt de nul tegen. Dezelfde schuld na het boekjaar, of
  als verwachting voor na de indiening, doet dat niet.
- **Projectcontroles.** De tests en de architectuurcontrole slagen. De opslagcontrole verwerkt 35 van 35 leveringen.

**Wat open blijft.** De eerste twee grenzen bij R2-F2 gelden nog. Een uitgesplitst feit over een gebeurtenis tussen het
einde van het boekjaar en de indiening telt als melding over het nieuwe jaar. Dat kan een nul te streng tegenhouden,
nooit onterecht toelaten. In de broncache verliest daardoor geen
onderneming een nul. De schermproef en `scripts/vergelijk.sh` zijn niet herhaald.

### Herstel van R4-F1

**Gevolg voor de belegger.** Had AIMM een leaseschuld eind 2021 gelezen en ontbrak daarna alleen de rekenbijlage van
dat verslag, dan verdween het kasvoorbehoud over 2021. Minder bewijs gaf dus meer zekerheid.

**Oorzaak.** De lezer gaf per verslag alles of niets. Eén slechte bijlage wiste ook de begrippen en datums die de andere
wel bewezen. Voor een jaar dat alleen uit de instantie bleek, telde het verslag daarna niet meer mee. De eerdere drie
bevindingen hebben dezelfde kern: wat AIMM niet meenam, gold als afwezig.

**Herstel.** De regel is nu dat een gat nooit bewijs wist:

- De [SEC-lezer](../../../../backend/aimm/normalisatie/lezers/sec.py) leest elke bijlage apart en geeft drie dingen: alle
  gevonden begrippen, de einddatums en of er een gat is.
- Ontbreekt een presentatie of rekenbijlage, dan blijven de datums uit de instantie bepalen welke jaren open blijven.
- Is een op te halen instantie weg, of een opgeslagen instantie onleesbaar, dan is onbekend welke jaren het verslag
  meldt. Elk boekjaar dat vóór de indiening begon, blijft dan open. Eerder telden alleen de jaren uit Companyfacts.
- `PUBLICATIEKEUZE` is 117.

**Proef.** De levering van Netflix uit de broncache, volledig genormaliseerd. Aan de echte instantie van
`0001065280-26-000034` is een schuld van 2.086 miljoen USD met `CapitalLeaseObligationsMember` op 31 december 2021
toegevoegd. “Vóór” is `18e2810`. De tabel noemt de jaren vanaf 2019.

| Daarna gewijzigd | Open vóór | Open na |
|---|---|---|
| Niets | 2021–2025 | 2021–2025 |
| Rekenbijlage of presentatie ontbreekt of is een foutpagina | 2022–2025 | 2021–2025 |
| Instantie ontbreekt of is een foutpagina, of alle bijlagen ontbreken | 2022–2025 | 2019–2025 |

- **Dezelfde vorm in andere verslagen.** In de zes jaarverslagen van Netflix uit 2020–2025 is steeds een
  uitgesplitste schuld van drie jaar eerder toegevoegd en daarna één bijlage verwijderd. In geen van de achttien
  varianten werd een open jaar weer nul.
- **Eerdere gevallen.** Een 10-Q of 8-K met alleen een leaseverplichting eind 2019 houdt 2019 open. Een 10-K/A zonder
  bijlagen houdt nu 2019 en 2020 open, want haar perioden zijn niet volledig bekend. Een kwartaalinstantie met een
  uitgesplitste schuld eind 2023 houdt 2023 open. Is die instantie een foutpagina, dan blijven alle jaren open.
- **Echte bronnen.** Netflix houdt zijn nul over 2019–2025. Bij de dertien leveringen van de twaalf Amerikaanse
  ondernemingen wijzigt geen bedrag en geen conclusie, alleen de reden bij een open aflossing van Apple, Ford, Genuine
  Parts, NextEra en UnitedHealth.
- **Regressieproef.** Een later jaarverslag met een uitgesplitste schuld houdt de nul tegen, ook zonder zijn
  rekenbijlage of zijn instantie. Zonder die schuld blijft de nul staan, ook als de rekenbijlage ontbreekt: dat verslag
  meldt het boekjaar niet. Op `18e2810` falen de twee gevallen met een gat.
- **Projectcontroles.** De tests en de architectuurcontrole slagen. De opslagcontrole verwerkt 35 van 35 leveringen.

**Wat open blijft.** Eén onbruikbare instantie van een recent verslag houdt alle eerdere nullen open tot de bronnen
opnieuw zijn opgehaald. Dat is streng, maar een smallere grens zou een aanname zijn over een verslag dat AIMM niet kan
lezen. Een kwartaalinstantie die ontbreekt, is geen gat: AIMM haalt die van de meeste kwartalen nooit op, en dan telt
alleen Companyfacts. De schermproef en `scripts/vergelijk.sh` zijn niet herhaald.

### Samenvoeging met `main` (`ad3ce6b`)

**Conflict.** `main` splitste de afschrijvingen in een strategie voor IFRS en een voor US GAAP. Deze reparatie had in het
oude bestand alleen het deel voor US GAAP uitgebreid. Git legde die wijziging bij de IFRS-strategie.

**Oplossing.**

- De [IFRS-strategie](../../../../backend/aimm/normalisatie/ondernemingen/afschrijvingen/strategieen/ifrs.py) is gelijk aan
  die van `main`.
- De vaststelling per boekjaar gaat via `vergelijkbaar` en de gedeelde `Opgave` naar de
  [US GAAP-strategie](../../../../backend/aimm/normalisatie/ondernemingen/afschrijvingen/strategieen/us_gaap.py). Alleen
  die gebruikt haar, met dezelfde regel en uitleg als vóór de samenvoeging.
- `PUBLICATIEKEUZE` blijft 117, hoger dan de 112 van `main`. De samenvoeging wijzigt geen uitkomst.

**Bewijs, vergeleken met de tak vóór de samenvoeging (`72b9871`).**

- **Vaste lijst.** `scripts/vergelijk.sh`: alles gelijk, 140 van 140 onderdelen bij 20 ondernemingen.
- **Register.** Alle 17 leveringen geven dezelfde normalisatie en analyse. Netflix houdt zijn nul over 2019–2025; geen
  andere onderneming krijgt er een.
- **Vervangingsbehoefte.** Geen echte levering raakt de verplaatste regel. Daarom is de vaststelling bij alle
  Amerikaanse ondernemingen uit de lijst en het register kunstmatig aangezet. Beide versies geven dan dezelfde uitkomst:
  de bovengrens vervalt in 48 boekjaren bij zes ondernemingen, de bedragen blijven gelijk.
- **Projectcontroles.** 297 tests, de typecontrole en de architectuurcontrole slagen. De opslagcontrole verwerkt 35 van
  35 leveringen.

**Grenzen.** De schermproef is niet herhaald. De link naar `afschrijvingen.py` onder “Oorzaak” bovenaan dit rapport werkt
niet meer, omdat `main` dat bestand opsplitste. Die sectie valt buiten deze stap en is niet gewijzigd.

<!-- promptmanager-loop-run-trace run=760 -->
### Runspoor AIMM #165

Dit runspoor vat het opgeslagen bewijs van AIMM #165 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #165
- Keten: `Bugfix`
- Branch: `delivery/run-760-leasebewijs-us-gaap` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `6c51c0c11002`, spec `851dcdb1b89f`

#### Release

- Automatisch geaccepteerd op 2026-12-24 05:52:56 na een positieve acceptatieproef (item #13104).
- Releasecommit: `16269d6aa4f8`
- Mergecommit: `7374f512d002`
- Gedeployde commit: `7374f512d002`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `6c51c0c11002`, spec `851dcdb1b89f`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `6c51c0c11002`, spec `851dcdb1b89f`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `6c51c0c11002`, spec `851dcdb1b89f`
- Eerdere controlerondes: 4

#### Hoofdbranch

- Conflict met hoofdbranch `35f5a8b8905b` vóór de review in `backend/aimm/normalisatie/__init__.py`, `backend/aimm/normalisatie/ondernemingen/__init__.py`, `backend/aimm/normalisatie/ondernemingen/afschrijvingen.py`
- Hoofdbranch `7772d788d8dc` samengevoegd vóór de review: merge `d3c6c047e428`
- Controles op het samengevoegde resultaat (item #13068): uitkomst green
- Conflict met hoofdbranch `ad3ce6b50d42` vóór de review in `backend/aimm/normalisatie/ondernemingen/afschrijvingen/strategieen/ifrs.py`

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `f21372e51fe4`, spec `851dcdb1b89f`, bevindingen: 3
  - hoog: De controle beperkt zich tot publicaties met jaarstromen, waardoor een toegevoegde 10-K/A met uitsluitend een financiële leaseverplichting van 2.086 miljoen USD op de eindbalans van Netflix over 2019 de afgeleide nul ongemoeid laat en de belegger ten onrechte zekerheid krijgt over de kas.
  - hoog: De SEC-lezer beoordeelt de verwijzingen van beide bijlagen gezamenlijk, waardoor een als XML leesbare foutpagina in plaats van de rekenbijlage van 0001065280-25-000044 toch een afgeleide nul voor Netflix over 2023 en 2024 toelaat en het kasvoorbehoud verdwijnt ondanks ontbrekend bewijs.
  - middel: Bij de Netflix-proef ontleedt gebruikte\_begrippen voor 17 al gelezen indieningen opnieuw de instantie en beide linkbases, wat circa 1,4 seconde extra kost en vermijdbaar is door de begrippen en leesbaarheid tijdens de bestaande verwerking vast te leggen.
  - Tegelijk met de controles (item #13049): controles green in 117 s, review in 125 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `4b1c0f258166`, spec `851dcdb1b89f`, bevindingen: 2
  - hoog: De bijlagecontrole aanvaardt verwijzingen zonder leesbare rekenrelaties, waardoor bij ongeldige gewichten in alle 156 relaties van Netflix-verslag 0001065280-25-000044 de aflossing over 2021, 2023 en 2024 alsnog nul blijft en het kasvoorbehoud ten onrechte verdwijnt.
  - hoog: De selectie op op te halen jaardossiers negeert reeds opgeslagen kwartaalinstanties die AIMM voor tussentijdse winst kan ophalen, waardoor een toegevoegd CapitalLeaseObligationsMember in Netflix-bericht 0001065280-26-000291 de afgeleide nul over 2024 en 2025 ongemoeid laat ondanks beschikbaar tegen…
  - Tegelijk met de controles (item #13068): controles green in 118 s, review in 114 s
- Reviewronde 3: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `71996a587202`, spec `851dcdb1b89f`, bevindingen: 2
  - hoog: De lezer verwerpt ook historische balansdatums van uitgesplitste feiten, waardoor mijn opgeslagen kwartaalinstantie met een schuld van 2.086 miljoen USD onder CapitalLeaseObligationsMember op 31 december 2023 alleen 2025 openhoudt en Netflix over 2023 ten onrechte meer kas dan winst blijft tonen.
  - hoog: Bij een opgeslagen kwartaalinstantie die Companyfacts nog mist, laat een onvolledige SEC-indieningenlijst de volledige Netflix-normalisatie met KeyError op 'filings' afbreken, terwijl die lijst hier alleen de publicatiedatum voor de uitleg levert en de bestaande verwerking zulke fouten opvangt.
  - Tegelijk met de controles (item #13075): controles green in 78 s, review in 104 s
- Reviewronde 4: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `10d446628404`, spec `851dcdb1b89f`, bevindingen: 1
  - hoog: Een ontbrekende rekenbijlage wist ook de leesbare historische balansdatums en leasebegrippen van dezelfde indiening, waardoor mijn Netflix-proef met een uitgesplitste leaseschuld van 2.086 miljoen USD eind 2021 in verslag 0001065280-26-000034 bij verwijdering van alleen de rekenbijlage van open naa…
  - Tegelijk met de controles (item #13082): controles green in 64 s, review in 113 s
- Reviewronde 5: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `6c51c0c11002`, spec `851dcdb1b89f`, bevindingen: 1
  - hoog: De nieuwe lezer negeert een ontbrekende xlink:href zodra andere verwijzingen leesbaar zijn, waardoor in mijn proef met Netflix-verslag 0001065280-26-000034 het verwijderen van alleen de verwijzing naar FinanceLeaseLiability de aflossing over 2022–2025 van open naar nul laat omslaan en de belegger o…
  - Tegelijk met de controles (item #13097): controles green in 44 s, review in 66 s

#### Acceptatieproeven

- Versie `16269d6aa4f8`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
