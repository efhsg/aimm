# Stap 4 — Rendement op kapitaal

**Status:** concept

## Resultaat

**Wat verdient de onderneming vóór belasting op elke 100 aan kapitaal?**
Onder de bestaande kaart in **Verdienkracht** ziet de belegger voor dezelfde
boekjaren (maximaal vijf) het rendement en wat het verklaart.

- [Reguliere onderneming](../../../docs/theorie/ondernemingen/rekenkader.md#rendement-op-kapitaal) — rendement op kapitaal, operationele marge en omzet per 100 kapitaal.
- [Bank](../../../docs/theorie/banken/rekenkader.md#rendement-op-eigen-vermogen) — rendement op eigen vermogen, resultaat vóór belasting per 100 inkomsten en inkomsten per 100 eigen vermogen. Weinig eigen vermogen kan het rendement én het risico verhogen.

Maak duidelijk welke maat geldt. De twee rendementen zijn onderling niet vergelijkbaar.
Hergebruik de grafiek en tabel van Verdienkracht. Toon ook verliezen.
In **Bekijk bedragen** kan de belegger de berekening narekenen en de bedragen,
balansdatums en bijbehorende publicaties terugvinden. Eén verversing bedient beide kaarten.

## Van balans naar rendement

Gebruik de [gemeenschappelijke gegevensbasis](../../../CLAUDE.md#architectuur)
en de beschikbare XBRL-publicaties. Normalisatie levert vergelijkbare begin- en
eindstanden op de werkelijke boekjaargrenzen volgens de definities voor
[ondernemingen](../../../docs/theorie/ondernemingen/doel-en-gegevens.md) en
[banken](../../../docs/theorie/banken/doel-en-gegevens.md).
Een herziene openingsstand gaat voor op de eerder gepubliceerde eindstand.

Analyse berekent elke maat waarvoor de opgeslagen gegevens volstaan.
Toon bij een ontbrekende uitkomst de reden, zonder lege grafiek.
Onzekere schuld laat de marge intact. Ontbrekende omzet of inkomsten
verhinderen op zichzelf het rendement niet.

## Acceptatietest eigenaar

1. **ABN AMRO, 2023.** Controleer in de ESEF-publicatie van 2024 de bedragen
   in miljoenen euro. Geeft 3.544 resultaat vóór belasting op gemiddeld
   23.409 eigen vermogen (22.650 en 24.168) **15,14%**? De oude eindstand
   van 22.814 zou een ander rendement geven.
2. **Reguliere onderneming, rekenproef.** Eigen vermogen, volledige schuld
   en kas inclusief kortlopende beleggingen zijn bij aanvang 60, 40 en 10
   en aan het einde 70, 50 en 10. Geven bedrijfsresultaat 12 en omzet 150
   op gemiddeld 100 kapitaal **12,00%** rendement, **8,00%** marge en
   **150** omzet per 100 kapitaal? Tellen leases precies één keer mee?
3. Maak in de proef één balansstand onzeker en laat daarna bij volledige
   standen de omzet of bankinkomsten weg. Blijven de onafhankelijke
   uitkomsten zichtbaar en is duidelijk wat ontbreekt?
