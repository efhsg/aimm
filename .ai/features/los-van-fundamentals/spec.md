# AIMM werkt zonder EODHD Fundamentals

**Status:** accepted · [roadmap](../../../docs/roadmap.md) · [bronproef](bronproef.md) ·
weergave volgens [design.md](../../../docs/ontwerp/design.md)

## Resultaat

**Ik kan een aandeel met een passend rekenmodel toevoegen, verversen en beoordelen zonder Fundamentals van EODHD
op te vragen. Ik zie van wie het aantal aandelen komt en hoe oud het is.**

Nu haalt AIMM dat bestand bij elk nieuw aandeel en elke verversing als eerste op. Zonder dat bestand is er geen
rekenmodel, geen jaarcijfer en meestal geen beurswaarde. Straks komen de gegevens uit openbare bronnen en uit Zoeken
en ID Mapping van EODHD. Die zitten volgens de prijslijst in elk pakket; zeker is dat pas als All-In-One is afgelopen. Koersen, dividenden en splitsingen blijven van EODHD.

Bij de 15 gevolgde aandelen blijven rekenmodel, boekjaren, jaarcijfers en koers / winst gelijk. Met de koersen van
30 en 31 december 2026 verandert bij vier aandelen de beurswaarde. Alle maten die ervan afhangen volgen dezelfde
berekening als nu, waaronder kasrendement, uitkeringsrendement en vereiste groei.

| | Beurswaarde nu | Straks | Kasrendement nu | Straks |
|---|---:|---:|---:|---:|
| Ahold Delhaize | 31,79 mld EUR | 31,45 mld EUR | 7,5% | 7,6% |
| Sligro | 414 mln EUR | 398 mln EUR | 2,2% | 2,3% |
| Shell Amsterdam | 263,5 mld EUR | 269,6 mld EUR | 5,9% | 5,8% |
| ASR | open | 16,75 mld EUR | niet van toepassing | niet van toepassing |

Bij ASR wordt koers / boekwaarde minstens 1,95 (afgerond, 16.750.127.297 EUR gedeeld door hoogstens 8.604 mln EUR
voor gewone aandeelhouders volgens de ESEF-balans van eind 2025). De AFM-melding bewijst de soort alleen voor
de beurswaarde. De toerekening van het eigen vermogen op balansdatum blijft op het jaarverslag berusten.

De beurswaarde van Samsung blijft open, net als nu. De andere tien houden exact dezelfde beurswaarde.

**Zonder passend rekenmodel.** Ik kan het aandeel toevoegen aan Mijn aandelen, ook via CSV, met mijn bezit en de koers.
Bij een nieuwe toevoeging blijven de jaarcijfers uit en zie ik de reden. Bij verversen blijven de bestaande jaarcijfers
staan als AIMM geen rekenmodel kan kiezen. [Rekenmodel](#de-regels) zegt wanneer. De [bronproef](bronproef.md#sector-en-rekenmodel) vond geen groep voor
Avantium en MFE en tegenstrijdige rekenmodellen bij 47 ISIN's, geen daarvan bij de gevolgde aandelen.

Zonder bruikbaar aantal blijft de beurswaarde open met de reden. Jaarcijfers en koers / winst
blijven bij een ontbrekend aantal staan. Dat geldt ook als een vereiste controle van een XBRL-aantal zonder bewezen
aandelensoort het gewogen verwaterde aantal mist. Ontbreekt het aantal in XBRL, dan kan ook een AFM-melding
onbruikbaar zijn door een ontbrekend ISIN, meerdere soorten met een positief aantal of een oudere melding die
de 5%-toets niet doorstaat of niet te toetsen is.

In de [bronproef](bronproef.md) verliest geen van de 15 gevolgde aandelen zijn beurswaarde. Buiten die lijst
staat de beurswaarde van Air Liquide en LVMH straks open. Hoeveel ondernemingen buiten de lijst hun beurswaarde verliezen, is onbekend.

## Waar elk gegeven vandaan komt

| Gegeven | Nu | Straks |
|---|---|---|
| Naam, noteringsvaluta | Fundamentals | Zoeken van EODHD op het ISIN |
| Koppeling van ISIN en notering, CIK | Fundamentals | ID Mapping van EODHD op het ISIN |
| Sector, industrie en keuze van het rekenmodel | GICS in Fundamentals | [FinanceDatabase](https://github.com/JerBouma/FinanceDatabase), openbaar, MIT-licentie |
| Aantal aandelen, als XBRL het niet meldt | Fundamentals | Register geplaatst kapitaal van de AFM |
| Controle van het aantal | Kwartaal- en jaarcijfer uit Fundamentals | Gewogen gemiddeld aantal uit de SEC- en ESEF-verslagen zelf |
| Verslaggevingsvaluta bij parallelle bedragen | Groepsbedragen uit Fundamentals | De jaarverslagen zelf |

AIMM vraagt Fundamentals nooit meer op. Aantallen en bedragen uit een eerder opgehaald Fundamentals-bestand tellen
nergens meer mee.

## De regels

**Herkenning.** ID Mapping, gevraagd op het ISIN, moet precies deze notering noemen. Noemt zij bij de notering een ander
ISIN, of noemt zij de notering niet, dan stopt het ophalen met die reden, zoals nu bij een afwijkend ISIN.

**Rekenmodel.** Zoek de onderneming in FinanceDatabase op ISIN, anders op LEI, anders op CIK. De eerste sleutel met een
ingevulde bedrijfsgroep telt. Alleen als geen van de sleutels een groep oplevert of FinanceDatabase niet antwoordt,
gebruikt Normalisatie bij verversen de laatst bevestigde indeling van dezelfde onderneming. Ik zie dan een waarschuwing
met de oorspronkelijke bron en ophaaldatum. Zonder zo'n indeling blijven nieuwe jaarcijfers uit en zie ik de reden.

| Bedrijfsgroep of industrie | Rekenmodel |
|---|---|
| Banking | bank |
| Insurance | verzekeraar |
| Industrie Payments & Specialty Finance binnen Investing, Lending & Payments | onderneming |
| Overige industrieën binnen Investing, Lending & Payments · Real Estate Development & Services · REITs · industrie Conglomerates | geen |
| De andere groepen uit de [bronproef](bronproef.md#sector-en-rekenmodel) | onderneming |
| Een onbekende groep | geen, met de reden |

De regel voor Payments & Specialty Finance geldt voor de hele industrie (besluit Erwin, 2 januari 2027).
Of het ondernemingsmodel ook past bij kredietverstrekkers in die industrie, zoals Affirm en ORIX, is niet onderzocht.

Wijzen de regels van één onderneming naar verschillende rekenmodellen, dan blijft de keuze open met die reden.
Bij een onbekende groep of tegenstrijdige rekenmodellen blijven nieuwe jaarcijfers uit, ook als er een eerdere indeling is.
Zonder passend rekenmodel neemt AIMM evenmin jaarcijfers over uit een gedeelde levering. Het aandeel kan wel in Mijn aandelen
komen, ook via CSV, met bezit en koers. Ik zie waarom de jaarcijfers ontbreken of niet zijn ververst (besluit Erwin, 2 januari 2027).
Sector en industrie zijn die van de meest genoemde indeling. Staan er twee gelijk, dan blijven ze open.

**Aantal aandelen.** XBRL gaat voor. Meldt het jaarverslag geen aantal, dan beoordeelt AIMM alleen de nieuwste
AFM-melding van de instelling tot en met de koersdatum. Ontbreekt het ISIN van het aandeel in die melding, dan
blijft het aantal open met die reden. Staat het ISIN erin, dan gelden de volgende regels.

- Heeft die melding precies één soort met een positief aantal, dan telt het geplaatste aantal. Voor de beurswaarde bewijst zij dan dat er één
  soort aandelen is, tenzij het jaarverslag in XBRL meer soorten meldt.
- Noemt zij meer soorten met een positief aantal, dan blijft de beurswaarde open met die reden.
- Is de melding ouder dan het laatste verslageinde, dan telt zij alleen als zij hooguit 5% afwijkt van het gewogen
  gemiddelde aantal over dat boekjaar, of van het aantal uit winst en winst per aandeel als het gemiddelde ontbreekt.
  De 5% is de bestaande marge.

**Controle van een aantal uit XBRL.** Het jaarcijfer is het gewogen verwaterde aantal over het boekjaar uit het
jaarverslag. Bij SEC vervangt het gewogen verwaterde aantal over de nieuwste periode in een 10-Q of 10-K het
kwartaalcijfer van EODHD. Bij ESEF vervalt in **Herkomst** de informatieve vergelijking met dat kwartaalcijfer.
De toetsen en hun marge blijven zoals ze zijn.

**Verslaggevingsvaluta.** Een jaarrekening heeft één verslaggevingsvaluta. Bewijst een jaarverslag voor een van zijn
boekjaren welke valuta dat is, dan geldt zij ook voor de andere boekjaren in datzelfde verslag die geen eigen bewijs
hebben. Noemt het verslag zelf een presentatievaluta voor een boekjaar, dan gaat dat voor. Wijzen zijn boekjaren naar
verschillende valuta's, dan blijft een boekjaar zonder eigen bewijs open. Dit vervangt in
[de eerdere spec](../.archive/verslaggevingsvaluta/spec.md) de eis dat elk boekjaar zijn eigen bewijs levert.

**Als de AFM niet antwoordt.** Dan gelden de AFM-regels uit een eerdere levering van deze onderneming met hun eigen
ophaaldatum. Zijn die er niet, dan blijft alleen open wat ervan afhangt, met de reden.

## Wat ik zie

- **Herkomst** van een AFM-aantal noemt het AFM-register, de datum van de melding en het aantal. Daarbij staat dat het om
  uitgegeven aandelen gaat en dat ingekochte eigen aandelen kunnen meetellen, zodat de beurswaarde te hoog kan zijn.
- De datum van de melding staat ook bij de beurswaarde zelf, op de plek waar nu de datum van het aantal staat.
- Bij een aantal uit XBRL noemt **Herkomst** als controle het verslag, de periode en het gewogen aantal.
  Rusten de jaarcontrole en de controle van de nieuwste periode op hetzelfde verslagfeit, dan telt dat in **Herkomst** één keer.
- **Mijn aandelen** noemt per aandeel de bron en ophaaldatum van de gebruikte indeling, ook na een mislukte verversing.
  Bij de oude GICS-indeling is dat EODHD. Met FinanceDatabase blijven de sectornamen die van GICS, wijzigen veel
  industrienamen licht en gaat Samsung van Consumer Discretionary naar Information Technology volgens de
  [bronproef](bronproef.md#sector-en-rekenmodel).
- Geen tekst noemt EODHD nog als bron van een aantal of controlecijfer.
- Cijferpakket, dialoog en vergelijking volgen dezelfde uitkomst.

## Wie beslist

| Beslissing | Eigenaar |
|---|---|
| Bestanden opvragen bij Zoeken, ID Mapping, FinanceDatabase en AFM | Ophalen, gestart door `bronlevering.lever` |
| Welke bron nodig is, herkenning, rekenmodel, aantal, controlecijfers en verslaggevingsvaluta | Normalisatie |
| Bewaren en teruglezen van de gebruikte regels met ophaaldatum | Opslag |
| Of het aantal voor de beurswaarde telt, en waarom niet | Analyse |
| Tonen | Rapportage |

FinanceDatabase is 20 MB en het AFM-register 10 MB. Een levering bewaart daarvan alleen de regels van haar onderneming,
ongewijzigd, met de vindplaats en ophaaldatum van het hele bestand.

**Leveringen van vóór deze stap.** Normalisatie mag hun Fundamentals-bestand ook na verversing blijven gebruiken
voor naam, noteringsvaluta, herkenning van notering en onderneming (ook hoofdticker en code bij ontbrekend ISIN)
en de indeling van die levering. Zo blijft eerder bewijs voor Prijs en de koppeling van CIK aan LEI bruikbaar.
Voor de actuele indeling gaat een nieuwere bevestigde indeling voor. Jaarcijfers en koers / winst blijven staan.
Kwam het aantal alleen uit Fundamentals, dan staat het open met de uitleg dat verversen het AFM-register raadpleegt.
Na de livegang wordt elk gevolgd aandeel één keer ververst.

## Als eisen botsen

- **Gelijk blijven tegenover een nieuwe bron.** Een andere uitkomst is alleen juist als zij volgt uit een regel hierboven.
  De tabellen en de bronproef noemen de verwachte verschillen.
- **Een recenter AFM-aantal tegenover XBRL.** XBRL gaat voor, ook als de AFM-melding nieuwer is.
- **Open laten tegenover beschikbaar houden.** Zonder bewijs blijft een bedrag open, ook als het nu uit Fundamentals komt.

## Acceptatietest eigenaar

Ahold, Genuine Parts en ASR worden in de testomgeving live opgehaald. Samsung en Netflix komen uit de gedeelde broncache.

1. Ververs Ahold Delhaize. Het log noemt geen opvraag van Fundamentals. Met de melding van 29 december 2026 en de koers van
   36,41 EUR is de beurswaarde 31,45 mld EUR. **Herkomst** noemt de AFM, 29 december 2026, 863.869.558 aandelen en dat eigen
   aandelen kunnen meetellen. Bij een nieuwere koers of melding geldt dezelfde berekening.
2. Ververs Genuine Parts. De beurswaarde blijft bij een gelijke koers 16,07 mld USD. **Herkomst** noemt als controle het
   gewogen aantal uit het SEC-verslag.
3. Open Samsung. De omzet van 2020 tot en met 2025 staat in KRW, met 333.605.938 mln KRW in 2025. Wijst een nagebootst
   XBRL-feit USD aan als presentatievaluta voor 2025, dan is de omzet over dat jaar 234.622 mln USD.
4. Reken Ahold na met een nagebootste AFM-melding met twee soorten met een positief aantal, zoals Prosus die heeft. De
   beurswaarde is open met die reden; jaarcijfers en koers / winst blijven staan.
5. Laat bij het verversen van Ahold de AFM niet antwoorden. De uitkomst van proef 1 blijft staan met haar eigen ophaaldatum.
6. Open de oude levering van Netflix zonder ISIN in Fundamentals vóór verversing. Bij dezelfde koers zijn de
   jaarcijfers en koers / winst gelijk aan die van vóór deze stap. **Mijn aandelen** noemt EODHD bij de oude indeling.
7. Laat FinanceDatabase voor Ahold antwoorden zonder bedrijfsgroep op ISIN, LEI of CIK. Na proef 1 lukt verversen
   met een waarschuwing en dezelfde indeling, bron en ophaaldatum als in proef 1. Voeg Ahold met hetzelfde antwoord
   toe zonder eerdere indeling. Ahold komt in Mijn aandelen met koers en eventueel bezit, ook bij CSV-import.
   De jaarcijfers ontbreken en AIMM meldt dat het zonder bedrijfsgroep geen rekenmodel kan kiezen.
8. Ververs ASR. Het rekenmodel blijft verzekeraar. Met de melding van 28 juli 2026 (201.954.754 aandelen) en de koers
   van 31 december 2026 is de beurswaarde 16,75 mld EUR in plaats van open, en koers / boekwaarde minstens 1,95. De
   boekwaarde zelf verandert niet. Bij een nieuwere koers of melding geldt dezelfde berekening.
9. Ververs Adyen met de levering uit de gedeelde broncache. De industrie Payments & Specialty Finance geeft het
   rekenmodel onderneming. Met de AFM-melding van 30 september 2026 van 31.694.884 aandelen en de koers uit de
   herstelproef is de beurswaarde 26,90 mld EUR en blijft koers / winst 25,25. Bij een nieuwere koers of melding
   geldt dezelfde berekening.

## Buiten deze stap

- Een bron voor aantallen buiten Nederland, de VS en XBRL, zoals voor Air Liquide, LVMH en Samsung. Wordt zo'n aandeel
  belangrijk, dan is dat een eigen stap.
- Jaarcijfers uit een 20-F.
- De overstap naar het kleinere EODHD-pakket. Die doet Erwin zelf, na de livegang en de verversing.
