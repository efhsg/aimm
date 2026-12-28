# De winst als stroom

**Status:** accepted · vervangt het beeld van [Waardoor verschilt de groepswinst van het bedrijfsresultaat?](../.archive/van-bedrijfsresultaat-naar-groepswinst/spec.md) op de [roadmap](../../../docs/roadmap.md#hoe-houdbaar-is-de-verdienkracht)

## Resultaat

**Hoeveel groepswinst staat er tegenover elke 100 bedrijfsresultaat, en wat verklaart het verschil?**

De kaart *Waardoor verschilt de groepswinst van het bedrijfsresultaat?* toont nu acht
staven voor twee jaren en een tussenpost die niet is uitgesplitst. Erwin vond haar op
28 december 2026 "niet erg duidelijk en teveel tekst". Straks zie ik per boekjaar één
stroom. Links komt het bedrijfsresultaat binnen, rechts gaat de groepswinst eruit. De
breedte volgt het bedrag, dus ik zie waar de stroom breder of smaller wordt. Wat erbij komt en wat
eraf gaat, zie ik als eigen stromen met hun bedrag.

Boven het beeld staat de groepswinst per 100 bedrijfsresultaat. Eronder kies ik het
jaar. Bij elk jaar staat dat getal, zodat ik de jaren vergelijk zonder vijf grafieken.

Het [ontwerp](https://claude.ai/artifact/CAKcFyEyF1c8LNPwz7hALT#artboard-VanNaar) staat
op het canvas, artboard *D · De stroom*, met de cijfers van Shell. Volg de
[huisstijl](../../../docs/ontwerp/design.md); de stroom is daar een nieuwe vorm.

## Wat ik zie

- **Dezelfde kaart, dezelfde plek en titel.** Zij volgt de keuze voor vijf of tien jaar.
- **Eén zin met het kerngetal**, bijvoorbeeld: "Tegenover elke 100 USD bedrijfsresultaat stond
  in 2025 66 USD groepswinst."
- **De stroom van het gekozen jaar**, met maximaal zes bedragen:

  | Stroom | Richting | Status |
  |---|---|---|
  | Bedrijfsresultaat | komt binnen | Zoals nu: gerapporteerd of afgeleid |
  | Deelnemingen | komt erbij | Gerapporteerd |
  | Overig | komt erbij | Berekende rest |
  | Winstbelasting | gaat eraf | Gerapporteerd |
  | Rentelasten of Financieringslasten | gaat eraf | Gerapporteerd of opgeteld, waar nodig met voorbehoud |
  | Groepswinst | gaat eruit | Zoals nu: gerapporteerd |

  Bedrijfsresultaat en groepswinst hebben dezelfde kleur en lopen op één lijn door. Wat
  eraf gaat is gearceerd, ook zonder kleur herkenbaar.
- **Een knop per boekjaar** van de gekozen periode, met het jaar en het getal per 100.
  Het nieuwste jaar is gekozen als ik de kaart open.
- **Elk jaar op eigen schaal.** De stroom vult het beeld. De regel onder het beeld zegt dat.
- **De bedragen per jaar** in een tabel onder *Bekijk bedragen*, zoals nu.
- **Bespreken en cijferpakket** werken zoals nu. Het pakket geeft per jaar dezelfde
  bedragen en het getal per 100, met naam, eenheid, status, voorbehouden en redenen
  voor ontbrekende waarden.

## Afspraken

- **Dezelfde publicatie.** Zoals in de [bestaande analyse](../../../backend/aimm/analyse/winstbrug.py)
  blijft een jaar *open* met de reden als geen publicatie bedrijfsresultaat,
  winstbelasting en groepswinst samen bevestigt voor dezelfde periode en valuta.
  Dan is er geen stroom of getal per 100.
- **De stroom sluit.** Bedrijfsresultaat plus alle bijdragen met hun teken geeft
  de groepswinst. Overig is wat van het bestaande saldo van rente, deelnemingen en
  overige posten resteert na de twee mogelijke uitsplitsingen hieronder.
  De winstbelasting staat al apart. AIMM splitst de rest niet verder uit.
- **Twee mogelijke uitsplitsingen.** Dezelfde publicatie moet ook de apart getoonde
  posten voor die periode en valuta bevestigen. Uit de XBRL-rekenrelaties of de
  bestaande onderbouwing van het bedrijfsresultaat moet blijken dat het hele bedrag
  buiten dat resultaat valt en met welk teken het bijdraagt aan de groepswinst.
  De plaats op de pagina alleen volstaat niet.
  Zijn er meer geschikte opgaven, gebruik dan voor beide uitsplitsingen de nieuwste
  publicatie die de drie hoofdbedragen samen bevestigt. Kies daarin de eerste
  rentesoort waarvan plaats en teken bewezen zijn.
  1. *Deelnemingen* alleen als rechtstreeks gerapporteerde standaardpost: `ifrs-full:ShareOfProfitLossOfAssociatesAndJointVenturesAccountedForUsingEquityMethod`
     onder IFRS, `us-gaap:IncomeLossFromEquityMethodInvestments` onder US GAAP. Beide
     staan al in de [koppeltabellen](../../../backend/aimm/normalisatie/tabellen).
  2. *Rentelasten* volgen de bestaande [rentekeuze per publicatie](../../../backend/aimm/normalisatie/ondernemingen/rentelast.py).
     Eerst brutorente, anders de totale *Financieringslasten* onder die naam.
     Betaalde rente uit het kasstroomoverzicht en een saldo van lasten en baten
     tellen niet mee. Vermeld een optelsom van gerapporteerde posten als zodanig
     en neem het bestaande voorbehoud over. Bij mogelijke extra rente staat er
     *minstens* bij de last. Alleen het bewezen bedrag gaat eraf.

  Ontbreekt bewijs voor een uitsplitsing, dan vervalt alleen die afzonderlijke
  stroom. Noem kort waarom. Wat al in het bedrijfsresultaat zit, telt niet opnieuw.
  Alleen het resterende verschil zit in Overig. Leid geen ontbrekende post af.
- **Het teken volgt de betekenis.** Een last is in de ene bron positief en in de andere
  negatief. In de stroom gaat een last eraf en een bate erbij.
- **Een negatieve post wisselt van kant.** Een verlies uit deelnemingen of een negatief
  Overig gaat eraf in plaats van erbij. Een belastingbate komt erbij.
- **Een verliesjaar heeft geen stroom.** Is in een bevestigd jaar het bedrijfsresultaat
  of de groepswinst nul of negatief, dan toont de kaart de bedragen als tekst.
  Bij de knop staat *verlies* in plaats van een getal per 100.
- **Het getal per 100** is 100 × groepswinst gedeeld door bedrijfsresultaat, afgerond
  op hele eenheden. Het draagt de status van het bedrijfsresultaat.
- **Alleen het ondernemingsmodel.** Een bank heeft deze kaart niet, zoals nu.
- **Vergelijkbaarheid.** Behoud de bestaande uitleg voor de getoonde jaren.
  Winstbelasting betreft voortgezette activiteiten. Noem de jaren waarin dat ook
  voor de groepswinst geldt. Alleen bij winst van de hele groep valt het resultaat
  uit beëindigde activiteiten in Overig. Wijs kort op verschillen in winstbasis,
  boekjaarlengte en gerapporteerd of afgeleid bedrijfsresultaat waar die spelen.
- De stroom werkt op de telefoon en met het toetsenbord. De jaarknoppen zijn echte knoppen.
- Geen automatische test, behalve de kleinste die bewaakt dat elke getoonde stroom sluit.

## Bronproef

**Vastgesteld op 28 december 2026** in de XBRL-jaarverslagen van Shell uit de gedeelde
broncache, miljoen USD. Het bedrijfsresultaat is het afgeleide bedrag dat AIMM nu toont.

| | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|
| Bedrijfsresultaat | 22.283 | 63.109 | 30.737 | 29.992 | 27.582 |
| Deelnemingen | +4.097 | +3.972 | +3.725 | +2.993 | +1.618 |
| Overig | +7.056 | +915 | +2.838 | +1.724 | +5.227 |
| Winstbelasting | −9.199 | −21.941 | −12.991 | −13.401 | −11.637 |
| Rentelasten | −3.607 | −3.181 | −4.673 | −4.787 | −4.671 |
| Groepswinst | 20.630 | 42.874 | 19.636 | 16.521 | 18.119 |
| Per 100 bedrijfsresultaat | 93 | 68 | 64 | 55 | 66 |

De stroom sluit in elk jaar. Overig valt bij Shell samen met de eigen post
*Interest and other income* en bevat dus ook de rentebaten. De [tegenproef voor Shell](../.archive/09g-bedrijfsresultaat/spec.md)
laat voor 2025 zien welke posten buiten het bedrijfsresultaat vallen.
Van 29.756 vóór belasting kom je met +4.671 −1.618 −5.227 op 27.582.
De stroom volgt de omgekeerde richting.

**Wat de proef laat zien.** Per 100 bedrijfsresultaat bedroeg de groepswinst in 2021
93, sindsdien 55 tot 68. Het beginjaar was het uitzonderlijke jaar: toen kwam er 11.153 bij uit deelnemingen
en overig, daarna 4.717 tot 6.845. Met alleen begin- en eindjaar, zoals op de huidige
kaart, lijkt de groepswinst achter te blijven.

**Andere ondernemingen in de broncache**, uit een eigen telling op de nieuwste jaren:

- Deelnemingen als standaardpost bij tien van de negentien ondernemingen in het
  ondernemingsmodel. Bij de andere negen is er geen eigen stroom.
- [Ford 2025](../.archive/09k-gemelde-posten-gebruiken/spec.md) heeft een
  bedrijfsresultaat van −9.169 miljoen USD en dus geen stroom.
- [Disney 2025](../.archive/van-bedrijfsresultaat-naar-groepswinst/spec.md) heeft
  13.013 bedrijfsresultaat en 13.431 groepswinst, met een belastingbate van 1.428
  miljoen USD. De rentelast staat in de bron met een min.
- Bij NextEra, Air Liquide, LVMH, TotalEnergies en Nike vond de telling geen
  brutorente of financieringslasten als losse standaardpost.

**Nog te bewijzen door de bouwer.** Toon voor de negentien ondernemingen per
getoonde stroom aan dat de bedragen sluiten en dat de bron de plaats en het teken
van elke uitsplitsing bevestigt. Hergebruik de bestaande onderbouwing. Een sluitende
som alleen bewijst dit niet, want Overig vangt ook een dubbeltelling op. Vermeld
waarom een uitsplitsing of een jaarstroom ontbreekt.

## Proef in de Loop

1. Open Shell op **Verdienkracht**, 5 jaar. De kaart toont de stroom van 2025 met de
   zes bedragen uit de bronproef en de zin met 66.
2. Kies achtereenvolgens elk jaar. De bedragen en de knoppen volgen de tabel: 93, 68,
   64, 55 en 66.
3. Kies 10 jaar. Alle beschikbare jaren hebben een knop. Kies Shell 2020 en daarna
   Ford 2025. Beide tonen *verlies*, de bedragen
   als tekst en geen stroom of getal per 100. Bij Micron 2023 staat *open* met
   de reden voor de ontbrekende groepswinst.
4. Kies Disney 2025. De belastingbate van +1.428 miljoen USD komt erbij en de knop
   toont 103. Bij vergelijking van 2022 en 2026 zie je de verschillende winstbasis
   (alleen voortgezette activiteiten in 2022) en 52 tegenover 53 weken.
5. Kies een bevestigd winstjaar zonder afzonderlijk bewezen deelnemingen. De kaart
   toont de stroom zonder Deelnemingen en noemt de reden.
6. Open Bank of America. De kaart ontbreekt.
7. Open *Cijferpakket bekijken* bij Shell, 5 jaar. Het bevat per jaar de zes bedragen
   en het getal per 100 uit de bronproef.
8. Herhaal stap 1 en 2 op 390 × 844 en met het toetsenbord.

## Acceptatietest eigenaar

Te bewijzen met de leveringen in de gedeelde broncache.

1. Open Shell PLC op **Verdienkracht**, 5 jaar, en ga naar *Waardoor verschilt de
   groepswinst van het bedrijfsresultaat?*
2. Je ziet één stroom en de zin "Tegenover elke 100 USD bedrijfsresultaat stond in 2025 66 USD
   groepswinst."
3. Links staan Bedrijfsresultaat 27.582, Deelnemingen +1.618 en Overig +5.227. Rechts
   staan Groepswinst 18.119, Winstbelasting −11.637 en Rentelasten −4.671.
4. Onder de stroom staan vijf knoppen: 2021 · 93, 2022 · 68, 2023 · 64, 2024 · 55 en
   2025 · 66.
5. Kies 2021. De donkere band blijft bijna even breed; rechts staat Groepswinst 20.630.
6. Open *Bekijk bedragen*. De tabel is gelijk aan die in de bronproef.

## Buiten deze stap

- Rentebaten als eigen stroom.
- Overig verder uitsplitsen.
- Meer jaren tegelijk als stroom.
- Eén schaal voor alle jaren.
- Dezelfde stroom voor banken.
