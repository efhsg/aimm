# Eerlijker vergelijken op Verdienkracht en Prijs

**Status:** accepted

## Resultaat

**Verandert mijn oordeel over kas, rendement of prijs als ik naar de losse jaren en de leeftijd van de winst kijk?**

Nu kan één getal bovenaan een ander beeld geven dan de cijfers eronder. Na deze stap zie ik dat meteen.
Alle cijfers komen uit de jaarverslagen en koersen die AIMM al heeft opgeslagen. Er is geen nieuwe bron nodig.

| Nu bij Ahold Delhaize, vijf jaar | Na deze stap |
|---|---|
| Koers / winst staat in de tegel alleen naast de historie op de winst van het jaar zelf, met 13,8 in het midden | Ik zie ook de historie op de winst van het jaar ervoor, met 16,2 in het midden. 14,5 ligt boven het ene midden en onder het andere |
| "92,9% · Minder kas dan winst" | Daaronder staat: "Per jaar: minder kas in 2021–2022, meer kas in 2023–2025" |
| De daling van het rendement komt voor "262,5% uit de lagere marge en −162,5% uit de hogere omloop" | De lagere marge kostte 1,5 procentpunt, de hogere omloop leverde 0,9 op. Samen is dat −0,6 |
| De ene kaart zegt "Minder kas dan winst", de volgende "Meer kas dan winst" met "kas is 292,3% van de winst" | De tweede kaart zegt "Meer operationele kas dan winst", vóór investeringen, leases en rente, zonder percentage |

De vragen komen uit een gesprek met de fundamentele belegger over Ahold Delhaize op 25 december 2026.
De [schets](../../../docs/ontwerp/eerlijker-vergelijken/ahold-5jaar.html) toont een voorstel voor de vier onderdelen.
Volg verder het [ontwerp van AIMM](../../../docs/ontwerp/design.md). De bouwer werkt dat ontwerp bij.

## Wat ik zie

**Koers / winst naast beide reeksen.** De brede tegel op **Prijs** toont op één schaal twee rijen: de historie op de
winst van het jaar zelf en die op de winst van het jaar ervoor. Elke rij heeft haar laagste, middelste en hoogste waarde.
Elk punt staat in beide rijen op dezelfde plek. Eén zin legt uit hoe oud de winst in elke reeks was.
AIMM kiest geen reeks, zoals in [07c](../.archive/07c-actualiteit-van-de-winst/spec.md) is vastgelegd.
Heeft één reeks minder dan drie jaren, dan staat alleen de andere er, met de reden.

**Kas per jaar naast het totaal.** De regel "Per jaar" staat in de tegel **Kas na leases en rente / groepswinst** en
bij het kerncijfer van de kaart **Wordt de winst ook kas?** Zij noemt per oordeel de jaren.

- De regel verschijnt als een meegeteld jaar een vast oordeel heeft dat afwijkt van het oordeel over het totaal.
  Zegt elk jaar hetzelfde als het totaal, dan ontbreekt de regel.
  Is het totaal open, dan verschijnt de regel zodra een meegeteld jaar een vast oordeel heeft.
- Alleen jaren die in het totaal meetellen, staan erin. Een jaar met een open conclusie telt niet als meer of minder.
  De tegel noemt dat jaar al als open; de kaart noemt het ook.
- De periode wordt niet in zelfgekozen delen geknipt en er komt geen nieuw percentage.

**Bijdrage in procentpunten.** De kaart over het rendement toont wat marge en omloop elk bijdroegen, met teken, en
de verandering van het rendement als som. Werken ze tegen elkaar in, dan geldt dezelfde vorm als wanneer ze dezelfde
kant op werken. De verdeling zelf blijft gelijk: het bestaande aandeel maal de verandering van het rendement.
Sluiten de afgeronde getallen niet op elkaar aan, dan staat dat erbij. Blijft de bijdrage nu open, dan blijft zij open met dezelfde reden.

**Eén naam per soort kas.** De kaart **Waardoor verschilt de kas van de winst?** noemt haar uitkomst "Meer operationele
kas dan winst", "Minder operationele kas dan winst" of "Evenveel operationele kas als winst". Erbij staat dat
investeringen, leases en rente er nog niet af zijn, voor zover de onderneming die buiten de operationele kasstroom boekt.
De verhouding in procenten vervalt. De bedragen en posten blijven gelijk.

Het cijferpakket en de opdracht voor een specialist bevatten dezelfde vier uitkomsten als tekst.

## Wat gelijk blijft

Analyse berekent en bewaart de uitkomst, Rapportage toont haar, volgens de [architectuur](../../../CLAUDE.md#architectuur).
Beide reeksen van koers / winst en het oordeel over kas per jaar zijn er al. Jaarcijfers, koersen, percentages van
marge, rendement en kas, statussen en redenen veranderen niet. Er zijn geen regels per onderneming.

## Bronproef

Op 25 december 2026 zijn de leveringen in de gedeelde broncache doorgerekend met de code op `bfbf684`,
voor 16 reguliere ondernemingen over vijf jaar.

**Kas.** Bij vijf ondernemingen wijkt minstens één jaar af van het totaal.

| Onderneming | Totaal | Meer kas | Minder kas | Open |
|---|---|---|---|---|
| Ahold Delhaize | 92,9% · minder | 2023–2025 | 2021–2022 | — |
| Disney | 102,1% · meer | 2023–2024 | 2025–2026 | — |
| Shell | 105,0% · meer | 2023–2024 | 2022 | 2021 en 2025 |
| Netflix | 84,2% · minder | 2023 | 2022 en 2024–2025 | — |
| Walmart | 73,6% · minder | 2023 | 2022 en 2024–2026 | — |

Disney laat zien waarom dit telt: het totaal zegt "meer", terwijl de laatste twee jaren "minder" zeggen.
Bij Air Liquide zegt elk jaar "minder", net als het totaal van 75,5%. Daar ontbreekt de regel.
Bij Shell over tien jaar is het totaal open, terwijl 2022 "minder" zegt en 2023–2024 "meer". Daar verschijnt de regel wel.

**Rendement.** Bij tien ondernemingen is de bijdrage bekend. Bij vijf daarvan werken marge en omloop tegen elkaar in.

| Onderneming | Rendement | Marge | Omloop | Nu |
|---|---|---:|---:|---|
| Ahold Delhaize 2021 → 2025 | 11,18% → 10,61% | −1,47 | +0,91 | 262,5% en −162,5% |
| Walmart 2022 → 2026 | 16,35% → 17,47% | −1,35 | +2,47 | −120,4% en 220,4% |
| UnitedHealth 2021 → 2025 | 18,53% → 9,75% | −9,25 | +0,47 | 105,3% en −5,3% |
| Netflix 2021 → 2025 | 18,34% → 30,46% | +8,28 | +3,85 | 68,2% en 31,8% |

De andere twee zijn Iberdrola en ASML. Bij Walmart over tien jaar staat er nu −478,9% en 578,9%, voor een stijging van 0,41 procentpunt.

**Twee soorten kas.** Bij zes ondernemingen zegt het totaal na leases en rente "minder", terwijl de operationele kas
boven de winst ligt: Ahold Delhaize, Air Liquide, Alphabet, Iberdrola, Philip Morris en Walmart. Zij krijgen nu twee tegengestelde koppen.

**Prijs.** Voor Ahold Delhaize volgen de middens uit het cijferpakket van 24 december 2026. Koers / winst aan het
boekjaareinde 2021–2025 was op de winst van het jaar zelf 13,9 · 10,6 · 13,4 · 16,6 · 13,8 en op die van het jaar ervoor
23,2 · 12,4 · 10,2 · 16,2 · 18,3. De middens van Shell komen uit 07c. De prijzen van andere ondernemingen zijn niet
beproefd: zij staan in de database, niet in de broncache.

## Acceptatietest eigenaar

1. **Ahold Delhaize, Prijs.** De tegel koers / winst toont 13,8 en 16,2 als midden van de twee reeksen over 2021–2025.
   De punten liggen in beide rijen op dezelfde plek. Beide middens komen overeen met de kaart
   **Is deze prijs hoog voor dit bedrijf?**
2. **Ahold Delhaize, Verdienkracht, vijf jaar.** Bij 92,9% staat "minder kas in 2021–2022, meer kas in 2023–2025".
   Marge en omloop dragen −1,5 en +0,9 procentpunt bij, samen −0,6. De kaart eronder zegt "Meer operationele kas dan winst"
   met +20.563 en zonder 292,3%.
3. **Disney, vijf jaar.** Bij "Meer kas dan winst" zie ik dat 2025 en 2026 minder kas dan winst hadden.
4. **Shell.** Bij Prijs zie ik 11,9 en 11,0 als middens over 2022–2025. Bij kas staan 2021 en 2025 als open,
   niet als meer of minder.
5. **Netflix, vijf jaar.** Marge en omloop dragen +8,3 en +3,9 procentpunt bij aan +12,1. Dat de afgeronde getallen 0,1 verschillen, staat erbij.
6. Open het cijferpakket van Ahold Delhaize. De uitkomsten uit 1 en 2 staan in de tekst.
7. Bekijk Prijs op een telefoon. Beide reeksen en hun middens blijven leesbaar.

## Buiten deze stap

- **De zin onder herinvestering.** "Wat vaststaat" vergelijkt de investeringen met de afschrijvingen, niet met de geschatte
  vervangingsbehoefte. [Herinvestering in beeld](../.archive/herinvestering-in-beeld/spec.md) legt dat zo vast.
- **Schuld, rentelast en rentedekking.** Dat is stap 10 op de [roadmap](../../../docs/roadmap.md).
- **Een margeverklaring als eigen kaart.** De kosten per 100 omzet staan er al. Kostprijs en brutowinst zijn bij 5 van de 16 ondernemingen bruikbaar.
- **Een oordeel over de prijs** of een winst die bij het midden hoort. Dat raakt stap 13 en 14.
- **Banken en verzekeraars.** Zij hebben deze kaarten niet.
