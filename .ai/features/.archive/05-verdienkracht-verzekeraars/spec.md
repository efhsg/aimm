# Stap 5 — Verdienkracht van verzekeraars

**Status:** accepted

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
Toon bij winst uit voortgezette activiteiten in **Bekijk bedragen** hoe de
winst vóór belasting na aftrek van de belasting aansluit op de totale groepswinst.
Als de beschikbare XBRL-posten die aansluiting niet aantonen, vervalt alleen
de berekening van het groepsrendement.

## Afbakening

Volg het [rekenkader voor verzekeraars](../../../../docs/theorie/verzekeraars/rekenkader.md)
en de [bestaande architectuur](../../../../CLAUDE.md#architectuur). Normalisatie
herkent verzekeraars en levert de passende groepscijfers uit de bestaande
XBRL-publicaties. Analyse berekent beide maten uit de opgeslagen gegevens.
Behoud de eigen betekenis van elke maat. De combined ratio valt buiten deze stap.

## Acceptatietest eigenaar

1. Open Mandatum met een eerder opgeslagen uitkomst zonder model en zonder
   jaarcijfers. Staat er nog **Geen passend rekenmodel**, dan volstaat één
   keer **Opnieuw ophalen**. Vergelijk 2024 en 2025 met de
   [bronproef](../../../../docs/theorie/verzekeraars/rekenkader.md#vervolgproef-leven-en-us-gaap).
   De marge daalt sterk terwijl het groepsrendement weinig verandert.
2. Open MetLife of Allstate. Controleer in **Bekijk bedragen** voor dezelfde
   publicatie en hetzelfde jaar of de winst uit voortgezette activiteiten na
   belasting gelijk is aan de totale groepswinst. Controleer het rendement met
   de winst vóór belasting en beide balansstanden. Is duidelijk waarom de marge
   ontbreekt?
3. Controleer twee vaste rekenvoorbeelden met verder ongewijzigde cijfers.
   - Mandatum 2025 zonder beginstand van het eigen vermogen behoudt de marge
     op verzekeringsdiensten van 100 × 34,6 / 295,0 = 11,73%. Alleen het
     groepsrendement ontbreekt, met de ontbrekende beginstand als reden.
   - Wijkt bij het Amerikaanse voorbeeld de totale groepswinst af door een
     beëindigde activiteit, dan blijft het groepsrendement open met die
     afwijking als reden.
