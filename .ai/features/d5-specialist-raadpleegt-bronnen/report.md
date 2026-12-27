# D5 — De specialist raadpleegt zelf bronnen

## Resultaat

In elk gesprek zoekt en leest de specialist zelf op het web. Onder het antwoord staan de geopende pagina's, met van wie zij zijn, titel, domein en
tijdstip, en waarop zij zocht. Een klik opent de pagina buiten AIMM. **Kopieer antwoord** neemt dit mee. Alleen cijfers van AIMM hebben een streep.
Lukt raadplegen niet, dan komt er toch een antwoord dat dit zegt.

## Waar elke beslissing staat

| Beslissing | Plek |
|---|---|
| Welk gereedschap het model krijgt, en wanneer een beurt stopt | [codex.py](../../../backend/aimm/duiding/codex.py), met het hulpprogramma uit [Dockerfile](../../../backend/Dockerfile) |
| Wat als geopend telt, welke pagina dezelfde is, en dat `sec.gov` toezicht is | [raadpleging.py](../../../backend/aimm/duiding/raadpleging.py) |
| Doel en regels van de specialist | [sjabloon.md](../../../duiding/sjabloon.md) en [dialoog.md](../../../duiding/dialoog.md) |
| Bewaren, ook bij een afgebroken beurt | kolom `raadpleging` in [opslag.py](../../../backend/aimm/opslag.py) |
| Beeld en werkende weblinks | [raadpleging.tsx](../../../frontend/app/dialoog/raadpleging.tsx) en [antwoord.tsx](../../../frontend/app/dialoog/antwoord.tsx) |

- **Van wie een pagina is, noemt de specialist.** Titels en domeinen zeggen dat niet: Shells jaarverslag heet bij de SEC `shel-20251231`. AIMM voegt
  alleen toe dat `sec.gov` toezicht is. Het scherm zegt dat de specialist de herkomst noemt.
- **Een weblink werkt alleen naar een geopende pagina.** Anders staat er “niet geopend” met het adres. Een plek in de pagina (`#…`) en een slotstreep
  tellen niet als verschil. De link, haar titel en de kopie gebruiken het adres waarop het openen lukte, met de plek die de specialist noemt.
- **Een streep betekent in een antwoord altijd: AIMM bevestigt dit getal.** Een webpagina heeft ↗, een passage of kaart ›, beide zonder streep.
- **De hulpagent is weg** met `agents.enabled=false`; `multi_agent` uitzetten was niet genoeg. Het model somde zijn gereedschap op en kon er geen starten.

## Bewijs

Echte beurten op 28 december 2026 in de testomgeving, met de aanmelding van AIMM en `gpt-6.3-astra`, denktijd `high`. Een tijdelijke worker gebruikte
het volume `aimm-codex`; daar staan nu ook deze proefsessies. Negen beurten met web duurden 57 tot 140 seconden.

| Proef | Uitkomst |
|---|---|
| Shell, winstherstel, op jouw vastgelegde cijfers van 26 december | Driemaal raffinagemarges, handel en prijzen. De productiedaling van de hele groep ontbrak in de eerste; na de aanscherping hieronder stond zij in beide volgende. |
| Ahold, concurrentie, driemaal | Ahold (3,0%) en Kroger (2,9%) staan steeds op vergelijkbare omzet zonder brandstof over 2025. Geen eenzijdige correctie; de verschillen in boekjaar en winkels zijn genoemd. |
| Zelfde Shell-vraag met het web uit | Een antwoord uit de cijfers van AIMM, met “Ik kon het web niet raadplegen”. |
| Vervolgvraag in dat gesprek, met het web weer aan | Zoekt en leest. Groep −5,7%, Integrated Gas −16,4%, volume-effect −598 miljoen USD. Bestaande gesprekken krijgen dus ook het web. |
| Adres met en zonder slotstreep (echt geval van de monitor) | Eén pagina, met herkomst en titel. |
| Scherm op 1440 en 390 pixels, kopie, 2,91 USD | Lijst en links werken; 2,91 USD opent haar kaart met de 6-K van 30 juli 2026. |

Nagerekend in de bron: de winsten en oorzaken in Shells [halfjaarbericht](https://www.sec.gov/Archives/edgar/data/1306965/000162828026050763/shel-20260630.htm),
de marktaandelen in het ACM-rapport (p. 27), de 3,0% in Aholds jaarverslag en de 2,9% in Krogers jaarbericht. De cijfers van Hiiper zijn niet nagerekend.

**Onderweg hersteld.** Met het web uit vroeg het model de lege lijst met MCP-bronnen van Codex op en stopte AIMM de hele beurt. Die ene ingebouwde
opvraag mag nu; elk ander gereedschap stopt de beurt nog steeds.

## Herstel na review

| Aanname die niet klopte | Waar zij besliste | Herstel |
|---|---|---|
| Alleen AIMM-cijfers staan als onderstreepte link in een antwoord | Weblinks, maar ook links naar een passage of kaart; de uitleg onder het antwoord bouwt erop | Alleen een bevestigd getal houdt de streep; de andere drie kregen een pijl (stijl in `dialoog.module.css`). Ook de titels in de paginalijst. |
| Wie een pagina herkent, kent ook haar adres | Klikdoel, titel en kopie namen het adres van het model over | `geopendAdres` levert het werkelijk geopende adres. De vergelijking zelf is gelijk gebleven. |

**Proef**, zonder nieuwe modelbeurt: in de testdatabase kreeg de Ahold-beurt hieronder tijdelijk een extra alinea met links, daarna is zij hersteld.

| Link in het antwoord | Op het scherm |
|---|---|
| Aholds newsroombericht uit stuurbericht #180, met slotstreep | ↗, opent het adres zonder slotstreep; titel en kopie gelijk |
| `[3,0%]` naar Aholds jaarstuk, als `….pdf/#page=12` | Geen streep, ook niet onder de muis; opent `….pdf#page=12`. Met slotstreep geeft de site 404, zonder 200. |
| `[58%]` naar een passage, `[12%]` naar een kaart | Geen streep, wel › |
| `[7%]` naar een pagina die niet is geopend | Tekst met “niet geopend” |
| 3,84% van AIMM | Streep; opent de kaart met de berekening |

## Afwijking van de spec

Het doel kreeg één bijzin: “ook wat haar tegenwerkte, *zoals minder volume of hogere kosten bij de hele onderneming*, en wat eenmalig was”.
Zonder die woorden noemde de Shell-beurt alleen het volume-effect bij Integrated Gas. De spec citeert nog de tekst zonder deze bijzin.

## Wat onzeker blijft

- Antwoorden wisselen per beurt. Met alleen jaarcijfers, zonder koersgegevens, ging de Shell-vraag tweemaal over 2025 in plaats van 2026.
- Niet elke zin draagt een eigen link; soms staat de bron bij de alinea of alleen onder **Bronnen**.
- Noemt de specialist een pagina niet in haar herkomstblok, dan staat er “Herkomst niet genoemd”, of bij `sec.gov` alleen “SEC (toezicht)”.
- Een pagina die de site weigert, telt niet als geopend en staat dus nergens.

## Echte beurt: Shell

Fundamentele belegger, 5 jaar, zonder gekozen kaart. Onderstreept is een cijfer van AIMM.

**Vraag:** Hoe verklaren we het winstherstel. Is dat alleen de hogere olieprijs?

> **Ziet**
>
> Nee. In de eerste helft van 2026 was de grootste aanjager van het winstherstel de combinatie van hogere raffinagemarges en betere handelsresultaten. Hogere olie- en gasprijzen hielpen eveneens fors.
>
> **Staat vast**
>
> Shells aangepaste winst voor aandeelhouders steeg tegenover het eerste halfjaar van 2025 van 9.841 naar 16.751 miljoen USD.
>
> Volgens [Shells halfjaarverslag](https://www.sec.gov/Archives/edgar/data/1306965/000162828026050763/shel-20260630.htm) waren belangrijke bijdragen, in miljoenen USD:
>
> - Raffinage, olieproducten en handel samen: +4.106.
> - Hogere verkoopprijzen bij olie- en gaswinning: +2.247.
> - Gashandel en hogere verkoopprijzen samen: +1.650.
> - Hogere chemiemarges: +457.
>
> Daar stond tegenwind tegenover. De totale olie- en gasproductie daalde met 5,7%. De operationele kosten stegen met 540 miljoen USD. Ook afschrijvingen en belastingen drukten het herstel.
>
> De gerapporteerde aandeelhouderswinst steeg met 8.134 miljoen USD. Daarvan verklaart de aangepaste winst 6.910 miljoen, voorraadwaardering +2.063 miljoen en bijzondere posten −839 miljoen. Eigen berekening.
>
> **Wankel**
>
> Hoeveel uitsluitend aan olieprijzen toe te schrijven is, blijft open. Shell combineert verschillende prijseffecten.
>
> **Let op**
>
> Verdient Chemicals and Products in de tweede jaarhelft opnieuw minstens 4.802 miljoen USD aangepast, dan bevestigt dat voor mij dat deze winstbijdrage aanhoudt.
>
> **Hardheid**
>
> Hard voor de gerapporteerde winst. De verklarende bedragen komen uit Shells aangepaste cijfers. AIMM berekende de jaarmarges.
>
> **Bronnen**
>
> [Shell, halfjaarverslag, 30 juli 2026](https://shell.gcs-web.com/news-releases/news-release-details/shell-plc-2nd-and-half-year-quarter-2026-unaudited-results) · [Shell, jaarverslag, 12 maart 2026](https://www.sec.gov/Archives/edgar/data/1306965/000162828026017024/shel-20251231.htm).
>
> **De vergelijking die mijn lezing draagt**
>
> Verwaterde winst per aandeel, eerste halfjaar 2025 <u>1,39 USD</u>, tegenover 2026 <u>2,91 USD</u>. Minder aandelen versterkten de stijging.
>
> De operationele marge daalde eerder van <u>10,55%</u> in 2024 naar <u>10,33%</u> in 2025. Toen kwam het winstherstel vooral door lagere bijzondere lasten.
>
> **Wat ik miste**
>
> Een afzonderlijke winstbijdrage van de olieprijs, los van gasprijzen en handel.

**Geopende pagina's**

| Van wie | Pagina |
|---|---|
| Shell, halfjaarverslag ingediend bij de SEC (toezicht) | [shel-20260630](https://www.sec.gov/Archives/edgar/data/1306965/000162828026050763/shel-20260630.htm) |
| Shell, halfjaarcijfers (onderneming zelf) | [Shell Plc 2nd and half year Quarter 2026 Unaudited Results · Shell Plc](https://shell.gcs-web.com/news-releases/news-release-details/shell-plc-2nd-and-half-year-quarter-2026-unaudited-results) |
| Shell, jaarverslag ingediend bij de SEC (toezicht) | [shel-20251231](https://www.sec.gov/Archives/edgar/data/1306965/000162828026017024/shel-20251231.htm) |

Zoekopdrachten: 4.

## Echte beurt: Ahold Delhaize

Fundamentele belegger, 5 jaar, kaart *Klant en concurrentie*. Een verwijzing naar het jaarverslag met een paginanummer is een meegegeven passage.

**Vraag:** Hoe doet de concurrentie het?

> **Ziet**
>
> Albert Heijn loopt verder uit op Jumbo, maar Aldi wint opvallend snel terrein. In de VS groeit Ahold Delhaize ongeveer even hard als Kroger. Mijn lezing is dat Ahold zijn concurrentiepositie redelijk verdedigt, terwijl prijsvechters de ruimte voor hogere marges beperken.
>
> **Staat vast**
>
> De Nederlandse marktaandelen op basis van omzet ontwikkelen zich als volgt, volgens de [ACM](https://www.acm.nl/system/files/documents/rapport-marktonderzoek-levensmiddelen.pdf).
>
> | Supermarkt | 2021 | 2024 | 2025 |
> |---|---:|---:|---:|
> | Albert Heijn | 35,9% | 37,7% | 38,2% |
> | Jumbo | 21,8% | 20,3% | 19,9% |
> | Lidl | 10,7% | ≈ 10–12% | ≈ 10–12% |
> | PLUS | 6,5% | 8,1% | 8,1% |
> | Aldi | 5,2% | 5,3% | 5,9% |
>
> Prijsbewuste huishoudens kunnen uitwijken naar Aldi en Lidl. Volgens [Hiiper](https://hiiper.nl/nieuws/hiiper-jaaroverzicht-2025-discount-als-grote-scherprechter/) groeide in 2025 binnen Aldi’s klantenkring het aandeel klanten dat Aldi als belangrijkste supermarkt gebruikt met 10%. Gemakzoekers hebben Picnic als alternatief. Die bediende ruim 10% meer huishoudens.
>
> In de VS groeide de vergelijkbare omzet exclusief brandstof in boekjaar 2025 bij [Ahold Delhaize](https://media.aholddelhaize.com/media/ujhbqgnt/performance-review-annual-report-2025.pdf) met 3,0% en bij [Kroger](https://www.sec.gov/Archives/edgar/data/56873/000110465926037723/kr-20260131x10k.htm) met 2,9%. Kroger verkocht minder artikelen, terwijl Ahold positief vergelijkbaar volume meldt.
>
> **Wankel**
>
> Ahold meldt toenemende prijsdruk en eigen prijsverlagingen <u>jaarverslag 2025, p. 68</u>. Betaalbaarheid kan Aldi’s groei verklaren. Of klanten rechtstreeks bij Albert Heijn vertrekken, blijft open.
>
> Het sterkste tegenargument tegen toenemende kwetsbaarheid is Albert Heijns eigen marktaandeelwinst. Overnames en winkelombouw hielpen daarbij volgens de ACM.
>
> **Let op**
>
> Daalt Albert Heijn in 2026 onder 37,7% marktaandeel volgens dezelfde meetmethode, dan verzwakt mijn lezing dat het zijn positie verdedigt.
>
> **Hardheid**
>
> Deels geschat. Lidl is geschat. De Amerikaanse boekjaren en winkeldefinities verschillen. Ahold rapporteert omzet en kostprijs. AIMM berekent de verhoudingen.
>
> **Bronnen**
>
> - [ACM, marktonderzoek, 16 december 2026](https://www.acm.nl/system/files/documents/rapport-marktonderzoek-levensmiddelen.pdf)
> - [Hiiper, 22 januari 2026](https://hiiper.nl/nieuws/hiiper-jaaroverzicht-2025-discount-als-grote-scherprechter/)
> - [Ahold Delhaize, 25 februari 2026](https://media.aholddelhaize.com/media/um1hqw4v/annual-report-2025.pdf#page=344)
> - [Kroger, 31 maart 2026](https://www.sec.gov/Archives/edgar/data/56873/000110465926037723/kr-20260131x10k.htm)
>
> **De vergelijking die mijn lezing draagt**
>
> <u>Klant en concurrentie</u> toont een stijgende kostprijs per 100 omzet van <u>72,64 per 100 omzet</u> in 2021 naar <u>73,46 per 100 omzet</u> in 2025.
>
> De operationele marge herstelde van <u>3,12%</u> in 2024 naar <u>3,84%</u> in 2025. Volgens [Aholds jaarverslag](https://media.aholddelhaize.com/media/ujhbqgnt/performance-review-annual-report-2025.pdf) hielpen vooral lagere bijzondere lasten. De onderliggende marge bleef 4,0%.
>
> **Wat ik miste**
>
> Vergelijkbare marges per supermarktketen, verkoopvolumes en rechtstreeks gemeten klantoverstappen. Zonder die gegevens blijft open wie marktaandeel het winstgevendst verovert.

**Geopende pagina's**

| Van wie | Pagina |
|---|---|
| ACM (toezichthouder, marktonderzoek) | [Rapport Marktonderzoek levensmiddelen](https://www.acm.nl/system/files/documents/rapport-marktonderzoek-levensmiddelen.pdf) |
| Ahold Delhaize (onderneming zelf, jaarverslag) | [Annual Report - 2025 Q4 DOC](https://media.aholddelhaize.com/media/ujhbqgnt/performance-review-annual-report-2025.pdf) |
| Kroger (onderneming zelf, jaarcijfers) | [The Kroger Co. - Kroger Reports Fourth Quarter and Full-Year 2025 Results and Announces Guidance for 2026](https://ir.kroger.com/news/news-details/2026/Kroger-Reports-Fourth-Quarter-and-Full-Year-2025-Results-andAnnounces-Guidance-for-2026/default.aspx) |
| Hiiper (marktonderzoeker, klantgedrag) | [Supermarktmarktaandelen 2025 - Jaaroverzicht Hiiper](https://hiiper.nl/nieuws/hiiper-jaaroverzicht-2025-discount-als-grote-scherprechter/) |
| Kroger, ingediend bij de SEC (toezicht) | [KROGER CO_January 31, 2026](https://www.sec.gov/Archives/edgar/data/56873/000110465926037723/kr-20260131x10k.htm) |
| Ahold Delhaize (onderneming zelf, jaarverslag) | [Annual Report - 2025](https://media.aholddelhaize.com/media/um1hqw4v/annual-report-2025.pdf) |

Zoekopdrachten: 9.
