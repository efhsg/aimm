# 11 — Komt de groei bij mij als aandeelhouder aan?

**Status:** draft

## Resultaat

**Hoeveel van de groei komt bij mij als aandeelhouder terecht?**

Op **Verdienkracht** zie ik bij een reguliere onderneming in één kaart hoe het aantal
aandelen over de gekozen periode veranderde. Daarnaast zie ik de groei van de winst en
van de kas, elk in totaal en per aandeel, en wat het bedrijf in die jaren betaalde voor
inkoop van eigen aandelen. Zo zie ik of mijn deel van het bedrijf groeide of kromp, en
of de inkoop het aantal aandelen ook werkelijk verlaagde.

De kaart [Groeit de winst mee met de omzet?](../.archive/groei-van-omzet-tot-winst/spec.md)
laat het verschil tussen de groei van de groepswinst en die van de winst per aandeel
onverklaard. Deze stap verklaart het deel dat van het aantal aandelen komt. In de
[eerste ronde van D3](../../../docs/onderzoek/duiding-oogst/ronde-1/README.md) misten
specialisten bij vier bedrijven aandelen, inkoop en dividend.

Twee schetsen tonen de kaart met de cijfers van Ahold Delhaize en Micron.
[Variant A](../../../docs/ontwerp/groei-per-aandeel/ahold-en-micron-5jaar.html) zet de
groei in totaal en per aandeel als staven naast elkaar.
[Variant B](../../../docs/ontwerp/groei-per-aandeel/variant-b-ahold-en-micron-5jaar.html)
toont het aantal aandelen als lijn boven de inkoop per jaar, zonder de kas per aandeel.
Beide volgen het [ontwerp](../../../docs/ontwerp/design.md). Erwin kiest de vorm.

## Wat ik zie

- **Het aantal aandelen.** De verandering van het beginjaar naar het eindjaar, met
  beide aantallen als de verslagen die melden, en het verloop per boekjaar. Het gaat
  om het gewogen gemiddelde aantal verwaterde aandelen: de noemer van de winst per aandeel.
- **Winst voor aandeelhouders.** De groei in totaal naast de groei per aandeel.
- **Kas na leases en rente.** De groei in totaal naast de groei per aandeel.
- **Betaald voor inkoop.** Het bedrag per boekjaar en de som over de periode.
- **Wat vaststaat** in één zin: of het aantal aandelen steeg of daalde, wat dat deed
  met de groei per aandeel en wat het bedrijf voor inkoop betaalde.
- **Wat de kaart niet bewijst.** Of de inkoop tegen een goede prijs gebeurde, vraagt
  een waardering. AIMM toont het dividend per aandeel en het aantal uitgegeven aandelen nog niet.
- **Bekijk bedragen** en **Herkomst** werken zoals bij de andere kaarten.
- De kaart gebruikt hetzelfde begin- en eindjaar als de kaart over de groei van omzet tot winst.
- Het cijferpakket en de opdracht voor een specialist bevatten dezelfde uitkomsten als tekst.
- De kaart over de groei van omzet tot winst zegt niet langer dat AIMM het aantal aandelen niet toont.

## Waar het aantal aandelen vandaan komt

De volgorde is vast en geldt voor publicaties in de EU en de VS.

1. **Rechtstreeks gemeld.** Het standaardbegrip voor het gewogen gemiddelde aantal
   verwaterde aandelen: `us-gaap:WeightedAverageNumberOfDilutedSharesOutstanding`
   of `ifrs-full:AdjustedWeightedAverageShares`. De aantallen staan op een gelijke
   aandelenbasis volgens dezelfde regels als de winst per aandeel: een splitsing telt
   alleen als zij uit de jaarverslagen blijkt.
2. **Afgeleid.** Meldt het verslag dat aantal niet, dan volgt het uit twee gemelde
   bedragen: de winst voor aandeelhouders gedeeld door de verwaterde winst per aandeel.
   De status is "afgeleid", met de berekening onder **Herkomst**.
3. **Open.** Kan geen van beide, dan blijft het aantal open met de reden.

Eén vergelijking gebruikt één methode. Melden het begin- en het eindjaar het aantal
allebei rechtstreeks, dan geldt dat. Anders is de vergelijking voor beide jaren afgeleid.

De afleiding geldt alleen als winst en winst per aandeel hetzelfde betreffen:

- **Winst voor aandeelhouders** is de winst die aan de aandeelhouders van de moeder
  toekomt, als standaardbedrag. Meldt het verslag geen winst voor minderheden, dan is
  dat de groepswinst.
- Betreft de winst per aandeel alleen voortgezette activiteiten, dan geldt de afleiding
  alleen als het verslag geen resultaat uit beëindigde activiteiten meldt. Anders
  blijft het aantal open.
- Bij meer dan één soort aandelen zonder eenduidige winst per gewoon aandeel blijft het aantal open.

## Wat de uitkomst betrouwbaar houdt

- **Per aandeel.** De groei per aandeel van de winst is de groei van de winst per
  aandeel die AIMM al toont. De kas per aandeel is de kas na leases en rente gedeeld
  door het aantal aandelen van dat jaar.
- **De status erft.** Een geschatte kas geeft een geschatte groei. Een grens geeft
  geen groeicijfer. Een afgeleid aantal maakt de kas per aandeel afgeleid.
- **Afronding.** Kan de afronding in het verslag de uitkomst merkbaar veranderen,
  dan krijgt zij het bestaande `≈`-voorbehoud. Kan zij de richting omkeren, dan zegt
  de kaart niet of het aantal steeg of daalde.
- **Geen percentage vanaf of naar verlies.** Dezelfde regel als bij de groei van omzet tot winst.
- **Inkoop.** Het bedrag is het bestaande begrip uit [07e](../.archive/07e-uitkering-in-de-prijs/spec.md):
  betaald voor inkoop, vóór verrekening van uitgifte. Ontbreekt een jaar, dan is de som een ondergrens.
- **Geen oordeel.** De kaart zegt niet of inkoop verstandig was.
- **Geen uitzondering per onderneming.**

## Afbakening

Normalisatie levert het aantal aandelen en de winst voor aandeelhouders per boekjaar.
Analyse berekent en bewaart de vergelijking, de status en de vaststelling volgens de
[architectuur](../../../CLAUDE.md#architectuur). Rapportage toont de opgeslagen uitkomst.
Bestaande cijfers blijven gelijk.

Alleen reguliere ondernemingen. Drie dingen uit de [roadmap](../../../docs/roadmap.md)
volgen apart, omdat de bronproef laat zien dat de verslagen ze niet breed genoeg melden:

- **Dividend per aandeel.** De Europese ondernemingen in de broncache melden het als
  standaardbedrag over hooguit de laatste vier jaar; Ahold Delhaize en TotalEnergies
  melden het niet. Amerikaanse verslagen melden het wisselend als toegekend of als
  betaald, en Disney meldt het in deze periode niet per aandeel.
- **Aantallen ingekochte en uitgegeven aandelen.** Van de tien Amerikaanse leveringen
  in het register melden er vier het ingekochte aantal: Walmart, Netflix, Disney en
  UnitedHealth. Geen van de Europese meldt het.
- **Het actuele aantal tegenover het gemiddelde van het boekjaar** op **Prijs**, zoals
  bij de tegel van Bank of America. Dat raakt alle drie de bedrijfsmodellen.

## Bronproef

De bedragen komen uit de jaarverslagen in de gedeelde broncache, gelezen op
24 december 2026. Periode en winst per aandeel zijn die van de kaart over de groei
van omzet tot winst. Reken met de genormaliseerde bedragen en rond alleen af voor weergave.

| Onderneming | Periode | Aantal aandelen | Methode | Winst voor aandeelhouders | Winst per aandeel | Betaald voor inkoop |
|---|---|---:|---|---:|---:|---:|
| Ahold Delhaize | 2021 → 2025 | −12,5% | Afgeleid | +0,8% | +15,2% | 4.998 miljoen EUR |
| Shell | 2021 → 2025 | −24,0% | Afgeleid | −11,3% | +16,7% | 63.720 miljoen USD |
| Alphabet | 2021 → 2025 | −9,8% | Afgeleid | +73,8% | +92,7% | 279.005 miljoen USD |
| Netflix | 2021 → 2025 | −4,6% | Rechtstreeks | +114,6% | +125,1% | 22.036 miljoen USD |
| Disney | 2022 → 2026 | −3,7% | Rechtstreeks | +214,8% | +227,3% | 15.492 miljoen USD |
| ASML | 2021 → 2025 | −5,2% | Rechtstreeks | +66,5% | +75,7% | 20.650 miljoen EUR |
| Sligro | 2021 → 2024 | ≈ 0,0% | Afgeleid | +20,0% | +20,0% | Niet gemeld |
| Micron | 2022 → 2026 | +1,9% | Rechtstreeks | +878,1% | +859,1% | 3.807 miljoen USD |

**Rechtstreeks gemeld**, in miljoenen aandelen: ASML 410,4 en 388,9. Disney 1.827 en
1.759. Micron 1.122 en 1.143. Netflix meldde over 2021 455,372 miljoen; na de
splitsing van tien voor één is dat 4.553,72, tegenover 4.343,863 over 2025.

**Afgeleid.** Bij Ahold Delhaize is de winst voor aandeelhouders 2.246 en 2.264 miljoen
EUR en de winst per aandeel 2,17 en 2,50 EUR. De winst groeide met de factor 1,0080,
de winst per aandeel met 1,1521. Het aantal aandelen veranderde dus met 1,0080 / 1,1521 = 0,8750: −12,5%.
Bij Shell is de winst voor aandeelhouders 20.101 en 17.837 miljoen USD en de winst per
aandeel 2,57 en 3,00 USD. De winst per aandeel betreft voortgezette activiteiten; de
verslagen melden geen resultaat uit beëindigde activiteiten. Bij ASML meldt het verslag
geen winst voor minderheden; de groepswinst van 6.135 en 10.213 miljoen EUR is daar
de winst voor aandeelhouders.

**De afleiding klopt met het gemelde aantal.** Waar een verslag beide geeft, wijken
ze hooguit 0,3 procentpunt af:

| Onderneming | Periode | Rechtstreeks | Afgeleid |
|---|---|---:|---:|
| Netflix | 2021 → 2025 | −4,6% | −4,6% |
| Disney | 2022 → 2026 | −3,7% | −3,8% |
| ASML | 2021 → 2025 | −5,2% | −5,2% |
| Micron | 2022 → 2026 | +1,9% | +2,0% |
| Walmart | 2022 → 2026 | −4,7% | −5,0% |
| Alphabet | 2022 → 2025 | −7,1% | −7,0% |

Alphabet meldt het aantal over 2021 alleen per soort aandeel. De vergelijking van 2021
naar 2025 is daarom voor beide jaren afgeleid.

**Kas per aandeel.** Bij Ahold Delhaize is de kas na leases en rente 1.434 en 2.378
miljoen EUR: +65,8%. Per aandeel is dat 1,6583 / 0,8750 = 1,8953: +89,5%, afgeleid.
Bij Micron is van de kas alleen een bovengrens bekend; die groei blijft open.

**Inkoop per jaar.** Ahold Delhaize betaalde 994, 997, 999, 1.000 en 1.008 miljoen
EUR. Micron betaalde 2.432, 425, 300, 0 en 650 miljoen USD, terwijl het aantal
aandelen van 1.122 naar 1.143 miljoen steeg.

**Sligro.** 20 naar 24 miljoen EUR en 0,45 naar 0,54 EUR geven 1,2000 / 1,2000. De
afronding van zulke kleine bedragen kan de richting omkeren. De kaart zegt daar
niet of het aantal steeg of daalde.

Niet beproefd: een onderneming met beëindigde activiteiten in de periode en een
onderneming met meer dan één soort gewone aandelen zonder eenduidige winst per aandeel.
De regels daarvoor rusten op de [principes](../../../CLAUDE.md#principes).

## Acceptatietest eigenaar

1. Open Ahold Delhaize op **Verdienkracht**, vijf jaar. Het aantal aandelen daalde van
   2021 naar 2025 met 12,5%, afgeleid. De winst voor aandeelhouders groeide met 0,8%
   en per aandeel met 15,2%. De kas na leases en rente groeide met 65,8% en per
   aandeel met 89,5%. Betaald voor inkoop: 4.998 miljoen EUR. Onder **Herkomst** staat
   de berekening van het aantal uit de bronproef.
2. Open ASML en Netflix. Bij ASML staat 410,4 naar 388,9 miljoen aandelen, −5,2%,
   rechtstreeks gemeld. Bij Netflix staat 4.553,7 naar 4.343,9 miljoen, −4,6%, met
   de splitsing van tien voor één onder **Herkomst**.
3. Open Micron. Het aantal aandelen steeg met 1,9%, terwijl het bedrijf 3.807 miljoen
   USD voor inkoop betaalde. De groei van de kas blijft open met de reden.
4. Open Shell en Sligro. Bij Shell daalde het aantal met 24,0%, afgeleid, bij 63.720
   miljoen USD inkoop. Bij Sligro zegt de kaart niet of het aantal steeg of daalde.
5. Open het cijferpakket van Ahold Delhaize. De uitkomsten uit stap 1 staan in de tekst.
   De kaart over de groei van omzet tot winst verwijst voor het aantal aandelen naar deze kaart.
