# Stap 09f3 — De gedeelde broncache per onderneming aanvullen en verversen

**Status:** accepted

Deze stap staat op `main`. Zie het [bouwverslag](implementation/report.md),
de [beheeropdracht](../../../../README.md#broncache-aanvullen-of-verversen)
en de [vergelijking van twee codeversies](../../../../README.md#twee-codeversies-vergelijken).

Sinds [09l](../09l-een-broncache/spec.md) delen de app en de beheeropdracht dezelfde
broncache en bewaren beide daarin. Waar deze spec en 09l verschillen, geldt 09l.

## Resultaat

**Kan ik één nieuwe jaarrekening meenemen en de eerdere vergelijking nog
steeds herhalen?**

Na [09f2](../09f2-gedeelde-bronleveringen/spec.md) kan ik buiten de Loop
voor één aangewezen rapporterende onderneming de ontbrekende levering
aanvullen of bewust een nieuwe levering ophalen. Ik zie welke levering is
gebruikt, wanneer de bronnen zijn opgehaald en of er een externe opvraag was.
De overige ondernemingen houden exact dezelfde leveringen.

Dit werkt voor elk aandeel, ook buiten de 20 ondernemingen van #65.
De [oorspronkelijke selectie](../../../../docs/broncache.md) `loop-65`
blijft intact. Het vergelijkingscommando van 09f2 blijft alleen lezen en
kan zelf geen aanvulling of verversing starten. Ik kan in [vergelijk.sh](../../../../scripts/vergelijk.sh)
een lijst met haar verwachte SHA-256 kiezen. Zonder die keuze blijven
`loop-65` en haar oorspronkelijke SHA-256 de standaard.

A1 bewaakt de [centrale opvraag van financiële bronleveringen](../../../../CLAUDE.md#architectuur).
Van de beschermde bestanden veranderden er voor 09f3 twee.

- `scripts/architectuur/regels.toml` benoemt de centrale applicatiefunctie
  en de ingangen voor het ophalen van financiële bronleveringen.
- `scripts/architectuur/controle.py` meldt binnen A1 rechtstreekse aanroepen buiten die functie.

De bescherming blijft van kracht. De voorbeelden en de Loop-configuratie blijven ongewijzigd.

## Eén onderneming per opdracht

De applicatiefunctie [`lever`](../../../../backend/aimm/bronlevering.py)
beslist over hergebruik of ophalen. De aanroeper bepaalt waar de levering wordt gebruikt.

- Verdienkracht bewaart de keuze, de jaarcijfers en de analyses via
  [Jaarcijfers](../../../../backend/aimm/opslag.py) in de database. De bronbestanden
  en het register van leveringen staan in de gedeelde broncache. Na het ophalen roept de
  [applicatie](../../../../backend/aimm/app.py) vanuit `verzamel` de functie
  `werk_bij` aan. Normalisatie kiest de actuele gegevensbasis.
- De beheeropdracht gebruikt [Broncache](../../../../backend/aimm/opslag.py)
  om de gedeelde cache te lezen en aan te vullen. Ook een levering uit
  een andere lijst telt mee. ‘Alleen lokaal’ betekent dat de levering
  buiten de gedeelde cache via Opslag aan de beheeropdracht is meegegeven.
  De opdracht vereist geen databaseverbinding. Zij zet de levering ook in het
  register. De app neemt die alleen over voor een onderneming zonder eigen
  keuze in de database. Een bestaande keuze in Verdienkracht blijft staan.

Vraag ook bij verversen eerst aan Opslag wat beschikbaar is voor het
verzoek (ISIN en noteringscode) en een eventuele bestaande registratie.
Een nieuw aandeel of een geïsoleerde `ISIN:`-sleutel is op zichzelf geen
onzekere koppeling. Vindt Opslag na geslaagde controle geen bruikbare
levering, dan mag de applicatie de identificatie ophalen.
Ophalen raadpleegt de cache niet en Opslag start geen download.

| Opdracht | Gedrag |
|---|---|
| Aanvullen, al aanwezig | Hergebruik de geldige levering. Geen bronverzoeken. |
| Aanvullen, alleen lokaal beschikbaar | Neem de volledige AIMM-levering met de oorspronkelijke ophaaltijden over. Geen bronverzoeken. |
| Aanvullen, bevestigd ontbrekend | Haal uitsluitend de aangewezen onderneming op via de bestaande AIMM-opvraag. |
| Verversen | Haal uitsluitend de aangewezen onderneming opnieuw op. |
| Opslag meldt bij de eerste controle een leesfout, beschadiging of onzekere koppeling | Meld de oorzaak en behoud de vorige keuze. Geen bronverzoeken, ook niet bij verversen. |
| Pas de opgehaalde identificatie blijkt de registratie niet te bevestigen | Stop na de identificatie. Meld de oorzaak en behoud de vorige keuze. Vraag geen jaarstukken meer op. |

Gebruik de [bestaande identificatie](../../../../backend/aimm/normalisatie/__init__.py).
Controleer na identificatie de koppeling met `controleer_koppeling`.
Bij strijd met de registratie stopt de verwerking met een melding.
Blijkt bij aanvullen dat de onderneming al een bruikbare levering heeft,
hergebruik die zonder verdere opvragen.
Twee noteringen van dezelfde bevestigde onderneming kunnen jaarstukken delen.
Bewaar het oorspronkelijke verzoek per levering. Een andere notering, de
leeftijd van een bestand of een open financieel bedrag leidt op zichzelf
nooit tot een opvraag. Een levering voor alleen identificatie volstaat niet.

## A1 bewaakt de ingang, de gedragstest de volgorde

Gebruik het bereik van A1 uit 09f2. Meld directe aanroepen van
`haal_jaarcijfers` en `haal_aanvulling` buiten de centrale applicatiefunctie.
Het zoeken naar een beursnotering valt hierbuiten. Laat A1 geen
uitvoeringsvolgorde of voorwaarden uit de broncode afleiden.

De [gedragstest](../../../../backend/tests/test_bronlevering.py) controleert zonder
netwerk dat de applicatie Opslag vóór de eerste externe opvraag raadpleegt,
ook bij verversen, en alleen ophaalt wanneer dat mag. De proef omvat een
nieuw aandeel en verversen met een `ISIN:`-sleutel. Bij tegenstrijdige
registraties in Opslag telt ze nul opvragen. Blijkt de tegenspraak pas
bij identificatie, dan eindigt de proef na EODHD en GLEIF.

Voor de vergelijking geldt altijd nul externe opvragen, ook bij ontbrekende
invoer. Voer de netwerkloze proef uit 09f2 uit met het gewijzigde script.

## Eén cache voor alle aandelen

Gebruik de [vaste opslag, back-up en controles van 09f2](../09f2-gedeelde-bronleveringen/spec.md#vaste-opslag-en-herstel).
Alleen Opslag leest en
schrijft de [cache](../../../../docs/broncache.md). De app op `main` en de
beheeropdracht bewaren via die API. Een testomgeving leest alleen. Opslag bewaart nieuwe
inhoud onder `bronnen/` en lijsten onder `selecties/` en hergebruikt
identieke inhoud via SHA-256. Een lijst blijft bruikbaar onder beide paden.
De gekozen proef bepaalt welke ondernemingen meedoen.

Publiceer een nieuwe lijst pas als Opslag de volledigheid van de levering,
de ophaaltijden en de SHA-256’s van de bestanden heeft gecontroleerd.
Daarvoor is geen normalisatie van de jaarcijfers nodig.
Een mislukte of onderbroken handeling laat de laatst bruikbare lijst en
alle eerdere proeven leesbaar. Een lopende vergelijking houdt de lijst
waarmee zij begon. Een volgende vergelijking gebruikt de afgesproken lijst
met bijbehorende SHA-256. Een verversing verandert die keuze nooit stilzwijgend.
Beschrijf in de README hoe ik de nieuwe of een eerdere lijst kies.

Publiceer per lijst de bestandscontroles
volgens `selecties/loop-65.sha256`. Houd tijdelijk werk buiten de
gepubliceerde bestanden. Controleer bij herstel de gekozen lijst en alle
bijbehorende bestanden vóór gebruik.

Houd de cache buiten Git, de tijdelijke werkmap en de productiedatabase.
Neem geen sleutels, sessies, persoonlijke aandelenlijst, genormaliseerde
jaarcijfers of analyses op. Laat de actuele keuze in **Verdienkracht** intact.

## Bronproef

Gebruik de echte levering van [Genuine Parts](../../../../docs/onderzoek/bedrijfsresultaat-gpc.md)
uit #65. Laat op een tijdelijke lijst alleen die onderneming weg. Vul
haar via de opslag-API aan uit de cache. Verifieer dat de oorspronkelijke
ophaaltijden en SEC-bijlagen behouden zijn. Speel voor de verversing een
bestaand bronantwoord met een herkenbaar andere ophaaltijd na. Zo is de
wisseling van levering zonder echte download te controleren.

## Acceptatietest eigenaar

1. Controleer in het verslag dat aanvullen uit de vaste set en opnieuw
   aanvullen nul bronverzoeken doen. Bij gericht verversen is alleen Genuine
   Parts opgevraagd. De andere 19 leveringen zijn ongewijzigd.
   Controleer bij één lokaal overgenomen levering dat de ophaaltijden en
   SHA-256’s gelijk zijn aan het origineel en er geen bronverzoek was.
2. Bekijk bij een onderbroken verversing dat de vorige lijst bruikbaar blijft.
   Na een geslaagde verversing kan ik de oorspronkelijke levering nog met
   dezelfde ophaaltijden en bestanden lezen. Bekijk de uitvoer van het
   gewijzigde `vergelijk.sh` tegen dezelfde referentie zonder rekenwijzigingen,
   eerst met de nieuwe lijst en daarna zonder lijstkeuze. Beide tonen de
   juiste lijst en SHA-256, 20 leveringen, nul bronverzoeken en exitstatus 0.
   De standaardproef met `loop-65` toont opnieuw 140 van 140 gelijk.
3. Bekijk de gedragstest en de groene architectuurcontrole in het bouwverslag.
   Op een tijdelijke kopie met een extra aanroep van `haal_jaarcijfers`
   elders in `app.py` meldt A1 de plaats en eindigt de controle met een
   exitstatus ongelijk aan nul.
