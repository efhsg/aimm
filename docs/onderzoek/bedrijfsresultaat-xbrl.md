# Wanneer kan AIMM het bedrijfsresultaat uit XBRL afleiden?

Bronproef van 18 december 2026 voor reguliere ondernemingen. Alle bedragen
in miljoenen van de vermelde verslagvaluta. De voorbeelden zijn controles,
geen regels per onderneming.

**Advies.** Behoud de rechtstreeks gerapporteerde maat. Aanvaard een extra
uitkomst alleen als de publicatie het operationele subtotaal economisch
afbakent én de bedragen controleerbaar aansluiten. Bij Shell blijft dit
subtotaal open. De [ontbrekende kapitaalomloop](../../.ai/bugfix/.archive/balans-zonder-bedrijfsresultaat/report.md)
is los daarvan herstelbaar.

De [definitie van AIMM](../theorie/ondernemingen/doel-en-gegevens.md#benodigde-gegevens)
vraagt het geconsolideerde bedrijfsresultaat na afschrijvingen en
aandelenbeloning, vóór financiering en winstbelasting. Eén verkeerde teller
vertekent zowel de operationele marge als het [rendement op aangewend
kapitaal](../theorie/ondernemingen/rekenkader.md#historische-verdienkracht).
Een zelfgekozen afbakening zou een schatting zijn. Die hoort buiten deze
historische reeks.

## Wat de bronproef laat zien

### Shell 2025 · USD · twee sluitende berekeningen met een andere betekenis

In de Nederlandse ESEF-deponeringen over 2021–2025 ontbreekt
`ifrs-full:ProfitLossFromOperatingActivities`. In alle vijf rekenstaten
trekt Shell `OperatingExpense` van `RevenueAndOtherIncome` af om tot
`ProfitLossBeforeTax` te komen. Controleer voor 2025 de [feiten](https://filings.xbrl.org/21380068P1DRHMJ8KU70/2025-12-31/ESEF/NL/0/shel-2025-12-31-en.json)
en `shel-2025-12-31_cal.xml` in het [rapportpakket](https://filings.xbrl.org/21380068P1DRHMJ8KU70/2025-12-31/ESEF/NL/0/21380068P1DRHMJ8KU70-2025-12-31.zip)
van 12 maart 2026, in de geconsolideerde winst-en-verliesrekening.

- De totale baten van 273.731 bestaan uit omzet 266.886, resultaat uit
  deelnemingen en joint ventures 1.618 en `shel:InterestAndOtherIncome` 5.227.
- De lasten van 243.975 onder `ifrs-full:OperatingExpense` bevatten volgens
  de rekenrelaties ook `ifrs-full:InterestExpense` van 4.671.
- Het verschil van 29.756 is de gerapporteerde winst vóór belasting.
  Een terugtelling van de rentelast laat rentebaten en overige baten staan.
  Verwijdering van de hele gemengde batenpost veronderstelt dat geen enkel
  onderdeel bij de bedrijfsvoering hoort. De rekenrelaties bewijzen dat niet.

Gevoeligheidsproef met dezelfde omzet en hetzelfde gemiddelde kapitaal
van 290.255. **Geen van beide regels is een geaccepteerd bedrijfsresultaat.**

| Veronderstelde afbakening | Teller | Marge | ROCE vóór belasting |
|---|---:|---:|---:|
| Winst vóór belasting plus rentelast | 34.427 | 12,90% | 11,86% |
| Omzet min lasten exclusief rente, dus ook zonder beide overige batenposten | 27.582 | 10,33% | 9,50% |

Het verschil van 6.845 verandert de ROCE met 2,36 procentpunt. Beide
berekeningen sluiten op de jaarrekening aan. De keuze tussen deze uitkomsten
vergt een inhoudelijke indeling van de baten. Ook een label als EBIT of een
aangepast managementresultaat levert die indeling niet vanzelf.

### Ahold Delhaize 2025 · EUR · het subtotaal langs twee kanten controleren

Voor 30 december 2024 tot en met 28 december 2025 rapporteert Ahold 3.542
onder `ifrs-full:ProfitLossFromOperatingActivities`. Laat dit bedrag bij het
narekenen buiten beschouwing. De [XBRL-feiten](https://filings.xbrl.org/724500C9GNBV20UYRX36/2025-12-28/ESEF/NL/0/aholddelhaize-2025-12-28-en.json)
en `aholddelhaize-2025-12-28_cal.xml` in het [rapportpakket](https://filings.xbrl.org/724500C9GNBV20UYRX36/2025-12-28/ESEF/NL/0/724500C9GNBV20UYRX36-2025-12-28.xbri)
geven in dezelfde resultatenrekening twee aansluitingen.

| Route | Berekening | Uitkomst |
|---|---|---:|
| Vanaf brutowinst | 24.514 + overige baten 460 − verkoopkosten 17.722 − algemene en beheerskosten 3.710 | 3.542 |
| Vanaf winst vóór belasting | 2.895 − netto financieel resultaat (−647) | 3.542 |

Het deelnemingsresultaat van 18 zit hier in een volgende stap naar het
resultaat uit voortgezette activiteiten. Aftrekken bij de tweede route zou
18 te weinig opleveren. De publicatie bepaalt waar de grens ligt.

**Afrondingsproef voor het vergelijkingsjaar 2024.** De eerste route geeft
23.805 + 431 − 17.192 − 4.261 = 2.783. De tweede geeft 2.222 − (−562) =
2.784. De XBRL-feiten hebben `decimals="-6"`, dus elk bedrag is op miljoenen
afgerond. De afwijking van één miljoen past binnen de afronding. Het
gerapporteerde bedrijfsresultaat van 2.784 blijft staan. Zonder dat feit
zouden deze twee berekeningen samen geen unieke uitkomst bewijzen.

### Verenigde Staten · boekjaar 2025 · USD

De controle gebruikt SEC Companyfacts per indiening en de door de SEC
weergegeven XBRL-staat. De losse Amerikaanse calculation-linkbases waren bij
de proef niet toegankelijk. De Amerikaanse proef toetst bedragen en begrippen,
geen automatische verwerking van die linkbases.

- [Apple, 10-K van 31 oktober 2025](https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/R3.htm),
  boekjaar tot 27 september. `us-gaap:OperatingIncomeLoss` is 133.050.
  Brutowinst 195.201 − operationele lasten 62.151 en winst vóór belasting
  132.729 − netto niet-operationeel resultaat (−321) bevestigen dit bedrag.
- [ExxonMobil, 10-K van 18 februari 2026](https://www.sec.gov/Archives/edgar/data/34088/000003408826000045/R3.htm),
  boekjaar tot 31 december. De staat toont geen overeenkomstig operationeel
  subtotaal. De 332.238 aan baten omvat 323.905 verkopen en overige
  operationele opbrengsten, 5.064 uit deelnemingen en 3.269 overige baten.
  In 290.970 lasten zit 603 rente. De som 41.268 + 603 maakt de
  classificatie van de baten niet duidelijk. Laat de maat open.

**Bewijsgrens.** Bij twee ondernemingen konden we een bekend subtotaal
narekenen. Bij de twee zonder dat subtotaal was de economische afbakening
onvoldoende onderbouwd. Deze gerichte proef heeft dus nog geen extra
bruikbaar bedrijfsresultaat aangetoond. Er volgt geen dekkingspercentage
voor de hele portefeuille uit.

## Generieke beslisregel voor normalisatie

1. **Bepaal de reikwijdte.** Werk binnen één publicatie, de geconsolideerde
   jaarstaat, dezelfde onderneming, periode, activiteiten, dimensies, valuta
   en schaal. Volg de verslaggevingsgrondslag en taxonomieversie. Behandel
   vergelijkingscijfers per publicatie voordat de bestaande jaarselectie
   herzieningen vergelijkt. Combineer geen posten van verschillende versies.
2. **Neem het passende directe feit.** Geef voorrang aan
   `ifrs-full:ProfitLossFromOperatingActivities` of `us-gaap:OperatingIncomeLoss`.
   Behoud ook nul en verlies. Een ontbrekend rekenbestand maakt een
   zelfstandig bruikbaar feit niet ongeldig. Een inhoudelijk conflict,
   bijvoorbeeld twee strijdige waarden voor exact dezelfde context, blijft
   zichtbaar en mag niet via een andere route worden weggerekend.
3. **Onderzoek alleen bij afwezigheid een alternatief.** Een eigen subtotaal
   is gerapporteerd als de publicatie de waarde geeft. Accepteer het alleen
   als definitie, positie in de groepsstaat en rekenrelaties dezelfde
   operationele grens aantonen. Een [breder of smaller ESEF-anker](https://www.esma.europa.eu/sites/default/files/library/esma32-60-254_esef_reporting_manual.pdf#page=45)
   of overeenkomst in naam bewijst geen gelijkheid. Een nog onbekende betekenis
   blijft open, zonder handmatige koppeling per uitgever.
4. **Leid alleen een eenduidig begrensd ontbrekend bedrag af.** De veiligste
   eerste kandidaat is een expliciet operationeel knooppunt in de rekenstaat
   zonder bruikbaar getal. Eis een volledige uitsplitsing tot dit subtotaal
   en een afzonderlijke aansluiting op de gerapporteerde winst vóór belasting.
   Gebruik de effectieve relaties, gewichten en tekens van die staat. Controleer
   per route dat alle relevante regels uit de presentatie precies eenmaal
   meetellen. Tel nooit een totaal én zijn onderdelen. Een ontbrekende
   component is geen nul. Een gemengde post die de grens kruist, een onduidelijke
   consolidatie of twee verschillende afbakeningen blokkeren de afleiding.
5. **Controleer de aansluiting.** Gebruik de nauwkeurigheid van de bronfeiten
   volgens [XBRL Calculations 1.1](https://www.xbrl.org/guidance/adopting-calc1-1/).
   Houd bij herhaling van hetzelfde feit rekening met duplicaten. Overlap
   van afrondingsintervallen kan een afwijking verklaren. Bij verschillende
   uitkomsten zonder uniek te verantwoorden bedrag blijft de afleiding open.
   Middelen of een vaste procenttolerantie zou schijnzekerheid geven.
6. **Bewaar de reden en herkomst.** Onderscheid rechtstreeks gerapporteerd,
   eigen gerapporteerd subtotaal, afgeleid en open. Leg bij afleiding de
   bronfeiten, context, publicatie, rekenrelaties, tekens en controle vast.
   Bij een blokkade ziet de belegger de concrete oorzaak en blijven omzet,
   balans en zelfstandig berekenbare maten staan.

De dubbele aansluiting is een voorzichtige keuze van AIMM voor afleidingen.
XBRL zelf garandeert geen volledige economische uitsplitsing. Tegengestelde
weggelaten posten kunnen elkaar exact opheffen.

## Wat is de kleinste duurzame stap?

Herstel eerst de balansselectie. Laat daarna in de [normalisatie van reguliere
ondernemingen](../../backend/aimm/normalisatie/ondernemingen/) onderscheid maken
tussen afwezig en tegenstrijdig bewijs. Bijvoorbeeld voor Shell kan de melding
luiden “Geen afzonderlijk bedrijfsresultaat. Rente en overige baten zijn
samengevoegd.” Toon die laatste zin alleen als de bron dat aantoont.

De [ESEF-lezer](../../backend/aimm/normalisatie/xbrl.py) kan al rekenrelaties en
ankers lezen. Voor de voorgestelde afleiding moeten onder meer de juiste
presentatie, rol en volledigheid nog aantoonbaar zijn. De bestaande functie
`sluit_aan` accepteert ook onvolledige uitsplitsingen bij een bekend totaal.
Zij kan dus niet zelfstandig een ontbrekend totaal bewijzen.
[SEC Companyfacts](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)
beperkt zich tot standaardbegrippen voor de hele onderneming. Voor eigen
begrippen en relaties is het XBRL-pakket van de betreffende indiening nodig.
Laat ophalen en opslaan daarvan pas uitbreiden bij bewezen meerwaarde.

**Besluit voor een vervolgproef.** Zoek vóór implementatie een echte publicatie
zonder passend standaardbedrag die de regel doorstaat. Vergelijk met een
onafhankelijk gelezen groepsstaat en herhaal bij een andere uitgever. Controleer
dat weglaten van een kostenpost, een tegengesteld teken of een conflicterend
feit de afleiding blokkeert. Behoud de directe uitkomsten en de twee open
gevallen uit deze proef zolang de bronbasis gelijk blijft. Zonder aantoonbare
extra dekking volstaat de betere uitleg.

De beslisregel is herbruikbaar. Een permanente garantie op een bedrag voor
ieder aandeel is onmogelijk. [IFRS 18](https://www.ifrs.org/issued-standards/list-of-standards/ifrs-18-presentation-and-disclosure-in-financial-statements/)
introduceert een gedefinieerd operationeel subtotaal voor boekjaren die
beginnen vanaf 1 januari 2027, met eerdere toepassing toegestaan.
Controleer bij overgang de feitelijk toegepaste grondslag, taxonomie en
herziene vergelijkingscijfers. Het afzonderlijke resultaat vóór financiering
en winstbelasting kan ook beleggingsresultaat bevatten. Historische hiaten
verdwijnen daardoor niet vanzelf.
