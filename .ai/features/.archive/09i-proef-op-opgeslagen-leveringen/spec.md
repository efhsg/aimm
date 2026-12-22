# Stap 09i — Proef op opgeslagen leveringen

**Status:** accepted

## Resultaat

**Krijg ik een nieuwe stap sneller op mijn scherm, zonder dat een fout in het
opslaan pas bij de acceptatie opvalt?**

Ik zie een stap pas als de Loop klaar is. In [AIMM #79](http://localhost:8503/template-chain-run/detail?id=674&p=36)
duurde dat 110 minuten. Ongeveer 45 minuten daarvan kwamen door één fout: de
jaarcijfers van 6 van de 20 ondernemingen konden niet worden opgeslagen.
De fout zat er vanaf de eerste bouw in. Pas de acceptatietest van ronde 3 vond haar.
Daarnaast haalde elke acceptatietest de jaarrekeningen opnieuw live op.

Na deze stap merkt de Loop zo'n fout direct na de bouw. Elke stap van de Loop
leest de gedeelde broncache rechtstreeks, alleen-lezen, zonder kopie. De
acceptatietest slaat de jaarcijfers en analyse-uitkomsten op en toont ze via
de gewone route. Mijn cijfers en conclusies veranderen niet.

### 1. Elke bouw controleert de JSON voor Opslag — hoogste prioriteit

Na elke bouw verwerkt een servercontrole alle leveringen van de standaardlijst
`loop-65` met de code van de werkmap. De controle normaliseert en analyseert
elke levering en zet zowel de jaarcijfers als de analyse-uitkomst om naar geldige
JSON voor [Opslag](../../../../backend/aimm/opslag.py#L630), zonder waarden stilzwijgend
in tekst te veranderen. Maak ook in de [roadmap](../../../../docs/roadmap.md) bij
09i het onderscheid duidelijk tussen de JSON-controle voor alle 20 leveringen
en het schrijven in de database voor de gekozen ondernemingen in punt 2.

- **Rood:** het lezen, verwerken of omzetten naar JSON mislukt. De uitvoer
  noemt per levering de notering, de fout en het pad naar de waarde.
- **Groen:** alle leveringen zijn verwerkt, ook als bedragen veranderen. Of een
  verandering klopt, blijft een vraag voor de review en de bronproef.
- De controle haalt niets op en gebruikt geen database. Zoals
  [de vergelijking](../../../../README.md#twee-codeversies-vergelijken) leest zij de lijst via Opslag,
  uit de alleen-lezen gekoppelde cache van punt 2.
- De controle duurt ongeveer een minuut.

De Loop draait haar naast `scripts/check.sh` en `scripts/architectuur.sh`.
Voeg daarvoor in deze stap één opdracht toe aan `check_commands` in
[`.ai/loop.json`](../../../loop.json). De beschermde bestanden blijven ongewijzigd.

### 2. Elke stap leest de gedeelde broncache, zonder kopie — hoge prioriteit

Een verse testomgeving heeft een lege database en een leeg volume `bronnen`.
Verdienkracht vindt in Opslag dus niets en haalt elke onderneming live op.
[De vergelijking](../../../../README.md#twee-codeversies-vergelijken) stuurt bij elke
start alle 4,4 GB van de [gedeelde broncache](../../../../scripts/cachemap.sh) via stdin
naar een container.

Sinds 22 december kunnen containers van de testengine de cache alleen-lezen koppelen
(zie de bronproef). Na deze stap koppelt elke container die de cache nodig heeft haar
zo: de testomgeving van bouwer, review en acceptatie, de controle uit punt 1 en de
vergelijking. Niemand kopieert de cache, ook niet naar het volume `bronnen`.
Een omgeving buiten een worktree, zoals die van de belegger, koppelt de cache niet.

Voor alle koppelingen bepaalt `scripts/cachemap.sh` het pad op de host van de
testengine (`/opt/dev/aim/aimm-cache`). De Loop-runner ziet dezelfde map als
`/projects/aim/aimm-cache`. Met `AIMM_CACHE` moet de engine de gekozen map
kunnen koppelen. Lukt dat niet, stop dan met de reden zonder terug te vallen
op de standaardcache. Werk de uitleg over koppelen, vergelijken en cachebeheer
in de README bij.

In zijn eigen testomgeving kan elke stap gekozen ondernemingen uit de
standaardlijst klaarzetten. Het klaarzetten zet het aandeel van het oorspronkelijke
verzoek zonder Zoeken in de aandelenlijst. ISIN en noteringscode komen uit het
verzoek. Normalisatie levert naam en noteringsvaluta voor die notering uit het
EODHD-bestand van de levering. De applicatie koppelt het aandeel aan de
onderneming van de levering na dezelfde [identificatie en koppelingscontrole](../../../../backend/aimm/bronlevering.py#L46)
als bij live ophalen. Opslag legt de levering vast met haar bronbestanden uit de
gekoppelde cache en [`werk_bij`](../../../../backend/aimm/app.py#L165) normaliseert,
analyseert en kiest de actuele levering. Hoe Opslag naar die bestanden verwijst
zonder ze te kopiëren, beslist de bouwer.

- Daarna toont Verdienkracht deze ondernemingen zonder dat AIMM een bron raadpleegt.
- Vanaf de normalisatie volgt de nieuwe code dezelfde route als na het ophalen.
  Een fout zoals die in #79 wordt bij het klaarzetten zichtbaar.
- Een levering behoudt haar oorspronkelijke verzoek, bronbestanden en ophaaltijden.
- Bij een ontbrekend of beschadigd bestand stopt het klaarzetten met de reden.
  Het klaarzetten haalt dan niets op.

Klaarzetten toetst het bewaren en teruglezen van lokale bronbestanden niet.
Raakt een wijziging die stappen, het ophalen of de identificatie, haal dan
één onderneming live op en vermeld de duur in het verslag.

### 3. Geen schermproef meer langs de opslag heen

[Schermproef zonder ophalen](../../../../README.md#schermproef-zonder-ophalen) geeft
de browser een vooraf berekende analyse. Daardoor viel het opslaan buiten elke
proef. Vervang die werkwijze in de README door het klaarzetten uit punt 2.

## Bronproef

Meetwaarden uit #79, op de ontwikkelhost.

| Gegeven | Waarde |
|---|---|
| Fout in de eerste bouw [`1c41db9`](../06a-kas-na-leases/implementation/report.md#vierde-herstel) | `herkomst["overige_ontvangsten"]["termen"]` bevat het XBRL-gewicht als `Decimal` |
| Waarom de controles groen bleven | `check.sh` en `architectuur.sh` slaan geen levering op. `scripts/vergelijk.py` zette elke `Decimal` met `default=str` om naar tekst. |
| Strenge proef op `816c4b2` | 6 van de 20 leveringen falen: Shell, Ahold, Apple, Alphabet, Nike en Genuine Parts. Pad: `jaren > kas > herkomst > overige_ontvangsten > feiten > teken`. |
| Strenge proef op `5ce4a1b` | 20 van de 20 slagen |
| Duur van de strenge proef | 49 tot 53 seconden, in 4 of 7 parallelle delen |
| Live ophalen, eerste acceptatietest | ING en NN vanaf 22:25. Nike stopte op een interne fout. De test duurde 21 minuten. |
| Live ophalen, tweede acceptatietest | Ahold, Shell en Nike vanaf 22:56. De wachtlus van de agent meldde ze pas rond 23:07 klaar. |
| Omvang in `loop-65` | Ahold 366 MB, Shell 526 MB, Nike 66 MB, ING 291 MB, NN 108 MB. Alle 20 leveringen samen 4,4 GB in 450 bestanden. |
| Alleen-lezen koppelen, 22 december | De testengine draait rootless als `pma-docker`; de appgebruiker `aimm` (uid 1000) is op de host uid 166535. Na Erwins akkoord hebben beide via ACL `--x` op `/opt/dev` en `/opt/dev/aim` en `r-X`, ook als standaard, op `/opt/dev/aim/aimm-cache`. `docker run -v /opt/dev/aim/aimm-cache:/cache:ro` met het api-image leest als `aimm` de lijsten en bronbestanden; schrijven geeft `Read-only file system`. Vóór de ACL's faalde de koppeling met `permission denied`. |

De koppelproef op de host bewijst nog geen start vanuit de Loop-runner.
Gebruik daarvoor de bouwcontrole uit acceptatiestap 1.

`5ce4a1b` maakte `scripts/vergelijk.py` al streng. De vergelijking draait echter alleen
als iemand haar start, en ze geeft ook rood als bedragen bedoeld veranderen.
Daarom volstaat ze niet als vaste controle.

## Afbakening

De [architectuur](../../../../CLAUDE.md#architectuur) blijft leidend. Alleen Opslag
leest de broncache. De applicatie coördineert het klaarzetten en start geen ophalen.
Klaarzetten mag alleen in de eigen testomgeving van een worktree. In de
[hoofdmap](../../../../scripts/setup-env.sh#L24) stopt de opdracht zonder Compose aan te roepen.
Dat geldt ook als `COMPOSE_PROJECT_NAME` in de [lokale `.env`](../../../../scripts/compose.sh)
ontbreekt, leeg is of [`aimm`](../../../../compose.yaml#L3) is.
Zonder gekoppelde cache weigert de applicatie het klaarzetten vóór de eerste schrijfactie.
De database van de belegger krijgt nooit leveringen uit een proefselectie.
De lijst `loop-65` en de cache blijven ongewijzigd; geen container koppelt de cache
schrijfbaar.

Deze stap wijzigt geen berekening, koppeltabel of weergave. Een vast script voor de
schermproef en het inkorten van de reviewrondes vallen erbuiten.

## Acceptatietest eigenaar

1. Laat de bouwer de nieuwe controle draaien in een werkmap met `backend/aimm`
   van `816c4b2`. Ze is rood en noemt de zes ondernemingen uit de bronproef met
   hun pad. Vanuit de Loop-runner leest de nieuwe bouw alle 20 leveringen
   via de alleen-lezen koppeling en is de controle groen binnen ongeveer een minuut.
   Controleer dat de roadmap de groene uitslag voor alle 20 leveringen
   beschrijft als bewijs van geldige JSON.
2. Laat de bouwer Ahold, Shell en Nike klaarzetten in een verse testomgeving
   waarin de API vanaf het begin geen externe bron kan bereiken. Beperk die
   afsluiting tot deze proef. Andere omgevingen behouden hun brontoegang. Open vanuit
   de aandelenlijst voor elk aandeel Verdienkracht. De cijfers en conclusies
   over vijf jaar komen overeen met de rekenuitvoer van `main` op precies
   dezelfde leveringen (`AIMM_REKENUITVOER=1 sh scripts/vergelijk.sh main`
   met de standaardlijst `loop-65` en haar oorspronkelijke SHA-256).
3. Controleer dat het volume `bronnen` van die testomgeving na het klaarzetten
   geen kopieën van hun bronbestanden bevat. Verwijzingen mogen wel.
   Controleer dat klaarzetten in de hoofdmap en in een worktree met projectnaam
   `aimm`, een lege of een ontbrekende projectnaam stopt zonder Compose aan te roepen.
   De Compose-configuratie van de hoofdmap koppelt geen cache. Zonder die koppeling
   weigert de applicatie in de testomgeving ook het klaarzetten en blijft de database ongewijzigd.
   Controleer dat de README beide cachepaden en de beperking van `AIMM_CACHE`
   beschrijft en dat de bouwcontrole en de vergelijking de cache koppelen
   in plaats van via stdin te sturen.
