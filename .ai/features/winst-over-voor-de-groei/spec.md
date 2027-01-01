# Bleef er winst over voor de groei die de koers vraagt?

**Status:** concept · [roadmap](../../../docs/roadmap.md) · ontwerp op het
[canvas](https://claude.ai/artifact/W2X98ue72KxySjqEuiSu7U) · opmaak volgens
[design.md](../../../docs/ontwerp/design.md)

## Resultaat

**Ik zie op Prijs per boekjaar wat er van de winst overbleef na dividend en inkoop, tegenover wat de groei
die de koers vraagt aan extra kapitaal kost.**

De kaart **Welke groei vraagt de koers?** zegt hoeveel groei de koers vraagt. Zij zegt niet of het bedrijf
die groei kan betalen. De nieuwe kaart **Bleef er winst over voor die groei?** staat er direct onder. Met de
slotkoersen van 31 december 2026, bij 8% rendement op de kas van het laatste boekjaar:

| | Bleef over, gemiddeld per jaar | De groei vraagt per jaar | Oordeel |
|---|---:|---:|---|
| Ahold Delhaize | 142 mln EUR | ≈ 138,5 mln EUR | genoeg in 3 van 5 jaren; bij 9% vraagt zij ≈ 405 en is er 263 te kort |
| ASML | 1.456 mln EUR | ≈ 993 mln EUR | 463 over; genoeg in 2023, 2024 en 2025 |
| Shell | 2.974 mln USD | ≈ 5.003 mln USD | 2.029 te kort; sinds 2023 keert Shell meer uit dan de winst |
| Genuine Parts | 159 tot 283 mln USD | minstens ≈ 552 mln USD | minstens 269 te kort; 2022 en 2023 open |
| Microsoft | 49.139 mln USD | minstens ≈ 30.792 mln USD | open: de groei vraagt minstens dit bedrag |
| Sligro | hoogstens 10 mln EUR | ≈ 43 mln EUR | minstens 33 te kort; de inkoop is onbekend |

Ik kies zelf het rendement (7, 8, 9 of 10%) en het kasbedrag waarop de vereiste groei rust. De kaart toont
alleen wat vaststaat: een oordeel dat van een grens of aanname afhangt, is open.

## De regel

**Wat overbleef.** Per boekjaar: groepswinst min dividend min inkoop van eigen aandelen, uit de bedragen die
Verdienkracht en de kaart Uitkering en kas al gebruiken, voor dezelfde periode en valuta.

- Een betaling is nooit negatief. Is het dividend of de inkoop open, dan is wat overbleef hoogstens de
  winst min wat wel bekend is.
- Is het dividend een bovengrens, dan is wat overbleef minstens het verschil en hoogstens de winst min de inkoop.
- Rust het dividend op de aanname over de dividendschuld aan het begin van het jaar, dan is wat overbleef
  hoogstens die beginschuld hoger.
- Zonder groepswinst is het jaar open.

**Het gemiddelde** gaat over de laatste vijf boekjaren met een bedrag of grens, in de valuta en voor de
activiteiten van het laatste jaar, en vraagt minstens twee jaren. Een ondergrens bestaat alleen als elk jaar
er een heeft. De kaart volgt de keuze voor 5 of 10 jaar niet.

**Wat de groei vraagt.** Per rendementseis en per kasbedrag van de kaart erboven:

> extra kapitaal per jaar = vereiste groei × kapitaal zonder kas aan het einde van het laatste boekjaar

Het kapitaal zonder kas is dat van **Rendement zonder kas** op Verdienkracht. Vraagt de koers geen groei of
krimp, dan is het bedrag nul. Is de vereiste groei of het kapitaal een ondergrens, dan is het bedrag dat ook.
Is een van beide open, dan is er geen bedrag en blijft alleen zichtbaar wat overbleef, met de reden.

Dit bedrag is een aanname, geen meting: het kapitaal groeit even hard als de groei die de koers vraagt.
De kaart gebruikt de winst en niet de kas na investeringen. Van die kas zijn de huidige investeringen al af;
de groei daar nog eens van betalen telt dubbel.

**Het oordeel**, voor elk jaar en voor het gemiddelde:

| Oordeel | Wanneer |
|---|---|
| genoeg | de ondergrens van wat overbleef is minstens het bedrag, en dat bedrag is geen ondergrens |
| te weinig | de bovengrens van wat overbleef ligt onder het bedrag |
| open | in elk ander geval |

**Het verschil** is het gemiddelde min het bedrag, volgens dezelfde regel: een bedrag dat over is, een bedrag
dat minstens te kort is, of open. De telling noemt in hoeveel jaren er genoeg was en hoeveel jaren open zijn.

**Standaard** toont de kaart 8%, het rekenvoorbeeld van de kaart erboven, op de kas van het laatste boekjaar.
Dat is geen advies.

## Wat ik zie

De vorm staat op het [canvas](https://claude.ai/artifact/W2X98ue72KxySjqEuiSu7U). Waar canvas en spec
verschillen, geldt de spec.

- **Drie tegels** bovenaan: wat gemiddeld overbleef, wat de groei vraagt en het verschil. De derde zegt in
  woorden "over", "te kort" of "Open" en noemt de telling.
- **Twee keuzes**: rendement en kasbedrag. Alle acht uitkomsten komen kant-en-klaar uit de analyse; het scherm
  wisselt alleen.
- **Eén grafiek**: een staaf per boekjaar en een zesde voor het gemiddelde, met één streeplijn voor wat de groei
  vraagt. Een tekort ligt gearceerd onder de nullijn. Onder elk jaar staat het oordeel in woorden.
- **Grenzen.** Een licht vak met gestreepte rand loopt van de onder- naar de bovengrens. Staat alleen een
  bovengrens vast, dan is de hele staaf zo'n vak. Is het bedrag van de groei een ondergrens, dan staat
  "minstens" bij de lijn.
- **Onder de grafiek**, niet ingeklapt: de aanname, het kapitaal zonder kas per 100 omzet van elk van de vijf
  jaren, en dat een tekort uit kas of met leningen kan zijn betaald. Verder elk voorbehoud van de gekozen
  vereiste groei, ook haar status tegenover de rente, en van dividend, inkoop en kas.
- **Bekijk bedragen** geeft per jaar winst, dividend, inkoop en wat overbleef, en per eis en kasbedrag de
  vereiste groei en het bedrag.
- **Telefoon.** De tegels zijn drie regels. Een grens staat als `≥` of `≤` voor het getal. Onder elk jaar
  staat "ja", "nee" of "open".
- **Gesprek.** De kaart heeft **Bespreek**. Cijferpakket en dialoog krijgen dezelfde cijfers in de bestaande
  vorm, voor alle vier de eisen en beide kasbedragen, zonder voorkeur.
- Banken en verzekeraars krijgen de kaart niet.

## Wie beslist

| Beslissing | Eigenaar |
|---|---|
| Groepswinst, dividend, inkoop en kapitaal met hun grens, aanname en reden | Normalisatie en de bestaande analyses; hier verandert niets |
| Wat overbleef, het gemiddelde, wat de groei vraagt, elk oordeel, het verschil, de telling, de voorbehouden en de zinnen | Analyse, in de vorm van `cijfer.py`, zonder database of netwerk |
| De formule en haar aanname | [rekenkader](../../../docs/theorie/ondernemingen/rekenkader.md); de bouwer vult het aan |
| Weergave, de twee keuzes en de aanvulling van design.md | Rapportage, zonder eigen berekening of conclusie |

De opgeslagen analyse-uitkomsten worden opnieuw berekend volgens de bestaande werkwijze.

**Bij botsing.** De regel gaat voor een voorbeeldbedrag; de bouwer meldt het verschil. Strikt gaat voor
overzicht: liever "open" dan een oordeel dat een grens niet draagt. Geen bestaand cijfer, grens of zin op
een andere kaart verandert.

## Acceptatietest eigenaar

Te bewijzen met de leveringen in de gedeelde broncache en de slotkoersen van 31 december 2026. Bij een andere
koers geldt dezelfde berekening. De acceptatie gebruikt het bewijs van de bouwer voor dezelfde versie.

1. **Ahold Delhaize** (36,41 EUR). Wat overbleef over 2021–2025: 396, 570, −169, −273 en 186 mln EUR; gemiddeld 142.
   Standaard, bij een vereiste groei van 0,48%: genoeg in 2021, 2022 en 2025 en voor het gemiddelde.
   Bij 9%: de groei vraagt ≈ 405, het verschil is 263 te kort en alleen 2022 is genoeg.
   Bij 8% op de gemiddelde kas: ≈ 471, 329 te kort, alleen 2022 is genoeg.
   Onder de grafiek staat het kapitaal per 100 EUR omzet: 38, 35, 32, 32 en 31.
2. **Genuine Parts** (116,59 USD). Wat overbleef ligt in 2022 tussen 464 en 580 en in 2023 tussen 528 en 655 mln USD;
   het gemiddelde tussen 159 en 283. Standaard vraagt de groei minstens ≈ 552: 2022 en 2023 zijn open, de andere
   jaren te weinig, het verschil is minstens 269 te kort. De aanname over de dividendschuld staat erbij.
3. **Het geval dat het eerst misgaat: Microsoft** (457,31 USD). Standaard vraagt de groei minstens ≈ 30.792 mln USD.
   2022 (21.907) en 2023 (30.316) zijn te weinig. 2024, 2025, 2026 en het gemiddelde van 49.139 liggen erboven en
   zijn open, niet "genoeg". Het verschil is "Open".
4. **Sligro** (9,41 EUR). Wat overbleef is hoogstens 20, 26, −18 en 11 mln EUR over 2021–2024; 2020 is open.
   Standaard vraagt de groei ≈ 43: elk jaar is te weinig en het verschil is minstens 33 te kort.
5. **Shell** (47,06 EUR). Bij 7% op de gemiddelde kas vraagt de koers geen groei: het bedrag is nul, 2021 en 2022
   zijn genoeg, 2023–2025 te weinig, en het verschil is 2.974 mln USD over.
6. **Samsung.** De vereiste groei is open. De kaart toont wat overbleef met zijn grenzen en de reden, zonder lijn,
   oordeel of verschil.
7. **Bank of America en ASR** hebben de kaart niet.
8. Op 375 pixels breed zijn bij Ahold Delhaize en Genuine Parts de tegels, de zes staven, de lijn met haar bedrag
   en de oordelen te lezen zonder zijwaarts schuiven.
9. De kaarten **Welke groei vraagt de koers?** en **Uitkering en kas** tonen bij Ahold Delhaize en Genuine Parts
   dezelfde cijfers en zinnen als vóór deze stap.

De kleinste automatische test bewaakt het oordeel van punt 3 en de grenzen van punt 2.

## Buiten deze stap

- **Tien jaar.** De kaart toont vijf boekjaren.
- **Hoeveel kapitaal groei werkelijk vraagt.** De jaarcijfers meten dat niet. De kaart toont de aanname en het
  kapitaal per 100 omzet, zonder daar een oordeel aan te verbinden.
- **Betalen uit kas of schuld.** De kaart noemt de mogelijkheid en rekent haar niet door. De kaart
  **Kan het bedrijf een klap aan?** en de waardering doen dat elk voor hun eigen vraag.
- **Een eigen rendementseis** of een kolom in Mijn aandelen of de vergelijking.
- **Samsung en Alphabet**, waar het dividend een bovengrens blijft: hun staven houden een licht vak.
- **Banken en verzekeraars.**

## Bronproef

Nagerekend op 1 januari 2027 op de opgeslagen uitkomsten van de app, na de oplevering van
[dividend aan de eigen aandeelhouders](../.archive/dividend-aan-eigen-aandeelhouders/spec.md). Alle invoer
bestaat al: groepswinst per boekjaar, dividend en inkoop met grens en reden, kapitaal zonder kas en de
vereiste groei per eis en kasbedrag.

**Dekking.** Van de zestien aandelen met een prijsuitkomst in de app hebben er drie een ander model
(Bank of America, ASR, NN). Van de dertien ondernemingen hebben er twaalf een vereiste groei; bij Samsung is
zij open omdat het aantal aandelen niet na te rekenen is.

| Standaard (8%, kas laatste jaar) | Wat overbleef, vijf jaren (mln) | Gemiddeld | De groei vraagt | Genoeg in |
|---|---|---:|---:|---|
| Ahold Delhaize, EUR | 396 · 570 · −169 · −273 · 186 | 142 | ≈ 138,5 | 3 van 5 |
| ASML, EUR | −3.794 · −804 · 4.767 · 5.396 · 1.713 | 1.456 | ≈ 993 | 3 van 5 |
| Disney, USD | 3.553 · 3.390 · 1.415 · 8.128 · −986 | 3.100 | ≈ 5.291 | 1 van 5 |
| Genuine Parts, USD | 100–214 · 464–580 · 528–655 · 199–332 · −498–−364 | 159–283 | minstens ≈ 552 | 0 van 5, 2 open |
| Micron, USD | 5.794 · −6.762 · −35 · 8.017 · 83.709 | 18.145 | minstens ≈ 385 | 0 van 5, 3 open |
| Microsoft, USD | 21.907 · 30.316 · 49.111 · 59.330 · 85.033 | 49.139 | minstens ≈ 30.792 | 0 van 5, 3 open |
| Nike, USD | 195 · −2.422 · −719 · −2.066 · 555 | −891 | ≈ 558 | 0 van 5 |
| Shell, USD | 11.488 · 17.032 · −3.374 · −6.045 · −4.232 | 2.974 | ≈ 5.003 | 2 van 5 |
| Sligro, EUR | ≤ 20 · ≤ 26 · ≤ −18 · ≤ 11 (vier jaren) | ≤ 10 | ≈ 43 | 0 van 4 |
| TotalEnergies, USD | 6.315 · 3.347 · 4.826 · 319 · −2.478 | 2.466 | ≈ 3.721 | 2 van 5 |

Bij Alphabet is het dividend over 2021 open en over 2024 en 2025 een bovengrens; de vereiste groei is een
ondergrens. Bij Netflix meldt het verslag geen afzonderlijke post voor dividend, zodat elk jaar alleen een
bovengrens heeft. Beide krijgen de kaart met die grenzen.

**Genuine Parts, de aanname.** De dividendschuld aan het begin van 2021–2025 was 114,0, 115,9, 126,2, 132,6 en
134,4 mln USD. Zoveel kan wat overbleef hoger zijn. Het kapitaal zonder kas van 10.531 mln USD is een
ondergrens, omdat van de kas alleen een maximum bekend is.

**Vereiste groei en kapitaal bij de voorbeelden.**

| | Kapitaal zonder kas (mln) | Vereiste groei bij 8%, kas laatste jaar | Bij 8%, gemiddelde kas |
|---|---:|---:|---:|
| Ahold Delhaize | 28.690 EUR | 0,48% | 1,64% |
| ASML | 17.816 EUR | 5,57% | minstens 6,22% |
| Genuine Parts | minstens 10.531 USD | 5,24% | 2,70% |
| Microsoft | 512.708 USD | minstens 6,01% | minstens 5,95% |
| Shell | 257.719 USD | 1,94% | −0,83% |
| Sligro | 747 EUR | 5,70% | 5,08% |

**Eerdere versies van het ontwerp** zijn afgevallen: een balk per eis met één winstjaar hing aan dat ene jaar
en sprak de kaart erboven tegen; een rooster met een teken per jaar en eis gaf geen overzicht.
