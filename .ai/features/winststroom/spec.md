# De winst als stroom

**Status:** concept · vervangt het beeld van [Waardoor verschilt de groepswinst van het bedrijfsresultaat?](../.archive/van-bedrijfsresultaat-naar-groepswinst/spec.md) op de [roadmap](../../../docs/roadmap.md#hoe-houdbaar-is-de-verdienkracht)

## Resultaat

**Hoeveel van het bedrijfsresultaat wordt groepswinst, en wat gebeurt er onderweg?**

De kaart *Waardoor verschilt de groepswinst van het bedrijfsresultaat?* toont nu acht
staven voor twee jaren en een tussenpost die niet is uitgesplitst. Erwin vond haar op
28 december 2026 "niet erg duidelijk en teveel tekst". Straks zie ik per boekjaar één
stroom. Links komt het bedrijfsresultaat binnen, rechts gaat de groepswinst eruit. De
breedte volgt het bedrag, dus ik zie de stroom smaller worden. Wat erbij komt en wat
eraf gaat, zie ik als eigen stromen met hun bedrag.

Boven het beeld staat één getal: hoeveel van elke 100 bedrijfsresultaat groepswinst
werd. Eronder kies ik het jaar. Bij elk jaar staat dat getal, zodat ik de jaren vergelijk
zonder vijf grafieken.

Het [ontwerp](https://claude.ai/artifact/CAKcFyEyF1c8LNPwz7hALT#artboard-VanNaar) staat
op het canvas, artboard *D · De stroom*, met de cijfers van Shell. Volg de
[huisstijl](../../../docs/ontwerp/design.md); de stroom is daar een nieuwe vorm.

## Wat ik zie

- **Dezelfde kaart, dezelfde plek en titel.** Zij volgt de keuze voor vijf of tien jaar.
- **Eén zin met het kerngetal**, bijvoorbeeld: "Van elke 100 USD bedrijfsresultaat werd
  in 2025 66 USD groepswinst."
- **De stroom van het gekozen jaar**, met zes bedragen:

  | Stroom | Richting | Status |
  |---|---|---|
  | Bedrijfsresultaat | komt binnen | Zoals nu: gerapporteerd of afgeleid |
  | Deelnemingen | komt erbij | Gerapporteerd |
  | Overig | komt erbij | Berekende rest |
  | Winstbelasting | gaat eraf | Gerapporteerd |
  | Rentelasten | gaat eraf | Gerapporteerd |
  | Groepswinst | gaat eruit | Zoals nu: gerapporteerd |

  Bedrijfsresultaat en groepswinst hebben dezelfde kleur en lopen op één lijn door. Wat
  eraf gaat is gearceerd, ook zonder kleur herkenbaar.
- **Een knop per boekjaar** van de gekozen periode, met het jaar en het getal per 100.
  Het nieuwste jaar is gekozen als ik de kaart open.
- **Elk jaar op eigen schaal.** De stroom vult het beeld. De regel onder het beeld zegt dat.
- **De bedragen per jaar** in een tabel onder *Bekijk bedragen*, zoals nu.
- **Bespreken en cijferpakket** werken zoals nu. Het pakket bevat per jaar de zes bedragen
  en het getal per 100, met eenheid en status.

## Afspraken

- **De stroom sluit.** Bedrijfsresultaat, deelnemingen en overig zijn samen gelijk aan
  groepswinst, winstbelasting en rentelasten. Overig is wat dan overblijft. AIMM splitst
  het niet verder uit.
- **Twee nieuwe posten, elk alleen als rechtstreeks gerapporteerde standaardpost.**
  1. *Deelnemingen:* `ifrs-full:ShareOfProfitLossOfAssociatesAndJointVenturesAccountedForUsingEquityMethod`
     onder IFRS, `us-gaap:IncomeLossFromEquityMethodInvestments` onder US GAAP. Beide
     staan al in de [koppeltabellen](../../../backend/aimm/normalisatie/tabellen).
  2. *Rentelasten:* de rentelast die *Resultaat tegenover rente* al gebruikt, in de
     volgorde van [rentelast.py](../../../backend/aimm/normalisatie/ondernemingen/rentelast.py):
     eerst de gemelde brutorente, dan de totale financieringslasten. De betaalde rente
     uit het kasstroomoverzicht en een saldo van lasten en baten tellen hier niet: zij
     staan niet als last in de resultatenrekening.
  3. Ontbreekt een post, dan heeft zij geen eigen stroom en zit haar bedrag in Overig.
     De kaart noemt welke post ontbreekt. AIMM leidt haar niet af.
- **Dezelfde publicatie.** De regel van de bestaande kaart blijft: één publicatie
  bevestigt de bedragen van een jaar samen, voor dezelfde periode en valuta.
- **Het teken volgt de betekenis.** Een last is in de ene bron positief en in de andere
  negatief. In de stroom gaat een last eraf en een bate erbij.
- **Een negatieve post wisselt van kant.** Een verlies uit deelnemingen of een negatief
  Overig gaat eraf in plaats van erbij. Een belastingbate komt erbij.
- **Een verliesjaar heeft geen stroom.** Is het bedrijfsresultaat of de groepswinst nul
  of negatief, dan toont de kaart voor dat jaar de bedragen als tekst en staat bij de
  knop *verlies* in plaats van een getal per 100.
- **Een open jaar blijft open.** Ontbreekt het bedrijfsresultaat, de winstbelasting of
  de groepswinst, dan staat bij de knop *open* met de reden.
- **Het getal per 100** is groepswinst gedeeld door bedrijfsresultaat, afgerond op hele
  eenheden. Het draagt de status van het bedrijfsresultaat.
- **Alleen het ondernemingsmodel.** Een bank heeft deze kaart niet, zoals nu.
- **De winstbasis blijft genoemd.** De winstbelasting betreft de voortgezette
  activiteiten, de groepswinst de hele groep. Een resultaat uit beëindigde activiteiten
  zit dan in Overig.
- De stroom werkt op de telefoon en met het toetsenbord. De jaarknoppen zijn echte knoppen.
- Geen automatische test, behalve de kleinste die bewaakt dat de stroom in elk jaar sluit.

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
*Interest and other income* en bevat dus ook de rentebaten.

**Wat de proef laat zien.** In 2021 werd 93 van elke 100 groepswinst, sindsdien 55 tot
68. Het beginjaar was het uitzonderlijke jaar: toen kwam er 11.153 bij uit deelnemingen
en overig, daarna 4.717 tot 6.845. Met alleen begin- en eindjaar, zoals op de huidige
kaart, lijkt de groepswinst achter te blijven.

**Andere ondernemingen in de broncache**, uit een eigen telling op de nieuwste jaren:

- Deelnemingen als standaardpost bij tien van de negentien ondernemingen in het
  ondernemingsmodel. Bij de andere negen is er geen eigen stroom.
- Ford meldt over 2025 een verlies uit deelnemingen van 3.153 miljoen USD. Dat is een
  echt geval van een post die van kant wisselt.
- Bij Disney staat de rentelast in de bron met een min. Het teken volgt dus de betekenis.
- Bij NextEra, Air Liquide, LVMH, TotalEnergies en Nike vond de telling geen
  brutorente of financieringslasten als losse standaardpost. De bouwer meldt per
  onderneming wat de bestaande rentelast daar levert.

**Nog te bewijzen door de bouwer.** Dat de stroom sluit bij alle negentien
ondernemingen en alle jaren, met per onderneming welke post een eigen stroom heeft en
welke in Overig zit.

## Proef in de Loop

1. Open Shell op **Verdienkracht**, 5 jaar. De kaart toont de stroom van 2025 met de
   zes bedragen uit de bronproef en de zin met 66.
2. Kies achtereenvolgens elk jaar. De bedragen en de knoppen volgen de tabel: 93, 68,
   64, 55 en 66.
3. Kies 10 jaar. De knoppen tonen alle beschikbare jaren; 2020 heeft *verlies* of
   *open* met de reden, en geen stroom.
4. Open Ford, kies 2025. Deelnemingen gaat eraf in plaats van erbij.
5. Open een onderneming zonder deelnemingen. Er is geen stroom Deelnemingen, en de
   kaart zegt dat het bedrag in Overig zit als het er is.
6. Open Bank of America. De kaart ontbreekt.
7. Open *Cijferpakket bekijken* bij Shell. Het bevat per jaar de zes bedragen en het
   getal per 100.
8. Herhaal stap 1 en 2 op 390 × 844 en met het toetsenbord.

## Acceptatietest eigenaar

Te bewijzen met de leveringen in de gedeelde broncache.

1. Open Shell PLC op **Verdienkracht**, 5 jaar, en ga naar *Waardoor verschilt de
   groepswinst van het bedrijfsresultaat?*
2. Je ziet één stroom en de zin "Van elke 100 USD bedrijfsresultaat werd in 2025 66 USD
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
