# Wat levert herinvestering op?

Onderzoek van 30 december 2026 op 21 reguliere ondernemingen, met de code op `main` en de leveringen in de gedeelde broncache.
Het vervolg staat in de [spec](../../.ai/features/rendement-zonder-kas/spec.md); er is niets gebouwd. Aanvulling op [Groei en herinvestering](groei-en-herinvestering.md), dat alleen toont hoeveel er wordt geïnvesteerd.

## Antwoord

AIMM kan laten zien of het bedrijfsresultaat meegroeide met het kapitaal in het bedrijf. Een percentage "rendement op
nieuwe investeringen" is niet betrouwbaar. De richting staat bij 7 van de 21 ondernemingen vast.

## Waarom geen percentage

Het percentage deelt het extra resultaat door het extra kapitaal. Eén jaar later beginnen of eerder stoppen verandert het volledig:

| Onderneming, 2021–2025, kapitaal inclusief kas | Laagste | Hoogste |
|---|---|---|
| Netflix | 56% | 143% |
| Alphabet | 34% | 54% |
| Genuine Parts | −25% | 2% |
| Ahold Delhaize | −26% | 6% |

Mauboussin en Callahan tonen bij Cisco 2%, 304% en −778% in drie opeenvolgende jaren. Zij raden af de maat als echt rendement te
gebruiken of met de kapitaalkosten te vergelijken ([2014, p. 12](https://www.shareholderforum.com/returns/Library/20140604_Mauboussin-Callahan.pdf)).

## Waarom niet via investeringen min afschrijvingen

De roadmap noemde de extra investeringen plus werkkapitaal. Daarvoor zijn vergelijkbare afschrijvingen nodig. Bij 7 van de 11
live ondernemingen ontbreken die in alle laatste vijf jaren; alleen Ahold Delhaize heeft ze volledig. Overnames vallen er bovendien buiten. Het kapitaal op de balans
bevat investeringen, werkkapitaal en overnames, en is al genormaliseerd.

## De kas moet eruit

AIMM rekent nu met totale activa min kortlopende verplichtingen, dus met opgepotte kas erin. Voor deze vraag vertekent dat:

| Alphabet, 2021 → 2025 | Kapitaal | Bedrijfsresultaat | Rendement |
|---|---|---|---|
| Met kas | +53% | +64% | 28% → 30% |
| Zonder kas | +124% | +64% | 56% → 41% |

Met kas lijkt het rendement te stijgen, zonder kas daalt het. Bij 5 van de 17 ondernemingen met genoeg jaren verandert de uitkomst door de kas:
Alphabet, Ahold Delhaize, ASML, Disney en Nike. Dezelfde bron raadt aan overtollige kas weg te laten bij een oordeel over het bedrijf zelf (p. 8).

## Uitkomst per onderneming

De richting staat vast als vier vergelijkingen hetzelfde zeggen: eerste tegenover laatste jaar, een jaar later beginnen, een
jaar eerder stoppen, en de eerste twee tegenover de laatste twee jaren. Kapitaal is hier het gemiddelde van begin- en eindstand, zonder kas.

| Uitkomst | Ondernemingen |
|---|---|
| Resultaat groeide minstens evenredig mee | Netflix, Walmart |
| Resultaat bleef achter | Alphabet, Heineken, UnitedHealth, Genuine Parts |
| Geen extra kapitaal | Shell |
| Hangt af van het gekozen jaar | Ahold Delhaize, Apple, ASML, Disney, Ford, Micron, Nike, Philip Morris, TotalEnergies |
| Te weinig vergelijkbare jaren | Airbus, Iberdrola, LVMH, NextEra, Sligro |

Het sterkst is Genuine Parts: 53% meer kapitaal en 17% minder resultaat. UnitedHealth: 54% meer kapitaal, 21% minder resultaat.
Bij Philip Morris ontbreekt 2021. Iberdrola stond hier eerst bij meegroeien. Bij het narekenen voor de spec bleken
2021–2023 onderling beperkt vergelijkbaar en is 2024 open, dus valt die conclusie weg.

## Voorstel

Toon op **Verdienkracht** in de bestaande rendementskaart een extra lijn met het rendement zonder kas, met één zin:
groeide het resultaat mee, bleef het achter, kwam er geen extra kapitaal bij, of hangt het af van het gekozen jaar.
Een losse kaart met kapitaal en resultaat in staven viel af op het canvas: het antwoord was niet uit het beeld te lezen. Geen percentage op nieuw kapitaal.

### Toets aan de criteria

| Criterium | Oordeel | Reden |
|---|---|---|
| Permanent | Voldoet | Alle bedragen staan al in de genormaliseerde jaarcijfers. Een nieuw jaarverslag schuift de periode vanzelf op. |
| Generiek | Deels | Eén berekening voor IFRS en US GAAP. *Kas* omvat bij Alphabet ook kortlopende effecten; langlopende effecten blijven in het kapitaal. Banken en verzekeraars vallen erbuiten. |
| Robuust | Deels | De vier vergelijkingen maken toevallige jaren zichtbaar. Een ontbrekend jaar binnen de periode, een nieuwe leaseregel en een afwaardering waren in de eerste opzet niet gemarkeerd. |
| Voldoende | Deels | 7 van 21 krijgen een vaste richting; 14 niet. Wel is per onderneming te zeggen waarom. |

### Aanpassing waar het tekortschiet

- **Generiek.** Gebruik exact de kas van de kaart over weerbaarheid en noem haar inhoud. Is zij alleen als
  maximum bekend, dan staat de uitkomst vast als zij met en zonder dat bedrag gelijk is. Dat is zo bij Genuine Parts. Is de kas open, dan blijft de uitkomst open.
- **Robuust.** Vergelijk niet over een jaar heen waarvan de balans niet aansluit, zoals bij de nieuwe leaseregels. Noem elk ontbrekend jaar.
  Vaste zin: een afwaardering of wisselkoers kan het kapitaal veranderen zonder investering.
- **Voldoende.** Toon bij een wisselende of open uitkomst de bedragen met de reden, zonder conclusie.

### Benodigde velden

| Veld | Bron | Volledigheid | Betrouwbaarheid |
|---|---|---|---|
| Bedrijfsresultaat | XBRL, gemeld of afgeleid | 19 van 21; LVMH en NextEra open | Afgeleid bij onder meer Shell; bijzondere posten zitten erin |
| Totale activa en kortlopende verplichtingen | XBRL | 17 van 21 met minstens vier vergelijkbare jaren | Hoog; beginbalans moet bevestigd zijn |
| Kas | XBRL | 17 van 17, waarvan Genuine Parts als maximum | Hoog; de inhoud verschilt per verslag |

## Wat het oordeel kan vertekenen

- **Tijd.** Een fabriek of datacentrum kost nu geld en levert later op. Alphabet kan dus nog volgen.
- **Beginjaar.** 2021 was voor veel ondernemingen geen gewoon jaar. Vijf jaar is kort.
- **Prijsschommelingen.** Bij Shell, TotalEnergies en Micron bepaalt de marktprijs het resultaat meer dan de investering.
- **Afwaarderingen en inflatie.** Afwaarderingen verlagen het kapitaal en verfraaien het rendement. Oude activa staan voor oude prijzen in de boeken.
- **Kortlopende schuld.** Die gaat van het kapitaal af. Verschuift lange schuld naar kort, dan daalt het kapitaal zonder dat er iets wordt verkocht. Dit effect is niet nagerekend, omdat de korte schuld vaak alleen als grens bekend is.
- **Oorzaak.** Een beter resultaat kan ook van prijs, kosten of bestaande capaciteit komen.

## Bewust niet vastgelegd

- **Groei tegenover vervanging per investering.** Verslagen melden dat niet vergelijkbaar.
- **Rendement zonder goodwill.** Wat voor overnames is betaald, hoort bij de vraag wat de belegger ervoor terugkrijgt.
- **Belasting en kapitaalkosten.** Dat vraagt aannames en maakt van de richting geen betere conclusie.
- **Tien jaar.** Europese reeksen beginnen rond 2020; Amerikaanse worden door de leaseregels van 2019–2020 onderbroken.
