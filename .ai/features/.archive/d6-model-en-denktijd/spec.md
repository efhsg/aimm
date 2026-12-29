# D6 — Model en denktijd kiezen

**Status:** accepted · vervolg op D5 op de [roadmap](../../../../docs/roadmap.md#duiding-in-gesprek-met-een-specialist)

## Resultaat

**Welk model beantwoordt mijn vraag, en hoe grondig?**

AIMM kiest nu zelf: het standaardmodel van Codex met denktijd `high`. Straks kies ik per vraag
het model en de denktijd. Een korte vervolgvraag kan dan snel, een vraag die mijn oordeel draagt
grondig. Zo kan ik antwoorden vergelijken op basis van het model en de denktijd die de dienst
voor die beurt bevestigt. Zonder bevestiging zie ik voor dat onderdeel wat AIMM heeft gevraagd.

Dit is de eerste van twee stappen. [D7](../../d7-claude-als-dienst/spec.md) voegt Claude toe als
tweede dienst, met dezelfde keuze.

## Wat ik zie

- **Model en denktijd bij het schrijfvlak**, naast de AI-rol. De keuze geldt voor de vraag die ik
  verstuur. Binnen een gesprek mag ik wisselen; de specialist kent de eerdere beurten nog.
- **Alleen wat echt kan.** De modellen en hun niveaus komen van de dienst zelf. Een niveau dat
  het gekozen model niet kent, kan ik niet kiezen. Past mijn niveau niet bij een ander model, dan
  zie ik vóór het versturen welk niveau ervoor in de plaats komt.
- **Mijn laatste keuze blijft staan**, ook in een nieuw gesprek. Ontbreekt een eerdere keuze voor
  model of denktijd, dan zie ik vóór verzending de standaard van AIMM voor dat onderdeel
  (standaardmodel van de dienst of `high`). Dat geldt ook zonder modellenlijst en bij een nieuwe
  poging voor een oude beurt.
- **Wat stuur ik mee?** toont vooraf de gekozen dienst, het model en de denktijd. Bij elk antwoord
  en in de [kopie](../d4-4-antwoord-meenemen/spec.md) zie ik die gegevens voor die beurt.
  Een afwijking van mijn keuze is zichtbaar en onbevestigde waarden herken ik als aangevraagd.
  Bij oude antwoorden is de denktijd niet vastgelegd en vult AIMM haar niet achteraf in.

## Afspraken

- De keuze verandert geen opdracht, cijferpakket, rol of controle van getallen.
- **Opnieuw proberen** herhaalt de vraag met dezelfde keuze. Met een andere keuze stel ik een nieuwe vraag.
- Is het gekozen model niet meer beschikbaar, dan noemt AIMM het en kiest geen vervanger.
  Ik kan de vraag met citaten en cijferverwijzingen zonder overtypen als nieuwe vraag versturen
  met een model dat ik zelf kies.
- Lukt het ophalen van de lijst niet, dan zie ik dat en kan ik verder met mijn laatste keuze.
- Een niveau waarbij de dienst hulpagenten inzet of doorwerkt buiten de beurt, staat niet in de lijst.
  De specialist zoekt en leest zelf, zoals in [D5](../d5-specialist-raadpleegt-bronnen/spec.md).
  Nu zijn dat `ultra` en `persistent`.
- De keuze past in het [gesprekspaneel](../../../../docs/ontwerp/design.md), ook op de telefoon en met het
  toetsenbord, zonder dat het schrijfvlak wegvalt.

De bouwer beslist hoe de lijst van de dienst bij het scherm komt, binnen de
[architectuur](../../../../CLAUDE.md#architectuur). Er verandert geen architectuurregel.

## Bronproef

Proef op 28 december 2026 met Codex 0.180.0 in de live omgeving, op het bestaande abonnement.

| Vraag | Uitkomst |
|---|---|
| Geeft Codex zelf een lijst? | Ja, `model/list` geeft negen modellen, elk met zijn niveaus. Standaard is `gpt-6.3-astra`. |
| Zijn de niveaus per model gelijk? | Nee. Alle negen kennen `low` tot en met `max`. `ultra` ontbreekt bij de twee Luna-modellen, `persistent` kent alleen `gpt-6.3-astra`. |
| Wat doen `ultra` en `persistent`? | Codex noemt ze "automatic task delegation" en "long-running tasks". Dat is niet beproefd. |
| Kan ik binnen een gesprek wisselen? | Ja. `gpt-6.2-sol` met `low` onthield een woord; `gpt-6.3-astra` met `high` noemde het in de volgende beurt van dezelfde sessie. |
| Wat gebeurt er bij een onbekend model? | Codex weigert met een leesbare fout. |
| Kan Codex melden dat het een ander model inzet? | Ja, volgens zijn berichtenschema: `model/rerouted` noemt het oude en het nieuwe model. AIMM leest dat bericht nu niet. Een echte omleiding is niet waargenomen. |

In de proef van D5 maakte denktijd verschil: bij Shell gaf alleen `high` een sluitende verklaring
van de winst over 2025. Daarom blijft `high` het uitgangspunt. Of een ander model betere antwoorden
geeft, is niet onderzocht; AIMM doet daar geen uitspraak over.

## Acceptatietest eigenaar

1. Open Shell PLC en begin een gesprek. Zonder eerdere keuze staan het standaardmodel en `high` klaar.
2. Kies een ander model met `low` en vraag: "Vat de ontwikkeling van de winst in drie zinnen samen."
   Bij het antwoord staan dat model en `low`, tenzij de dienst andere waarden meldt. Per onderdeel zie ik
   of de dienst het bevestigde of AIMM het vroeg, gelijk aan het bouwverslag voor die beurt.
3. Kies in hetzelfde gesprek `gpt-6.3-astra` met `high` en vraag: "Welke van je drie zinnen is het
   zwakst onderbouwd?" Het antwoord gaat over de drie zinnen en vermeldt de nieuwe keuze of de
   afwijking die de dienst meldt. Het eerste antwoord houdt zijn eigen vermelding.
4. Herlaad en begin een nieuw gesprek. Mijn laatste keuze staat klaar.
5. Open een antwoord van vóór deze stap. Het model staat er, een denktijd niet.
6. Kopieer beide nieuwe antwoorden. Elke kopie behoudt de vermelding bij dat antwoord.
7. Verstuur een vraag met citaat en cijferverwijzing. Weigert Codex het gekozen model omdat het
   niet meer beschikbaar is, dan noemt AIMM het model en komt er geen vervangend antwoord.
   Kies zelf een ander model en verstuur de volledige vraag zonder overtypen als nieuwe vraag.
   Nabootsing in het bouwverslag volstaat.

Toon in het bouwverslag voor de eerste beurt, de wissel en **Opnieuw proberen** welke waarden
voor model en denktijd werkelijk zijn verstuurd en wat de dienst per beurt bevestigde. De eerste
twee verzoeken volgen de keuzes uit stap 2 en 3, de nieuwe poging herhaalt de oorspronkelijke keuze.
De relevante velden uit de bestaande [dialoogproef](../../../../scripts/proef_dialoog.py) volstaan
voor het verzoek.

## Buiten deze stap

- Claude; dat is [D7](../../d7-claude-als-dienst/spec.md).
- Een advies welk model of niveau bij een vraag past.
- Kosten of verbruik van het abonnement tonen.
- Dezelfde vraag tegelijk aan meer modellen stellen.
