# De cijfers, het verhaal en de dialoog

Verslag van een brainstorm met Erwin en twee proeven op 22 december 2026: Shell en Ahold Delhaize.
Dit is onderzoek, geen spec. Er is niets gebouwd.

## Het idee

AIMM krijgt per aandeel twee modi.

| | Modus 1 · de cijfers | Modus 2 · het verhaal |
|---|---|---|
| Wat | Wat gebeurde, per vraag van de belegger | Wat het betekent, over de vragen heen |
| Hoe | Vaste regels: dezelfde invoer geeft dezelfde uitkomst | Interpretatie door AI, vanuit meerdere gezichtspunten |
| Bron | XBRL-bedragen en gepubliceerde verwachtingen | De cijfers van modus 1, met context |
| Status | Feit, afgeleid of geschat | Altijd een lezing, nooit een feit |

Modus 1 is wat Verdienkracht en Prijs nu zijn. Modus 2 is nieuw: specialisten kijken elk
vanuit hun vak naar het bedrijf, en een generalist smeedt hun stukken tot één verhaal.
Te veel verhalen is niet het doel. De synthese is het product; de specialisten zijn de
onderbouwing erachter.

## Beslissingen

Erwin nam deze beslissingen op 22 december 2026, na de twee proeven en een kritische
doorloop van het ontwerp. Waar een latere sectie hiermee botst, gaat deze lijst voor.

1. **Drie lagen met oplopende vrijheid.**
   - Modus 1: feiten, plus verwachtingen van anderen als die herleidbaar zijn tot een
     betrouwbare bron. Feiten en verwachtingen zijn duidelijk onderscheiden.
   - Modus 2: "interpretatie van de feiten en ruime context als projecties", in Erwins woorden.
   - Dialoog: verdieping binnen 1 en 2, gericht op betere of nieuwe inzichten over het bedrijf.
2. **Het web mag** in modus 2 en de dialoog, met een geopende en gelezen bron met naam,
   datum en link. Het komt nooit in modus 1.
3. **Een zesde module, duiding,** zodra dit voor de belegger wordt gebouwd. Zij leest
   alleen de opgeslagen analyse-uitkomst via Opslag, schrijft alleen haar eigen uitkomst
   en bewaart de gelezen bronnen. Analyse en normalisatie kennen haar niet. Dit vraagt
   een wijziging van de architectuur in `CLAUDE.md`; die is nog niet gedaan.
4. **Eerst het werktuig, dan modus 1 verbeteren.** Het panel is het eerste wat we bouwen,
   als werktuig voor ons en niet als scherm voor de belegger. Daarna stap 07, 10 en 11.
5. **Volledig vrije keuze van specialisten.** Later mogelijk slimme voorkeuzes op basis
   van de analyse-uitkomst.
6. **Geen poort in versie 1.** Er is geen regel die een uitkomst tegenhoudt.
7. **Eerst de stukken en de dialoog, de synthese later.** De stukken van de specialisten
   waren in de proeven betrouwbaar; de synthese was de zwakste schakel.
8. **AIMM draait zonder PromptManager.** De bewezen vorm gaat wel mee: rollen en
   sjablonen, als bestanden in AIMM.
9. **De eerste versie is licht:** rollen en sjablonen om een dialoog te starten.

### Versie 1

| Onderdeel | Inhoud |
|---|---|
| Rollen | Eén bestand per specialist, in de opbouw van PromptManager: focus, hoe je denkt, principes, zonder bijdrage |
| Sjablonen | Een opdracht met velden voor het bedrijf, het cijferpakket en de vraag |
| Cijferpakket | Deterministisch uit de opgeslagen analyse, met de status per cijfer |

Samen geven ze een kant-en-klare opdracht waarmee een dialoog met één specialist begint.
Het gesprek loopt in een AI-sessie, niet in AIMM. Er komt geen model, geen sleutel en
geen nieuwe module in het product. De oogst voor modus 1 komt uit die gesprekken.

In elk sjabloon staan drie regels: geen getal over het bedrijf buiten het pakket, een
feit over de wereld met een gelezen bron, en geen advies over kopen of verkopen.

Aannames en risico's:

- Waar het gesprek loopt, ligt niet vast. Een sessie volstaat voor versie 1.
- De vijf rollen van de proeven zijn het begin: fundamenteel, geopolitiek, sector, forensisch en tegenstem.
- Een vrij gesprek oogst minder vanzelf dan een vast stuk. Een vaste openingsvraag in het sjabloon vangt dat op.
- Bij vrije keuze kan de belegger de tegenstem en de forensisch accountant weglaten.
- Een specialist die voorspelt, is een model met een rol. Het scherm moet dat blijven tonen.

## De keten

De keten hieronder is beproefd en geldt voor de synthese, die volgens beslissing 7 later komt.

1. **Cijfers** uit modus 1, als vast pakket met hun status.
2. **Specialisten** die de belegger kiest. Ze schrijven los van elkaar, in hetzelfde korte format.
3. **Generalist** die er één volledig en samenhangend verhaal van maakt. Hij benoemt
   consensus en strijd en middelt niet.
4. **Eén nalezer** op een ander model. Hij toetst feiten en redenering in één keer.
   De generalist verbetert één keer.

Drie regels:

- Geen getal over het bedrijf dat niet in het pakket staat.
- Een feit over de wereld heeft een gelezen bron met datum. Zonder bron vervalt het.
- Een botsing die niet te beslechten is, blijft onbeslist.

Eén stukje code zoekt elk getal uit het verhaal op in het pakket.

De specialisten uit de brainstorm: fundamentele belegger, geopolitiek analist, technisch
specialist, sectorkenner, forensisch accountant, kredietanalist, waarderingsspecialist en
een tegenstem die het sterkste tegenargument zoekt.

## Het scherm

Op het canvas getekend, niet in de werkmap bewaard:

- Het verhaal staat voorop. De specialisten staan eronder, ingeklapt.
- Een dragende vraag en een kern van drie zinnen openen het verhaal.
- De kantlijn toont per alinea de status: consensus, strijd of volgen, met de hardheid van het bewijs.
- Onder elke alinea staat wie haar draagt, met `↔` tussen partijen die botsen.
- Naast elke alinea staat een minigrafiek uit modus 1, met de jaren uitgelicht waar de alinea over gaat.
- Het verhaal staat in een schreefletter, de cijfers niet. Zo is de modus zonder label herkenbaar.
- Wat niet is bekeken, staat erbij.

### Top-down

Het verhaal is volledig, maar de belegger leest van overzicht naar de verdieping die hij
zelf kiest. Erwin stelde dit op 22 december 2026, na de tweede proef.

| Laag | Wat | Leestijd |
|---|---|---|
| 1 | De dragende vraag en de kern in drie zinnen | 15 seconden |
| 2 | Per alinea één regel: status, kop en één zin | 30 seconden |
| 3 | De alinea, met haar beeld en wie haar draagt | per alinea |
| 4 | Wat elke specialist letterlijk zei | op aanvraag |
| 5 | Het cijfer in modus 1, met zijn herkomst | op aanvraag |

- Wie na laag 2 stopt, kent het verhaal. Wie alles opent, mist niets.
- De kantlijn met consensus of strijd staat al in laag 2. De belegger ziet waar het verhaal onzeker is en kan daar eerst openen.
- De toeschrijving zakt naar laag 4. De alinea leest daardoor als verhaal; namen staan alleen in de tekst waar specialisten botsen.
- Het is hetzelfde patroon als modus 1: tegel, kaart, bedragen, herkomst. De onderste laag van modus 2 is de bovenkant van modus 1.
- De generalist levert één ding extra: per alinea de zin voor laag 2.

Nog niet beslist: of bij het openen alles dicht staat, of één alinea open, bijvoorbeeld de eerste strijd.

## De dialoog

Naast de twee modi komt een derde onderdeel: een losse dialoog met één specialist. Erwin
omschreef het op 22 december 2026 als een "aanvulling op modus 1 en 2, gericht op het
bedrijf en de expertise van de AI rol". Zijn voorbeeld: de belegger kiest bij Shell de
geopolitiek duider en vraagt of de spanningen in het Midden-Oosten en Oekraïne een
stijging of juist een daling van de olieprijs waarschijnlijk maken.

| | Modus 1 · de cijfers | Modus 2 · het verhaal | De dialoog |
|---|---|---|---|
| Vraag | Wat gebeurde er? | Wat betekent het? | Wat wil ík weten? |
| Wie | Regels | Panel en generalist | Eén specialist |
| Aard | Feit, afgeleid of geschat | Lezing | Mening van een vakman |
| Voorspellen | Nee | Projecties als context | Ja, als zijn verwachting |
| Bewaard | Ja | Ja, per jaarverslag | Nee |

**Voorspellen mag hier.** AIMM voorspelt zelf niet, in modus 1 noch in het vaste verhaal.
In de dialoog mag de specialist wel een verwachting uitspreken. Het is zijn mening in
gesprek, geen uitkomst van AIMM. Zij komt niet in een grafiek en niet in het vaste verhaal.

**Gericht** betekent twee grenzen:

- **Op het bedrijf.** Een vraag over de olieprijs hoort erbij omdat het antwoord uitkomt
  bij Shell: wat doet zo'n beweging met omzet, marge en kas.
- **Op de expertise van de rol.** De geopolitiek duider praat over de wereld en wat die
  voor het bedrijf betekent. Bij een vraag over leases verwijst hij naar de forensisch accountant.

**De opdracht aan de rol.**

- Hij kent het cijferpakket, zijn eigen stuk en de synthese.
- Hij blijft bij het bedrijf en bij zijn vak, en verwijst anders door.
- Een verwachting heeft een redenering, een mate van zekerheid en wat hem ongelijk geeft.
- Een feit over de wereld heeft een gelezen bron met datum.
- Hij geeft geen advies over kopen of verkopen.

Het gesprek vertrekt vanaf een plek op het scherm: een cijfer in modus 1 of een alinea in
modus 2. De specialist weet dan waar de vraag bij hoort. In de lagen van het verhaal is
dit laag 4: van "wat zei de specialist" naar "wat wil je hem vragen".

Twee risico's: een sturende vraag krijgt snel gelijk, en "moet ik nu kopen?" ligt één
vraag verderop. De dialoog is niet beproefd.

## Eerste proef: Shell

**Opzet.** Vijf specialisten (fundamenteel, geopolitiek, sector, forensisch, tegenstem)
kregen hetzelfde [cijferpakket](verhaalmodus-proef-shell/pakket-shell.md). Alleen de
geopolitiek analist mocht het web gebruiken, voor context over de wereld. De tegenstem en
de nalezer draaiden op een ander model dan de rest.

| Stap | Uitkomst | Bestand |
|---|---|---|
| Specialisten | Vijf stukken van hooguit 240 woorden | [fundamenteel](verhaalmodus-proef-shell/fundamenteel.md) · [geopolitiek](verhaalmodus-proef-shell/geopolitiek.md) · [sector](verhaalmodus-proef-shell/sector.md) · [forensisch](verhaalmodus-proef-shell/forensisch.md) · [tegenstem](verhaalmodus-proef-shell/tegenstem.md) |
| Synthese | Vraag, kern en vijf alinea's | [synthese](verhaalmodus-proef-shell/synthese.md) |
| Nalezing | 7 fouten, waarvan 1 zwaar, plus 2 opmerkingen | [nalezing](verhaalmodus-proef-shell/nalezing.md) |
| Herschrijven | Alle 9 punten verwerkt | [synthese 2](verhaalmodus-proef-shell/synthese-2.md) |
| Getallentoets | Elk getal staat in het pakket, behalve één wereldfeit met bron | — |
| Tweede nalezing | "Bijna": 5 nieuwe punten, geen zware, geen onjuist feit | [nalezing 2](verhaalmodus-proef-shell/nalezing-2.md) |

**De dragende vraag** die de generalist koos: "Draagt Shells verdienkracht de koers, of
alleen de schok van 2026?"

**Wat het verhaal vond dat de cijferpagina niet geeft.**

- De koers / winst van 15,9 ligt boven de band van 5,0 tot 12,4 over vijf jaar. De prijs
  rekent al op de hoge omzet die analisten voor 2026 verwachten.
- De toegezegde aandeleninkoop van 12 miljard USD per jaar neemt bijna driekwart van de
  kas na leases en rente van ≈ 16.507 in 2025, vóór dividend.
- De dekking van ≈ 105,0% over vijf jaar is zachter dan zij lijkt: de geschatte leases en
  de niet in te delen ontvangsten zijn elk groter dan het verschil waarop zij rust.
- Twee specialisten kwamen los van elkaar op dezelfde drempel: de kas van 2026 boven of
  onder ≈ 27.759.

**Wat de geopolitiek analist toevoegde.** De hoge verwachting voor 2026 volgt uit een
aanvoerschok: de Straat van Hormuz ging begin maart 2026 feitelijk dicht en Brent steeg
van 60,72 naar boven 109 dollar. Erwin bevestigde dat dit klopt. De analist las alleen
zoeksamenvattingen, niet de artikelen. Zijn bronnen:
[IEA, Gas Market Report Q2 2026](https://www.iea.org/reports/gas-market-report-q2-2026/executive-summary),
[Engine, Recap 2026](https://engine.online/news/recap-2026-the-year-in-crude-oil-858b) en
[Gulf News, december 2026](https://gulfnews.com/business/energy/oil-prices-mixed-as-brent-and-wti-slip-as-murban-crude-jumps-42-outlook-for-2027-1.500788318).

**Kosten.** Negen modelaanroepen, ongeveer 700.000 tokens en zo'n zes minuten rekentijd.

## Tweede proef: Ahold Delhaize

Shell had in 2026 een groot verhaal. Ahold Delhaize is de tegenproef: een bedrijf met een
dip in 2023–2024 en herstel in 2025, zonder schok van buiten.

**Opzet.** Dezelfde vijf specialisten en dezelfde keten, op een eigen
[cijferpakket](verhaalmodus-proef-ahold/pakket.md). Drie dingen waren aangescherpt na Shell:

- de geopolitiek analist moest een bron openen en lezen voordat hij haar aanhaalde;
- een alinea kreeg 90 woorden in plaats van 65;
- "consensus" gold alleen als elke genoemde specialist het zelf zei.

| Stap | Uitkomst | Bestand |
|---|---|---|
| Specialisten | Vijf stukken | [fundamenteel](verhaalmodus-proef-ahold/fundamenteel.md) · [geopolitiek](verhaalmodus-proef-ahold/geopolitiek.md) · [sector](verhaalmodus-proef-ahold/sector.md) · [forensisch](verhaalmodus-proef-ahold/forensisch.md) · [tegenstem](verhaalmodus-proef-ahold/tegenstem.md) |
| Synthese | Vraag, kern en vijf alinea's | [synthese](verhaalmodus-proef-ahold/synthese.md) |
| Nalezing | "Bijna": 4 fouten, waarvan 1 zwaar, plus 2 opmerkingen | [nalezing](verhaalmodus-proef-ahold/nalezing.md) |
| Herschrijven | Alle punten verwerkt, één deels | [synthese 2](verhaalmodus-proef-ahold/synthese-2.md) |
| Getallentoets | Elk getal staat in het pakket, behalve één wereldfeit met bron | — |

Er is geen tweede nalezing gedraaid. De stopregel was "geen zware bevinding", en de ene
zware fout was verholpen.

**De dragende vraag:** "Draagt besparen de marge van Ahold Delhaize ook na 2025?"

**Wat het verhaal vond dat de cijferpagina niet geeft.**

- Het margeherstel van 2025, van 3,1% naar 3,8%, komt uit lagere overige kosten (23,5
  naar 22,7 per 100 omzet). De kostprijs liep juist op, van 72,6 in 2021 naar 73,5. Drie
  specialisten vonden dit los van elkaar. Beide regels staan al op de cijferpagina;
  niemand had ze zo gelezen.
- De omzet groeide in vijf jaar 22,2%, de groepswinst bleef vrijwel gelijk: 2.246 tegenover 2.264.
- De marge "rond 4%" uit de vooruitblik van het bedrijf is een eigen, aangepaste marge.
  Zij is niet te vergelijken met de gerapporteerde 3,8%.
- "Minder kas dan winst" hangt van het tijdvak af: 92,9% over vijf jaar, maar sinds 2023
  elk jaar meer kas dan winst.

**De zware fout.** De generalist maakte van de omzetmisser van 2025 een strijd, "dollar
of bedrijf?". Die strijd bestond niet: alleen de geopolitiek analist gaf een verklaring.

**De vooruitblik van het bedrijf.** Anders dan Shell geeft Ahold Delhaize in het
jaarverslag 2025 een uitdrukkelijke vooruitblik voor 2026: marge rond 4%, vrije kasstroom
van minstens 2,3 miljard EUR, investeringen rond 2,7 miljard EUR en een besparing van
1,25 miljard EUR. Analisten liggen dicht bij elkaar: voor de omzet van 2026 tussen 92.516 en 94.636.

## Wat de twee proeven naast elkaar laten zien

| | Shell | Ahold Delhaize |
|---|---|---|
| Echte strijd in het verhaal | Twee | Eén |
| Waarde van de geopolitiek analist | Groot: verklaart 2026 | Klein, en dat zei hij zelf |
| Zware fout van de generalist | Een verzonnen verband | Een verzonnen strijd |
| Na één herschrijfronde | Geen zware fout meer | Geen zware fout meer |
| Inhoud | Scherp | Scherp |
| Leest als een verhaal | Ja | Minder: een reeks toeschrijvingen |

## Wat we leerden

- **Het levert inzicht.** De specialisten waren specifiek, noemden cijfers uit het pakket
  en gaven een toetsbare drempel.
- **De generalist is de zwakste schakel.** Alle getallen klopten. De fouten zaten in
  verbanden en stelligheid: een verzonnen verband ("hier raakt de prijsschok de
  belegger", terwijl de kas in 2025 zakte en de schok in 2026 kwam), een strijd die de
  opening al besliste, en specialisten in het verkeerde kamp.
- **De nalezing is verplicht.** Zonder haar had een overtuigend en deels onjuist verhaal
  op het scherm gestaan.
- **Eén herschrijfronde volstaat.** Alle eerdere fouten verdwenen en er kwam geen zware bij.
- **Een verse nalezer vindt altijd iets.** De stopregel moet simpel zijn: geen zware bevinding, dan klaar.
- **De woordgrens kost voorbehouden.** Bij 65 woorden per alinea schrapte de generalist
  bijzinnen. Twee van de vijf nieuwe punten waren zo'n geschrapt voorbehoud.
- **"Consensus" vraagt een scherpere betekenis.** Eens zijn is iets anders dan niet tegenspreken.
- **Het pakket bepaalt de kwaliteit.** Alle vijf misten schuld, segmentcijfers en de winst
  over 2026. Stap 10 en 11 maken modus 2 direct beter.
- **Een actuele bron is een voorwaarde.** Een eerder voorbeeldverhaal zonder panel ging
  ervan uit dat de piek van 2022 het laatste hoofdstuk was.

Uit de tweede proef:

- **Het werkt ook zonder groot verhaal.** Modus 2 gaf bij Ahold Delhaize betekenis aan
  cijfers die al op de pagina stonden.
- **De generalist maakt de fout waar de opdracht om vraagt.** Moest hij verbanden leggen,
  dan verzon hij er één. Moest hij strijd benoemen, dan verzon hij er één.
- **Strengere toeschrijving maakt het juister en droger.** De tekst werd "Fundamenteel: …
  Sector: … Tegenstem: …", en de laatste alinea een lijst van vijf drempels. De dragers
  staan al onder de alinea; de namen kunnen waarschijnlijk uit de zinnen.
- **Er is een derde status: één stem.** Een verklaring die maar één specialist geeft, is
  geen consensus en geen strijd. De generalist bedacht de status zelf.
- **Een specialist mag zeggen dat hij weinig toevoegt.** De geopolitiek analist deed dat.
  Het bevestigt dat de belegger kiest wie meekijkt.
- **Bronnen lezen werkte.** De analist las drie bronnen en meldde welke hij niet kon openen.

## Modus 2 als ontdekker voor modus 1

Veel vondsten van het panel bleken geen interpretatie, maar een vergelijking van cijfers
uit het pakket. Zo'n vondst kan een vaste regel in modus 1 worden: het panel ziet het
verband één keer, daarna toont modus 1 het bij elk bedrijf, zonder model.

| Vondst | Bij | Regel of lezing | Hoort bij |
|---|---|---|---|
| Waar de verandering van de marge vandaan komt | Ahold Delhaize | Regel; de cijfers staan al op de pagina | De margekaart |
| De winst groeit niet mee met de omzet | Ahold Delhaize, Shell | Regel | Nieuwe kaart |
| Onzekere bedragen zijn groter dan de marge waar het oordeel op rust | Shell | Regel | De kasdekking |
| Uitkeringen tegenover de kas | Shell | Regel; vraagt dividend en inkoop | Stap 11 |
| Verwachting tegenover wat het werd | Ahold Delhaize | Regel; vraagt analistencijfers | Outlook |
| De eigen marge van het bedrijf is een ander begrip | Beide | Tekst | Blijft modus 2 |
| Herstel of nieuwe piek | Shell | Lezing | Blijft modus 2 |

Voor Ahold Delhaize, in procentpunten van de omzet:

| Periode | Marge begin | Kostprijs | Overige kosten | Marge eind |
|---|---:|---:|---:|---:|
| 2024 → 2025 | 3,1% | −0,1 | +0,8 | 3,8% |
| 2021 → 2025 | 4,4% | −0,9 | +0,3 | 3,8% |

De werkwijze blijft simpel. Na een panelronde loopt iemand de vondsten langs met één
vraag: is dit een vergelijking van cijfers uit het pakket? Komt zo'n vondst bij een tweede
bedrijf terug, dan wordt het een spec. Een nieuwe kaart moet een oordeel kunnen
veranderen; de pagina is al lang.

De specialisten meldden ook wat zij misten. In beide proeven: schuld en rentedekking
(stap 10), cijfers per segment of land (nog geen stap), een kapitaalkostenvoet of
vergelijkbaar bedrijf (stap 13) en de aansluiting tussen eigen en gerapporteerde begrippen
van het bedrijf (nog geen stap).

## Outlook

Het verhaal moet ook vooruitkijken, met de verwachting van het bedrijf zelf en die van
buitenstaanders. Het [kwaliteitskader](../theorie/kwaliteitskader.md) geeft de regel: een
gepubliceerde verwachting is een brongegeven, geen eigen prognose.

Voor Shell is op 22 december 2026 nagegaan wat er is.

| Bron | Wat | Bruikbaar |
|---|---|---|
| Analisten, via EODHD | Omzet en winst per aandeel voor het lopende en het volgende boekjaar, met laagste, hoogste, aantal analisten en bijstellingen. Historie terug tot 2017 | Omzet: ja. Winst per aandeel: de eenheid klopt niet tussen de jaren en moet eerst worden uitgezocht |
| Analisten | Marge, kas, investeringen | Niet beschikbaar |
| Het bedrijf, jaarverslag 2025 | Geen prognose voor omzet of marge. Wel doelen: investeringen van 20 tot 22 miljard USD per jaar over 2025–2028, kostenverlaging van 5 tot 7 miljard USD eind 2028, dividend +4% per jaar | Alleen als tekst, met de passage erbij |

Volgens beslissing 1 mag een verwachting in modus 1 als zij herleidbaar is tot een
betrouwbare bron, zichtbaar gescheiden van de feiten. Dat geldt voor analisten met
aanbieder en datum, en voor de vooruitblik van het bedrijf met de passage uit het
jaarverslag. AIMM voorspelt zelf niets. De bandbreedte tussen de
laagste en hoogste analist hoort in beeld: voor 2026 loopt zij van 269.555 tot 441.652.

Niet nagegaan: kwartaalberichten, andere bedrijven, en of EODHD voor kleine aandelen genoeg analisten heeft.

## Bewust nog niet

Ideeën uit de brainstorm die niet nodig waren om bij Shell tot een bruikbaar verhaal te komen:

- meerdere verhalen per bedrijf en vaste vragen;
- twee aparte feitenchecks en een markering bij elke bewering;
- trefzekerheid van specialisten door de jaren heen;
- een eigen these van de belegger laten toetsen;
- geheugen tussen gesprekken in de dialoog, en een knop "wat zegt de tegenstem hierop?";
- gewichten per specialist en een ronde waarin specialisten op elkaar reageren;
- aantekeningen van specialisten in de grafieken van modus 1.

## Open, en aan Erwin

- **Analisten als betrouwbare bron.** Het gemiddelde via EODHD is herleidbaar tot een
  aanbieder, niet tot de analisten zelf. Of dat genoeg is voor modus 1, is niet beslist.
- **Feit en verwachting op het scherm.** Hoe modus 1 ze onderscheidt, is één keer geschetst.
- **Projecties in modus 2.** Of het vaste verhaal zelf een verwachting uitspreekt, of
  alleen verwachtingen van anderen als context gebruikt, is niet uitgesproken.
- **Het sjabloon.** Welke velden het krijgt, en of er één is of één per rol.
- **Wat de dialoog bewaart.**
- **De verhouding tot stap 08 tot en met 12.** De synthese is in feite het kwaliteitsoordeel in verhaalvorm.
- **De technisch specialist.** Hij beantwoordt de vraag naar het moment, naast kwaliteit en prijs.
- **Wanneer een verhaal oud is.** Het jaarverslag, de wereld en de koers hebben elk een eigen klok.
- **Juist of leesbaar.** De opbouw in lagen moet de spanning tussen strenge toeschrijving en een leesbaar verhaal oplossen. Dat is getekend, niet met een panel beproefd.
- **Twee bedrijven is weinig.** Een bank, een verzekeraar en een bedrijf met veel open cijfers, zoals Sligro, zijn niet beproefd.
