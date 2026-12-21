# Verdienkracht — het vergelijkingspunt in beeld

**Status:** accepted

## Resultaat

**Is de verdienkracht van dit bedrijf beter of slechter dan zijn eigen verleden,
en dekt de kas de winst?**

In **Verdienkracht** beantwoordt elk onderdeel één vraag en staat het
vergelijkingspunt in het beeld zelf. Ik hoef daarvoor geen alinea te lezen.
Het [ontwerp](design.md) toont de opbouw per rij, voor 5 en voor 10 jaar.

1. **Kerncijfers.** Elke tegel toont het getal, één vergelijking, één
   statusregel en een verwijzing naar de kaart met het verloop. De derde
   tegel toont **vrije kasstroom / groepswinst** in plaats van operationele
   kasstroom / groepswinst. De tegel **Prijs** valt niet meer op zolang hij
   leeg is.

   Marge en rendement vergelijk ik elk met het gemiddelde van de bekende
   jaarwaarden, inclusief het nieuwste jaar. Elke tegel noemt de meegetelde
   jaren. Verschillen die tussen de tegels, dan zie ik bij welk kengetal
   welke jaren ontbreken. De statusregel noemt ook de hoge of lage jaren
   die het gemiddelde sterk beïnvloeden. De bouwer kiest hiervoor één vaste
   regel die de analyse voor beide kengetallen en alle bedrijven toepast.
   De afstand tot het gemiddelde zegt op zichzelf niets over de trend.
   Is alleen het nieuwste jaar bekend, dan ontbreekt de historische vergelijking.

   Bij positieve totale groepswinst zie ik of de totale vrije kasstroom
   onder, op of boven 100% van die winst ligt. De tegel vermeldt verliesjaren
   die de totale winst drukken. Ik beoordeel de dekking binnen de periode
   en rangschik perioden niet op dit percentage.

2. **Hoeveel blijft over van elke 100 omzet?** De marge staat als staaf vanaf
   nul, met het gemiddelde van de periode als streeplijn. In elke staaf staan
   de marge en het bedrijfsresultaat. De omzet staat in dezelfde jaarkolommen,
   met de groei per jaar en over de periode. Geeft de publicatie een
   kostensplitsing, dan staat die per jaar onder de marge.
3. **Wat verdient het bedrijf op elke 100 kapitaal?** Het rendement staat als
   lijn in procenten, met de marge als tweede lijn op dezelfde as. De omloop
   staat eronder op dezelfde jaren. Ik zie het rendement zelf, niet een index.
4. **Van winst naar kas.** In de waterval van het nieuwste jaar loopt de
   groepswinst als lijn door de staven. Leases en rente staan als leeg vak
   **Onbekend** zolang ze niet vaststaan. De som over de periode staat als één
   balk: vrije kasstroom en investeringen als delen van de operationele
   kasstroom, met de groepswinst als streep.

Wat ontbreekt blijft zichtbaar op de plek waar het zou staan. Een verlies loopt
vanaf dezelfde nullijn naar beneden. Een ontbrekend jaar onderbreekt de lijn.
Kan de analyse een vergelijking niet maken, dan staat de reden op die plek.

De bouwer beslist welke bewerking de software hiervoor nodig heeft. Volgens de
[architectuur](../../../../CLAUDE.md#architectuur) komt elke betekenis en elk
getal uit de analyse; de rapportage rekent niet zelf.

## Wat al staat

Op 21 december 2026 zijn twee onderdelen al live gezet (`eb8e7fc`):
de grafiek **Kas en groepswinst per jaar** en de streeplijn voor de gemiddelde
marge in de bestaande 100-staven. Deze spec vervangt die 100-staven door de
margestaven uit het ontwerp en laat de kasgrafiek per jaar ongewijzigd.

## Buiten deze stap

- **Prijs.** Er komt geen vereiste marge als referentielijn en geen koers
  tegenover waarde. Dat hoort bij de prijsstap.
- **Externe maatstaf voor het rendement.** De kaart vermeldt dat die ontbreekt.
  Een kapitaalkostenvoet of vergelijkbaar bedrijf valt buiten deze stap.
- **Banken en verzekeraars.** Hun weergave verandert niet.
- **Nieuwe gegevens.** Afschrijvingen, uitkeringen en kas na leases vragen
  nieuwe normalisatie en horen hier niet bij.

## Onderbouwing en bronproef

Het ontwerp is op 21 december 2026 getekend met de uitkomsten van de analyse op
de gedeelde broncache (lijst `loop-65`, 20 leveringen, 0 bronverzoeken).
Bedragen in miljoenen.

**Shell · USD**

| Boekjaar | Omzet | Bedrijfsresultaat | Marge | Rendement | Omloop | Operationele kasstroom | Vrije kasstroom | Groepswinst |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2019 | 344.877 | 22.946 | 6,7% | ontbreekt | ontbreekt | 42.178 | 19.207 | 16.432 |
| 2020 | 180.543 | −25.530 | −14,1% | ontbreekt | ontbreekt | 34.105 | 17.520 | −21.534 |
| 2021 | 261.504 | 22.283 | 8,5% | 7,3% | 85,1 | 45.104 | 26.104 | 20.630 |
| 2022 | 381.314 | 63.109 | 16,6% | 20,0% | 120,9 | 68.414 | 45.814 | 42.874 |
| 2023 | 316.620 | 30.737 | 9,7% | 9,7% | 100,1 | 54.191 | 31.198 | 19.636 |
| 2024 | 284.312 | 29.992 | 10,5% | 9,9% | 94,2 | 54.687 | 35.086 | 16.521 |
| 2025 | 266.886 | 27.582 | 10,3% | 9,5% | 91,9 | 42.863 | 23.916 | 18.119 |

| Periode | Gemiddelde marge | Vrije kasstroom | Groepswinst | Operationele kasstroom |
|---|---:|---:|---:|---:|
| 2021–2025 | 11,1% | 162.118 | 117.780 | 265.259 |
| 2019–2025 | 6,9% | 198.845 | 112.678 | 341.542 |

**Ahold Delhaize · EUR**, voor de kostensplitsing: marge 4,4%, 4,3%, 3,2%, 3,1%
en 3,8% over 2021–2025, gemiddeld 3,8%. Kostprijs 72,6 tot 73,5 en overige
kosten 22,4 tot 23,7 per 100 omzet.

**Wat de analyse vandaag niet levert.** De voorbeelden hieronder
volgen uit de tabel hierboven. De analyse rekent met ongeronde waarden.

- het verschil tussen de marge en haar gemiddelde (−0,8 punt bij 5 jaar,
  +3,5 punt bij 10 jaar);
- het gemiddelde rendement en het verschil daarmee (bij beide keuzes
  alleen 2021–2025, circa 11,3% en −1,8 procentpunt op basis van de
  afgeronde jaarwaarden);
- vrije kasstroom / groepswinst (137,6% en 176,5%);
- de omzetgroei per jaar (−6,1% in 2025 tegenover 2024) en over de periode
  (+2,1% over 2021–2025 en −22,6% over 2019–2025);
- het aandeel van vrije kasstroom en investeringen in de operationele
  kasstroom (61% en 39%; bij 10 jaar 58% en 42%);
- de verandering van marge en omloop tussen het eerste en het laatste jaar.

**Twee kanttekeningen bij de vorm.**

- Zonder de piek van 2022 zou de gemiddelde marge over 2021–2025 van
  11,1% naar 9,8% dalen. Zonder het verlies van 2020 zou die over
  2019–2025 van 6,9% naar 10,4% stijgen. Ook de piek van 2022 telt daar
  zwaar mee. Zonder die piek daalt het gemiddelde naar 5,3% en blijft
  2025 erboven. Dit illustreert de invloed van die jaren. Een omslag is
  geen voorwaarde voor vermelding. Tegel en streeplijn gebruiken hetzelfde
  gemiddelde over alle bekende jaren.
- De omschrijving "bovengrens" voor de vrije kasstroom zonder leases en rente
  komt uit het ontwerp, niet uit de analyse. De bouwer toetst of ze altijd
  klopt en schrapt haar anders.

Het ontwerp is nagerekend in de bron en niet in een weergave bekeken. De
bouwer bekijkt het resultaat op 1280 en 375 pixels breed.

## Acceptatietest eigenaar

Open **Verdienkracht** en controleer de volgende uitkomsten.

1. **Shell → 5 jaar.** De tegels tonen 10,3%, 9,5%, **137,6%** en 23.916, elk
   met één vergelijking. Marge en rendement liggen respectievelijk **0,8**
   en circa **1,8 procentpunt onder** hun gemiddelde over 2021–2025.
   De tegels wijzen op de piek in 2022 (16,6% en 20,0%).
   De margekaart toont vijf staven vanaf nul met de lijn
   op **11,1%** en in de staaf van 2025 "10,3%" en "27.582". De
   rendementskaart toont een lijn van **7,3%** naar **9,5%** en geen index.
   In de waterval ligt de winstlijn op 18.119 onder de vrije kasstroom van
   23.916, en staat een vak **Onbekend** voor leases en rente.
2. **Shell → 10 jaar.** De marge van **10,3%** ligt **3,5 procentpunt boven**
   de streeplijn van **6,9%** over 2019–2025. De tegel benoemt het verlies
   van 2020 (−14,1%) en de piek van 2022 (16,6%). De rendementstegel
   vergelijkt **9,5%** nog steeds met circa **11,3%** over **alleen 2021–2025**.
   De statusregel meldt dat 2019 en 2020 ontbreken en noemt de piek
   van 2022 (20,0%).
   De kasdekking is **176,5%**, boven 100% met het groepsverlies van 2020.
   De vrije kasstroom is **23.916 miljoen USD**, 11.170 minder dan in 2024.
   De margestaaf van 2020 loopt vanaf nul naar beneden tot **−14,1%**.
   De rendementslijn begint in 2021; 2019 en 2020 zijn zichtbaar leeg met de
   reden. De balk met de verdeling over marge en omloop is vervangen door
   "Niet vast te stellen" met de reden. De winststreep van 2020 ligt onder de
   nullijn bij **−21.534**.
3. **Ahold Delhaize → 5 jaar.** Onder de margestaven staat per jaar de
   kostensplitsing, voor 2025 **73,5** en **22,7**. De marge van 2025 is
   **3,8%**, gelijk aan het gemiddelde.
4. **Een bank en een verzekeraar** tonen dezelfde pagina als vóór deze stap.
5. Geen bedrag uit de tabel hierboven verandert. Alles blijft via
   **Bekijk bedragen → Herkomst** herleidbaar.
