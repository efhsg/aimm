# D6 — Model en denktijd kiezen

## Resultaat

Naast de AI-rol kies je per vraag het model en de denktijd, ook midden in een gesprek. De lijst komt van Codex. Je laatste keuze blijft in deze browser staan.
**Wat stuur ik mee?**, elk antwoord en de kopie noemen model en denktijd. Weigert Codex een model, dan zet **Vraag overnemen** je hele vraag, met citaten
en cijfers, in een nieuw bericht. **Opnieuw proberen** noemt vooraf waarmee het gaat.

**Codex bevestigt model en denktijd niet.** Bij elk nieuw antwoord staat daarom *aangevraagd*. Alleen als Codex een omleiding meldt, zie je het andere model.

## Waarom geen bevestiging

| Bericht van Codex 0.180.0 | Wat het zegt | Gebruikt als bevestiging |
|---|---|---|
| Antwoord op `thread/start` | Het standaardmodel, niet dat van de beurt | Nee; wel om het standaardmodel te kennen |
| Antwoord op `thread/resume` | De keuze van de vorige beurt, ook een geweigerd model | Nee. AIMM gebruikte dit eerder; na een wissel zou het verkeerde model bij het antwoord staan. |
| `thread/settings/updated`, alleen experimenteel | Herhaalt de vraag, ook bij `gpt-bestaat-niet`. Blijft weg als een nieuw proces met dezelfde keuze hervat. | Nee. De experimentele stand blijft uit. |
| `model/rerouted` | Welk model in plaats van het gevraagde antwoordt | Ja, voor het model. De denktijd blijft aangevraagd. |

## Waar elke beslissing staat

| Beslissing | Plek |
|---|---|
| Aangeboden modellen, toegestane denktijden, omleiding en weigering | [codex.py](../../../../backend/aimm/duiding/codex.py) |
| Standaarddenktijd `high`, voor scherm en server | [denktijd.md](../../../../duiding/denktijd.md) |
| Wanneer de lijst opnieuw wordt gevraagd | [werkproces.py](../../../../backend/aimm/werkproces.py): elk uur, na een fout elke minuut |
| Wat is gevraagd en wat de dienst meldde | `gevraagd_model`, `gevraagde_denktijd` en `model` in [opslag.py](../../../../backend/aimm/opslag.py) |
| Laatste keuze, vervangende denktijd en de vermelding | [modelkeuze.tsx](../../../../frontend/app/dialoog/modelkeuze.tsx) |

- Het werkproces haalt de lijst op, omdat alleen dat de aanmelding kent. Zonder aanmelding geeft Codex een ingebouwde lijst van twaalf modellen; AIMM toont
  dan de reden en niet die lijst.
- Kent een model je denktijd niet, dan geldt `high`, of anders de hoogste die het wel kent.
- Staat je model niet meer in de lijst, dan kun je pas versturen na een eigen keuze.

## Bewijs

**Echte dienst.** De monitor toetste de duiding-code op 29 december 2026 rond 02:10 met Codex op het abonnement: vijf beurten in één gesprek, elk in een nieuw proces.

| Beurt | Verstuurd, gelijk aan Codex' sessielogboek | Uitkomst |
|---|---|---|
| 1 | `gpt-6.2-sol`, `low` | Antwoord |
| 2, wissel | `gpt-6.3-astra`, `high` | Antwoord; kende beurt 1 nog |
| 3 | Een model dat niet bestaat | Geweigerd met de naam van het model, geen vervangend antwoord |
| 4 | Geen modelkeuze, `medium` | Antwoord; kende beurt 1 nog |
| 5 | `gpt-6.2-sol`, `low` | Antwoord |

De lijst gaf negen modellen, zonder `ultra` en `persistent`. Voor geen beurt bevestigde Codex model of denktijd.

**Scherm.** Echte Codex-software met de nagebootste modeldienst van [proef_dialoog.py](../../../../scripts/proef_dialoog.py), op Shell en Ahold Delhaize. De waarden komen uit het verzoek dat die dienst ontving.

| Handeling | Verstuurd | Vermelding |
|---|---|---|
| Nieuw gesprek, niets gekozen | – | `gpt-6.3-astra (standaard)` en `high` staan klaar |
| Eerste beurt | `gpt-6.2-sol`, `low` | aangevraagd: model gpt-6.2-sol, denktijd low |
| Wissel | `gpt-6.3-astra`, `high` | Idem met de nieuwe keuze, ook in de kopie; het eerste antwoord houdt zijn eigen vermelding |
| Geweigerd model | `gpt-6.2-astra`, `low` | De melding noemt het model; geen antwoord |
| **Opnieuw proberen** daarna | `gpt-6.2-astra`, `low` | Zelfde keuze |
| **Vraag overnemen**, met citaat | `gpt-6-luna`, `low` | Vraag en citaat staan er weer |
| **Vraag overnemen**, met cijfer | `gpt-6.3-astra`, `high` | Het cijfer blijft een verwijzing; een begonnen concept blijft ervoor staan |
| `max`, daarna `gpt-5.5` | – | “gpt-5.5 kent denktijd max niet. Je vraag gaat met high.” |
| Herladen | – | Laatste keuze staat klaar |
| Beurt van vóór deze stap | – | model gpt-6.3-astra · denktijd niet vastgelegd |
| **Opnieuw proberen** op zo'n beurt | standaardmodel, `high` | Vooraf genoemd |
| Geen lijst | `gpt-6-sol`, `medium` | Reden in beeld; versturen met de laatste keuze werkt |

Op 390 en 320 pixels blijven schrijfvlak, keuzes en **Verstuur** in beeld. Met Tab loop je langs AI-rol, model, denktijd en **Verstuur**.
De oude beurten, de ontbrekende lijst en het verdwenen model zijn nagebootst in de testdatabase of het antwoord van de API.

## Herstel na review

| Aanname die niet klopte | Waar zij besliste | Herstel |
|---|---|---|
| Het verzoek naar de modellenlijst lukt altijd (R1-F1) | De foutmelding, de standaard bij versturen, bij **Opnieuw proberen** op een oude beurt en in **Wat stuur ik mee?** | De standaard staat in `duiding/denktijd.md`, dat scherm en server zonder verzoek lezen. Een mislukt verzoek geeft dezelfde melding als een ontbrekende lijst. |
| Een antwoord met HTTP 200 is altijd leesbaar (R2-F1, zelfde aanname als R1-F1, een laag dieper) | `vraag()` in [gegevens.ts](../../../../frontend/app/dialoog/gegevens.ts), en daardoor elke aanroeper: modellenlijst, verzending, actie op een beurt, gesprek, cijferpakket en vastgelegde cijfers | `vraag()` geeft bij een onleesbaar antwoord een fout in plaats van niets. Elke aanroeper gebruikt zijn bestaande foutmelding en terugval. |
| Wat niet in de lijst staat, kan niet worden verstuurd (R1-F2) | Alleen het filter op de lijst; een bewaarde voorkeur of een rechtstreeks verzoek kwam erlangs | `voer_uit` in Duiding weigert `ultra` en `persistent` vóór Codex start, met de reden en zonder vervanging. |

Proef op dezelfde versie, met de echte Codex-software en de nagebootste modeldienst:

| Geval | Uitkomst |
|---|---|
| Geen verbinding, geen eerdere voorkeur | Fout in beeld, *standaardmodel van Codex* en `high`; de vraag is verstuurd |
| HTTP 500, oude beurt | Fout in beeld; **Opnieuw proberen** noemt standaardmodel en `high` en verstuurt `high` |
| Bewaarde voorkeur `ultra` en `persistent`, zonder lijst | Beide beurten mislukken met de reden. De modeldienst ontving niets en Codex kreeg geen enkel bericht, dus ook geen `turn/start`. Zonder lijst kies je dan `high`. |
| Zelfde aanroep zonder denktijd | Bereikt `turn/start` met `high` |
| Afgebroken lijst bij openen, geen voorkeur | Fout in beeld, standaardmodel en `high`; versturen lukt. De lijst komt vanzelf terug. |
| Afgebroken lijst bij vensterfocus, keuze `gpt-6-sol` en `medium` | Fout in beeld, keuze en concept blijven staan; verstuurd met die keuze. Bij de volgende focus is de lijst terug. |
| Antwoord op **Verstuur** afgebroken | AIMM leest het gesprek na en toont de ene verstuurde beurt |
| Ook dat nalezen afgebroken, daarna nogmaals **Verstuur** | “Je vraag staat er nog”; de database houdt één beurt |
| Citaat en cijfer in één geweigerde vraag, **Vraag overnemen**, verstuurd met `gpt-6.2-sol` en `low` | De vraagtekst voor de specialist is gelijk aan de eerste, met citaat, cijfer en herkomst |

De eerste vier gevallen in deze tabel zijn van vóór R2-F1. De afgebroken antwoorden zijn nagebootst met HTTP 200 en een halve JSON-tekst.

## Grenzen

- Een echte omleiding is niet gezien. De verwerking is beproefd met berichten volgens het schema van Codex.
- De lijst kan een uur oud zijn. Trekt Codex in dat uur een model terug, dan volgt de weigering bij het versturen.
- De laatste keuze geldt per browser, niet voor computer en telefoon samen.
- Komt er een nieuwe denktijd bij die hulpagenten inzet, dan moet die in `codex.py` worden uitgesloten. Hulpagenten staan los daarvan uit.
