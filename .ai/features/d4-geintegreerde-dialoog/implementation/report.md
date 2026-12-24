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

## Open en risico's

1. **Proef met Codex.** Meld aan met `sh scripts/compose.sh exec duiding codex login --device-auth` en stel de vragen uit
   stap 1, 3 en 4 in één gesprek. Of de rollen zich aan bedragen, voorbehoud en vaste vorm houden, blijkt pas dan.
2. **Architectuurregel.** `scripts/architectuur/regels.toml` is beschermd en kent Duiding nog niet. Eenvoudigste herstel:
   zet `aimm.duiding` bij `onafhankelijk` en `aimm.dialoog` en `aimm.werkproces` bij `applicatie`. Een kopie met die
   regels gaf geen schendingen.
3. **Eén beurt tegelijk.** Alle gesprekken delen één Codex-aanmelding. Een tweede gesprek wacht zichtbaar op het eerste.
4. **Versie van Codex.** Die staat vast op 0.180.0, omdat een nieuwe versie ander gereedschap kan aanzetten. De README
   beschrijft de controle bij een nieuwe versie.
5. **Oude vorm.** Leest een latere AIMM-versie vastgelegde cijfers niet meer, dan staat de reden erbij en blijft de
   modelinvoer als tekst beschikbaar.

Verwijderd: `backend/aimm/ophalen/ai.py`, een ongebruikte koppeling met een los `codex exec`-verzoek die Duiding vervangt.
Het Codex-volume hangt nu aan het werkproces en niet meer aan de API.
