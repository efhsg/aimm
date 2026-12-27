# Waardoor verschilt de groepswinst van het bedrijfsresultaat?

**Status:** accepted · vervolg op [Groeit de winst mee met de omzet?](../.archive/groei-van-omzet-tot-winst/spec.md) op de [roadmap](../../../docs/roadmap.md#hoe-houdbaar-is-de-verdienkracht)

## Resultaat

**Waardoor verschilt de groepswinst van het bedrijfsresultaat, en waardoor verandert dat verschil?**

Op **Verdienkracht** zie ik bij een reguliere onderneming per boekjaar de weg van
bedrijfsresultaat naar groepswinst in vier bedragen: het bedrijfsresultaat, de
winstbelasting, wat daartussen overblijft, en de groepswinst. Het begin- en eindjaar van
de gekozen periode staan naast elkaar. Zo zie ik of een achterblijvende groepswinst uit
de belasting komt of uit de overige posten.

De [groeikaart](../.archive/groei-van-omzet-tot-winst/spec.md) zegt nu: "Tussen
bedrijfsresultaat en groepswinst staan rente, belasting en overige posten; die toont
AIMM nog niet." Deze stap toont ze, in de vorm die elk verslag draagt.

**Aanleiding.** Een gesprek over Shell PLC (SHELL · Euronext Amsterdam) met de Forensisch
accountant via Codex (gpt-6.3-astra), kaart *Groei van omzet tot winst*, door Erwin op
27 december 2026 aangedragen. Mijn vraag:

> Waarom blijf de groepswinst achter bij het bedrijfsresultaat?

De specialist rekende uit dat de posten vóór belasting 5.372 miljoen USD verslechterden
en dat de belasting 2.438 miljoen USD steeg. Onder *Wat ik miste* stond: "De volledige
aansluiting tussen bedrijfsresultaat en groepswinst". De
[eerste ronde van D3](../../../docs/onderzoek/duiding-oogst/ronde-1/README.md) noemde
dezelfde posten al bij Alphabet, Disney en Bank of America.

De [schets](../../../docs/ontwerp/van-bedrijfsresultaat-naar-groepswinst/shell-en-alphabet-5jaar.html)
toont een voorstel met de cijfers van Shell en Alphabet. Volg het
[ontwerp](../../../docs/ontwerp/design.md), onderdeel "Waardoor verschillen twee bedragen?".

## Wat ik zie

- **Een eigen kaart** direct onder de groeikaart, met de vraag uit de titel. Zij volgt de
  keuze voor vijf of tien jaar.
- **Begin- en eindjaar naast elkaar,** dezelfde twee jaren als op de groeikaart.
  Bedragen in dezelfde valuta staan op één schaal, die in een andere valuta in tekst.
  Per jaar zie ik vier bedragen met eenheid en status:

  | Bedrag | Status |
  |---|---|
  | Bedrijfsresultaat | Zoals nu: gerapporteerd of afgeleid |
  | Rente, deelnemingen en overig | Berekend verschil |
  | Winstbelasting | Gerapporteerd |
  | Groepswinst | Zoals nu: gerapporteerd |

- **Eén zin met de oorzaak.** De zin vergelijkt de veranderingen in geld tussen begin-
  en eindjaar en noemt de grootste bijdrage in de richting van het verschil.
  De verandering van de groepswinst min die van het bedrijfsresultaat is de som van
  de veranderingen in het saldo en de getoonde belasting, elk met zijn teken.
  Bij gelijke bijdragen noemt de zin beide. Blijft het verschil gelijk, dan zegt de
  zin dat. De bedragen staan in het beeld, niet in de zin.
- **De bedragen per jaar** voor alle jaren van de periode, in een tabel.
- **Herkomst** van de winstbelasting: bronpost, publicatie en indieningsdag, zoals bij de
  andere jaarcijfers.
- **De groeikaart verwijst naar deze kaart** in plaats van te zeggen dat AIMM de posten
  niet toont.
- **Bespreken en cijferpakket** werken zoals bij de andere kaarten. Het pakket bevat de
  vier bedragen van begin- en eindjaar als tekst, met jaar, eenheid en status.

Een aftrekpost is ook zonder kleur als aftrek herkenbaar. De bouwer beslist de vorm
binnen het ontwerp.

## Afspraken

- **Eén nieuw jaarcijfer: de winstbelasting.** Normalisatie legt haar eenmaal per
  publicatie en boekjaar vast, voor de hele groep. De volgorde is:
  1. De rechtstreeks gerapporteerde standaardpost: `ifrs-full:IncomeTaxExpenseContinuingOperations`
     onder IFRS, `us-gaap:IncomeTaxExpenseBenefit` onder US GAAP. Beide staan al in de
     [koppeltabellen](../../../backend/aimm/normalisatie/tabellen).
  2. Ontbreekt die post, dan blijft de winstbelasting open met de reden. AIMM leidt haar
     niet af uit de winst vóór belasting: die meldt niet elk verslag.
- **Dezelfde publicatie.** Normalisatie kiest ook voor de winstbelasting de actuele
  opgave per veld. Voor het saldo moet één publicatie de drie gekozen bedragen samen
  bevestigen, voor dezelfde periode en valuta. Een latere herhaling van een ongewijzigd
  bedrag doet daar niets aan af. Zo telt een herziening niet als overige post.
- **Het teken volgt de bron.** Een belastinglast is in de bron positief, een bate
  negatief. De kaart en het cijferpakket tonen de bijdrage aan de winst, dus een
  last met een min en een belastingbate met een plus.
- **Het saldo is geen bronbedrag.** Analyse berekent per jaar
  groepswinst + winstbelasting uit de bron − bedrijfsresultaat en bewaart het als
  berekend verschil. Het omvat rente, resultaat uit deelnemingen en overige baten
  en lasten. Resultaat uit beëindigde activiteiten telt alleen mee als de groepswinst
  de hele groep betreft. AIMM splitst het saldo niet uit.
- **De status erft.** Is het bedrijfsresultaat afgeleid, dan draagt het saldo dat ook.
  Ontbreekt een bedrag of de gezamenlijke bevestiging, dan blijft het saldo voor dat
  jaar open met de reden. De bekende bedragen blijven staan. Ontbrekend is geen nul.
- **Winstbasis.** De kaart vermeldt dat de winstbelasting de voortgezette activiteiten
  betreft en noemt de jaren waarin ook de groepswinst alleen die activiteiten betreft.
- **Geen percentage.** De kaart toont bedragen. Een verliesjaar blijft daardoor leesbaar.
- **Vergelijkbaarheid.** Is het saldo in het begin- of eindjaar open of verschillen die
  jaren in winstbasis of valuta, dan blijft de vergelijking open met de reden in plaats
  van een oorzaakzin. De jaarbedragen blijven staan. Voor winstbasis en valuta geldt
  dezelfde regel als op de groeikaart. Een boekjaar van 53 weken krijgt alleen het
  bestaande voorbehoud.
- **Eigenaar.** Normalisatie stelt de winstbelasting vast, Opslag bewaart haar bij de
  jaarcijfers, Analyse berekent en bewaart de brug en Rapportage toont de opgeslagen
  uitkomst, volgens de [architectuur](../../../CLAUDE.md#architectuur). Geen regel per
  onderneming.
- **Alleen lezen.** Bestaande leveringen tonen de kaart na de uitgave, zonder opnieuw
  ophalen. Alle bestaande cijfers en oordelen blijven gelijk.

## Bronproef

Gedeelde broncache, 27 december 2026. Het script in [bronproef.md](bronproef.md) leest de opgeslagen
XBRL van alle 20 ondernemingen in het register: alleen feiten voor de hele groep, over
een periode van minstens 350 dagen, de laatste vijf boekjaren. Het script leest alleen.
NextEra heeft in haar levering geen XBRL-jaarfeiten en telt niet mee.

| Vraag | Uitkomst bij 19 ondernemingen |
|---|---|
| Winstbelasting als standaardpost | 19 van 19, alle 95 boekjaren |
| Winst vóór belasting als standaardpost | 16 van 19. Ontbreekt bij Air Liquide, LVMH en TotalEnergies |
| Winst vóór belasting − belasting = groepswinst, alle vijf jaren | 10 van 19 |

De proef begrenst de vorm:

- **Winst vóór belasting is geen vaste trede.** De drie Franse verslagen melden haar niet.
- **Drie treden sluiten niet overal.** Bij ASML, Ahold Delhaize, Micron en Philip Morris
  komt het resultaat uit deelnemingen ná de belasting. Bij Disney (2022) en Iberdrola
  staan beëindigde activiteiten ertussen. Daarom is het saldo één berekend bedrag.
- **De uitsplitsing verschilt per verslag.** AIMM bewaart de posten tussen
  bedrijfsresultaat en winst vóór belasting nu alleen waar zij het bedrijfsresultaat
  afleidt, in wisselende vorm: volledig bij Shell, gedeeltelijk bij Disney, Nike,
  TotalEnergies en Genuine Parts, niet bij de zes ondernemingen met een gerapporteerd
  bedrijfsresultaat. Bij Shell is een van die posten een eigen begrip
  (`shel:InterestAndOtherIncome`).

De bedragen voor de acceptatietest, in miljoenen. Bedrijfsresultaat en groepswinst zijn
die van de groeikaart op `main`; de winstbelasting komt uit de bronproef.

| Onderneming | Jaar | Bedrijfsresultaat | Rente, deelnemingen en overig | Winstbelasting | Groepswinst | Wat dit geval toetst |
|---|---|---:|---:|---:|---:|---|
| Shell (USD) | 2021 | 22.283 | +7.546 | −9.199 | 20.630 | Bedrijfsresultaat afgeleid |
| | 2025 | 27.582 | +2.174 | −11.637 | 18.119 | Resultaat stijgt, groepswinst daalt |
| Alphabet (USD) | 2021 | 78.714 | +12.020 | −14.701 | 76.033 | |
| | 2025 | 129.039 | +29.787 | −26.656 | 132.170 | Groepswinst hoger dan bedrijfsresultaat |
| Ahold Delhaize (EUR) | 2021 | 3.320 | −483 | −591 | 2.246 | Deelnemingen na belasting |
| | 2025 | 3.542 | −629 | −649 | 2.264 | |
| ASML (EUR) | 2021 | 7.043,9 | +154,5 | −1.063,8 | 6.134,6 | Deelnemingen na belasting |
| | 2025 | 12.054,0 | +321,4 | −2.162,4 | 10.213,0 | |
| TotalEnergies (USD) | 2021 | 23.817 | +2.136 | −9.587 | 16.366 | Geen winst vóór belasting in het verslag |
| | 2025 | 21.407 | +1.042 | −9.092 | 13.357 | |
| Disney (USD) | 2022 | 6.533 | −1.248 | −1.732 | 3.553 | Groepswinst uit voortgezette activiteiten |
| | 2025 | 13.013 | −1.010 | +1.428 | 13.431 | Belastingbate |
| | 2026 | 15.041 | −829 | −3.564 | 10.648 | 53 weken |
| Sligro (EUR) | 2021 | 25 | +1 | −6 | 20 | Kleine, afgeronde bedragen |
| | 2024 | 43 | −14 | −5 | 24 | |
| Micron (USD) | 2022 | 9.702 | −127 | −888 | 8.687 | |
| | 2023–2026 | bekend | open | −177 · −451 · −1.124 · −14.761 | open | Groepswinst open in de jaarcijfers |

Bij Shell over 2021–2025 is het saldo per jaar +7.546, +1.706, +1.890, −70 en +2.174
miljoen USD. Bij Alphabet is het +12.020, −3.514, +1.424, +7.425 en +29.787.

Niet beproefd: de tien jaar terug bij Amerikaanse ondernemingen, een jaar met twee
gemelde waarden na een herziening en een periode met twee valuta's. De regels daarvoor
staan onder [Afspraken](#afspraken).

## Acceptatietest eigenaar

1. Open Shell op **Verdienkracht**, vijf jaar. Onder de groeikaart staat de nieuwe kaart
   met 2021 naast 2025 en de acht bedragen uit de bronproef. Het bedrijfsresultaat heet
   afgeleid, het saldo berekend. De zin zegt dat de groepswinst daalde terwijl het
   bedrijfsresultaat steeg en noemt het lagere saldo als grootste oorzaak. Het saldo
   daalde met 5.372 miljoen USD en de belasting steeg met 2.438 miljoen USD.
2. Open Alphabet. De bedragen zijn die uit de bronproef. De zin zegt dat de groepswinst
   in dollars meer steeg dan het bedrijfsresultaat door het hogere saldo.
   Bij ASML noemt de zin de hogere belasting als reden dat de groepswinst in euro’s
   minder steeg dan het bedrijfsresultaat
   (1.098,6 miljoen EUR meer belasting tegenover 166,9 miljoen EUR meer saldo).
3. Open Ahold Delhaize en TotalEnergies. Beide tonen een volledige brug met de bedragen
   uit de bronproef. Onder **Herkomst** staat bij de winstbelasting van Ahold Delhaize
   over 2025 de post `ifrs-full:IncomeTaxExpenseContinuingOperations` met haar publicatie.
4. Open Disney. Over 2025 telt de belasting er 1.428 miljoen USD bij en heet zij een bate.
   Bij 2022 staat dat de groepswinst alleen de voortgezette activiteiten betreft. Bij 2026
   staat het voorbehoud voor 53 weken. De bedragen van beide jaren blijven zichtbaar.
   De vergelijking van 2022 met 2026 blijft open omdat 2026 de hele groep betreft.
5. Open Micron. Over 2022 staat de brug volledig. Over 2023–2026 staan bedrijfsresultaat
   en winstbelasting, en blijven groepswinst en saldo open met de bestaande reden. De
   vergelijking van begin- en eindjaar blijft open.
6. Open Sligro. De brug loopt van 2021 naar 2024 met de bedragen uit de bronproef.
7. Kies bij Shell tien jaar. In elk volledig jaar tellen bedrijfsresultaat, saldo en
   getoonde belasting met hun teken op tot de groepswinst. Bij een open saldo staat de
   reden. Controleer voor één jaar vóór 2021 met bekende belasting via **Herkomst** of
   periode, valuta en belastingbedrag overeenkomen met het verslag. Een last staat
   op de kaart als aftrek.
8. Open Bank of America. De kaart ontbreekt.
9. Kies bij Shell **Bespreek** op de nieuwe kaart en bekijk **Wat stuur ik mee?** zonder
   te verzenden. De acht bedragen staan er als tekst, met jaar, eenheid en status.
   De belasting over 2025 staat er als −11.637 miljoen USD.
10. De groeikaart van Shell verwijst naar de nieuwe kaart. De tegels en de overige kaarten
    van Shell, Ahold Delhaize en Netflix tonen dezelfde cijfers als vóór de uitgave. Ik heb
    nergens **Opnieuw ophalen** gekozen.

## Buiten deze stap

- De uitsplitsing van het saldo in rente, deelnemingen, overige baten en beëindigde
  activiteiten. De posten verschillen per verslag en vragen bewijs uit de rekenrelaties
  van elke publicatie. Bij Shell blijven zij zichtbaar in de herkomst van het
  bedrijfsresultaat.
- Winst vóór belasting als eigen jaarcijfer voor ondernemingen.
- De belastingdruk als percentage en een oordeel over de hoogte ervan.
- Een tegel, het kwaliteitsoordeel en **Vergelijk met…**.
- Banken en verzekeraars. Zij hebben een eigen resultaat vóór belasting.
- De weg van groepswinst naar winst voor aandeelhouders; die staat bij
  [Komt de groei bij mij als aandeelhouder aan?](../.archive/11-kapitaalallocatie/spec.md)
