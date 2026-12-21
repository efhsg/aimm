# Stap 06a — Kas na leases als hoofdmaat

**Status:** concept

## Resultaat

**Hoeveel van de groepswinst blijft over als kas, nadat het bedrijf zijn winkels, kantoren en installaties heeft betaald?**

Bij een reguliere onderneming beoordeel ik in **Verdienkracht** de kas op één maat:
**kas na leases en rente** = operationele kasstroom − bruto investeringen
− resterende leasebetalingen − resterende betaalde leningrente.
Tegels, grafieken en som gebruiken binnen de gekozen periode dezelfde maat.

**Staat de maat vast, dan zie ik haar overal.** Bij Ahold Delhaize staat nu groot
178,6% van de winst en "er bleef meer vrije kas over dan er winst was".
Na leases en rente is het 86,4%. De conclusie draait dus om.

1. **Tegels.** *Kas na leases en rente / groepswinst* over de periode en
   *Kas na leases en rente* van het nieuwste jaar vervangen de twee tegels over
   vrije kasstroom. Opbouw en vergelijkingen blijven zoals ze zijn.
2. **Waterval.** De stappen voor leases en rente staan er al. De tussenstand
   na investeringen heet **vóór leasebetalingen** en valt minder op dan de eindstand.
3. **Kas en groepswinst per jaar.** De donkere staaf toont kas na leases en rente.
4. **Som over de periode.** De balk verdeelt de operationele kasstroom in
   investeringen, leasebetalingen, leningrente en wat overblijft.

**Staat de maat niet vast, dan zie ik de vrije kasstroom als bovengrens.**
De ontbrekende betalingen kunnen het bedrag alleen verlagen. Daarom geldt:

- **Onder 100%** van de winst houdt de conclusie stand: er bleef minder kas over
  dan er winst was.
- **Op of boven 100%** blijft de conclusie open. Ik lees dat het percentage hooguit
  zo hoog is en welke betaling ontbreekt, niet dat er meer kas overbleef dan winst.
- Tegels, grafiek en som noemen het bedrag **vóór leasebetalingen**. Ik zie zonder
  kleur dat het te hoog kan zijn.

**Welke maat geldt?** Kas na leases en rente geldt als het nieuwste jaar haar heeft en
de periode minstens twee vergelijkbare jaren telt. Jaren waarin zij ontbreekt, tellen
dan niet mee en staan met hun reden genoemd. Anders geldt voor de hele periode de
vrije kasstroom. Een som mengt nooit beide maten. De analyse kiest en geeft de keuze
met de conclusie mee; de rapportage rekent niet.

## Waarom deze maat

De groepswinst is een bedrag na huur en rente. Een eerlijke vergelijking trekt dezelfde
betalingen van de kas af, waar ze ook in het kasstroomoverzicht staan.

**De gangbare maat volstaat niet.** Vrije kasstroom is geen IFRS-begrip. De definitie,
ook van [Morningstar](https://www.morningstar.com/investing-terms/free-cash-flow), is
operationele kasstroom min investeringen. Zij veronderstelt dat huur en betaalde rente
in de operationele kasstroom zitten. Onder US GAAP is dat voor operationele leases zo.
Onder IFRS 16 staat de aflossing van leases onder financiering.

**De IFRS Foundation geeft de oplossing.** [The Essentials nr. 5](https://www.ifrs.org/-/media/feature/resources-for/investors/the-essentials/the-essentials-feb-2019.pdf#page=4)
noemt die maat voor een huurder niet vergelijkbaar en trekt ook de aflossing van
leaseverplichtingen af. Over de looptijd is de uitkomst gelijk aan die van een bedrijf
dat dezelfde activa koopt ([p. 9](https://www.ifrs.org/-/media/feature/resources-for/investors/the-essentials/the-essentials-feb-2019.pdf#page=9)).
Per jaar kan de timing afwijken, vooral bij een snel groeiende huurder.
Ahold rapporteert zelf ook een vrije kasstroom na leasebetalingen
([jaarverslag 2025, p. 56](https://media.aholddelhaize.com/media/um1hqw4v/annual-report-2025.pdf#page=56)).

**Betaalde rente** mag onder IAS 7 op twee plaatsen staan. Onder
[IFRS 18](https://kpmg.com/us/en/articles/2026/ifrs-18-changes-statement-cash-flows.html)
komt zij vanaf 2027 bij de meeste ondernemingen onder financiering. Zonder aftrek zou
de vrije kasstroom dan stijgen door alleen een andere indeling.

**Afgewezen**
- *Alleen het label aanpassen.* Dan blijft bij Ahold 178,6% het opvallendste getal.
- *De vrije kasstroom van de onderneming zelf.* Elk bedrijf heeft een eigen definitie.
- *Investeringen verhogen met nieuwe gebruiksrechten* ([p. 10](https://www.ifrs.org/-/media/feature/resources-for/investors/the-essentials/the-essentials-feb-2019.pdf#page=10)).
  Dat vraagt een extra toelichtingspost. Doe dit pas als een proef laat zien dat het de
  conclusie over vijf of tien jaar verandert.
- *Ontbrekende leasebetalingen op nul zetten of schatten.* Ontbrekend is geen nul.

## Bronproef

Op 21 december 2026 berekend met de analyse van `main` (`ed9b9ac`) op de gedeelde
broncache (lijst `loop-65`, tien reguliere ondernemingen, geen bronverzoeken).
AIMM leest de standaardposten al en berekent de maat al per jaar.

| Onderneming | Vóór leases, 5 / 10 jaar | Na leases en rente | Wat ik mag concluderen |
|---|---:|---:|---|
| Ahold Delhaize | 178,6% / 188,4% | **86,4% / 92,6%** | minder kas dan winst |
| Shell | 137,6% / 176,5% | leases en rente ontbreken | open, hooguit dit percentage |
| TotalEnergies | 112,1% / 127,3% | leases en rente ontbreken | open, hooguit dit percentage |
| Apple | 103,7% / 105,4% | leases ontbreken | open, hooguit dit percentage |
| Nike | 92,3% / 96,6% | leases ontbreken | minder kas dan winst |
| Heineken, ASML, Airbus, Alphabet, GPC | geen percentage | investeringen ontbreken in alle of bijna alle jaren | open, zoals nu |

De maat staat dus bij één van de tien vast. De bovengrens is de gewone situatie en
bepaalt mee of deze stap de belegger helpt.

**Ahold Delhaize · miljoenen EUR** · [ESEF 2025](https://filings.xbrl.org/724500C9GNBV20UYRX36/2025-12-28/ESEF/NL/0/aholddelhaize-2025-12-28-en.json)
en eerdere jaarverslagen

| Boekjaar | Groepswinst | Operationele kasstroom | Bruto investeringen | Vóór leasebetalingen | Leasebetalingen | Leningrente | Kas na leases en rente | % van winst |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2021 | 2.246 | 5.468 | 2.371 | 3.097 | 1.569 | 138 | 1.390 | 62% |
| 2022 | 2.546 | 6.110 | 2.490 | 3.620 | 1.755 | 174 | 1.691 | 66% |
| 2023 | 1.874 | 6.466 | 2.434 | 4.032 | 1.815 | 226 | 1.991 | 106% |
| 2024 | 1.764 | 6.224 | 2.299 | 3.925 | 1.743 | 230 | 1.952 | 111% |
| 2025 | 2.264 | 6.989 | 2.564 | 4.425 | 1.944 | 261 | 2.220 | 98% |
| **2021–2025** | **10.694** | 31.257 | 12.158 | 19.099 | 8.826 | 1.029 | **9.244** | **86,4%** |

## Afbakening

Volg de [architectuur](../../../CLAUDE.md#architectuur). De normalisatie en alle bedragen
per jaar blijven gelijk. De vormkeuzes van de [huidige weergave](../.archive/verdienkracht-vergelijking-in-beeld/design.md)
blijven gelden.

De stap staat los van [09 · Groei en herinvestering](../09-groei-en-herinvestering/spec.md)
en kan ervoor worden gebouwd.

Buiten deze stap:

- **Ontbrekende leasebetalingen vinden.** Een proef per standaardpost kan de dekking
  vergroten. Dat is een aparte vraag aan de normalisatie.
- **Ontbrekende investeringen**, zoals bij Heineken en ASML.
- **Waardering, banken en verzekeraars.**

Werk bij uitvoering [Historische vrije kasstroom](../../../docs/theorie/ondernemingen/doel-en-gegevens.md#historische-vrije-kasstroom)
bij: kas na leases en rente wordt de hoofdmaat voor winstkwaliteit, de vrije kasstroom
de tussenstand en bovengrens. Werk ook de [roadmap](../../../docs/roadmap.md) bij.

## Acceptatietest eigenaar

Open **Verdienkracht**. Bedragen in miljoenen.

1. **Ahold Delhaize → 5 jaar.** De tegels tonen **86,4%** (9.244 tegenover 10.694, minder
   kas dan winst) en **2.220** voor 2025 (+268, +14% ten opzichte van 2024).
   De kop van **Van winst naar kas** toont ook 86,4%. In de jaargrafiek hoort bij 2025
   de donkere staaf **2.220**. De som toont 12.158, 8.826, 1.029 en 9.244, samen 31.257.
   Het percentage 178,6% staat nergens als conclusie.
2. **Ahold Delhaize → 10 jaar.** De tegel toont **92,6%** (11.195 tegenover 12.091)
   over 2020–2025.
3. **Shell → 5 en 10 jaar.** De tegels tonen **137,6%** en **176,5%** als hoogst mogelijke
   uitkomst en **23.916** voor 2025, alle vóór leasebetalingen. Ik lees dat de
   leasebetalingen en leningrente ontbreken. Nergens staat dat er meer kas overbleef
   dan winst.
4. **Nike → 5 jaar** (of de analyse uit de broncache). De tegel toont **92,3%** en
   concludeert dat er minder kas overbleef dan winst, ook al ontbreken de leasebetalingen.
5. Alle bedragen onder **Bekijk bedragen** zijn gelijk aan vóór deze stap. Bij een bank
   en een verzekeraar verandert niets.
6. Bij Ahold en Shell zijn namen en bedragen volledig leesbaar op 1280 en 375 pixels breed.
