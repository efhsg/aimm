# Stap 09f2 — Twee codeversies vergelijken op de gedeelde broncache

**Status:** accepted

## Resultaat

**Komt een andere marge door de berekening of is intussen de jaarrekening veranderd?**

Met `sh scripts/vergelijk.sh <startcommit>` zie ik wat twee codeversies
uit precies dezelfde publicaties afleiden. Ik zie per boekjaar welke bedragen
veranderen en waar dat doorwerkt in de analyse. De vergelijking werkt in
een lege werkmap zonder database of toegang tot externe bronnen.

De [gedeelde broncache](/opt/dev/aim/aimm-cache/LEESMIJ.md) is er voor alle
aandelen. Alleen de selectie bepaalt welke ondernemingen en leveringen meedoen.
**Gebruik in deze stap de [selectie van Loop #65](/opt/dev/aim/aimm-cache/selecties/loop-65.json).**
Die bevat de 20 ondernemingen van de
bestaande proef. Nieuwe aandelen in de cache veranderen deze proef niet.
Aanvullen en verversen horen bij 09f3. De financiële regels en de actuele
gegevens in **Mijn aandelen** en **Verdienkracht** blijven gelijk.

Breid A1 uit voor de [modulegrens van Opslag](../../../../CLAUDE.md#architectuur).
Wijzig hiervoor in deze stap uitsluitend de volgende drie beschermde bestanden.

- `scripts/architectuur.sh` geeft ook de Python-scripts direct onder `scripts/`
  van de gecontroleerde map mee, waaronder `scripts/vergelijk.py`.
- `scripts/architectuur/regels.toml` benoemt Opslag en de herkenbare verwijzingen naar de cache.
- `scripts/architectuur/controle.py` meldt met A1 directe cachetoegang buiten Opslag.

De bescherming blijft van kracht. De voorbeelden en de Loop-configuratie blijven ongewijzigd.

## Lokale opslag leest de cache

**[Lokale opslag](../../../../backend/aimm/opslag.py#L49) is de enige
AIMM-module die de cache leest.** Via haar publieke API levert zij de
gevraagde [Levering](../../../../backend/aimm/brondata.py#L25) zonder database.
Hergebruik de bestaande bestandscontrole en opbouw van een
[opgeslagen levering](../../../../backend/aimm/opslag.py#L298).

Opslag leest de lijst, controleert vóór het rekenen de afgesproken SHA-256
en de aanwezigheid van de vereiste leveringen en controleert elk bestand
bij het lezen. Per levering blijven onderneming, oorspronkelijk verzoek
met ISIN en noteringscode, bronnamen, ophaaltijden en alle bijlagen behouden.
Een lokaal volgnummer bewijst de identiteit van een levering niet.

## A1 bewaakt de toegang tot de cache

Behoud de [bestaande importgrenzen](../../../../scripts/architectuur/controle.py#L123).
Gebruik voor de uitbreiding de bestaande Python-parser. Meld in `backend/aimm/`
en `scripts/*.py` buiten Opslag de volgende directe overtredingen.

- Een letterlijk cachepad of een kenmerkend deel van de indeling, zoals
  `aimm-cache` of `selecties/`, in uitvoerbare code.
- Rechtstreeks gebruik van een private opslagfunctie, bijvoorbeeld
  `from aimm.opslag import _lees` of `opslag._bewaar(...)`.

Algemene bestandsfuncties, het losse woord `bronnen`, commentaar en
docstrings zijn geen overtreding. Laat de review indirecte omwegen en
de overdracht door het startscript beoordelen. A1 hoeft geen dynamisch
samengestelde paden te reconstrueren. Alleen A1 krijgt de extra scripts
als invoer. Het [schone voorbeeld](../../../../scripts/architectuur/voorbeelden/schoon)
zonder scripts blijft geldig.

## De vergelijking gebruikt uitsluitend opgeslagen leveringen

- De [startopdracht](../../../../scripts/vergelijk.sh) maakt de set alleen-lezen
  beschikbaar aan de huidige Opslag. Alleen die leest en controleert de
  cachebestanden. Haar publieke API levert de geselecteerde leveringen
  en vervangt de [vaste proefset en SQL-selectie](../../../../scripts/vergelijk.py#L24).
- Beide codeversies verwerken onafhankelijk dezelfde gecontroleerde invoer
  als hun eigen `Levering`, zonder netwerk, databaseverbinding of toegang
  tot de web-API. De startcommit heeft geen cache-API nodig. Normalisatie en analyse
  kennen de cache niet. Ophalen komt in deze proef niet aan bod.
- Ontbreekt invoer of wijst opslag die af, dan stopt de vergelijking met
  een fout. De bouwer start geen ophaalscript, vult geen database en wacht
  niet op aanvulling.
- Gebruik de [bestaande vergelijking](../../../../scripts/vergelijk.py#L50) van
  identificatie, model, bronkeuze, bijlagen, jaarcijfers en analyse. Ook
  een wijziging in de gevraagde bronnen is een verschil. Meld per onderneming
  de voortgang. Vermeld per levering een kenmerk dat haar in de lijst
  identificeert.
  Vermeld beide codeversies inclusief lokale wijzigingen,
  de SHA-256 van de gebruikte lijst, het aantal verwerkte leveringen,
  de uitkomst, de rekentijd en de exitstatus.
  Hergebruik dat bewijs binnen de Loop zolang invoer, rekenwerk en
  vergelijkingscode gelijk blijven.
- Leg in de README vast hoe de opdracht op de ontwikkelhost en in de Loop
  dezelfde set vindt. Als een opdracht de vergelijking verlangt, controleert
  de reviewer de uitvoer van deze opdracht op de afgesproken selectie en
  codeversies. Ontbreekt dit bewijs, dan blijft de vergelijking onbewezen.
  Andere controles die wel mogelijk zijn gaan door. Een gewone bouwstap
  krijgt geen verplichte vergelijking.

| Uitkomst | Wanneer? |
|---|---|
| **Alles gelijk** | Beide versies verwerken alle vereiste leveringen van de selectie succesvol. Alle uitkomsten zijn identiek, inclusief open bedragen, redenen, herkomst en versienummers. Alleen dan is de exitstatus 0. |
| **Verschil** | Dezelfde invoer geeft een andere uitkomst. Toon voor jaarcijfers en analyse de oude en nieuwe waarde per levering, boekjaar en veld. |
| **Ontbreekt** | De set is onbereikbaar of een vereiste levering ontbreekt. Meld direct wat ontbreekt. |
| **Ongeldig** | De invoer wijkt af, een bestand is beschadigd of verwerking faalt. Meld de getroffen levering en waar van toepassing de versie. Twee identieke verwerkingsfouten blijven fouten. |

Behoud bruikbare deeluitkomsten. Een bedrag dat om dezelfde financiële reden
open blijft, kan gelijk zijn. Bij Tryg bevat #65 wel het ESEF-register en
geen jaarverslag. Gelijkheid bewijst daar niets over de berekening van het
bedrijfsresultaat.

## Vaste opslag en herstel

In [Loop #65](http://localhost:8503/template-chain-run/detail?id=660&p=36)
zat ruim 78 minuten tussen de eerste en laatste ophaaltijd. De oorspronkelijke
lijst staat nu in `selecties/loop-65.json`. De 455 verwijzingen wijzen naar
450 unieke bestanden onder `bronnen/<eerste twee tekens>/<SHA-256>`. De SHA-256 van de
lijst van #65 is `6ff48256e093c5b4eb25339391db2c4c37bacb023ad436536857ff88615cbdcd`.
De aantallen beschrijven deze kopie en zijn geen nieuwe bedrijfsregels.

De cache staat buiten alle Git-werkmappen. De ontwikkelhost en de
PromptManager-runner lezen dezelfde bestanden via twee paden.

| Omgeving | Gedeelde cache |
|---|---|
| Ontwikkelhost | `/opt/dev/aim/aimm-cache/` |
| PromptManager-runner | `/projects/aim/aimm-cache/` |

Het startscript bepaalt in beide omgevingen als enige de locatie van de
set. Maak geen blijvende kopie per werkmap. Docker ziet
de paden van de runner niet vanzelf. Via standaardinvoer kon een AIMM-container
zonder netwerk de lijst, een Shell-bron en de SEC-rekenrelaties van Genuine
Parts lezen en verifiëren.

De dagelijkse back-up bewaart de eerste 450 bestanden in een vast archief
en neemt de lijsten en latere bestanden afzonderlijk mee. Zie de
[herstelinstructies](/opt/dev/aim/aimm-cache/LEESMIJ.md#herstel-op-de-ontwikkelhost).
Controleer vanuit de cache met `sha256sum --check --quiet selecties/loop-65.sha256`.
De vergelijking leest nooit uit de back-up. Verwijs in de README naar het herstel.

## Bronproef

Gebruik vanuit de normale Loop-omgeving een nieuwe, lege werkmap.
Vergelijk met de startcommit van 09f2 op de set van #65. Het
[bouwverslag van 09f1](../09f1-strategieen-bedrijfsresultaat/implementation/report.md#bronproeven-over-2025-genormaliseerd-en-geanalyseerd-uit-de-opgeslagen-leveringen)
geeft de referentie voor de rekenregels van vóór 09g. Controleer in
diezelfde proef twee uitkomsten over 2025.

- [Shell, ESEF](https://filings.xbrl.org/21380068P1DRHMJ8KU70/2025-12-31/ESEF/NL/0/shel-2025-12-31-en.json)
  heeft 266.886 miljoen USD omzet uit feit f-1. Het bedrijfsresultaat
  blijft bij deze rekenregels open met de reden over gemengde baten.
- [Genuine Parts, SEC](https://www.sec.gov/Archives/edgar/data/40987/000004098726000003/R5.htm)
  geeft in duizenden USD 8.940.698 − 7.980.047 = 960.651. De
  [tegenproef](../../../../docs/onderzoek/bedrijfsresultaat-gpc.md)
  geeft 52.168 − (−908.483) = 960.651.

## Acceptatietest eigenaar

1. Controleer in het bouwverslag beide bedragen over 2025 en de reden
   waarom het bedrijfsresultaat van Shell open blijft. Toon ze uit de
   rekenuitvoer van dezelfde vergelijking, met de bijbehorende codeversie
   en de SHA-256 van de gebruikte lijst. Een uittreksel volstaat.
   De vergelijking zonder netwerk en zonder werkmapdatabase geeft 20
   ondernemingen, 140 gelijke onderdelen, nul bronverzoeken en exitstatus 0.
   De productiecode en het schone voorbeeld slagen voor A1–A5.
2. Bekijk twee gerichte tegenproeven. Een beschadigd bestand op een
   tijdelijke kopie geeft **ongeldig** zonder download. Toon bij één
   onderneming een bekend verschil tussen twee echte codeversies, bijvoorbeeld
   de toegevoegde [herkomst bij Genuine Parts in 09e](../09e-herkomst/implementation/report.md#uitkomst-in-het-kort)
   ten opzichte van `9abeda2`. Hiervoor volstaat een gerichte proef.
   Beide geven een exitstatus ongelijk aan nul. Hergebruik het bewijs uit
   09f1 voor zover de foutafhandeling ongewijzigd blijft.
3. Bekijk in het bouwverslag de A1-proef op een tijdelijke kopie.
   Een directe lezing via een letterlijk cachepad in `scripts/vergelijk.py`
   en een aanroep van `opslag._bewaar` in `app.py` leveren beide een A1-melding
   op. De controle eindigt met een exitstatus ongelijk aan nul.
