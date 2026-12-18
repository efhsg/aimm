# AIMM

AIMM ondersteunt fundamentele analyse van aandelen. Erwin bouwt het met AI-agents.

Begin bij de belegger. Is het een goed aandeel? Hoe is het aandeel geprijsd?
Werk vanuit het gedeelde [kwaliteitskader](docs/theorie/kwaliteitskader.md) terug
naar de berekening, de benodigde gegevens en betrouwbare bronnen.

| Model | Berekening | Gegevens |
|---|---|---|
| Reguliere ondernemingen | [Rekenkader](docs/theorie/ondernemingen/rekenkader.md) | [Doel en gegevens](docs/theorie/ondernemingen/doel-en-gegevens.md) |
| Banken | [Verdienkracht](docs/theorie/banken/rekenkader.md) | [Doel en gegevens](docs/theorie/banken/doel-en-gegevens.md) |
| Verzekeraars (onderzoek) | [Verdienkracht en bronproef](docs/theorie/verzekeraars/rekenkader.md) | Nog geen rekenmodel in AIMM |

Lever per stap één zichtbaar resultaat dat de belegger kan gebruiken en controleren.
Gebruik de [huisstijl](frontend/app/globals.css). Maak periode, eenheid en status ook zonder kleur duidelijk.
Erwin bepaalt daarna de volgende stap.

## Architectuur

AIMM heeft vijf onafhankelijke stappen, elk los uitvoerbaar op wat de vorige opsloeg:
gegevens uit publieke bronnen **halen**, **normaliseren**, lokaal **opslaan**, **analyseren** en
**rapporteren**.

Elke stap heeft één eigen module met één taak en één publieke API. Afhankelijkheden lopen
via interfaces. Een module is los vervangbaar. Elke inhoudelijke beslissing heeft één eigenaar.
Verandert de beslisregel, dan volstaat aanpassing bij die eigenaar en werkt de uitkomst
door in alle volgende stappen. Een gebruikershandeling mag stappen na elkaar
starten. Een stap start zelf geen andere stap en wacht er ook niet op.

Dit is de enige bron voor deze architectuur. Zij gaat voor op elke opdracht, ook op
acceptatiecriteria en bestaande tests. Corrigeer een strijdige opdracht bij de bron.
Alleen de eigenaar kan uitdrukkelijk een afwijking toestaan.

Een module leest geen tabellen van een andere module. De rekenkern kent geen database,
webframework of netwerk. Rapportage toont de opgeslagen analyse-uitkomst.

**Eén financiële gegevensbasis per onderneming.** De rapporterende onderneming
is de eenheid voor bronpublicaties en genormaliseerde jaarcijfers. Normaliseer elk
financieel begrip eenmaal per publicatie en periode. Alle analyses gebruiken
dezelfde lokaal opgeslagen cijfers en bewaren elk hun eigen uitkomst.
Koersen en noteringsvaluta horen bij de beursnotering.

**XBRL is verplicht voor financiële verslaggevingsgegevens.** Gebruik ESEF/XBRL
voor Europese en SEC/XBRL voor Amerikaanse verslaggeving. De verslaggevingsgrondslag
van de publicatie bepaalt de taxonomie, ongeacht de beursnotering.
Normalisatie geeft voorrang aan rechtstreeks gerapporteerde standaardbegrippen
die economisch passen bij de analyse. Ontbreekt een passend standaardbedrag,
dan zijn eigen begrippen van de onderneming en afleidingen alleen bruikbaar
als de publicatie hun betekenis en samenhang eenduidig onderbouwt.
Elk bedrag blijft herleidbaar tot de bronposten.
Vul hiaten niet stilzwijgend aan en maak geen uitzonderingen per onderneming.

Binnen normalisatie en analyse heeft elk financieel model een eigen bestand achter
dezelfde publieke API van de stap. Normalisatie bepaalt eenmaal welk model past
en geeft die keuze mee met de genormaliseerde gegevens. Bij twijfel blijft de keuze open.
Analyse gebruikt het opgeslagen model voor de berekening. De modellen delen alleen
wat dezelfde betekenis heeft en gebruiken elkaars regels niet. Ophalen, opslag en
applicatie blijven modelonafhankelijk. Rapportage deelt grafieken en tabellen en
gebruikt de betekenis en eenheden uit de analyse.

## Principes

**Prime directive.** Erwin kan het kwaliteits- en prijsoordeel vertrouwen en herleiden
tot de beschikbare bronnen. Opdracht, bouw en review dienen dat doel. Verzamel of
reconstrueer alleen meer gegevens als dat aantoonbaar verschil maakt voor het oordeel.

**AIMM accepteert onvolledige dekking per aandeel.** Blijft de betekenis van
een bedrag onzeker, laat het open. Ontbrekend is geen nul. Laat de belegger
zien wat ontbreekt, waarom en welke conclusies wel standhouden.

**Soepel en licht.** Gebruik je eigen inzicht. Zoek achter een casus de gedeelde oorzaak.
Kies de kleinste duurzame oplossing die voor EU- en VS-aandelen werkt zonder handwerk
of stille overschrijving. Bouw alleen wat de huidige beleggersvraag vereist.
Scherp bij terugkerende fouten eerst het doel aan. Een extra regel is het laatste middel.

**Bewezen oplossingen.** Onderzoek vóór het ontwerp hoe anderen het probleem oplossen.
Hergebruik bestaand onderzoek en neem een passende oplossing over. Onderbouw wezenlijke
afwijkingen. Kies alleen een eigen methode als je aantoont waar bestaande oplossingen
tekortschieten.

Bereken op genormaliseerde gegevens en vermeld de bron. Houd begrip, periode,
valuta, herkomst en schattingen herkenbaar. Rond alleen af voor weergave.

**KISS, YAGNI, DRY.** Kijken, denken, doen. Begrijp de volledige gebruikershandeling
en redeneer vanuit het resultaat voor de belegger. Wat is al beschikbaar? Wat kan weg?
Welke informatie en verwerking zijn werkelijk nodig? Kies de kleinste samenhangende
oplossing bij de oorzaak.

### Automatische tests

**Beperk automatische tests in AIMM tot het absolute minimum. Alleen essentiële
automatische tests zijn toegestaan.** Dit geldt voor alle agents, van specificatie
en bouw tot review en triage.

Hergebruik bewijs van dezelfde versie. Voor zichtbaar gedrag volstaat doorgaans
de proef van de eigenaar. Schrijf of verlang alleen de kleinste automatische proef
die een ernstig risico afdekt dat anders gemakkelijk onopgemerkt blijft, zoals
een fout beleggersoordeel, gegevensverlies of onbevoegde toegang.
Het ontbreken van een automatische test is op zichzelf geen bevinding.

## Werkwijze voor alle agents

Neem technische keuzes zelf. Leg Erwin alleen beslissingen over scope, risico of
onomkeerbare gevolgen voor. Laat het resultaat onafhankelijk beoordelen.

Werk aan specs, bugfixrapporten en hun review op main. In een spec leest PromptManager
het zichtbare resultaat onder `## Resultaat` en Erwins proef onder `## Acceptatietest eigenaar`.
Controleer werkmap en branch.
Gebruik alleen voor implementatie een eigen worktree. Hergebruik de toegewezen werkmap.
Vraag een nieuwe werkmap aan via PromptManager (project 36, `worktree/create`), ook buiten Loops.
Meld vóór het bewerken het teruggegeven pad en de branch.
Vermeld bij oplevering waar Erwin kan reviewen en wat op main staat.

Test geïsoleerd, buiten Erwins werkomgeving met echte gegevens. Houd geheimen uit
Git, logs en testbestanden. Alleen de toegangssleutel van de eigen omgeving hoort in het ontgrendelscherm.
In een Loop voert PromptManager de standaardcontroles en de acceptatieproef uit.
De bouwer verzamelt alleen aanvullend bewijs dat nodig is om de oplossing te vertrouwen.
Buiten een Loop controleer je code met `sh scripts/check.sh`.
Gebruik voor [Docker en PostgreSQL](README.md#testen-in-de-worktree) en de
[browserproef](README.md#browserproef-in-de-worktree) de eigen worktree.

Meld wat je hebt waargenomen en wat onbewezen blijft.
Controleer de Git-toestand vóór je een commit of push meldt. Meld een deployment apart.
Bij alleen Markdown volstaan syntax- en linkcontroles.

Toets op verzoek met [toets-principes](.claude/skills/toets-principes.md).
