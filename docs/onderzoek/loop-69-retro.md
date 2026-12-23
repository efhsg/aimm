# 09f3 · Eén onderneming verversen kostte negen herstelrondes

**Retro van [specreview #68](http://localhost:8503/template-chain-run/detail?id=663&p=36) en [implementatie #69](http://localhost:8503/template-chain-run/detail?id=664&p=36) · 21 december 2026 · AIMM**

**Uitkomst.** De eigenaar accepteerde 09f3. PromptManager zette `dc22f9c` live. De beheeropdracht kan één onderneming aanvullen of verversen terwijl eerdere vergelijkingen herhaalbaar blijven. De archivering van de featuremap is overgeslagen.

**Oordeel.** De vrijgave is verantwoord. De werkwijze was te duur voor de beoogde winst. In de derde review was de centrale vraag al zichtbaar. Hoe garandeert AIMM dat een volgende opvraag dezelfde onderneming herkent, ook zonder de lokale kopie? Zes opeenvolgende reviews registreerden een herhaling. We toetsten steeds een deel van het antwoord en behandelden de volgende mislukking als een nieuwe opdracht.

**Besluit voor de volgende run.** Behoud de onafhankelijke review. Gebruik de eerste werkende versie om de belangrijkste belofte van begin tot eind te toetsen. Bij herhaling moet de bouwer de gemeenschappelijke aanname herzien. De Supervisor hoort te onderbouwen waarom voortzetten nu wél tot afronding leidt. Als veilig stoppen de belofte waarmaakt, is extra automatische verwerking overbodig.

## 1. Wat de belegger eraan heeft

De [specificatie](../../.ai/features/.archive/09f3-vergelijking-bronproef/spec.md) vraagt om één nieuwe jaarrekening te kunnen meenemen en de oude vergelijking nog te kunnen herhalen. Een analist kan nu vaststellen of een uitkomst verandert door nieuwe brongegevens of door gewijzigde software. De bestaande cijfers in Verdienkracht blijven buiten de beheeropdracht. Deze stap levert geen nieuw beleggingsadvies op.

| Vraag | Aangetoond bij vrijgave |
|---|---|
| Kan een beschikbare levering opnieuw worden gebruikt? | Aanvullen, herhalen en lokaal overnemen van Genuine Parts deden nul bronverzoeken. Op de ontwikkelhost kwamen de 57 bestanden en ophaaltijden overeen. |
| Blijft de rest gelijk? | Alleen Genuine Parts werd ververst met een nagespeeld bronantwoord. De 19 andere leveringen bleven identiek. Na onderbreking bleef de vorige lijst leesbaar. |
| Kan ik een eerdere analyse reproduceren? | De nieuwe selectie en de standaardselectie van #65 gaven tegenover `a7072e3` elk 20 van 20 leveringen, 140 van 140 gelijke uitkomsten, nul bronverzoeken en exitstatus 0. |
| Wat gebeurt er bij twijfel? | Als een nieuwe notering na een bevestigde overgang alleen het oude Amerikaanse bedrijfsnummer (CIK) geeft of een strijdige juridische identificatie (LEI), stopt AIMM vóór verder ophalen. De bestaande lijst blijft bruikbaar. |
| Is de vaste cache intact? | De controlesommen voor de selectie en alle 450 oorspronkelijke bronbestanden klopten. De controle van de bestandsmetadata kwam overeen met vóór de proef. |

De 140 vergelijkingen bewijzen dat de twee codeversies op die invoer dezelfde uitkomsten gaven. Ze bewijzen geen financiële juistheid van elk bedrag. De vaste set bevat 13 ondernemingen met LEI en 7 met CIK. Geen daarvan heeft in die set een voorlopige ISIN-sleutel, een vastgelegde sleutelwissel of gedeelde noteringen. Voor de risicovolle combinaties zijn gecontroleerde voorbeelden gebruikt. Hoe vaak die in het gebruik voorkomen is onbekend.

## 2. Tijd en verbruik

Lokale tijd op 21 december 2026. De twee Loops samen duurden **1 uur 51 minuten en 1 seconde**. De tijd voor het schrijven en bijstellen vóór #68, de tijd tussen de Loops en deze terugblik vallen daarbuiten. De totale doorlooptijd vanaf het eerste concept is niet betrouwbaar vastgesteld. De schatting van de eigenaar van circa twee uur is daarmee verenigbaar.

| Moment | Gebeurtenis |
|---|---|
| 01.10.33–01.15.12 | Twee specreviews met één triage. #68 duurde inclusief afhandeling 4 min 49 s. Zes punten verwerkt en bevestigd. Spec vastgelegd in `a7072e3`. |
| 01.15.52 | #69 gestart. De eerste bouw duurde 27 min 32 s volgens de stapklok. |
| 01.44.24–02.54.26 | Tien reviews en negen reparaties. De tiende review gaf PASS, score 9, geen open bevindingen. |
| 03.00.45 | Na de positieve acceptatieproef werd versie `e7f9522` aan de eigenaar aangeboden. |
| 03.01.43 | Eigenaar accepteerde. De wachttijd op dat besluit was 58 seconden. |
| 03.01.46–03.02.03 | Vrijgave in 17 seconden. PromptManager sloot #69 om 03.02.04 na 1 uur 46 min 12 s. |

### Wat de AI-stappen verbruikten

De efficiëntiegegevens van PromptManager voor #69 bevatten 61 AI-stappen, inclusief tussentijdse beslissingen. De tijden hieronder meten AI-uitvoering. De stapklok bevat ook verwerking rondom een aanroep. Taken konden parallel lopen. De som is dus geen maat voor de verstreken tijd.

| Rol | Stappen | AI-tijd | Tokens totaal | Waarvan gelezen uit modelcache |
|---|---:|---:|---:|---:|
| Bouwer | 10 | 74 min 08 s | 37.544.257 | 36.204.256 |
| Reviewer | 10 | 7 min 38 s | 2.439.238 | 2.118.242 |
| Triage | 10 | 4 min 43 s | 1.295.701 | 841.443 |
| Supervisor | 21 | 4 min 42 s | 1.346.080 | 933.643 |
| Overige AI-besluiten | 9 | 2 min 32 s | 639.036 | 508.255 |
| Acceptatieproef | 1 | 5 min 32 s | 1.167.992 | 1.103.144 |
| **Totaal** | **61** | **99 min 15 s** | **44.432.304** | **41.708.983** |

- De bouwer gebruikte 84,5% van alle geregistreerde tokens. De eerste bouw kostte 27 min 30 s AI-tijd, de negen herstelstappen samen 46 min 38 s. Reparaties 4 tot en met 9 alleen al kostten 36 min 31 s bouwtijd. Dit is de grootste aantoonbare kans op tijdwinst. Niet al die minuten waren vermijdbaar.
- 93,9% van het tokenvolume bestond uit herlezen modelcontext. Dit staat los van de cache met jaarrekeningen. De eerste drie herstelstappen begonnen met ongeveer 280.000, 326.000 en 355.000 contexttokens. Een betrouwbare prijs in euro's ontbreekt. De cijfers omvatten geen losse monitorsessie, specreview of retro.
- PromptManager registreerde 41 testaanroepen door agents, waarvan 29 volledige controles. Samen kostten de testaanroepen 16 min 15 s binnen de AI-stappen. De server deed daarnaast tien controlerondes in 3 min 48 s verstreken controletijd. De registratie van doublures is onvolledig. Een volledige controle kan meerdere opdrachten omvatten. Uit deze telling volgt geen exact aantal overbodige tests.
- De bouwer, triage en acceptatie gebruikten Claude Opus 5.5. De reviewer en Supervisor gebruikten GPT-6.3 Astra. De geregistreerde instelling was medium. Er is geen gecontroleerde vergelijking met handmatig werken of met andere modellen. Twee of drie rondes is een zinvolle ambitie, geen bewezen tegenfeit.

## 3. Waarom dezelfde bevinding zes keer terugkwam

De server registreerde 15 bevindingen. De eerste twee reviews lieten onder meer zien dat een bronantwoord van de verkeerde onderneming, een leeg antwoord en een beschadigde levering door konden komen. De onafhankelijke review voorkwam daarmee aantoonbare fouten.

| Review | Score | Wat nog misging | Herstelcommit |
|---|---:|---|---|
| 1 | 5 | Verkeerde identiteit, voorlopige sleutel, controle van bestanden, gelijktijdige publicatie en zicht op mislukte bronopvragen. | `59cf6dc` |
| 2 | 6 | De gekozen lijst kon een conflict verhullen. Een leeg bronantwoord kon een levering worden. | `ea61a7b` |
| 3 | 7 | Een bevestigde CIK naar LEI werd later als conflict gezien. Een ontbrekende bedrijfsgroep blokkeerde het delen van beschikbare stukken. | `b0e9fe1` |
| 4 | 7 | Bewijs van de overgang bleef achter in een lokale lijst. | `83a270d` |
| 5 | 7 | Een levering van een andere notering kon de koppeling verliezen. | `0475f33` |
| 6 | 7 | Eerst B aanvragen en daarna A kon de oude registratie terugbrengen. | `7fb66bd` |
| 7 | 7 | Een voorlopige ISIN-sleutel bleef bestaan als de overgang alleen uit de gegevens bleek. | `17dae30` |
| 8 | 7 | Bij verversen ging de eerste schakel van ISIN naar CIK naar LEI verloren. | `2d70814` |
| 9 | 7 | Na identificatie van een nieuwe notering kon een oude CIK alsnog oude stukken opleveren of een conflicterende LEI tot ophalen leiden. | `0d93479` |
| 10 | 9 | Geen open bevinding. De laatste wijziging hergebruikte de bestaande beslissing van Opslag en liet de opvraag bij onzekerheid stoppen. | Aangeboden als `e7f9522` |

**Technische oorzaak.** Een ISIN identificeert hier een effect. Jaarstukken worden gedeeld per rapporterende onderneming. Welke onderneming bij een aanvraag hoort kan blijken uit meerdere lijsten en uit de zojuist ontvangen bronidentificatie. Lezen, delen en publiceren gebruikten niet steeds hetzelfde bewijs. De eerste proeven leverden soms de koppeling die de code juist zelf moest afleiden. Andere proeven wisselden de lijstvolgorde terwijl de aangevraagde notering gelijk bleef.

**Procesoorzaak.** Vanaf R3-F1 verwees elke volgende bevinding tot en met R9-F1 via `repeat_of` naar de vorige. De bouwer kon het laatst aangetoonde geval herstellen en de volgende review kon nog steeds een andere ingang naar dezelfde fout vinden. De registratie van de herhaling leidde niet automatisch tot heroverweging. De score bleef zeven reviews achter elkaar op 7.

De beslissende proef had eerder kunnen beginnen bij de ruwe invoer. Vul via de ene notering aan, verwijder de lokale kopie uit de proef en vraag via de andere notering opnieuw op. Verifieer één geldige levering of een gemotiveerde stop, met behoud van de oude lijst. Gebruik een strijdige identiteit als tegenbewijs. Dat toetst de belofte over de hele handeling.

## 4. Wie had wat anders moeten doen?

| Rol | Wat hielp | Wat anders moest |
|---|---|---|
| Specificatie | De specreview verduidelijkte ontbrekende en onzekere koppelingen, opslag per aanroeper, selectiekeuze, publicatie, lokale overname en verwijzingen. | Het voorbeeld met één onderneming toonde niet wat bij een latere aanvraag zonder lokale lijst moet blijven gelden. Eén vraag over die vervolgstap was waardevoller dan meer implementatiedetail. |
| Bouwer | Beschermde de bronset, bracht de opvraag samen en legde tegenproeven vast. | Beoordeel bij de eerste herhaling de beslissing voor alle aanroepers. Hergebruik het bewijs voor ongewijzigd gedrag. |
| Reviewer | Vond echte risico's voor de identiteit van de onderneming en het behoud van geldige leveringen. | Bundel verwante fouten bij de eerste demonstratie. Geef aan welke gevolgen op echte data gezien zijn en welke alleen met geconstrueerde invoer. |
| Triage | Hield blokkerende risico's zichtbaar. | Maak duidelijk waarom veilig stoppen niet volstaat vóór een volgende uitbreiding. Bij de laatste bevinding liep triage twee keer door een laat verwerkt bericht. |
| Supervisor | Herkende de gedeelde aanname bij review 4 en hield de vrijgave tegen zolang er fouten waren. | Koos bij 4 en 5 toch voor de vaste herstelroute. De afweging bleef per volgende reparatie. De totale kosten en de herhaalde mislukking wogen te laat mee. |
| Monitor, mijn aandeel | Controleerde de oorspronkelijke bestanden, reproduceerde fouten en stuurde werkende tegenvoorbeelden tijdens de bouw. | Ik liet de jongste bevinding mijn prioriteit bepalen. Ik had vroeg moeten uitleggen welke onzekerheid materieel was en wanneer de bestaande stopregel de belegger voldoende beschermde. Meer proeven zijn geen vervanging voor die afweging. |

De Supervisor verhoogde zelfstandig het budget van 6 naar 7, van 7 naar 8 en van 8 naar 9. De eigenaar nam geen van die budgetbesluiten. Bij de laatste verhoging woog voor de Supervisor mee dat de bestaande koppelregel kon worden hergebruikt. Hij adviseerde te stoppen als uitbreiding nodig zou blijken. De eigenaar nam het uiteindelijke acceptatiebesluit.

De automatische PromptManager-retro miste een deel van het latere verloop doordat het meegegeven overzicht van stappen was afgekapt. De volledige MCP-historie bevestigt de drie besluiten. Het [bouwverslag](../../.ai/features/.archive/09f3-vergelijking-bronproef/implementation/report.md) bevat bij R9 wel degelijk een expliciete afweging van kosten en nut. Die kwam pas na de negende reparatie.

## 5. Werkte live bijsturing?

**Ja.** Van de dertien geaccepteerde monitorberichten in #69 bereikten er elf de draaiende bouwer en één de draaiende reviewer. De mediaan van verzenden tot bevestigde ontvangst was 24,5 seconden, met een bereik van 0 tot 54 seconden. Het laatste bericht kwam aan op de stapgrens. PromptManager registreerde alle dertien als verwerkt. Ontvangst bewijst niet dat de agent elke wijziging door dat bericht heeft gemaakt.

| Moment | Inhoud en zichtbaar resultaat |
|---|---|
| Eerste bouw | Isolatie van de vaste cache, controle van bronbestanden vóór gebruik en één gedeelde applicatiefunctie. Ik had eerst een omslachtige Docker-route geopperd en heb dat advies gecorrigeerd na een proef op de host. |
| Eerste review en herstel | Aandacht voor gelijktijdige publicatie onder dezelfde naam en alleen essentiële tests. De bouwer beveiligde de publicatie met een slot. |
| Herstel 4–6 | Bewaar de bevestiging zonder de lokale lijst, ook bij delen tussen noteringen, een bestaande treffer en identificatie tijdens de aanvraag. |
| Herstel 7–8 | Gebruik oorspronkelijke invoer zonder vooraf ingevulde koppeling. Beoordeel bestaande en nieuwe bevestigingen samen. De proef met 48 combinaties ging van twaalf fouten naar nul. |
| Triage na review 9 | Het bericht over eenvoud kwam na afloop van de eerste triage. PromptManager verwerkte het op de stapgrens en liet triage opnieuw lopen. De laatste reparatie gebruikte de bestaande regel en stopte bij twijfel. |

Tijdens een budgetbesluit weigerde MCP een extra verzoek. Na dat besluit bereikte een gerichte instructie de volgende bouw. Ook bij specreview #68 was live bijsturing via deze route niet beschikbaar. De monitor kan de eigenaar adviseren en de bouwer beïnvloeden. Hij kan de Loop niet zelf pauzeren of de aangeboden versie accepteren.

## 6. Wat is geleverd en wat blijft open?

**Architectuur.** De [centrale applicatiefunctie](../../backend/aimm/bronlevering.py) vraagt Opslag eerst naar de beschikbaarheid. [Opslag](../../backend/aimm/opslag.py) beheert de bestanden en de koppelingen. Normalisatie beoordeelt de identificatie. A1 bewaakt de directe ingangen naar Ophalen. Een tijdelijke overtreding in `app.py` werd gemeld met exitstatus 1. De gedragstest bewaakt de volgorde. De architectuurbeschrijving noemt voor de applicatie alleen `app.py`, terwijl de gedeelde applicatiefunctie nu in `bronlevering.py` staat. Dat verschil verdient correctie bij de eerstvolgende wijziging van die beschrijving.

**Twee opslagplaatsen.** De beheeropdracht leest de gedeelde broncache buiten Git. Verdienkracht gebruikt de eigen database en `/app/bronnen`. Verwijderen uit Mijn aandelen verwijdert de registratie van dat aandeel. De volledige levering blijft bij de onderneming. Na opnieuw toevoegen volgt bij het openen een nieuwe identificatie. Bevestigt die dezelfde onderneming, dan kan AIMM de bewaarde jaarstukken delen. Een ontbrekende identificatie kan dit verhinderen. Een proefselectie vervangt nooit vanzelf de cijfers in Verdienkracht.

**Tests.** De vrijgegeven suite ging van 53 naar 67 pytest-gevallen door één [geparametriseerde test met 14 gevallen](../../backend/tests/test_bronlevering.py). De matrices in het bouwverslag zijn aanvullende proeven. In een aparte werkmap op `codex/essentiele-tests` zijn dubbele controles en presentatiecontroles geschrapt. Op basis van `dc22f9c` slaagden alle 63 resterende gevallen in 4,51 seconden, inclusief de databaseproeven. De typecontrole slaagde ook. Deze opschoning staat in `538e68f` en `5dafc7d` en maakt geen deel uit van de release.

**Omvang en archief.** De merge voegde tegenover haar eerste ouder 2.301 regels toe en verwijderde er 113 in 21 bestanden. Daarvan zijn 771 toegevoegde regels bouwverslag en 644 regels verdeeld over acht Python-proefscripts. Ze tellen mee voor onderhoud. PromptManager sloeg de archivering over omdat de featuremap gevolgde bestanden buiten Markdown bevat, waaronder `implementation/bronproef/controle.py`. De release en de broncache bleven intact. Advies is eenmalig de bewijsstukken vindbaar te houden via de releasecommit en de archivering volgens de bestaande afspraken te herstellen. De bescherming van bestanden kan intact blijven.

**Grenzen van het bewijs.** De verversing gebruikte opgenomen bronantwoorden. Er is geen echte download of schrijfactie op de vaste cache uitgevoerd. Het gewijzigde foutgedrag van Verdienkracht bij een ongeldige identiteit of ontbrekende jaarstukken is niet in de browser bekeken. Een beschadigde lijst kan beheeropdrachten blokkeren doordat Opslag alle lijsten controleert.

## 7. Wat verandert bij de volgende run?

De drie afspraken staan in [CLAUDE.md](../../CLAUDE.md#vroeg-toetsen-in-een-loop) en de [startinstructie](../../.claude/skills/start-loop.md). Commit `a989aad` kwam na de laatste review op de hoofdbranch en bereikte de release bij de samenvoeging. De negen herstelrondes zijn dus geen meting van de nieuwe instructies.

1. **Eén beslissende vraag bij de specreview.** Voor deze stap had die kunnen luiden “Welke levering krijgt de belegger bij een tweede aanvraag zonder lokale kopie, en wanneer moet AIMM stoppen?”
2. **Toets die vraag tijdens de eerste bouw.** Gebruik de oorspronkelijke invoer. Meld de fout, het gevolg en de verwante gevallen samen. Gebruik dezelfde proef om het herstel te beoordelen.
3. **Onderzoek bij de tweede fout de gedeelde aanname.** Gebruik eerst publieke bronnen en standaarden. Bekijk hoe anderen het oplossen als nabewerking nodig lijkt. Kies pas daarna de kleinste generieke bewerking die het beleggersoordeel wezenlijk verbetert. Hergebruik het bestaande bewijs en houd alleen de essentiële regressietest.

Mijn advies voor de Supervisor is om bij herhaling expliciet af te wegen of een andere aanpak nodig is, welke eerdere aanname vervalt en wat een volgende ronde nog kan bewijzen. De gedeelde Supervisor-template en de automatische budgetbesluiten zijn ongewijzigd. Een volgende run kan met de bestaande historie laten zien of het aantal herhalingen, de tijd tot de eerste geslaagde review en het aantal ingrepen door de eigenaar dalen.

## Verantwoording

De tijdlijn, overdrachten en besluiten komen uit de MCP-historie van [#68](http://localhost:8503/template-chain-run/detail?id=663&p=36) en [#69](http://localhost:8503/template-chain-run/detail?id=664&p=36). Het verbruik komt uit de efficiëntiegegevens van de automatische retro, gemeten om 03.02.09. Die gebruikt 6.377 seconden tot het planningsmoment van de retro. De looptijd hierboven gebruikt de 6.372 seconden tot de terminale status van #69. De beoordelingsscores komen uit het runspoor. De bronproeven staan in het [bouwverslag](../../.ai/features/.archive/09f3-vergelijking-bronproef/implementation/report.md).

Git bevestigt het traject van `a7072e3` via de geaccepteerde versie `e7f9522` en de samenvoeging `551b600` naar `dc22f9c`. De hoofdbranch bracht bij die samenvoeging uitsluitend Markdown mee. De server hergebruikte daarom de groene controles. Bij verificatie wezen `main`, `origin/main` en de gedeployde commit naar `dc22f9c`. Dit verslag is na die verificatie geschreven.
