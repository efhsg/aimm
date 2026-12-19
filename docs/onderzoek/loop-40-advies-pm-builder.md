# Verbeteradvies voor de PM-builder na AIMM #40

[Loop 40](http://localhost:8503/template-chain-run/detail?id=635&p=36) kreeg tien keer groene controles en tien keer een afgekeurde review.
Van de veertien bevindingen verwezen er zeven naar een eerdere fout.
De reviewer zag die verbanden. De laatste herstelopdracht miste ze.

## PromptManager beheert de overdracht

1. **Geef herhaling door.** Gebruik het bestaande `repeat_of` in de opdracht aan Build en Triage.
   Toon bij een herhaling de oorspronkelijke fout en één eerdere reparatie die het omgekeerde probleem veroorzaakte, indien bekend.
   Vraag de bouwer welke aanname beide fouten verklaart en hoe hij beide uitkomsten tegelijk controleert.
2. **Deel de afgesproken scope.** Geef een expliciete instructie voor de hele loop mee aan Build, Review en Triage totdat de eigenaar haar vervangt.
   Een eenmalige bouwinstructie blijft eenmalig. Een budgetverhoging verandert de scope niet.

**Proef voor PM.** Gebruik de opgeslagen bevindingen uit ronde 9.
Build en Triage moeten zien dat R9-F1 teruggaat op R1-F1 en dat R9-F2 de tegengestelde fout laat zien.
Controleer de gegenereerde opdrachten. Een nieuwe volledige loop is hiervoor overbodig.

## AIMM beheert de betekenis en de acceptatie

1. **Leg het vereiste bewijs vast in het [bugfixrapport](../../.ai/bugfix/.archive/bedrijfsresultaat-betekenis/report.md#gewenst-gedrag).**
   De normalisatie moet kunnen aanwijzen waarom het bedrag bij de geconsolideerde resultatenrekening hoort.
   Een sluitende som alleen volstaat niet. Bij twijfel blijft het resultaat open met uitleg.
   Behoud de twee zelfstandige strategieën voor gescheiden en vermengde posten.
2. **Toets beide fouten samen.** Laat de AIMM-reviewer dezelfde versie beoordelen op beide onderstaande gevallen.
   Gebruik de originele XBRL-relaties van GPC en Shell voor de praktijkproef. Benoem ontbrekend bronbewijs expliciet.

| Proef uit de review | Verwachte uitkomst bij omzet 150 |
|---|---|
| Alleen de segmenttoelichting onderbouwt 30 | Geen groepsmarge van 20%. Zonder ander bewijs blijft de marge open. |
| De groepsrekening onderbouwt 150 − 100 − 38 | Behoud het gerapporteerde resultaat van 12 en de marge van 8%. |

Begin bij de overdracht van `repeat_of`. Behoud de bestaande rollen, budgetgrenzen en vrijgavecriteria.
