# Van beleggersvraag naar vergelijkbare jaarcijfers

Onderzoek voor AIMM · 17 december 2026 · Europa en VS · Boekjaren 2024 en 2025

**Advies aan Erwin. Leg per berekening vast wat de bedragen moeten omvatten en wanneer een bron dat voldoende bewijst.** Voor de kostenratio van een bank zijn dat twee bedragen. Voor het kapitaalrendement van een onderneming volstaat een betrouwbare totale schuld inclusief leases, ook als de splitsing ontbreekt. Voor de kasstroom is de vraag vervolgens welke betalingen al in de operationele kas zitten. Daar geeft dezelfde schuldstand geen antwoord op.

De onderzochte partijen lossen verschillende delen van het probleem op. De bruikbaarste combinatie voor AIMM is de indeling per bedrijfssoort van FactSet, de herleidbaarheid van Fiscal.ai en de koppeling tussen kwaliteit en waardering van Morningstar. De eigen [architectuur](../../CLAUDE.md) biedt hier al ruimte voor.

### Wat verandert dit voor de belegger?

- **ING.** De op gerapporteerde basis berekende kostenratio stijgt van 53,60% naar 54,63%. Een vaste keuze van twee ogenschijnlijk geschikte posten bij StockAnalysis suggereert juist een daling van 55,29% naar 46,73%.
- **Apple.** Bij weglaten van onbekende leases ontstaat 123,14% rendement vóór belasting. Met de verplichtingen uit de toelichting wordt dat 109,84% bij gelijke overige keuzes. Een waarschuwing naast het eerste getal laat een verschil van ruim 13 procentpunt staan.
- **Ahold Delhaize.** Bij dezelfde operationele kasstroom van € 6.989 miljoen zijn zowel € 4.425 miljoen als € 2.600 miljoen gepubliceerd als vrije kasstroom. De gepubliceerde posten verklaren het verschil op € 2 miljoen na. Wie het eerste bedrag in een waardering stopt, moet nog bepalen waar onder andere de leases worden betaald.

Hieronder staan de bronnen, berekeningen en beperkingen. Dit is een onderzoeksadvies. Het wijzigt geen definitie, specificatie of applicatiegedrag.

## 1. Hoe anderen dit oplossen

Het probleem begint al bij de onderneming. In een [steekproef van de IASB, § 3.1](https://www.ifrs.org/content/dam/ifrs/publications/amendments/english/2024/effect-analysis-ifrs18-april2024.pdf#page=30) gebruikten 61 van 100 ondernemingen een subtotaal met een naam als bedrijfsresultaat. Daarachter zaten minstens negen definities. [IFRS 18](https://www.ifrs.org/issued-standards/list-of-standards/ifrs-18-presentation-and-disclosure-in-financial-statements/) definieert het subtotaal voor boekjaren vanaf 1 januari 2027, met eerdere toepassing toegestaan. Blijf bij een historische reeks dus controleren op een gewijzigde grondslag en herziene vergelijkingscijfers.

| Praktijk | Wat de partij daadwerkelijk doet | Bruikbaar voor AIMM |
|---|---|---|
| [FactSet Fundamentals](https://insight.factset.com/resources/at-a-glance-factset-fundamental-datafeed) | De gepubliceerde methode uit 2019 onderscheidt gewone bedrijven, banken, verzekeraars en overige financiële instellingen. Elke groep heeft een eigen indeling van de jaarrekening. | De keuze tussen onderneming en bank heeft precedent. Controleer of een restcategorie werkelijk binnen het ondernemingsmodel valt. |
| [S&P Capital IQ](https://www.spglobal.com/market-intelligence/en/solutions/products/fundamental-data) | Verbindt de oorspronkelijke regels en toelichtingen met gestandaardiseerde waarden. Biedt daarnaast sectorspecifieke gegevens. | Eén vergelijkbaar bedrag moet terug te voeren zijn op de oorspronkelijke presentatie. |
| [Fiscal.ai](https://docs.fiscal.ai/docs/reference/sourcing) | Bij toegang tot bronverwijzingen kan een berekende post de oorspronkelijke bedragen, plus- en mintekens, perioden, eenheden en vindplaatsen bevatten. Bij complexere berekeningen geeft het systeem de invoer zonder fictieve optelsom. | Dit is het concreetste openbare voorbeeld voor een afleiding als die bij ING. Een publicatie, vindplaats en korte berekening volstaan vaak. |
| [EdgarTools](https://edgartools.readthedocs.io/en/latest/xbrl/concepts/standardization/) en [OpenBB](https://docs.openbb.co/odp/python/developer/standardization) | EdgarTools bewaart het oorspronkelijke label naast het gestandaardiseerde begrip. OpenBB scheidt gedeelde velden van leveranciersspecifieke velden en normaliseert onder meer percentages en ontbrekende waarden. | Hergebruik herkenning en eenheden. Een gedeelde naam geeft nog geen uitsluitsel over de samenstelling van een totaal. |
| [Simply Wall St](https://support.simplywall.st/hc/en-us/articles/4751563581071-Understanding-the-Valuation-section-in-the-company-report) | Gebruikt onder meer vrije aandeelhouderskasstromen voor een tweefasenwaardering, een model voor rendement boven de vermogenskosten bij banken en een aangepaste vastgoedkasstroom bij REIT’s. [S&P levert de gegevens](https://support.simplywall.st/hc/en-us/articles/8908651462543-Where-do-you-source-financial-data). | Zelfs met ingekochte standaarddata bepaalt het financiële model welke gegevens nodig zijn. De bankkostenratio is slechts één onderdeel van de bankanalyse. |
| [New Constructs](https://www.newconstructs.com/wp-content/uploads/2019/10/New-Constructs-ROIC-Dataset-Documentation.pdf) | Onderscheidt kapitaal uit de hoofdtabellen van kapitaal na correcties uit toelichtingen. Documenteert varianten met beginkapitaal, gemiddelden en overnamecorrecties. | Benoem het exacte rendement. Een aangepaste variant vraagt een eigen onderbouwing voor teller én noemer. |
| [QuantConnect met Morningstar](https://www.quantconnect.com/docs/v2/writing-algorithms/datasets/morningstar/us-fundamental-data) | Gebruikt voor historische simulaties de oorspronkelijk gemelde cijfers. Bij oudere effecten kan de publicatiedatum benaderd zijn. | Een belegger die vandaag terugkijkt, wil herzieningen. Een reconstructie van wat toen bekend was vraagt een andere selectie. |

**De verbinding tussen kwaliteit en prijs.** [Morningstar Equity Research Methodology, p. 3–4](https://www.morningstar.com/content/dam/marketing/shared/research/methodology/705988Morningstar_Equity_Research_Methodology.pdf#page=3) beschrijft hoe analisten bedrijfsspecifieke en sectorspecifieke aannames invoeren in een gestandaardiseerd waarderingsmodel. Bewijs voor concurrentievoordeel beïnvloedt hoe lang extra investeringen naar verwachting meer opbrengen dan de kapitaalkosten. Dat geeft AIMM een praktisch criterium bij elk verzoek om extra data. Als klantbehoud de duur van hoge rendementen moet onderbouwen, zoek een gegeven dat klantbehoud onderbouwt en toets het alternatief. Voor een supermarkt kan dat bijvoorbeeld de ontwikkeling van winkelbezoeken en volumes zijn, bij een softwarebedrijf de verlenging van contracten. Geen van beide hoort vanzelf in een verplicht veld voor alle bedrijven.

**Wat deze aanpak kost.** Leveranciers doen inhoudelijk werk. [Fiscal.ai](https://docs.fiscal.ai/docs/introduction) vermeldt ook de inzet van analisten. Voor AIMM zonder handwerk per aandeel is het praktische gevolg dat de dekking soms kleiner zal zijn. De openbare documentatie geeft geen garantie dat hun regels voor elke EU- en VS-onderneming werken.

Ook onafhankelijk onderzoek vond gevolgen voor de analyse. [Boritz en No, Journal of Information Systems, 2020](https://doi.org/10.2308/isys-52618) vergeleken 105 Amerikaanse 10-K’s. Voor gemeenschappelijke posten week bij de onderzochte aggregatoren 6,5–7,7% van de bedragen af van de 10-K. Ook uitkomsten van modellen voor onder meer winstkwaliteit veranderden. Dit is historisch onderzoek met andere bronnen. Een afwijking kan een bewuste herindeling zijn. Het percentage zegt niets over de huidige foutkans van EODHD of S&P.

## 2. Eigen proef met drie banken

Ik heb de jaarregels uit [EODHD](https://eodhd.com/financial-apis/stock-etfs-fundamental-data-feeds) en voor Bank of America ook [FMP](https://site.financialmodelingprep.com/developer/docs) opnieuw opgevraagd. Daarnaast heb ik de standaardtabellen van StockAnalysis naast publicaties van de ondernemingen gelegd. De gebruikte StockAnalysis-tabellen noemen S&P Global Market Intelligence als bron. Bedragen zijn miljoenen in de verslagvaluta. De percentages hieronder zijn eigen delingen, tenzij anders vermeld.

### Eén bank, drie betekenissen van inkomsten

De [10-K van Bank of America over 2025, tabel 1 en resultatenrekening](https://www.sec.gov/Archives/edgar/data/70858/000007085826000157/bac-20251231.htm) maakt de verschillen tussen de aanbieders verklaarbaar. Houd de kosten steeds op 69.727 miljoen USD.

| Mogelijke noemer in 2025 | Bedrag | Kosten per 100 | Betekenis |
|---|---:|---:|---|
| FMP `revenue` | 191.567 | 36,40 | Vóór aftrek van 78.470 rentelasten |
| EODHD `totalRevenue` en StockAnalysis `Revenues Before Loan Losses` | 113.097 | **61,65** | Na rente en vóór 5.675 kredietlast. Dit is de basis van AIMM |
| [StockAnalysis](https://stockanalysis.com/stocks/bac/financials/income-statement/) `Revenue` en FMP `grossProfit` | 107.422 | 64,91 | Na rente en kredietlast |

De tweede regel is ook controleerbaar als 60.096 netto rente plus 53.001 overige baten. De derde regel daalt door kredietverliezen, zelfs als de kosten gelijk blijven. Wie deze noemer kiest om de bedrijfsvoering te beoordelen, laat kredietrisico de efficiëntiemaatstaf beïnvloeden.

**De versie verandert het verhaal.** Het [verslag over 2024](https://www.sec.gov/Archives/edgar/data/70858/000007085825000155/bofaannualreport2024.pdf) gaf 66.812 / 101.887 = 65,57%. De 10-K over 2025 past een boekhoudwijziging voor bepaalde fiscale investeringen met terugwerkende kracht toe. Dezelfde kosten gedeeld door 105.856 geven 63,12%. Tot 2025 verbetert de ratio daardoor met 1,46 procentpunt zonder tussentijds afronden, tegenover 3,92 bij de oude basis. EODHD leverde hier nog 101.887 voor 2024. StockAnalysis gaf op de regel vóór kredietlast 105.856.

### Werkt dezelfde vertaling ook in Europa?

Elke cel toont kosten / inkomsten en het percentage. De vergelijking gebruikt voor beide jaren de grondslag uit de groepspublicatie over 2025. Voor EODHD deel ik `totalOperatingExpenses` door `totalRevenue`. Voor StockAnalysis deel ik `Total Non-Interest Expense` door `Revenues Before Loan Losses`. De leverancierskolommen zijn mechanische proeven met vaste velden. Ze geven geen door die partijen gepubliceerde kostenratio weer.

| Bank en boekjaar | Groepspublicatie | EODHD | StockAnalysis |
|---|---:|---:|---:|
| [Bank of America](https://stockanalysis.com/stocks/bac/financials/income-statement/) 2024 | 66.812 / 105.856 = 63,12% | 66.812 / 101.887 = 65,57% | 66.812 / 105.856 = 63,12% |
| Bank of America 2025 | 69.727 / 113.097 = 61,65% | 69.727 / 113.097 = 61,65% | 69.727 / 113.097 = 61,65% |
| [ING](https://stockanalysis.com/quote/ams/INGA/financials/income-statement/) 2024 | 12.121 / 22.615 = 53,60% | 7.625 / 22.616 = 33,72% | 11.748 / 21.248 = 55,29% |
| ING 2025 | 12.583 / 23.035 = 54,63% | 12.583 / 23.035 = 54,63% | 12.039 / 25.763 = 46,73% |
| [Santander](https://stockanalysis.com/quote/bme/SAN/financials/income-statement/) 2024 | 25.149 / 58.380 = 43,08% | 30.821 / 125.530 = 24,55% | 28.625 / 59.947 = 47,75% |
| Santander 2025 | 24.711 / 58.670 = 42,12% | 28.825 / 119.385 = 24,14% | 27.450 / 59.353 = 46,25% |

- [ING Groep, geconsolideerde resultaten](https://ing.com/binaries/content/assets/documents/fixed-income-group/2026-03-11---ing-group-registration-document.pdf#page=56) laat zien dat de kredietlast in de totale lasten zit. In 2025 blijft 13.887 − 1.304 = 12.583 over. In 2024 is dat 13.315 − 1.194 = 12.121. De oorzaak van alle afwijkingen in de commerciële tabellen is niet vastgesteld.
- [Santander, groepsverslag 2025, resultatenrekening en aansluiting van de efficiency ratio](https://www.santander.com/content/dam/santander-com/en/contenido-paginas/accionistas-e-inversores/informaci%C3%B3n-economico-financiera/renta-fija/do-universal_registration_document.pdf) toont 21.533 beheerskosten plus 3.178 afschrijvingen. Voor de eigen onderliggende ratio wijzigt de bank **beide** bedragen naar 25.725 / 62.390 = 41,2%. Dat verschil met 42,12% vraagt uitleg, geen correctie naar het gepubliceerde percentage.
- Een rechtstreeks totaal kan wel volstaan. [Nordea publiceert voor 2025](https://www.nordea.com/en/press/2026-01-29/fourth-quarter-and-full-year-results-2025) 5.405 bedrijfskosten en 11.743 inkomsten, ofwel 46,03%. Of de ESEF-levering beide posten eenduidig bevat is een afzonderlijke controle.

Beide vaste vertalingen komen in twee van de zes jaarregels exact overeen met beide gezochte bedragen. Ze slagen bij verschillende regels. Dat bewijst dat blind koppelen hier faalt. Het is geen ranglijst van leveranciers.

## 3. Wat verandert er aan het rendement op kapitaal?

De [conceptspec voor stap 4](../../.ai/features/.archive/04-rendement-op-kapitaal/spec.md) gebruikt het bedrijfsresultaat vóór belasting gedeeld door gemiddeld kapitaal. Kapitaal is hier eigen vermogen plus rentedragende leningen en leases, min kas en kortlopende beleggingen. [Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/variable.htm) gebruikt voor zijn ROIC een resultaat ná belasting. Het percentage van stap 4 is dus geen rechtstreeks vergelijkbaar ROIC-cijfer en ook geen rendement op de volgende euro investering.

### Shell en Apple vereisen tegengestelde keuzes bij dezelfde leverancier

Onderstaande bedragen zijn miljoenen USD. De deelsom telt `shortLongTermDebt`, `longTermDebt` en `capitalLeaseObligations`. Het schuldtotaal is `shortLongTermDebtTotal`. Een lege leasecomponent maakt deze som onvolledig.

| Onderneming | EODHD leningen kort + lang | Apart leaseveld | EODHD schuldtotaal | Schuld inclusief leases volgens verslag |
|---|---:|---:|---:|---:|
| Shell 2024 | 6.920 + 41.456 | 28.702 | 81.788 | 77.078 |
| Shell 2025 | 4.517 + 42.193 | 28.933 | 104.576 | 75.643 |
| Apple 2024 | 20.879 + 85.750 | ontbreekt | 119.059 | 106.629 + 12.430 = 119.059 |
| Apple 2025 | 20.329 + 78.328 | ontbreekt | 112.377 | 98.657 + 13.720 = 112.377 |

**Shell.** [Noot 21 van de jaarrekening](https://www.shell.com/investors/results-and-reporting/annual-report/_jcr_content/root/main/section_2113846431/link_list/links/item4.stream/1773292255440/bc68032ad3986f04e8401c7f1d4d20885e16c950/consolidated-financial-statements-ar25.pdf) splitst de schuld in 46.710 exclusief leases en 28.933 leases. Het leverancierstotaal ligt in 2025 precies het volledige leasebedrag te hoog. In 2024 is het verschil 4.710, alleen het kortlopende leasedeel. Een vaste aftrek van alle leases zou 2024 beschadigen. [StockAnalysis](https://stockanalysis.com/stocks/shel/financials/balance-sheet/) geeft voor 2025 weer een ander totaal van 75.688. Het verschil van 45 is hier niet verklaard.

**Apple.** De [10-K, balans en leasenoot](https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm) vermeldt voor 2025 onder overige verplichtingen 12.490 operationele en 1.230 financiële leases. De schuld inclusief beide soorten sluit aan op het EODHD-totaal. Ook [StockAnalysis](https://stockanalysis.com/stocks/aapl/financials/balance-sheet/) komt op 112.377. De toelichting bewijst de samenstelling. Uit het verschil tussen twee leveranciersvelden alleen had AIMM dat niet mogen afleiden.

| Gevoeligheid bij gelijkblijvende teller, kas en eigen vermogen | Gemiddeld kapitaal | Rendement vóór belasting |
|---|---:|---:|
| Shell, schulden uit noot 21 | 218.045 | 12,65% |
| Shell, beide EODHD-totalen | 234.866,5 | 11,74% |
| Apple, leningen zonder beide leasebedragen | 108.050,5 | 123,14% |
| Apple, leningen inclusief beide leasebedragen | 121.125,5 | 109,84% |

Voor controle zijn de EODHD-tellers 27.582 en 133.050. Voor 2024 en 2025 zijn de paren eigen vermogen / kas bij Shell 178.303 / 39.110 en 174.392 / 30.216. Bij Apple zijn ze 56.950 / 65.171 en 73.733 / 54.697. Dit is een proef van alleen het schuldeffect. De economische vergelijkbaarheid van de tellers, minderheidsbelangen en de behandeling van leasekosten is daarmee niet aangetoond.

**Gevolg voor stap 4.** Vervang de voorgestelde tolerantie voor ontbrekende lease- of kortlopende schuld door één vraag. Dekt het beschikbare bedrag de volledige afgesproken schuld? Zo ja, bereken het rendement ook zonder splitsing. Zo nee, laat de hoofdmaat open en toon de bekende bedragen en de reden. Een berekening exclusief leases kan hooguit als uitdrukkelijk benoemde gevoeligheid dienen. De onderneming hoeft niet te worden herkend aan haar naam.

### Ahold Delhaize maakt zichtbaar welke verschillen ertoe doen

In het [jaarverslag 2025, Financial group review en balans](https://media.aholddelhaize.com/media/um1hqw4v/annual-report-2025.pdf) staan voor 2025 en 2024 respectievelijk 14.195 en 15.454 eigen vermogen, 18.404 en 20.315 bruto schuld en 3.705 en 6.185 aftrekbare liquide middelen volgens de eigen schulddefinitie. Alle bedragen zijn miljoenen EUR.

- Bij die afbakening is het gemiddelde kapitaal (28.894 + 29.583) / 2 = 29.238,5. Het gerapporteerde bedrijfsresultaat 3.542 geeft **12,11%**. Met de EODHD-bedragen uit stap 4 is het gemiddelde 29.113,5 en de uitkomst **12,17%**. De standen zijn 15.454 + 20.315 − 6.209 in 2024 en 14.195 + 18.403 − 3.931 in 2025. De afgeronde 12,2% uit de spec is reproduceerbaar.
- [StockAnalysis](https://stockanalysis.com/quote/ams/AD/financials/income-statement/) geeft een bedrijfsresultaat van 3.725. Ahold publiceert ook een onderliggend resultaat van 3.734. Bij dezelfde omzet van 92.352 zijn de drie marges 3,84%, 4,03% en 4,04%. Met 3.725 en een onveranderde noemer van 29.238,5 wordt het rendement **12,74%**.
- Zonder de leaseverplichtingen van 11.974 en 12.253 uit het jaarverslag blijft gemiddeld 17.125 kapitaal over. Dan wordt het rendement **20,68%**. De teller is hier bewust gelijk gehouden om het effect te isoleren.

Hier beïnvloedt de leaseafbakening de beleggingsindruk veel sterker dan het kleine verschil in liquide middelen. Het verschil in bedrijfsresultaat kan al groter zijn dan de afstand tussen Ahold en Shell in de conceptspec. De proef onderbouwt geen rangorde tussen beide bedrijven.

### Van kas naar waardering bij hetzelfde bedrijf

De [kasstroomtabel van Ahold en toelichting op het kasstroomoverzicht](https://media.aholddelhaize.com/media/um1hqw4v/annual-report-2025.pdf#page=55) plaatsen betaalde leningrente en de betaling op de opgenomen leaseverplichtingen onder financiering. Die betaling omvat hoofdsom en rente samen. Noot 28 plaatst onder meer bepaalde variabele leasebetalingen al in de operationele kas. De [gestandaardiseerde kasstroomtabel](https://stockanalysis.com/quote/ams/AD/financials/cash-flow-statement/) laat meerdere varianten naast elkaar zien.

| Aansluiting 2025 | Miljoen EUR | Betekenis |
|---|---:|---|
| 6.989 − 2.564 | 4.425 | Operationele kas min bruto investeringen. EODHD en StockAnalysis noemen dit vrije kasstroom |
| 4.425 − 1.944 | 2.481 | Na leasebetalingen, ook apart bij StockAnalysis |
| 2.481 − 261 | 2.220 | Na betaalde leningrente. Tussenstand op basis van de drie historische posten 7, 8 en 10 van AIMM |
| 2.220 + 82 + 28 + 130 + 138 | 2.598 | Met desinvesteringen, dividend uit joint ventures, ontvangen rente en ontvangen leasebetalingen |
| Door Ahold vermeld | 2.600 | Er resteert 2 miljoen verschil tussen de getoonde afgeronde posten en het gepubliceerde totaal |

De tussenstand van 2.220 is geen raming van de uitkeerbare kas. Voor het [projectiemodel, § A.4](../theorie/ondernemingen/rekenkader.md) loopt rente al via de nettowinst en is alleen de resterende leaseaflossing relevant. Wie daarvoor het volledige betaalde leasebedrag gebruikt, kan rente dubbel aftrekken. Beoordeel per kascomponent of die al is verwerkt. Ontbreekt bewijs voor de splitsing, dan kan de historische totaalbetaling bruikbaar zijn terwijl de projectie nog onderbouwing mist.

**Ook de eenheid van het aandeel verandert de prijs.** Apple vermeldt in dezelfde 10-K 14.773,260 miljoen uitstaande aandelen op 27 september 2025, tegenover 14.948,500 miljoen gemiddeld voor de gewone winst per aandeel. Bij Shell vertegenwoordigt [één Amerikaanse ADS twee gewone aandelen](https://www.shell.com/investors/information-for-shareholders/share-information.html). Wie een ADS-koers met het volledige aantal gewone aandelen vermenigvuldigt, verdubbelt de beurswaarde. Koers, eenheid, aandelenstand, datum en valuta moeten gezamenlijk passen.

## 4. Welke gegevensset heeft AIMM dan nodig?

Behoud de [24 gegevens voor ondernemingen](../theorie/ondernemingen/doel-en-gegevens.md) als overzicht van de beleggingsvragen. Ze hebben verschillende tijdstippen, eigenaren en betekenissen. Per berekening is een veel kleinere set te definiëren. Leg in dezelfde beschrijving vast **wat meetelt, wat erbuiten valt, op welk moment het geldt en welk bewijs volstaat**. Daarmee kan een tweede bron worden getoetst zonder de berekening te wijzigen.

| Beleggersvraag | Kleinste invoer onder deze modelkeuze | Wat mag ontbreken? |
|---|---|---|
| Hoeveel houdt het bedrijf van de omzet over? | Netto-omzet zonder afgedragen accijnzen en geconsolideerd bedrijfsresultaat na afschrijving en aandelenbeloning, over dezelfde periode. Benoem de gerapporteerde grondslag. | Kostprijs en brutowinst als beide vereiste bedragen direct zijn onderbouwd. Een aangepaste winst is een afzonderlijke variant. |
| Hoeveel kost de bedrijfsvoering van de bank? | Geconsolideerde inkomsten na rente en vóór kredietlast, plus kosten exclusief rente, kredietlast en winstbelasting. | Uitsplitsing van inkomsten bij een passend totaal. Zonder kredietlast kan de kostenratio blijven staan, maar de volledige verdeling per 100 blijft open. |
| Wat verdient de onderneming op kapitaal? | Bedrijfsresultaat en twee aansluitende balansstanden met per stand eigen vermogen, volledige schuld inclusief leases en kas plus kortlopende beleggingen. | Omzet voor de deling zelf. Zonder omzet ontbreekt alleen de ontleding via marge en omloopsnelheid. Zonder bewezen volledige schuld ontbreekt het rendement. |
| Wat verdient de bank op eigen vermogen? | Resultaat vóór belasting en twee vergelijkbare standen van het bijbehorende eigen vermogen. | Inkomsten zijn alleen nodig voor de ontleding. Kies voor teller en noemer dezelfde kring van rechthebbenden. |
| Hoeveel historische kas blijft na investeringen en financieringskosten? | Operationele kas, bruto materiële en immateriële investeringen zonder overnames, betaalde leningrente en leasebetalingen voor zover nog buiten die kas. | Een aparte rente- en aflossingssplitsing van de lease als het totale ontbrekende bedrag vaststaat. Een rentelast is nog geen betaalde rente. |
| Wat betaal ik vandaag en wat veronderstelt die koers? | Voor beurswaarde de bij elkaar passende aandelen en koersen per klasse, met conversies. Voor de omgekeerde waardering daarnaast een actuele beginbalans, aannames over toekomstige kas, financiering en de rendementseis van de markt. | Een bekende beurswaarde blijft toonbaar als de omgekeerde waardering nog onzeker is. Eén koers bepaalt niet tegelijk één unieke groei én marge. Zet één aanname vast of toon combinaties. |

### De 24 gegevens naar periode en gebruik

| Nummers uit het overzicht | Wat bewaart AIMM als waarneming? | Welke keuze blijft bij analyse? |
|---|---|---|
| 1–13 | Stromen over een verslagperiode. Houd lasten en betalingen uit elkaar en leg bij kasbedragen vast wat al is inbegrepen. | Houdbare marge, onderhoudsinvesteringen, toekomstige kas en afwikkeling van aandelenbeloning. |
| 14–18 | Balansstanden met datum en afbakening. Voor het beperkte werkkapitaal uit post 16 zo nodig voorraden, handelsdebiteuren en leveranciers. | Gemiddeld kapitaal, ontwikkeling van werkkapitaal, noodzakelijke kasbuffer en overige aanspraken. |
| 19–20 | Aandelenstand per klasse, koers per notering, bijbehorende eenheden en indien nodig de wisselkoers op de koersdatum. | Beurswaarde en de prijs die past bij de verwachte aandeelhoudersstromen. |
| 21–24 | Gepubliceerde rente, risicopremie, sectorbèta en belastingtarief met datum, definitie en toepassingsgebied. Een gepubliceerde schatting blijft herkenbaar als schatting. | Welke reeks, vergelijkingsgroep, financieringsstructuur en belastingaanname bij dit bedrijf en de waarderingsvaluta passen. |

De herkomst van een bedrag en zijn geschiktheid voor een berekening zijn twee verschillende vragen. Zo is 13.887 bij ING rechtstreeks gerapporteerd én ongeschikt als bedrijfskosten. 12.583 kan als onderbouwde afleiding wél geschikt zijn. Eén algemeen cijfer voor datakwaliteit verliest dat onderscheid.

**Drie inhoudelijke keuzes gaan vooraf aan meer bronwerk.**

1. **Van wie is het resultaat?** Een groepsresultaat omvat ook activiteiten die deels van anderen zijn. Gebruik bij een rendement voor de hele groep het bijbehorende vermogen inclusief minderheidsbelangen, of onderbouw waarom de vereenvoudiging van stap 4 aanvaardbaar is. Trek voor een waardering van gewone aandelen andere aanspraken precies één keer af waar relevant. Een ontbrekend minderheidsbelang is geen vastgesteld nulsaldo.
2. **Welke kas is beschikbaar?** Kas en kortlopende beleggingen op de balans zijn een historische waarneming. De vrij uitkeerbare kas na beperkingen en een operationele buffer is een economische keuze. Die keuze hoort bij analyse. Een belastingtarief ter vervanging van ontbrekende belastingcijfers is eveneens een aanname.
3. **Welke tijd hoort erbij?** Vijf jaarrendementen vergen zes opeenvolgende balansdata. Een jaarbedrag heeft een begin en eind, een balans heeft één datum. Apple sloot 2025 op 27 september af, EODHD labelde de regel 30 september. Bewaar het verschil. Voor actuele waardering tellen ook materiële gebeurtenissen na de balansdatum. Voor de kapitaalkosten hebben rente, premie, sectorbèta en belastingtarief elk hun eigen grondslag en peildatum.

Voor de [kwaliteit van de onderneming](../theorie/kwaliteitskader.md) blijft bovendien bewijs nodig over klanten, concurrentie en kapitaalallocatie. Een goed meetbare marge kan zowel uit marktmacht als uit tijdelijk lage inkoopkosten komen. Zoek dan gericht naar prijs, volume en kosten in de toelichting. Voeg die gegevens alleen toe als ze de twee verklaringen helpen onderscheiden. Een hogere marge bewijst op zichzelf geen duurzaam voordeel.

## 5. Hoe de normalisatie dit automatisch kan beslissen

**Voorbeeld van één controleerbare uitkomst voor ING.** De belegger moet uiteindelijk kunnen nagaan dat de bank in 2025 per 100 euro inkomsten 54,63 euro aan de bedrijfsvoering besteedde. De berekening gebruikt 12.583 miljoen bedrijfskosten op 23.035 miljoen inkomsten. De onderbouwing van de kosten is de uitsplitsing van de 13.887 miljoen totale lasten, waarvan 1.304 miljoen kredietlast is. De grondslag is de geconsolideerde jaarrekening van ING Groep in EUR. Dit beschrijft het benodigde bewijs, zonder een nieuw scherm of een nieuwe publieke interface voor te schrijven.

| Beslissing | Voldoende bewijs | Als het bewijs ontbreekt |
|---|---|---|
| Is dit het juiste verslag? | Dezelfde rapporterende groep, juiste consolidatie, periode, publicatieversie, valuta en schaal. Onderscheid beschikbaarheidsdatum en ophaalmoment. | Houd een segment, moedermaatschappij of ander tijdvak apart. Vul een gat in de nieuwste jaarpublicatie niet met een ouder cijfer. |
| Is het gezochte totaal gerapporteerd? | De standaardpost heeft de vereiste inhoud en staat op de juiste plek in de resultatenrekening of balans. | Een overeenkomstig label is alleen een aanwijzing. Controleer of een toegestane afleiding mogelijk is. |
| Mag AIMM het afleiden? | Dezelfde publicatie maakt de samenstelling expliciet. De delen zijn samen volledig, zonder overlap en met verklaard teken. | Laat het bedrag open. De restpost tussen baten en winst kan meerdere oorzaken hebben. |
| Zijn er tegenstrijdige bedragen? | Een verklaarbaar verschil in versie, afbakening of afronding maakt de selectie controleerbaar. | Bewaar het conflict en de reden. Een meerderheid van leveranciers geeft geen bewijs van de betekenis. |
| Wat kan de belegger nog zien? | Analyse heeft alle vereiste bedragen en een geldige noemer voor deze specifieke uitkomst. | Laat alleen de afhankelijke uitkomst open. Toon beschikbare bedragen en benoem precies de beperking. |

### Waarom een lijst met XBRL-tags tekortschiet

- [SEC Companyfacts](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) verzamelt algemene taxonomiebegrippen voor de hele rapporterende entiteit. Ondernemingsspecifieke tags kunnen daardoor buiten beeld blijven. Zoek bij een beslissend gat in de oorspronkelijke indiening. Een ontbrekende regel in de API bewijst geen nul.
- Volgens het [ESMA-handboek, 1.4.1 en 1.4.2](https://www.esma.europa.eu/sites/default/files/library/esma32-60-254_esef_reporting_manual.pdf#page=20) kan een eigen ESEF-begrip smaller of breder zijn dan het standaardbegrip waaraan het is gekoppeld. Zo’n koppeling bewijst geen gelijkheid en geen optelling.
- De [huidige koppeling](../../backend/aimm/ophalen/esef.py) haalt het feitenbestand via `json_url`. [xBRL-JSON](https://www.xbrl.org/Specification/xbrl-json/REC-2021-10-13/xbrl-json-REC-2021-10-13.html) bevat volgens het [Open Information Model, § 3.2](https://www.xbrl.org/Specification/oim/REC-2021-10-13/oim-REC-2021-10-13.html) feiten en verwijzingen naar de taxonomie. Ga er niet van uit dat daarmee de volledige opbouw van de staat lokaal beschikbaar is. Controleer bij de ESEF-proef of de onderbouwing aanwezig is. Zo nodig kan ophalen het bijbehorende rapportpakket bewaren. Normalisatie kan daar de presentatie en expliciete rekenrelaties beoordelen. Een volgorde van regels alleen bewijst de som evenmin.
- [XBRL Calculations 1.1](https://www.xbrl.org/Specification/calculation-1.1/REC-2023-02-22/calculation-1.1-REC-2023-02-22.html) helpt bij rekenkundige consistentie en afronding. Een sluitende berekening kan nog steeds de verkeerde economische vraag beantwoorden. De drie sluitende inkomstenbegrippen van Bank of America illustreren dat.

### Gevolgen voor de vijf bestaande stappen

Ophalen bewaart de oorspronkelijke levering. Normalisatie kiest model, bronversie en betekenis en verantwoordt eventuele afleidingen. Opslag bewaart de gekozen cijfers en hun onderbouwing. Analyse bezit de delingen, de economische correcties, de aannames en de gevolgen van ontbrekende invoer. Rapportage toont de opgeslagen uitkomst. Een netto schuld uit een managementpresentatie mag dus niet ongemerkt de eigen kapitaalberekening vervangen.

In de [huidige ondernemingscode](../../backend/aimm/normalisatie/ondernemingen/__init__.py) levert EODHD twee belangrijke bedragen rechtstreeks. Bij [banken](../../backend/aimm/normalisatie/banken/__init__.py) zijn publicatie en periode al explicieter en worden netto rente en overige baten gecombineerd. Een spellingverschil tussen leveranciers hoort bij normalisatie. De keuze of een eenmalige last in de toekomstige marge doorwerkt hoort bij analyse.

## 6. Aanbevolen eerstvolgende proef

**Gebruik de al geplande [03b](../../.ai/features/.archive/03b-europese-banken-esef/spec.md) en [03c](../../.ai/features/.archive/03c-afgeleide-bankcijfers/spec.md) als praktische toets.** Houd in 03b ING open zolang een bruikbaar rechtstreeks kostentotaal ontbreekt. Laat 03c pas 54,63% geven wanneer het opgeslagen ESEF-materiaal de aftrek bewijst. Controleer bij Santander de optelling en bij Nordea en ABN AMRO dat de directe route intact blijft. Dit past binnen de afgesproken grenzen van ophalen en normaliseren.

Voor stap 4 zou ik vóór de bouw het criterium voor volledige schuld vastleggen en de drie gevallen Apple, Shell en Ahold opnieuw langs die definitie leggen. Neem daarna enkele andere ondernemingen die niet voor het opstellen van de regel zijn gebruikt. Kies in elk geval een Amerikaanse en Europese onderneming met veel leases en een met weinig leases. Gebruik de gepubliceerde balans en toelichting als referentie.

Beoordeel de uitkomst per bedrijf en jaar op drie punten. Hoe vaak is de **juiste uitkomst aantoonbaar** beschikbaar? Hoe vaak onthoudt AIMM zich terecht of onnodig? In welke gevallen toont het **een overtuigend maar verkeerd getal**, en verandert dat een trend, rangorde of prijsoordeel? Onderzoek die laatste gevallen eerst. Behoud de kleinste regel die hetzelfde probleem bij andere bedrijven oplost.

Een andere leverancier verdient pas een grotere rol als hij op dezelfde gevallen betere uitkomsten geeft met herleidbare definities, publicatieversies en voldoende dekking. Een licentie voor bronverwijzingen kan het onderzoeken waard zijn als juist de vindplaats veel uitval veroorzaakt. De openbare productbeschrijvingen bewijzen die dekking niet.

## Herhaalbaarheid en grenzen

- Onderzocht op 17 december 2026. De voorbeelden zijn doelgericht gekozen uit de problemen van AIMM. Het betreft een momentopname van jaarregels, geen representatieve steekproef of historische reconstructie van wat destijds beschikbaar was.
- EODHD via de aangesloten Fundamentals API, `Financials`, `yearly`, periode 2024–2025. De noteringen waren `BAC.US`, `INGA.AS`, `SAN.MC`, `AD.AS`, `SHELL.AS` en `AAPL.US`. Voor FMP is `income-statement` gebruikt met `BAC`, `period=annual` en `limit=2`. Bedragen zijn naar miljoenen omgerekend. Leveranciers kunnen historische waarden later wijzigen.
- StockAnalysis is bekeken per gekoppelde jaarrekening in de kolommen FY 2025 en FY 2024, zonder de voortschrijdende twaalf maanden. Voor de bankentabel zijn dezelfde velden gebruikt voor alle drie de banken. De leveranciers kunnen een andere financiële indeling beogen dan AIMM.
- De groepspublicaties dienen als rekenreferentie. De proef bewijst geen automatische herkenning in ESEF, geen volledige SEC-dekking en geen betrouwbaarheid van een volledige waardering. De methoden van commerciële platforms zijn beoordeeld aan de hand van openbare documentatie. De achterliggende interne beslisregels zijn niet beschikbaar.
- Eerdere AIMM-proeven geven aanvullend tegenbewijs bij [ondernemingen](../../.ai/features/.archive/02-verdienkracht/bronnenonderzoek.md) en [banken](../../.ai/features/.archive/03-verdienkracht-banken/bronnenonderzoek.md). De resultaten zijn hier niet bij elkaar opgeteld.
