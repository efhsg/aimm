# Stap 07c — Hoe actueel is de winst?

**Status:** accepted

## Resultaat

**Hoe oud is de winst onder koers / winst, en houdt de vergelijking met eerdere jaren dan stand?**

[Stap 07b](../07b-prijs-in-perspectief/spec.md) zet koers / winst op de laatste slotkoers naast
die aan het eind van eerdere boekjaren. Die vergelijking is scheef. Nu deel ik de koers door
een winst die al meer dan een jaar oud kan zijn. Aan het eind van een boekjaar deel ik door de winst
van dat jaar zelf. Na deze stap zie ik op **Prijs** twee dingen.

1. **De leeftijd van de winst.** Bij koers / winst staat hoeveel maanden geleden de
   winstperiode eindigde. Bij Shell Amsterdam is dat op 21 december 2026 elf maanden.
2. **De vergelijking naar leeftijd.** Bij elk boekjaareinde zie ik koers / winst op de winst
   van het jaar ervoor en op die van het jaar zelf. Ik zie hoe de uitkomst met de nieuwe
   jaarwinst verschoof en kan nagaan of de winst nu ongeveer even oud is als toen in
   een van beide reeksen.

Bij Shell betaal ik 15,9 keer de winst over 2025. Op de winst van het jaar ervoor was dat
aan het eind van 2022–2025 achtereenvolgens 11,0 · 5,8 · 11,0 · 14,6. Met de winst van het
jaar zelf bleek het 5,0 · 11,5 · 12,4 · 12,3. Twee conclusies kan ik nu trekken.

- **Wat standhoudt.** Ook bij vergelijkbare leeftijd (elf maanden tegenover ongeveer twaalf)
  ligt 15,9 boven alle vier de waarden.
- **Wat begrensd is.** Eind 2022 stond er 11,0 en bleek het 5,0. Een jaar later was het
  andersom: 5,8 werd 11,5. De laatste koers / winst kan dus even sterk verschuiven
  zodra de winst over 2026 bekend is.

Er komt geen oordeel en geen kleur bij. Of de prijs goedkoop of duur is, beoordeel ik bij stap 14.
De bouwer beslist welke bewerking de software nodig heeft.

## Uitgangspunt

Deze stap gebruikt alleen wat 07, 07a en 07b al bewaren: de slotkoers en wisselkoers per
boekjaareinde, de winst per aandeel per boekjaar en de aandelenbasis. Er komt geen bron,
geen opvraag en geen nieuw begrip bij. De tegels en de punten van 07b houden hun waarde.

De werkelijke winst sinds het jaarverslag is een andere vraag. Die beantwoordt
[stap 07d](../../07d-winst-sinds-het-jaarverslag/spec.md) waar een XBRL-bron bestaat.

## Weergave

Het [ontwerp voor Prijs na 07c–07g](../../../../docs/ontwerp/prijs-07c-07g/design.md) toont deze stap
in de [schets voor Shell](../../../../docs/ontwerp/prijs-07c-07g/shell.html), samen met de andere stappen.
Erwin koos daarin op 23 december 2026 de brede tegel voor koers / winst. De tekst hieronder volgt die keuze.

Volg het [ontwerp van AIMM](../../../../docs/ontwerp/design.md), vooral
[Prijs](../../../../docs/ontwerp/design.md#prijs), de [grafieken](../../../../docs/ontwerp/design.md#4-grafieken)
en [onzekerheid](../../../../docs/ontwerp/design.md#6-onzekerheid). De bouwer werkt dat ontwerp bij.

**Tegel koers / winst.** Dit is de brede tegel van het ontwerp. Deze stap brengt de schaal:
zij begint bij nul en draagt de band van koers / winst aan het eind van eerdere boekjaren, op
de winst van het jaar zelf, met een streeplijn voor het midden. De tegel vermeldt
"Band op de winst van het jaar zelf". Bij Shell loopt de band van
5,0 tot 12,4 met 11,9 in het midden. Op de schaal staat het punt van de jaarwinst met zijn
waarde erboven en eronder de winst en haar leeftijd: "jaarwinst 2025" en "11 maanden oud".
Er is geen groot getal. Onder de naam staat de dag van de gebruikte koers: "koers van 21 december 2026".
De bedragen van koers en winst per aandeel staan onder **Bekijk bedragen**. De statusregel noemt de reden voor een
eerdere dag of een ontbrekend jaarverslag alleen als 07 die geeft, zoals bij Sligro: "2025 ontbreekt in de jaarcijfers".

Bij verlies of nul winst in het laatste boekjaar ontbreekt het punt. De tegel meldt dan "Niet zinvol" met
het bedrag per aandeel en het boekjaar, zoals 07. De band van eerdere boekjaren blijft staan.

**Kaart "Is deze prijs hoog voor dit bedrijf?"** Elk boekjaar heeft twee punten met hun waarde,
verbonden door een lijn: een open punt voor de winst van het jaar ervoor en een dicht punt
voor de winst van het jaar zelf. Een pijl wijst van het open naar het dichte punt als daar
ruimte voor is. De legenda noemt beide punten en de pijl in woorden en legt uit hoe oud de
winst bij het boekjaareinde was. Bij het open punt was de winst ongeveer twaalf maanden oud,
bij het dichte punt was het boekjaar net afgelopen.

Het laatste punt is in de kaart open, net als de winst van het jaar ervoor. Die vorm
duidt de laatst bekende jaarwinst aan en zegt niets over haar leeftijd. In de tegel is
dit punt dicht, zoals in het ontwerp. Op de kaart houdt het de datum van zijn slotkoers
als kop, zoals "21 dec 2026", en krijgt het de leeftijd van zijn winst erbij.
Het woord "vandaag" komt niet terug: de slotkoers kan van een eerdere dag zijn. Onder de grafiek staat één zin, zoals:

> Aan het eind van de boekjaren 2022–2025 lag koers / winst op de winst van het jaar ervoor
> tussen 5,8 en 14,6, met ongeveer 11,0 in het midden; op de winst van het jaar zelf tussen 5,0 en 12,4, met ongeveer 11,9.

De laatste koers / winst en haar leeftijd staan in de brede tegel en niet nog eens in de zin.
De zin kiest geen van beide reeksen. Is de laatste winst door een ontbrekend jaarverslag
ouder dan in beide reeksen, dan staat dat bij de leeftijd op de kaart.

**Bekijk bedragen** toont per boekjaar ook de gebruikte winst van het jaar ervoor met haar
herkomst, en de uitkomst. Op een telefoon houdt elk jaar beide waarden.

## Methode

**Leeftijd.** Tel de hele maanden tussen het einde van de winstperiode en de rekendatum
van koers / winst. Rond naar beneden af.

**Koers / winst op de winst van het jaar ervoor.** Deel de slotkoers van 07b aan het eind
van boekjaar *t* door de verwaterde winst per aandeel over boekjaar *t − 1*. Gebruik dezelfde
koers, wisselkoers en dag als 07b voor dat boekjaareinde. Kies de winst over *t − 1* volgens
de regels van 07b: het bedrag uit het jaarverslag over dat jaar en anders het vergelijkende
cijfer uit het volgende verslag. Breng koers en winst op dezelfde aandelenbasis
zoals in 07b. Reken voor deze reeks ook om als een splitsing al in de koers zit en nog
niet in de gekozen winst per aandeel.

**Laagste, middelste en hoogste.** Bepaal ze voor deze reeks zoals 07b dat voor de andere
doet: de mediaan, vanaf drie jaren.

**Geen grens.** AIMM kiest niet bij welke leeftijd welke reeks geldt. Beide blijven staan.

**Plaats.** Volg de [architectuur](../../../../CLAUDE.md#architectuur). Analyse rekent en bewaart
de uitkomst bij Prijs, Rapportage toont. Openen haalt niets op en verandert Verdienkracht niet.

## Wanneer een uitkomst open blijft

| Situatie | Wat ik zie |
|---|---|
| Verlies of nul winst in het jaar ervoor | "verlies" met het bedrag, zonder open punt. Het dichte punt blijft staan |
| Winst van het jaar ervoor ontbreekt | Dat punt open met de reden. De andere jaren blijven staan |
| Aandelenbasis van koers en winst van het jaar ervoor onzeker | Alleen dat punt open, met de reden uit 07b |
| Verlies, nul winst of een onbruikbare winst in het jaar zelf | Alleen het dichte punt vervalt, met de reden uit 07b. Het open punt blijft staan en telt mee in zijn reeks |
| Koers, wisselkoers of notering aan het boekjaareinde ontbreekt | Beide punten open met de reden uit 07b |
| Minder dan drie jaren op de winst van het jaar ervoor | De punten blijven staan, zonder laagste, middelste en hoogste |
| Verlies of nul winst in het laatste boekjaar | "Niet zinvol" met het bedrag en het boekjaar. De band en de historie blijven staan |
| De laatste koers / winst is open door ontbrekende gegevens | De leeftijd vervalt. De datum van de slotkoers staat bij de reden. De historie blijft staan |
| Banken en verzekeraars | De melding van 07 |

## Bronproef

Gedaan op 22 december 2026 met de bedragen die **Prijs** per boekjaar toont onder
**Bekijk bedragen**, bij Shell, Ahold Delhaize, Sligro en Netflix.

**Shell Amsterdam.** Reken het eind van 2025 na: 31,475 EUR × 1,17566 / 2,53 USD = 14,6.
De winst over 2024 is 2,53 USD. Met de winst over 2025 (3,00 USD) is het 12,3.

**De verschuiving is groot bij wisselende winst.** Sligro stond eind 2023 op 18,2 keer de winst
over 2022. Met de winst over 2023 van 0,14 EUR bleek het 113,3. Eind 2024 was het omgekeerd:
79,6 werd 20,6. Bij Ahold Delhaize is het verschil kleiner: 16,2 tegenover 16,6 eind 2024.

**De oudste winst uit het vergelijkende cijfer.** Het jaarverslag van Ahold Delhaize over 2021
geeft voor 2020 een verwaterde winst van 1,30 EUR
([filings.xbrl.org](https://filings.xbrl.org/724500C9GNBV20UYRX36/2022-01-02/ESEF/NL/0/aholddelhaize-2022-01-02-en.json),
`ifrs-full:DilutedEarningsLossPerShare`). Daarmee is eind 2021: 30,135 / 1,30 = 23,2.
Netflix meldt over 2020 een winst van 6,08 USD in het
[10-K over 2021](https://data.sec.gov/api/xbrl/companyconcept/CIK0001065280/us-gaap/EarningsPerShareDiluted.json).

**Splitsing.** Netflix splitste in 2025 tien voor één. Eind 2025 is de koers 93,76 USD en de
winst over 2024 19,83 USD op de oude basis. Op dezelfde basis is dat 937,60 / 19,83 = 47,3.

**De winst liep werkelijk op.** Shells halfjaarbericht over 2026 meldt 2,91 USD winst per aandeel
tegenover 1,39 USD een jaar eerder. Dat bevestigt dat een oude winst het beeld kan vertekenen.
De cijfers zelf horen bij [07d](../../07d-winst-sinds-het-jaarverslag/spec.md).

## Acceptatietest eigenaar

Open in **Mijn aandelen** de vier aandelen uit 07 en kies **Prijs**. De laatste koers / winst en de
leeftijd gelden bij de slotkoersen van 21 december 2026. Toont het scherm een latere datum, dan kunnen beide
afwijken. De waarden per boekjaar veranderen
niet door een nieuwere koers.

| Aandeel | Winst en leeftijd | Koers / winst op 21 december 2026 | Op de winst van het jaar ervoor | Laagste · midden · hoogste | Op de winst van het jaar zelf (07b) |
|---|---|---:|---|---|---|
| Shell · Amsterdam | 2025 · 11 maanden | 15,9 | 2022–2025: 11,0 · 5,8 · 11,0 · 14,6 | 5,8 · ≈ 11,0 · 14,6 | 5,0 · 11,5 · 12,4 · 12,3 |
| Ahold Delhaize · Amsterdam | 2025 · 11 maanden | 14,3 | 2021–2025: 23,2 · 12,4 · 10,2 · 16,2 · 18,3 | 10,2 · 16,2 · 23,2 | 13,9 · 10,6 · 13,4 · 16,6 · 13,8 |
| Sligro · Amsterdam | 2024 · 23 maanden | 16,9 | 2020: 22,6 · 2021: verlies · 2022–2024: 36,1 · 18,2 · 79,6 | 18,2 · ≈ 29,3 · 79,6 | 47,3 · 18,7 · 113,3 · 20,6 |
| Netflix · VS | 2025 · 11 maanden | 24,9 | 2021–2025: 99,1 · 26,2 · 48,9 · 74,1 · 47,3 | 26,2 · 48,9 · 99,1 | 53,6 · 29,6 · 40,5 · 44,9 · 37,1 |

1. **Shell.** De brede tegel noemt 15,9 en de leeftijd van elf maanden. De ene zin onder de
   grafiek noemt beide reeksen. Ik zie dat 15,9 boven beide reeksen ligt.
   De pijl bij 2022 wijst omlaag, die bij 2023 omhoog. Bij 2022 zie ik 11,0 en 5,0
   en begrijp ik dat de winst over 2022 het getal halveerde.
2. **Sligro.** De leeftijd is 23 maanden en de statusregel noemt dat 2025 ontbreekt.
   De kaart vermeldt dat de winst ouder is dan in beide reeksen. Zo zie ik dat 16,9
   wel onder beide reeksen ligt, maar dat een vergelijking bij gelijke leeftijd ontbreekt.
   Bij 2021 staat "verlies" met −1,58 EUR in plaats van een open punt.
3. **Netflix.** Bij 2025 staat 47,3 naast 37,1. In **Bekijk bedragen** zie ik de omrekening
   voor de splitsing van tien voor één.
4. **Disney.** Het boekjaar loopt tot eind september. De leeftijd is hooguit drie maanden.
5. **Ahold Delhaize.** De tegel noemt de winst van het jaar zelf als basis van de band.
   Op 21 december 2026 ligt 14,3 boven het midden van die band (13,8) en onder het
   midden op de winst van het jaar ervoor (16,2). Aan de legenda zie ik waarom die
   tweede vergelijking beter past bij elf maanden.
6. Bekijk Prijs op een telefoon. Elk jaar houdt beide waarden en zijn winst per aandeel.

Controleer dat Verdienkracht, de andere tegels en de punten van 07b gelijk blijven.

## Buiten deze stap

- De winst sinds het jaarverslag. Dat is [stap 07d](../../07d-winst-sinds-het-jaarverslag/spec.md).
- Koers / winst op elke dag van de koersgrafiek.
- Verwachte winst van analisten of van het bedrijf.
- Een oordeel of grens voor "te oud".
- Banken en verzekeraars.
