# Roadmap AIMM

AIMM helpt de belegger de kwaliteit van de onderneming en de prijs van het aandeel
te beoordelen en vervolgens een eigen investeringsbeslissing te nemen.

## Gebouwd op main · 31 december 2026

De belegger kan een aandeel selecteren, de kwaliteit en prijs beoordelen, de onderbouwing
met een specialist toetsen en een eigen besluit volgen. Stappen 01–17, inclusief 07m en
09a–09m, staan op `main`. Voor Duiding zijn D1, D2 en D4 tot en met D8 uitgebracht.
D3 blijft doorlopend onderzoek.

| Onderdeel | Wat de belegger kan |
|---|---|
| [Mijn aandelen](#mijn-aandelen-en-andere-uitbreidingen) | Zoeken, sorteren en in een lijst, per sector of per persoonlijke groep winst, rendement en eigen besluiten volgen. |
| [Verdienkracht](#hoe-houdbaar-is-de-verdienkracht) | Winst, kas, kapitaalrendement en weerbaarheid onderzoeken, twee aandelen vergelijken en de kwaliteit laten beoordelen. |
| [Prijs](#wat-veronderstelt-de-koers) | De koers naast de winsthistorie leggen, de vereiste groei toetsen en vier waarderingsscenario’s doorrekenen. |
| [Persoonlijke keuze](#wat-past-bij-mij) | Prijsgrenzen en positiegrootte bepalen en vastleggen wanneer de koopreden opnieuw moet worden getoetst. |
| [Duiding](#duiding-in-gesprek-met-een-specialist) | Codex of Claude bevragen, bronverwijzingen volgen en zien welke cijfers AIMM kon controleren. |

Op 30 december zijn onder meer de volgende fouten hersteld. Bij een opslagfout blijft de
bewaarde analyse zichtbaar (#323). Ontbreekt een noodzakelijk rapportpakket, dan blijft het
bedrag open (#331). Na verversen volgt de vergelijking de uitkomsten op de kaarten (#332).
Op 31 december kregen Micron en Sligro een oordeel over [kas tegenover winst](../.ai/bugfix/.archive/deelnemingen-houden-kasoordeel-open/report.md)
(#354) en opent [Samsung](../.ai/bugfix/.archive/kasopgave-zonder-periode/report.md) weer zonder verwerkingsfout (#355).
De [audit](#architectuur-bekende-afwijkingen) bevat de proeven en de resterende beperkingen.

## Wat staat nog open?

De aantallen hieronder komen uit afzonderlijke bronproeven. De
[dekking over de hele broncache](../.ai/features/.archive/dekking-per-onderneming/bronproef.md) is op 30 december
eenmaal geteld. Van 22 reguliere ondernemingen was in het laatste jaar bij 11 de vergelijking van kas met winst
open en bij 10 die van kas met de verplichtingen. Na de reparaties zijn dat er 9 en 7. Marge en winst per aandeel staan bijna overal vast.

| Open punt | Gevolg voor de belegger |
|---|---|
| Verversing en historie | De [liveproef](../.ai/features/.archive/07l-winst-voor-esef/liveproef.md) bevestigt Shell. Voor Ahold Delhaize ontbreekt nog bevestiging van de liveverversing. Bij een later toegevoegde oudere notering kan historische koers/winst tot de volgende verversing ontbreken. |
| [Kas en verplichtingen](#wat-de-normalisatie-nog-kan-verbeteren) | De ontvangen leasebetalingen van Ahold blijven een voorbehoud; het [onderzoek](onderzoek/ontvangsten-ahold.md) adviseert niet te bouwen. Bij Apple en Nike blijven leasebetalingen onzeker. Bij 7 van 22 ondernemingen blijft de kasdekking in het laatste jaar open; het [onderzoek](onderzoek/kas-en-verplichtingen.md#wat-open-blijft) zegt waarom. |
| [Omzet, bedrijfsresultaat en rendement](#andere-vragen-aan-de-normalisatie) | Verschillen tussen gepubliceerde totalen, herzieningen en afgestoten activiteiten beperken de vergelijking van marges en rendementen. |
| [Beurswaarde](#wat-veronderstelt-de-koers) | In de [proef van 25 december](../.ai/bugfix/.archive/beurswaarde-open-bij-bewezen-klasse/report.md) was de beurswaarde voor 18 van 22 ondernemingen beschikbaar. Zonder voldoende bewijs voor het aantal aandelen blijven afhankelijke prijsmaatstaven open. Voor Alphabet, Nike en Ford geldt sinds 31 december de [regel voor meer soorten aandelen](../.ai/features/.archive/beurswaarde-bij-meer-soorten-aandelen/report.md). |
| [Banken en verzekeraars](#afbakening) | De kostenratio is open bij Nordea in 2021 en 2022 en bij ING in 2022. Bij Tryg verschillen de [beschikbare publicaties](#stand-na-09e). |
| [Architectuur](#architectuur-bekende-afwijkingen) | Onder meer Vergelijking en Beslissing trekken nog zelf enkele conclusies. Neem die regels mee bij wijziging van het betreffende scherm. Geef voorrang aan fouten die een oordeel veranderen of de volgende stap blokkeren. |

**Ontwikkelproces.** Waar kunnen we de [doorlooptijd van bouw tot livegang](#doorlooptijd-van-bouw-tot-livegang) verkorten?
De vaste opslagcontrole blijft actief.

## Wat komt hierna?

**Verdienkracht en Prijs.** [Verslaggevingsvaluta bij parallelle bedragen](../.ai/features/.archive/verslaggevingsvaluta/spec.md)
staat live sinds 1 januari 2027 (AIMM #357). Samsung meldt dezelfde jaarcijfers in KRW en USD en staat nu voor
2020–2025 in KRW; zie het [bouwverslag](../.ai/features/.archive/verslaggevingsvaluta/report.md).

[Dividend aan de eigen aandeelhouders](../.ai/features/.archive/dividend-aan-eigen-aandeelhouders/spec.md) is gebouwd, beproefd en live sinds 1 januari 2027 (AIMM #369); zie het
[bouwverslag](../.ai/features/.archive/dividend-aan-eigen-aandeelhouders/report.md). Meldt de kasstroom alleen het totale dividend, dan was
het een bovengrens. Bij ASML en Sligro bewijst de verdeling in het jaarverslag zelf dat er
geen dividend aan minderheidsaandeelhouders in zit. Bij Genuine Parts sluit de betaling exact aan op het toegekende
dividend en de balansstanden; AIMM neemt daarbij aan dat het te betalen dividend aan het begin van het jaar geheel
van de eigen aandeelhouders is, en toont die aanname. Bij 13 van de 20 ondernemingsjaren met een bovengrens is
het dividend nu een vast bedrag; bij Samsung en Alphabet blijft het een bovengrens.

[De grootste verandering van de marge](../.ai/features/.archive/grootste-verandering-marge/spec.md) is gebouwd, beproefd en live sinds
2 januari 2027 (AIMM #377); zie het [bouwverslag](../.ai/features/.archive/grootste-verandering-marge/implementation/report.md). De tegel **Operationele marge** noemt de twee boekjaren
waartussen de marge het meest veranderde, met de omzet en het bedrijfsresultaat van beide. Bij Adyen blijkt zo dat
de marge in 2023 steeg terwijl het bedrijfsresultaat vrijwel gelijk bleef.

[AIMM zonder EODHD Fundamentals](../.ai/features/.archive/los-van-fundamentals/spec.md) is gebouwd, beproefd en live sinds
2 januari 2027 (AIMM #378); zie het [bouwverslag](../.ai/features/.archive/los-van-fundamentals/implementation/report.md). Sector en rekenmodel komen
uit FinanceDatabase, aantallen uit XBRL en anders uit het AFM-register, zodat het kleinere EODHD-pakket volstaat. Herkomst noemt bij een
AFM-aantal de peildatum en dat ingekochte aandelen kunnen meetellen. Ahold Delhaize, Sligro, Shell, ASR, NN en Adyen tonen hun beurswaarde
na één verversing. Streefdatum voor de overstap bij EODHD is 31 januari 2027.

[Jaarcijfers uit een 20-F en een 40-F](../.ai/features/jaarcijfers-uit-20f-en-40f/spec.md) is geschreven en gereviewd op 2 januari 2027
(AIMM #388) en nog niet gebouwd. Ondernemingen van buiten Europa en de VS, zoals Pan American Silver, Barrick en Alibaba, krijgen dan jaarcijfers
volgens de bestaande regels voor IFRS en US GAAP. De [bronproef](../.ai/features/jaarcijfers-uit-20f-en-40f/bronproef.md) deed dat met tien
ondernemingen. De [vervolgen](#andere-vragen-aan-de-normalisatie) gaan over certificaten, een ontbrekend bedrijfsresultaat, banken en de 6-K.

Alle vier de stappen voor **Mijn aandelen** staan live.

Met [Portefeuille bijwerken](../.ai/features/.archive/portefeuille-bijwerken/spec.md)
zie je vooraf welke CSV’s nodig zijn. Je kunt de zes bestanden van DEGIRO en ING
tegelijk kiezen of één broker bijwerken. Controleer per broker de rekening,
periode en eventuele standdatum. Eén bevestiging bewaart de wijzigingen samen.
[Gebouwd en beproefd](../.ai/features/.archive/portefeuille-bijwerken/report.md)
in AIMM #383, live sinds 2 januari 2027.
Sinds AIMM #394 (2 januari 2027) zie je vóór het bevestigen per rekening
[wat AIMM opslaat](../.ai/bugfix/.archive/bronaanvulling-uitleggen/report.md).
Als alleen bestaande bronregels worden aangevuld, zie je hoeveel regels het betreft,
welke gegevens erbij komen en dat je boekingen en aantallen gelijk blijven.

Bij herimport toont AIMM [actuele afwijkingen](../.ai/bugfix/.archive/actuele-afwijkingen-tonen/report.md)
direct bij het aandeel, ook na een handmatige wijziging. De [controle van gekoppelde boekingen](../.ai/bugfix/.archive/gekoppelde-boeking-vergelijken/report.md)
houdt rekening met de oorspronkelijke rekening en telt deeluitvoeringen samen.
AIMM #384, #385 en #386 zijn live sinds 2 januari 2027.
De [kostenmelding](../.ai/bugfix/.archive/kostenverschil-direct-tonen/report.md)
toont de gekoppelde kosten, het geboekte bedrag en het verschil, ook na een gewijzigde export.
Sinds AIMM #390 (2 januari 2027) toont de melding ook
[verschillen onder één cent](../.ai/bugfix/.archive/kostenverschil-precies-weergeven/report.md) met de benodigde decimalen.
Bij [gelijke meldingen](../.ai/bugfix/.archive/details-bij-gelijke-meldingen/report.md) opent AIMM
bij voorkeur een bijbehorende regel uit de huidige import. De transactiedetails tonen
[bronbedragen voluit](../.ai/bugfix/.archive/bronbedragen-voluit-tonen/report.md), ook als de bron
een exponent gebruikt. AIMM #391 en #393 zijn live sinds 2 januari 2027.

Bij [tegenboekingen zonder ISIN bij ING](../.ai/features/.archive/tegenboekingen-zonder-isin/spec.md)
bevestigt de belegger de aandelenklasse bij beide mutaties. AIMM controleert elke mutatie
in Beleggingen én Geld. Een lege omschrijving bewijst ook bij DEGIRO geen tegenboeking.
[Gebouwd en beproefd](../.ai/features/.archive/tegenboekingen-zonder-isin/report.md)
in AIMM #381, live sinds 2 januari 2027.

De CSV-import herkent [tegenboekingen](../.ai/bugfix/.archive/tegenboekingen-herkennen/report.md)
bij onbekende geldregels met een ISIN. Beide regels blijven verklaard zonder extra
boeking. [Beproefd met DEGIRO](onderzoek/degiro-csv-bronproef.md), live sinds 2 januari 2027 in AIMM #379.

[Een administratieve ISIN-wissel herkennen](../.ai/features/.archive/administratieve-isin-wissel/spec.md)
kan bij ING en DEGIRO als een Eurex-bericht, de mutaties en de portefeuilleoverzichten
vóór en na de wissel dezelfde één-op-één-omzetting bewijzen. De bezitsperiode loopt door.
[Gebouwd en beproefd](../.ai/features/.archive/administratieve-isin-wissel/report.md)
in AIMM #373, live sinds 2 januari 2027.

[Eindstanden controleren](../.ai/features/.archive/portefeuille-eindstanden-controleren/spec.md)
kan per rekening met meerdere portefeuilleoverzichten van DEGIRO of ING, bij import
of achteraf zonder boekingen te wijzigen. Per dag staan alleen verschillen en
onzekerheden open. [Gebouwd en beproefd](../.ai/features/.archive/portefeuille-eindstanden-controleren/report.md)
in AIMM #371, live sinds 1 januari 2027.

[Beginposities inlezen](../.ai/features/.archive/beginposities-uit-portefeuille/spec.md)
kan met één portefeuilleoverzicht van DEGIRO of ING per rekening, los of samen met
de transacties. [Gebouwd en beproefd](../.ai/features/.archive/beginposities-uit-portefeuille/report.md)
in AIMM #366, live sinds 1 januari 2027.

Bij [CSV-import per aandeel](../.ai/features/.archive/csv-import-per-aandeel/spec.md)
ziet de belegger voor DEGIRO en ING eerst de aandelen, noteringen en eindstanden.
Transacties opent hij alleen op verzoek. [Gebouwd en beproefd](../.ai/features/.archive/csv-import-per-aandeel/report.md)
in AIMM #364, live sinds 1 januari 2027.

1. [Persoonlijke lijsten](../.ai/features/.archive/mijn-aandelen-persoonlijke-lijsten/spec.md) kunnen
   overlappen en zijn te combineren met sector of industrie en een zoekterm. In **Per groep**
   telt elk aandeel één keer, ook bij overlap. [Gebouwd en beproefd](../.ai/features/.archive/mijn-aandelen-persoonlijke-lijsten/report.md)
   in AIMM #345, live sinds 31 december 2026.
2. [Portefeuille en transacties](../.ai/features/.archive/mijn-aandelen-portefeuille-en-transacties/spec.md)
   voegt bezit en broker aan de selectie toe. De belegger kan een beginpositie of de volledige
   historie invoeren en eerdere posities terugvinden. [Gebouwd en beproefd](../.ai/features/.archive/mijn-aandelen-portefeuille-en-transacties/report.md)
   in AIMM #347, live sinds 31 december 2026.
3. [CSV-import van DEGIRO](../.ai/features/.archive/mijn-aandelen-degiro-csv/spec.md) laat de belegger
   boekingen vóór import controleren op overlap met eerdere imports en eigen invoer.
   De [Nederlandse exports](onderzoek/degiro-csv-bronproef.md) sluiten per ISIN aan op de eindstanden
   van 2025 en 2026, ook met handmatige invoer.
   [Gebouwd en beproefd](../.ai/features/.archive/mijn-aandelen-degiro-csv/report.md)
   in AIMM #352, live sinds 31 december 2026.
4. [CSV-import van ING Nederland](../.ai/features/.archive/mijn-aandelen-ing-csv/spec.md) laat de
   belegger bij een ontbrekend ISIN het juiste aandeel bevestigen. De
   [ING-bronproef](onderzoek/ing-csv-bronproef.md) bevestigt de geldmutaties, overlap
   en de bewezen aandelenstanden per ISIN eind 2025 en 2026. Bij een onbewezen
   overboeking blijft de betrokken stand onzeker.
   [Gebouwd en beproefd](../.ai/features/.archive/mijn-aandelen-ing-csv/report.md)
   in AIMM #362, live sinds 1 januari 2027.

In voorbereiding is [Tot welk rendement kan het bedrijf de nodige groei uit zijn winst betalen?](../.ai/features/winst-over-in-een-blik/spec.md),
herschreven, aangescherpt en opnieuw gereviewd op 2 januari 2027, nog niet gebouwd. De kaart uit stap 1 hieronder vervalt. In de kaart
**Welke groei vraagt de koers?** komt een blok dat dit rendement noemt, de nodige groei tegenover de mogelijke groei zet, met en
zonder inkoop, en laat zien of dat op één goed jaar rust. De bestaande bedragen blijven gelijk. Het
oordeel "genoeg" of "te weinig" vervalt waar een voorbehoud bij de kas het kan omkeren, zoals nu bij Shell.
Het [ontwerp](https://claude.ai/artifact/EVNv5rkZNqNB1fMnyjv7GT) staat op het canvas (keuze Erwin, 2 januari 2027).

Dit is de voorgestelde volgorde voor de analyses. Erwin kiest per stap wat volgt.
De dekking is geteld; een [weergave ervan](../.ai/features/.archive/dekking-per-onderneming/spec.md) in
Mijn aandelen komt er niet (besluit Erwin, 30 december 2026).

| Volgorde | Vraag | Controleerbaar resultaat |
|---|---|---|
| 1 · Gebouwd | Kan de onderneming de vereiste groei financieren? | Vergelijk wat groei aan kas en financiering vraagt met wat de onderneming kan opbrengen en met de groei die de koers veronderstelt. Het [ontwerp](https://claude.ai/artifact/W2X98ue72KxySjqEuiSu7U) van 1 januari 2027 staat op het canvas: de kaart **Bleef er winst over voor die groei?** op Prijs zet per boekjaar de moederwinst na dividend en inkoop tegenover wat de groei bij het gekozen rendement vraagt. De [spec](../.ai/features/.archive/winst-over-voor-de-groei/spec.md) is geschreven en gereviewd op 1 januari 2027 (AIMM #374) en [gebouwd en beproefd](../.ai/features/.archive/winst-over-voor-de-groei/implementation/report.md) in AIMM #375, live sinds 1 januari 2027. De kaart vergelijkt de winst voor de aandeelhouders van de moedermaatschappij na dividend en inkoop met wat de groei vraagt. Het oordeel geldt voor het gekozen rendement en kasbedrag; alleen een expliciete grens of de aanname over de dividendschuld laat het open. De stap [dividend aan de eigen aandeelhouders](../.ai/features/.archive/dividend-aan-eigen-aandeelhouders/spec.md) ging eraan vooraf en staat live; het canvas toont de cijfers van daarna. |
| 2 · Later | Hoe verhouden verwachtingen zich tot de koers? | Zet verwachtingen van het bedrijf en analisten met bron en peildatum naast de vereiste groei. Houd ze herkenbaar gescheiden van gerapporteerde feiten en eigen aannames. |
| 3 · Later | Wat is het oordeel over kwaliteit en prijs samen? | Een tabblad **Overzicht** per aandeel zet het kwaliteitsoordeel van stap 12 naast het prijsoordeel van stap 14, met wat elk oordeel draagt en wat open is. Kwaliteit en prijs blijven afzonderlijk herkenbaar. |

### Wat leverde het onderzoek naar Ahold Delhaize op?

De ontvangsten zijn huur van onderhuurders en horen economisch bij de kas. XBRL bewijst dat niet zonder op de naam
af te gaan. Bij 10% vereist rendement scheelt het 3,54% of 3,18% groei, rond een rente van 3,26%. **Prijs** toont beide.
Het [onderzoek](onderzoek/ontvangsten-ahold.md) legt het bewijs vast en adviseert het voorbehoud te laten staan.

## Afbakening

Begin bij reguliere ondernemingen. Gebruik de [bestaande definities](theorie/ondernemingen/doel-en-gegevens.md)
en het [rekenkader](theorie/ondernemingen/rekenkader.md). De eerste prijsstap vraagt om
een definitie van prijs, winstbasis en actualiteit. Stap 14 legt de waarderingsaannames per berekening vast.
Voor [banken](theorie/banken/rekenkader.md) en [verzekeraars](theorie/verzekeraars/rekenkader.md)
blijft Verdienkracht beschikbaar. Breid per vraag uit zodra de maatstaf voor dat bedrijfsmodel past.

Volgens het [kwaliteitskader](theorie/kwaliteitskader.md) blijven kwaliteit, prijs en
persoonlijke keuze afzonderlijk herkenbaar. Bij elke uitkomst kan de belegger de
bron en periode terugvinden en zien wat ontbreekt en welke conclusie standhoudt.

AIMM vergelijkt een getal met de eigen historie of met een aandeel dat de belegger zelf kiest.
Een marktpagina en een automatisch sectorgemiddelde horen er niet bij. Welke bekende kengetallen
AIMM bewust weglaat en waarom, staat in het
[kengetallenonderzoek](onderzoek/fundamentele-kengetallen.md#15-bewust-afgewezen-kengetallen).

## Eerst de winst toetsen en de prijs zichtbaar maken

| Stap | Vraag van de belegger | Wat ik op het scherm kan beoordelen |
|---|---|---|
| 06 · Winstkwaliteit | Hoeveel van de groepswinst zie ik terug in kas en waardoor verandert dat? | Ik volg de weg van groepswinst via operationele kasstroom naar [vrije kasstroom](theorie/ondernemingen/doel-en-gegevens.md#historische-vrije-kasstroom), per jaar en opgeteld over vergelijkbare jaren. Aandelenbeloning staat apart. Ik zie wat investeringen, leases en betaalde leningrente verklaren. |
| 06a · [Kas na leases](../.ai/features/.archive/06a-kas-na-leases/spec.md) | Hoeveel van de groepswinst blijft over als kas, nadat ook huur en rente zijn betaald? | Ik beoordeel de kas op één maat, na investeringen, leases en het saldo van rente en dividend, waar het bedrijf die ook boekt. Ontbreekt een betaling, dan zie ik welke en welke conclusie wel standhoudt. |
| 06b · [Navigatie per aandeel](../.ai/features/.archive/06b-navigatie-per-aandeel/spec.md) | Waar vind ik het antwoord op mijn vraag over dit aandeel? | Elk aandeel heeft één kop met de tabbladen **Verdienkracht** en **Prijs**. Ik wissel met één klik. Geen cijfer verandert. Prijs meldt "Nog niet berekend" tot stap 07. |
| 07 · [Huidige prijs](../.ai/features/.archive/07-huidige-prijs/spec.md) | Hoeveel keer de jaarwinst per gewoon aandeel betaal ik vandaag? | Op het tabblad **Prijs** zie ik de koers met datum en valuta, de beurswaarde op basis van de actuele aandelenstand en de koers-winstverhouding op basis van de historische winst per aandeel met winstperiode. Bij verlies zie ik het verlies per aandeel. Of de prijs aantrekkelijk is, beoordeel ik bij stap 14. |
| 07a · [Koersverloop](../.ai/features/.archive/07a-koersverloop/spec.md) | Hoe verliep de koers tot vandaag? | Op Prijs zie ik eerst de koersgrafiek over alles, 10, 5, 3 of 1 jaar, met de verandering zonder dividend en met correctie voor splitsingen. Bij een ontbrekende dagwisselkoers zie ik de laatst berekenbare koers / winst met datum. Ook een expliciete verklaring elders in het jaarverslag kan één aandelenklasse bewijzen. |
| 07b · [Prijs in perspectief](../.ai/features/.archive/07b-prijs-in-perspectief/spec.md) | Is deze prijs hoog of laag voor dit bedrijf? | Op Prijs zie ik koers / winst van vandaag naast die aan het eind van de laatste vijf boekjaren, met de laagste, middelste en hoogste waarde. Het kasrendement laat zien of ook de kas de prijs draagt. Bij Shell Amsterdam is dat op 21 december 2026 15,9, tegenover ongeveer 11,9 in het midden van de vier vergelijkbare boekjaren 2022–2025, en 6,2% kas. De huidige notering begon pas op 31 januari 2022; daarom telt 2021 niet mee. Bouwt voort op 07. |
| 07c · [Hoe actueel is de winst?](../.ai/features/.archive/07c-actualiteit-van-de-winst/spec.md) | Hoe oud is de winst onder koers / winst, en houdt de vergelijking met eerdere jaren dan stand? | Bij koers / winst zie ik hoeveel maanden oud de winst is. Per boekjaareinde zie ik koers / winst op de winst van het jaar ervoor en op die van het jaar zelf. Bij Shell Amsterdam is 15,9 ook bij vergelijkbare leeftijd van de winst het hoogst (11,0 · 5,8 · 11,0 · 14,6 over 2022–2025), en zie ik dat 11,0 eind 2022 achteraf 5,0 bleek. Geen nieuwe bron. Gebouwd. |
| 07d · [Winst sinds het jaarverslag](../.ai/features/.archive/07d-winst-sinds-het-jaarverslag/spec.md) | Wat verdiende het bedrijf in de laatste twaalf maanden waarover het heeft gerapporteerd? | Bij een onderneming met tussentijdse XBRL-cijfers bij de SEC zie ik koers / winst ook op de laatste twaalf maanden. Bij Netflix is dat ≈ 18,2 tegenover 24,9 op de jaarwinst. ESEF kent geen tussentijds bericht; daar blijft de jaarwinst met haar leeftijd. Erwin stond op 22 december 2026 toe dat ook Shells halfjaarbericht bij de SEC telt: ≈ 10,6 tegenover 15,9. De koppeling moet dan uit gelijke jaarbedragen blijken. Na 07c. Gebouwd. |
| 07e · [Uitkering in de prijs](../.ai/features/.archive/07e-uitkering-in-de-prijs/spec.md) | Hoeveel van wat ik betaal keert het bedrijf per jaar uit, en draagt de kas dat? | Ik zie dividend en inkoop van het laatste boekjaar als percentage van de beurswaarde en van de kas na leases en rente. Per boekjaar zie ik of de kas de uitkering droeg. De koersgrafiek toont de verandering ook met dividend. Bij Shell Amsterdam is de uitkering ≈ 8,4% van de beurswaarde en ≈ 135% van de kas over 2025, en ≈ 83% over 2021–2025; de koers steeg 47,3%, met dividend 51,6%. Gebouwd. |
| 07f · [Koers tegenover gemiddelde winst](../.ai/features/.archive/07f-koers-tegenover-gemiddelde-winst/spec.md) | Hoeveel keer de gemiddelde winst van de laatste jaren betaal ik? | Ik zie de koers gedeeld door de gemiddelde winst per aandeel over vijf boekjaren, met de laagste en hoogste jaarwinst. Bij Shell Amsterdam is dat 14,3 tegenover 15,9 op 2025 alleen. Bij een groeier als Netflix is het hoger (40,2 tegenover 24,9); dat is groei, geen oordeel. Geen nieuwe bron. Gebouwd. De noemer is herzien in 07i. |
| 07g · [Koers tegenover boekwaarde](../.ai/features/.archive/07g-koers-tegenover-boekwaarde/spec.md) | Hoeveel keer het eigen vermogen betaal ik voor deze bank of verzekeraar, en wat verdient zij daarop? | Bij banken en verzekeraars vervalt de melding "Nog niet". Ik zie koers / boekwaarde, ook zonder goodwill, het rendement op die boekwaarde na belasting en koers / winst. Bij Bank of America is dat 1,2 · 10,5% · 12,3, en 9,0% op de koers. Gebouwd. |
| 07h · [Prijs van Europese banken](../.ai/features/.archive/07h-prijs-europese-banken/spec.md) | Welke winst en welk eigen vermogen komen bij een Europese bank aan mij als gewone aandeelhouder toe? | Bij een Europese bank zie ik een ondergrens van het rendement op boekwaarde, met in Herkomst de tabel of verklaring uit het jaarverslag en de aansluiting op XBRL. Over 2025: ABN AMRO minstens 7,5%, ING 12,7%, Nordea 14,8% en Santander 13,1%. Gebouwd. |
| 07i · [Gemiddelde winst per aandeel van het laatste boekjaar](../.ai/features/.archive/07i-gemiddelde-winst-per-aandeel/spec.md) | Hoeveel keer de gemiddelde winst van het bedrijf betaal ik, per aandeel dat ik nu koop? | Bij koers / winst deelt AIMM de winst voor aandeelhouders van elk jaar door het aantal aandelen van het laatste boekjaar. Inkoop of uitgifte vertekent het gemiddelde dan niet, en één zin zegt hoeveel de laatste winst van het gemiddelde afwijkt. Bij Shell Amsterdam is dat op 23 december 2026 12,5 in plaats van 14,6, tegenover 16,3 op 2025 alleen: het aantal aandelen daalde in 2021–2025 met ≈ 24% en de winst over 2025 ligt 22,9% onder het gemiddelde. Bij Ahold Delhaize is het op 24 december 15,5 in plaats van 16,5. Vervangt de noemer van 07f, volgens het [kengetallenonderzoek](onderzoek/fundamentele-kengetallen.md#82-welke-winst-in-de-noemer). Geen nieuwe bron. Bij Sligro telt het verlies van 70 miljoen EUR in 2020 mee via het verslag over 2021. Gebouwd. |
| 07j · [Volgde de koers de winst?](../.ai/features/.archive/07j-volgde-de-koers-de-winst/spec.md) | Kwam de koersverandering uit winst of uit een andere koers / winst? | Boven op Prijs zie ik voor de gekozen periode de koers, de jaarwinst per aandeel en koers / winst onder elkaar op dezelfde tijdas, met één zin over waar de verandering vandaan kwam. Een grijze strook toont koers / winst aan de laatste vijf jaareinden. Bij TotalEnergies in het jaar tot 24 december 2026: koers +41,9%, winst van 6,69 naar 5,78 USD, koers / winst van 9,8 naar 14,6, boven de strook van 6,4 tot 11,3. De winst is de laatst gepubliceerde jaarwinst; de kaart toont per dag welke winst telde en hoe oud de laatste is. De splitsing in groepswinst en aantal aandelen blijft bij 11. Geen nieuwe bron, geen oordeel over duur of goedkoop. De [bronproef](../.ai/features/.archive/07j-volgde-de-koers-de-winst/spec.md#bronproef) en het [kengetallenonderzoek](onderzoek/fundamentele-kengetallen.md#83-koers-of-winst-waardoor-verandert-het-getal) dragen de vorm. Gebouwd; over 3 jaar vanaf 27 december 2023 is het +26,3% bij koers / winst van 8,8 naar 14,6. |
| 07k · [Koers over een ISIN-wissel](../.ai/features/.archive/07k-koers-over-een-isin-wissel/spec.md) | Zie ik de koers over de volle periode, ook als het aandeel tussendoor een nieuwe ISIN kreeg? | De koerslijn loopt door over een wissel als de verslagen vóór en na dezelfde winst per aandeel over hetzelfde jaar melden en elk oud aandeel één nieuw aandeel werd. Anders blijft zij afgekapt, met de reden. Gebouwd. |
| 07l · [Winst vóór ESEF](../.ai/features/.archive/07l-winst-voor-esef/spec.md) | Was er bij het begin al winst? | SEC-jaarverslagen vullen de historische winst per aandeel aan bij bewezen aansluiting. Gebouwd en [live getoetst](../.ai/features/.archive/07l-winst-voor-esef/liveproef.md). |
| 07m · [Aantal aandelen: XBRL eerst](../.ai/features/.archive/07m-aantal-aandelen-xbrl-eerst/spec.md) | Van welke dag is het aantal aandelen onder de beurswaarde, en wie meldt het? | Het aantal komt eerst uit de rechtstreeks gerapporteerde XBRL-post, dan uit een afleiding uit XBRL-posten van hetzelfde verslag en pas daarna van EODHD. Bij een aantal uit XBRL zie ik begrip, peildatum en link, en vervalt de `≈` die op de ontbrekende peildatum rust. In de [bronproef](../.ai/features/.archive/07m-aantal-aandelen-xbrl-eerst/bronproef.md) geldt dat voor 2 van de 8 Europese ondernemingen in het register: ASML met 385,4 miljoen en TotalEnergies met 2.142.883.014, beide per 31 december 2025. Bij de andere 6 blijft EODHD de bron, zonder peildatum. Live sinds 29 december 2026. |
| 07n · [Beurswaarde bij meer soorten aandelen](../.ai/features/.archive/beurswaarde-bij-meer-soorten-aandelen/spec.md) | Wat is het hele bedrijf waard als er meer soorten aandelen zijn? | Bij Alphabet en Nike zie ik de beurswaarde en het kasrendement, als het verslag aantoont dat alle soorten dezelfde winst per aandeel krijgen. Gebouwd en live op 31 december 2026. |

### Pagina's per aandeel

Per aandeel zijn er drie tabbladen.

| Tabblad | Vraag | Stappen |
|---|---|---|
| Verdienkracht | Is dit een goed bedrijf? | 01–06a en 08–12 |
| Prijs | Wat betaal ik, wat veronderstelt de koers, welk rendement geeft zij mij en hoe groot mag mijn belang zijn? | 07, 07a–07m en 13–16 |
| Beslissing | Wat besluit ik en wanneer heroverweeg ik dat? | 17 |

De vergelijking van twee aandelen is een eigen pagina. Ik open haar vanuit de kop van een aandeel.

## Hoe houdbaar is de verdienkracht?

De [groeikaart](../.ai/features/.archive/groei-van-omzet-tot-winst/spec.md) volgt de omzet tot aan de winst.
De [kasbrug](../.ai/features/.archive/brug-van-winst-naar-kas/spec.md) laat zien hoe die winst zich vertaalt in kas.
Met [Eerlijker vergelijken](../.ai/features/.archive/eerlijker-vergelijken/spec.md) zijn ook de afzonderlijke jaren te beoordelen.

| Stap | Vraag van de belegger | Wat ik op het scherm kan beoordelen |
|---|---|---|
| 08 · [Klant en concurrentie](../.ai/features/.archive/08-klant-en-concurrentie/spec.md) (gebouwd) | Waarom kiezen klanten dit bedrijf en blijven ze dat doen? | Ik zie wat klanten waarderen, welk alternatief ze hebben en wat hun gedrag daarover laat zien. Bij bewijs en tegenbewijs kan ik de passage in het jaarverslag terugvinden. Voor prijszettingsmacht zie ik ook het verloop van de kostprijs per 100 omzet, als eerste aanwijzing: een stabiele kostprijs bewijst haar niet. |
| 09 · Groei en herinvestering | Hoeveel investeert het bedrijf boven of onder de geschatte vervangingsbehoefte? | Ik vergelijk de bruto kasinvesteringen met de afschrijvingen op dezelfde activa. Ik zie het verschil per jaar en, bij minstens twee volledige en vergelijkbare jaren, ook het gemiddelde. Een positief verschil kan ook door duurdere vervanging komen. |
| · [Rendement zonder kas](../.ai/features/.archive/rendement-zonder-kas/spec.md) (gebouwd) | Levert extra kapitaal evenveel op als het kapitaal dat er al was? | De rendementskaart toont ook het rendement zonder kas. Alleen als dat niet van het gekozen jaar afhangt, staat erboven of het daalde of steeg terwijl er kapitaal bijkwam. Bij Alphabet daalde het van 55,9% in 2021 naar 40,9% in 2025, terwijl het rendement met kas steeg. Bij Ahold Delhaize hangt het van het gekozen jaar af. |
| · [Groeit de winst mee met de omzet?](../.ai/features/.archive/groei-van-omzet-tot-winst/spec.md) | Groeit de winst mee met de omzet, en komt die groei bij mij als aandeelhouder aan? | Ik zie de groei van omzet, bedrijfsresultaat, groepswinst en winst per aandeel over dezelfde jaren naast elkaar, met het verloop per jaar. Bij Ahold Delhaize over 2021–2025: +22,2%, +6,7%, +0,8% en +15,2%. Een boekjaar van 53 weken krijgt een voorbehoud bij de groei. Bij Netflix is de winst per aandeel omgerekend voor de splitsing: +125,1%. Geen nieuwe bron. Gebouwd en geaccepteerd. |
| · [Waardoor verschilt de groepswinst van het bedrijfsresultaat?](../.ai/features/.archive/van-bedrijfsresultaat-naar-groepswinst/spec.md) | Waardoor verschilt de groepswinst van het bedrijfsresultaat, en waardoor groeien ze anders? | Per boekjaar zie ik bedrijfsresultaat, winstbelasting, wat daartussen overblijft en groepswinst, met begin- en eindjaar naast elkaar. Bij Shell steeg het bedrijfsresultaat van 2021 naar 2025 met 5.299 miljoen USD, terwijl de overige posten 5.372 minder opleverden en de belasting 2.438 steeg. De winstbelasting is een standaardpost in alle 95 boekjaren van de [bronproef](../.ai/features/.archive/van-bedrijfsresultaat-naar-groepswinst/spec.md#bronproef); het saldo is een berekend verschil. Bij ASML noemt de kaart de hogere belasting als oorzaak. Gebouwd. |
| · [De winst als stroom](../.ai/features/.archive/winststroom/spec.md) (gebouwd) | Hoeveel groepswinst staat er tegenover elke 100 bedrijfsresultaat, en wat verklaart het verschil? | Per boekjaar één stroom van bedrijfsresultaat naar groepswinst. Deelnemingen en overig komen erbij, winstbelasting en rentelasten gaan eraf. Per jaar staat hoeveel van elke 100 bedrijfsresultaat groepswinst werd. Bij Shell: 93 in 2021, daarna 55 tot 68. Uitgebracht met AIMM #277 en live nagekeken bij Shell voor 2021 en 2025. Het [ontwerp](https://claude.ai/artifact/CAKcFyEyF1c8LNPwz7hALT#artboard-VanNaar) staat op het canvas. |
| · [Eerlijker vergelijken](../.ai/features/.archive/eerlijker-vergelijken/spec.md) | Verandert mijn oordeel over kas, rendement of prijs als ik naar de losse jaren en de leeftijd van de winst kijk? | Bij Ahold Delhaize over 2021–2025 staat bij “Minder kas dan winst” dat 2023–2025 juist meer kas gaven. De lagere marge kostte 1,5 procentpunt rendement, de hogere omloop leverde 0,9 op. Koers / winst staat naast beide middens, 13,8 en 16,2. Staat op `main`. |
| 10 · [Weerbaarheid](../.ai/features/.archive/10-weerbaarheid/spec.md) | Hoe goed ving het bedrijf eerdere tegenvallers op? | Ik zie met één maat hoeveel keer het resultaat de rente dekt en hoeveel keer de kas de financiële verplichtingen dekt die binnen een jaar vervallen, per jaar onder elkaar, met het krapste jaar en nu gemarkeerd. Rechts staat wat er overblijft als de zwaarste eerdere daling zich herhaalt. Bij Ahold Delhaize is dat 3,7 en 4,3 keer, 3,2 keer na zo'n daling. Staat een bedrag niet volledig vast, dan zie ik de bekende grenzen en of die een tekort of voldoende kas bewijzen. Gebouwd. |
| 11 · [Kapitaalallocatie](../.ai/features/.archive/11-kapitaalallocatie/spec.md) | Hoeveel van de groei komt bij mij als aandeelhouder terecht? | Ik zie hoe het aantal aandelen veranderde, wat het bedrijf voor inkoop betaalde en welk deel van de winst dat was, en de groei van de winst in totaal en per aandeel. Bij Ahold Delhaize daalde het gewogen gemiddelde aantal over 2021–2025 met ≈ 12,5%; bij Micron steeg het met 1,9%, ondanks 3.807 miljoen USD inkoop. Dividend per aandeel en de aantallen ingekochte en uitgegeven aandelen volgen apart: de verslagen melden ze niet breed genoeg. Een oordeel over de inkoopprijs vereist een waardering. Gebouwd en gedeployd. |
| · [Twee aandelen naast elkaar](../.ai/features/.archive/twee-aandelen-naast-elkaar/spec.md) | Is dit bedrijf beter of goedkoper dan het alternatief dat ik zelf kies? | Ik zet twee aandelen uit Mijn aandelen naast elkaar, met per getal de periode en het voorbehoud. Ahold Delhaize en Walmart hebben bijna dezelfde marge (3,8% en 4,2%), maar Walmart verdient meer op zijn kapitaal (17,5% tegenover 10,6%). AIMM wijst geen winnaar aan. Gebouwd. Elk cijfer opent de bijbehorende kaart met Herkomst. |
| 12 · [Kwaliteitsoordeel](../.ai/features/.archive/12-kwaliteitsoordeel/spec.md) (gebouwd) | Hoe sterk is deze onderneming en wat kan dat oordeel veranderen? | Een onderbouwde conclusie die klantvoordeel verbindt met rendement, kas en weerbaarheid, met het sterkste tegenbewijs. Ik zie apart hoe stevig het bewijs voor dat oordeel is. |
| · [Cijfers eerst](../.ai/features/.archive/verdienkracht-cijfers-eerst/spec.md) | Zie ik bij het openen van een aandeel meteen hoe het bedrijf ervoor staat? | Bij Shell staan op 1280 × 900 alle zes tegels binnen 819 px. Het eerste cijfer begint op 365 px, eerder op 685 px. De winst per aandeel steeg met 16,7% terwijl de winst voor aandeelhouders met 11,3% daalde. De rentedekking is 5,9× met verlies in 2020. Onder de tegels kan ik de drie bijbehorende kaarten bespreken of een kwaliteitsoordeel vragen. [Ontwerp](../.ai/features/.archive/verdienkracht-cijfers-eerst/design.md). |

## Fundament onder de volgende stappen

Stap 09 vraagt nieuwe begrippen voor afschrijvingen, stap 10 en 11 nieuwe begrippen zoals
schuld, leases en aandelen. Die moeten voor EU- en VS-aandelen werken zonder uitzondering per onderneming.
Met 09a tot en met 09e kan ik controleren hoe AIMM van de publicatie tot een bedrag komt.

| Stap | Waarom voor de belegger | Wat ik kan controleren |
|---|---|---|
| 09a · [Architectuurbewaking](../.ai/features/.archive/09a-architectuurbewaking/spec.md) | Ik zie waar AIMM nog regels op naam gebruikt. | `sh scripts/architectuur.sh` meldt per schending regel, bestand, gevonden tekst en uitleg. De nulmeting op `ae885ea` telde 485 schendingen (A3 305, A4 180). |
| 09b · [Lezers](../.ai/features/.archive/09b-lezers/spec.md) | Alle bronbestanden worden op één plek gelezen. Mijn cijfers blijven exact gelijk. | Buiten de modelcode meldt A4 niets meer, en in `lezers/` meldt A3 niets. Een vergelijking toont per onderneming gelijke jaarcijfers en analyses. Gebouwd: op `a78af1a` telt de nulmeting van 09c 370 schendingen (A3 293, A4 77). |
| 09c · [Koppeltabellen](../.ai/features/.archive/09c-koppeltabellen/spec.md) | Welk standaardbegrip bij welk AIMM-begrip hoort, staat in tabellen per grondslag. Mijn cijfers blijven exact gelijk. | A5 meldt 0 en A3 meldt alleen nog naamregels. Een vergelijking toont per onderneming gelijke jaarcijfers en analyses. Gebouwd: op `306dfdd` telt de nulmeting van 09d 93 schendingen (A3 17, A4 76). |
| 09d · [Naamregels](../.ai/features/.archive/09d-naamregels/spec.md) | Een extensiebegrip telt alleen via verankering of rekenrelaties, nooit op naam. | Het bouwverslag verantwoordt per onderneming en jaar welke bedragen veranderden of open bleven. Op `6e227b4` meldde de architectuurcontrole nul schendingen. |
| 09e · [Herkomst per bedrag](../.ai/features/.archive/09e-herkomst/spec.md) | Ik kan een bedrag via de tabelregel of berekening herleiden tot de gebruikte XBRL-feiten. | Bij ESEF opent de link het feit als de viewer en het feit-id beschikbaar zijn. Bij SEC opent de link het document of de index van de indiening. Zonder leesbare naam zie ik het XBRL-begrip. [Gebouwd en gedeployd op `5ef13f4`](../.ai/features/.archive/09e-herkomst/implementation/report.md). |
| 09f · [Van bruto kasinvesteringen naar vrije kasstroom](../.ai/features/.archive/09f-bruto-kasinvesteringen/spec.md) | Hoeveel van de groepswinst blijft in kas na investeringen, leases en rente? | Ik vergelijk de bedragen over dezelfde jaren. Als alleen een tussenstand vaststaat, zie ik de bekende betalingen en wat de vergelijking beperkt. |
| 09f1 · [Strategieën bedrijfsresultaat](../.ai/features/.archive/09f1-strategieen-bedrijfsresultaat/spec.md) | Mijn conclusies over marge en rendement blijven gelijk na de herstructurering. | De vijf routes naar het bedrijfsresultaat lopen via één interface, met dezelfde bronposten en tegenproef. |
| 09f2 · [Gedeelde bronleveringen](../.ai/features/.archive/09f2-gedeelde-bronleveringen/spec.md) | Ik weet of een andere marge door de berekening komt of door een nieuwe jaarrekening. | `sh scripts/vergelijk.sh <startcommit>` rekent twee codeversies door op dezelfde publicaties. |
| 09f3 · [Broncache aanvullen](../.ai/features/.archive/09f3-vergelijking-bronproef/spec.md) | Ik kan één jaarrekening toevoegen en de eerdere vergelijking blijven herhalen. | De overige ondernemingen houden exact dezelfde leveringen. |
| 09g · [Bedrijfsresultaat afleiden](../.ai/features/.archive/09g-bedrijfsresultaat/spec.md) | Ik zie marge en rendement ook als de onderneming zelf geen bedrijfsresultaat vermeldt. | Bij de cijfers staat of ze zijn afgeleid. Via **Herkomst** zie ik de berekening en de weggelaten posten. |
| 09h · [Betrouwbare jaarcijfers in Verdienkracht](../.ai/features/.archive/09h-betrouwbare-verdienkracht/spec.md) | Zie ik na verversen bij elk aandeel van dezelfde onderneming dezelfde cijfers en kan ik nagaan welke jaren mijn oordeel dragen? | Na verversen tonen alle aandelen van een onderneming één jaarreeks. De publicatie bewijst de grondslag, ook bij een SEC-indiening in IFRS. Een later jaar in een andere valuta laat de vergelijkbare jaren in de kasgrafiek staan en blijft apart leesbaar, met jaar, valuta en reden. |
| 09i · [Proef op opgeslagen leveringen](../.ai/features/.archive/09i-proef-op-opgeslagen-leveringen/spec.md) | Ik krijg een stap sneller, zonder dat een fout in het opslaan pas bij de acceptatie opvalt. | Na elke bouw verwerkt `scripts/opslagcontrole.sh` alle 20 leveringen van `loop-65` zonder database. Groen bewijst alleen dat elke levering is gelezen, verwerkt en als geldige JSON voor Opslag is omgezet; of bedragen kloppen, toetsen review en bronproef. Pas het klaarzetten schrijft in de database, en alleen voor de gekozen ondernemingen in de eigen testomgeving van een worktree. Elke stap van de Loop koppelt de broncache daarvoor alleen-lezen, zonder kopie, en toont ze via de gewone route van opslaan en tonen in plaats van ze live op te halen. |
| 09j · [Leasebetalingen uit de toelichting](../.ai/features/.archive/09j-leasebetalingen-uit-toelichting/spec.md) | Ik zie hoeveel kas na leases overblijft en wanneer de aflossing is geschat. | Bij Shell daalt kas tegenover winst over 2021–2025 van 126,6% naar 105,0%. De verhouding en het oordeel “Meer kas dan winst” tonen “afgeleid uit toelichting” en “geschat”. Gebouwd. |
| 09k · [Gemelde posten gebruiken en tonen](../.ai/features/.archive/09k-gemelde-posten-gebruiken/spec.md) | Staat een bedrag in het jaarverslag, dan zie ik het, of ik zie waarom AIMM het niet gebruikt. | Walmart, Philip Morris en ASML krijgen hun omzet terug; bij negen ondernemingen uit de proef vult dit open bedragen. Bestaande bedragen blijven gelijk. Gebouwd. |
| 09l · [Eén broncache](../.ai/features/.archive/09l-een-broncache/spec.md) | Rekent en toetst AIMM met dezelfde jaarverslagen als die ik op het scherm zie? | Elk aandeel dat ik toevoeg, wordt vanaf dan bij elke bouw meegetoetst. Staat een onderneming al in de cache, dan toont AIMM haar zonder de jaarverslagen opnieuw op te halen. Mijn cijfers blijven gelijk. Gebouwd; de overgang op de host is op 22 december 2026 afgerond. |
| 09m · [Nieuw jaarverslag](../.ai/features/.archive/09m-nieuw-jaarverslag/spec.md) | Reken ik met het nieuwste jaarverslag, of is er waarschijnlijk een nieuwer? | Bij elk aandeel zie ik wanneer het volgende jaarverslag er uiterlijk hoort te zijn, en een melding als die maand voorbij is. Bij Sligro staat dat 2025 ontbreekt in de jaarcijfers. Gebouwd. |
| [Sneller verversen](../.ai/features/.archive/sneller-verversen/spec.md) | Is er een nieuw jaarverslag, en hoe snel weet ik dat? | Na **Opnieuw ophalen** zegt AIMM of er een nieuw of gewijzigd jaarverslag is. Bekende verslagen verwerkt AIMM niet opnieuw. Bij Shell scheelt dat ongeveer een halve minuut. De cijfers blijven exact gelijk. Gebouwd met AIMM #259. |

## Wat veronderstelt de koers?

| Stap | Vraag van de belegger | Wat ik op het scherm kan beoordelen |
|---|---|---|
| 13 · [Vereiste groei](../.ai/features/.archive/13-vereiste-groei/spec.md) | Welke groei vraagt de koers? | Ik zie bij een rendementseis van 7%, 8%, 9% en 10% hoeveel de kas per aandeel blijvend moet groeien om de koers te verklaren. Ik vergelijk dat met de eigen groei en zie wanneer blijvende groei niet volstaat. Gebouwd. Bij een open beurswaarde blijven de eigen groei en het deel zonder groei zichtbaar waar de winst dat toelaat. |
| 14 · [Economische waarde en prijsoordeel](../.ai/features/.archive/14-economische-waarde/spec.md) (gebouwd) | Is de koers verdedigbaar gezien wat het bedrijf kan waarmaken? | Ik zie de onderbouwing van de kapitaalkosten en welke groei of marge de koers dan vraagt. In hetzelfde model vergelijk ik die koersvereiste met mijn onderbouwde scenario’s en hun economische waarde. Ik zie of de benodigde groei financierbaar is, of de financiering sluit en hoe minder concurrentievoordeel de duurzame winst, het rendement op nieuwe investeringen en het prijsoordeel beïnvloedt. |

**Beurswaarde · bronproef van 25 december 2026.** AIMM vraagt geen bewijs meer van één soort aandelen,
maar rekent na of het aantal gewone aandelen compleet is. Het aantal uit winst en winst per aandeel staat
tegenover het jaarcijfer van de koersbron, en het gebruikte aantal tegenover haar laatste kwartaalcijfer. Elk
verschil is hooguit 5% en staat bij **Herkomst**. In de bronproef tonen 18 van de 22 ondernemingen een
beurswaarde, tegen 6 ervoor. Bij Ahold Delhaize is dat 31.882 miljoen EUR, met een kasrendement van 7,5% en een
uitkeringsrendement van 6,5%. Alphabet, Nike en Ford houden er geen, omdat zij meer soorten aandelen hebben, en
Iberdrola blijft open. Banken en verzekeraars vallen buiten dit herstel. Stap 13 heeft hiermee de beurswaarde die
zij nodig heeft. De aanleiding staat in het
[kengetallenonderzoek](onderzoek/fundamentele-kengetallen.md#125-bevinding-uit-de-casus-de-beurswaarde), het bewijs in het
[bugfixrapport](../.ai/bugfix/.archive/beurswaarde-open-bij-bewezen-klasse/report.md).

## Duiding: in gesprek met een specialist

Het [oorspronkelijke plan](onderzoek/duiding-versie-1-plan.md) laat de belegger
een opdracht kopiëren en het gesprek buiten AIMM voeren. D4 brengt het gesprek
naar de kaart op **Verdienkracht** of **Prijs**. Kopiëren blijft beschikbaar.
Duiding is de [zesde module](../CLAUDE.md#architectuur) en voert het gesprek met Codex of Claude
op de opgeslagen uitkomsten. De [synthese tot één verhaal](onderzoek/verhaalmodus.md)
blijft een latere stap.

| Stap | Vraag van de belegger | Wat ik op het scherm kan beoordelen |
|---|---|---|
| D1 · [Cijferpakket](../.ai/features/.archive/d1-cijferpakket/spec.md) | Welke cijfers geef ik een specialist mee? | Bij een aandeel kan ik de cijfers van modus 1 als tekst bekijken en kopiëren, met per cijfer de periode, de eenheid en de status. De bedragen zijn dezelfde als op het scherm. Gebouwd. |
| D2 · [Rollen en opdracht](../.ai/features/.archive/d2-rollen-en-opdracht/spec.md) | Hoe begin ik een gesprek met een specialist over dit bedrijf? | Ik kies een specialist, stel eventueel een vraag en kopieer een opdracht met de rol, de regels en het cijferpakket. Het gesprek loopt in een AI-sessie buiten AIMM. Een nieuwe rol vraagt alleen een tekstbestand. In de [proef](onderzoek/duiding-d2-proef/README.md) hielden vijf sessies zich aan vorm, getallen en regels. Gebouwd en geaccepteerd. |
| D3 · [Oogst](onderzoek/duiding-oogst/ronde-1/README.md) | Wat missen de specialisten in de cijfers? | Doorlopend onderzoek. De eerste ronde op 24 december 2026 leverde in 28 gesprekken over tien aandelen zeven kandidaten op. De groeikaart is inmiddels gebouwd. Een gesprek in D4 gaat alleen op mijn verzoek naar de oogst. |
| [D4 · Geïntegreerde dialoog](../.ai/features/.archive/d4-geintegreerde-dialoog/spec.md) | Welke verklaring houdt stand als ik doorvraag? | Ik bespreek een kaart met een van de vijf AI-rollen via Codex, stel vervolgvragen in Tiptap en wissel van rol. Ik kan het gesprek hervatten en vanuit elk antwoord de gebruikte cijfers met hun oorspronkelijke herkomst openen. Uitgebracht en [beproefd met Codex](onderzoek/duiding-d4-proef.md). |
| [D4.1 · Meer ruimte voor de dialoog](../.ai/features/.archive/d4-1-dialoog/spec.md) | Kan ik de uitleg naast de kaart lezen en meteen doorvragen? | Ik lees het antwoord naast de kaart, zie welke kaarten ik meestuur en kan een openingsvraag invoegen die past bij de kaart en de rol. Uitgebracht. |
| [D4.2 · De vraag verrijken in Tiptap](../.ai/features/.archive/d4-2-editor/spec.md) | Wat wil ik de tegenstem precies laten toetsen? | Ik kies een rol en opdracht, voeg aannames, cijfers en citaten toe en controleer vóór verzending wat de specialist krijgt. Uitgebracht. |
| [D4.3 · Vanuit het antwoord naar het bewijs](../.ai/features/.archive/d4-3-cijferverwijzingen/spec.md) | Welk bedrag staat vast en wat is afgeleid? | Ik open vanuit een cijfer de oorspronkelijke bedragen, berekening en herkomst van die beurt. Bij een schatting zie ik de aannames en het bereik. Uitgebracht. |
| [D4.4 · Antwoord meenemen](../.ai/features/.archive/d4-4-antwoord-meenemen/spec.md) | Kan ik een antwoord buiten AIMM gebruiken zonder te verliezen waar het op rust? | Ik kopieer één antwoord als tekst, met notering, periode, peildata, rol, mijn vraag en de gebruikte cijfers. Toevoegingen van AIMM, zoals *niet te controleren*, gaan mee. Uitgebracht en [beproefd op het Shell-gesprek](../.ai/features/.archive/d4-4-antwoord-meenemen/report.md). |
| [D4.5 · Het gesprek overzien](../.ai/features/.archive/d4-5-gesprek-overzien/spec.md) | Wat leverde elke beurt van dit gesprek op? | Ik zie per beurt een rij met mijn vraag, de eerste zin van het antwoord en het aantal gebruikte cijfers. Alleen de laatste beurt staat open. Bij Shell passen drie beurten nu in één blik, tegenover 5.429 px eerder. Uitgebracht en [beproefd op het Shell-gesprek](../.ai/features/.archive/d4-5-gesprek-overzien/report.md). Bekende grens: een vette opening of kop zonder cijfer die een voorwaarde draagt, valt in de rij weg; de open beurt toont haar wel. |
| [D4.6 · Twijfel naast het getal](../.ai/features/.archive/d4-6-twijfel-naast-het-getal/spec.md) | Welk getal kon AIMM niet controleren, en waarom? | De zin blijft heel. Bij het getal staat een teken; een klik toont de reden en het gegeven waar de specialist naar wees. Per antwoord en per rij zie ik het aantal. De kopie houdt de reden als tekst. Uitgebracht en [beproefd](../.ai/features/.archive/d4-6-twijfel-naast-het-getal/report.md): in de testomgeving en op het echte gesprek van Ahold Delhaize van 25 december 2026, met tien gebruikte cijfers en één niet te controleren vermelding. Getallen zonder streep of teken controleert AIMM niet; de uitleg zegt dat. |
| [D5 · De specialist raadpleegt zelf bronnen](../.ai/features/.archive/d5-specialist-raadpleegt-bronnen/spec.md) | Krijg ik een volledig onderbouwd antwoord, en waarop rust het? | De specialist haalt zelfstandig op wat zij mist. Ik zie waarop elk feit rust, en onder het antwoord staan de geopende pagina's met hun herkomst. Een webgetal wordt nooit een cijfer van AIMM. Uitgebracht en [beproefd op Shell en Ahold Delhaize](../.ai/features/.archive/d5-specialist-raadpleegt-bronnen/report.md). Bekende grens: antwoorden verschillen per beurt; slechts één van de drie laatste Shell-antwoorden zei dat het effect van de lagere productie op de groepswinst open blijft. |
| [D6 · Model en denktijd kiezen](../.ai/features/.archive/d6-model-en-denktijd/spec.md) | Welk model beantwoordt mijn vraag, en hoe grondig? | Ik kies per vraag het model en de denktijd. Bij elk antwoord zie ik waarmee het is gemaakt. Uitgebracht in AIMM #290. |
| [D7 · Claude als tweede dienst](../.ai/features/.archive/d7-claude-als-dienst/spec.md) | Houdt de verklaring stand als een andere dienst dezelfde vraag beantwoordt? | Ik kies per gesprek Codex of Claude, met dezelfde cijfers, rol en controle. Uitgebracht in AIMM #296, met een [bronproef](../.ai/features/.archive/d7-claude-als-dienst/bronproef.md) op Ahold Delhaize en Shell en een [bouwverslag](../.ai/features/.archive/d7-claude-als-dienst/report.md). De [echte beurten](../.ai/features/.archive/d7-claude-als-dienst/echte-beurten.md) met Claude zijn geslaagd. |
| [D8 · De vernieuwde dialoog](../.ai/features/.archive/d8-vernieuwde-dialoog/spec.md) | Welke vraag kan mijn oordeel nu nog veranderen, en klopt het cijfer waarop het rust? | Ik begin bovenaan met mijn vraag en kies zo nodig uit drie vervolgvragen van de specialist. Een klik op een bevestigd cijfer toont ook de jaarreeks. Eén balk toont dienst, model en verbruik. Uitgebracht in AIMM #314, met [klikproef](ontwerp/dialoog-vernieuwd/voorbeeld.html), [bronproef](../.ai/features/.archive/d8-vernieuwde-dialoog/bronproef.md) en [bouwverslag](../.ai/features/.archive/d8-vernieuwde-dialoog/report.md). |
| [D9 · De actieve beurt bovenaan](../.ai/features/.archive/d9-actieve-beurt/spec.md) | Kan ik meteen zien wie aan zet is en elke vraag bij haar antwoord terugvinden? | Na Verstuur staat de activiteit direct bovenaan. Ik schrijf boven het antwoord en kan twee vragen met hun eigen bewijs vergelijken. Uitgebracht in AIMM #336. De [klikproef](ontwerp/dialoog-actieve-beurt/voorbeeld.html) onderscheidt belastinglast, operationele betaling en totaal. [Naam bij de cijferlink](../.ai/bugfix/.archive/naam-bij-cijferlink/report.md) neemt de onterechte waarschuwingen uit de live proef weg: AIMM noemt de bronpost bij het getal en raadt het begrip niet meer uit de zin. |

De [architectuurcontrole](../scripts/architectuur/regels.toml) bewaakt ook de grenzen van Duiding.
De gespreksroutes en het werkproces gebruiken alleen de publieke ingang van de module.

**Terugblik op D4.4–D4.6.** De [beoordeling van de dialoog](https://claude.ai/artifact/2YuVZJdxyxGw9p9twgvZGJ)
van 26 december 2026 leidde tot D4.4, D4.5 en D4.6, in die volgorde. De controle wijst in het
Shell-gesprek drie keer een [juist bedrag af](../.ai/bugfix/.archive/juist-bedrag-afgewezen/report.md): een minteken van een aftrekking telde als
teken van het bedrag, en een jaar of begrip elders in de zin verdrong wat bij het getal staat. Dat is hersteld met AIMM #209; het Shell-gesprek
bevestigt nu alle 23 verwijzingen. D4.6 is daarna gebouwd.
Sinds [AIMM #236](../.ai/bugfix/.archive/doorhaling-valt-weg-in-citaat/report.md) laten citaten doorgehaalde woorden weg en blijft het teken van bedragen behouden.
Vervolgknoppen en een rustiger schrijfvlak staan in D8.

## Wat past bij mij?

| Stap | Vraag van de belegger | Wat ik op het scherm kan beoordelen |
|---|---|---|
| 15 · [Persoonlijke prijsgrenzen](../.ai/features/.archive/15-persoonlijke-prijsgrenzen/spec.md) (gebouwd) | Welk rendement mag ik bij deze koers en mijn horizon verwachten? | Het jaarrendement bij de huidige koers uit de gewogen ontvangsten van vier scenario’s, mijn koop- en houdgrens en de modelzone. De verkoopprijs op mijn horizon staat apart van de economische waarde vandaag. |
| 16 · [Positiegrootte](../.ai/features/.archive/16-positiegrootte/spec.md) (gebouwd) | Hoe groot mag mijn belang zijn als het tegenzit? | Het verlies in het gekozen stressscenario en de maximale positie bij mijn verliesbudget en concentratiegrens. Vul ik mijn huidige belang in, dan zie ik hoeveel ruimte resteert of hoeveel ik boven de grens zit. |
| 17 · [Beslissing](../.ai/features/.archive/17-beslissing/spec.md) (gebouwd) | Wat besluit ik en wanneer heroverweeg ik dat? | Bij mijn keuze leg ik de dragende verwachting vast en welke waarneembare verandering aanleiding geeft om die opnieuw te toetsen, bijvoorbeeld een daling van de marge onder een gekozen grens. Ik zie per boekjaar of het cijfer binnen mijn grens blijft en beoordeel zelf of mijn reden nog standhoudt. Eerdere besluiten blijven leesbaar. |

## Onderzoek en bronproeven

### Wat de normalisatie nog kan verbeteren

De audit van `main` (`75e9086`) laat zien dat de XBRL-lezers en koppeltabellen een
bruikbare basis bieden. De grootste winst zit in de afweging wanneer een gerapporteerd
bedrag volstaat. [Eerder onderzoek](onderzoek/normalisatie-aandelenanalyse.md) laat
zien hoe anderen cijfers vergelijkbaar maken en waar hun definities uiteenlopen.

**De kasstroom in 09f, gebouwd.** In de proef blokkeerde een algemene overige
investeringspost bij IFRS de gerapporteerde aankoop, terwijl AIMM die aankoop bij
US GAAP wel gebruikte. Bij [Ahold](onderzoek/bruto-kasinvesteringen.md#bronproef-ahold-delhaize)
vielen daardoor alle zes jaren 2020–2025 uit de vergelijking. Ze tellen nu mee.
Bij [Alphabet](onderzoek/xbrl-aansluiting.md#bronproef-alphabet) is er wél een concrete
beperking. Eén betaling omvat ook overnames. Sinds [09d](../.ai/features/.archive/09d-naamregels/implementation/report.md#veldverschillen-en-hun-reden)
ontbreekt die uitleg. [Herkomst](../.ai/features/.archive/09e-herkomst/spec.md)
toont bij een open totaal alleen de reden, ook als afzonderlijke betalingen bekend zijn.
Bij Alphabet, Heineken en Airbus blijven de bruto investeringen in de broncache open, bij ASML alleen over 2021–2023. In [stap 09](../.ai/features/.archive/09-groei-en-herinvestering/spec.md#acceptatietest-eigenaar)
tellen alleen jaren met vergelijkbare bruto kasinvesteringen én afschrijvingen mee.

### Andere vragen aan de normalisatie

- **Leasebetalingen.** Van de vijf ondernemingen met een bekende vrije kasstroom over vijf jaar
  heeft alleen Ahold ook de leasebetalingen. Bij Shell, TotalEnergies, Apple en Nike
  ontbreekt een afzonderlijke XBRL-post. Voor Shell beschrijft
  [09j](../.ai/features/.archive/09j-leasebetalingen-uit-toelichting/spec.md) de aanvulling uit de toelichting.
  Voor US GAAP beschrijft het bugfixrapport [Leasebewijs](../.ai/bugfix/.archive/leasebewijs-us-gaap/report.md) van 24 december 2026
  wanneer de verslagen geen financiële leases toelichten en de aflossing dus nul is. In de broncache geldt dat alleen voor Netflix.
  Apple heeft financiële leases zonder aflossingspost en blijft open. Nike noemt zijn financiële leases niet materieel
  en meldt geen bedrag; ook dat blijft open. De reparatie staat sinds 24 december 2026 op `main`.
- **Overige investeringsontvangsten.** Ahold meldt ontvangen onderverhuur (138 miljoen EUR in 2025)
  met een eigen begrip dat alleen aan overige investeringskasstromen is verankerd.
  Het [onderzoek](onderzoek/ontvangsten-ahold.md) vond alleen bewijs in tekst; het voorbehoud blijft.
- **Omzet en marge.** De [grens van 0,1%](../.ai/features/.archive/02-verdienkracht/bronnenonderzoek.md#aansluiting-binnen-de-jaarregel)
  was bedoeld als waarschuwing. Bij US GAAP kan de [omzet nu wegvallen](../backend/aimm/normalisatie/ondernemingen/bedrijfsresultaat.py#L88)
  als die meer dan 0,1% van de omzet boven de som van kostprijs en brutowinst ligt.
  Wanneer verandert dat verschil het oordeel over de marge?
- **Banken.** Het [herstel van de bankresultaten](../.ai/bugfix/.archive/bankresultaten-esef/report.md) gaf Nordea (2023–2025)
  en Santander (2021–2025) hun inkomsten en kostenratio terug. Nordea 2021 en 2022 en ING 2022 blijven open.
- **Sectorbron, geparkeerd op 2 januari 2027.** [AIMM zonder EODHD Fundamentals](../.ai/features/.archive/los-van-fundamentals/spec.md)
  neemt sector en rekenmodel over van FinanceDatabase, een lijst die vrijwilligers onderhouden. Hoe betrouwbaar en stabiel is zij, en is er
  een betere openbare bron? In de [bronproef](../.ai/features/.archive/los-van-fundamentals/bronproef.md#sector-en-rekenmodel) klopte het rekenmodel bij
  alle 36 noteringen; bij 47 ISIN's spreekt de bron zichzelf tegen. Ook open: past het gewone rekenmodel bij kredietverstrekkers als Affirm en
  ORIX? De hele industrie `Payments & Specialty Finance` krijgt het (besluit Erwin, 2 januari 2027), omdat Adyen daaronder valt.
- **Vervolg op de 20-F en 40-F.** Vier vragen vallen buiten [die stap](../.ai/features/jaarcijfers-uit-20f-en-40f/spec.md#buiten-deze-stap).
  Hoeveel aandelen vertegenwoordigt een certificaat (ADR)? Zonder dat getal blijven koers / winst en beurswaarde open bij onder meer Alibaba en TSMC.
  Is het bedrijfsresultaat af te leiden als het verslag het niet meldt, zoals bij Barrick, Agnico Eagle en Canadian Natural? Vanaf boekjaar 2027
  verplicht IFRS 18 dat bedrag. En wat vragen banken en verzekeraars met zo'n verslag, en de tussentijdse winst uit een 6-K?
- **Bedrijfsresultaat en kapitaalrendement.** Welke afleidingen, publicatiekeuzes
  en correcties voor [herzieningen](onderzoek/xbrl-aansluiting.md) en
  [afgestoten activiteiten](onderzoek/groei-en-herinvestering.md#sanofi--opella)
  verbeteren het oordeel? Bij [Genuine Parts](onderzoek/bedrijfsresultaat-gpc.md)
  levert een eenvoudige aftrekking een bruikbaar bedrijfsresultaat op. Bij
  [Shell](onderzoek/bedrijfsresultaat-xbrl.md) bleef het na 09d over 2019–2025 open.
  Sinds [09g](../.ai/features/.archive/09g-bedrijfsresultaat/spec.md) leidt AIMM het af uit
  netto-omzet min de lasten exclusief rente, met alle overige baten erbuiten
  (Shell 2025: 27.582 miljoen USD, Chevron 2025: 16.674). ExxonMobil blijft open:
  `Revenues` is daar het totaal van alle baten vóór de lasten, zonder uitsplitsing die
  de netto-omzet aanwijst ([bronproef](onderzoek/bedrijfsresultaat-exxonmobil.md)).

### Stand na 09e

De [vergelijking van 20 leveringen](../.ai/features/.archive/09e-herkomst/implementation/report.md#gelijke-cijfers)
liet alle cijfers ongewijzigd. De architectuurcontrole vond geen schendingen.

- De [bronproeven](../.ai/features/.archive/09e-herkomst/implementation/report.md#bronproeven) bevestigen
  dat de ESEF-viewer de juiste feiten selecteert. De bedragen van Apple zijn in het hoofddocument
  gecontroleerd. De browserproef met de SEC-viewer staat nog open wegens HTTP 403.
- De [proefset van 09e](../.ai/features/.archive/09e-herkomst/implementation/report.md#bedragen-zonder-label-link-of-id)
  bevat voor Sampo 47 feiten. Voor Tryg vond AIMM in de opgeslagen publicaties geen geconsolideerde
  jaarcijfers. De [Europese bronproef](theorie/verzekeraars/rekenkader.md#europese-bronproef) vond die
  wel in het ESEF-pakket van Tryg zelf. Het verschil tussen de bronnen vraagt nog onderzoek.
- Een overzicht van de koppeltabellen blijft een afzonderlijke wens.

**Vervolgvraag voor [stap 4 van het voorstel](#wat-komt-hierna).** Hoeveel investeringen en extra werkkapitaal vraagt groei
en hoeveel extra operationele winst levert die groei later op?

## Architectuur en onderhoud

### Doorlooptijd van bouw tot livegang

**Besloten op 30 december 2026.** Erwin heeft de [proef met één lus zonder vaste opslagcontrole](../.ai/features/.archive/sneller-live-met-een-controle-per-taak/spec.md)
laten vervallen. De controles uit 09i en 09l blijven actief. Sinds `3ba0ba7` bepaalt ook
het beschikbare containergeheugen hoeveel leveringen de opslagcontrole tegelijk verwerkt.

**Gemeten.** In de eerste zes ronden van #331 en #332 hielden de servercontroles samen
het herstel in twee ronden op, in totaal ongeveer vier minuten. Bouw en herstel kostten
veel meer tijd. Hoeveel vertraging de opslagcontrole afzonderlijk veroorzaakte en hoeveel
eerder de release zonder die controle klaar zou zijn geweest, is onbekend.

**Open.** Onderzoek eerst welke herstelronden met betere voorbereiding of een eerdere
bronproef te voorkomen waren. Vergelijk daarvoor in de logboeken van vergelijkbare lussen
de tijd van bouwstart tot livegang. Splits bouw, review, controles en herstel uit, zoek
naar dubbele controles op dezelfde versie en tel overlappende tijd één keer.
Overweeg een controle pas te schrappen als de aantoonbare tijdwinst opweegt tegen het
risico dat fouten pas na livegang opvallen.

**Afgerond.** De aparte spec [betrouwbare cijfers bij verwerkingsfouten](../.ai/features/.archive/betrouwbare-cijfers-bij-verwerkingsfouten/spec.md)
is vervallen. Sinds [lus #323](../.ai/bugfix/.archive/bewaarde-cijfers-bij-opslagfout/report.md)
blijft de bewaarde analyse na een opslagfout ook bij opnieuw openen zichtbaar.

### Architectuurcontrole in de Loop

De Loop meet `scripts/architectuur.sh` als aparte
controle en wijst haar in `.ai/loop.json` aan als structuurcontrole. Zijn alleen structuurcontroles rood,
dan herstelt eerst de stap Refactor de structuur zonder uitkomsten, tabellen, strategieën of testverwachtingen
te wijzigen. Lukt dat niet, dan herstelt Build met de reden van Refactor
([PromptManager-spec](../../../pma/promptmanager/.ai/features/.archive/loop-refactorstap/spec.md),
[notitie 973](http://localhost:8503/note/view?id=973&p=36)).

### Architectuur: bekende afwijkingen

De [architectuuraudit](http://localhost:8503/prompt-template/view?id=296&p=36) bouwt voort op deze lijst.
Zij meldt wat nieuw of teruggekeerd is en noemt de regels waarmee de lijst bij te werken is.
De kolom Stand vermeldt per afwijking het herstel en wat nog openstaat.

**Audits.** 19 december 2026 op `ddaa8da`, 23 december op `7292dda`, 28 december op `c850031`, 29 december op `7034c71`,
30 december op `9b27ec2`.

**Hersteld.** Keert zo'n klasse terug, dan ligt de oorzaak bij de bron en niet bij het geval.

- Gegevensbasis los van de analyse-uitkomst, zelfstandige stappen:
  [gegevensbasis-los-van-analyse](../.ai/bugfix/.archive/gegevensbasis-los-van-analyse/report.md).
- Rapportage beslist zelf, gedragstest op de route van de belegger:
  [rapportage-beslist-zelf](../.ai/bugfix/.archive/rapportage-beslist-zelf/report.md).
- Opslag, opruimen en applicatie kennen regels van Normalisatie, modelregels in gedeelde code:
  [regels-bij-hun-eigenaar](../.ai/bugfix/.archive/regels-bij-hun-eigenaar/report.md).

| Afwijking van de Architectuur | Waar | Sinds | Stand |
|---|---|---|---|
| Bij een opslagfout verbergt Verdienkracht de bewaarde analyse en meldt een verbindingsprobleem | `app.py`, `verdienkracht/jaarcijfers.ts` | 30 dec | hersteld en live op 30 dec (`4be21f1`, lus #323) via [bugfixrapport](../.ai/bugfix/.archive/bewaarde-cijfers-bij-opslagfout/report.md). Nagebootst bij Ahold, zowel bij het bewaren van de jaarcijfers als van de analyse. |
| Een ontbrekend of onleesbaar rapportpakket geeft een ander bedrag in plaats van een open bedrag, zoals de omzet van Heineken en het rentesaldo van Shell | `normalisatie/xbrl.py`, de regels die een bedrag kiezen | 30 dec | hersteld en live op 30 dec (`c57d6c9`, lus #331): zonder leesbaar pakket blijft zo'n bedrag open met het pakket en het jaar als reden; met alle pakketten bleven de bedragen gelijk. Bewust niet gedekt: een pakket dat de uitgever zelf met een fout schema publiceert geeft een open bedrag zonder pakketmelding. [Bugfixrapport](../.ai/bugfix/.archive/bedragen-zonder-rapportpakket/report.md) |
| Het scherm bepaalt zelf welke uitkomsten na een verversing vergeleken worden en meldt soms ten onrechte "ongewijzigd" | `frontend/app/verdienkracht/index.tsx` | 30 dec | hersteld en live op 30 dec (`41e3f9a`, lus #332): de vergelijking volgt wat de kaarten tonen; [bugfixrapport](../.ai/bugfix/.archive/uitkomsten-ten-onrechte-ongewijzigd/report.md) |
| Vergelijking, Beslissing, Waardering, Prijsgrenzen en Positie gebruiken het cijfercontract niet en concluderen nog zelf: de zin over IFRS en US GAAP, "beperkt vergelijkbaar", het grenswoord bij rente en "geschonden" | `frontend/app/vergelijking.tsx`, `beslissing/index.tsx`, `waardering/uitkomst.tsx`, `waardering/prijsgrenzen.tsx`, `waardering/positie.tsx` | 30 dec | open; geen verkeerd gevolg gevonden. Meenemen als die schermen toch wijzigen |
| Rapportage legt betekenis vast: bankmaten, "vóór belasting", leasevoorbehoud, formules, aandelensoort uit een broncitaat, "verschil in de bron", de inhoud van Overig | `frontend/app/vergelijking.tsx`, `verdienkracht/rapport.tsx`, `koersgrafiek.tsx`, `verdienkracht/optelsom.tsx`, `verdienkracht/winstbrug.tsx`, `aandelenstand.tsx` | 28 dec | open, teruggekeerd en uitgebreid op 29 dec; [design.md](ontwerp/design.md) legt de optelregel met "verschil in de bron" bij Rapportage. Inventaris 29 dec: 52 gevallen in 31 bestanden. Besloten op 29 dec (Erwin): herstel in twee delen, na de [prijsregel](../.ai/bugfix/.archive/prijs-past-op-een-plek/report.md). Deel 1: lezen wat Analyse al levert, hersteld en live op 29 dec (`a25f006`) via [bugfixrapport](../.ai/bugfix/.archive/rapportage-leest-wat-analyse-levert/report.md); het bouwverslag sluit met de lijst van wat de schermcode nog zelf schrijft. Open uit de review: om alleen de boekjaren van een gesprek te tonen kopieert `overPeriode` alle namenlijsten (`frontend/app/dialoog/basis.ts`); geen gevolg voor het oordeel. Open uit het bouwverslag, bevestigd op 29 dec in de app en in de opgeslagen uitkomsten: zonder vergelijkbare kasjaren (Sligro, Micron over 5 jaar) levert `kas_per_winst` geen valuta en schrijft `verdienkracht/kerncijfers.tsx` "miljoenen undefined" in het voorbehoud van de tegel. Die tekst staat niet op de kaart, niet in de pakkettekst en gaat niet naar het model. Zij staat wel in de toelichting bij dat open cijfer en verschijnt onder "Gebruikte cijfers" als een antwoord het aanhaalt (`frontend/app/dialoog/onderbouwing.tsx`). De startversie deed dat ook; geen bedrag is fout. Hersteld en live op 29 dec (`eb0d10d`, AIMM #308): zonder enig jaarbedrag vervalt de hele jaarzin, zie het [bugfixrapport](../.ai/bugfix/.archive/jaaroverzicht-zonder-bedragen/report.md). Deel 2: wat het scherm zelf uitrekent, indeelt, per model kiest of uit tekst afleidt, in drie stappen per soort beslissing. Stap 2a: hoe een bedrag is vastgesteld (status en "geschat"), hersteld en live op 29 dec (`c0eb0fc`) via [bugfixrapport](../.ai/bugfix/.archive/status-van-een-bedrag-bij-analyse/report.md): alleen `analyse/vaststelling.py` kiest status en merk, het scherm verzint geen van beide. De lus stopte na zes reviews; Erwin besloot op te leveren. Geen getal wijzigde; in 218 teksten kwam het schattingsmerk erbij of verviel het (besluit Erwin, 29 dec). Het punt uit review 6, het nagerekende aantal aandelen zonder merk naast hetzelfde aantal met merk, is hersteld en live op 29 dec (`e87f9f1`) via [bugfixrapport](../.ai/bugfix/.archive/nagerekend-aantal-zonder-schattingsmerk/report.md): lus #305, één bouw en één review. De stappen 2b (naam en formule) en 2c (zinnen op rekenmodel, grondslag of teken) vervallen als losse rondes: elke review vond een nieuwe variant, omdat elke kaart een eigen vorm heeft. In plaats daarvan legt de spec [Eén vorm voor een getoond cijfer](../.ai/features/.archive/een-vorm-voor-een-cijfer/spec.md) het contract tussen Analyse en Rapportage vast: Analyse levert elk cijfer met zijn betekenis (`analyse/cijfer.py`), het scherm toont het en leest het niet meer terug uit zijn eigen weergave. Eerste kaart: Herinvestering, live op 29 dec (`050d00f`) via lus #306, zie het [verslag](../.ai/features/.archive/een-vorm-voor-een-cijfer/report.md): alle 441 cijfers van de kaart gelijk, en de vorm is ook ingevuld voor een groei, een uitkomst in woorden, koers / winst met koersdag en een punt in de koersgrafiek. Zichtbaar anders: de reeksstatus in de grafiek bij ASML en Sligro. Tweede kaart: Koers en jaarwinst, met 2.538 van de 7.449 cijfers de grootste; live op 30 dec (`dfee86f`) via lus #310 met spec [Koers en jaarwinst op het cijfercontract](../.ai/features/.archive/koers-en-jaarwinst-op-het-cijfercontract/spec.md), [bronproef](../.ai/features/.archive/koers-en-jaarwinst-op-het-cijfercontract/bronproef.md) en [verslag](../.ai/features/.archive/koers-en-jaarwinst-op-het-cijfercontract/report.md). Geen getal, status of merk wijzigde; bij 1.534 cijfers staat het voorbehoud van de kaart nu ook in de cijferlijst en in de pakketteksten kwamen 34 regels erbij (akkoord Erwin, 29 dec). De schermcode van de kaart noemt geen bron meer bij naam. Open uit de review: bij een nagebootste wisseling van verslagvaluta geldt de formule met wisselkoers voor de hele dagreeks; geen bedrag is fout. Besloten op 30 dec (Erwin): overal "niet zinvol", met het verliesbedrag in de reden; zie het [bugfixrapport](../.ai/bugfix/.archive/niet-zinvol-in-plaats-van-open/report.md). Geen negatieve koers / winst: die wijst de verkeerde kant op. Hersteld en live op 30 dec via lus #329. Een winstrendement (winst gedeeld door koers) is een mogelijk nieuw cijfer, niet gestart. Ook besloten op 30 dec (Erwin, akkoord met het verschil zoals het is): op een dag zonder wisselkoers valt Prijsmaatstaven terug op de dag ervoor en laat Koers en jaarwinst koers / winst open. Derde stap: Uitkering en kas, Vereiste groei en Prijs door de jaren, live op 30 dec (`28efbfc`) via lus #317 met [spec](../.ai/features/.archive/uitkering-groei-en-prijshistorie-op-het-cijfercontract/spec.md), [bronproef](../.ai/features/.archive/uitkering-groei-en-prijshistorie-op-het-cijfercontract/bronproef.md) en [verslag](../.ai/features/.archive/uitkering-groei-en-prijshistorie-op-het-cijfercontract/report.md). Geen getal, grens, status of merk wijzigde. De cijferlijst kreeg 64 cijfers die de kaart al toonde: de periodecijfers en de open groeiregels (besluit 30 dec onder het mandaat van Erwin). De grafiek van Uitkering en kas volgt nu ook welke betaling volgens Analyse in het kasverschil meetelt. Open uit de review: bij uitsluitend open jaren noemt de openingsvraag het voorbehoud over het begin van de notering en de kaart niet; de startversie deed dat ook. Vierde stap: Winst en kas en Brug van winst naar kas via lus #327 met [spec](../.ai/features/.archive/winst-en-kas-op-het-cijfercontract/spec.md) en [verslag](../.ai/features/.archive/winst-en-kas-op-het-cijfercontract/report.md). Bij 36 posten van de brug staat nu waarom ze open zijn. Vijfde en laatste stap op 30 dec: alle overige kaarten in één keer, met [spec Prijsmaatstaven](../.ai/features/.archive/prijsmaatstaven-op-het-cijfercontract/spec.md) en [spec Weerbaarheid, Rendement en Klant](../.ai/features/.archive/weerbaarheid-rendement-en-klant-op-het-cijfercontract/spec.md); Groei, Winstbrug, Aandelen, Jaarcijfers en Kerncijfers volgden dezelfde aanpak zonder eigen spec. Geen bedrag wijzigde bij twaalf aandelen over 5 en 10 jaar. Een groepswinst per 100 in een verliesjaar heet in de cijferlijst nu "verlies", net als in de tabel. De lijst `nog_zelf` is leeg. Laatste rest, ook op 30 dec: de tegel Uitkeringsrendement en de zinnen onder Uitkering en kas en onder Jaarcijfers en marge komen nu kant-en-klaar uit Analyse; de cijferpakketten van twaalf aandelen over 5 en 10 jaar bleven letterlijk gelijk. Wat het scherm houdt: een reden van Analyse bij gelijke jaren samenvoegen, de optelregel volgens design.md en de melding over een bron die niet bereikbaar is. Eerdere gesprekken zijn met deze versie onleesbaar; de app meldt dat. Vaste uitleg mag blijven en staat sinds 29 dec in `CLAUDE.md` |
| De regel "prijs past bij deze gegevens" stond op vijf plekken naast `prijs_verouderd`; `_bijgewerkte_prijskern` herhaalde de voorwaarden van `werk_bij` | `app.py`, `frontend/app/prijs.tsx`, `cijferpakket.tsx` | 28 dec | hersteld via [bugfixrapport](../.ai/bugfix/.archive/prijs-past-op-een-plek/report.md): alleen Analyse beslist (`prijs_past`, `prijs_op_koersbestand`) en `_openstaand` kent als enige de voorwaarden van `werk_bij`. Live op 29 dec (`71256bc`). Open uit de review: bij blijvend achterlopende jaarcijfers leest Prijs dezelfde jaarcijfers drie keer (`frontend/app/prijs.tsx`); geen gevolg voor wat de belegger ziet |
| De eerste koersdag van een notering begrenst de levering van de onderneming | `bronlevering.lever`, `Verdienkracht.koersbegin`, `voor_esef.bij_aanvang` | 28 dec | open. Gevolg bepaald op 30 dec: na het toevoegen van een oudere notering kan koers / winst op oude dagen openblijven tot een verversing. Geen route naar een verkeerd bedrag gevonden |
| Lezers beslissen over teller, leasebetaling en aandelensoort | `lezers/banktoelichting.py`, `lezers/toelichting.py`, `lezers/jaarverslag.py` | 28 dec | open |
| Opslag leest velden uit uitkomsten van Normalisatie en Analyse | `Jaarcijfers.indelingen`, `Waarderingen.lijst` | 28 dec | `Waarderingen.lijst` hersteld en live op 29 dec (`7d4f11f`) met spec [Opslag biedt bewerkingen in begrippen](../.ai/features/.archive/opslag-bewerkingen-in-begrippen/spec.md): de eigenaar van de berekening bepaalt de samenvatting. A1 kent hiervoor geen uitzondering meer. Open: `Jaarcijfers.indelingen` leest de indeling in Python uit de reeks |
| De applicatie beheert de tabel `opvragen` met eigen SQL | `app.py` | 28 dec | hersteld en live op 29 dec (`7d4f11f`) met dezelfde spec: de stand van een ophaalactie en de gezondheidscontrole lopen via Opslag. A1 meldt sindsdien elke SQL buiten Opslag; de uitzondering voor eigen tabellen is uit de controle verwijderd |
| De indeling van het cacheregister lekt via `Vermelding.item` | `bronlevering.py`, `app.py`, `opruimen.py`, `scripts/broncache.py` | 28 dec | open |
| De tabelindeling van Opslag is de interface: de applicatie noemt tabellen en kolommen | `opslag.Gesprekken.voeg_toe`, `dialoog.py`; `opslag.vul_kernen`, `app._KERNEN` | 28 dec | `vul_kernen` hersteld en live op 29 dec (`7d4f11f`) met dezelfde spec: de applicatie geeft per soort gegeven de eigenaar van de kern mee en noemt geen tabel of kolom. Open: `Gesprekken.voeg_toe` met `dialoog.py`. Open uit de review: een bewaarde berekening met een veld dat geen versie van AIMM kon bewaren, blokkeert het automatisch openen (nagebootst; de startversie had dezelfde fout) |
| Normalisatie weet welke velden Prijs voor zijn herkomst leest | `normalisatie._KERN`, `analyse/prijs._herkomst` | 29 dec | open; faalt veilig: koers / winst verdwijnt dan uit Mijn aandelen. Bewaakt in `test_prijs`. Spec [Een vaste vorm tussen Normalisatie en Analyse](../.ai/features/.archive/vaste-vorm-tussen-normalisatie-en-analyse/spec.md) (gereviewd op 30 dec, lus #316, vier ronden) met [bronproef](../.ai/features/.archive/vaste-vorm-tussen-normalisatie-en-analyse/bronproef.md). Niet gebouwd: de review toonde dat de winst klein is en het risico echt. Normalisatie leest alle vijf delen van `per_aandeel` zelf, dus de herkomst van Prijs voegt nu niets aan de kern toe. Een lijst van over te nemen velden kan een voorwaardelijk voorbehoud zoals `waarschuwing` stil laten vervallen, waar de uitsluitlijst het doorlaat. Een hernoeming van private namen kan stil misgaan, zoals bij `_JAARVERSLAG` naast `JAARVERSLAG`, waardoor een nieuwe 10-K ongemerkt blijft. Geen van de drie verandert een bedrag of oordeel. Besluit Erwin op 30 dec: zo laten. De spec staat als naslag in het archief |
| Opslag kent de bronnaam `EODHD` en de onderbrekingsregel van een beurt | `opslag.py` | 28 dec | open |
| Het bankmodel mist de strategie-interface | `normalisatie/banken.py` | 28 dec | hersteld en live op 30 dec (`baca30d`, lus #322) met spec [Het bankmodel achter de strategie-interface](../.ai/features/.archive/bankmodel-achter-de-strategie-interface/spec.md): drie kostenstrategieën in `normalisatie/banken/strategieen` achter één interface, verplicht gesteld in de architectuurcontrole. De jaarcijfers van alle twintig leveringen van de vaste lijst, waaronder de vijf banken, zijn gelijk gebleven. Open: de foutafhandeling van het bankmodel meldt vier soorten fouten als "geen bruikbare jaarcijfers" |
| De opdracht wordt op twee plekken opgesteld | `frontend/app/duiding.tsx`, `duidingsbestanden.ts`, `duiding/opdracht.py` | 28 dec | open |
| Modelregels staan in de verdelers | `analyse/__init__.py`, `normalisatie/__init__.py`, `overname.py` | 28 dec | open, teruggekeerd |
| A1 en de opslagcontrole draaien niet bij een release | `scripts/release.sh` | 28 dec | open; in elke lus zijn beide wel verplicht (`.ai/loop.json`), dus dit raakt alleen een release buiten een lus. De gedragstest en databasetests horen er sinds [dit bugfixrapport](../.ai/bugfix/.archive/release-zonder-gedragstest/report.md) wel bij. De release hergebruikt het bewijs van `check.sh` voor dezelfde inhoud |
| A1 ziet de frontend (`frontend/app`, `frontend/pages/api`), `haal_prijsbron`, de gedeelde modules, SQL in `scripts/` en veldlezingen in Python niet | `scripts/architectuur/regels.toml` | 23 dec | open; SQL buiten Opslag en JSON-paden in de SQL van Opslag ziet A1 sinds 28 dec. Sinds 29 dec zonder uitzonderingen: elke SQL buiten Opslag en elk JSON-pad in de SQL van Opslag is een melding. Sinds 30 dec leest regel A6 de schermcode: een schermbestand dat een cijfer zelf benoemt in plaats van het cijfer van Analyse te tonen, is een melding. Alle kaarten van Verdienkracht en Prijs staan sinds 30 dec op het cijfercontract en de lijst `nog_zelf` is leeg. A6 ziet niet een scherm dat zelf een zin over een cijfer schrijft; de overige punten in deze regel blijven open |
| Twee proefscripts schrijven rechtstreeks in tabellen van Opslag | `scripts/proef_overgang.py`, `scripts/proef_dialoog.py` | 23 dec | open; testgereedschap |
| Aantal aandelen uit EODHD, ook als de publicatie het in XBRL meldt, en zonder standaardbegrip en peildatum | `normalisatie/per_aandeel.py` | 28 dec | hersteld en live op 29 dec (`def0bf9`) met spec 07m: ASML gerapporteerd, TotalEnergies afgeleid, de rest EODHD met de reden. Sinds 29 dec algemene regel in `CLAUDE.md`: XBRL eerst, een andere bron alleen als het gegeven ontbreekt en dan genormaliseerd naar XBRL. Spec [07m](../.ai/features/.archive/07m-aantal-aandelen-xbrl-eerst/spec.md) met [bronproef](../.ai/features/.archive/07m-aantal-aandelen-xbrl-eerst/bronproef.md) |
| Een totaal van het SEC-voorblad blijft gelden nadat de onderneming het is gaan uitsplitsen: bij Nike staat het aantal aandelen van 17 juli 2015 als "gerapporteerd" | `normalisatie/per_aandeel.py`, `analyse/prijs.py` | 30 dec | hersteld en live op 30 dec (`3aeb51a`, lus #325) via [bugfixrapport](../.ai/bugfix/.archive/verouderd-aantal-aandelen-van-het-voorblad/report.md): de reeks eindigt met het eerste verslag zonder totaal; bij Nike is het aantal nu open met de reden, zoals bij Alphabet. Akkoord Erwin op 30 dec. De eerste lus (#324) is gestopt omdat het rapport de oudere koers onnauwkeurig beschreef |
| Onder dezelfde regel getoetst: de tussentijdse berichten en de dividendreeks van EODHD | `normalisatie/` | 29 dec | tussentijdse berichten afgerond: zij komen uit SEC/XBRL (audit 29 dec). Dividendreeks: de audit stelt voor af te sluiten. Zij dient alleen het koersrendement en vraagt ex-datums per notering; niet uitputtend onderzocht of XBRL die meldt |
| Tekst telt als bewijs voor één aandelensoort | `normalisatie/per_aandeel.py`, `lezers/toelichting.py` | 28 dec | toegestaan op 29 dec en vastgelegd in `CLAUDE.md`: alleen waar XBRL het niet beslist, met citaat en vindplaats |
| Vallen prijsbronnen onder "Eerst Opslag raadplegen"? | `app._haal_prijsbronnen` | 23 dec | besloten op 29 dec en vastgelegd in `CLAUDE.md`: erbuiten. Afgerond: twee routes gebruiken dezelfde regel (`_aan_de_beurt`) en dezelfde ophaalfunctie (audit 29 dec) |
| Is een vaste lijst als terugval een proefselectie? | `Broncache._van` | 23 dec | toegestaan op 29 dec en vastgelegd in `CLAUDE.md`: het register gaat altijd voor; alleen een onbekende onderneming komt uit een vaste lijst |
| `≈` bij het kasrendement gelijktrekken met het uitkeringsrendement | `analyse/prijs.py` | 23 dec | hersteld en live op 29 dec via [bugfixrapport](../.ai/bugfix/.archive/kasrendement-zonder-schattingsteken/report.md). Open uit de review: de afzonderlijke rendementen op dividend en inkoop tonen geen eigen `≈`; de tegel noemt de reden bij het totaal |
| De leasebetaling uit tekst rust op één bewezen uitgever | `ondernemingen/leasebetalingen.py` | 28 dec | besloten op 29 dec: laten gelden. De toestemming van stap 09j blijft staan en de regel noemt geen onderneming. Hij slaat nu alleen bij Shell aan |
| De afscherming van Codex rust op gereedschap dat Codex zelf uitzet; het werkproces in dezelfde container kent het databasewachtwoord | `duiding/codex.py`, `duiding/claude.py`, `compose.yaml` | 28 dec | nagekeken op 29 dec: klopt. Het model krijgt een lege omgeving, geen broncache en geen sleutels van de API. Drie lagen van Codex houden ander gereedschap tegen en de versie staat vast. Faalt die afscherming, dan staan het wachtwoord en de aanmelding bij Codex in dezelfde container. Risico aanvaard op 29 dec (besluit Erwin). Opnieuw toetsen bij een nieuwe versie van Codex. Sinds D7 staat ook het token van Claude in deze container. Claude krijgt alleen zoeken, webpagina's lezen en de eigen opgeslagen pdf's; andere bestanden weigerde hij in de [proef](../.ai/features/.archive/d7-claude-als-dienst/report.md) |

**Afwijkingen van principes en besluiten sinds 28 december.**

- Normalisatie heeft meer dan één taak: de applicatie gebruikt 41 publieke namen, waaronder bronplanning
  (36 op 28 december). `app.py` groeide van 1.303 naar 1.507 regels.
  Bewust niet herzien (30 december): een andere indeling van die namen verandert geen uitkomst en raakt elke aanroep.
- De applicatie en `opruimen.py` bevatten beslisregels: status, meldingen en bewaarregels. Nagelezen op 30 december:
  geen bedrag of prijsregel staat dubbel en de bewaarregels horen volgens README en docstring in `opruimen.py`. Een
  algemene verhuizing is daarom niet gerechtvaardigd. Eén regel kan onterechte zekerheid geven: `_raakt_cijfers`
  noemt een oudere onleesbare levering zonder gevolg, terwijl Prijs er bewijs uit kan halen; zie het
  [bugfixrapport](../.ai/bugfix/.archive/onleesbare-levering-met-bewijs/report.md) (nagebootst). De review toonde het zwaarste gevolg: valt het bewijs weg, dan telt een oude jaarwinst door en toont Prijs per dag een koers / winst die open hoort te staan. Hersteld en live op 30 dec (`ac44239`, lus #319): Normalisatie beantwoordt of een leesfout Prijs bewijs laat verliezen, en de belegger leest dan een voorbehoud bij Prijs in plaats van "De getoonde cijfers veranderen hierdoor niet". Voor de twaalf aandelen is alles gelijk gebleven. Klein en open: de
  vervalregel van een opvraagfout staat twee keer in `app.py` (`>=` en `>`), "open wedervraag" is in `dialoog.py` en
  `opslag.py` verschillend bepaald, en een voorbehoud na een geslaagde verversing krijgt de status "mislukt".
- Analyse verwijdert interne velden van Normalisatie met een uitsluitlijst. Blijft zo: de spec
  [Een vaste vorm tussen Normalisatie en Analyse](../.ai/features/.archive/vaste-vorm-tussen-normalisatie-en-analyse/spec.md)
  wordt niet gebouwd (besluit Erwin, 30 december).
- Private namen dienen als interface tussen normalisatiemodules en in testbestanden: 12 van de 35 met directe imports en aanroepen
  (telling audit 29 december; de eerdere 20 van de 36 is niet te bevestigen).
  Dezelfde niet gebouwde spec telt in de productiecode 26 importregels en 8 lezingen. Ook dit blijft zo.
- Modelcode leidt de grondslag af uit het kanaal (`verslagperiode`), sinds 29 december ook in `winstposten.py`.
- `normalisatie/banken/__init__.py` vangt vier fouttypen en meldt dan "geen bruikbare jaarcijfers".
- Waarschuwingen in de gespreksbasis komen uit het verzoek; een mislukte koersopvraag is nergens opgeslagen.
- `scripts/vergelijk.py` speelt de volgorde van `verzamel` na met een eigen brontabel (sinds 23 december).

**Kan weg.**

- Dode code: `is_kop`, `rolnaam` en `laatste_paddeel` in `lezers/xbrl.py`, `_AS` in `aandeelhouders.py`,
  `leeg` in `verplichtingen.py`, het veld `schaal=1`, `Verdienkracht.onderneming` en de oude migratie in `opslag.py`.
- `zet_klaar` is testgereedschap in `app.py`; `ANALYSES` is een register met één regel.
- `vul_kernen` blijft: zonder kern geeft Opslag een leesfout (specreview 29 december), dus na herstel of een gewijzigde
  bepaling van de kern vult de applicatie aan. De tabelnamen staan nu alleen in Opslag.
- Dubbel: `_STANDAARD`, de formuliersets, de afrondingsmarge, de schaalformule in de frontend
  en de grens van 1 tot en met 15 jaar in `app.py` en `waardering/model.ts`.
- Tests: bij herlezing op 28 december bleef weinig over. De woordtelling in `test_gegevensbasis` en de koppentest in
  `test_verslagtekst` bewaken wel iets. `test_indeling` is op 29 december verwijderd: van de sector hangt geen bedrag
  of oordeel af. De procestest in `test_esef` blijft (besluit Erwin,
  29 december): alleen zij bewaakt de grens van drie verzoeken over alle ophaalprocessen samen.
  De audit van 29 december adviseert `test_een_gebrek_in_de_uitkomst_verbergt_de_koers_in_de_lijst_niet` te verwijderen:
  het scherm toont zo'n fout als "niet te lezen".

## Opleveringen en eerdere proeven

Sinds 1 januari 2027 toont Verdienkracht bij banken en verzekeraars ook de
[eerdere opgave van de winst vóór belasting](../.ai/bugfix/.archive/herziening-voor-belasting/report.md)
als die afwijkt (AIMM #359, `7fe6b7c4`). Voor 2022 is het verschil zichtbaar bij ASR,
NN, Sampo en Nordea. Bij ASR en Sampo staat er ook hoe de herziening het verloop vanaf 2021 beïnvloedt.

[10 · Weerbaarheid](../.ai/features/.archive/10-weerbaarheid/spec.md) staat live op **Verdienkracht**.
In het laatste boekjaar van de 15 ondernemingen uit de bronproef bewijst de kas 6 keer een tekort en 4 keer een overschot.
Bij Ahold Delhaize, Shell, Iberdrola, UnitedHealth en Philip Morris bleef de dekking onzeker.
[Kas tegenover verplichtingen](../.ai/features/.archive/kas-tegenover-verplichtingen/spec.md) staat sinds 30 december 2026 live en geeft over 2025
Shell en Heineken een overschot onder een aanname van AIMM, en Genuine Parts een bewezen tekort ([bouwverslag](../.ai/features/.archive/kas-tegenover-verplichtingen/report.md)).
Het [bouwverslag](../.ai/features/.archive/10-weerbaarheid/report.md) verklaart de grenzen en open jaren.
Bij [saldering](../.ai/bugfix/.archive/tekort-na-saldering/report.md) telt wat na aftrek zeker aan schuld overblijft.
De testhulp onderscheidt een [gemelde nul in de bronproef](../.ai/bugfix/.archive/nulsaldo-in-bronproef/report.md) van een ontbrekende opgave.

[07i · Gemiddelde winst per aandeel](../.ai/features/.archive/07i-gemiddelde-winst-per-aandeel/spec.md) staat live op **Prijs**.
De winst van elk jaar wordt gedeeld door het aantal aandelen van het laatste boekjaar.
Het [bouwverslag](../.ai/features/.archive/07i-gemiddelde-winst-per-aandeel/implementation/report.md) beschrijft de bronkeuze.
Bij gelijk gemelde winsten houdt de vergelijking rekening met de [afrondingsmarge van het eigen of eerstvolgende verslag](../.ai/bugfix/.archive/afronding-winst-uit-eigen-verslag/report.md).

[Twee aandelen naast elkaar](../.ai/features/.archive/twee-aandelen-naast-elkaar/spec.md) staat live via **Vergelijk met…**.
Shell toont een geschatte 105% kas tegenover winst. Bij TotalEnergies blijft de conclusie bij 112% open.
Het [bouwverslag](../.ai/features/.archive/twee-aandelen-naast-elkaar/implementation/report.md) beschrijft de proef.
Beide rendementen vermelden het [voorbehoud bij deelnemingen](../.ai/bugfix/.archive/deelnemingen-bij-afgeleid-rendement/report.md).
Dat voorbehoud noemt alleen [jaren uit de gekozen periode](../.ai/bugfix/.archive/voorbehoud-binnen-gekozen-jaren/report.md).

[13 · Vereiste groei](../.ai/features/.archive/13-vereiste-groei/spec.md) staat live op **Prijs**.
De kaart toetst de groei aan de tienjaarsrente in de kasvaluta voor EUR en USD.
Bij Ahold Delhaize kunnen extra ontvangsten de conclusie omkeren. Het
[bouwverslag](../.ai/features/.archive/13-vereiste-groei/report.md) laat beide berekeningen zien.

[08 · Klant en concurrentie](../.ai/features/.archive/08-klant-en-concurrentie/spec.md) staat live op **Verdienkracht**.
Verslagtekst met vindplaats, ook uit XBRL-tekstblokken, dient in 08 alleen als bronmateriaal voor Duiding.
Het [bouwverslag](../.ai/features/.archive/08-klant-en-concurrentie/report.md) beschrijft de grenzen van de selectie.

[12 · Kwaliteitsoordeel](../.ai/features/.archive/12-kwaliteitsoordeel/spec.md) staat live op **Verdienkracht**.
De specialist weegt de bestaande kaarten, waaronder 08, en benoemt apart hoe stevig het bewijs is.
De [inhoudsproeven van 08 en 12](onderzoek/klant-en-kwaliteit-acceptatie.md) vullen de
[browserproef](../.ai/features/.archive/12-kwaliteitsoordeel/report.md) aan.

[14 · Economische waarde en prijsoordeel](../.ai/features/.archive/14-economische-waarde/spec.md)
staat live onder **Prijs → Is de koers verdedigbaar?** De [bouwproef](../.ai/features/.archive/14-economische-waarde/report.md)
vergelijkt vier scenario’s met de vereiste marge. Ook na een onvolledig jaar toont de kaart
[hoeveel kas er minstens ontbreekt](../.ai/bugfix/.archive/tekort-na-onvolledig-jaar/report.md) als de bekende bedragen dat bewijzen.

[15 · Persoonlijke prijsgrenzen](../.ai/features/.archive/15-persoonlijke-prijsgrenzen/spec.md)
staat live onder **Prijs → Welk rendement geeft deze koers mij?** De fictieve gewichten
uit de [Ahold-proef](../.ai/features/.archive/15-persoonlijke-prijsgrenzen/report.md) geven bij €36,52 over vijf jaar
3,76% per jaar, een koopgrens van €28,08 en een houdgrens van €34,60. Zonder volledige
financierings- en krediettoets blijft dit voorwaardelijk en ontbreekt de modelzone.

[16 · Positiegrootte](../.ai/features/.archive/16-positiegrootte/spec.md) staat live onder
**Prijs → Hoe groot mag mijn belang zijn als het tegenzit?** In de fictieve
[Ahold-proef](../.ai/features/.archive/16-positiegrootte/report.md) begrenst een verliesbudget van 4%
bij 59,62% stressverlies het belang op circa 6,71%, ook bij nul gewicht voor dat pad.
Bij [bewaarde berekeningen](../.ai/bugfix/.archive/bewaarde-berekening-op-telefoon/report.md) op **Prijs** en **Beslissing** zijn ook op een telefoon de volledige namen vóór het kiezen leesbaar.

[17 · Beslissing](../.ai/features/.archive/17-beslissing/spec.md) met Koopreden staat live naast **Verdienkracht** en **Prijs**.
Per notering leg ik mijn besluit en reden vast met één of twee grenzen. **Mijn aandelen**
toont welke besluiten aandacht vragen. De [bouwproef](../.ai/features/.archive/17-beslissing/implementation/report.md)
laat bij UnitedHealth twee jaren buiten de gekozen grens zien en bij Walmart herstel.

[07j · Volgde de koers de winst?](../.ai/features/.archive/07j-volgde-de-koers-de-winst/spec.md) staat live op **Prijs**, in plaats van “Hoe verliep de koers?”.
Koers, jaarwinst per aandeel en koers / winst staan onder elkaar op één tijdas. Bij TotalEnergies over 1 jaar: koers +41,9%, winst van 6,69 naar 5,78 USD,
koers / winst van 9,8 naar 14,6, boven de strook van 6,4 tot 11,3 over vijf jaareinden. Het [bouwverslag](../.ai/features/.archive/07j-volgde-de-koers-de-winst/report.md)
beschrijft de proef bij elf ondernemingen en de grenzen. Langere perioden blijven open tot de jaarcijfers van een aandeel opnieuw zijn opgehaald.
Een [kleine herziening van de winst per aandeel](../.ai/bugfix/.archive/kleine-herziening-maakt-aandelenbasis-onzeker/report.md) maakt de aandelenbasis niet meer onzeker.
Bij Bank of America toont de kaart over 1 jaar nu winst van 3,21 naar 3,81 USD en koers / winst van 17,5 naar 12,5. Shell bleef gelijk.
Ook de [oude winst bij twee haperende SEC-bronnen](../.ai/bugfix/.archive/oude-winst-bij-haperende-sec-bron/report.md) is hersteld: een jaarverslag dat een eerdere levering aantoonde, blijft bekend. Bij Genuine Parts gold 2019 een half jaar te vroeg als bekend; dat is mee hersteld.

[07k · Koers over een ISIN-wissel](../.ai/features/.archive/07k-koers-over-een-isin-wissel/spec.md) staat live op **Prijs**.
Bij Shell Amsterdam loopt de koerslijn over de ISIN-wissel van 31 januari 2022 terug tot 20 juli 2005.
De [liveproef van 27 december 2026](../.ai/bugfix/.archive/shell-lange-lijn-wacht-op-firds/report.md) bevestigt over tien jaar een stijging van 75,9% vanaf 26,04 EUR tot de slotkoers van 24 december 2026, zonder dividend.
De lijn loopt door als de winst per aandeel over hetzelfde jaar
in de verslagen vóór en na de wissel gelijk is en elk oud aandeel één nieuw aandeel werd. Bij een andere of onbekende verhouding,
zoals bij ASML in 2012, blijft zij afgekapt.
Sinds 1 januari 2027 legt Prijs ook bij [ontbrekend bewijs voor een ISIN-wissel](../.ai/bugfix/.archive/prijs-zonder-vergelijkbare-verslagen/report.md)
uit waarom oudere koersen niet meetellen (AIMM #360, `9da737ca`). Bij Sampo begint de lijn op 2 oktober 2023.

[07l · Winst vóór ESEF](../.ai/features/.archive/07l-winst-voor-esef/spec.md) staat live. De [liveproef](../.ai/features/.archive/07l-winst-voor-esef/liveproef.md) bevestigt voor Shell over vijf jaar de overgang van −2,78 naar 3,00 USD. Bij verlies is koers/winst niet zinvol.

[Mijn aandelen per sector](../.ai/features/.archive/mijn-aandelen-per-sector/spec.md) staat live. Op 27 december 2026 staan 12 van de 13 aandelen in zes GICS-sectoren, met industrie en ophaaldatum via EODHD.
Voor Alibaba ontbreekt een bevestigde identiteit. De [herstelproeven](../.ai/features/.archive/mijn-aandelen-per-sector/report.md) tonen dat de indeling ook bij lege registers beschikbaar blijft als EODHD het ISIN bevestigt. Alle 140 financiële vergelijkingspunten bleven gelijk.

[Mijn aandelen compact](../.ai/features/.archive/mijn-aandelen-compact/spec.md) is vervangen door [Mijn aandelen als overzicht](../.ai/features/.archive/mijn-aandelen-overzicht/spec.md). Die tabel toonde bij 1351 × 832 negen aandelen volledig, met koers, rendementsmaat en eigen beslissing. Details en beheer stonden achter ⋮. De [proeven](../.ai/features/.archive/mijn-aandelen-compact/report.md) bevestigen dat waarschuwingen bij ontbrekende cijfers zichtbaar blijven.

### Mijn aandelen en andere uitbreidingen

Na [07l](../.ai/features/.archive/07l-winst-voor-esef/report.md) en de [testhulp voor SEC-uitval](../.ai/bugfix/.archive/volledige-sec-storing-in-proef/report.md) waren alle bugfixrapporten van toen hersteld.
De [haperende SEC-bron](../.ai/bugfix/.archive/oude-winst-bij-haperende-sec-bron/report.md) is hersteld.
De [effectsoort in de FIRDS-bronlink](../.ai/bugfix/.archive/firds-bronlink-zonder-effectsoort/report.md) is hersteld.
De [onleesbare paginatitel](../.ai/bugfix/.archive/onleesbare-paginatitel/report.md) in de dialoog is hersteld sinds AIMM #284: een geopende pagina houdt haar eigen titel of toont haar bestandsnaam.

[D6 · Model en denktijd kiezen](../.ai/features/.archive/d6-model-en-denktijd/spec.md) staat live sinds AIMM #290. Codex bevestigt model en denktijd niet; daarom staan zij bij een nieuw antwoord als aangevraagd. Het [bouwverslag](../.ai/features/.archive/d6-model-en-denktijd/report.md) beschrijft de proeven en de grenzen. [D7 · Claude als tweede dienst](../.ai/features/.archive/d7-claude-als-dienst/spec.md) staat live sinds AIMM #296. Erwin sloot D7 op 29 december 2026 als geslaagd af, na [echte beurten](../.ai/features/.archive/d7-claude-als-dienst/echte-beurten.md) met Claude. Erwin keurde de architectuurzinnen voor D7 goed op 29 december 2026. Het [bouwverslag](../.ai/features/.archive/d7-claude-als-dienst/report.md) beschrijft de proeven en de grenzen.

[D5 · De specialist raadpleegt zelf bronnen](../.ai/features/.archive/d5-specialist-raadpleegt-bronnen/spec.md) staat live sinds AIMM #258. Het [bouwverslag](../.ai/features/.archive/d5-specialist-raadpleegt-bronnen/report.md) beschrijft de proeven en de grenzen. Sinds AIMM #302 staat ook bij Codex [welke opgevraagde pagina's niet gelezen konden worden](../.ai/bugfix/.archive/codex-verzwijgt-ongelezen-paginas/report.md).

[Verdienkracht — cijfers eerst](../.ai/features/.archive/verdienkracht-cijfers-eerst/spec.md) staat live. De [schermproef](../.ai/features/.archive/verdienkracht-cijfers-eerst/report.md) en de liveverversing van Shell zijn geslaagd.

[Waardoor verschilt de groepswinst van het bedrijfsresultaat?](../.ai/features/.archive/van-bedrijfsresultaat-naar-groepswinst/spec.md) staat live sinds AIMM #257. De [bouwproef](../.ai/features/.archive/van-bedrijfsresultaat-naar-groepswinst/report.md) en de liveproef bij Shell en ASML zijn geslaagd.

[De winst als stroom](../.ai/features/.archive/winststroom/spec.md) staat live sinds AIMM #277: dezelfde kaart als één stroom per jaar, met deelnemingen en rentelasten als eigen post. Het [bouwverslag](../.ai/features/.archive/winststroom/report.md) beschrijft de proef bij negentien ondernemingen. Twee weergavepunten zijn [hersteld](../.ai/bugfix/.archive/winststroom-afronding-en-nulpost/report.md) met AIMM #282: sluiten de afgeronde bedragen niet aan, dan staat het verschil erbij (20 van de 153 bevestigde jaren), en een gemeld bedrag van nul blijft zichtbaar. Sinds AIMM #286 bepaalt één gedeelde functie voor negen kaarten of getoonde getallen optellen tot hun getoonde som; een kaart meldt hooguit één keer het grootste verschil, ook in het cijferpakket, en noemt een verschil in de bron als zodanig. De herstellingen per kaart zijn vervangen. Het [rapport](../.ai/bugfix/.archive/afronding-bij-optelsommen/report.md) bevat de telling per kaart. Buiten bereik: de waardering met twee tot zes decimalen en de tegels bovenaan.

[Sneller verversen](../.ai/features/.archive/sneller-verversen/spec.md) is gebouwd en samengevoegd.

[Mijn aandelen als overzicht](../.ai/features/.archive/mijn-aandelen-overzicht/spec.md) staat live sinds AIMM #262, volgens het [schermontwerp](ontwerp/mijn-aandelen-overzicht/overzicht.html). Op 1280 × 800 staan alle dertien aandelen per sector in beeld en opent één klik een aandeel. Het [bouwverslag](../.ai/features/.archive/mijn-aandelen-overzicht/report.md) beschrijft de proeven en de grenzen.

[Mijn aandelen: gemiddeld rendement en beheer per aandeel](../.ai/features/.archive/mijn-aandelen-gemiddeld-rendement/spec.md) staat live sinds AIMM #264. De lijst toont per aandeel het gemiddelde rendement over de laatste vijf boekjaren, met dezelfde regel als de tegel op Verdienkracht: Micron 21,5% over 2022–2026 in plaats van 82,9% over 2026. Bij elk aandeel staat ⋮ met details, notering wijzigen en verwijderen; de knop Beheren is vervallen. Het [bouwverslag](../.ai/features/.archive/mijn-aandelen-gemiddeld-rendement/report.md) beschrijft de proeven en de grenzen.

[Mijn aandelen: zoeken en lijst](../.ai/features/.archive/mijn-aandelen-lijst/spec.md) staat live sinds AIMM #266. In beide weergaven staat een zoekveld: typen filtert op naam en ticker en Enter opent de bovenste treffer. Naast **Per sector** is er **Lijst**: één regel per aandeel, te sorteren op naam, industrie, gemiddeld rendement en beslissing, met één keuzelijst voor sector en industrie. Gesorteerd op rendement staat elke maat in een eigen groep. Het [bouwverslag](../.ai/features/.archive/mijn-aandelen-lijst/report.md) beschrijft de proeven en de grenzen. Zonder eigen keuze opent het scherm [in de lijst](../.ai/bugfix/.archive/lijst-als-standaardweergave/report.md) (AIMM #269). De hint “Enter” staat [in het zoekveld](../.ai/bugfix/.archive/etiket-enter-naar-zoekveld/report.md) en de treffer heeft een streep links (AIMM #268), nadat een etiket in de rij de lijst [liet verspringen](../.ai/bugfix/.archive/rij-verspringt-bij-etiket-enter/report.md) (AIMM #267).

[Mijn aandelen: koersen bijwerken vanuit het overzicht](../.ai/features/.archive/mijn-aandelen-koersen-bijwerken/spec.md) staat live sinds AIMM #271. Bij het openen werkt het overzicht elke koers bij die volgens de ophaalregel van Prijs aan de beurt is, en een regel onder de aandelen zegt van welke dagen de slotkoersen zijn en wanneer zij zijn opgehaald. Een splitsings- of dividendreeks van vóór het koersbestand bevestigt de aandelenbasis niet meer; koers / winst blijft dan open. Het [bouwverslag](../.ai/features/.archive/mijn-aandelen-koersen-bijwerken/implementation/report.md) beschrijft de proeven en de grenzen.

[Mijn aandelen: koers / winst in de lijst](../.ai/features/.archive/mijn-aandelen-koers-winst/spec.md) staat live sinds AIMM #273. In de lijst staat koers / winst op de laatste jaarwinst naast het gemiddeld rendement, met het boekjaar en sorteerbaar; de kolom Koers is vervallen. Een rendement met voorbehoud is gekleurd met een sterretje. Het venster achter ⋮ noemt de koers, de rekendag en de koers / winst op de gemiddelde winst. Het [bouwverslag](../.ai/features/.archive/mijn-aandelen-koers-winst/implementation/report.md) beschrijft de proeven en de grenzen. Dat de industrie [brak naast een schuifbalk](../.ai/bugfix/.archive/industrie-breekt-naast-schuifbalk/report.md) is hersteld in AIMM #276: op 1280 × 800 staat elke industrie op één regel en eindigt de lijst van twaalf op 730 px.

[Mijn aandelen: koers / winst in het vlak](../.ai/features/.archive/mijn-aandelen-koers-winst-in-het-vlak/spec.md) staat live sinds AIMM #279. Op de telefoon en in Per sector staat op de tweede regel van elk vlak koers / winst in plaats van de kale koers, zoals “GOOGL · 27,1 × winst 2025”, zonder dat het vlak hoger wordt, en de telefoon kan erop sorteren. Het [bouwverslag](../.ai/features/.archive/mijn-aandelen-koers-winst-in-het-vlak/implementation/report.md) beschrijft de proeven en de grenzen. Dat een vlak [versprong zodra de gegevens binnenkwamen](../.ai/bugfix/.archive/vlak-verspringt-bij-laden/report.md) is hersteld in AIMM #281: tijdens het laden is een vlak al even hoog als daarna, tenzij de gelezen gegevens een extra regel vragen. Dat het overzicht [seconden lang “Laden…” toonde](../.ai/bugfix/.archive/standen-lezen-traag/report.md) is hersteld in AIMM #283: de lijst leest van elke reeks, uitkomst en elk koersbestand alleen een korte kern, zodat de standen van twaalf aandelen live in 0,11 tot 0,17 seconde komen in plaats van 2,8 tot 8 seconden.

[Mijn aandelen: de winst per jaar naast koers / winst](../.ai/features/.archive/mijn-aandelen-winst-per-jaar/spec.md) staat live sinds AIMM #292. Naast koers / winst staan in de lijst vijf staafjes met de winst per jaar, het jaar van het getal donker, zodat zichtbaar is of dat jaar afwijkt: Genuine Parts staat op 252,5 keer de winst door één slecht jaar, Micron op 10,0 door één topjaar. Achter ⋮ staan dezelfde staven met het bedrag per jaar en de zin over het verschil met het gemiddelde; Analyse bepaalt die conclusie nu voor Prijs en Mijn aandelen samen, ook als alleen een grens vaststaat. Het [bouwverslag](../.ai/features/.archive/mijn-aandelen-winst-per-jaar/implementation/report.md) beschrijft de proeven en de grenzen; de [voorbeelden](ontwerp/mijn-aandelen-winst-per-jaar/lijst.html) tonen de lijst en het venster.

[Mijn aandelen: pijltjestoetsen](../.ai/features/.archive/mijn-aandelen-pijltjestoetsen/spec.md) staat live sinds AIMM #307. ↓ en ↑ verplaatsen de markering die de bovenste treffer al had en Enter opent het gemarkeerde aandeel, ook zonder zoekterm: “/”, een paar keer ↓ en Enter is de kortste weg naar elk aandeel, in de Lijst en in Per sector. De markering blijft bij het gekozen aandeel als de lijst zich herschikt, en na terugkeer staat het gemarkeerde aandeel in beeld. Het [bouwverslag](../.ai/features/.archive/mijn-aandelen-pijltjestoetsen/implementation/report.md) beschrijft de proeven en de grenzen; de [voorbeelden](ontwerp/mijn-aandelen-pijltjestoetsen/gezocht.html) tonen de lijst, Per sector en de toetsen.

[Mijn aandelen: de reden bij het rendement](../.ai/features/.archive/mijn-aandelen-reden-bij-rendement/spec.md) staat live sinds AIMM #301. Onder het gemiddelde rendement staat in woorden wat ik moet weten voor ik vergelijk, in plaats van een oranje getal met een sterretje: bij Shell “Met deelnemingen 12,4%” naast 11,3%, bij TotalEnergies 16,1% naast 15,3%, bij Walt Disney 6,1% naast 5,7%, bij Nike en Genuine Parts “Afgeleid volgens AIMM” en bij Bank of America in oranje “Rendement op eigen vermogen”. Achter ⋮ staat per boekjaar het rendement zonder en met deelnemingen. De maat van Verdienkracht is ongewijzigd; Analyse rekent het tweede rendement uit en beslist welke regel geldt. Onder de lijst staan de definities ingeklapt. Het [bouwverslag](../.ai/features/.archive/mijn-aandelen-reden-bij-rendement/report.md) beschrijft de proeven en de grenzen; de [voorbeelden](ontwerp/mijn-aandelen-reden-bij-rendement/lijst.html) tonen de lijst, de voet, de telefoon en het venster. Verdienkracht en de vergelijking tonen het tweede rendement nog niet.

[Mijn aandelen: licht rendement met uitleg bij aanwijzen](../.ai/features/.archive/mijn-aandelen-licht-rendement/spec.md) staat live sinds AIMM #304. De regel onder het rendement is vervallen en elke rij is weer 44 px, alleen die van Sligro niet. Een rendement met een opmerking staat licht en niet vet; wie het aanwijst, leest de regel van Analyse als kop met de reden eronder, zoals “Met deelnemingen 12,4%” bij Shell. Op de telefoon en met het toetsenbord staat dezelfde uitleg achter ⋮, ook bij Bank of America en Nike. Het [bouwverslag](../.ai/features/.archive/mijn-aandelen-licht-rendement/report.md) beschrijft de proeven en de grenzen; de [voorbeelden](ontwerp/mijn-aandelen-licht-rendement/lijst.html) tonen de lijst, het kaartje en de telefoon.

[D4.4](../.ai/features/.archive/d4-4-antwoord-meenemen/spec.md), [D4.5](../.ai/features/.archive/d4-5-gesprek-overzien/spec.md) en [D4.6](../.ai/features/.archive/d4-6-twijfel-naast-het-getal/spec.md) staan live. Sinds [#238](../.ai/bugfix/.archive/citaatcontrole-buiten-de-selectie/report.md) controleert AIMM alleen geciteerde antwoorden. [#242](../.ai/bugfix/.archive/citaat-mist-sluitstreep/report.md) houdt de aangehechte strepen van een absolute waarde bij elkaar.
