# Tussen welke twee opeenvolgende boekjaren veranderde de operationele marge het meest?

**Status:** accepted · [roadmap](../../../docs/roadmap.md) · opmaak volgens
[design.md](../../../docs/ontwerp/design.md#opbouw-van-een-tegel)

## Resultaat

**Ik zie tussen welke twee opeenvolgende boekjaren de operationele marge het meest veranderde
en hoe de omzet en het bedrijfsresultaat zich toen ontwikkelden.**

Bij Adyen meldt de tegel **Operationele marge** nu alleen "15,0 procentpunt boven het gemiddelde over
2021–2025". Dat leest als een sterk verbeterd bedrijf. Het grootste deel van de stijging ontstond in één jaar,
waarin de omzet instortte en het bedrijfsresultaat vrijwel gelijk bleef. Onder de vergelijking staat straks:

> Grootste verandering: 2022–2023, van 7,4% naar 35,3%. Omzet van 8.936 naar 1.863 miljoen EUR,
> bedrijfsresultaat van 665 naar 658 miljoen EUR.

AIMM geeft geen oorzaak en geen waarschuwing. De regel staat er bij elke onderneming, ook als de verandering
klein of gewoon is. Het getal, het gemiddelde, de vergelijking en elk bestaand voorbehoud blijven gelijk.

## De regel

- **Welke overgang.** Van alle twee opeenvolgende boekjaren binnen de gekozen periode van 5 of 10 jaar die
  beide een marge hebben, telt de overgang met het grootste verschil in procentpunten, omhoog of omlaag.
  AIMM vergelijkt onafgeronde marges. Bij een gelijk verschil telt de nieuwste overgang.
- **Een ontbrekend jaar** breekt de reeks. AIMM vergelijkt nooit over dat jaar heen.
- **Zonder zo'n overgang** valt de regel weg. De tegel meldt al welke jaren ontbreken.
- **De bedragen** zijn de omzet en het bedrijfsresultaat waarmee AIMM de twee marges berekende, elk in de
  valuta van dat jaar. Het zijn bedragen en geen percentages, want een procentuele verandering zegt niets bij
  verlies.

## Wat ik zie

- De regel staat op de tegel direct onder de vergelijking met het gemiddelde, als gewone tekst. Zij is geen
  status en heeft geen kleur of teken.
- Zij volgt mijn keuze voor 5 of 10 jaar.
- **Vergelijk met…**, het cijferpakket en de dialoog tonen dezelfde regel bij de operationele marge.
- Andere tegels krijgen de regel niet. Banken en verzekeraars hebben deze tegel niet.

## Wie beslist

| Beslissing | Eigenaar |
|---|---|
| Omzet, bedrijfsresultaat en hun periode | Normalisatie, ongewijzigd |
| Welke overgang telt, de bedragen en de zin | Analyse, bij de tegel van de marge |
| De plaats van de regel en de aanvulling van design.md | Rapportage, zonder eigen berekening |
| Wat de regel wel en niet laat zien | De bouwer vult het [kwaliteitskader](../../../docs/theorie/kwaliteitskader.md) onder Vergelijking bij herzieningen aan. De grootste jaarverandering hoeft niet te verklaren waarom de nieuwste marge boven of onder het gemiddelde ligt. |

Opgeslagen analyses worden opnieuw berekend volgens de bestaande werkwijze, zonder bronopvraag.

**Bij botsing.** De regel gaat voor een voorbeeldbedrag; de bouwer meldt het verschil. De regel voegt alleen
iets toe: wijzigt een bestaand cijfer of een bestaande zin, dan is de bouw fout. De tegel wordt ongeveer drie
regels hoger. Dat gaat voor de hoogte die [Cijfers eerst](../.archive/verdienkracht-cijfers-eerst/spec.md) bij Shell noemt.

## Acceptatietest eigenaar

Te bewijzen met de leveringen in de gedeelde broncache. De acceptatie gebruikt het bewijs van de bouwer voor
dezelfde versie. Bedragen in miljoenen.

| Aandeel en periode | Grootste verandering | Marge | Omzet | Bedrijfsresultaat |
|---|---|---|---|---|
| Adyen, 5 jaar | 2022–2023 | 7,4% → 35,3% | 8.936 → 1.863 EUR | 665 → 658 EUR |
| Apple, 5 jaar | 2023–2024 | 29,8% → 31,5% | 383.285 → 391.035 USD | 114.301 → 123.216 USD |
| Apple, 10 jaar | 2020–2021 | 24,1% → 29,8% | 274.515 → 365.817 USD | 66.288 → 108.949 USD |
| Micron, 5 jaar | 2022–2023 | 31,5% → −37,0% | 30.758 → 15.540 USD | 9.702 → −5.745 USD |

1. De tegel toont bij deze aandelen de overgang en bedragen uit de tabel.
2. **Het geval dat het eerst misgaat: Micron.** De marge daalt daar het meest, terwijl zij in 2025–2026 het
   meest stijgt. Het bedrijfsresultaat wordt een verlies en staat er als negatief bedrag.
3. Bij **LVMH** ontbreekt de marge. De tegel toont de bestaande reden en geen extra regel.
4. Bij Adyen staat de regel ook in het cijferpakket en in de vergelijking met Apple.
5. Bij Adyen blijven 41,9%, het gemiddelde van 26,9% en "15,0 procentpunt boven het gemiddelde over
   2021–2025" gelijk.
6. Op 375 pixels breed is de regel bij Apple over 10 jaar te lezen zonder zijwaarts schuiven.

De kleinste automatische test bewaakt dat AIMM niet over een ontbrekend jaar heen vergelijkt. In de broncache
verandert die fout geen uitkomst, dus een proef vindt haar niet.

## Buiten deze stap

- **Herkennen dat een onderneming anders is gaan boeken.** Dat blijft een grens in het kwaliteitskader. Zie de
  bronproef voor wat is geprobeerd.
- **Het gemiddelde splitsen of weglaten** rond een grote verandering. Daarvoor is een grens nodig die de
  bronnen niet onderbouwen.
- **Rendement en omloop.** Ook de omloop rust op de omzet. Of daar dezelfde regel helpt, blijkt na deze stap.
- **De beginbalans van Adyen over 2022**, waardoor het rendement over dat jaar ontbreekt.

## Bronproef

Gedaan op 1 januari 2027 met Normalisatie en Analyse van `main` op de gedeelde broncache. Van Adyen is de
levering van 23:31 gebruikt, `9b6b01dd1ad5`, met alle jaarverslagen over 2020–2025.

**Adyen, wat er gebeurde.** Het jaarverslag over 2023 meldt dat Adyen zijn voorwaarden wijzigde en sindsdien
als agent geldt voor doorbelaste vergoedingen van banken en kaartnetwerken. De wijziging werkt alleen vooruit.
De vergelijkende omzet over 2022 is dus niet aangepast. In hetzelfde verslag daalt
`ifrs-full:BankAndSimilarCharges` van 7.551 naar 148 miljoen EUR. De verklaring staat alleen in tekst, niet in
een XBRL-bedrag.

| Adyen | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|
| Omzet, mln EUR | 5.995 | 8.936 | 1.863 | 2.226 | 2.647 |
| Bedrijfsresultaat, mln EUR | 595 | 665 | 658 | 888 | 1.110 |
| Marge | 9,9% | 7,4% | 35,3% | 39,9% | 41,9% |

**Waarom AIMM nu niets meldt.** `vergelijking.py` toetst of één verslag beide jaren bevestigt en of een
herziening het verloop vertekent. Het verslag over 2023 bevestigt 2022 en 2023 allebei, met een ongewijzigd
bedrag over 2022. Er is dus geen herziening. Het kwaliteitskader noemt deze grens al.

**Herkenning is beproefd en afgevallen.**

| Signaal | Uitkomst op de broncache |
|---|---|
| Een omzetsprong van minstens 25% | Raakt ook Shell, TotalEnergies, Micron, Heineken, Netflix en Apple |
| De richting van de marge keert om zonder één kostenpost | Adyen valt op, maar het is één geval; een grens daarop is niet te onderbouwen |
| De plaats tegenover het gemiddelde keert om zonder één kostenpost | Keert om in 17 van 143 vensters van vijf jaar; 3 zijn van Adyen. Ook bij Apple, waar de kostprijs daalde van 58% naar 53% van de omzet |

**Dekking.** Van 36 ondernemingen hebben er 23 een marge over minstens twee opeenvolgende jaren. Alle 23 krijgen
de regel, over 5 en over 10 jaar. Bij Sligro ontbreekt 2020. Over 10 jaar blijft daar 2022–2023 de grootste
verandering, van 1,7% naar 0,5%.
