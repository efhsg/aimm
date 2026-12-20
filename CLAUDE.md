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

**Specificatiefase.** Begin bij de beleggersvraag en wat publiek toegankelijke
bronnen en standaarden daarvoor al bieden.
Als de gerapporteerde gegevens volstaan, gebruik ze rechtstreeks en laat verdere
nabewerking achterwege.

Lijkt nabewerking nodig, onderzoek dan eerst hoe anderen dezelfde informatiebehoefte
al hebben opgelost. Benut bestaand onderzoek en hergebruik wat past. Weeg daarna
wat extra bewerking nog oplevert voor de kwaliteits- of prijsanalyse tegen de kans
op fouten en het onderhoud. Kies alleen voor het resterende probleem de eenvoudigste
oplossing die bij vergelijkbare publicaties in de EU en de VS werkt zonder
handwerk of stille overschrijving.

| Model | Berekening | Gegevens |
|---|---|---|
| Reguliere ondernemingen | [Rekenkader](docs/theorie/ondernemingen/rekenkader.md) | [Doel en gegevens](docs/theorie/ondernemingen/doel-en-gegevens.md) |
| Banken | [Verdienkracht](docs/theorie/banken/rekenkader.md) | [Doel en gegevens](docs/theorie/banken/doel-en-gegevens.md) |
| Verzekeraars | [Verdienkracht](docs/theorie/verzekeraars/rekenkader.md) | [Bronproef EU](docs/theorie/verzekeraars/rekenkader.md#europese-bronproef) en [VS](docs/theorie/verzekeraars/rekenkader.md#bronproef-vs-boekjaar-2025) |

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

**KISS, YAGNI, DRY.** Alle agents bewaken eenvoud en betrouwbaarheid. De bouwer
hergebruikt de gedeelde jaarcijfers en lost de oorzaak op waar de beslissing thuishoort.
De reviewer onderzoekt of de wijziging de belegger kan misleiden of eerder onderbouwde
uitkomsten laat verdwijnen en weegt wat extra complexiteit oplevert.
Bij herhaling heroverwegen we samen de aanpak en de aannames in de spec.
De supervisor en triage wegen wat de belegger met verder werk wint.
Vereenvoudigen of weglaten kan de beste oplossing zijn. Als agents het
doel missen, verduidelijk dan de bedoeling van hun opdracht. Voeg alleen een regel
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

Controleer werkmap en branch. Werk aan specs, bugfixrapporten en hun review op `main`.
Gebruik in specs de PromptManager-koppen `## Resultaat` en `## Acceptatietest eigenaar`.
Implementeer in de toegewezen worktree. Vraag alleen als die ontbreekt via PromptManager
een werkmap aan (project 36, `worktree/create`), ook buiten Loops. Meld pad en branch vóór bewerking.

**Externe agents via MCP.** Gebruik voor werkmapbeheer rechtstreeks `promptmanager_execute`
met `project_id: 36` in `arguments`. Open hiervoor geen opdracht met `promptmanager_open`.
Zo ontstaat geen `ai_run`. Blijf in dezelfde clientsessie. Bij een al geopende opdracht
gelden de aangeboden acties van die opdracht.

1. Geef bij `worktree/create` ook `branch` en `purpose` mee (`feature`, `bugfix`, `refactor` of `spike`).
   Bewaar `worktree.id`.
   Werk op de host in `host_working_directory` of in de container in `required_working_directory`.
   Volg de inrichting via `worktree/list` tot `setup_status` op `complete` staat.
   Lees bij `failed` de `setup_message`. Gebruik voor een nieuwe poging `worktree/setup` met `worktree_id`.
2. Ga voor een gevraagde release met `worktree/return` terug naar de hoofdmap.
   Voer daar `sh scripts/release.sh <branch>` uit. Voor `worktree/merge` vereist PM een open opdracht.
3. Ruim na de geslaagde release alleen de zelf aangemaakte worktree op met `worktree/remove`
   en het bewaarde ID als `worktree_id`. Bij `removal_queued` ruimt de PM-runner ook Docker op.
   Controleer met `worktree/list` tot het ID verdwijnt of `removal_status` op `failed` staat.
   Meld bij een fout de `removal_message` of bij weigering de reden. Forceer geen verwijdering.

Test geïsoleerd met echte gegevens in de eigen [worktree](README.md#testen-in-de-worktree),
ook bij de [browserproef](README.md#browserproef-in-de-worktree). Ontgrendel alleen met de sleutel
van die omgeving. Houd geheimen uit Git, logs en testbestanden.
In een Loop verzorgt PromptManager de standaardcontroles en acceptatieproef. Verzamel alleen
aanvullend bewijs waar nodig. Controleer code buiten Loops met `sh scripts/check.sh`.
Bij alleen Markdown volstaan syntax- en linkcontroles. Gebruik [toets-principes](.claude/skills/toets-principes.md) op verzoek.

Meld wat is aangetoond, wat onzeker blijft, waar Erwin kan reviewen en wat op `main` staat.
Controleer Git vóór je een commit of push meldt. Meld een deployment apart.
