# Stap 09m — Nieuw jaarverslag

**Status:** accepted

## Resultaat

**Reken ik met het nieuwste jaarverslag, of is er waarschijnlijk een nieuwer?**

AIMM gebruikt een bewaarde levering tot ik zelf **Opnieuw ophalen** kies. Nu vertelt niets mij
wanneer dat zin heeft. Na deze stap zie ik bij elk aandeel met jaarcijfers één van drie standen:

| Stand | Wanneer | Wat ik zie |
|---|---|---|
| Actueel | De uiterste maand voor het volgende jaarverslag is nog niet voorbij | Jaarverslag over 2026 verwacht uiterlijk eind april 2027. Het kan eerder beschikbaar zijn. |
| Waarschijnlijk nieuw | Mijn laatste boekjaar ligt vóór het verwachte en de ophaaldatum valt vóór of in de uiterste maand van het verwachte boekjaar | **Waarschijnlijk is er een nieuw jaarverslag.** Kies ‘Opnieuw ophalen’ voor de cijfers over 2026. |
| Cijfers ontbreken | Mijn laatste boekjaar ligt vóór het verwachte en de ophaaldatum valt na die maand | **2025 ontbreekt in de jaarcijfers.** De op 22 december 2026 opgehaalde cijfers lopen tot en met 2024. |

De belegger beslist. AIMM haalt niets vanzelf op en de cijfers veranderen niet.

## Regel

- **Uiterste maand:** vier maanden na de maand waarin het boekjaar eindigt. Een boekjaar dat in de eerste
  week van een maand eindigt, hoort bij de maand ervoor, zoals nu in de kop van het aandeel.
- **Verwacht boekjaar:** het nieuwste boekjaar waarvan de uiterste maand voorbij is. Heb ik dat boekjaar
  al of is mijn laatste boekjaar nieuwer, dan geldt Actueel voor het boekjaar na mijn laatste.
  Zo verschijnt een jaar later opnieuw een melding, ook als een eerder boekjaar ontbreekt.
- **Laatste boekjaar en ophaaldatum:** het nieuwste jaar in de opgeslagen jaarcijfers en de datum die nu
  bij **Opgehaald op** staat. Ook een jaar met open bedragen telt als aanwezig.
- Is het einde van het boekjaar onbekend, dan verschijnt er niets.

De regel geldt gelijk voor ondernemingen, banken en verzekeraars, en voor ESEF en SEC.

## Weergave

Volg het [ontwerp van AIMM](../../../../docs/ontwerp/design.md), vooral [Onderdelen](../../../../docs/ontwerp/design.md#3-onderdelen).
De stand Actueel staat als gewone tekst onder **Opgehaald op**. De andere twee zijn een informatiemelding
zonder kader, op de plek van de bestaande [meldingen](../../../../frontend/app/verdienkracht/index.tsx).
Alleen tijdens laden en ophalen blijft de stand verborgen. Na een mislukte opvraag zie ik naast de foutmelding
de stand op basis van de getoonde cijfers en hun eigen ophaaldatum.

Bij **Cijfers ontbreken** blijft open of het bedrijf het verslag heeft gepubliceerd. Staat het verslag
voor dat boekjaar al onder **Niet in de vergelijking**, verwijs dan naar de reden die daar staat.

## Grenzen

- De stand hangt af van de datum van vandaag. Een opgeslagen uitkomst mag haar dus niet vastleggen.
- Bepalen en tonen vragen geen externe opvraag. Bestaande bedragen, ophaaldata en leveringen blijven gelijk.
- Geen melding in **Mijn aandelen**, geen automatisch ophalen, geen instelling en geen kwartaalcijfers.

## Onderbouwing

Gemeten op 22 december 2026 in de gedeelde broncache: het aantal dagen tussen het einde van het boekjaar en
de datum in het ESEF-register of van de SEC-indiening. Boekjaren vanaf oktober 2022, 22 ondernemingen, 88 jaarverslagen.
Tryg heeft geen XBRL-jaarcijfers en telt niet mee.

| Uitkomst | Dagen |
|---|---|
| Mediaan | 59 |
| Binnen 90 dagen | 82 van 88 |
| Langste: Shell, Sligro en TotalEnergies over 2024 | 105 |

Vier maanden is minstens 120 dagen en dekt dus alle 88. Een kortere grens geeft vaker een melding terwijl er
nog niets is. Vóór oktober 2022 kwamen verslagen soms veel later in het ESEF-register; dat zegt niets over nu.

**Het speelt nu al.** De levering van Sligro is op 22 december 2026 opgehaald, maar loopt tot en met 2024. Het
ESEF-register daarin noemt geen verslag over 2025. AIMM laat dat nu niet zien. Waarom het verslag
ontbreekt, is niet onderzocht.

De einddatum van het laatste boekjaar is bekend bij alle 22 ondernemingen, ook bij banken en verzekeraars.

## Acceptatietest eigenaar

1. Open **ASML**. Onder **Opgehaald op** staat dat het jaarverslag over 2026 uiterlijk eind april 2027
   wordt verwacht en eerder beschikbaar kan zijn.
2. Open **Disney**, met een boekjaar tot eind september. Er staat 2027 en eind januari 2028.
3. Open **Sligro**. De melding zegt dat 2025 ontbreekt in de op 22 december 2026 opgehaalde jaarcijfers
   en dat die tot en met 2024 lopen. Ze doet geen uitspraak over publicatie door Sligro.
4. De cijfers en ophaaldata van de drie aandelen zijn gelijk gebleven.

## Proef in de Loop

Toon met ASML en 1 mei 2027 als datum van vandaag de stand Waarschijnlijk nieuw voor 2026, en met Sligro op
diezelfde dag ook voor 2026. Toon bij ASML dat na een mislukte verversing op 1 mei diezelfde stand
naast de foutmelding staat, ook na heropenen. Toon ook één bank in de stand Actueel. Gebruik de broncache,
zonder externe opvraag. Een test is alleen nodig voor de datumregel zelf.
