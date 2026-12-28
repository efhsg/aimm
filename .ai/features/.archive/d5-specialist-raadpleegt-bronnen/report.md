# D5 — De specialist raadpleegt zelf bronnen

## Resultaat

In elk gesprek zoekt en leest de specialist zelf op het web. Onder het antwoord staan de geopende pagina's, met van wie zij zijn, titel, domein en
tijdstip, en waarop zij zocht. Een klik opent de pagina buiten AIMM. **Kopieer antwoord** neemt dit mee. Alleen cijfers van AIMM hebben een streep.
Lukt raadplegen niet, dan komt er toch een antwoord dat dit zegt.

## Waar elke beslissing staat

| Beslissing | Plek |
|---|---|
| Welk gereedschap het model krijgt, en wanneer een beurt stopt | [codex.py](../../../../backend/aimm/duiding/codex.py), met het hulpprogramma uit [Dockerfile](../../../../backend/Dockerfile) |
| Wat als geopend telt, welke pagina dezelfde is, en dat `sec.gov` toezicht is | [raadpleging.py](../../../../backend/aimm/duiding/raadpleging.py) |
| Doel en regels van de specialist | [sjabloon.md](../../../../duiding/sjabloon.md) en [dialoog.md](../../../../duiding/dialoog.md) |
| Bewaren, ook bij een afgebroken beurt | kolom `raadpleging` in [opslag.py](../../../../backend/aimm/opslag.py) |
| Beeld en werkende weblinks | [raadpleging.tsx](../../../../frontend/app/dialoog/raadpleging.tsx) en [antwoord.tsx](../../../../frontend/app/dialoog/antwoord.tsx) |

- **Van wie een pagina is, noemt de specialist.** Titels en domeinen zeggen dat niet: Shells jaarverslag heet bij de SEC `shel-20251231`. AIMM voegt
  alleen toe dat `sec.gov` toezicht is. Het scherm zegt dat de specialist de herkomst noemt.
- **Een weblink werkt alleen naar een geopende pagina.** Anders staat er “niet geopend” met het adres. Een plek in de pagina (`#…`) en een slotstreep
  tellen niet als verschil. De link, haar titel en de kopie gebruiken het adres waarop het openen lukte, met de plek die de specialist noemt.
- **Een streep betekent in een antwoord altijd: AIMM bevestigt dit getal.** Een webpagina heeft ↗, een passage of kaart ›, beide zonder streep.
- **De hulpagent is weg** met `agents.enabled=false`; `multi_agent` uitzetten was niet genoeg. Het model somde zijn gereedschap op en kon er geen starten.

## Bewijs

Echte beurten op 28 december 2026 in de testomgeving, met de aanmelding van AIMM en `gpt-6.3-astra`, denktijd `high`. Een tijdelijke worker gebruikte
het volume `aimm-codex`; daar staan nu ook deze proefsessies. De beurten met web duurden 57 tot 159 seconden. De eerste twee rijen
zijn met het eerdere doel gedraaid; het huidige doel staat in [Effect van tegenwind](#effect-van-tegenwind).

| Proef | Uitkomst |
|---|---|
| Shell, winstherstel, op jouw vastgelegde cijfers van 26 december | Driemaal raffinagemarges, handel en prijzen. De productiedaling van de hele groep ontbrak in de eerste en stond in beide volgende. |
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

**Proef**, zonder nieuwe modelbeurt: in de testdatabase kreeg een eerdere Ahold-beurt tijdelijk een extra alinea met links, daarna is zij hersteld.

| Link in het antwoord | Op het scherm |
|---|---|
| Aholds newsroombericht uit stuurbericht #180, met slotstreep | ↗, opent het adres zonder slotstreep; titel en kopie gelijk |
| `[3,0%]` naar Aholds jaarstuk, als `….pdf/#page=12` | Geen streep, ook niet onder de muis; opent `….pdf#page=12`. Met slotstreep geeft de site 404, zonder 200. |
| `[58%]` naar een passage, `[12%]` naar een kaart | Geen streep, wel › |
| `[7%]` naar een pagina die niet is geopend | Tekst met “niet geopend” |
| 3,84% van AIMM | Streep; opent de kaart met de berekening |

## Effect van tegenwind

De oorspronkelijke Shell-vraag, telkens in een nieuw gesprek, alleen met jaarcijfers en zonder bezoek aan Prijs. Alle antwoorden lopen nu door tot
en met het derde kwartaal van 2026. Daar daalde de groepsproductie van 2.781 naar 2.593 duizend vaten per dag (−6,8%); de −6% uit de spec gaat over het halfjaar.

| Zin in het doel, kort | Shell-beurten | Groepsdaling 2026 genoemd | Verlies door lagere gasvolumes in dollars | Daarbij open wat de daling met de groepswinst deed |
|---|---:|---:|---:|---:|
| Van elke oorzaak het effect, of waarom dat open blijft | 2 | 0 | 1 | 0 |
| Hoeveel er bij de hele onderneming veranderde, met effect | 3 | 0 | 3 | 0 |
| Hoeveel zij produceerde of verkocht; per oorzaak het effect | 3 | 3 | 1 | 0 |
| **Gekozen:** idem, en bij een effect van een onderdeel zeggen wat open blijft | 3 | 3 | 3 | 1 |
| Ingekort tot “volume, prijs en kosten” | 3 | 0 | 3 | 0 |
| Idem als gekozen, in één kortere zin | 3 | 3 | 2 | 0 |

In alle zeventien beurten zijn raffinage en handel in olieproducten de grootste bijdrage in 2026: +7,03 miljard USD, of
+7,54 miljard voor het hele onderdeel in de beurt hieronder. De zes Ahold-beurten vergelijken
steeds omzet zonder brandstof over het laatst gemelde kwartaal. Eén daarvan haalt medicijnprijzen uit de groei, en doet dat bij Ahold én Kroger.

Nagerekend in [Shells negenmaandscijfers](https://www.sec.gov/Archives/edgar/data/1306965/000162828026068044/quarterlyexhibit992-q32026.htm) en jaarverslag: alle bedragen
en productiecijfers van de Shell-beurt hieronder. Bij Ahold: de groei van Ahold (0,5%) en Kroger (0,1%), de marktaandelen, Jumbo's cijfers en de resultaten per regio.

## Afwijking van de spec

De spec citeert nog de oude toets in het doel. Die luidt nu:

> Toets je verklaring voordat je antwoordt: dekt zij de hele verandering tot en met de laatst gemelde periode, dus hoeveel de hele onderneming
> produceerde of verkocht, tegen welke prijs en kosten, en wat eenmalig was? Zeg bij elke verandering, ook als zij tegenwerkte, meteen wat zij aan het
> resultaat van de hele onderneming deed. Is dat alleen voor een onderdeel bekend, of helemaal niet, zeg dan wat open blijft en waarom. Zoek verder
> zolang er iets ontbreekt.

Zonder “produceerde of verkocht” viel de groepsproductie weg. De voorbeelden “minder volume of hogere kosten” zijn vervallen. Er kwam geen bedrijfsregel of controle bij.

## Wat onzeker blijft

- Antwoorden wisselen per beurt. Met het gekozen doel noemen drie van de drie Shell-beurten de groepsdaling en het verlies bij het gasonderdeel.
  Slechts één zegt daarbij ook dat het effect op de groepswinst open blijft. Stap 3 van de acceptatietest slaagt dus niet zeker in elke beurt.
- Niet elke zin draagt een eigen link; soms staat de bron bij de alinea of alleen onder **Bronnen**.
- Noemt de specialist een pagina niet in haar herkomstblok, dan staat er “Herkomst niet genoemd”, of bij `sec.gov` alleen “SEC (toezicht)”.
- Een pagina die de site weigert, telt niet als geopend en staat dus nergens.

## Echte beurt: Shell

Fundamentele belegger, 5 jaar, zonder gekozen kaart, met het huidige doel. Dit is de ene beurt van drie die het hele punt haalt.
Bij de daling van de groepsproductie staat dat lagere volumes Integrated Gas 1.279 miljoen USD kostten. Onder **Wat ik miste** blijft het volume-effect voor de hele groep open.

In beide beurten zoals op het scherm: <u>onderstreept</u> is een door AIMM bevestigd cijfer, (?) een cijfer met het teken “niet te controleren”, › een kaart of passage.

**Vraag:** Hoe verklaren we het winstherstel. Is dat alleen de hogere olieprijs?

> **Ziet**
>
> Nee. In 2025 herstelde de groepswinst ondanks lagere olieprijzen, vooral door minder bijzondere verliezen. In 2026 verbeterde ook de onderliggende verdienkracht. Vooral raffinage en handel droegen daaraan bij.
>
> **Staat vast**
>
> In 2025 daalde de gerealiseerde prijs voor ruwe olie en gascondensaten bij Shell-dochters van 74,04 naar 63,83 USD per vat. Bij Upstream kostten lagere prijzen 2.924 miljoen USD winst. Hogere verkoopvolumes brachten 901 miljoen USD terug.
>
> Mijn berekening voor de hele groep, 2025 tegenover 2024, in miljoenen USD:
>
> - Onderliggende winst −5.326
> - Minder bijzondere verliezen +7.293, waaronder verkoopwinsten en gunstiger derivatenwaarderingen
> - Voorraadeffect −369
> - **Groepswinst +1.598**
>
> De eerste negen maanden van 2026 tegenover dezelfde periode van 2025 geven een ander beeld. De groepswinst steeg van 13.940 naar 28.709 miljoen USD. De onderliggende groepswinst steeg 12.060 miljoen USD.
>
> Daarvan kwam 7.540 miljoen USD uit Chemicals & Products, vooral door raffinage en handel. Bij Upstream leverden hogere prijzen en marges 4.137 miljoen USD op. Hogere bedrijfskosten kostten daar 433 miljoen USD.
>
> De groepsproductie daalde van 2,781 naar 2,593 miljoen vaten olie-equivalent per dag. Lagere volumes kostten Integrated Gas 1.279 miljoen USD.
>
> **Wankel**
>
> Shell bundelt sommige prijs- en handelseffecten. Het afzonderlijke olieprijseffect op de groepswinst blijft open.
>
> **Let op**
>
> Blijft de onderliggende kwartaalwinst van Chemicals & Products boven 2.877 miljoen USD, het tweede kwartaal van 2026, dan houdt mijn lezing van sterke raffinage stand.
>
> **Hardheid**
>
> Hard voor de gerapporteerde winst. AIMM leidde het bedrijfsresultaat af. De winstverschillen berekende ik zelf.
>
> **Bronnen**
>
> [Shell, jaarverslag 12 maart 2026](https://www.sec.gov/Archives/edgar/data/1306965/000162828026017024/shel-20251231.htm) · [Shell, kwartaalverslag 29 oktober 2026](https://www.sec.gov/Archives/edgar/data/1306965/000162828026068044/quarterlyexhibit992-q32026.htm)
>
> **De vergelijking die mijn lezing draagt**
>
> Groepswinst 2024 → 2025 van <u>16.521 miljoen USD</u> naar <u>18.119 miljoen USD</u>. Bedrijfsresultaat van <u>29.992 miljoen USD</u> naar <u>27.582 miljoen USD</u>.
>
> **Wat ik miste**
>
> Een afzonderlijke groepsbrede uitsplitsing van olieprijs, gasprijs, volumes en handelswinst.

**Geopende pagina's**

| Van wie | Pagina |
|---|---|
| Shell, jaarverslag ingediend bij de SEC (toezicht) | [shel-20251231](https://www.sec.gov/Archives/edgar/data/1306965/000162828026017024/shel-20251231.htm) |
| Shell, kwartaalverslag ingediend bij de SEC (toezicht) | [sec.gov](https://www.sec.gov/Archives/edgar/data/1306965/000162828026068044/quarterlyexhibit992-q32026.htm) |
| Shell, kwartaalbericht (onderneming zelf) | [Shell QPR - Q3 2026](https://www.shell.com/investors/investor-presentations/_jcr_content/root/main/section_1529014047_c_540020954/tabs/tab_1774293805/text_copy_copy_copy__900772623/links/item0.stream/1793238861562/c51182ec68b70b120e29f5a1ede9bd4911d54432/q3-2026-quarterly-press-release.pdf) |

Zoekopdrachten: 9.

## Echte beurt: Ahold Delhaize

Fundamentele belegger, 5 jaar, kaart *Klant en concurrentie*, met het huidige doel.

**Vraag:** Hoe doet de concurrentie het?

> **Ziet**
>
> Albert Heijn won in Nederland terrein op Jumbo, maar de concurrentie trekt aan. Vooral Aldi, Jumbo en Picnic verdienen aandacht. In de VS houdt Ahold Delhaize zich qua verkoopvolume beter staande dan Kroger. De winstontwikkeling geeft een gemengder beeld.
>
> **Staat vast**
>
> **Nederland.** Volgens NielsenIQ ontwikkelde het marktaandeel zich als volgt.
>
> | Supermarkt | 2024 | 2025 |
> |---|---:|---:|
> | Albert Heijn | 37,7% | 38,2% |
> | Jumbo | 20,3% | 19,9% |
>
> Inmiddels meldt Jumbo over de eerste helft van 2026 een marktaandeel van 20,0%, 3,4% meer klanten per week en 4% meer consumentenomzet. De laatste twee cijfers omvatten ook België. Lagere prijzen en vernieuwde winkels kunnen dat verklaren.
>
> Prijsbewuste gezinnen kunnen uitwijken naar Aldi en Lidl. YouGov zag in 2026 een recordmarktaandeel voor discounters en toenemende klantentrouw bij Aldi.
>
> Wie gemak zoekt, kan naar Picnic. Tijdens de storing bij Albert Heijn in oktober verloor AH volgens Hiiper tijdelijk ongeveer een kwart van zijn marktaandeel. Vooral Jumbo, Plus en Lidl profiteerden. Een week later herstelde AH gedeeltelijk, maar Picnic groeide verder.
>
> **Verenigde Staten.** In het derde kwartaal van 2026 groeide de vergelijkbare omzet exclusief brandstof bij Ahold Delhaize met 0,5% en bij Kroger met 0,1%. Ahold meldt volumegroei, Kroger verkocht minder artikelen tegen gemiddeld hogere bestedingen per artikel.
>
> **Wankel**
>
> De Amerikaanse kwartalen eindigden respectievelijk in september en november. Medicijnprijzen drukten de groei bovendien harder bij Kroger.
>
> Het sterkste tegenargument voor mijn lezing is dat Aholds Amerikaanse onderliggende bedrijfsresultaat €27 miljoen daalde, mede door prijsverlagingen en energiekosten. Europa verdiende €14 miljoen meer en het hoofdkantoor kostte €25 miljoen minder, vooral dankzij verzekeringsresultaten. Groepsbreed steeg het onderliggende bedrijfsresultaat €13 miljoen, inclusief afrondingen.
>
> **Let op**
>
> Daalt het Nederlandse marktaandeel van Albert Heijn over heel 2026 onder 37,7% volgens NielsenIQ, dan is de terreinwinst sinds 2024 verdwenen.
>
> **Hardheid**
>
> Deels hard. De ondernemingen rapporteren omzet en bedrijfsresultaat. AIMM berekent de marges en kostprijsverhoudingen. Blijvende klantverschuivingen zijn onzeker.
>
> **Bronnen**
>
> - [NielsenIQ via FoodPersonality, 15 januari 2026](https://www.foodpersonality.nl/branche-cijfers/branche-cijfers/19780/marktaandelen-ah-stijgt-naar-38-2-jumbo-daalt-naar-19-9-)
> - [Jumbo, 9 september 2026](https://www.jumbo.com/nieuws/moderne-winkels-tevreden-klanten-en-focus-op-prijs-zorgen-voor-stijging-marktaandeel-jumbo/)
> - [YouGov, 4 september 2026](https://yougov.com/articles/55489-yougov-shopper-the-dutch-fmcg-market-shows-stagnation)
> - [Hiiper, 6 november 2026](https://hiiper.nl/nieuws/cybersecurity-incident-bij-albert-heijn-zorgt-voor-verschuivingen-in-de-supermarktmarkt/)
> - [Ahold Delhaize, 4 november 2026](https://media.aholddelhaize.com/media/voehurnq/ahold-delhaize-q3-2026-interim-report.pdf)
> - [Kroger, 3 december 2026](https://ir.kroger.com/news/news-details/2026/Kroger-Reports-Third-Quarter-2026-Results-and-Updates-Guidance-for-2026/default.aspx) en [kwartaalverslag, 11 december 2026](https://www.sec.gov/Archives/edgar/data/56873/000110465926136547/kr-20261107x10q.htm).
>
> **De vergelijking die mijn lezing draagt**
>
> Klant en concurrentie › toont dat de kostprijs per 100 omzet steeg van <u>72,64 per 100 omzet</u> in 2021 naar 73,46 per 100 omzet (?) in 2025. De operationele marge daalde van <u>4,39%</u> naar <u>3,84%</u>. Ahold meldt zelf toenemende prijsdruk in het jaarverslag 2025, p. 68 ›.
>
> **Wat ik miste**
>
> Open blijven de blijvende overstap van klanten, vergelijkbare supermarktprijzen, groepsbrede verkoopaantallen en hoeveel winst de prijsstrijd afzonderlijk kost. Ook inkoopkosten en assortiment kunnen de hogere kostprijs verklaren.

**Geopende pagina's**

| Van wie | Pagina |
|---|---|
| Ahold Delhaize (kwartaalverslag) | [QR - 2026 Q3 DOC](https://media.aholddelhaize.com/media/voehurnq/ahold-delhaize-q3-2026-interim-report.pdf) |
| Jumbo (onderneming zelf) | [Moderne winkels, tevreden klanten en focus op prijs zorgen voor stijging marktaandeel Jumbo](https://www.jumbo.com/nieuws/moderne-winkels-tevreden-klanten-en-focus-op-prijs-zorgen-voor-stijging-marktaandeel-jumbo/) |
| FoodPersonality, NielsenIQ-marktcijfers (vakpers) | [Marktaandelen NielsenIQ: AH stijgt naar 38,2%, Jumbo daalt naar 19,9% - platform voor managers in de levensmiddelenhandel en -industrie](https://www.foodpersonality.nl/branche-cijfers/branche-cijfers/19780/marktaandelen-ah-stijgt-naar-38-2-jumbo-daalt-naar-19-9-) |
| Kroger (onderneming zelf) | [The Kroger Co. - Kroger Reports Third Quarter 2026 Results and Updates Guidance for 2026](https://ir.kroger.com/news/news-details/2026/Kroger-Reports-Third-Quarter-2026-Results-and-Updates-Guidance-for-2026/default.aspx) |
| Hiiper (aankooponderzoek) | [Cybersecurity-incident AH: impact supermarktmarkt · Hiiper](https://hiiper.nl/nieuws/cybersecurity-incident-bij-albert-heijn-zorgt-voor-verschuivingen-in-de-supermarktmarkt/) |
| YouGov (marktonderzoek) | [The Dutch FMCG market shows stagnation](https://yougov.com/articles/55489-yougov-shopper-the-dutch-fmcg-market-shows-stagnation) |
| Ahold Delhaize (managementtoelichting) | [Ahold Delhaize](https://media.aholddelhaize.com/media/2vrj4ulc/ahold-delhaize-q3-2026-management-prepared-remarks.pdf) |
| Kroger, ingediend bij de SEC (toezicht) | [Kroger Co._November 7, 2026](https://www.sec.gov/Archives/edgar/data/56873/000110465926136547/kr-20261107x10q.htm) |

Zoekopdrachten: 15.

## Aanvullende Shell-proef na vrijgave van AIMM-loop 258

Op 28 december 2026 kreeg de Fundamentele belegger via *Dialoog* een nieuwe vraag over Shell plc. De gekozen periode was vijf jaar.
AIMM sloeg het antwoord van `gpt-6.3-astra` na 112 seconden op met status **klaar**
(08:15:14–08:17:06 UTC). Na heropenen waren de drie bronlinks zichtbaar. AIMM registreerde zes zoekopdrachten.

Tijdens de oorspronkelijke acceptatieproef ontbrak de Codex-aanmelding. Deze herhaling gebruikte tijdelijk de bestaande
AIMM-aanmelding in een aparte werkmap met een eigen testdatabase en alleen-lezen toegang tot de broncache.
De applicatiecode op `3150afb` was gelijk aan die van de aangeboden versie `d95d799`.

De proef bevestigt dat een nieuwe beurt met webbronnen werkt. Het antwoord noemt de daling van de groepsproductie
en becijfert het effect van lagere gasvolumes. Het afzonderlijke effect van de totale productiedaling op de groepswinst
blijft onduidelijk.

**Vraag:** Hoe verklaren we het winstherstel. Is dat alleen de hogere olieprijs?

### Opgeslagen modelantwoord

De interne cijferlinks uit de tijdelijke testomgeving staan hieronder als tekst.

> **Ziet**
>
> Nee. In 2025 herstelde de groepswinst ondanks lagere olieprijzen. In 2026 hielpen hogere olieprijzen wél, maar raffinage en handel droegen aanzienlijk meer bij dan alleen de prijsstijging bij de winning.
>
> **Staat vast**
>
> In 2025 daalde de gerealiseerde olieprijs bij Shell-dochterbedrijven van 74,04 naar 63,83 USD per vat. De olie- en gasproductie daalde van 2,836 naar 2,800 miljoen vaten olie-equivalent per dag.
>
> Toch steeg de groepswinst met 1.598 miljoen USD. Mijn berekening uit Shells jaarverslag verklaart die volledig.
>
> | Verandering 2025 tegenover 2024 | Miljoen USD |
> |---|---:|
> | Onderliggende groepswinst | −5.326 |
> | Minder bijzondere verliezen | +7.293 |
> | Voorraadwaardering | −369 |
> | **Totaal** | **+1.598** |
>
> Vooral verkoopwinsten, lagere afwaarderingen en gunstigere waardering van derivaten hielpen.
>
> **In de eerste negen maanden van 2026** steeg de groepswinst tegenover dezelfde periode van 13.940 naar 28.709 miljoen USD.
>
> Shell specificeert voor de aangepaste segmentwinsten, in miljoenen USD:
>
> - Raffinage en handel: +7.031.
> - Prijzen en marges bij winning: +4.137.
> - Gasprijzen en gashandel samen: +3.783.
> - Lagere gasvolumes: −1.279.
>
> De totale productie daalde van 2,781 naar 2,593 miljoen vaten olie-equivalent per dag. De operationele kosten stegen met 297 miljoen USD.
>
> **Wankel**
>
> Shell splitst het afzonderlijke olieprijseffect op de groepswinst niet volledig uit.
>
> **Let op**
>
> Een aangepaste aandeelhouderswinst over 2026 boven 23.716 miljoen USD bevestigt herstel boven het niveau van 2024.
>
> **Hardheid**
>
> Hard voor de gerapporteerde winst. AIMM berekende de marge. De uitsplitsing naar oorzaken blijft gedeeltelijk open.
>
> **Bronnen**
>
> [Shell, jaarverslag 2025, 12 maart 2026](https://www.sec.gov/Archives/edgar/data/1306965/000162828026017024/shel-20251231.htm) · [Shell, negenmaandscijfers, 29 oktober 2026](https://www.shell.com/investors/investor-presentations/_jcr_content/root/main/section_1529014047_c_540020954/tabs/tab_1774293805/text_copy_copy_copy__900772623/links/item1.stream/1793238865458/4bc70d25b73a07e71802c547bf6df9afbb724171/q3-2026-qra-document.pdf#page=1)
>
> **De vergelijking die mijn lezing draagt**
>
> Groepswinst 2024–2025 van 16.521 miljoen USD naar 18.119 miljoen USD, terwijl de operationele marge daalde van 10,55% naar 10,33%.
>
> **Wat ik miste**
>
> Het zuivere olieprijseffect na belasting voor heel Shell.

### Geopende pagina’s

- [Shell, financiële kwartaalrapportage (onderneming zelf)](https://www.shell.com/investors/investor-presentations/_jcr_content/root/main/section_1529014047_c_540020954/tabs/tab_1774293805/text_copy_copy_copy__900772623/links/item1.stream/1793238865458/4bc70d25b73a07e71802c547bf6df9afbb724171/q3-2026-qra-document.pdf)
- [Shell, jaarverslag ingediend bij de SEC (toezicht)](https://www.sec.gov/Archives/edgar/data/1306965/000162828026017024/shel-20251231.htm)
- [Shell, kwartaalpersbericht (onderneming zelf)](https://www.shell.com/investors/investor-presentations/_jcr_content/root/main/section_1529014047_c_540020954/tabs/tab_1774293805/text_copy_copy_copy__900772623/links/item0.stream/1793238861562/c51182ec68b70b120e29f5a1ede9bd4911d54432/q3-2026-quarterly-press-release.pdf)
