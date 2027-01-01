# AIMM

## Doel

**Prime directive.** De belegger moet de kwaliteit van het bedrijf en de prijs van het
aandeel kunnen beoordelen en elk oordeel kunnen herleiden tot betrouwbare bronnen.
Werk vanuit het [kwaliteitskader](docs/theorie/kwaliteitskader.md) terug naar de berekening en de benodigde gegevens.

**Kernwaarde.** Wat kan de belegger anders of met meer vertrouwen concluderen over
kwaliteit of prijs? Behoud wat vaststaat, maak onzekerheid zichtbaar en begrens alleen de
conclusies die ervan afhangen.

Gebruik publiek toegankelijke bronnen en standaarden rechtstreeks zodra ze volstaan.
Lijkt nabewerking nodig, onderzoek eerst hoe anderen dezelfde vraag oplossen en
hergebruik wat past. Weeg daarna pas de winst van eigen bewerking af tegen foutkans
en onderhoud. Kies de eenvoudigste aanpak die ook bij vergelijkbare publicaties
in de EU en de VS werkt zonder handwerk of stille overschrijving. Stop zodra meer
detail het oordeel of het vertrouwen daarin niet wezenlijk verbetert.

Lever per stap één zichtbaar, controleerbaar resultaat in de [huisstijl](frontend/app/globals.css).
Maak periode, eenheid en status ook zonder kleur duidelijk. Erwin kiest de volgende stap.

## Architectuur

Deze sectie is de enige bron voor de architectuur en gaat voor op opdrachten,
acceptatiecriteria en tests. Corrigeer strijdige instructies bij de bron.
Alleen Erwin kan uitdrukkelijk een afwijking toestaan.

**Zes onafhankelijke modules.** Elke stap heeft een eigen, vervangbare module met één taak
en één publieke API. Na het ophalen uit publieke bronnen kunnen normalisatie, lokale opslag,
analyse en rapportage elk zelfstandig draaien op wat de vorige stap heeft opgeslagen.
Duiding voert het gesprek over die uitkomsten.
De applicatie coördineert de stappen. Modules communiceren via interfaces, starten elkaar
niet, wachten niet op elkaar en lezen elkaars tabellen niet.
In de code: ophalen `backend/aimm/ophalen`, normalisatie `backend/aimm/normalisatie`,
opslag `backend/aimm/opslag.py`, analyse `backend/aimm/analyse`, duiding `backend/aimm/duiding`,
rapportage `frontend/app` en de applicatie `backend/aimm/app.py` met de centrale opvraag van
financiële bronleveringen in `backend/aimm/bronlevering.py`, de gespreksroutes in
`backend/aimm/dialoog.py` en het werkproces in `backend/aimm/werkproces.py`.

**Eén eigenaar per beslissing.** Wijzig een regel alleen bij de module die erover beslist.
De rekenkern kent geen database, webframework of netwerk. Rapportage toont de opgeslagen
analyse-uitkomst in gedeelde grafieken en tabellen met de betekenis en eenheden uit de analyse.
Vaste uitleg mag in Rapportage staan zolang zij niet afhangt van cijfers, rekenmodel, grondslag of
brontekst (akkoord Erwin, 29 december 2026). Rapportage rekent, kiest en concludeert niet zelf.

**Eén gegevensbasis per rapporterende onderneming.** Normaliseer elk financieel begrip
eenmaal per publicatie en periode. Alle analyses gebruiken dezelfde opgeslagen jaarcijfers
en bewaren elk hun eigen uitkomst. Koersen en noteringsvaluta horen bij de beursnotering.

**Duiding legt uit en wijzigt niets.** Duiding stelt de opdracht op en voert de beurt uit met
de dienst die de belegger kiest, Codex of Claude, in een eigen sessie op het abonnement.
Via Opslag krijgt zij per beurt het cijferpakket dat de belegger vóór verzending zag.
Rapportage maakt dat pakket uit de vastgelegde analyse-uitkomsten, voor kopiëren en dialoog met dezelfde definitie. Opslag bewaart bij elke
beurt de modelinvoer en de gebruikte uitkomsten met hun herkomst, los van leveringen en
broncache. Het model zoekt en leest zelfstandig op het web om zijn antwoord te onderbouwen,
ook in pdf's die het daar opent.
Ander gereedschap, geheimen, database en broncache heeft het niet. Alleen een uitdrukkelijke
verzending of nieuwe poging start een beurt. Een gesprek wijzigt geen jaarcijfers, berekening,
these of beslissing.

**Gedeelde broncache voor alle aandelen.** Alleen Opslag leest, controleert en schrijft
de cache. Via haar publieke API levert zij een volledige `Levering` per rapporterende
onderneming, met het oorspronkelijke verzoek, de ophaaltijden en alle bronbestanden.
Een vergelijking gebruikt uitsluitend de vastgelegde selectie via Opslag en haalt
nooit gegevens op. Een vaste lijst verdringt nooit een levering uit het register. Kent het register
de onderneming niet, dan mag de applicatie een volledige levering uit een vaste lijst hergebruiken
(akkoord Erwin, 29 december 2026).

**Eerst Opslag raadplegen.** Alleen de applicatie start vanuit één functie het ophalen
van financiële bronleveringen. Ze vraagt vóór de eerste externe opvraag aan Opslag of
de cache een bruikbare levering bevat. Ze hergebruikt die, behalve bij uitdrukkelijk
verversen. Bij verversen beslist de bron opnieuw wat geldt: een bestand dat de bron zelf
ongewijzigd noemt, komt uit de cache. Een actuele bron die niet beschikbaar is, mag de toestand
van de opgeslagen gegevens niet verstoren. Alleen bij bevestigd ontbreken mag ze zonder
verversingsverzoek ophalen.
Bij een leesfout of onzekere koppeling stopt ze de opvraag en meldt ze de oorzaak.
Prijsbronnen horen bij de notering en vallen hierbuiten (akkoord Erwin, 29 december 2026). De applicatie
ververst ze volgens één eigen regel, en een mislukte opvraag laat het vorige bestand staan.
A1 bewaakt de modulegrenzen. Een gedragstest bewaakt de volgorde en de uitzonderingen.

**XBRL is verplicht voor financiële verslaggeving.** Gebruik ESEF/XBRL voor Europese en
SEC/XBRL voor Amerikaanse verslaggeving. Voor historische jaarwinst per aandeel van vóór
het eerste ESEF-boekjaar mag ook een SEC/XBRL-jaarverslag van aantoonbaar dezelfde
onderneming op dezelfde verslaggevingsgrondslag dienen (akkoord Erwin, 27 december 2026).
Behoud bron, indieningsdag, vergelijkbaarheid en aandelenbasis. Deze aanvulling vervangt
geen ESEF-jaar en levert geen andere jaarcijfers voor het kwaliteitsoordeel.
De verslaggevingsgrondslag bepaalt de taxonomie,
ongeacht de notering. Geef bij normalisatie voorrang aan economisch passende, rechtstreeks
gerapporteerde standaardbegrippen. Gebruik eigen begrippen of afleidingen alleen als zo'n
standaardbedrag ontbreekt en de publicatie de betekenis en samenhang eenduidig onderbouwt.
Ontbreekt een gegeven uit de verslaggeving ook dan in XBRL, dan mag een andere bron het leveren
(akkoord Erwin, 29 december 2026). Normaliseer het naar het XBRL-voorbeeld, met standaardbegrip,
periode of peildatum, eenheid en bron. De bron blijft herkenbaar.
Tekst in een XBRL-tekstblok is geen XBRL-bedrag en telt alleen als Erwin dat per stap toestaat.
Toegestaan is tekst uit hetzelfde jaarverslag als bewijs dat één soort aandelen uitstaat, alleen
waar XBRL dat niet beslist en met citaat en vindplaats (akkoord Erwin, 29 december 2026).
Elk bedrag blijft herleidbaar tot de bronposten. Maak geen uitzonderingen per onderneming.

**Bewaakte opbouw van de normalisatie.** Lezers halen feiten en relaties uit de opgeslagen bronbestanden.
Koppeltabellen per verslaggevingsgrondslag wijzen standaardbegrippen toe aan AIMM-begrippen.
Ze bevatten geen code en geen extensiebegrippen. Strategieën per presentatiewijze bepalen
achter één interface wat uit een staat volgt. Een extensiebegrip telt alleen via de verankering
of de rekenrelaties van de publicatie, nooit op naam. De presentatie bepaalt alleen de structuur:
welke staat, welke presentatiewijze en welke kop. Ze bewijst niet dat een post in een totaal telt.
De architectuurcontrole bewaakt deze opbouw en de modulegrenzen. Los een structuurschending op
zonder uitkomsten te wijzigen. Vraagt een schending een nieuwe tabelregel of strategie, dan beslist
de bouwer met bronbewijs.

**Onafhankelijke financiële modellen.** Normalisatie kiest het model eenmaal en geeft
de keuze mee met de jaarcijfers. Bij twijfel blijft de keuze open. Analyse volgt de opgeslagen
keuze. Binnen beide modules blijven modelregels gescheiden achter de publieke API.
Deel alleen wat dezelfde betekenis heeft. Ophalen, opslag, duiding en applicatie blijven modelonafhankelijk.

## Principes

**KISS, YAGNI, DRY.** Wat kan weg zonder verlies voor de belegger?
Onderzoek bij herstel welke keuze de fout mogelijk maakte en waar die doorwerkt.
Los de oorzaak op waar de beslissing thuishoort. Weeg de winst van verder herstel
af tegen onderhoud en het risico dat betrouwbare uitkomsten verloren gaan.
Voeg alleen een regel of verplichte controle toe als het anders niet lukt.

**SOLID.** Geef iedere component één duidelijke verantwoordelijkheid. Houd afhankelijkheden
klein en werk via stabiele interfaces. Zorg dat implementaties uitwisselbaar zijn en
bestaande beslisregels bij uitbreiding intact kunnen blijven. Introduceer alleen abstracties
die aantoonbaar de eenvoud, zelfstandigheid of vervangbaarheid verbeteren.

**Betrouwbaarheid.** Reken met genormaliseerde gegevens. Houd bron, begrip, periode en valuta
herkenbaar. Onderscheid feiten, schattingen, aannames en projecties. Rond alleen af voor weergave.
Laat onzekere bedragen open. Ontbrekend is geen nul. Toon wat ontbreekt, waarom en
welke conclusies standhouden.

### Automatische tests

Alleen essentiële tests zijn toegestaan. Alle andere test zijn strict verboden en moeten actief worden verwijderd. Hergebruik bewijs van dezelfde versie. Voor zichtbaar gedrag volstaat doorgaans Erwins proef.
Schrijf of verlang alleen de kleinste automatische test voor een ernstig risico dat anders
gemakkelijk onopgemerkt blijft. Een ontbrekende test is op zichzelf geen bevinding.

## Werkwijze voor alle agents

Neem technische beslissingen zelf. Leg alleen keuzes over scope, risico of onomkeerbare
gevolgen aan Erwin voor. Laat het resultaat onafhankelijk beoordelen.
Bij review wegen bronproeven met echte publicaties en het effect op het oordeel het zwaarst.

**Gebruik de bugfixloop van PromptManager voor elke bug die de belegger raakt**, ook als
Erwin daar niet expliciet om vraagt. Start haar vóór je de reparatie uitvoert. Dat geldt voor
een fout bij echte gegevens of gewoon gebruik. Een nagebootste fout telt mee als zij een proef
uit de opdracht laat mislukken. Zij telt ook mee als een gewone handeling of een bekende bron haar
kan veroorzaken en de belegger daardoor een verkeerd bedrag, onterechte zekerheid of gegevensverlies
krijgt. Noem die handeling of bron. Dezelfde afweging geldt voor een herstelronde en bij een
expliciete eis. Elk ander nagebootst geval blijft een open punt bij de Loop die het vond. Doet het
zich later echt voor, start dan alsnog en verwijs naar dat punt.

In een Loop bepaalt PromptManager de werkmap voor elke stap.
Buiten een Loop controleer en meld je werkmap en branch vóór bewerking.
Werk dan aan specs en hun review op `main` en implementeer in de toegewezen worktree.
Volg voor aanvraag, release en opruimen [Werkmap en release](README.md#werkmap-en-release).

Schrijf een spec met [schrijf-spec](.claude/skills/schrijf-spec.md) en een bugfixrapport met
[schrijf-bugfixrapport](.claude/skills/schrijf-bugfixrapport.md).
Beschrijf in een conceptspecificatie onder `## Resultaat` wat de belegger straks
kan en waarop dat berust. Een bronproef onderbouwt de uitkomst. De bouwer beslist
welke bewerking de software daarvoor nodig heeft. Geef onder `## Acceptatietest eigenaar`
een korte proef met een controleerbare uitkomst, te bewijzen met de leveringen in de
gedeelde broncache. Een proef laat zien wat de belegger straks anders ziet dan nu, of dat alles
gelijk blijft. Neem ook het geval op waarin het gewijzigde onderdeel het eerst misgaat.
Denk aan een onderneming met een andere opbouw, een ontbrekend bedrag of een mislukte lezing,
de langste periode of de smalste schermbreedte. Kies alleen wat de wijziging raakt.
Vraagt een stap nieuwe brongegevens, noem dan welk bewijs volstaat.
Geef mee wat je al hebt uitgezocht, zoals een inventaris: bouwer en review hoeven het dan
niet opnieuw te vinden.

Volg de [testinstructies](README.md#testen-in-de-worktree). Alles wat je leest, typt of toont,
staat in het logboek en gaat naar de modelaanbieder. Bewijs daarom aan de uitkomst dat een geheim
werkt en houd de waarde uit Git en testbestanden.
Gebruik [toets-principes](.claude/skills/toets-principes.md) op verzoek.

Meld wat vaststaat, wat onzeker blijft, waar Erwin kan reviewen en wat op `main` staat.
Controleer Git vóór je een commit of push meldt. Meld een deployment apart.

### Vroeg toetsen in een Loop

- Geef de specreview met `--focus` één toetsbare vraag over de belangrijkste belofte.
  Erwins eigen focus gaat voor.
- Bouwer, monitor, review en acceptatie delen het bewijs voor dezelfde versie en invoer.
  De bouwer vermeldt invoer, route en uitkomst in het verslag. De monitor toetst tijdens de
  eerste bouw alleen wat nog onzeker is en het oordeel kan veranderen, op oorspronkelijke
  invoer buiten de werkmap van de bouwer. Meld een wezenlijke fout via `loop/steer` met de
  reproductie, verwachte en werkelijke uitkomst en verwante gevallen.
- Bij een tweede fout in dezelfde regel heroverwegen bouwer en monitor eerst de
  gedeelde aanname volgens [Doel](#doel) en [Principes](#principes). Toets het
  herstel met dezelfde proef. Bewaar alleen de kleinste essentiële regressietest.
