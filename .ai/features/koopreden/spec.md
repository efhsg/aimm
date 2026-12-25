# Waarom bezit ik dit?

**Status:** concept · kern van stap 17 op de [roadmap](../../../docs/roadmap.md)

## Resultaat

**Klopt de reden nog waarom ik dit aandeel bezit?**

Ik leg per aandeel in één zin vast waarom ik het bezit, met één of twee jaarcijfers
die mij kunnen tegenspreken. Na elk nieuw jaarverslag zie ik of die cijfers nog
binnen mijn grens vallen. Zo merk ik het als mijn reden vervalt, ook als ik het
aandeel liever wil houden.

Bij UnitedHealth had ik na boekjaar 2023 kunnen schrijven: "Ik bezit dit omdat de
marge stabiel is", met een grens van 8,3%. Over 2024 was de marge 8,1% en over 2025
4,2%. AIMM had mij na het verslag over 2024 gevraagd mijn reden opnieuw te bekijken.

Alle cijfers staan al in de opgeslagen uitkomst van Verdienkracht. Er is geen nieuwe
bron nodig.

## Wat ik zie

Elk aandeel krijgt een derde tabblad, **Beslissing**, met één kaart: **Waarom bezit
ik dit?**

**Vastleggen.** Ik vul aan: "Ik bezit dit omdat…". Daarna kies ik één of twee cijfers,
elk met een eigen grens in procenten.

| Model | Cijfers waaruit ik kies | Mijn grens |
|---|---|---|
| Reguliere onderneming | Operationele marge · Rendement op aangewend kapitaal · Omzetgroei per jaar | Minstens |
| Bank | Kostenratio | Hoogstens |
| Bank | Rendement op eigen vermogen vóór belasting | Minstens |

Een verzekeraar volgt dezelfde opzet met de percentages uit zijn eigen Verdienkracht.

Vóór ik bewaar, zie ik de laatste vijf boekjaren naast mijn grens. AIMM noemt de jaren
die erbuiten vielen, zodat ik zie of mijn grens realistisch is. AIMM stelt geen grens
voor.

Bij het vastleggen staat: "AIMM toetst het cijfer, niet je zin." Een reden als sterk
leiderschap staat in geen jaarverslag. Het cijfer is dan een benadering.

**Toetsen.** De kaart toont mijn zin, de datum en per cijfer mijn grens, de waarde van
toen met het boekjaar en elk boekjaar daarna. Het nieuwste jaar bepaalt de stand.

| Stand | Wanneer |
|---|---|
| Nog geen nieuw jaarverslag | Er is geen later boekjaar dan bij het vastleggen |
| Binnen je grens | Het nieuwste jaar voldoet. Precies op de grens telt als binnen |
| Buiten je grens: bekijk je reden opnieuw | Het nieuwste jaar voldoet niet, met het aantal jaren op rij |
| Open | Het cijfer van het nieuwste jaar ontbreekt, met de reden van Verdienkracht |

Een eerder jaar buiten de grens blijft zichtbaar, ook als het nieuwste jaar weer voldoet.
AIMM vergelijkt vóór afronding. Lijken cijfer en grens daardoor gelijk, dan toont AIMM
genoeg decimalen om de stand te begrijpen.

**In Mijn aandelen** staat de stand kort achter elk aandeel met een reden. Bij twee
cijfers telt de stand die de meeste aandacht vraagt, in deze volgorde: buiten je grens,
open, binnen je grens, nog geen nieuw jaarverslag. Zonder reden staat er niets.

**Een oude reden verdwijnt niet.** Ik kan een nieuwe reden schrijven. De vorige blijft
eronder staan, met haar datum, grenzen en laatste stand. Ik kan een bewaarde reden niet
wijzigen of wissen.

**Geen advies.** AIMM zegt niet dat ik moet kopen, houden of verkopen. De stand staat
in woorden, niet alleen in kleur.

## Afspraken

- **De koers is geen toetscijfer.** Een lagere koers zegt niet dat mijn reden vervalt.
- **Herziene cijfers.** Meldt een later verslag een ander cijfer voor het boekjaar van
  vastleggen, dan zie ik beide. De bewaarde waarde verandert niet.
- **Beperkt vergelijkbaar.** Een voorbehoud van Verdienkracht staat ook hier bij het jaar.
- **Achterlopende jaarcijfers.** De bestaande melding over een nieuw jaarverslag staat
  ook op dit tabblad. Openen haalt niets op.
- **Verwijderd aandeel.** Voeg ik het aandeel later weer toe, dan staan mijn redenen er
  nog.
- **Geen jaarcijfers.** Ik kan nog geen reden vastleggen. Er staat een link naar
  Verdienkracht.

## Uitgangspunt

Volg de [architectuur](../../../CLAUDE.md#architectuur). Opslag bewaart de redenen en de
waarde van toen, los van leveringen en broncache. Analyse bepaalt de stand uit een reden
en de opgeslagen uitkomst van Verdienkracht. Rapportage toont haar. Duiding leest en
wijzigt de reden niet. Er zijn geen regels per onderneming.
Volg het [ontwerp van AIMM](../../../docs/ontwerp/design.md); de bouwer werkt het bij.

## Bronproef

Op 25 december 2026 berekend uit de leveringen in de gedeelde broncache.

**Eén jaar buiten de grens bewijst weinig.** Voor 20 reguliere ondernemingen is per jaar
gekeken of de marge onder het laagste punt van de drie jaren ervoor zakte. Dat gebeurde
in 18 van de 95 toetsbare jaren. Bij 14 daarvan is het volgende jaar bekend: 6 keer lag
de marge weer op of boven de grens, 8 keer niet. Daarom vraagt AIMM om de reden opnieuw
te bekijken en geeft het geen verkoopsignaal.

| Marge | Grens | Jaren daarna |
|---|---|---|
| UnitedHealth, vanaf 2023 | 8,3% | 2024: 8,1% · 2025: 4,2% |
| Walmart, vanaf 2022 | 3,9% | 2023: 3,3% · 2024: 4,2% · 2025: 4,3% · 2026: 4,2% |

| Cijfers voor de acceptatietest | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|
| Ahold Delhaize, marge | 4,4% | 4,3% | 3,2% | 3,1% | 3,8% |
| Ahold Delhaize, omzetgroei | 1,2% | 15,1% | 2,0% | 0,7% | 3,4% |
| Bank of America, kostenratio | 67,0% | 64,7% | 64,1% | 63,1% | 61,7% |
| Bank of America, rendement | 12,5% | 11,4% | open | open | 12,6% |

- De steekproef is klein en de grens is door de onderzoeker gekozen.
- Beleggers houden verliezers te lang vast
  ([Odean, samenvatting](https://faculty.haas.berkeley.edu/odean/papers/disposition/disposition.html)).
  Dat een vastgelegde reden dit verhelpt, is niet aangetoond.
- De proef draaide op de image `aimm-api:latest`. Of die gelijk is aan `main`, is niet
  gecontroleerd.
- Verzekeraars zijn niet beproefd.

## Proef in de Loop

De broncache bevat geen twee leveringen van één onderneming met een verschillend laatste
boekjaar. Toon de stand na een nieuw jaarverslag daarom zo, zonder externe opvraag:

1. **UnitedHealth.** Leg een reden vast op een uitkomst tot en met 2023, met marge
   minstens 8,3%. Toets daarna met de volledige uitkomst: buiten je grens, twee jaar op rij.
2. **Walmart.** Vanaf 2022, met marge minstens 3,9%: binnen je grens, met 2023 zichtbaar
   als jaar erbuiten.
3. **Verwijderen.** Verwijder een aandeel met een reden en voeg het weer toe. De reden
   staat er nog.

## Acceptatietest eigenaar

1. **Ahold Delhaize.** Kies marge minstens 3,5%. Vóór het bewaren zie ik dat 2023 en 2024
   erbuiten vielen. Na het bewaren staat er "Nog geen nieuw jaarverslag", ook in Mijn
   aandelen.
2. Schrijf een tweede reden, met omzetgroei minstens 2%. De eerste staat er nog, met haar
   datum en grens.
3. **Bank of America.** Ik kan geen marge kiezen. Bij rendement op eigen vermogen staan
   2023 en 2024 als open, met de reden.
4. Bekijk in de getoonde Loop-proef van UnitedHealth de stand, de waarde van toen en de
   jaren erna. Er staat nergens dat ik moet verkopen.
5. Bekijk het tabblad op een telefoon. Zin, grens, jaren en stand zijn leesbaar.

## Buiten deze stap

- Koopgrens, positiegrootte, aankoopprijs en rendement: stap 15 en 16.
- Meldingen per mail of telefoon.
- Winst per aandeel, kas en rentedekking als toetscijfer.
- Een oordeel van een AI-specialist over mijn reden.
