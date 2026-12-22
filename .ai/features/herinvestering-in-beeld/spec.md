# Groei en herinvestering — het verschil in beeld

**Status:** accepted

## Resultaat

**Investeert dit bedrijf meer of minder dan vervanging vraagt, en hoe verloopt dat?**

De kaart **Groei en herinvestering** in Verdienkracht toont nu een tabel. Ik moet zelf
aftrekken om het patroon te zien, en "afgeleid uit tabel" staat er bij Ahold Delhaize twaalf keer.
Na deze stap zie ik het antwoord in één beeld.

1. **Titel.** Beantwoordt de grafiek voor minstens één getoond jaar de vraag
   "Investeert het bedrijf meer dan vervanging vraagt?", dan is dat de titel.
   Anders heet de kaart "Groei en herinvestering".
2. **Kerncijfer.** Bovenaan staat het gemiddelde verschil over de periode, met de twee
   gemiddelden waaruit het volgt. Bij Ahold Delhaize: **+338** miljoen EUR per jaar over
   2021–2025, 2.432 geïnvesteerd tegenover 2.094 geschatte vervangingsbehoefte.
3. **Twee lijnen met de ruimte ertussen.** De bruto kasinvesteringen en de geschatte
   vervangingsbehoefte staan als lijnen op dezelfde jaren. De band ertussen is het
   verschil. Het verschil valt het meest op; de bedragen bij de punten zijn lichter.
4. **Feit en schatting zien er anders uit.** De investering is een doorgetrokken lijn.
   De vervangingsbehoefte is een stippellijn met open punten. Erbij staat dat zij is
   geschat uit afschrijvingen, zodat ik weet waar de schatting op rust.
5. **Eerst wat vaststaat, dan het voorbehoud.** Onder het beeld staat het feit dat
   standhoudt: het bedrijf investeerde gemiddeld meer of minder dan het afschreef op
   dezelfde soorten activa. Daarna staat wat dat niet bewijst.

Alle getallen, statussen en redenen komen uit de opgeslagen analyse van
[stap 09](../.archive/09-groei-en-herinvestering/spec.md). Deze stap verandert geen
berekening en geen betekenis. De bouwer beslist welke bewerking de software nodig heeft.

## Weergave

Volg het [ontwerp van AIMM](../../../docs/ontwerp/design.md), vooral de
[grafieken](../../../docs/ontwerp/design.md#4-grafieken) en
[onzekerheid](../../../docs/ontwerp/design.md#6-onzekerheid). De
[schets voor Ahold Delhaize](../../../docs/ontwerp/herinvestering-in-beeld/ahold-5jaar.html)
toont de opbouw. Ze is naslag voor vorm en tekst, geen code om over te nemen.

**Waarom lijnen.** Het ontwerp gebruikt staven voor bedragen per jaar. Hier gaat de vraag
over de afstand tussen twee reeksen en haar verloop. Erwin koos op 22 december 2026 de
lijnen boven staven en boven een kleinere versie zonder waarden. Het ontwerp krijgt deze
vorm erbij als eigen regel in de tabel van de grafieken.

| Onderdeel | Inhoud |
|---|---|
| Verwijzing | `#herinvestering` blijft werken bij beide titels. |
| Kerncijfer | Het gemiddelde verschil met teken, eenheid, periode en "geschat". Daaronder de twee gemiddelden. |
| Investeringen | Doorgetrokken lijn in `--brand` met dichte punten. Het bedrag staat boven het punt. |
| Vervangingsbehoefte | Stippellijn in de tekstkleur met open punten. Het bedrag staat onder het punt. |
| Verschil | De band tussen de lijnen, met het verschil en zijn teken erin, vet en in `--text`. |
| Bedragen bij de punten | In `--text-2` en niet vet. Alleen het nieuwste jaar is vet en in `--text`. |
| Namen | Rechts van het nieuwste jaar, bij de eigen lijn. De analyse levert de naam. Eronder staat "gerapporteerd" of "geschat uit afschrijvingen". |
| Schaal | Begint de schaal niet op nul, dan staat de beginwaarde erbij. |
| Wat vaststaat | Eén zin met het gemiddelde verschil uit de analyse, bijvoorbeeld: "Over 2021–2025 investeerde het bedrijf gemiddeld 338 miljoen EUR per jaar meer dan het afschreef op dezelfde soorten activa." Zonder gemiddelde vervalt de zin. |
| Voorbehoud | Eén regel met **Let op**. Het voorbehoud van de analyse over immateriële activa hoort daarin zodra het geldt. |
| Status | Geldt één status voor alle jaren, dan staat zij één keer onder het beeld. Anders per reeks van jaren. |

De tabel vervalt, want elk bedrag staat in het beeld. **Bekijk bedragen** blijft gelijk,
met Herkomst per bedrag. De definitie van de vervangingsbehoefte en van het verschil
verhuist daarheen. De periodekeuze van 5 en 10 jaar blijft voor het hele scherm gelden.

## Wanneer het beeld onvolledig is

Ontbrekend is geen nul. Wat vaststaat, blijft staan.

| Situatie | Wat ik zie | Voorbeeld in de broncache |
|---|---|---|
| Vervangingsbehoefte ontbreekt in een jaar | Het punt van de investering staat er. De stippellijn en de band beginnen of stoppen. De reden staat onder het beeld. | Shell 2021, Ahold Delhaize 2020 |
| Vervangingsbehoefte ontbreekt in alle jaren | Alleen de lijn van de investeringen, zonder band en zonder kerncijfer. De reden staat erbij. | Netflix, Sligro, ASML |
| Alleen een grens bekend | Het punt van de vervangingsbehoefte heet "hoogstens", het verschil "minstens". Een negatieve ondergrens houdt het minteken en krijgt geen tekortarcering. De uitleg van de analyse blijft staan. | Disney |
| Geen gemiddelde | Op de plek van het kerncijfer staat "Ontbreekt" met de reden van de analyse. | Disney, Netflix |
| Geen enkel bedrag | Geen grafiek. De redenen per jaar staan als tekst. | Niet gezien bij de zes aandelen, zie proef in de Loop |
| Negatief verschil zonder grens | De band onder de stippellijn is gearceerd en het verschil krijgt een minteken. | Niet gezien bij de zes aandelen |
| Jaar telt niet mee in het gemiddelde | De regel "Telt niet mee in de gemiddelden" met de reden blijft staan. | Shell 2021 |
| Meer dan één valuta | De bedragen staan in tekst, niet op één schaal. | Niet gezien |

Bij tien jaar blijven alle punten en bedragen leesbaar. Op een telefoon verdwijnt geen
bedrag. De grafiek heeft een `aria-label` met alle jaren en waarden.

## Bronproef

De bedragen hieronder komen uit de gedeelde broncache op 22 december 2026. Voor Netflix,
Sligro en ASML geldt de actuele analyse uit de [bouwproef](implementation/report.md).
Bedragen in miljoenen. De herkomst per bedrag staat in **Bekijk bedragen**. Zie ook
[stap 09](../.archive/09-groei-en-herinvestering/spec.md#acceptatietest-eigenaar).

| Onderneming | Jaren | Bruto kasinvesteringen | Geschatte vervangingsbehoefte | Verschil | Gemiddeld |
|---|---|---|---|---|---|
| Ahold Delhaize · EUR | 2021–2025 | 2.371 · 2.490 · 2.434 · 2.299 · 2.564 | 1.873 · 2.133 · 2.133 · 2.144 · 2.186 | 498 · 357 · 301 · 155 · 378 | 2.432 · 2.094 · 338 over 2021–2025 |
| Ahold Delhaize · EUR | 2020 | 2.659 | open | open | telt niet mee |
| Shell · USD | 2021–2025 | 19.000 · 22.600 · 22.993 · 19.601 · 18.947 | open · 18.145 · 18.367 · 17.702 · 16.918 | open · 4.455 · 4.626 · 1.899 · 2.029 | 21.035 · 17.783 · 3.252 over 2022–2025 |
| Disney · USD | 2023–2026 | 4.969 · 5.412 · 8.024 · 8.698 | hoogstens 3.626 · 3.434 · 3.859 · 4.419 | minstens 1.343 · 1.978 · 4.165 · 4.279 | geen |
| Netflix · USD | 2021–2025 | minstens 525 · 408 · 349 · 440 · 688 | open | open | geen |
| Sligro · EUR | 2022–2024 | minstens 61 · 83 · 52 | open | open | geen |
| ASML · EUR | 2021–2025 | minstens 1.626 · minstens 2.212 · minstens 3.142 · 3.206 · 2.710 | open | open | geen |

Bij Ahold Delhaize en Shell is de status van vervangingsbehoefte en verschil in elk jaar
"afgeleid uit tabel".

## Acceptatietest eigenaar

Open **Verdienkracht** en ga naar `#herinvestering`. Bij Ahold Delhaize heet de kaart
**Investeert het bedrijf meer dan vervanging vraagt?**, bij Netflix, Sligro en ASML
**Groei en herinvestering**.

1. **Ahold Delhaize, 5 jaar.** Het kerncijfer is **+338** miljoen EUR per jaar over
   2021–2025, met 2.432 tegenover 2.094. De band toont +498, +357, +301, +155 en +378.
   Mijn oog valt eerst op die vijf verschillen. Bij de stippellijn staat "geschat uit
   afschrijvingen". Onder het beeld staat eerst wat vaststaat, dan **Let op**.
   "afgeleid uit tabel" staat één keer onder het beeld.
2. **Ahold Delhaize, 10 jaar.** 2020 toont alleen de investering van 2.659. De stippellijn
   begint in 2021. Het kerncijfer blijft +338 over 2021–2025.
3. **Shell, 5 jaar.** Het kerncijfer is **+3.252** miljoen USD per jaar over 2022–2025,
   met 21.035 tegenover 17.783. 2021 toont alleen 19.000, met de reden eronder.
4. **Disney.** Bij de punten staat "hoogstens", bij de band "minstens 4.165" voor 2025.
   Er is geen kerncijfer en geen zin over wat vaststaat, wel de reden.
5. **Netflix.** Ik zie één lijn met minstens 525 in 2021, gevolgd door 408, 349, 440 en 688.
   Er is geen band.
6. **Sligro en ASML.** Ik zie alleen de investeringslijn, bij Sligro van minstens 61 naar
   52 en bij ASML van minstens 1.626 naar 2.710. De grenzen uit de bronproef blijven
   zichtbaar. Ik zie geen band of gemiddeld verschil, wel waarom de overige bedragen open zijn.
7. Bekijk Ahold Delhaize op een telefoon en in donker. Elk bedrag en elk verschil staat er.

Vergelijk bij Ahold Delhaize en Shell elk bedrag met **Bekijk bedragen**. Controleer dat
de andere kaarten van Verdienkracht gelijk blijven.

**Proef in de Loop.** Vergelijk twee bedachte jaren met elk 700 aan investeringen.
Bij een geschatte vervangingsbehoefte van 740 zie ik **−40** in een gearceerde band
onder de stippellijn. Bij **hoogstens 740** zie ik **minstens −40** zonder arcering.
Controleer ook een periode waarin de analyse voor geen enkel jaar een bedrag levert.
Ik zie dan geen grafiek, wel per jaar waarom de bedragen open zijn.

## Buiten deze stap

- **Een maatstaf voor de omvang.** Of 338 veel is, blijkt pas tegenover de omzet of de
  investering zelf. Dat is een nieuwe uitkomst van de analyse. Zonder die maatstaf
  vergroot een schaal die niet op nul begint het verschil voor het oog.
- **Een andere naam voor de vervangingsbehoefte.** De analyse beslist over de naam.
  Deze stap voegt alleen toe waaruit zij is geschat.
- **De berekening.** Bedragen, grenzen, statussen en redenen blijven zoals stap 09 ze levert.
- **Banken en verzekeraars.** Hun weergave verandert niet.
