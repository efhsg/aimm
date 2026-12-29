# Meer dan één plek beslist of een prijs nog bij de gegevens past

## Symptoom

Afwijking van de [Architectuur](../../../CLAUDE.md#architectuur), vastgesteld in de architectuuraudit
van 29 december 2026 op `main` (`7034c71`) en daarna nagelezen in de code. Er is geen fout bedrag
gevonden en niets afwijkends op het scherm gezien.

De afspraak: "Eén eigenaar per beslissing. Wijzig een regel alleen bij de module die erover beslist."

De beslissing is: **rust deze opgeslagen uitkomst van Prijs nog op de jaarcijfers en de prijsgegevens
van nu?** Analyse is de eigenaar. Zij bewaart bij elke uitkomst waarop die rust en vergelijkt dat in
`prijs_verouderd` ([analyse/prijs.py](../../../backend/aimm/analyse/prijs.py), `verouderd` en `_herkomst`).

Zes andere plekken nemen dezelfde beslissing opnieuw, elk op een deel van die herkomst:

| Plek | Wat zij zelf vergelijkt |
|---|---|
| `lees_gespreksbasis` in [app.py](../../../backend/aimm/app.py) | `prijs["basis"]["jaarcijfers"]` met het ophaalmoment van Verdienkracht |
| de waarderingsroute in `app.py` | dezelfde vergelijking, opnieuw uitgeschreven |
| `_bijgewerkte_prijskern` in `app.py` | het ophaalmoment van de koers in de uitkomst met dat van het koersbestand |
| `_werk_prijs_bij` in `app.py` | dezelfde vergelijking van de koers |
| `passend` in [prijs.tsx](../../../frontend/app/prijs.tsx) | `basis.jaarcijfers` met het ophaalmoment van de jaarcijfers |
| [cijferpakket.tsx](../../../frontend/app/cijferpakket.tsx) | gebruikt `passend` voor het pakket van de dialoog |

Daarnaast herhaalt `_bijgewerkte_prijskern` de voorwaarden waaronder `werk_bij` iets te doen heeft:
verouderde reeksen, een andere gegevensbasis en verouderde uitkomsten.

De klasse stond al op de [roadmap](../../../docs/roadmap.md) met drie plekken. Op 29 december kwamen er
twee bij, met het herstel van de trage lijst.

## Oorzaak

Elke route had het antwoord nodig op het moment dat zij een prijs toonde of oversloeg. Analyse biedt
één vraag: is de hele uitkomst verouderd? Twee vragen daaromheen biedt zij niet, dus elke route schreef
ze zelf uit:

- past deze prijs bij déze uitkomst van Verdienkracht?
- rust deze prijs op het koersbestand dat nu is opgeslagen?

De snelle route voor de lijst rekent op de kern en mocht de volledige route niet aanroepen. Zij nam
daarom ook de voorwaarden van `werk_bij` over.

## Gevolg

Wijzigt de herkomst van een prijs, dan kunnen de lijst, Prijs, de waardering en het gesprek elk een
andere prijs als geldig zien. De belegger leest dan op twee schermen een andere koers / winst voor
hetzelfde aandeel, zonder melding. Dat deed zich niet voor.

## Gewenst gedrag

Geen bedrag, melding of schermbeeld wijzigt. De bouwer kiest de bewerking.

1. **Alleen Analyse beslist of een prijs past.** Buiten Analyse vergelijkt geen code nog velden van
   `basis` of het ophaalmoment van een prijsuitkomst. De applicatie en Rapportage stellen de vraag
   aan Analyse of krijgen het antwoord met de uitkomst mee.
2. **Eén plek kent de voorwaarden van `werk_bij`.** De snelle route voor de lijst vraagt of er werk
   is, in plaats van de voorwaarden te herhalen.
3. **De lijst blijft snel.** Het antwoord blijft te geven op de kern, zonder de volledige uitkomsten
   en bestanden te lezen. De maat staat in
   [standen-lezen-traag](../.archive/standen-lezen-traag/report.md).
4. **Zoek verwante gevallen.** De zes plekken zijn voorbeelden. Meld elke andere plek buiten Analyse
   die velden van `basis` leest, en herstel haar of noem waarom zij blijft.

De klasse is weg als buiten `backend/aimm/analyse` geen vergelijking met `basis` of met
`koers.opgehaald_op` van een prijsuitkomst meer voorkomt, ook niet in `frontend/app`.

## Acceptatie

Te bewijzen met de twaalf aandelen in de app en de leveringen in de gedeelde broncache.

1. Open **Mijn aandelen**, daarna **Prijs** en de waardering van Ahold Delhaize (`AD.AS`). Koers,
   koersdatum en koers / winst zijn op alle drie gelijk, en gelijk aan de startversie.
2. Kopieer op **Prijs** het cijferpakket. Het noemt dezelfde koers en koers / winst als het scherm.
3. Het lastigste geval: een prijs die niet meer bij de jaarcijfers past. Ververs de jaarcijfers van
   Netflix (`NFLX.US`) en open daarna de lijst, Prijs en de waardering zonder te wachten. Geen scherm
   toont een koers / winst op de oude jaarcijfers; alle drie tonen dezelfde stand.
4. Een aandeel zonder bruikbare jaarcijfers, Sligro (`SLIGR.AS`): de lijst en Prijs tonen dezelfde
   koers als op de startversie, met dezelfde reden waarom koers / winst ontbreekt.
5. Een bank, Bank of America (`BAC.US`): koers / boekwaarde is op de lijst en op Prijs gelijk aan de
   startversie.
6. `GET /api/v1/aandelen/standen` antwoordt voor de twaalf aandelen niet trager dan op de startversie,
   twee keer achter elkaar gemeten.
