# AIMM

## Doel

**Prime directive.** De belegger moet de kwaliteit van het bedrijf en de prijs van het
aandeel kunnen beoordelen en elk oordeel kunnen herleiden tot betrouwbare bronnen.
Werk vanuit het [kwaliteitskader](docs/theorie/kwaliteitskader.md) terug naar de berekening en de benodigde gegevens.

**Kernwaarde.** Haal uit de beschikbare bronnen de beste gegevens, normalisatie en
analyse voor de belegger. Goed genoeg betekent dat de belegger kan zien welke
conclusie over kwaliteit of prijs standhoudt en waar de onzekerheid zit.
De leidende vraag is wat de belegger anders zou kunnen concluderen als we meer wisten.
Kan een aannemelijke andere uitleg van de bron het oordeel of het vertrouwen daarin
wezenlijk veranderen, zoek dan gericht verder. Blijft de bron ontoereikend, behoud
wat vaststaat en begrens de conclusie. Houd op zodra meer detail alleen de precisie
verhoogt zonder de beoordeling te verbeteren.

**Bronnen.** Gebruik publiek toegankelijke bronnen en standaarden rechtstreeks zodra ze volstaan.
Lijkt nabewerking nodig, onderzoek eerst hoe anderen de vraag al oplossen. Hergebruik wat past.
Weeg pas daarna de meerwaarde van eigen bewerking af tegen de foutkans en het onderhoud.
Kies de eenvoudigste oplossing die bij vergelijkbare publicaties in de EU en de VS werkt
zonder handwerk of stille overschrijving.

Lever per stap één zichtbaar, controleerbaar resultaat in de [huisstijl](frontend/app/globals.css).
Maak periode, eenheid en status ook zonder kleur duidelijk. Erwin kiest de volgende stap.

## Architectuur

Deze sectie is de enige bron voor de architectuur en gaat voor op opdrachten,
acceptatiecriteria en tests. Corrigeer strijdige instructies bij de bron.
Alleen Erwin kan uitdrukkelijk een afwijking toestaan.

**Vijf onafhankelijke modules.** Elke stap heeft een eigen, vervangbare module met één taak
en één publieke API. Na het ophalen uit publieke bronnen kunnen normalisatie, lokale opslag,
analyse en rapportage elk zelfstandig draaien op wat de vorige stap heeft opgeslagen.
De applicatie coördineert de stappen. Modules communiceren via interfaces, starten elkaar
niet, wachten niet op elkaar en lezen elkaars tabellen niet.
In de code: ophalen `backend/aimm/ophalen`, normalisatie `backend/aimm/normalisatie`,
opslag `backend/aimm/opslag.py`, analyse `backend/aimm/analyse`, rapportage `frontend/app`
en de applicatie `backend/aimm/app.py`.

**Eén eigenaar per beslissing.** Wijzig een regel alleen bij de module die erover beslist.
De rekenkern kent geen database, webframework of netwerk. Rapportage toont de opgeslagen
analyse-uitkomst in gedeelde grafieken en tabellen met de betekenis en eenheden uit de analyse.

**Eén gegevensbasis per rapporterende onderneming.** Normaliseer elk financieel begrip
eenmaal per publicatie en periode. Alle analyses gebruiken dezelfde opgeslagen jaarcijfers
en bewaren elk hun eigen uitkomst. Koersen en noteringsvaluta horen bij de beursnotering.

**XBRL is verplicht voor financiële verslaggeving.** Gebruik ESEF/XBRL voor Europese en
SEC/XBRL voor Amerikaanse verslaggeving. De verslaggevingsgrondslag bepaalt de taxonomie,
ongeacht de notering. Geef bij normalisatie voorrang aan economisch passende, rechtstreeks
gerapporteerde standaardbegrippen. Gebruik eigen begrippen of afleidingen alleen als zo'n
standaardbedrag ontbreekt en de publicatie de betekenis en samenhang eenduidig onderbouwt.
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
Deel alleen wat dezelfde betekenis heeft. Ophalen, opslag en applicatie blijven modelonafhankelijk.

## Principes

**KISS, YAGNI, DRY.** Los de gedeelde oorzaak op waar de beslissing thuishoort.
Hergebruik wat werkt. Soms volstaat weglaten. Weeg wat extra complexiteit oplevert.
Voorkom misleiding en behoud eerder onderbouwde uitkomsten, ook bij vereenvoudiging.
Heroverweeg bij terugkerende problemen de aanpak en de aannames in de spec.
Verduidelijk bij misverstanden eerst het doel van de opdracht. Voeg alleen een regel
of verplichte controle toe als het probleem anders onoplosbaar is.

**Betrouwbaarheid.** Reken met genormaliseerde gegevens. Houd bron, begrip, periode en valuta
herkenbaar. Onderscheid feiten, schattingen, aannames en projecties. Rond alleen af voor weergave.
Laat onzekere bedragen open. Ontbrekend is geen nul. Toon wat ontbreekt, waarom en
welke conclusies standhouden.

### Automatische tests

Hergebruik bewijs van dezelfde versie. Voor zichtbaar gedrag volstaat doorgaans Erwins proef.
Schrijf of verlang alleen de kleinste automatische test voor een ernstig risico dat anders
gemakkelijk onopgemerkt blijft. Een ontbrekende test is op zichzelf geen bevinding.

## Werkwijze voor alle agents

Neem technische beslissingen zelf. Leg alleen keuzes over scope, risico of onomkeerbare
gevolgen aan Erwin voor. Laat het resultaat onafhankelijk beoordelen.
Bij een versievergelijking helpen bestaande bronproeven om gedeelde fouten te herkennen.

In een Loop bepaalt PromptManager de werkmap voor elke stap.
Buiten een Loop controleer en meld je werkmap en branch vóór bewerking.
Werk dan aan specs, bugfixrapporten en hun review op `main` en implementeer in de toegewezen worktree.
Volg voor aanvraag, release en opruimen [Werkmap en release](README.md#werkmap-en-release).

Beschrijf in een conceptspecificatie onder `## Resultaat` wat de belegger straks
kan en waarop dat berust. Geef onder `## Acceptatietest eigenaar` een korte proef
met een controleerbare uitkomst. Laat de technische invulling aan de bouwer.

Volg de [testinstructies](README.md#testen-in-de-worktree). Houd geheimen uit Git,
logs en testbestanden. Gebruik [toets-principes](.claude/skills/toets-principes.md) op verzoek.

Meld wat vaststaat, wat onzeker blijft, waar Erwin kan reviewen en wat op `main` staat.
Controleer Git vóór je een commit of push meldt. Meld een deployment apart.
