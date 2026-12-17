# Stap 5 — Verdienkracht van verzekeraars

**Status:** draft

## Resultaat

Bij een verzekeraar ziet de belegger in **Verdienkracht** hoe het rendement
van de hele groep zich ontwikkelt en wat de verzekeringsdiensten zelf opleveren.

- **Groepsrendement vóór belasting** toont wat de groep per 100 gemiddeld
  eigen vermogen verdient, inclusief beleggingen en andere activiteiten.
- **Marge op verzekeringsdiensten** toont wat per 100 verzekeringsopbrengsten
  overblijft na dienstverlening en herverzekering. Licht toe dat ook winst uit
  eerder gesloten contracten kan meetellen.

Gebruik de bestaande jaarweergave en **Bekijk bedragen**. Elke maat staat op
zichzelf. Toon bij een ontbrekende uitkomst de reden en laat een lege grafiek weg.
Bij US GAAP blijft de marge open omdat de IFRS 17-grondslag ontbreekt.

## Afbakening

Volg het [rekenkader voor verzekeraars](../../../docs/theorie/verzekeraars/rekenkader.md)
en de [bestaande architectuur](../../../CLAUDE.md#architectuur). Normalisatie
herkent verzekeraars en levert de passende groepscijfers uit de bestaande
XBRL-publicaties. Analyse berekent beide maten uit de opgeslagen gegevens.
Behoud de eigen betekenis van elke maat. De combined ratio valt buiten deze stap.

## Acceptatietest eigenaar

1. Open Mandatum en vergelijk 2024 en 2025 met de
   [bronproef](../../../docs/theorie/verzekeraars/rekenkader.md#vervolgproef-leven-en-us-gaap).
   De marge daalt sterk terwijl het groepsrendement weinig verandert.
2. Open MetLife of Allstate. Controleer het groepsrendement aan de hand van de
   winst, beide balansstanden en de publicatie in **Bekijk bedragen**.
   Is duidelijk waarom de marge ontbreekt?
