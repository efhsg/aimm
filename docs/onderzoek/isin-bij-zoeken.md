# Een ISIN vinden voor elke zoektreffer

Onderzoek van 31 december 2026 voor Mijn aandelen. Dit is het terugvalscenario en de
bronproef. [AIMM #341](http://localhost:8503/template-chain-run/detail?id=936&p=36)
legt vast wat van dit voorstel is gebouwd en vrijgegeven.

## Advies

Laat AIMM bij elke onvolledige treffer zelf naar het ISIN zoeken, ook met een beursfilter.
Een tweede bron levert mogelijke nummers. De server controleert voor elk nummer of het bij
precies dat effect op die beurs hoort. Zo mag één aandeel op meer beurzen staan en kunnen
twee aandelenklassen van één bedrijf verschillende nummers houden.

De beslissing werkt voor alle zoekresultaten. De beschikbare bronnen zullen niet ieder
effect dekken. Bewaar in dat geval de treffer en vertel de belegger wat nog onzeker is.

## Hoe anderen dit oplossen

| Systeem | Aanpak | Betekenis voor AIMM |
|---|---|---|
| [Interactive Brokers](https://www.interactivebrokers.com/docs/tws-api/contracts/introduction) | Zoeken kan met symbool, effecttype, beurs en valuta. Voor volgende verzoeken adviseert IBKR het contractnummer en de beurs. | Bewaar de gekozen notering apart van het effect. |
| [LSEG Tick History](https://developers.lseg.com/en/article-catalog/article/isin-ric-conversion-tick-history-rest-api) | Kan voor één ISIN meerdere beursgebonden codes teruggeven. De beurs maakt de selectie specifiek. | Controleer de daadwerkelijk gekozen code, ook als het aandeel elders zijn primaire notering heeft. |
| [QuantConnect](https://www.quantconnect.com/docs/v2/writing-algorithms/key-concepts/security-identifiers) | Een interne identiteit blijft bruikbaar als de ticker verandert. | Laat een nieuw gebruik van een ticker de geschiedenis van een ander aandeel niet overschrijven. |
| [OpenFIGI](https://www.openfigi.com/api/documentation) | Onderscheidt onder meer aandelenklasse en handelsplaats. De [API geeft geen beschermde identificaties van derden terug](https://www.openfigi.com/about/faq). | Een FIGI kan een koppeling helpen toetsen. De dienst levert het ontbrekende ISIN zelf niet. |
| [yfinance](https://github.com/ranaroussi/yfinance/blob/main/yfinance/base.py#L3180-L3231) | De experimentele ISIN-functie raadpleegt de zoeksuggesties van Business Insider. | Dezelfde openbare route gaf in deze proef HTTP 404 voor Microsoft, Alphabet, ASML, Acuity en Arcutis. Ongeschikt als vaste afhankelijkheid. |

De bruikbare overeenkomst is de scheiding tussen bedrijf, effect en notering. Voor
AIMM volstaan hiervoor de bestaande bedrijfsidentificatie, het ISIN en de noteringscode.
Een contractnummer van een broker zou pas helpen als AIMM ook diens gegevens gebruikt.

## Beslissing per notering

| Wat weet AIMM? | Wat doet AIMM? | Wat kan de belegger? |
|---|---|---|
| EODHD geeft één geldig, consistent ISIN | Behoud de volledige treffer. Geen aanvullende bronvraag. | Direct kiezen. |
| De belegger heeft een volledig geldig ISIN ingevoerd | Controleer de bestaande koppeling met de exacte noteringscode. Een zoekmatch alleen bewijst niets. | Kiezen zodra bevestigd, ook als de andere bron uitvalt. |
| ISIN ontbreekt bij zoeken op naam of ticker | Vraag bij een onafhankelijke bron kandidaten op volgens de routes hieronder. Toets iedere kandidaat met [EODHD ID Mapping](https://eodhd.com/financial-apis/id-mapping-api-cusip-isin-figi-lei-cik-%E2%86%94-symbol) op volledig ISIN. | Zonder extra invoer kiezen als precies één geldig ISIN de code bevestigt en er geen tegenspraak is. |
| Meerdere nummers blijven mogelijk of een bron spreekt de koppeling tegen | Geen bewijs voor die notering afgeven. Laat de andere treffers intact. | De melding geeft aan dat de notering niet eenduidig is. Geen andere klasse automatisch voorselecteren. |
| Geen kandidaat of geen bevestiging | Laat zien voor welke notering het bewijs ontbreekt. | Andere bevestigde notering kiezen of zelf een volledig ISIN laten controleren. |
| Bron onbereikbaar, antwoord afgekapt of onleesbaar | Behandel uitval als onzekerheid. Laat de zoekactie begrensd eindigen en behoud onafhankelijk bevestigde treffers. | Later opnieuw zoeken of de bestaande ISIN-route gebruiken als die beschikbaar is. |
| EODHD levert helemaal geen zoekresultaat | Er is geen noteringscode om te controleren. Onderscheid een storing van geen resultaat. | Zoekterm of beurs aanpassen, of na een storing opnieuw proberen. |

Een geldig controlecijfer bewijst alleen de vorm. Een ticker kan op een andere beurs of
later voor een ander aandeel worden gebruikt. Naam, valuta, CIK en LEI kunnen helpen bij
het zoeken. Geen daarvan bewijst de aandelenklasse. Neem evenmin het ISIN van het
onderliggende aandeel over voor een verhandelbaar certificaat.

## Waar komen kandidaten vandaan?

1. **Register van financiële instrumenten.** Vraag bij de specifieke noteringscode de
   LEI van de uitgevende instelling op. Zoek daarmee aandelen en certificaten in
   [ESMA FIRDS](https://registers.esma.europa.eu/publication/searchRegister?core=esma_registers_firds).
   Neem alleen relevante, actuele effecten mee. Dezelfde vraag werkt voor Europese en
   Amerikaanse emittenten wanneer het register het effect kent. De [reikwijdte van
   FIRDS](https://www.esma.europa.eu/publications-and-data/interactive-single-rulebook/mifir/article-27-obligation-supply-financial)
   verklaart waarom alleen deze route onvoldoende is.
2. **Aanvullende identificatie.** Probeer bij ontbrekende LEI, een gat in het register
   of storing een onafhankelijke opvraag op beurs én symbool. Gebruik waar beschikbaar
   een officiële effectenlijst van de beurs. Voor Amerikaanse noteringen geeft de
   [officiële kwartaallijst van de SEC](https://www.sec.gov/rules-regulations/staff-guidance/official-list-section-13f-securities)
   mogelijke CUSIP's op naam en effecttype. De [SEC-bestanden over mislukte leveringen](https://www.sec.gov/data-research/sec-markets-data/fails-deliver-data)
   geven aanwijzingen op ticker. Leid de landcode nooit alleen af uit het land
   van de beurs. Een nummer dat AIMM afleidt blijft een kandidaat tot bevestiging.
3. **Resterende hiaten.** Een onafhankelijke leverancier met instrumentgegevens per
   beurs en aandelenklasse kan ontbrekende kandidaten leveren. De [FMP-profielen](https://site.financialmodelingprep.com/developer/docs)
   zijn via de onderzoeksverbinding beproefd voor Amerikaanse tickers. AIMM heeft zelf
   geen FMP-sleutel. De proef met MSF.DE en AD.AS leverde via die verbinding geen
   bruikbaar antwoord. Maak wereldwijde dekking of een betaald abonnement daarom geen
   stilzwijgende aanname. Een fondspositie is hooguit een extra aanwijzing.

Stop zodra de koppeling vaststaat. Een expliciete tegenspraak blijft staan, ook als een
volgende dienst wél een nummer geeft. Deel binnen een zoekactie dezelfde opvraag voor
gelijke LEI's en ISIN's. Beperk wachttijd en gelijktijdige verzoeken. Bij veel treffers
mag uitstel van een controle nooit betekenen dat het eerste nummer wint.

Ophalen leest de bronnen. De applicatie coördineert de opvragen. De bestaande
[noteringsregels](../../backend/aimm/noteringen.py) beoordelen de gezamenlijke gegevens.
De server geeft alleen voor een volledige, bevestigde keuze het bestaande bewijs af.
Toon waar een aanvulling vandaan komt en houd bron, peildatum en exacte code bij de
controle herleidbaar. Een eerdere koppeling kan opnieuw helpen zoeken, maar bewijst na
een ticker- of ISIN-wissel de actuele identiteit niet. Herstel van de zoekkeuze verandert
geen eerder opgeslagen aandelen, koersen of identificatie van jaarstukken.

## Bronproef

Live met EODHD Search, type stock, maximaal 50 resultaten. ID Mapping op de code
leverde waar beschikbaar de LEI. De proef gebruikte vervolgens de FIRDS-vraag uit
[Ophalen](../../backend/aimm/ophalen/esef.py) voor gewone en preferente aandelen en
certificaten, met de LEI als ingang. Controle gebeurde in de andere richting met
`filter[isin]` en de volledige code in het antwoord.

| Invoer of grensgeval | Waarneming | Gevolg voor de keuze |
|---|---|---|
| Microsoft, VS en afzonderlijk Xetra | Search laat beide ISIN's leeg. Eén LEI geeft zes actuele FIRDS-kandidaten. US5949181045 bevestigt onder meer MSFT.US en MSF.XETRA. | Beide filters moeten zelfstandig werken. |
| Microsoft, Frankfurt | MSF.F hoort bij US5949181045. Het certificaat MSF0.F hoort bij CA59516M1041. | Houd beide effecten gescheiden. |
| GOOG, VS | Tien verschillende FIRDS-kandidaten bij dezelfde LEI. US02079K1079 bevestigt GOOG.US en US02079K3059 bevestigt GOOGL.US. | Bij uitval van één bevestiging alleen de andere klasse aanbieden. |
| ASML, VS | FIRDS noemt beide nummers. USN070592100 bevestigt ASML.US, NL0010273215 bevestigt ASMLF.US. | Het Nederlandse nummer niet overnemen voor de New York Registry Shares. |
| Alibaba | FIRDS noemt onder meer KYG017191142 en het certificaat US01609W1027. Alleen het laatste is hier bevestigd voor BABA.US. | De ADR apart behandelen. |
| Acuity en Arcutis | AYI.US en ARQT.US hebben bij EODHD geen ISIN of LEI en ontbreken in beide onderzochte SEC-bestanden. FMP gaf voor AYI het door EODHD bevestigde US00508Y1029. | Ook zonder LEI een tweede ingang houden. |
| Nike | FIRDS via LEI liep in de proef tegen een time-out aan. De SEC-bestanden noemen voor NKE de CUSIP 654106103. | Een bronstoring heeft een andere betekenis dan geen effect gevonden. |

### Wat levert de officiële effectenlijst op?

De [13(f)-lijst van het derde kwartaal van 2026](https://www.sec.gov/files/investment/13flist2026q3.txt)
noemt zowel Acuity (00508Y102) als Arcutis (03969K108). EODHD bevestigde met
US00508Y1029 en US03969K1088 respectievelijk AYI.US en ARQT.US. Beide waren zo te
vinden zonder FMP of LEI. Microsoft en de twee gewone Alphabet-klassen staan er ook in.

De lijst geeft naast de CUSIP de emittent en het type effect. Een naam kan afgekort
zijn en de ticker ontbreekt. Lees de meest recente lijst en houd onder andere opties
en geschrapte regels buiten de kandidaten voor gewone aandelen. Een kwartaalpublicatie
kan achterlopen. Ook bij precies één naamtreffer blijft controle van de notering nodig.

### Hoeveel levert de SEC-lijst met mislukte leveringen op?

Neem uit de [SEC-tickerlijst](https://www.sec.gov/files/company_tickers_exchange.json)
de unieke NYSE- en Nasdaq-tickers van één tot vijf hoofdletters. Tel per ticker de
verschillende CUSIP's in het nieuwste bestand waarin hij voorkomt, eerst
`cnsfails202611b`, daarna `cnsfails202611a`. De onderzochte afleiding vraagt één
nummer van negen posities met een cijfer vooraan en achteraan.

| Uitkomst | Tickers |
|---|---:|
| Eén kandidaat volgens die regel | 5.181 |
| Wel aanwezig, geen unieke kandidaat volgens die regel | 1.240 |
| Afwezig in beide bestanden | 597 |
| **Totaal** | **7.018** |

Dat is 73,8% met een kandidaat in deze selectie. De telling omvat ook andere effecten
dan gewone aandelen en zegt niets over het percentage definitief bevestigde ISIN's.
De SEC registreert hier leveringsproblemen. Een ticker kan dus de volgende maand uit
de bestanden verdwijnen terwijl het aandeel gewoon verhandelbaar blijft.

Het [dagbestand van State Street](https://www.ssga.com/library-content/products/fund-data/etfs/emea/holdings-daily-emea-en-spyi-gy.xlsx)
van 29 december gaf Microsoft, beide Alphabet-klassen en Arcutis. Een fonds kan
posities verkopen. Ook deze bron is daarmee ongeschikt als enige basis.
