# AIMM werkt zonder EODHD Fundamentals

**Status:** concept · [roadmap](../../../docs/roadmap.md) · [bronproef](bronproef.md) ·
weergave volgens [design.md](../../../docs/ontwerp/design.md)

## Resultaat

**Ik kan elk aandeel toevoegen, verversen en beoordelen zonder het Fundamentals-bestand van EODHD, en ik zie van wie
het aantal aandelen komt en hoe oud het is.**

Nu haalt AIMM dat bestand bij elk nieuw aandeel en elke verversing als eerste op. Zonder dat bestand is er geen
rekenmodel, geen jaarcijfer en meestal geen beurswaarde. Straks komen de gegevens uit openbare bronnen en uit Zoeken
en ID Mapping van EODHD, die in elk pakket zitten. Koersen, dividenden en splitsingen blijven van EODHD.

Bij de 15 gevolgde aandelen blijven rekenmodel, boekjaren, jaarcijfers en koers / winst gelijk. Met de koersen van
30 en 31 december 2026 verandert alleen dit:

| | Beurswaarde nu | Straks | Kasrendement nu | Straks |
|---|---:|---:|---:|---:|
| Ahold Delhaize | 31,79 mld EUR | 31,45 mld EUR | 7,5% | 7,6% |
| Sligro | 414 mln EUR | 398 mln EUR | 2,2% | 2,3% |
| Shell Amsterdam | 263,5 mld EUR | 269,6 mld EUR | 5,9% | 5,8% |
| ASR | open | 16,75 mld EUR | niet van toepassing | niet van toepassing |

De beurswaarde van Samsung blijft open, net als nu. De andere tien houden exact dezelfde beurswaarde.

**Wat vervalt.** Een Europees aandeel waarvan XBRL het aantal niet meldt en dat niet in het AFM-register staat, krijgt
geen beurswaarde meer. In de proef zijn dat Air Liquide en LVMH; geen van beide staat op de lijst van gevolgde aandelen.
De jaarcijfers en koers / winst blijven daar staan.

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
ingevulde bedrijfsgroep telt.

| Bedrijfsgroep | Rekenmodel |
|---|---|
| Banking | bank |
| Insurance | verzekeraar |
| Investing, Lending & Payments · Real Estate Development & Services · REITs · industrie Conglomerates | geen, zoals nu |
| De andere groepen uit de [bronproef](bronproef.md#sector-en-rekenmodel) | onderneming |
| Een onbekende groep | geen, met de reden |

Wijzen de regels van één onderneming naar verschillende rekenmodellen, dan blijft de keuze open met die reden.
Sector en industrie zijn die van de meest genoemde indeling. Staan er twee gelijk, dan blijven ze open.

**Aantal aandelen.** XBRL gaat voor. Meldt het jaarverslag geen aantal, dan telt de nieuwste AFM-melding tot en met de
koersdatum waarin dit ISIN staat.

- Heeft die melding precies één soort met een positief aantal, dan is dat het aantal. Zij bewijst dan ook dat er één
  soort aandelen is, tenzij het jaarverslag in XBRL meer soorten meldt.
- Noemt zij meer soorten met een positief aantal, dan blijft de beurswaarde open met die reden.
- Geeft elk aandeel één stem, gebruik dan het aantal stemmen. Bij Airbus en KPN zijn eigen aandelen daar al af. Anders
  telt het geplaatste aantal.
- Is de melding ouder dan het laatste verslageinde, dan telt zij alleen als zij hooguit 5% afwijkt van het gewogen
  gemiddelde aantal over dat boekjaar, of van het aantal uit winst en winst per aandeel als het gemiddelde ontbreekt.
  De 5% is de bestaande marge.

**Controle van een aantal uit XBRL.** Het kwartaalcijfer van EODHD wordt het gewogen verwaterde aantal over de nieuwste
periode in een 10-Q of 10-K. Het jaarcijfer wordt dat over het boekjaar, bij ESEF het gewogen verwaterde aantal in het
jaarverslag. De toetsen en hun marge blijven zoals ze zijn.

**Verslaggevingsvaluta.** Een jaarrekening heeft één verslaggevingsvaluta. Bewijst een jaarverslag voor een van zijn
boekjaren welke valuta dat is, dan geldt zij ook voor de andere boekjaren in datzelfde verslag die geen eigen bewijs
hebben. Noemt het verslag zelf een presentatievaluta voor een boekjaar, dan gaat dat voor. Wijzen zijn boekjaren naar
verschillende valuta's, dan blijft een boekjaar zonder eigen bewijs open. Dit vervangt in
[de eerdere spec](../.archive/verslaggevingsvaluta/spec.md) de eis dat elk boekjaar zijn eigen bewijs levert.

**Een bron die niet antwoordt.** Levert de AFM of FinanceDatabase niet, dan gelden de regels die een eerdere levering van
deze onderneming al had, met hun eigen ophaaldatum. Zijn die er niet, dan blijft alleen open wat ervan afhangt, met de
reden. Zonder bedrijfsgroep is dat het rekenmodel; dan stopt het toevoegen, zoals nu.

## Wat ik zie

- **Herkomst** van een AFM-aantal noemt het AFM-register, de datum van de melding en het aantal. Daarbij staat dat het om
  uitgegeven aandelen gaat en dat ingekochte eigen aandelen kunnen meetellen, zodat de beurswaarde te hoog kan zijn. Is
  het aantal stemmen lager dan het geplaatste aantal, dan staan beide er.
- De datum van de melding staat ook bij de beurswaarde zelf, op de plek waar nu de datum van het aantal staat.
- Bij een aantal uit XBRL noemt **Herkomst** als controle het verslag, de periode en het gewogen aantal.
- **Mijn aandelen** noemt FinanceDatabase als bron van de indeling. De sectornamen blijven die van GICS. Veel industrienamen
  wijzigen licht en Samsung gaat van Consumer Discretionary naar Information Technology; zie de
  [bronproef](bronproef.md#sector-en-rekenmodel).
- Geen tekst noemt EODHD nog als bron van een sector, aantal of controlecijfer.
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

**Leveringen van vóór deze stap.** Die hebben nog geen nieuwe bestanden. Tot de eerstvolgende verversing mag Normalisatie
daaruit alleen naam, valuta, ISIN, CIK en GICS-indeling lezen, zodat jaarcijfers en koers / winst blijven staan. Een
aantal dat alleen uit Fundamentals kwam, staat dan open met de reden dat verversen het AFM-aantal ophaalt. Na de livegang
wordt elk gevolgd aandeel één keer ververst.

## Als eisen botsen

- **Gelijk blijven tegenover een nieuwe bron.** Een andere uitkomst is alleen juist als zij volgt uit een regel hierboven.
  De tabellen en de bronproef noemen de verwachte verschillen.
- **Een recenter AFM-aantal tegenover XBRL.** XBRL gaat voor, ook als de AFM-melding nieuwer is.
- **Open laten tegenover beschikbaar houden.** Zonder bewijs blijft een bedrag open, ook als het nu uit Fundamentals komt.

## Acceptatietest eigenaar

Ahold en Genuine Parts worden in de testomgeving live opgehaald. Samsung komt uit de gedeelde broncache.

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

## Buiten deze stap

- Een bron voor aantallen buiten Nederland, de VS en XBRL, zoals voor Air Liquide, LVMH en Samsung. Wordt zo'n aandeel
  belangrijk, dan is dat een eigen stap.
- Jaarcijfers uit een 20-F.
- De overstap naar het kleinere EODHD-pakket. Die doet Erwin zelf, na de livegang en de verversing.
