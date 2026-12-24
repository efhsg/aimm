# D4 — Geïntegreerde dialoog: bouwrapport

## Resultaat

Bij een aandeel open ik met **Dialoog** of **Bespreek deze kaart** een gesprek naast de cijfers. Ik kies een van de vijf
rollen, zie vooraf wat meegaat, lees het antwoord terwijl het binnenkomt en open per antwoord de vastgelegde cijfers met
hun herkomst. Het gesprek blijft bestaan na herladen, uitval en nieuwe cijfers.

Alle stappen zijn doorlopen met de testdienst. **Met Codex op het abonnement is nog niets gezien**: het eigen volume van
deze worktree heeft geen aanmelding.

## Waar elke beslissing staat

| Beslissing | Plaats |
|---|---|
| Opdracht, rol, regels en tegenvraag; uitvoering met Codex | `backend/aimm/duiding`, teksten in `duiding/dialoog.md` |
| Gesprekken, beurten en gebruikte cijfers bewaren | `Gesprekken` in `backend/aimm/opslag.py` |
| Routes, controle van de basis bij verzenden, voortgang | `backend/aimm/dialoog.py` |
| Beurten uitvoeren, los van de webserver | `backend/aimm/werkproces.py`, dienst `duiding` in Compose |
| Cijferpakket, één definitie voor kopiëren en gesprek | `pakkettekst` in `frontend/app/cijferpakket.tsx` |
| Paneel, editor en vastgelegde cijfers | `frontend/app/dialoog` |

CLAUDE.md, roadmap en dialoogontwerp wijzen Duiding aan als zesde module. Normalisatie en Analyse zijn ongewijzigd.

## Gezien met de testdienst

De testdienst (`scripts/proef_dialoog.sh`) vervangt alleen het model. De Codex-software, de database en de cijfers van
Ahold Delhaize zijn echt. Uitgevoerd via het scherm in de testomgeving van deze worktree.

| Stap | Uitkomst |
|---|---|
| 1 | Vóór verzending staan 2.246 → 2.264 (+0,8%) en 2,17 → 2,50 (+15,2%) in de opdracht. Openen en bekijken deden geen modelaanroep. |
| 2 | **Gebruikte cijfers** toont de groeikaart eerst, met herkomst per bedrag. De tienjaarskaart werd geweigerd met de reden. **Toon cijfers** zette het scherm op vijf jaar; daarna kwam de aandelenkaart erbij. |
| 3 | Na herladen tijdens het antwoord: één vervolgbeurt, het antwoord één keer, geen nieuw verzoek. Het eerste antwoord hield zijn rol. |
| 4 | Na sluiten, heropenen en stoppen bleef het deelantwoord staan als **Gestopt**. |
| 5 | De oude levering en haar uitkomsten waren weg uit de proefdatabase. Op de oude basis gingen 2.264 en 2,50 mee. Na overstappen gingen 2.444 en 2,90 mee, met de instructie over historie. Antwoord 1 toonde daarna nog 2.246, 2.264, 2,17 en 2,50. Antwoord 2 toonde ≈ 1.035,0 en ≈ 905,6 met berekening, voorbehoud en herkomst. |

Ook gezien:

- Dubbel verzenden gaf één beurt. Twee vensters tegelijk gaven één beurt en in het andere venster de reden.
- Uitval van het werkproces gaf **Onderbroken**. Een nieuwe poging startte alleen via **Opnieuw proberen** (beproefd na Gestopt).
- Een tegenvraag stond in de lijst als **Wacht op jou**. Het antwoord noemt de vraag waarbij het hoort.
- Zonder aanmelding stond de oorzaak bij de vraag. Na verlies van de sessie bleef de historie leesbaar, met **Nieuw gesprek**.
- Een antwoord dat 42 seconden stilviel, bleef **Bezig**.
- Op 390 px opent het gesprek groot. Het concept bleef staan na **Toon cijfers** en na wisselen van tabblad.
- De voorvertoning was gelijk aan de bewaarde modelinvoer en aan wat de testdienst ontving. Het model kreeg alleen
  `message_user` als gereedschap, dus geen shell, bestanden of web.
- De tekst van **Cijferpakket bekijken** is voor vijf en tien jaar gelijk aan die van vóór deze wijziging.

`scripts/check.sh` (314 tests en frontendtypes) en `scripts/architectuur.sh` slagen op de eindversie. Er is geen automatische test
toegevoegd: de proef hierboven is herhaalbaar met de opdrachten in de README, sectie De dialoog.

## Herstel na review 1

**De aanname die niet klopte:** “wat nu in de database staat, is wat ik op het scherm bespreek”. Zij besliste bij het begin
van een gesprek, bij overstappen, bij het toevoegen van een kaart, bij de voorvertoning en bij verzenden. Nu begint een
gesprek bij het scherm: de kaart, haar grafiekperiode, de versie van beide uitkomsten en de waarschuwingen.

| Bevinding | Herstel | Gezien in de proef met Ahold Delhaize |
|---|---|---|
| F1 | De dienst `duiding` heeft `CODEX_HOME=/data/codex`; `compose exec` erft dat. | `codex login` met een nepsleutel schreef naar het volume van het werkproces, niet naar de thuismap. Daarna uitgelogd. |
| F2 | Het scherm meldt zijn versies. De server legt alleen vast als die gelijk zijn aan wat is opgeslagen. | Het scherm stond op 2.264, de opslag op 2.444: geen verzending, met **Scherm bijwerken**. Daarna 2.444 op scherm en in opdracht. |
| F3 | De basis wordt bij het begin of de overstap eenmaal vastgelegd. Voorvertoning en verzending wijzen haar aan met een kenmerk. | Verversing tijdens de voorvertoning en herladen: de opdracht bleef letterlijk gelijk en het antwoord kreeg 2.264. Pas de overstap gaf 2.444, met de historie-instructie. |
| F4 | Waarschuwingen horen bij de basis en staan in pakket en bewijs. Lezen van dezelfde prijs wist ze niet meer. | Een mislukte koersopvraag stond in de opdracht, na wisselen van tabblad nog op het scherm en bij **Gebruikte cijfers**. |
| F5 | Een gesprek roept `werk_bij` niet meer aan. | Zie R2-F1 hieronder; de proef van toen gebruikte geen echt verouderde uitkomst. |
| F6 | De pagina bewaart de grafiekperiode; de gekozen kaart draagt haar mee. | De opdracht noemt “Koersverloop, 10 jaar”. Het bewijs opent op tien jaar met +85,6% zonder dividend. |
| F7 | Vanuit een gesprek toont Prijs de opgeslagen koers, met **Koers bijwerken** als eigen keuze. | **Toon cijfers** gaf geen verversingsverzoek, de knop gaf er één. |
| F8 | De server zoekt alleen de gevraagde basis en leest eerdere niet. | Bij een beschadigde basis stond de reden erbij. Overstappen en een nieuw antwoord lukten; het oude bewijs bleef herkenbaar onleesbaar. |

De mislukte koersopvraag is in de browser nagebootst op een echt antwoord. De andere omstandigheden zijn echt gemaakt in de
proefdatabase. Gesprekken die vóór dit herstel in deze proefdatabase zijn gemaakt, missen de waarschuwingen. Bevatten ze
ook een prijs, dan melden ze dat hun cijfers niet te lezen zijn. Buiten deze worktree bestaan zulke gesprekken niet.

## Herstel na review 2

**R2-F1 · De aanname:** “het scherm opnieuw lezen is hetzelfde als de pagina openen”. Openen mag verouderd werk inhalen en
bij ontbreken ophalen; een gesprek niet. Het eerdere herstel haalde dat weg bij de basis en de opdracht, niet bij **Scherm
bijwerken**. Die knop gebruikt nu `GET …/verdienkracht`, die alleen opgeslagen uitkomsten met hun meldingen leest. De prijs
werd daar al gelezen zonder bijwerken. De dialoog doet nu geen enkel verzoek meer dat cijfers opvraagt of berekent.

**R2-F2 · De aanname:** “gelijke bedragen betekent gelijke cijfers”. De versie sloot de stand van het jaarverslag bewust uit.
Zij omvat nu de uitkomst zoals het scherm haar toont. Een prijskaart vergelijkt ook de jaarcijfers met hun waarschuwingen,
want daar rust de prijs op. De keuzeregel noemt “Waarschijnlijk is er een nieuw jaarverslag” naast de peildatums.

| Proef met Ahold Delhaize | Uitkomst |
|---|---|
| Versieconflict met een uitkomst die Analyse verouderd noemt, daarna **Scherm bijwerken** | Scherm en opdracht tonen de opgeslagen 2.264. Geen POST voor Verdienkracht of Prijs. Alle tabellen met leveringen, uitkomsten, prijzen en opvragen bleven gelijk. |
| Hetzelfde zonder opgeslagen uitkomst en zonder eerdere opvraag | De reden staat er, verzenden blijft uit. Geen POST, geen nieuwe opvraag, geen gewijzigde tabel. |
| Publicatietermijn verstreken bij een bestaand gesprek | Op Verdienkracht en Prijs staat het verschil met **Overstappen**. Een prijskaart wordt geweigerd. De oude basis blijft meegaan. Na overstappen bevat de opdracht de waarschuwing en de historie-instructie, met dezelfde bedragen. |
| Publicatietermijn verstreken terwijl het scherm openstond | Een nieuw gesprek stopt met uitleg. **Scherm bijwerken** toont de waarschuwing. |

Het verstrijken is nagebootst door in de draaiende proefcontainer de datum voor het jaarverslag 150 dagen vooruit te zetten.
Die container is daarna opnieuw gemaakt. Bij de tweede proef bleek dat een prijs zonder passende jaarcijfers een leeg pakket
bruikbaar kon laten lijken. Zo'n prijs telt nu niet meer mee.

## Open en risico's

1. **Proef met Codex (R2-F3, eerder R1-F9).** Meld aan met `sh scripts/compose.sh exec duiding codex login --device-auth` en stel de vragen uit
   stap 1, 3 en 4 in één gesprek. Of de rollen zich aan bedragen, voorbehoud en vaste vorm houden, blijkt pas dan.
2. **Architectuurregel.** `scripts/architectuur/regels.toml` is beschermd en kent Duiding nog niet. Eenvoudigste herstel:
   zet `aimm.duiding` bij `onafhankelijk` en `aimm.dialoog` en `aimm.werkproces` bij `applicatie`. Een kopie met die
   regels gaf geen schendingen.
3. **Eén beurt tegelijk.** Alle gesprekken delen één Codex-aanmelding. Een tweede gesprek wacht zichtbaar op het eerste.
4. **Versie van Codex.** Die staat vast op 0.180.0, omdat een nieuwe versie ander gereedschap kan aanzetten. De README
   beschrijft de controle bij een nieuwe versie.
5. **Oude vorm.** Leest een latere AIMM-versie vastgelegde cijfers niet meer, dan staat de reden erbij en blijft de
   modelinvoer als tekst beschikbaar.
6. **Concepten.** Een begonnen gesprek zonder verzending laat zijn vastgelegde cijfers in de database staan, eenmaal per
   inhoud. Opruimen kan later als dat merkbaar wordt.

Verwijderd: `backend/aimm/ophalen/ai.py`, een ongebruikte koppeling met een los `codex exec`-verzoek die Duiding vervangt.
Het Codex-volume hangt nu aan het werkproces en niet meer aan de API.
