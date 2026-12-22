# 09h — Betrouwbare jaarcijfers in Verdienkracht: bouwverslag

## Resultaat

**§1 Eén jaarreeks na verversen.** Bevestigt een opvraag dat een CIK en een LEI bij dezelfde
onderneming horen, dan volgen alle aandelen van de CIK de LEI. De leveringen onder de CIK blijven deel
van de gegevensbasis. Een nieuwe levering zonder bruikbare jaarcijfers verdringt de vorige reeks dus niet.

- **Eén regel voor strijdigheid.** Eén CIK hoort bij één LEI (`normalisatie.bevestigde_koppeling`). De
  regel geldt vóór het ophalen van jaarstukken en onder vergrendeling bij `deel`, `bewaar` en klaarzetten.
- **Bewijs uit de leveringen zelf.** De toets gebruikt het oorspronkelijke EODHD-, GLEIF- en FIRDS-bestand
  van elke opgeslagen levering, met het ISIN en de noteringscode van dat verzoek. Leveringen van vóór deze
  versie worden bij de eerste toets eenmalig beoordeeld (`leveringen.bevestigt`). De eerdere fout ontstond
  doordat alleen nieuw vastgelegde overgangen telden.
- **Alleen de CIK.** Levert een notering alleen de bevestigde CIK op, dan verwijst haar levering naar de
  bevestigende levering (`leveringen.bevestiging`). Normalisatie toetst die opnieuw aan haar eigen verzoek.

**§2 De publicatie bewijst de grondslag.** Elke publicatie krijgt een eigen grondslag uit de taxonomie van
al haar XBRL-feiten, los van het financiële model (`normalisatie/grondslag.py`). Een publicatie met
strijdig of ontbrekend bewijs levert geen feiten, ook niet als ze ouder is. Het scherm noemt haar, met de
reden. Een SEC-indiening telt mee in deze lijst zodra Companyfacts haar noemt, ook met alleen DEI-feiten.
Het bewijs per publicatie staat onder Verdienkracht. Een SEC-jaarverslag dat AIMM niet verwerkt
(alles behalve us-gaap 10-K) toont IFRS of US GAAP en welke uitkomsten ontbreken.

**§3 Bekend bedrag buiten de vergelijking.** De kasgrafiek volgt de valuta van de vergelijking. Een
uitgesloten groepswinst staat met bedrag, eigen valuta en reden bij de grafiek en in de tekst voor
schermlezers. Ontbrekend en nul blijven daarvan te onderscheiden.

**Ophalen.** Het ESEF-register wordt per opvraag eenmaal gelezen; de levering bewaart dat antwoord.

## Bewijs

PostgreSQL-proeven in de eigen testomgeving, met de gewone route `lever`/`verzamel`. Alleen de antwoorden
op webaanvragen zijn nagebootst, uit broncache `loop-65`. B heeft geen ISIN bij EODHD; GLEIF is leeg en
FIRDS geeft de LEI. C is Apple (CIK 320193).

| Proef | Uitkomst |
|---|---|
| Vóór de upgrade: B op de LEI en A op CIK 40987, gemaakt met de code van `496ab1f`. Daarna deze code, B met CIK 320193 en 999 | Beide stoppen na identificatie, zonder ESEF- of SEC-aanvraag: "De koppeling is strijdig met een eerdere bevestiging: CIK:320193, CIK:40987 bij LEI:…". A houdt SEC 2020–2024, B ESEF 2020–2025, C SEC 2017–2026, elk met de eigen ophaaltijd |
| Zelfde beginstand, B opnieuw met CIK 40987 | A en B dezelfde ESEF-reeks met nieuwe ophaaltijd |
| Zelfde beginstand, eerst A met alleen CIK 40987 (bevestigd via FIRDS) | Slaagt; A en B dezelfde ESEF-reeks |
| Nieuw bevestigde overgang, daarna 320193 en 999 | Stopt met dezelfde uitleg; A, B en C ongewijzigd. Herbevestiging van B en verversen van A slagen daarna |
| Nieuw aandeel D zonder verversen | CIK 320193 en 999 stoppen; CIK 40987 deelt de bestaande levering |
| `deel` en `bewaar` rechtstreeks met 320193 | Beide stoppen |
| B bevestigd, ESEF-verslagen onbereikbaar | A en B houden bron, marge en ophaaltijd, zowel vanaf SEC als vanaf ESEF; B noemt de reden |
| Aantal aanvragen bij verversen | ESEF-register 1, ESEF-verslagen 10 |
| Publicaties van Ahold met de indeling bank en verzekeraar | IFRS, bewezen door vijf ESEF-verslagen |
| Genuine Parts met een toegevoegd `ifrs-full`-feit in de 10-K over 2022 | Alleen die indiening is uitgesloten, met de reden; US GAAP en tien boekjaren blijven staan |
| Apple met alleen DEI-feiten voor de nieuwste 10-K `0000320193-26-000026` | De 10-K over 2026 staat op het scherm als "Niet in de vergelijking … grondslag open. De publicatie bevat geen XBRL-feiten van IFRS of US GAAP." US GAAP en 2016–2025 blijven staan. Met daarnaast een toegevoegd `ifrs-full`-feit in de 10-K over 2022 blijft ook die uitgesloten als strijdig. In beide gevallen is de analyse buiten de bewijslijst gelijk aan `b7a36be` |
| Apple met alleen DEI-feiten in alle indieningen | Geen jaarcijfers, grondslag open, met dezelfde reden |
| Ahold met een toegevoegd `us-gaap`-feit in het ESEF-verslag over 2023 | Alleen dat verslag is uitgesloten; 2023 komt uit de vergelijkende cijfers van het verslag over 2024 |
| Novartis (20-F `0001114448-26-000004`) en Shell-SEC (20-F `0001628280-26-017024`), opgeslagen leveringen | SEC, IFRS, "AIMM verwerkt IFRS-jaarcijfers uit een SEC 20-F nog niet", met de ontbrekende uitkomsten |
| Browser: kas 2025 in USD en groepswinst in EUR; 2021 en 2022 kas in EUR en winst in USD (fictief) | "groepswinst 95 miljoen EUR", "2021: 70 miljoen USD" en "2022: 0 miljoen USD", ook voor schermlezers |
| Browser: de reeks uit de spec | Schaal EUR; 2025 apart met 130 miljoen USD, groepswinst ontbreekt |
| 20 leveringen `loop-65`, code van `496ab1f` tegenover deze versie | Alle jaarbedragen en analyse-uitkomsten gelijk. Alleen de aanduiding van bron, verslag en grondslag verschilt. Tryg (leeg register): bron `EODHD (alleen identificatie)`, grondslag open |

`check.sh`: 67 tests geslaagd met PostgreSQL en TypeScript zonder fouten. `architectuur.sh`: geen
schendingen. `opslagcontrole.sh`: 20 van 20. `tests/test_overgang.py` bewaart de kern van de
eerste proeven: bewijs van vóór de upgrade, een strijdige CIK, alleen de CIK via FIRDS en een onbruikbare
levering.

## Klaargezet voor de acceptatietest

De testomgeving van deze worktree staat in de beginstand van §1.

| Aandeel | Proef |
|---|---|
| Overgangsproef A (PROEFA.US) en B (PROEFB.AS) | §1. Speel elke stap na met `sh scripts/proef_overgang.sh <stap>`; de stappen staan in de README onder "Een overgang naspelen". `begin` zet de proef terug |
| Apple (AAPL.US) | §1, controle dat een andere onderneming niet meebeweegt |
| Novartis (NVSEF.US) en Shell ADR (SHEL.US) | §2 |
| Fictieve reeks 09h (FICT.AS) | §3 |

Van SEC 2020–2024 naar ESEF 2020–2025 is 2025 het extra boekjaar. De marge gaat van 5,23 % naar 3,84 %,
omdat de proef de cijfers van twee echte ondernemingen combineert.

## Beperkingen

- **Indiening buiten Companyfacts.** Ontbreekt een SEC-indiening geheel in Companyfacts, dan staat zij niet in de
  bewijslijst.
- **Opnieuw ophalen** in het scherm bevraagt echte bronnen. Die kennen A en B niet.
- **Beschadigd bewijs.** Is een nog niet beoordeeld identificatiebestand onder een LEI onleesbaar, dan
  stopt elke opvraag die ophaalt, met het nummer van die levering. Een strijdige koppeling is dan niet uit
  te sluiten.
- **SEC-opvraag bij een LEI.** Een LEI met CIK en een leeg ESEF-register vraagt SEC op. Faalt die opvraag,
  dan mislukt het ophalen.
- **Overstap naar IFRS.** Het nieuwste jaarverslag met bewezen grondslag beslist. Stapt een onderneming over
  van een us-gaap 10-K naar een IFRS 20-F, dan verschijnen de oudere US GAAP-jaren niet meer.
- **Beheeropdracht voor de broncache.** Verversen van een notering met alleen een CIK waarvan de lijst al
  een LEI kent, stopt daar nog, zoals voorheen.
