# Verdienkracht — cijfers eerst

**Status:** accepted · op de [roadmap](../../../../docs/roadmap.md#hoe-houdbaar-is-de-verdienkracht)

## Resultaat

**Zie ik bij het openen van een aandeel meteen hoe het bedrijf ervoor staat?**

Nu niet. Bij Shell staat het eerste cijfer op 685 px, in een venster van 1280 × 900.
Daarboven staan de kop, de ophaalstatus, de periodekeuze en een uitnodiging voor een
gesprek. De vier tegels dekken marge, rendement en kas. Dat de winst van het bedrijf
daalde terwijl de winst per aandeel steeg, staat op 2.047 px. Of het bedrijf een klap
aankan, staat op 7.425 px. Na deze stap geldt het volgende.

1. **De kop is één rij.** Naam en notering staan links, de drie knoppen rechts.
2. **Periode en herkomst delen één rij.** De ophaalkaart verschijnt alleen als er iets
   te melden is.
3. **De kerncijfers staan direct daaronder.** Bij Shell staat het eerste cijfer boven 400 px.
4. **Er zijn zes tegels.** Nieuw zijn *Winst per aandeel* en *Resultaat tegenover rente*.
   Samen dekken de tegels de vier onderwerpen van het
   [kwaliteitskader](../../../../docs/theorie/kwaliteitskader.md#van-klantwaarde-naar-aandeelhouderswaarde).
5. **Het kwaliteitsoordeel is één regel onder de tegels.** Ik zie eerst de cijfers en
   vraag daarna om een oordeel.

Er verandert geen getal, geen oordeel en geen reden. De bouwer beslist welke bewerking de
software nodig heeft.

## Uitgangspunt

Deze stap raakt alleen de rapportage in `frontend/app`. Alles wat het beeld nodig heeft,
staat al in de opgeslagen analyse-uitkomst en op een bestaande kaart.

| Nodig voor | Staat nu |
|---|---|
| Groei van de winst per aandeel en van de winst voor aandeelhouders | op de kaart "Komt de groei bij mij als aandeelhouder aan?", per periode |
| Conclusie over winst en aantal aandelen, met de herkomst van het aantal | op dezelfde kaart, als zin en als regel "Aantal aandelen: …" |
| Resultaat gedeeld door rente per jaar, met verliesjaar en krapste jaar | op de kaart "Kan het bedrijf een klap aan?" |
| De twee zinnen over rente en kas | bovenaan dezelfde kaart |
| Ophaalstatus, wijzigingen en verwacht jaarverslag | in de ophaalkaart en de meldingen eronder |

Vraagt een onderdeel toch een nieuwe uitkomst van de analyse, dan valt dat onderdeel
buiten deze stap. De bouwer meldt het en bouwt de rest.

## Weergave

Volg het [ontwerp van deze stap](design.md) en de
[schets voor Shell](../../../../docs/ontwerp/verdienkracht-cijfers-eerst/shell-5jaar.html).
De vaste keuzes staan in het ontwerp. De bouwer werkt het
[ontwerp van AIMM](../../../../docs/ontwerp/design.md) bij zoals het ontwerp van deze stap beschrijft.

### Kop

De kop geldt voor **Verdienkracht**, **Prijs** en **Beslissing**. Kruimelpad, naam en
de regel met de notering staan links. **Dialoog**, **Cijferpakket bekijken** en
**Vergelijk met…** staan rechts op dezelfde rij. Past dat niet, dan staan de knoppen
onder de notering. De tabbladen blijven zoals ze zijn.

### Rij met periode en herkomst

Direct onder de tabbladen van Verdienkracht staat één rij.

| Toestand | Wat ik zie |
|---|---|
| Rust | **5 jaar**, **10 jaar** en de jaren. Daarachter in `--text-2`: "jaarcijfers opgehaald op 27 december 2026 om 16:19 · jaarverslag over 2026 verwacht uiterlijk eind april 2027". Rechts de knop **Opnieuw ophalen**. |
| Geen jaarcijfers | De periodekeuze valt weg. Herkomst en knop blijven. |
| Bezig met ophalen | De ophaalkaart van nu, met voortgang, teller en de datum van de getoonde cijfers. |
| Net opgehaald | De ophaalkaart van nu, met "Bijgewerkt: … gewijzigd" en de lijst, of "Opnieuw opgehaald: uitkomsten ongewijzigd". |
| Fout, geen verbinding of een verwacht jaarverslag dat uitblijft | De melding van nu, boven de tegels. |

Zijn er minder boekjaren dan gekozen, dan blijft "Geen eerdere boekjaren beschikbaar"
bij de jaren staan. Is een verslag over het verwachte boekjaar uitgesloten, dan blijft
de link naar de reden onder "Niet in de vergelijking" bij de melding over dat verslag.
Alleen de zin "Het kan eerder beschikbaar zijn" vervalt.

### Tegels

De volgorde is: operationele marge, rendement op aangewend kapitaal, kas na leases en
rente / groepswinst, kas na leases en rente, winst per aandeel, resultaat tegenover rente.
De eerste vier houden hun getal, verloop, vergelijking en status.

Op een breed scherm staan de tegels in twee rijen van drie. Het verloop staat dan naast
het getal, de periode eronder en de link naast de naam. Past het verloop niet naast het
getal, dan staan de regels onder elkaar zoals nu. Dat geldt op een telefoon en naast
een open gesprek.

**Winst per aandeel**

| Regel | Inhoud |
|---|---|
| Naam en link | "Winst per aandeel". De link "Groei per aandeel ›" gaat naar "Komt de groei bij mij als aandeelhouder aan?". |
| Getal | De groei van de winst per aandeel zoals op die kaart: **+16,7%**, met `≈` als de kaart die toont. Daaronder de jaren van die kaart: "2021 → 2025". Toont de kaart woorden in plaats van een percentage, dan staan die woorden er. |
| Beeld | Twee staven vanuit dezelfde nullijn: "het bedrijf" voor de winst voor aandeelhouders en "per aandeel". Elke staaf draagt haar percentage. Een daling ligt gearceerd onder de nullijn. Is een van beide open, dan valt het beeld weg. |
| Vergelijking | De conclusie van de kaart, in dezelfde woorden. |
| Status | De verandering van het aantal aandelen met de herkomst van de kaart: "Aantal aandelen ≈ −24,0% · ≈ afgeleid, gemiddeld over het jaar". Staat de verandering niet vast, dan vervalt het percentage van het aantal aandelen en blijft de herkomstregel. Meldt de kaart ongelijke boekjaren, dan staat er ook "beperkt vergelijkbaar" met het aantal weken per boekjaar. |

**Resultaat tegenover rente**

| Regel | Inhoud |
|---|---|
| Naam en link | "Resultaat tegenover rente". De link "Rente en kas per jaar ›" gaat naar "Kan het bedrijf een klap aan?". |
| Getal | Hoeveel keer het resultaat de rente dekt in het nieuwste jaar van die kaart, bijvoorbeeld **5,9×**. Behoud ≈ bij een schatting. Schrijf een grens vóór het getal als "minstens" of "hoogstens", bijvoorbeeld **minstens 2,4×**. Daaronder het jaar. Bij verlies staat er "Verlies". Is de uitkomst open, dan staat de reden van de kaart één keer onder "Ontbreekt". |
| Beeld | Eén plaats per jaar van de kaart. De dekkingscijfers delen één schaal. Het nieuwste jaar is donker. Bij een grens blijft de vulling lichter en is de rand gestreept, ook in het nieuwste jaar. Het `aria-label` noemt bij dat jaar "minstens" of "hoogstens". Een verliesjaar krijgt een vaste korte, gearceerde staaf onder de nullijn en "verlies" bij dat jaar in het `aria-label`. Een open jaar blijft leeg. Bij minder dan twee bekende jaren (inclusief verliesjaren) vervallen het beeld en de jarenreeks in de status. |
| Vergelijking | Altijd beide openingszinnen van de kaart, in dezelfde woorden. |
| Status | "Bedrijfsresultaat afgeleid volgens AIMM" als dat voor het getal geldt, en de jaren van het beeld: "2019–2025, alle beschikbare jaren". Bij een grens of ≈ in het getal staat hier één keer kort waarom de kaart alleen een grens geeft of de dekking als geschat aanduidt. |

De keuze voor 5 of 10 jaar verandert de tegel *Resultaat tegenover rente* niet. De
kaart toont alle beschikbare jaren; de tegel volgt haar.

### Kwaliteitsoordeel en gesprek

Onder de tegels staat één regel: "Kwaliteitsoordeel" met de vraag "Hoe sterk is deze
onderneming en wat zou dat oordeel veranderen? Je ziet eerst wat er meegaat." Rechts
staan **Bespreek de kerncijfers** en **Vraag een kwaliteitsoordeel**. De regel staat er
alleen waar het kwaliteitsoordeel nu ook staat.

**Bespreek de kerncijfers** zet de kaarten klaar waaruit de zes tegels komen:
Kerncijfers, "Komt de groei bij mij als aandeelhouder aan?" en "Kan het bedrijf een
klap aan?". Ik zie vóór verzending wat meegaat. **Vraag een kwaliteitsoordeel** werkt
zoals nu. Een eerder gesprek houdt zijn eigen cijfers.

## Wanneer het beeld onvolledig is

Ontbrekend is geen nul. Wat vaststaat, blijft staan.

| Situatie | Wat ik zie | Voorbeeld in de broncache |
|---|---|---|
| De kaart van een nieuwe tegel ontbreekt | De tegel ontbreekt. De andere blijven. | Niet gezien bij een onderneming |
| De rentedekking van het nieuwste jaar is open | Onder "Ontbreekt" staat de reden. Beide zinnen blijven, ook wat bekend is over eerdere jaren. | Nike, TotalEnergies |
| De kas of wat vervalt is open | Het getal blijft. De zin van de kaart zegt dat het open is. | Genuine Parts |
| Het resultaat tegenover rente heeft alleen een grens | Het getal draagt de grens van de kaart. | Sligro 2024: minstens 2,4 keer |
| Het aantal aandelen is open of een bovengrens | Getal en beeld blijven. De vergelijking zegt wat open is. De status toont de herkomstregel van de kaart. | TotalEnergies, Sligro |
| De kaart beslaat minder jaren dan de gekozen periode | De tegel toont de jaren van de kaart. | Sligro: 2021 → 2024 |
| Beide groeicijfers zijn een daling | Beide staven lopen omlaag. | Nike, Genuine Parts |
| Eén jaar steekt ver boven de rest uit | De dekkingscijfers houden één schaal. Het getal en de zin dragen de conclusie. | Micron 2026: 937,2 keer |
| Bank of verzekeraar | Geen tegels en geen regel voor het kwaliteitsoordeel, zoals nu. Kop en rij hebben de nieuwe vorm. | Bank of America |
| Geen analyse | De melding van nu. | Alibaba in de ontwikkelomgeving |

Op een telefoon staan de tegels onder elkaar en verdwijnt geen regel.

## Bronproef

Zo stonden de uitkomsten op 27 december 2026 in de ontwikkelomgeving, bij vijf jaar en
uit de gedeelde broncache. De percentages komen uit de opgeslagen analyse, afgerond op
één decimaal. Bij een verschil geldt het scherm.

| Aandeel | Jaren | Winst per aandeel | Het bedrijf | Aantal aandelen | Resultaat tegenover rente | Kas tegenover wat binnen een jaar vervalt |
|---|---|---:|---:|---:|---|---|
| Shell | 2021 → 2025 | +16,7% | −11,3% | ≈ −24,0% | 5,9× · verlies in 2020 | onzeker: 0,45 tot 3,31 |
| Ahold Delhaize | 2021 → 2025 | +15,2% | +0,8% | ≈ −12,5% | 4,3× · krapste jaar 2024: 3,7× | onzeker: minstens 0,29 |
| Sligro | 2021 → 2024 | ≈ +20,0% | ≈ +20,0% | niet vast te stellen | minstens 2,4× · 2020 open | tekort: 0,24 tot 0,40 |
| Netflix | 2021 → 2025 | +125,1% | +114,6% | −4,6% | 17,2× | overschot: 1,09 tot 6,21 |
| Disney | 2022 → 2026 | +227,3% | +214,8% | −3,7% | 7,9× · verlies in 2020 | tekort: 0,24 tot 0,85 |
| ASML | 2021 → 2025 | +75,7% | +66,5% | −5,2% | 101,9× | overschot: 3,19 tot 7,92 |
| Micron | 2022 → 2026 | +859,1% | +878,1% | +1,9% | 937,2× · verlies in 2023 | overschot: 3,13 tot 88,46 |
| Alphabet | 2021 → 2025 | +92,7% | +73,8% | ≈ −9,8% | 175,3× · het krapste jaar is nu | overschot: 2,52 tot 34,75 |
| Nike | 2022 → 2026 | −44,0% | −48,6% | −8,1% | open: alleen een saldo van rentelasten en rentebaten | overschot: 1,14 tot 3,64 |
| Genuine Parts | 2021 → 2025 | −92,5% | −92,7% | −3,4% | 5,9× | open: geen eigen bedrag voor geldmiddelen |
| TotalEnergies | 2021 → 2025 | −2,4% | −18,1% | open: alleen een bovengrens | open: geen brutorente in een standaardbegrip | onzeker: 0,54 tot 2,18 |

Bank of America heeft geen tegels. Alibaba heeft in de ontwikkelomgeving geen analyse.

De zinnen op de kaarten, letterlijk:

| Aandeel | "Komt de groei bij mij als aandeelhouder aan?" | "Kan het bedrijf een klap aan?" |
|---|---|---|
| Shell | De winst van het bedrijf daalde. De winst per aandeel steeg alleen doordat er minder aandelen zijn. | Er was in 2020 verlies; nu is het resultaat 5,9 keer de rente. Of de kas nu volstaat voor wat binnen een jaar vervalt, is onzeker: 0,45 tot 3,31 keer. |
| Ahold Delhaize | Bijna alle groei per aandeel komt uit minder aandelen, niet uit meer winst. | Het resultaat was in het krapste jaar, 2024, 3,7 keer de rente; nu is dat 4,3 keer. Of de kas nu volstaat voor wat binnen een jaar vervalt, is onzeker: minstens 0,29 keer. |
| Nike | De winst van het bedrijf daalde. Minder aandelen dempten de daling per aandeel. | Hoeveel keer het resultaat de rente nu dekt, is open. De kas is nu groter dan wat binnen een jaar vervalt: 1,14 tot 3,64 keer. |
| TotalEnergies | Welk deel van de verandering per aandeel uit het aantal aandelen komt, blijft open. Van het aantal aandelen staat alleen een bovengrens vast. De groei van de winst per aandeel ligt 15,8 procentpunt hoger dan die van de winst. | Van de bekende jaren (2021–2024 zijn open) was er in 2020 verlies; hoeveel keer het resultaat de rente nu dekt, is open. Of de kas nu volstaat voor wat binnen een jaar vervalt, is onzeker: 0,54 tot 2,18 keer. |
| Sligro | De groei per aandeel volgt de winst. Of een aandeel een groter deel van het bedrijf werd, is niet vast te stellen. | Van de bekende jaren (2020 is open) heeft 2023 de laagste ondergrens: het resultaat was minstens 0,9 keer de rente; nu is dat minstens 2,4 keer. De kas is nu kleiner dan wat binnen een jaar vervalt: 0,24 tot 0,40 keer. |

Bij Shell staan de kaarten nu op 2.047 px en 7.425 px van een pagina van 8.554 px.

## Acceptatietest eigenaar

Open **Verdienkracht** bij vijf jaar, in een venster van 1280 × 900.

1. **Shell, eerste scherm.** Zonder schuiven zie ik zes tegels. **10,3%** staat boven
   400 px. De knoppen staan rechts van de naam. Onder de tabbladen staat één rij met
   "2021–2025 · jaarcijfers opgehaald op …" en de knop **Opnieuw ophalen**. Er staat geen
   ophaalkaart.
2. **Shell, bestaande tegels.** Ze tonen **10,3%**, **9,5%**, **≈ 105,0%** en
   **≈ 16.507** miljoen USD, met dezelfde vergelijking en status als vóór deze stap.
3. **Shell, winst per aandeel.** De tegel toont **+16,7%** en "2021 → 2025". De staaf
   "per aandeel" loopt omhoog met +16,7%. De staaf "het bedrijf" ligt met −11,3%
   gearceerd onder de nullijn. De zin is "De winst van het bedrijf daalde. De winst per aandeel
   steeg alleen doordat er minder aandelen zijn." De status is "Aantal aandelen ≈ −24,0% ·
   ≈ afgeleid, gemiddeld over het jaar". De link opent de kaart.
4. **Shell, resultaat tegenover rente.** De tegel toont **5,9×** en "2025". Het beeld
   heeft zeven jaren. De korte staaf voor 2020 ligt gearceerd onder de nullijn.
   Het `aria-label` noemt 2020 een verliesjaar. De zinnen zijn die uit
   de [bronproef](#bronproef). Bij tien jaar blijft deze tegel gelijk.
5. **Shell, gesprek.** Onder de tegels staat één regel voor het kwaliteitsoordeel.
   **Bespreek de kerncijfers** toont drie kaarten boven het schrijfveld. Ik verstuur niets.
6. **Shell, ophalen.** Na **Opnieuw ophalen** zie ik de ophaalkaart met voortgang en
   daarna de uitslag. De tegels tonen intussen de cijfers van 27 december.
7. **Ahold Delhaize.** De vijfde tegel toont **+15,2%**, met "het bedrijf" op +0,8%. De
   zesde toont **4,3×**. De zinnen zijn die uit de bronproef.
8. **Nike.** De vijfde tegel toont **−44,0%**. Beide staven liggen gearceerd onder de nullijn. De zesde toont
   "Ontbreekt" met de reden één keer en beide zinnen uit de bronproef. Het beeld en de
   jarenreeks in de status ontbreken.
9. **TotalEnergies en Sligro.** Bij TotalEnergies noemen vergelijking en status de
   bovengrens van het aantal aandelen. De zesde tegel noemt het verlies in 2020 en de
   open jaren 2021–2024. Bij Sligro staat "2021 → 2024" en toont de zesde tegel
   **minstens 2,4×**. De status vermeldt dat het verslag alleen de totale financieringslasten
   meldt. De staven voor 2023 en 2024 hebben een lichte vulling en een gestreepte rand.
   Het `aria-label` noemt voor 2023 minstens 0,9 keer en voor 2024 minstens 2,4 keer.
10. **Bank of America.** Kop en rij hebben de nieuwe vorm. Er staan geen tegels en geen
    regel voor het kwaliteitsoordeel.
11. **Prijs en Beslissing.** De kop heeft de nieuwe vorm. De inhoud is gelijk.
12. **Smal en donker.** Bekijk Shell op een telefoon, in donker en met het gesprek open.
    Elke tegel toont al haar regels.
13. **Disney.** Bij **+227,3%** staat in de status dat de boekjaren beperkt vergelijkbaar
    zijn. De kaart en de tegel vermelden beide dat 2026 53 weken telt.

Vergelijk bij Shell, Ahold Delhaize en Nike elk getal in de twee nieuwe tegels met de
kaart waar de link heen gaat.

## Buiten deze stap

- **De koers in de kop.** Shell stond op 24 december 2026 op 45,81 EUR. Verdienkracht
  leest nu bewust geen koers; het tabblad Overzicht op de [roadmap](../../../../docs/roadmap.md#paginas-per-aandeel)
  is daarvoor de plek.
- **Een maatstaf bij het rendement.** Er is nog geen kapitaalkostenvoet.
- **Het oordeel van de specialist bovenaan tonen.** De regel opent het gesprek en toont
  geen uitkomst.
- **De vergelijking van twee aandelen.** Zij houdt haar eigen cijfers.
- **Tegels voor banken en verzekeraars**, en een tegel voor de herinvestering.
- **Elke berekening.** Zie [Uitgangspunt](#uitgangspunt).
