# 07k · Koers over een ISIN-wissel

**Status:** accepted · na [07j](../07j-volgde-de-koers-de-winst/spec.md) op de [roadmap](../../../../docs/roadmap.md)

## Resultaat

**Zie ik de koers over de volle periode, ook als het aandeel tussendoor een nieuwe ISIN kreeg?**

Bij Shell in Amsterdam begint de koerslijn nu op 31 januari 2022. Die dag kreeg het aandeel de ISIN
`GB00BP6MXD84`. **10 jaar**, **5 jaar** en **Alles** tonen daardoor dezelfde korte lijn, met de regel
"Kortere reeks". Na deze stap loopt de lijn door over de wissel en beginnen 10 en 5 jaar op hun eigen dag.

De lijn loopt alleen door als de verwaterde winst per aandeel over de gedeelde boekjaren dezelfde
aandeleneenheid ondersteunt en een bron voor elke oude soort uitdrukkelijk bevestigt dat elk oud aandeel
één nieuw aandeel werd. Ontbreekt die bevestiging of herkent AIMM haar niet, dan blijft de lijn
afgekapt en noemt de kaart de reden.

Vergelijk een jaarverslag dat aantoonbaar vóór de wisseldag bekend was met het eerste verslag met een gedeeld
boekjaar waarvan vaststaat dat de jaarrekening de wissel kon verwerken. Dat blijkt bijvoorbeeld uit een
boekjaareinde op of na de wisseldag, goedkeuring voor publicatie na de wissel of een beschrijving van de
voltooide wissel in de jaarrekening. Een latere registerdag alleen volstaat niet. Ontbreekt zo'n verslag,
dan blijft de lijn afgekapt.

Bij een gewone splitsing of samenvoeging worden vergelijkende bedragen aangepast
([IAS 33.64][ias] en ASC 260-10-55-12). Gebruik voor afronding en kleine herzieningen de grenzen van de
[historie](../../../../backend/aimm/normalisatie/historie.py). De bedragen samen moeten een andere verhouding
buiten die marge uitsluiten. Twee keer 0,01 volstaat dus niet. Melden de splitsingshistorie of de verslagen
een andere verhouding, dan blijft de lijn ook bij exact gelijke bedragen afgekapt.
Bij een gelijktijdige uitkering die de transactie tot een inkoop tegen reële waarde maakt,
kan de eerdere winst per aandeel gelijk blijven ([IAS 33.29][ias]).

[ias]: https://www.ifrs.org/content/dam/ifrs/publications/pdf-standards/english/2023/issued/part-a/ias-33-earnings-per-share.pdf?bypass=on

De regel geldt voor elke onderneming en elke wissel apart. Er is geen lijst per aandeel.
De bouwer beslist welke bewerking de software nodig heeft.
Beide beschrijvingen van 07k op de [roadmap](../../../../docs/roadmap.md) vereisen ook bij gelijke winst
per aandeel een aantoonbare omruil van één op één.

## Toegestane afwijking

Bij Shell staat het gebruikte XBRL-jaarverslag van vóór de wissel bij de SEC: de 20-F over 2020, ingediend op
11 maart 2021. Het oudste ESEF-verslag, over 2021, staat pas sinds 15 maart 2022 in het register.
De [architectuur](../../../../CLAUDE.md#architectuur) noemt ESEF/XBRL voor Europese verslaggeving.
Erwin heeft op 26 december 2026 toegestaan dat deze stap de 20-F gebruikt als tweede XBRL-publicatie van dezelfde
IFRS-jaarrekening. Het akkoord geldt alleen voor het bewijs van de aandeleneenheid. De getoonde jaarcijfers
blijven uit ESEF komen.

## Bronproef

Bronnen op 26 december 2026 zijn ESMA FIRDS, het ESEF-register (filings.xbrl.org) en de SEC.
Het bedrag is de verwaterde winst per aandeel, het begrip dat de kaart al toont. Een rechtstreeks gemeld
standaardbedrag gaat voor; er is hier geen afleiding nodig.

| | Shell (Amsterdam) | Atos (Parijs) |
|---|---|---|
| Nieuwe ISIN | `GB00BP6MXD84`, eerste handelsdag 31 januari 2022 | `FR001400X2S4`, eerste handelsdag 24 april 2025 |
| Eerdere ISIN op deze beurs | `GB00B03MLX29` (A) en `GB00B03MM408` (B), van [20 juli 2005][start] tot en met 28 januari 2022 | `FR0000051732`, tot en met 23 april 2025 |
| Verslag vóór de wissel | 20-F over 2020, SEC, 11 maart 2021: 2020 −2,78 USD, 2019 1,95 USD | ESEF over 2024, register 15 april 2025: 2024 0,031 EUR |
| Eerste verslag erna | ESEF over 2021, [goedgekeurd op 9 maart 2022][shell], register 15 maart 2022: 2020 −2,78 USD, 2019 1,95 USD | ESEF over 2025, register 18 maart 2026: 2024 311,72 EUR |
| Slotkoers rond de wissel | 22,795 EUR en 22,57 EUR | 0,0035 EUR en 34,60 EUR |
| Uitkomst | de lijn loopt door | de lijn blijft afgekapt |

Atos voegde 10.000 aandelen samen tot één. Het vergelijkende bedrag is daarop aangepast.

Shells ESEF-jaarverslag over 2021 vermeldt dat op 29 januari 2022 elk A- of B-aandeel één gewoon
aandeel werd (“each A share and each B share into one ordinary share”). De twee soorten gingen dus
samen zonder dat het aantal aandelen per houder veranderde.

De [noteringsmededeling][start] bevestigt 20 juli 2005 voor beide soorten in Amsterdam (XAMS).
De vergelijkbaarheid met koersen vóór die dag staat niet vast. ESMA FIRDS gaf op 26 december 2026
voor zowel `GB00B03MLX29` als `GB00B03MM408` op XAMS 20 juli 2005 als eerste en 28 januari 2022 als laatste handelsdag. De opgeslagen SEC-indieningen van Shell
(CIK 1306965) verwijzen naar het [archief over 2004–2014][archief] waarin de mededeling valt.

ASML laat zien waarom gelijke bedragen alleen niet volstaan. De [20-F over 2011][asml11] bevat al XBRL
(14 februari 2012). Beide verslagen, over 2011 en [2012][asml12], melden over 2011 een verwaterde winst
van 3,42 EUR per aandeel. Toch gingen 100 aandelen over in 77 met een kapitaalteruggave van 9,18 EUR per
aandeel. De lijn blijft beginnen op de [ex-dag van 26 november 2012][asml]. Bij Ahold Delhaize blijft
18 juli 2016 de grens.

[start]: https://www.sec.gov/Archives/edgar/data/1306965/000115697305001195/u49097e425.htm
[archief]: https://data.sec.gov/submissions/CIK0001306965-submissions-001.json
[shell]: https://www.shell.com/investors/results-and-reporting/annual-report-archive/_jcr_content/root/main/section_812377294/tabs/tab_338953895/text.multi.stream/1742905417223/ddb70e54fdb262fa1e81db12f2d92233672f779d/shell-annual-report-2021.pdf#page=236
[asml11]: https://www.sec.gov/Archives/edgar/data/937966/000119312512058548/0001193125-12-058548-index.htm
[asml12]: https://www.sec.gov/Archives/edgar/data/937966/000119312513053249/d347771d20f.htm
[asml]: https://www.sec.gov/Archives/edgar/data/937966/000119312512470856/d439738dex991.htm

## Weergave

Volg het [ontwerp van AIMM](../../../../docs/ontwerp/design.md), in het bijzonder
[de kaart Volgde de koers de winst](../../../../docs/ontwerp/design.md#de-kaart-volgde-de-koers-de-winst).
Er komt geen nieuw beeld bij. Alleen de regel onder de grafiek verandert.

Bij Shell vervangt deze tekst de regel "De lijn begint op 31 januari 2022: …":

> De lijn loopt door over de ISIN-wissel van 31 januari 2022. Het jaarverslag over 2020, ingediend bij de SEC op
> 11 maart 2021, en het jaarverslag over 2021, goedgekeurd op 9 maart 2022, melden over 2020 dezelfde
> verwaterde winst per aandeel: −2,78 USD. Volgens het verslag over 2021 werd elk A- of B-aandeel één gewoon aandeel.
> Tot en met 28 januari 2022 handelde het aandeel op deze beurs onder ISIN GB00B03MLX29 en GB00B03MM408.

Bij Atos staat er:

> De lijn begint op 24 april 2025: die dag kreeg het aandeel een nieuwe ISIN. Het jaarverslag over 2025 meldt over
> 2024 een andere verwaterde winst per aandeel (311,72 EUR) dan het verslag over 2024 (0,031 EUR). Oudere koersen
> zijn daarom niet vergelijkbaar en tellen niet mee.

Ontbreekt een van beide verslagen, dan blijft de bestaande regel staan. Beide verslagen zijn via
**Bekijk bedragen** te herleiden tot hun publicatie.

## Grenzen

- **Elke kaart volgt dezelfde beslissing.** De normalisatie beslist één keer waar de koersreeks begint. Bij Shell
  verdwijnt daardoor ook op "Is deze prijs hoog voor dit bedrijf?" de reden "De huidige notering begon op
  31 januari 2022, na het einde van dit boekjaar". Het bouwverslag noemt elk getal dat hierdoor verandert.
- **Een eerdere wissel blijft een grens.** Onder **Alles** begint de lijn bij de eerstvolgende wissel zonder bewijs,
  met haar reden. Ook als de wissel zelf bewezen is, tellen alleen koersen mee vanaf de eerste aantoonbare
  handelsdag van de eerdere notering op deze beurs. Ontbreekt zo’n begindag, dan blijft de wissel de grens.
  De bestaande [controles op de koersreeks](../../../../backend/aimm/normalisatie/koersreeks.py) blijven gelden.
- **Twee soorten in één ISIN.** Bij Shell gingen A en B op in één ISIN. Het bewijs geldt alleen als de winst per
  aandeel voor alle gewone aandelen samen is gemeld. Meldt een onderneming winst per soort, dan blijft de lijn
  afgekapt. Het bouwverslag noemt van welke eerdere ISIN de geleverde koersen zijn, of dat de bron dat niet zegt.
- **De winst blijft bij Shell beginnen op 15 maart 2022.** Winst per aandeel en koers / winst blijven bij 10 en
  5 jaar open, met de bestaande reden. De koersverandering staat er wel.
- **Onzeker is afgekapt.** Een fout in het bewijs maakt de lijn korter, nooit langer.

## Acceptatietest eigenaar

Open **Prijs** bij Shell Amsterdam. De getallen gelden bij de laatste slotkoers van 24 december 2026 (45,81 EUR)
en de koersen die EODHD op 26 december 2026 leverde; bij een latere koers schuiven begin en percentage mee.

1. **10 jaar.** De lijn begint op 27 december 2016 bij 26,04 EUR. De koers staat op +75,9%.
   De regel "Kortere reeks" is weg.
2. **5 jaar.** De lijn begint op 24 december 2021 en verschilt van 10 jaar.
3. **De wissel.** Op 28 en 31 januari 2022 loopt de lijn door, van 22,795 naar 22,57 EUR volgens de bron. De tekst onder de grafiek
   is die uit [Weergave](#weergave).
4. **Winst.** Winst per aandeel en koers / winst zijn bij 10 en 5 jaar open, met de reden over 15 maart 2022.
   Bij 3 jaar en 1 jaar blijven de koers, de winst per aandeel, koers / winst en hun veranderingen
   binnen de gekozen periode gelijk aan die van vóór deze stap. De grijze strook geldt voor alle periodes.
   Is koers / winst eind 2021 berekenbaar, dan telt dat jaareinde mee en staat het onder **Bekijk bedragen**.
   Vergelijk het aantal jaareinden en de onder- en bovengrens van de strook met het bouwverslag.
5. **Atos.** Voeg Atos Parijs toe. De lijn begint op 24 april 2025 en de tekst is die uit [Weergave](#weergave).
6. **Alles bij Shell Amsterdam.** De lijn begint bij de eerste geleverde slotkoers op of na 20 juli 2005.
   Onder de grafiek staat waarom eerdere koersen wegvallen. De handel in A en B in Amsterdam begon op
   20 juli 2005 en de vergelijkbaarheid met de eerdere notering is niet aangetoond.
7. **Andere aandelen.** Bij Ahold Delhaize, ASML en TotalEnergies is de kaart gelijk gebleven.
   Controleer bij beide vermeldingen van 07k op de roadmap dat de regel bij gelijke winst per aandeel
   doorlopen toestaat voor Shell (één op één) en uitsluit voor ASML (100 naar 77) en bij een onbekende verhouding.

Bewijs voor de bouwer: de levering van Shell in de [gedeelde broncache](../../../../docs/broncache.md), aangevuld met de 20-F over 2020
(`0001306965-21-000025`). Toon voor A en B de begin- en einddagen op XAMS uit de bestaande
[FIRDS-opvraag](../../../../backend/aimm/ophalen/esef.py). Ontbreekt de begindag, dan volstaat een
automatisch via de onderneming gevonden bron die de eerste handelsdag per soort op die beurs bevestigt,
zoals een noteringsbericht via de SEC-indieningen. Een handmatig gekozen document of vaste datum volstaat
niet. Voor Atos volstaan de twee ESEF-verslagen uit de [bronproef](#bronproef) en het
antwoord van FIRDS. Toon eenmalig met de beide 20-F's van ASML uit de bronproef dat AIMM in beide
verslagen 3,42 EUR over 2011 vindt en de lijn toch afkapt: omdat één op één niet is bevestigd, of omdat het
verslag 100 naar 77 meldt. Een lezer voor afwijkende verhoudingen is daarvoor niet nodig.

## Buiten deze stap

- **Winst van vóór het eerste ESEF-verslag.** Shells 20-F's leveren de winst per aandeel met indieningsdag vanaf
  boekjaar 2017. Daarmee krijgen 5 en 10 jaar ook een beginwaarde. Dat is een eigen stap en valt buiten het akkoord hierboven.
- Een wissel waarbij de onderneming van LEI verandert, zoals na een fusie in een nieuwe rechtspersoon.
- Koersen van een andere leverancier of een eigen sleutel per effect.
