# Verdienkracht kan een achterhaalde balans of een willekeurige winst tonen

## Symptoom

Bij herzieningen kan de belegger een ROCE van 15% zien terwijl de opening
onzeker is. Bij twee correcties op dezelfde dag kan alleen een ander
dossiernummer de marge van 8% naar 10% laten springen. Beide fouten ontstaan
vóór de berekening. Ook een waarschuwing over de vergelijkbaarheid tussen
jaren maakt zo’n cijfer binnen het boekjaar niet betrouwbaar.

Gereproduceerd op 18 december 2026 op `main` (`2ebaa53`, publicatiekeuze 6)
met fictieve SEC Companyfacts via `normaliseer`, opslag en teruglezen als
JSON en `analyseer`. De [vorige reparatie](../balans-zonder-bedrijfsresultaat/report.md)
herstelde de omloop zonder bedrijfsresultaat. Die verbetering moet blijven.

## Oorzaak

- [Overnemen van een opening](../../../../backend/aimm/normalisatie/xbrl.py#L379)
  controleert wijzigingen vanaf de publicatie die de jaarbedragen bevestigt.
  De overgenomen slotstand kan ouder zijn. Een tussenliggende correctie
  valt dan buiten beeld.
- [Rangschikking](../../../../backend/aimm/normalisatie/xbrl.py#L425) gebruikt de
  referentie bij gelijke indieningsdatums. Bij SEC kan die sortering de
  gekozen winst bepalen. Bij twee gedateerde ESEF-versies met hetzelfde
  tijdstip kan zelfs bij gelijke bedragen de hele reeks uitvallen.
- [Losse correcties](../../../../backend/aimm/normalisatie/xbrl.py#L245) kunnen
  op grond van het verslagjaar van de indiening als uitsluitend de opening
  van het volgende jaar gelden. Dan blijft een mogelijk herzien slot in gebruik.

## Gewenst gedrag

Pas één bewijsregel toe op de eigen opgave, vergelijkende cijfers en elke
overgenomen stand. Een bedrag is bruikbaar voor een maat als alle op de
peildatum nog mogelijke geldige versies de benodigde bedragen en hun
vergelijkbaarheid onderbouwen. Een aantoonbaar vervangen versie valt af.
Een latere herhaling van alleen de omzet bevestigt geen balans en trekt
een eerder onderbouwde balans op zichzelf ook niet in.

1. Vergelijk dezelfde rapporterende groep, grondslag, betekenis, consolidatie,
   relevante dimensies, eenheid, schaal en werkelijke periode. Gebruik de
   taxonomie van de publicatie. Houd bedragen en bronprecisie intact.
   Gebruik voor ESEF de [xBRL-JSON-context](https://www.xbrl.org/Specification/xbrl-json/REC-2021-10-13/xbrl-json-REC-2021-10-13.html)
   en voor [SEC Companyfacts](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)
   alleen de beschikbare informatie. Veronderstel geen ontbrekende context.
2. Bewaar per jaarbedrag en volledige stand de eigen bronposten, referentie
   en beschikbare datering. Controleer vanaf die bron alle relevante latere
   en mogelijk latere correcties, ook losse posten en tussenliggende versies.
   Combineer geen delen van verschillende balansen. Neem een vorig slot
   alleen over bij een volledig ontbrekende opening en een bewezen aansluiting
   volgens [Van balans naar rendement](../../../features/.archive/04-rendement-op-kapitaal/spec.md#van-balans-naar-rendement).
3. Onderscheid beschikbaarheid van bewezen volgorde. Gebruik alleen een
   onderbouwde opvolging. Bestandsvolgorde, importtijd en een lexicografisch
   groter [SEC-dossiernummer](https://www.sec.gov/about/webmaster-frequently-asked-questions)
   bewijzen geen herziening. Een latere indiening van een identiek ESEF-pakket
   maakt op zichzelf een bewezen correctie niet ongedaan.
   Behoud bij gelijke geldige bedragen de gedeelde
   uitkomst met controleerbare herkomst. Laat bij strijdigheid alleen de
   getroffen bedragen en afhankelijke maten open, met reden en bronverwijzing.
4. Een [XBRL-balansmoment](https://www.xbrl.org/esef-errors-and-common-pitfalls-5-incorrect-dates/)
   kan slot én volgende opening zijn. [SEC `fy` en `fp`](https://www.sec.gov/files/financial-statement-data-sets.pdf#page=6)
   beschrijven de indiening. Alleen expliciete onderbouwing in de publicatie
   mag een afwijkend bedrag tot één kant beperken. Blijft de rol onzeker,
   gebruik de betwiste stand voor geen van beide kanten zonder nader bewijs.
   Dit geldt ook voor gebroken boekjaren en wekenjaren.

Behoud de [financiële definities](../../../../docs/theorie/ondernemingen/rekenkader.md#historische-verdienkracht).
Geen uitzonderingen per onderneming, nieuwe databronnen, schattingen van
ontbrekende bedragen, afleiding van bedrijfsresultaat of projecties.

## Onafhankelijke modules

Volg [CLAUDE.md](../../../../CLAUDE.md#architectuur). Elke stap werkt via de
eigen publieke API op bewaarde invoer. Alleen de applicatie coördineert.

- **Ophalen** levert bronbestanden zonder financiële keuze.
- **Normalisatie** bewaart één jaarreeks per onderneming. Scheid gerapporteerde
  feiten en herkomst van de keuze, onzekerheid en reden per gebruik. Alleen
  hier verandert de selectieregel. Deel de regels voor bewijs en volgorde
  tussen modellen. Begrippen en vereiste posten blijven per model gescheiden.
- **Opslag** bewaart reeks en afzonderlijke analyse-uitkomsten zonder selectie.
- **Analyse** berekent uit de herlezen reeks alleen onderbouwde maten, zonder
  nieuwe bronkeuze, netwerk, database of webframework. Beoordeel de
  vergelijkbaarheid tussen boekjaren per maat aan de hand van de werkelijk
  gebruikte posten en bijbehorende eerdere opgaven. Een gedeelde jaarreferentie
  volstaat niet als een verslag beide omzetten maar slechts één bedrijfsresultaat
  bevestigt. Dossiernummer en importvolgorde mogen de waarschuwing niet bepalen.
  Is alleen het verloop onzeker, waarschuw dan bij de jaarovergang en behoud
  beide jaaruitkomsten.
- **Rapportage** toont opgeslagen bedragen, herkomst, uitkomsten en beperkingen.
  Ontbrekend blijft onbekend. Een schatting of projectie hoort buiten de historie.

Ontkoppel ook de [controle bij openen](../../../../backend/aimm/app.py#L236).
Normalisatie beoordeelt de versie van de opgeslagen reeks, analyse de eigen
uitkomst en de gebruikte reeks. Een wijziging in alleen de analyse vergt
geen nieuwe normalisatie. Werk bij de eerste opening de oude reeksen van
alle modellen die de gewijzigde publicatiekeuze gebruiken, ook banken,
eenmaal bij uit de lokale bronbestanden, met behoud van de ophaaltijd.
Een vervallen uitkomst mag ook bij een lege nieuwe reeks niet actueel lijken.
Mislukt daarentegen **Opnieuw ophalen**, dan blijven de vorige bruikbare
cijfers en uitkomst met hun oorspronkelijke ophaaltijd staan volgens
[03a](../../../features/.archive/03a-gemeenschappelijke-jaarcijfers/spec.md).

## Acceptatie

Gebruik geïsoleerd de [bestaande SEC-proef](../../../../backend/tests/test_verdienkracht.py#L97)
als basis. Gebruik voor dezelfde groep en kalenderjaren fictieve bedragen
in USD. Gebruik bij SEC US GAAP en `fp=FY`, bij ESEF dezelfde bedragen
met de al ondersteunde IFRS-begrippen. Standen zijn activa min kortlopende
verplichtingen. Elk dossier heeft een eigen referentie. Peildatum na de
laatste indiening. Controleer de uitkomst uit de herlezen jaarreeks.

### A. Een latere bevestiging mag een tussenliggende correctie niet verbergen

| Dossier | Indiening | Jaarbedragen als omzet en bedrijfsresultaat | Balansen |
|---|---|---|---|
| A, 10-K FY 2024 | 01-02-2025 | 2024 · 150 en 12 | Begin 140 − 50, einde 170 − 60 |
| B, 10-K FY 2025 | 01-03-2026 | 2025 · 180 en 18 | Begin 220 − 60, einde 185 − 60 |
| C, 10-K FY 2026 | 01-02-2027 | 2024 · 150 en 12, 2025 · 180 en 18 | Alleen einde 2025 van 190 − 60 |
| D, 10-K/A FY 2026 | 15-02-2027 | 2025 · 180 en 18 | Alleen einde 2025 van 190 − 60 |

Nu gebruikt 2025 de opening 110 uit A ondanks 160 in B. Gemiddeld 120
geeft omloop 150 en ROCE 15%. Vóór de regressie (`2295f49`) bleven beide
open. Bij het gewijzigde slot en de onbevestigde opening moet de marge
van 10% zichtbaar blijven, met slot 130 en een verklaring bij de ontbrekende
omloop en ROCE. Bevestigt D zelf ook de opening 220 − 60, dan volgt
gemiddeld 145, omloop 124,14 en ROCE 12,41%.

Neem voor de jaarovergang alleen A en B. Laat B ook de omzet van 2024
en alle balansstanden van beide jaren bevestigen, met 110 als slot van
2024 én opening van 2025. Alleen A meldt het resultaat van 2024.
Controleer in de herlezen analyse-uitkomst dat beide marges (8% en 10%)
blijven staan. Waarschuw bij de margeovergang voor de ontbrekende
gezamenlijke bevestiging. De omloop is zonder waarschuwing vergelijkbaar.

### B. Twee mogelijke laatste versies

Neem voor 2025 omzet 150, resultaat 12, begin 140 − 50 en eind 170 − 60.
Twee volledige 10-K/A’s op 1 maart 2026 na de 10-K van 1 februari verschillen
alleen in resultaat 12 en 15. Wissel de koppeling van de bedragen aan
`0000000123-26-000005` en `0000000456-26-000006`. Zonder bewezen opvolging
blijft steeds omloop 150. Resultaat, marge en ROCE blijven open. Is 15
aantoonbaar later gerapporteerd als correctie, dan volgen marge 10% en ROCE 15%.

Controleer hetzelfde principe met ESEF, ook bij gelijke publicatietijden
en omgekeerde importvolgorde van ongedateerde versies. Bij twee gelijkluidende
opgaven met resultaat 12 blijven marge 8%, ROCE 12% en omloop 150 behouden.
Bij uitsluitend strijdige eindactiva 170 en 171 blijft de marge 8% staan.
Onafhankelijke boekjaren blijven beschikbaar.

Controleer ook de ESEF-volgorde A–B–A. Pakket A meldt resultaat 12,
B corrigeert dit aantoonbaar naar 15 en daarna wordt hetzelfde pakket A
in een ander land ingediend. Bij omzet 150 blijft de marge 10% en is
het resultaat herleidbaar tot de bronpost in B.

Open ook een oude SEC-bankreeks met twee zulke gelijk gedateerde correcties.
Beide melden inkomsten 100 en verschillen alleen in bedrijfskosten 60 en 70.
Na de eenmalige actualisering blijft de kostenratio open met uitleg.
Inkomsten en onafhankelijk onderbouwde maten blijven beschikbaar.

### C. Afwijkend saldo op een gedeeld balansmoment

Gebruik de oorspronkelijke 10-K uit proef B zonder de twee correcties. Een losse
10-K/A van 1 maart 2027 meldt uitsluitend activa 171 per 31 december 2025.
Ook met `fy=2026` blijft zonder bewijs van de rol de omloop van 2025 open,
evenals ROCE. Omzet 150 en marge 8% blijven staan.

Toets het behoud van omloop 150 en ROCE 12% alleen als een bestaande
bronlevering expliciet aantoont dat uitsluitend de volgende opening wijzigt.

### Behoud en zelfstandigheid

Controleer de [eerder bevestigde ESEF-uitkomst](../balans-zonder-bedrijfsresultaat/report.md#acceptatie)
van 2021–2025 met omloop 85,13 · 120,95 · 100,11 · 94,24 · 91,95 zonder
marge of ROCE. Hergebruik het bestaande bewijs voor ongewijzigde financiële
modelregels, ook bij banken. Controleer dat heropening geen tweede bewerking
vergt en dat een losse herberekening en rapportage dezelfde bedragen,
redenen en bronverwijzingen geven.

Open ook een oude analyse met ROCE 15% waarvan de lokale bronbestanden
na normalisatie geen bruikbare jaren meer opleveren. De belegger ziet
waarom de reeks leeg is en ziet geen actuele ROCE. De ophaaltijd blijft
gelijk en bij heropening volgt geen tweede normalisatie.

Beperk automatische regressieproeven
tot het kleinste bewijs tegen ongemerkt onjuiste beleggerscijfers.

## Reparatie

De keuze gebruikte de datum van een latere jaarbevestiging voor een oudere
balans. Daardoor kon een tussenliggende correctie buiten beeld vallen.
Bij gelijke datums besliste het dossiernummer mee. Ook kon het SEC-verslagjaar
een afwijkend balansmoment ten onrechte tot één kant beperken.

Publicatiekeuze 7 bewaart de opgaven en legt per gebruikt bedrag en per
volledige stand de bronnen vast. De normalisatie vergelijkt mogelijke laatste
opgaven en controleert vanaf de eigen balansbron ook losse correcties.
Een SEC-verslagjaar bewijst geen balansrol. Bij herindiening van hetzelfde
ESEF-pakket telt de eerste bekende publicatie. De analyse toetst per maat
welke publicaties de gebruikte posten samen bevestigen. De bedragenweergave
vermeldt afwijkende en gedeelde bronnen bij de betreffende post.

Openen controleert de versie van de lokale reeks voor alle modellen.
Opslaan van de bijgewerkte reeks maakt de oude uitkomst ongeldig, ook bij
een lege reeks. De analyse controleert haar eigen versie en de gebruikte
reeks. De ophaaltijd blijft behouden.

Ik heb fictieve leveringen genormaliseerd, via JSON teruggelezen en opnieuw
geanalyseerd. De herlezen uitkomsten kwamen overeen met de losse berekening.

- Met A–D bleef de marge 10% en het slot 130. Omloop en ROCE bleven open.
  Met de bevestigde opening werden ze 124,14 en 12,41%. Bij A en B met
  gedeelde omzet- en balansopgaven bleven de marges 8% en 10% staan met
  een waarschuwing voor de margeovergang en geen voor de omloop.
- Bij verwisselde SEC-dossiers en bij gelijke of ontbrekende ESEF-tijden
  met omgekeerde importvolgorde bleef bij strijdige winst alleen omloop
  150 staan. Gelijke ESEF-opgaven gaven 8%, 150 en 12%. Strijdige
  eindactiva lieten de marge staan. Bij A–B–A bleef de winst 15 uit B.
- Losse activa 171 met `fy=2026` lieten marge 8% staan zonder omloop of
  ROCE, ook bij een gebroken jaar en een wekenjaar. De gebruikte leveringen
  bevatten geen expliciet bewijs voor een wijziging van uitsluitend de opening.
- Een ESEF-reconstructie met de vijf eerder vastgelegde omzetten en
  kapitaalstanden en herhaalde omzetvergelijkingen gaf 85,13 · 120,95 ·
  100,11 · 94,24 · 91,95 zonder marge of ROCE. Ik gebruikte hiervoor
  fictieve balansposten, geen oorspronkelijke Shell-bestanden.
- Ik opende via de applicatiefunctie met gesimuleerde opslag een oude
  bankreeks en een oude uitkomst met ROCE 15%. Bij kosten 60 en 70 bleven
  inkomsten 100 en een uitleg zonder kostenratio over. Bij lege lokale
  jaarcijfers verdween de ROCE en bleef de reden zichtbaar in de uitkomst.
  Beide behielden de ophaaltijd. Tweemaal openen gaf één normalisatie en één
  berekening. Alleen de analyseversie wijzigen gaf één extra berekening.
  Een lege verversing selecteerde de nieuwe levering niet.

Ik breidde de bestaande SEC-proef uit met gelijktijdige correcties en een
losse stand met het volgende verslagjaar. De zeven gerichte Python-proeven
en de TypeScript-controle slaagden. Ik heb geen browser of echte database
gebruikt.

### Keuze per gemeld bedrag en per volledig balansmoment

De keuze begon nog bij het nieuwste verslag van het hele boekjaar. Alleen
voor een ontbrekend bedrijfsresultaat bestond een terugval. Daardoor kon
een herhaling van het resultaat de omzet verdringen. Ook verdwenen eerdere
gezamenlijke bevestigingen uit de vergelijking. Publicatiekeuze 8 bepaalt
per begrip welke opgaven het melden, inclusief strijdige opgaven. Een
ongemelde post verdringt geen eerdere bron. De analyse kan eerdere
gezamenlijke bevestigingen van de gebruikte bedragen en standen herkennen.

De groepsperiode was ook gebruikt voor de verzekeringsdiensten. Deze hebben
nu een eigen toets op valuta en periode. De ESEF-lezer controleert het
identificatieschema van de LEI en de namespace van de munteenheid.

Een losse balanscorrectie kon alleen een oudere stand blokkeren. De keuze
vergelijkt nu eerst de mogelijke laatste volledige standen op hetzelfde
moment en controleert ook de nog relevante losse posten. Een passende
jaaropgave blijft nodig voor de aansluiting. De reeks bewaart de bronposten,
referenties en datering van de bevestigingen en afwijkingen. De bedragenweergave
toont die per stand.

Ik heb de bestaande SEC-proef uitgebreid en de bankproef aangepast. Die
verwachtte dat een losse winstpost de kostenratio liet vervallen.
De zeven gerichte Python-proeven en de TypeScript-controle slaagden.
Met fictieve leveringen en via JSON herlezen reeksen en uitkomsten zag ik
het volgende.

- Alleen resultaat 12 herhalen behield omzet 150, marge 8%, omloop 150 en
  ROCE 12%. Bij de bank liet een losse `NetIncomeLoss` de kostenratio 60%
  intact.
- Na losse activa 171 liet een gelijktijdige volledige opgave van 170 en 60
  de omloop en ROCE open. Een latere volledige opgave zonder jaarbedragen
  herstelde 150 en 12%. De opgeslagen stand bevatte beide bevestigingen.
  Bij de strijdige opgaven waren ook de losse activa en datum terug te lezen.
- Bij een latere omzetherhaling bleven marge en omloop zonder waarschuwing
  als één eerdere publicatie alle posten van beide jaren bevestigde.
  Zonder gezamenlijke bevestiging van het resultaat bleef de waarschuwing
  voor de marge staan.
- Bij verwisselde ESEF-referenties en strijdige valuta of begindatums voor
  verzekeringsdiensten bleef de marge open en het groepsrendement 10%.
  Bij gelijke context was de marge 8%. Een onjuist LEI-schema en een
  ontbrekende munt-namespace leverden geen bruikbare bedragen op.

De rapportage is gecontroleerd via de opgeslagen gegevens en de typecontrole.
Ik heb deze ronde geen browser of database gebruikt.

### Afzonderlijk bewijs voor omloop, rendement en bankinkomsten

Ik reproduceerde met fictieve SEC-leveringen vier fouten. Een bevestigd
resultaat gaf ook de omloop vrij. Een losse valutawijziging kon de context
van het hele jaar wegnemen. Bij banken telde één rentepost als een nieuwe
opgave van de totale inkomsten. Bij strijdige omzet én resultaat verwijderde
de analyse het jaar samen met de uitleg.

Publicatiekeuze 9 legt de beperking voor omloop en rendement afzonderlijk
vast. Bij verschillende perioden of valuta controleert de normalisatie
welke bedragen nog samen of met beide balansstanden onderbouwd zijn.
De banknormalisatie vermeldt welke posten de inkomsten samen vormen.
Een losse post kan die samenstelling tegenspreken zonder zelf een totaal
te leveren. Analyseversie 3 gebruikt de afzonderlijke beperkingen en
behoudt jaren met concrete conflictredenen en bronverwijzingen.

Ik controleerde de reeks en de analyse na teruglezen als JSON.

- Na een losse omzetcorrectie naar 180 en bevestiging van alleen resultaat
  en balansen bleef ROCE 12%. De omloop bleef open met verwijzing naar
  de omzetcorrectie. Met volledige bevestiging kwam omloop 180 terug.
- Bij alleen een resultaat in EUR bleven omzet 150 in USD en omloop 150
  behouden. Marge en ROCE bleven open. Bij alleen een omzetcorrectie in
  EUR bleef ROCE 12% staan.
- Een herhaling van rentebaten 60 behield inkomsten 100 en kostenratio
  60%. Een losse wijziging van de rente of de overige inkomsten liet de
  ratio open. Na volledige bevestiging van 60 en 40 kwam 60% terug.
- Bij gelijktijdige strijdige omzet en winst bleven het jaar, de redenen
  voor beide bedragen en de twee dossiernummers beschikbaar.

Ik breidde de bestaande SEC-proef uit met de onbevestigde omloop, de
bevestigde omzetherziening en het dubbele conflict. De zeven gerichte
Python-proeven slaagden. Ik heb geen database of browser gebruikt.

### Herindieningen, afwijkende contexten en gedeeltelijke openingen

Bij het groeperen van identieke ESEF-pakketten verdween de informatie
dat een exemplaar ongedateerd was. Publicatiekeuze 10 houdt daar rekening
mee bij het bepalen van de volgorde. Een gedateerde kopie bewijst dat het
pakket toen al bestond. Een eerdere ongedateerde indiening blijft mogelijk.

De modellen controleren nu ook binnen één publicatie per begrip de periode
en valuta. Een extra context voor één begrip kon eerder de hele opgave
uitsluiten. Bij eigen vermogen bewaart de normalisatie de gemelde posten
ook als ze samen geen groepsbedrag bewijzen. Daarmee blijft een gedeeltelijke
opening herkenbaar en kan het vorige slot die opening niet vervangen.

Bij de controle van een omzetherziening vielen gelijkluidende opgaven al
af voordat de volgorde vaststond. De normalisatie bepaalt nu eerst welke
opgaven nog de laatste kunnen zijn. Een aantoonbaar vervangen afwijking
blokkeert een opnieuw bevestigde combinatie van bedragen en standen niet meer.

Ik controleerde fictieve leveringen na opslag en teruglezen als JSON.

- Met ongedateerd A, gedateerd B en een gedateerde herindiening van A
  bleef omloop 150 staan zonder marge of ROCE. Met bewezen datering van
  A vóór B volgden marge 10% en ROCE 15%. Omkering van de registervolgorde
  gaf dezelfde uitkomsten.
- Een extra resultaat in EUR naast USD liet omzet 150 en omloop 150 staan.
  Bij een extra omzet in EUR bleef ROCE 12% staan. Een afwijkende
  begindatum gaf voor beide posten hetzelfde patroon.
- Zonder openingspost gaf het aansluitende groepsslot 100 een bankomloop
  van 100. Met alleen `StockholdersEquity` van 120 of 100 bleef de omloop
  open en was de post terug te lezen. De kostenratio bleef 60%.
- Na omzet 150, een losse wijziging naar 180 en een latere bevestiging
  van 150, resultaat 12 en het oorspronkelijke slot kwamen omloop 150 en
  ROCE 12% terug. Een gelijktijdige tegenstrijdige omzet hield de omloop open.

Ik breidde de bankproef uit met de lege en gedeeltelijke opening.
De zeven gerichte Python-proeven slaagden. Ik gebruikte geen database of
browser.

### Valuta van de opening en bevestiging per bronpost

De valutafilter kon een gemelde opening verbergen. Ook koos de normalisatie
binnen één publicatie al een gezamenlijke periode en valuta voordat eerdere
opgaven mee konden tellen. Publicatiekeuze 11 controleert eerst of een
opening is gemeld. De jaaropgaven blijven per periode en valuta beschikbaar
voor de vergelijking per begrip. Daarmee kon de aparte contextkeuze in de
modellen vervallen. De bedragenweergave vermeldt de valuta bij de balansbron.

De resultaatcontrole vergeleek een herhaling met een ontbrekende omzet in
de resultaatopgave. Ze vergelijkt nu met de toen onderbouwde omzet.
Bij losse balanscorrecties bepaalt de normalisatie per bronpost welke
opgaven nog actueel kunnen zijn. De volledige stand blijft de basis.

Ik controleerde fictieve SEC-leveringen via JSON met teruglezen van de
jaarreeks en de analyse.

- Een ontbrekende bankopening gaf bij bewezen aansluiting omloop 100.
  Bij een gedeeltelijke of volledige opening in EUR bleef de omloop open.
  De reden vermeldde de dossiers en beide valuta.
- Een latere opgave zonder balans met omzet 150 in USD en resultaat 12 in
  EUR behield omzet en omloop 150. Bij de omgekeerde valutaverdeling bleef
  ROCE 12% staan. De invoervolgorde maakte geen verschil.
- Na bevestiging van resultaat 15 en beide standen zonder omzet liet een
  herhaling van alleen omzet 150 de ROCE op 15%. Bij een losse wijziging
  naar 180 bleven omloop en ROCE open.
- Na losse eindactiva 171 herstelde een latere opgave van alleen activa
  170 de omloop 150 en ROCE 12%. Bij gelijktijdige opgaven of alleen een
  latere bevestiging van de verplichtingen bleven beide maten open.

Ik breidde de bestaande bankproef uit met EUR-openingen en controleerde
in de bestaande SEC-proef ook de losse bevestiging van activa. Ik paste
de invoer van de ESEF-bankproeven aan de verwerking per periode en valuta
aan. De zeven gerichte Python-proeven en de TypeScript-controle slaagden.
Ik heb geen browser of database gebruikt.

### Onafhankelijke bankbedragen en latere bevestigingen

Publicatiekeuze 12 telt de onderdelen van één inkomstentotaal bij de
contextkeuze niet meer als zelfstandige bevestigingen. Daardoor verdringt
een opgave van alleen die onderdelen in een andere valuta de onderbouwde
bedrijfskosten en het resultaat vóór belasting niet meer.

De controle van een omzetherhaling keek terug tot de resultaatopgave en
miste een daarna met het slot bevestigde omzetherziening. Ze neemt nu ook
die bevestiging mee. Bij strijdige volledige standen sloot één vervangen
post alle kandidaten uit. Nu valt alleen de stand af die op de vervangen
post berust. De overblijvende stand moet zelf volledig en onderbouwd zijn.

Ik las de jaarreeks en analyse van fictieve SEC-leveringen terug uit JSON.
Ook in omgekeerde invoervolgorde vond ik dezelfde uitkomsten.

- Na een opgave van beide inkomstencomponenten in EUR bleven de kosten
  60 USD en het rendement 10%. Kostenratio en omloop bleven open.
- Na de herziening van 150 naar 160 met resultaat 12 en ongewijzigd slot
  behield een losse herhaling van 160 de omloop 160 en ROCE 12%.
  Bij een volgende losse wijziging naar 180 bleven beide maten open.
- Bij gelijktijdige volledige standen met activa 170 en 171 herstelde
  een latere bevestiging van alleen 170 de omloop 150 en ROCE 12%.
  Een gelijktijdige bevestiging of alleen een latere bevestiging van de
  verplichtingen liet beide maten open.

Ik breidde de bestaande SEC-proef uit met de omzetherhaling en de
strijdige volledige standen. De zeven proeven in `test_verdienkracht.py`
en `test_esef.py` slaagden. Ik gebruikte geen database of browser.

### Eigen valuta voor de kostenratio en herstel van een eerdere stand

De gezamenlijke contextkeuze liet beide bankmaten weg zodra twee verschillende
valuta voldoende bewijs hadden. Publicatiekeuze 13 gebruikt de bestaande
mogelijkheid om voor een maat een eigen periode en valuta te bewaren ook
voor de kostenratio. De analyse houdt marge en omloop open als de inkomsten
niet bij de groepscijfers passen. De bedragenweergave vermeldt dan apart de
valuta en periode van inkomsten en kosten.

De balanscontrole beperkte zich te vroeg tot de nieuwste volledige standen.
Ze toetst nu eerst alle volledige standen aan de actuele bronposten en
bepaalt daarna welke van de overgebleven standen de laatste kunnen zijn.

Ik controleerde fictieve SEC-cijfers na teruglezen van de jaarreeks en de
analyse uit JSON, ook in omgekeerde invoervolgorde.

- Bij inkomsten 100 en kosten 60 in EUR bleef de kostenratio 60%. Winst
  10 en beide vermogensstanden 100 in USD gaven rendement 10%. Marge en
  omloop bleven open met uitleg. Bij alleen een winstcorrectie in EUR
  bleven de USD-kostenratio 60% en omloop 100 staan.
- Na volledige slotstanden 170 − 60 en 171 − 60 herstelde een latere losse
  bevestiging van activa 170 de omloop 150 en ROCE 12%. Bij gelijktijdige
  indiening of een tussenstand van 171 − 61 bleven beide maten open.

Ik breidde de twee bestaande SEC-proeven uit. De zeven proeven in
`test_verdienkracht.py` en `test_esef.py` en de TypeScript-controle slaagden.
Ik heb geen browser of database gebruikt.

### Vervanging van een groepsstand en eigen standen per maat

Een sluitende afleiding van het groepsvermogen kon een eerder rechtstreeks
gemeld totaal vervangen. Zodra een losse activacorrectie die afleiding
onzeker maakte, kwam het oude totaal terug doordat de bronposten verschilden.
Publicatiekeuze 14 bepaalt per post welke opgaven nog actueel kunnen zijn.
Daarbij telt een sluitende afleiding ook mee voor het groepsbedrag. De reeks
houdt het afgeleide bedrag en de werkelijk gemelde posten uit elkaar.

Omloop en rendement deelden één balans, ook als de tellers in verschillende
valuta waren gemeld. De normalisatie past nu dezelfde balanscontrole toe
op de eigen periode en valuta van elke teller. Bij verschillende contexten
bewaart ze de standen, bronnen en beperkingen voor de omloop afzonderlijk.
De analyse rekent en vergelijkt jaren met de opgeslagen selectie per maat.
Ik heb de bedragenweergave uitgebreid met de tweede balans en het gemiddelde.

Ik controleerde fictieve SEC-leveringen na teruglezen van reeks en analyse
uit JSON, voor beide banksituaties ook in omgekeerde invoervolgorde.

- Na vervanging van 113,097 miljard door 120 miljard was het rendement
  9,70%. Na de losse activacorrectie bleven rendement en omloop open.
  De reden noemde de drie dossiers. Pas na een expliciete herbevestiging
  van 113,097 miljard kwamen 10% en omloop 100 terug.
- Inkomsten 100 en twee standen van 80 in EUR gaven omloop 125 naast
  USD-rendement 10%. De marge bleef open. Bij onzekerheid over alleen het
  USD-slot bleef omloop 125 staan. Zonder EUR-opening bleef alleen het
  USD-rendement van deze twee maten staan.
- Na slotstanden 170 − 60 en 171 − 60 herstelde een latere bevestiging
  van activa 170 omloop 150 en ROCE 12%. Bij gelijktijdige indiening
  bleven beide open.
- In proef A bleven marge 10% en slot 130 zichtbaar. Pas met bevestiging
  van de opening in D volgden gemiddeld 145, omloop 124,14 en ROCE 12,41%.

Ik breidde de bestaande bankproef uit. De zeven gerichte Python-proeven
en de TypeScript-controle slaagden. Ik heb geen browser of database gebruikt.

### Jaarbedragen, aansluiting en vergelijkbaarheid per maat

De eindstand stuurde de gezamenlijke keuze van inkomsten en kosten. Bij
afzonderlijke balansen beperkte de keuze van de teller bovendien welke
vergelijkende jaarbedragen de aansluiting mochten bewijzen.

Publicatiekeuze 15 bewaart voor elk onderbouwd bedrag de eigen periode en
valuta bij de bronposten en dossiers. De gedeelde XBRL-normalisatie toetst
daarna per maat of de benodigde bedragen bij elkaar passen. Bij een volledig
ontbrekende opening toetst ze het vorige volledige slot aan de datum, valuta
en bevestigingen van het vorige boekjaar. Ook een vergelijkende post die
geen teller van de huidige maat is kan deze aansluiting bewijzen. De analyse
gebruikt de opgeslagen beperking. De bedragenweergave vermeldt een afwijkende
valuta of periode bij de post.

Ik gebruikte de bestaande SEC-bankproef en las voor en na de wijziging
zowel de reeks als de analyse terug uit JSON.

- Vóór de wijziging verdween het USD-rendement van 10% na de latere
  EUR-opgave van inkomsten en kosten. Nu blijft het 10% naast de kostenratio
  van 60%. Zonder de enige bevestiging van de vorige inkomsten blijft het
  rendement open.
- Bij alleen EUR-inkomsten ontbrak eerst het inkomen en na toevoeging van
  alleen het EUR-slot verdwenen de USD-kosten. Nu blijven in beide gevallen
  inkomsten 100 EUR uit dossier `later` en kosten 69,727 miljard USD uit
  dossier `2025` zichtbaar. De kostenratio blijft open. Dat gold ook bij
  twee USD-bedragen met verschillende begindatums.

Ik breidde de bankproef uit en hergebruikte de bestaande controles op de
losse resultaat- en winstposten, de vervangen groepsstand, de EUR-omloop
125 naast USD-rendement 10% en het herstel van omloop 150 en ROCE 12%
na de activacorrectie. De zeven gerichte Python-proeven en de
TypeScript-controle slaagden. Ik heb geen browser of database gebruikt.

### Openingsbronnen per maat

Een herhaling van de USD-bedrijfskosten maakte het EUR-dossier ook tot
bron van de opening voor het USD-rendement. Daardoor blokkeerde de
EUR-opening de bewezen aansluiting op het vorige USD-slot.

Publicatiekeuze 16 gebruikt voor de opening alleen publicaties die de
teller of de aansluiting onderbouwen. De controle op balanscorrecties
blijft alle dossiers op het balansmoment meenemen. Bij een betwist
vorig slot bewaart de normalisatie de opgaven en reden bij de ontbrekende
opening. Het bedrag wordt dan niet overgenomen.

Ik breidde de SEC-bankproef uit en las de jaarreeks en analyse terug uit
JSON. Vóór de wijziging verdween het rendement alleen bij toevoeging van
de ongewijzigde USD-kosten. Daarna gaf dezelfde proef met en zonder die
herhaling omloop 125 met de EUR-opening uit dossier `later` en rendement
10% met het USD-slot uit `2024`. Omkering van de invoervolgorde gaf
dezelfde uitkomst.

Een losse correctie van het vorige groepsvermogen liet het rendement open
met het correctiedossier in de reden. Ook een gedeeltelijke opening in USD
of EUR in het dossier dat de winst bevestigde blokkeerde de overname.
De EUR-omloop bleef telkens 125. De zeven proeven in
`test_verdienkracht.py` en `test_esef.py` slaagden. Ik gebruikte geen
browser of database.

### Tegenbewijs bij een ontbrekende opening

De controle stopte zodra geen publicatie van de teller of de aansluiting
een opening meldde. Daardoor viel een gedeeltelijke opening uit een ander
dossier buiten beeld. Publicatiekeuze 17 controleert vóór die terugkeer ook
de gedeeltelijke standen in de gevraagde valuta op hetzelfde balansmoment.
Zo’n stand kan overname blokkeren zonder zelf de opening te leveren.
Een aantoonbaar latere volledige stand vervangt de gedeeltelijke opgave.
Bij publicaties die de maat of aansluiting onderbouwen blijft ook een
opening in een afwijkende valuta meetellen.

Ik breidde de SEC-bankproef uit en las reeks en analyse terug uit JSON.

- Zonder opening bevestigden de vergelijkende inkomsten in dossier `2025`
  de aansluiting op het USD-groepsslot van 113,097 miljard uit `2024`.
  Dat gaf omloop 100.
- Dossier `later` meldde op dat balansmoment alleen `StockholdersEquity`
  van 120 miljard USD. Vóór de wijziging verscheen bij alleen de kosten
  omloop 100 en verdween die bij herhaling van de inkomsten. Nu blijft de
  omloop in beide gevallen open, ook zonder bijgevoegde jaarposten. De
  reden noemt `2024` en `later`. De gedeeltelijke post bleef herleidbaar.
- Met de zelfstandige EUR-standen uit `later` bleef de EUR-omloop 125.
  Het USD-slot uit `2024` gaf via `2025` rendement 10%, met en zonder
  USD-kostenherhaling in `later`. Een gedeeltelijke EUR-opening in het
  winstdossier `2025` blokkeerde die overname en liet de EUR-omloop staan.
- In de aanvullende proef met de gedeeltelijke USD-opening bleef bij een
  gelijktijdige volledige bevestiging de omloop open. Een latere volledige
  bevestiging van 113,097 miljard in `bevestigd` herstelde omloop 100.

De zeven gerichte Python-proeven slaagden. Ik gebruikte geen browser
of database.
