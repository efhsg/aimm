# Mijn aandelen: de winst per jaar naast koers / winst

**Status:** accepted · op de [roadmap](../../../../docs/roadmap.md) · vervolg op
[Mijn aandelen: koers / winst in de lijst](../mijn-aandelen-koers-winst/spec.md)

## Resultaat

**Was het jaar waarop koers / winst rekent een gewoon jaar?** Naast koers / winst zie ik in
de lijst vijf staafjes: de winst per jaar over de laatste vijf boekjaren. Het donkere
staafje is het jaar van het getal. Zo zie ik zelf of dat jaar afwijkt, vóór ik op prijs
vergelijk of sorteer.

```
Koers / winst
 10,0  2026 ▁ ▁▁█      Micron: één topjaar
 14,6  2025 ▇█▆▅▇      Ahold Delhaize: een gewoon jaar
252,5  2025 ▆▇█▆▁      Genuine Parts: één slecht jaar
```

Nu staat Genuine Parts op 252,5 keer de winst en sorteert het als duurste. In 2025 was de
winst 0,47 USD per aandeel, tegen 6,45 tot 9,45 in de vier jaren ervoor. Micron lijkt met
10,0 het goedkoopst, maar 2026 gaf 74,34 USD tegen hoogstens 7,60 eerder. Het getal klopt
in beide gevallen. De lijst zegt alleen niet dat het jaar afwijkt.

Er komt geen drempel en geen waarschuwing. Elk aandeel wijkt wel iets van zijn gemiddelde
af, dus een grens zou verzonnen zijn. De staafjes tonen bekende bedragen en ik oordeel zelf.

De bedragen zijn die van de tegel
[winst per jaar, per aandeel van het laatste boekjaar](../../../../docs/ontwerp/design.md#de-tegel-winst-per-jaar-per-aandeel-van-het-laatste-boekjaar)
op het tabblad Prijs, uit de opgeslagen uitkomst van Prijs. Er komt geen nieuwe bron, berekening
of maat bij. Analyse geeft de lijst de reeks en het verschil die Prijs al bewaart; Rapportage
toont ze. Volg het [ontwerp](../../../../docs/ontwerp/design.md) en werk daarin de paragraaf
Mijn aandelen bij.

## Schermontwerp

De voorbeelden staan op het [canvas](https://claude.ai/artifact/QyetMmqTnmB3TsM6xo13ZV#artboard-WinstStaafjes)
en in de repository. De getallen zijn die van de live app op 29 december 2026.

- [Lijst](../../../../docs/ontwerp/mijn-aandelen-winst-per-jaar/lijst.html): alle twaalf op naam.
- [Gesorteerd](../../../../docs/ontwerp/mijn-aandelen-winst-per-jaar/gesorteerd.html): op koers /
  winst, met Micron bovenaan en Genuine Parts onderaan.
- [Venster](../../../../docs/ontwerp/mijn-aandelen-winst-per-jaar/venster.html): ⋮ open bij
  Genuine Parts.
- [Vier gevallen](../../../../docs/ontwerp/mijn-aandelen-winst-per-jaar/vier-gevallen.html): één
  slecht jaar, één topjaar, een verliesjaar en een bank zonder reeks.

De voorbeelden zijn schetsen. Bij een verschil met de tegel op Prijs geldt de tegel.

## Afspraken

- **Welke reeks.** De jaren en bedragen van de tegel op Prijs: de winst voor gewone
  aandeelhouders per boekjaar, gedeeld door het aantal aandelen van het laatste boekjaar. Het
  laatste jaar van de reeks is het boekjaar van koers / winst.
- **Staafjes in de lijst.** Op een breed scherm staan ze rechts van het boekjaar, in de kolom
  Koers / winst. Eén staafje per boekjaar van de reeks, oud naar nieuw. Het laatste staat in
  `--text`, de eerdere in `--border-strong`. Elk aandeel heeft zijn eigen schaal vanaf nul.
  De nullijn verschijnt alleen bij een verliesjaar. Elk bedrag dat niet nul is, blijft
  minstens 1 px zichtbaar, bij verlies onder de nullijn.
- **Een jaar dat niet meetelt** laat zijn plek open, zoals “open” in de tegel.
- **Zonder reeks geen staafjes.** Geeft Prijs geen winst per aandeel van het laatste boekjaar,
  of heeft koers / winst geen getal, dan blijft de cel zoals nu.
- **De lijst wordt niet breder en niet hoger.** De twee kolommen van koers / winst houden samen
  144 px. Elke rij zonder signaal blijft 44 px. Geen andere kolom verandert.
- **Aanwijzen.** Wijs ik de staafjes aan, dan lees ik de naam van de tegel met de jaren en
  bedragen. Een schermlezer leest hetzelfde.
- **Venster achter ⋮.** Heeft Prijs de reeks, dan staan de staven onder de toelichting op
  koers / winst, ook als koers / winst geen getal heeft. De staven vullen de breedte van
  het venster met het bedrag bij elke staaf, het boekjaar eronder, het laatste
  jaar donker, een verlies gearceerd onder de nullijn, `≈`, `≤` en `≥` zoals in de tegel.
  Eronder staan de naam van de tegel met de valuta, en de zin van Prijs over het verschil:
  “De winst over 2025 ligt ≈ 92,5% onder het gemiddelde over 2021–2025.” De streeplijn van het
  gemiddelde staat er niet; de zin zegt hetzelfde. Dit geldt in elke weergave en op elke
  breedte.
- **Sorteren** blijft op koers / winst van het laatste jaar.
- **Voetregel.** In de lijst op een breed scherm komt erbij: “Staafjes: de winst per jaar over
  vijf boekjaren; het donkere staafje is het jaar van koers / winst.”
- **Vlak.** De telefoonweergave en Per sector krijgen geen staafjes in het vlak. Daar staan de
  staven alleen in het venster.
- **Wat blijft.** Getal en boekjaar van koers / winst, de statussen zonder getal, het
  rendement met zijn sterretje, de koersregel en het bijwerken van koersen.

## Grenzen

- Analyse beslist welke jaren meetellen, wat een schatting is en hoe ver het laatste jaar
  afwijkt. Rapportage rekent niet; zij schaalt alleen de staafjes binnen één aandeel.
- Geen oordeel: de staafjes zeggen niet of een aandeel duur of goedkoop is.
- Het overzicht blijft snel. De standen van twaalf aandelen komen live binnen een halve
  seconde, zoals na [AIMM #283](../../../bugfix/.archive/standen-lezen-traag/report.md).
- Het vlak blijft buiten deze stap omdat de ruimte ontbreekt; zie de bronproef.

## Bronproef

Op 29 december 2026 in de live app, uit de opgeslagen uitkomst van Prijs. De winst per jaar,
per aandeel van het laatste boekjaar:

| Aandeel | Valuta | Boekjaren | Bedragen | Laatste jaar tegenover het gemiddelde |
|---|---|---|---|---|
| Alphabet | USD | 2021–2025 | 6,22 · 4,90 · 6,03 · 8,19 · 10,81 | ≈ 49,5% boven |
| ASML | EUR | 2021–2025 | 15,77 · 16,45 · 20,87 · 21,47 · 26,26 | ≈ 30,2% boven |
| Genuine Parts | USD | 2021–2025 | 6,45 · 8,49 · 9,45 · 6,49 · 0,47 | ≈ 92,5% onder |
| Ahold Delhaize | EUR | 2021–2025 | 2,48 · 2,81 · 2,07 · 1,95 · 2,50 | ≈ 5,9% boven |
| Micron | USD | 2022–2026 | 7,60 · −5,10 · 0,68 · 7,47 · 74,34 | ≈ 337% boven |
| Netflix | USD | 2021–2025 | 1,18 · 1,03 · 1,24 · 2,01 · 2,53 | ≈ 58,2% boven |
| Nike | USD | 2022–2026 | 4,08 · 3,42 · 3,85 · 2,17 · 2,10 | ≈ 32,9% onder |
| Shell | USD | 2021–2025 | 3,38 · 7,12 · 3,26 · 2,71 · 3,00 | ≈ 22,9% onder |
| Sligro | EUR | 2020–2024 | −1,57 · 0,45 · 0,88 · 0,14 · 0,54 | ≈ 532% boven |
| TotalEnergies | USD | 2021–2025 | 7,06 · 9,04 · 9,42 · 6,94 · 5,78 | ≈ 24,4% onder |
| Walt Disney | USD | 2022–2026 | 1,79 · 1,34 · 2,83 · 7,05 · 5,63 | ≈ 51,0% boven |

Bank of America heeft geen reeks: Prijs geeft daar geen gemiddelde winst. De meeste bedragen
noemt Prijs een schatting. Bij Genuine Parts en Micron geldt dat voor alle vijf jaren, bij
Sligro voor 2020 tot en met 2023.

Koers / winst in de lijst op dat moment: Alphabet 26,8 · ASML 49,4 · Bank of America 12,4 ·
Genuine Parts 252,5 · Ahold Delhaize 14,6 · Micron 10,0 · Netflix 25,5 · Nike 16,0 · Shell 16,3 ·
Sligro 17,4 · TotalEnergies 14,6 · Walt Disney 24,0.

**Ruimte in de lijst.** Op 1280 × 800 heeft de pagina een schuifbalk; het document is 1265 px
breed. Gemeten in de live lijst: de cel van het getal is 75 px en “252,5” vraagt 45,7 px; de cel
van het boekjaar is 69 px en het jaar vraagt 33,7 px. Beide cellen hebben links en rechts 8 px.
Naam, industrie, de boekjaren van het rendement en de beslissing hebben geen ruimte over. In
het voorbeeld zijn de twee kolommen 64 en 80 px en zijn de vijf staafjes samen 24 px breed,
met 5 px ernaast: 8 + 33,7 + 5 + 24 = 70,7 px van de 72. Het getal past tot en met 999,9. Op de
proefpagina bleef elke rij 44 px.

**Ruimte in het vlak.** Op 375 × 812 heeft de tekst in een blok 257 px. De tweede regel vraagt
bij Shell 165,2 + 8 + 73,9 = 247,1 px. Er is 10 px over; staafjes passen niet. In Per sector
heeft de tekst 327,3 px. Bij Sligro vraagt de regel 161,9 + 8 + 129,9 = 299,8 px; met staafjes
erbij schuiven de boekjaren naar een eigen regel.

**Venster.** Het venster is 384 px breed; naast de koppen blijft 258 px voor de staven.

## Acceptatietest eigenaar

1. Open Mijn aandelen op 1280 × 800 in Lijst, op naam. Naast het boekjaar van koers / winst
   staan bij elf aandelen vijf staafjes; bij Bank of America niet. Het laatste staafje is
   donker. Elke rij zonder signaal is 44 px hoog en de industrie van ASML en Micron staat op
   één regel.
2. Lees drie aandelen. Genuine Parts: vier hoge staafjes en een donker staafje dat nog net te
   zien is. Micron: het donkere staafje is veruit het hoogste en het tweede ligt onder de lijn.
   Ahold Delhaize: vijf staafjes van vergelijkbare hoogte. Wijs de staafjes van Genuine Parts
   aan. Ik lees de naam van de tegel en de vijf boekjaren met de bedragen uit stap 4.
   Klik op dezelfde plek. Verdienkracht van Genuine Parts opent. Ga terug naar de lijst.
3. Sorteer op koers / winst, laag naar hoog. De volgorde is die van vóór deze stap: Micron
   bovenaan, Genuine Parts onderaan.
4. Open ⋮ bij Genuine Parts. Onder koers / winst staan vijf staven met ≈ 6,45, ≈ 8,49, ≈ 9,45,
   ≈ 6,49 en ≈ 0,47 boven 2021 tot en met 2025, de naam “Winst per jaar, per aandeel van 2025”
   met USD, en de zin “De winst over 2025 ligt ≈ 92,5% onder het gemiddelde over 2021–2025.”
   Open Prijs bij Genuine Parts: de tegel toont dezelfde bedragen.
5. Open ⋮ bij Micron: de staaf van 2023 ligt gearceerd onder de nullijn en de zin zegt
   “≈ 337% boven”. Open ⋮ bij Bank of America: er staan geen staven en de tekst is als nu.
6. Open het overzicht op 375 × 812 en in Per sector op 1280 × 800. De vlakken zijn als vóór
   deze stap: geen staafjes, dezelfde hoogtes. Achter ⋮ staan de staven wel.
7. Herlaad het overzicht een paar keer. “Laden…” staat er hoogstens een ogenblik; de bouwer
   meet dat de standen van twaalf aandelen binnen een halve seconde komen.
8. Voor drie gevallen die ik niet zelf kan oproepen volstaat een browserproef van de bouwer
   op 1280 × 800. De rij blijft telkens 44 px hoog. Een jaar dat niet meetelt laat zijn plek
   open. Zonder aantal aandelen is er geen reeks en zie ik geen staafjes. Bij een reeks met
   verlies in het laatste jaar toont de cel van koers / winst de bestaande status zonder
   staafjes. Achter ⋮ zie ik de staven met het laatste jaar onder de nullijn.
