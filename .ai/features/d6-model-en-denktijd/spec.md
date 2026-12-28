# D6 — Model en denktijd kiezen

**Status:** concept · vervolg op D5 op de [roadmap](../../../docs/roadmap.md#duiding-in-gesprek-met-een-specialist)

## Resultaat

**Welk model beantwoordt mijn vraag, en hoe grondig?**

AIMM kiest nu zelf: het standaardmodel van Codex met denktijd `high`. Straks kies ik per vraag
het model en de denktijd. Een korte vervolgvraag kan dan snel, een vraag die mijn oordeel draagt
grondig. Bij elk antwoord zie ik waarmee het is gemaakt, zodat ik antwoorden eerlijk vergelijk.

Dit is de eerste van twee stappen. [D7](../d7-claude-als-dienst/spec.md) voegt Claude toe als
tweede dienst, met dezelfde keuze.

## Wat ik zie

- **Model en denktijd bij het schrijfvlak**, naast de AI-rol. De keuze geldt voor de vraag die ik
  verstuur. Binnen een gesprek mag ik wisselen; de specialist kent de eerdere beurten nog.
- **Alleen wat echt kan.** De modellen en hun niveaus komen van de dienst zelf. Een niveau dat
  het gekozen model niet kent, kan ik niet kiezen. Past mijn niveau niet bij een ander model, dan
  zie ik vóór het versturen welk niveau ervoor in de plaats komt.
- **Mijn laatste keuze blijft staan**, ook in een nieuw gesprek. Zonder eerdere keuze begint AIMM
  met wat nu geldt: het standaardmodel van de dienst en denktijd `high`.
- **Bij elk antwoord** staan dienst, model en denktijd. **Wat stuur ik mee?** toont ze vooraf en de kopie
  van [D4.4](../.archive/d4-4-antwoord-meenemen/spec.md) neemt ze mee. Bij oude antwoorden is de
  denktijd niet vastgelegd; AIMM vult haar niet achteraf in.

## Afspraken

- De keuze verandert geen opdracht, cijferpakket, rol of controle van getallen.
- **Opnieuw proberen** herhaalt de vraag met dezelfde keuze. Met een andere keuze stel ik een nieuwe vraag.
- AIMM vervangt een gekozen model nooit stil door een ander. Is het niet meer beschikbaar, dan
  meldt AIMM dat en blijft mijn vraag staan.
- Lukt het ophalen van de lijst niet, dan zie ik dat en kan ik verder met mijn laatste keuze.
- Een niveau waarbij de dienst hulpagenten inzet of doorwerkt buiten de beurt, staat niet in de lijst.
  De specialist zoekt en leest zelf, zoals in [D5](../.archive/d5-specialist-raadpleegt-bronnen/spec.md).
  Nu zijn dat `ultra` en `persistent`.
- De keuze past in het [gesprekspaneel](../../../docs/ontwerp/design.md), ook op de telefoon en met het
  toetsenbord, zonder dat het schrijfvlak wegvalt.

De bouwer beslist hoe de lijst van de dienst bij het scherm komt, binnen de
[architectuur](../../../CLAUDE.md#architectuur). Er verandert geen architectuurregel.

## Bronproef

Proef op 28 december 2026 met Codex 0.180.0 in de live omgeving, op het bestaande abonnement.

| Vraag | Uitkomst |
|---|---|
| Geeft Codex zelf een lijst? | Ja, `model/list` geeft negen modellen, elk met zijn niveaus. Standaard is `gpt-6.3-astra`. |
| Zijn de niveaus per model gelijk? | Nee. Alle negen kennen `low` tot en met `max`. `ultra` ontbreekt bij de twee Luna-modellen, `persistent` kent alleen `gpt-6.3-astra`. |
| Wat doen `ultra` en `persistent`? | Codex noemt ze "automatic task delegation" en "long-running tasks". Dat is niet beproefd. |
| Kan ik binnen een gesprek wisselen? | Ja. `gpt-6.2-sol` met `low` onthield een woord; `gpt-6.3-astra` met `high` noemde het in de volgende beurt van dezelfde sessie. |
| Wat gebeurt er bij een onbekend model? | Codex weigert met een leesbare fout. |

In de proef van D5 maakte denktijd verschil: bij Shell gaf alleen `high` een sluitende verklaring
van de winst over 2025. Daarom blijft `high` het uitgangspunt. Of een ander model betere antwoorden
geeft, is niet onderzocht; AIMM doet daar geen uitspraak over.

## Acceptatietest eigenaar

1. Open Shell PLC en begin een gesprek. Zonder eerdere keuze staan het standaardmodel en `high` klaar.
2. Kies een ander model met `low` en vraag: "Vat de ontwikkeling van de winst in drie zinnen samen."
   Het antwoord noemt dat model en `low`.
3. Kies in hetzelfde gesprek `gpt-6.3-astra` met `high` en vraag: "Welke van je drie zinnen is het
   zwakst onderbouwd?" Het antwoord gaat over de drie zinnen en noemt de nieuwe keuze. Het eerste
   antwoord houdt zijn eigen vermelding.
4. Herlaad en begin een nieuw gesprek. Mijn laatste keuze staat klaar.
5. Open een antwoord van vóór deze stap. Het model staat er, een denktijd niet.
6. Kopieer beide nieuwe antwoorden. Elke kopie noemt haar eigen model en denktijd.

## Buiten deze stap

- Claude; dat is [D7](../d7-claude-als-dienst/spec.md).
- Een advies welk model of niveau bij een vraag past.
- Kosten of verbruik van het abonnement tonen.
- Dezelfde vraag tegelijk aan meer modellen stellen.
