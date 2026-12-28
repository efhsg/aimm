# Bronproef D7: Claude met de modelinvoer van AIMM

Proef op 28 december 2026 met Claude Code 2.1.358. De invoer is letterlijk de modelinvoer van twee beurten uit de live
omgeving: `a1cefd8b` (Ahold Delhaize, "Hoe doet de concurrentie het?") en `60aa144b` (Shell, winstherstel). Die staat bij de beurt in Opslag.

De links met `aimm:` verwijzen naar cijfers van die beurt en werken hier niet.

## Opdrachtregel

```sh
claude -p --model claude-opus-5-6 --effort high --output-format stream-json --include-partial-messages --verbose \
  --tools WebSearch,WebFetch --allowedTools WebSearch,WebFetch --permission-mode dontAsk \
  --strict-mcp-config --setting-sources "" --disable-slash-commands \
  --system-prompt "Je bent een specialist in AIMM. Volg de opdracht van de gebruiker." < modelinvoer.txt
```

Voor de pdf-proef kwam `Read` erbij, met alleen toegang tot de sessiemap van deze proef in de map van Claude. Daar bewaart
`WebFetch` een geopende pdf. Die map is ruimer dan nodig: zij bevat ook het verloop van de sessie.

De lijst met modellen kwam van het verzoek `initialize` via `--input-format stream-json`.

## Ahold Delhaize, Opus 5.6

~~~~markdown
**Ziet**: De concurrentie loopt uiteen. In de VS groeit Walmart het snelst en verdient het meer, terwijl Albertsons terugvalt. Ahold Delhaize zit ertussen, met een lagere marge.

| VS, laatste kwartaal | Vergelijkbare omzet | Zonder effect medicijnprijzen* | Resultaat |
|---|---|---|---|
| [Walmart U.S.](https://www.sec.gov/Archives/edgar/data/0000104169/000010416926000168/earningsreleasefy27q3.htm) | +2,9% | ≈ 3,6% | marge 5,1% (was 4,8%) |
| [Kroger](https://www.sec.gov/Archives/edgar/data/0000056873/000110465926134087/tm2630942d1_ex99-1.htm) | +0,1% | ≈ 1,5% | aangepast $1.121 mln (was 1.089) |
| [Ahold Delhaize VS](https://newsroom.aholddelhaize.com/ahold-delhaize-reports-resilient-q3-2026-results-and-updates-2026-guidance-to-reflect-business-disruption-caused-by-recent-cybersecurity-incident/) | +0,5% | ≈ 1,1% | onderliggende marge 4,3% (−0,3 punt) |
| [Albertsons](https://www.sec.gov/Archives/edgar/data/0001646972/000164697226000059/aciq226earningsrelease.htm) | −0,8% | [≈ 0,4%](https://www.fool.com/earnings/call-transcripts/2026/10/13/albertsons-aci-q2-2026-earnings-call-transcript/) | $174,5 mln (was 295,3) |

*Mijn optelling.

1. **Behoefte:** krappe huishoudens zoeken een lage prijs, anderen gemak. De omvang per groep is open.
2. **Alternatief:** Walmart en discounters voor prijs, Picnic en Walmart online voor gemak.
3. **Gedrag:** In Nederland bezocht [70,6% van de AH-klanten ook Lidl](https://www.levensmiddelenkrant.nl/een-op-de-acht-albert-heijn-bezoeken-gaat-samen-met-een-lidl-bezoek) (Q3 2026). In 2025 wonnen [AH (38,2%, +0,5 punt) en Aldi (5,9%, +0,6)](https://www.retaildetail.nl/news/food/aldi-en-albert-heijn-winnen-marktaandeel-in-nederland/); Jumbo verloor, maar meldt [herstel in 2026](https://www.agf.nl/article/9871801/jumbo-ziet-omzet-en-marktaandeel-groeien-in-eerste-helft-2026/). In België zakte [Colruyt naar 28,2%, van 28,5%](https://www.dividendnieuws.be/2026/12/colruyt-koersdaling-winstwaarschuwing.html).
4. **Verklaring (mijn lezing):** klanten splitsen hun boodschappen en ketens kopen volume met prijs. Ahold Delhaize meldt [forse prijsinvesteringen](aimm:a359-t10), die de marge [kunnen drukken](aimm:a359-t8).
5. **Tegenspraak:** Ahold Delhaize meldt volumegroei in de VS, terwijl de markt volgens zijn CFO [3,9% kromp](https://www.investing.com/news/transcripts/earnings-call-transcript-ahold-delhaize-q3-2026-sales-rise-as-shares-gain-93CH-4998146). Dan staat het sterker dan de omzet toont.
6. **Moet blijken:** of aandeelwinst ook winst oplevert.

**Staat vast**: De groepsmarge was in Q3 2026 onderliggend 4,1% (−0,1 punt). De Amerikaanse daling kwam door prijsinvesteringen, energie en eenmalige posten een jaar eerder. Het bedrag per oorzaak is open.

**Wankel**: De kwartalen eindigen verschillend en winstmaatstaven verschillen; vergelijk dus richting, geen niveau. Aandeelwinst in de VS is het woord van het bedrijf. De kostprijs steeg van [72,64 per 100 omzet](aimm:a02d-90) (2021, berekend) naar [73,46 per 100 omzet](aimm:a02d-86) (2025, berekend), maar productmix kan dat ook verklaren.

**Let op**: De Amerikaanse onderliggende marge in Q4 2026. Minstens 4,3% bij groeiende vergelijkbare omzet weerlegt dat groei marge kost; onder 4,0% bevestigt het. Deze grenzen kies ik. Het cyberincident vertroebelt Q4.

**Hardheid**: Deels geschat. Gerapporteerd: omzetgroei en resultaten. Berekend door AIMM: kostprijs per 100 omzet en operationele marge. Door mij: de gecorrigeerde groei.

**Bronnen**: De links staan bij de feiten.
- Walmart, kwartaal t/m 30 oktober 2026
- Kroger, 3 december 2026
- Albertsons, 13 oktober 2026 (bericht en toelichting)
- Ahold Delhaize, 4 november 2026 (bericht en toelichting)
- RetailDetail/NielsenIQ, 15 januari 2026
- AGF/Jumbo, 10 september 2026
- Levensmiddelenkrant/Accurat, 16 december 2026
- Dividendnieuws, 16 december 2026

**De vergelijking die mijn lezing draagt**: [Klant en concurrentie](aimm:klant): kostprijs 2021 tegenover 2025, naast de operationele marge van [4,39%](aimm:a02d-85) (2021, berekend) en [3,84%](aimm:a02d-73) (2025, berekend).

**Wat ik miste**: Volumes per keten, het bedrag aan prijsinvesteringen, het actuele aandeel van Lidl en winstcijfers van Jumbo, Aldi en Lidl.

```herkomst
https://newsroom.aholddelhaize.com/ahold-delhaize-reports-resilient-q3-2026-results-and-updates-2026-guidance-to-reflect-business-disruption-caused-by-recent-cybersecurity-incident/ Ahold Delhaize (onderneming zelf)
https://media.aholddelhaize.com/media/voehurnq/ahold-delhaize-q3-2026-interim-report.pdf Ahold Delhaize, tussentijds verslag, tekst niet leesbaar (onderneming zelf)
https://www.investing.com/news/transcripts/earnings-call-transcript-ahold-delhaize-q3-2026-sales-rise-as-shares-gain-93CH-4998146 Investing.com, transcript van de toelichting van Ahold Delhaize (pers)
https://www.esmmagazine.com/retail/ahold-delhaize-posts-resilient-q3-cuts-2026-outlook-after-cyber-incident-325297 ESM Magazine (vakpers)
https://www.sec.gov/Archives/edgar/data/0000104169/000010416926000168/earningsreleasefy27q3.htm Walmart, ingediend bij de SEC (toezicht)
https://stock.walmart.com/_assets/_ad811fbebaa93c5abb0a97787add62e4/walmart/db/938/10001/presentation/Earnings_Presentation_(FY27_Q3).pdf Walmart, presentatie, tekst niet leesbaar (onderneming zelf)
https://www.grocerydive.com/news/walmart-q3-earnings-fiscal-2027-grocery-restaurants/875169/ Grocery Dive (vakpers)
https://www.sec.gov/Archives/edgar/data/0000056873/000110465926134087/tm2630942d1_ex99-1.htm Kroger, ingediend bij de SEC (toezicht)
https://www.fool.com/earnings/call-transcripts/2026/12/03/kroger-kr-q3-2026-earnings-call-transcript/ Motley Fool, transcript van de toelichting van Kroger (pers)
https://www.sec.gov/Archives/edgar/data/0001646972/000164697226000059/aciq226earningsrelease.htm Albertsons, ingediend bij de SEC (toezicht)
https://www.fool.com/earnings/call-transcripts/2026/10/13/albertsons-aci-q2-2026-earnings-call-transcript/ Motley Fool, transcript van de toelichting van Albertsons (pers)
https://www.retaildetail.nl/news/food/aldi-en-albert-heijn-winnen-marktaandeel-in-nederland/ RetailDetail met cijfers van NielsenIQ (vakpers)
https://www.foodpersonality.nl/nieuws/nieuws/19783/marktaandelen-circana-albert-heijn-37-1-ook-picnic-duidelijke FoodPersonality met cijfers van Circana (vakpers)
https://www.levensmiddelenkrant.nl/albert-heijn-nog-steeds-hoogste-marktaandeel Levensmiddelenkrant met cijfers van NielsenIQ (vakpers)
https://www.levensmiddelenkrant.nl/een-op-de-acht-albert-heijn-bezoeken-gaat-samen-met-een-lidl-bezoek Levensmiddelenkrant met bezoekdata van Accurat (vakpers)
https://hiiper.nl/nieuws/hiiper-supermarkt-kwartaalmonitor-q2-2026/ Hiiper (marktonderzoeker)
https://www.agf.nl/article/9871801/jumbo-ziet-omzet-en-marktaandeel-groeien-in-eerste-helft-2026/ AGF.nl op basis van een persbericht van Jumbo (vakpers)
https://retailtrends.nl/news/80013/jumbo-ziet-omzet-met-4-procent-stijgen-en-marktaandeel-groeien RetailTrends over Jumbo, deels achter betaalmuur (vakpers)
https://www.dividendnieuws.be/2026/12/colruyt-koersdaling-winstwaarschuwing.html Dividendnieuws over Colruyt (pers)
https://www.retaildetail.nl/news/food/colruyt-blijft-marktaandeel-inleveren-lastige-tweede-jaarhelft-verwacht/ RetailDetail over Colruyt, deels achter betaalmuur (vakpers)
https://www.esmmagazine.com/retail/colruyt-group-reports-positive-h1-results-in-a-challenging-market-328451 ESM Magazine over Colruyt (vakpers)
https://www.retaildetail.be/nl/news/food/delhaize-albert-heijn-en-bol-winnen-marktaandeel-in-belgie/ RetailDetail met uitspraken van de topman van Ahold Delhaize (vakpers)
```
~~~~

## Ahold Delhaize, Sonnet 5.6

~~~~markdown
**Ziet**
De concurrentie doet het wisselend. In de VS groeit Walmart duidelijk harder dan Ahold Delhaize. Ahold ligt voor op Albertsons, maar een voorsprong op Kroger is niet aangetoond.

| VS, laatste kwartaal | Vergelijkbare omzet, zonder brandstof | Apotheekeffect | Resultaat t.o.v. jaar eerder |
|---|---|---|---|
| Ahold VS, Q3 | +0,5% [1] | −0,6 pp | onderliggende marge −0,3 pp |
| Walmart VS, t/m 30-10 | +2,9% [3] | ≈ −0,7 pp | bedrijfsresultaat +9% [4] |
| Kroger, t/m 7-11 | +0,1% [5] | −1,43 pp | aangepast resultaat $1,09 → 1,12 mld |
| Albertsons, t/m 12-9 | −0,8% [6] | −1,2 pp [7] | bedrijfsresultaat $295 → 175 mln |

In Europa verliest Colruyt terrein: marktaandeel 28,2% tegen 28,5%, en voor het boekjaar verwacht het 5–10% lagere bedrijfswinst [8]. Jumbo meldde over het eerste halfjaar 20,0% aandeel en 4,0% meer omzet [9].

**Ahold als geheel, Q3** [1]: omzet €23,1 miljard (+1,9% bij constante koersen), vergelijkbaar +1,2%, volgens het bedrijf met meer volume; onderliggende marge 4,1% (−0,1 pp).
- Prijsverlagingen drukten samen met energie de VS-marge; Europa bleef op 4,0%. Het bedrag is open.
- Eieren, een ziekte-uitbraak bij groente en lagere voedselbonnen kostten 0,9 pp groei; het winsteffect is open. Apotheekprijzen kostten 0,4 pp, zonder verwacht materieel winsteffect.
- Eenmalig, vooral een Amerikaanse pensioenafwikkeling: €30 miljoen bovenop het onderliggende resultaat.
- Cyberaanval: voor Q4 verwacht Ahold €200–250 miljoen minder omzet en €75–100 miljoen minder onderliggend bedrijfsresultaat.

**Klanten**
1. **Behoefte:** huishoudens met krap budget willen betaalbaarheid zonder kwaliteit en gemak te verliezen [2].
2. **Alternatief:** discounters en prijsspelers; het verslag noemt overstappen een risico ([jaarverslag 2025, p. 76](aimm:a359-t11)).
3. **Gedrag:** Walmart kreeg 1,5% meer transacties [4]. Ahold meldt aandeelwinst bij vier van vijf Amerikaanse merken [2]. Na de hack zakte Albert Heijn in week 42 van circa 37% naar 28%; Jumbo steeg van circa 20% naar 24% [10]. Dat was verstoring, geen prijskeuze.
4. **Mogelijke verklaring:** prijs; bij Colruyt ook zondagsopening bij concurrenten [11].
5. **Sterkste tegenspraak:** tel ik het apotheekeffect terug (eigen, grove som), dan komt Kroger op circa 1,5% en Ahold VS op circa 1,1%.
6. **Nog te blijken:** of Albert Heijn volledig herstelt. Week 43 liet deels herstel zien [12]; op 4 november zei de financieel directeur "bijna terug op normaal" [2].

**Staat vast**
Bij Ahold was de operationele marge [3,84%](aimm:a02d-73) (berekend) in 2025, tegen [4,39%](aimm:a02d-85) (berekend) in 2021.

**Wankel**
Kwartalen en definities verschillen. Marktaandelen zijn metingen of bedrijfsclaims.

**Let op**
Vergelijkbare omzet Ahold VS in Q1 2027: onder 1% bevestigt de achterstand op Walmart, vanaf 2% wordt mijn lezing te somber.

**Hardheid**
Zacht als vergelijking. De omzetcijfers zijn door de bedrijven gerapporteerd; marge en kostprijsverhouding zijn door AIMM berekend.

**Bronnen**
1. [Ahold, Q3-bericht, 4-11-2026](https://newsroom.aholddelhaize.com/ahold-delhaize-reports-resilient-q3-2026-results-and-updates-2026-guidance-to-reflect-business-disruption-caused-by-recent-cybersecurity-incident/)
2. [Investing.com, Ahold-call, 4-11-2026](https://www.investing.com/news/transcripts/earnings-call-transcript-ahold-delhaize-q3-2026-sales-rise-as-shares-gain-93CH-4998146)
3. [Walmart, 19-11-2026](https://corporate.walmart.com/news/2026/11/walmart-releases-q3-fy27-earnings)
4. [Shelby Report, 19-11-2026](https://theshelbyreport.com/2026/11/19/walmart-u-s-comps-rise-2-9-in-q3-as-e-commerce-grows-23/)
5. [Kroger bij SEC, 3-12-2026](https://www.sec.gov/Archives/edgar/data/0000056873/000110465926134087/tm2630942d1_ex99-1.htm)
6. [Albertsons bij SEC, 13-10-2026](https://www.sec.gov/Archives/edgar/data/0001646972/000164697226000059/aciq226earningsrelease.htm)
7. [Motley Fool, Albertsons-call, 13-10-2026](https://www.fool.com/earnings/call-transcripts/2026/10/13/albertsons-aci-q2-2026-earnings-call-transcript/)
8. [DH/Belga, 15-12-2026](https://www.dhnet.be/dernieres-depeches/2026/12/15/colruyt-lance-un-nouvel-avertissement-sur-resultats-KEY6TORYLNC5LEDDUE6KDMAPB4/)
9. [Jumbo, 9-9-2026](https://www.jumbo.com/nieuws/moderne-winkels-tevreden-klanten-en-focus-op-prijs-zorgen-voor-stijging-marktaandeel-jumbo/)
10. [RetailDetail, Hiiper-cijfers, 20-10-2026](https://www.retaildetail.nl/news/food/jumbo-en-picnic-profiteerden-meest-van-cyberhack-albert-heijn/)
11. [Test Aankoop, 16-12-2026](https://www.test-aankoop.be/invest/beleggen/aandelen/artikels/2026/12/colruyt-winstwaarschuwing-marktaandeel-kosten)
12. [AGF, 29-10-2026](https://www.agf.nl/article/9887346/albert-heijn-herstelt-na-cyberincident-picnic-groeit-verder/)

**De vergelijking die mijn lezing draagt**
De vier Amerikaanse kwartalen uit 2026 hierboven. Uit het pakket: kostprijs per 100 omzet [73,46 per 100 omzet](aimm:a02d-86) (berekend) in 2025 tegen [72,64 per 100 omzet](aimm:a02d-90) (berekend) in 2021. Dat bewijst op zichzelf niets over prijsmacht ([Klant en concurrentie](aimm:klant)).

**Wat ik miste**
Gelijke weken en correcties, marktaandelen van één meter per land, cijfers van Aldi en Lidl in de VS, en Albert Heijns aandeel na week 43.

```herkomst
https://newsroom.aholddelhaize.com/ahold-delhaize-reports-resilient-q3-2026-results-and-updates-2026-guidance-to-reflect-business-disruption-caused-by-recent-cybersecurity-incident/ Ahold Delhaize (onderneming zelf)
https://www.investing.com/news/transcripts/earnings-call-transcript-ahold-delhaize-q3-2026-sales-rise-as-shares-gain-93CH-4998146 Investing.com (pers, uitschrift van Ahold-call)
https://www.sec.gov/Archives/edgar/data/0000056873/000110465926134087/tm2630942d1_ex99-1.htm Kroger, ingediend bij de SEC (toezicht)
https://stock.walmart.com/_assets/_584724612834b84e661f0caf26ece998/walmart/db/938/10001/presentation/Earnings_Presentation_(FY27_Q3).pdf Walmart (onderneming zelf, niet leesbaar)
https://www.sec.gov/Archives/edgar/data/0001646972/000164697226000059/aciq226earningsrelease.htm Albertsons, ingediend bij de SEC (toezicht)
https://www.fool.com/earnings/call-transcripts/2026/11/19/walmart-wmt-q3-2027-earnings-call-transcript/ Motley Fool (pers, uitschrift van Walmart-call)
https://www.agf.nl/article/9856228/aldi-nettorama-en-picnic-winnen-opnieuw-marktaandeel-in-q2-2026/ AGF (vakpers, Hiiper-cijfers)
https://www.esmmagazine.com/retail/colruyt-group-reports-positive-h1-results-in-a-challenging-market-328451 ESM Magazine (vakpers)
https://www.jumbo.com/nieuws/moderne-winkels-tevreden-klanten-en-focus-op-prijs-zorgen-voor-stijging-marktaandeel-jumbo/ Jumbo (onderneming zelf)
https://www.fool.com/earnings/call-transcripts/2026/10/13/albertsons-aci-q2-2026-earnings-call-transcript/ Motley Fool (pers, uitschrift van Albertsons-call)
https://www.foodpersonality.nl/branche-cijfers/branche-cijfers/20511/hiiper-cyberaanval-drukt-marktaandeel-albert-heijn-vooral-jum Foodpersonality (vakpers, Hiiper-cijfers)
https://corporate.walmart.com/news/2026/11/walmart-releases-q3-fy27-earnings Walmart (onderneming zelf)
https://theshelbyreport.com/2026/11/19/walmart-u-s-comps-rise-2-9-in-q3-as-e-commerce-grows-23/ The Shelby Report (vakpers)
https://www.retaildetail.nl/news/food/jumbo-en-picnic-profiteerden-meest-van-cyberhack-albert-heijn/ RetailDetail (vakpers)
https://www.foodpersonality.nl/branche-cijfers/branche-cijfers/20533/herstel-marktaandeel-albert-heijn-na-cyberincident Foodpersonality (vakpers, Hiiper-cijfers)
https://www.agf.nl/article/9887346/albert-heijn-herstelt-na-cyberincident-picnic-groeit-verder/ AGF (vakpers, Hiiper-cijfers)
https://www.test-aankoop.be/invest/beleggen/aandelen/artikels/2026/12/colruyt-winstwaarschuwing-marktaandeel-kosten Test Aankoop (consumentenorganisatie, beleggersartikel)
https://www.dhnet.be/dernieres-depeches/2026/12/15/colruyt-lance-un-nouvel-avertissement-sur-resultats-KEY6TORYLNC5LEDDUE6KDMAPB4/ DH met persbureau Belga (pers)
```
~~~~

## Shell, Opus 5.6

~~~~markdown
**Ziet** – Nee. Olie hielp flink in 2026, maar raffinage en handel droegen het meest bij.

- **2025:** De winst voor aandeelhouders steeg van [16.094 miljoen USD](aimm:6d8a-56) naar [17.837 miljoen USD](aimm:6d8a-52), ondanks lagere olieprijzen. Zonder bijzondere posten en voorraadeffect daalde zij van 23.716 naar 18.529. De bijzondere posten krompen van −7,4 naar −0,1 miljard.¹
- **Negen maanden 2026:** De winst steeg van 13.703 naar 28.573, de aangepaste winst van 15.273 naar 27.565.²

| Aangepaste winst, miljoen USD² | Verschil (eigen berekening) | Oorzaak |
|---|---|---|
| Chemie en producten | +7.540 | productmarges +7.031 |
| Olie- en gaswinning | +3.179 | prijzen en marges +4.137; kosten −433; afschrijving −345 |
| Geïntegreerd gas | +1.183 | prijs en handel +3.783; volume −1.279; belasting −583; kosten −508 |
| Marketing | +411 | kosten −168 |
| Hernieuwbaar | +675 | handelsmarges |
| Centraal | −928 | rente, belasting |

De groepsproductie daalde van 2.781 naar 2.593 duizend vaten per dag, vooral door Qatar.²

**Staat vast** – Het bedrijfsresultaat (afgeleid) daalde in 2025 van [29.992 miljoen USD](aimm:6d8a-11) naar [27.582 miljoen USD](aimm:6d8a-7). Dat herstel was dus niet operationeel.

**Wankel** – De prijspost bij winning is ongeveer een derde van de stijging, vooral olie. Voorraadherwaardering voegde circa 2,5 miljard toe (mijn afleiding).

**Let op** – De raffinagemarge steeg van $24 naar $42 per vat.³ Zakt chemie en producten onder 1 miljard per kwartaal terwijl de groep boven 8 miljard blijft, dan onderschat ik olie en gas. Gebruik aangepaste winst: Shell verwacht in het vierde kwartaal circa 6,4 miljard pensioenverlies, zonder kasuitgave.⁴

**Hardheid** – Deels geschat. Gerapporteerd: winsten en Shells oorzaken; 2026 is ongecontroleerd. AIMM leidde het bedrijfsresultaat af.

**Bronnen**
1. [Shell, jaarcijfers 2025, februari 2026](https://www.sec.gov/Archives/edgar/data/1306965/000162828026005600/q42025exhibit992.htm)
2. [Shell, negenmaandscijfers, 29 oktober 2026](https://www.sec.gov/Archives/edgar/data/1306965/000162828026068044/quarterlyexhibit992-q32026.htm)
3. [Shell-persbericht via StockTitan, 29 oktober 2026](https://www.stocktitan.net/news/SHEL/shell-plc-publishes-third-quarter-2026-press-99o9wao6z6oi.html)
4. [Motley Fool, 29 oktober 2026](https://www.fool.com/investing/2026/10/29/shell-profit-leans-on-record-refining-margins-rapid-earnings-reaction/)

**De vergelijking die mijn lezing draagt** – Winst voor aandeelhouders tegenover bedrijfsresultaat, 2024–2025.

**Wat ik miste** – De splitsing tussen raffinage en handel, het olieaandeel bij gas en de oorzaken opgeteld per groep.

```herkomst
https://www.sec.gov/Archives/edgar/data/1306965/000162828026068044/quarterlyexhibit992-q32026.htm Shell, negenmaandscijfers 2026, ingediend bij de SEC (toezicht)
https://www.sec.gov/Archives/edgar/data/1306965/000162828026005600/q42025exhibit992.htm Shell, jaarcijfers 2025, ingediend bij de SEC (toezicht)
https://www.sec.gov/Archives/edgar/data/0001306965/000162828026050763/shel-20260630.htm Shell, halfjaarcijfers 2026, ingediend bij de SEC (toezicht)
https://www.sec.gov/Archives/edgar/data/0001306965/000117184326006483/f6k_100726.htm Shell, vooruitblik derde kwartaal 2026, ingediend bij de SEC (toezicht)
https://www.stocktitan.net/news/SHEL/shell-plc-publishes-third-quarter-2026-press-99o9wao6z6oi.html StockTitan, persbericht van Shell overgenomen (pers)
https://uk.finance.yahoo.com/news/shell-plc-publishes-third-quarter-070100683.html Yahoo Finance, persbericht van Shell overgenomen (pers)
https://investingnews.com/shell-plc-publishes-third-quarter-2025-press-release/ Investing News Network, persbericht van Shell overgenomen (pers)
https://www.fool.com/investing/2026/10/29/shell-profit-leans-on-record-refining-margins-rapid-earnings-reaction/ The Motley Fool (pers)
https://www.eia.gov/outlooks/steo/ EIA, energievooruitzicht december 2026 (Amerikaanse overheid)
```
~~~~
