# Mijn aandelen per sector

**Status:** accepted · op de [roadmap](../../../../docs/roadmap.md)

## Resultaat

**Welke van mijn aandelen zitten in dezelfde sector en industrie?** In **Mijn aandelen** staan mijn
aandelen per GICS-sector bij elkaar, met bij elk aandeel zijn GICS-industrie. Zo zie ik waar mijn
lijst geconcentreerd is en welke ondernemingen voor een vergelijking in aanmerking komen.
Als de bron de onderneming bevestigt en de sector noemt, zie ik die sector al bij de eerste
opvraag, ook als een passend rekenmodel ontbreekt of het ophalen van de jaarstukken mislukt.

GICS is de sectorindeling van MSCI en S&P. AIMM ontvangt haar al via EODHD, voor Europese en
Amerikaanse ondernemingen. Mijn aandelen toont de namen letterlijk en neemt de sector over zonder
de combinatie met de industriegroep te toetsen. De indeling helpt zoeken en is
geen oordeel: dezelfde industrie bewijst niet dat twee ondernemingen vergelijkbaar zijn.
Volg het [ontwerp](../../../../docs/ontwerp/design.md).

## Schermontwerp

De voorbeelden zijn te bekijken op het [canvas](https://claude.ai/artifact/FqT42USXPSDumPaxUqjDXG) en staan ook in de repository:

- [Lijst](../../../../docs/ontwerp/mijn-aandelen-per-sector/lijst.html): één kaart met een kop per sector en een kolom Industrie.
- [Telefoon](../../../../docs/ontwerp/mijn-aandelen-per-sector/telefoon.html): de industrie staat voluit onder het aandeel.
- [Onzeker en herkomst](../../../../docs/ontwerp/mijn-aandelen-per-sector/onzeker-en-herkomst.html): de reden staat op de plek van
  de industrie. **Herkomst per aandeel** staat onderaan en is ingeklapt. Het voorbeeld waarin
  Voorbeeld NV wegens de industriegroep onder “Sector nog onbekend” staat, vervalt.
- [Variant met verdeling](../../../../docs/ontwerp/mijn-aandelen-per-sector/variant-verdeling.html): alleen ter keuze, geen onderdeel van deze stap.

## Bronproef

Gedeelde broncache, 27 december 2026. Alle 20 ondernemingen met EODHD-gegevens in het register hebben
een `GicSector` en een `GicIndustry`. Van de 13 aandelen in Mijn aandelen zijn dat er 12:

| GICS-sector | GICS-industrie | Aandelen |
|---|---|---|
| Communication Services | Entertainment | Netflix, Walt Disney |
| Communication Services | Interactive Media & Services | Alphabet |
| Consumer Discretionary | Distributors | Genuine Parts |
| Consumer Discretionary | Textiles, Apparel & Luxury Goods | Nike |
| Consumer Staples | Consumer Staples Distribution & Retail | Ahold Delhaize, Sligro |
| Energy | Oil, Gas & Consumable Fuels | Shell, TotalEnergies |
| Financials | Banks | Bank of America |
| Information Technology | Semiconductors & Semiconductor Equipment | ASML, Micron |

Van Alibaba staat geen levering in het register. Die indeling is dus onbekend.

De proef begrenst ook wat bruikbaar is:

- **Het fijnste niveau is onbetrouwbaar.** `GicSubIndustry` noemt Micron “Semiconductor Materials &
  Equipment”, terwijl Micron geheugenchips maakt. Stop daarom bij de industrie.
- **`Sector` en `Industry` van EODHD volgen een andere indeling.** Ahold Delhaize heet daar “Consumer
  Defensive”. Gebruik deze velden niet, ook niet als aanvulling.
- **De SIC-code van de SEC is geen alternatief.** Zij ontbreekt voor ondernemingen zonder SEC-indiening
  en noemt Netflix “Services-Video Tape Rental”.

## Afspraken

- **Bron.** Neem `GicSector`, `GicIndustry` en de ophaaldatum uit hetzelfde EODHD-bestand, het meest
  recent opgehaalde dat de onderneming bevestigt. Gebruik de namen letterlijk, zonder vertaling,
  eigen groepen, handmatige correctie of uitzondering per onderneming.
- **Eigenaar.** De indeling hoort bij de rapporterende onderneming. Normalisatie stelt haar vast uit
  het opgeslagen EODHD-bestand, Opslag bewaart haar en Rapportage toont haar. Een andere beursnotering van
  dezelfde onderneming verandert haar niet.
- **Los van de jaarstukken.** Opslag bewaart de bevestigde identificatie met haar bronbestand voor
  de indeling, ook als er geen jaarstukken volgen. Die identificatie alleen verdringt geen bestaande
  jaarcijfers of oordelen. De keuze tussen bank, verzekeraar en onderneming blijft gelijk.
- **Geen vaste lijst.** Een nieuwe of hernoemde sector of industrie verschijnt zonder aanpassing van de
  code. MSCI en S&P [wijzigen GICS in 2028](https://press.spglobal.com/2026-11-30-S-P-DOW-JONES-INDICES-AND-MSCI-ANNOUNCE-REVISIONS-TO-THE-GLOBAL-INDUSTRY-CLASSIFICATION-STANDARD-GICS-R-STRUCTURE-IN-2028).
- **Onzeker blijft open.** Zonder opgeslagen bronbestand, sector of bevestigde identiteit staat het aandeel onder
  “Sector nog onbekend”, met de reden.
  Voor de indeling van dat aandeel volstaat ook een exact overeenkomend ISIN in EODHD
  zonder identificatiefout, zelfs als LEI en CIK ontbreken. Dit bewijst geen koppeling
  met een ander ISIN en verandert de voorwaarden voor jaarcijfers niet.
  Ontbreekt alleen de industrie, dan blijft de sector staan.
  Maak onderscheid tussen nog niet opgevraagd, bezig met bijwerken en mislukt. Toon bij een mislukte
  opvraag of leesfout de vastgelegde oorzaak.
- **Alleen lezen.** Mijn aandelen openen haalt niets op bij een bron. Bestaande leveringen tonen hun
  indeling direct na de uitgave, zonder dat ik elk aandeel open of ververs.
- **Volgorde.** Sectoren staan op alfabet, met “Sector nog onbekend” onderaan. Binnen een sector staan
  aandelen op industrie en daarna op naam. Elke sectorkop noemt het aantal aandelen.
- **Herkomst.** Bij de lijst staat “Indeling: GICS via EODHD”. Per aandeel is de ophaaldatum te vinden.
- **Bestaande functies blijven gelijk.** Ticker, beurs, valuta, beslissing en de knoppen werken als nu.

## Acceptatietest eigenaar

1. Open **Mijn aandelen**. De 12 aandelen uit de bronproef staan onder de sector en met de industrie uit
   de tabel. De koppen Communication Services en Energy noemen 3 en 2 aandelen.
2. Zoek Alibaba. Zonder levering staat het onder “Sector nog onbekend”. Open **Verdienkracht** voor
   de eerste opvraag of kies daar na een fout **Opnieuw ophalen**. Bij bevestiging met sector staat
   Alibaba onder die sector. Mislukt daarna het ophalen van de jaarstukken, dan blijft de sector
   staan en toont **Verdienkracht** de fout. Mislukt de identificatie, dan blijft Alibaba onder
   “Sector nog onbekend” met dezelfde reden als op **Verdienkracht**.
3. Vergelijk Shell en Micron met het nieuwste EODHD-bestand dat de onderneming bevestigt. Sector en
   industrie zijn letterlijk gelijk aan `GicSector` en `GicIndustry`. De ophaaldatum is die van dat bestand.
4. Wijzig de beursnotering van een ingedeeld aandeel met behoud van het ISIN. Het staat direct in
   dezelfde sector, zonder nieuwe opvraag. Voeg een aandeel toe en verwijder het weer. De aantallen
   in de koppen kloppen steeds.
5. Open Bank of America, Shell en Netflix. Rekenmodel, cijfers en oordelen zijn gelijk aan vóór de uitgave.
6. Bekijk de lijst op een telefoon. Sector, industrie en knoppen zijn leesbaar en bruikbaar.
7. Vraag via **Verdienkracht** voor het eerst een aandeel zonder passend rekenmodel op. Als bewijs
   volstaat één EODHD-antwoord met bevestigde onderneming en ingevuld `GicSector`. Open **Mijn aandelen**
   opnieuw. De sector en ophaaldatum kloppen met het bewaarde bronbestand, ook zonder jaarstukken.
   Noemt de bron zoals bij Voorbeeld NV sector Industrials en industriegroep Banks, dan staat het
   aandeel onder Industrials.

## Buiten deze stap

- Een sectorgemiddelde of een oordeel op basis van de groep. Eén tot drie aandelen per sector dragen
  geen gemiddelde.
- Aandelen uit dezelfde industrie bovenaan bij **Vergelijk met…**. Dat is een logische vervolgstap.
- Een filter op sector. Bij 13 aandelen volstaan de koppen.
- Weging naar de omvang van mijn belang.
- De handmatige groepen en ophaalregels uit de oude AIM.

## Open

De gebruiksvoorwaarden van GICS en EODHD zijn niet onderzocht. Controleer ze voordat anderen dan Erwin
toegang krijgen tot AIMM.
