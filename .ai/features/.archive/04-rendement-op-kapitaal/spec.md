# Stap 4 — Rendement op kapitaal

**Status:** accepted

## Resultaat

**Wat verdient de onderneming vóór belasting op elke 100 aan kapitaal?**
Onder de bestaande kaart in **Verdienkracht** ziet de belegger voor dezelfde
boekjaren (maximaal vijf) het rendement en wat het verklaart.

- [Reguliere onderneming](../../../../docs/theorie/ondernemingen/rekenkader.md#rendement-op-kapitaal) — rendement op kapitaal, operationele marge en omzet per 100 kapitaal.
- [Bank](../../../../docs/theorie/banken/rekenkader.md#rendement-op-eigen-vermogen) — rendement op eigen vermogen, resultaat vóór belasting per 100 inkomsten en inkomsten per 100 eigen vermogen. Weinig eigen vermogen kan het rendement én het risico verhogen.

Maak duidelijk welke maat geldt. De twee rendementen zijn onderling niet vergelijkbaar.
Hergebruik de grafiek en tabel van Verdienkracht. Toon ook verliezen.
In **Bekijk bedragen** kan de belegger de berekening narekenen en de bedragen,
balansdatums en bijbehorende publicaties terugvinden. Eén verversing bedient beide kaarten.

## Van balans naar rendement

Gebruik de [gemeenschappelijke gegevensbasis](../../../../CLAUDE.md#architectuur)
en de beschikbare XBRL-publicaties. Normalisatie levert vergelijkbare begin- en
eindstanden op de werkelijke boekjaargrenzen volgens de definities voor
[ondernemingen](../../../../docs/theorie/ondernemingen/doel-en-gegevens.md) en
[banken](../../../../docs/theorie/banken/doel-en-gegevens.md).
Gebruik per boekjaar de nieuwste volledige geconsolideerde publicatie die
voor resultaat en beide balansstanden nog geldig is. Een latere publicatie
met alleen vergelijkingscijfers verdringt haar alleen bij een relevante
herziening of twijfel over de vergelijkbaarheid. Ontbreekt een geldige
volledige publicatie, behoud dan de nieuwste cijfers en laat onzekere
uitkomsten open. Ontbreekt de opening, dan mag de volledige eindstand
van het direct voorafgaande boekjaar alleen dienen als de publicaties dezelfde
groep, valuta en grondslag onderbouwen en geen herziening die stand achterhaalt.
Vul geen losse posten aan uit oudere publicaties. Bij twijfel vervallen alleen
de uitkomsten die van die openingsstand afhangen.

Analyse berekent elke maat waarvoor de opgeslagen gegevens volstaan.
Toon bij een ontbrekende uitkomst de reden, zonder lege grafiek.
Onzekere schuld laat de marge intact. Ontbrekende omzet of inkomsten
verhinderen op zichzelf het rendement niet.

Bij de [reekskeuze van 03a](../03a-gemeenschappelijke-jaarcijfers/spec.md#wat-verandert)
telt elke berekenbare maat op een van beide kaarten binnen de getoonde boekjaren mee.
Beide kaarten gebruiken de gekozen levering als geheel, met haar eigen ophaaltijd.

## Acceptatietest eigenaar

1. **ABN AMRO, 2023.** Gebruik voor deze proef de ESEF-publicatie van 2024
   als nieuwste publicatie. Geeft 3.544 resultaat vóór belasting op gemiddeld
   23.409 eigen vermogen (22.650 en 24.168, alles in miljoenen euro) **15,14%**? De oude eindstand
   van 22.814 zou een ander rendement geven. Rapporteert bij verversing een
   nieuwere publicatie opnieuw over 2023, volg dan haar cijfers. Blijft het
   rendement open als een vergelijkbare opening niet te onderbouwen is?
2. **Reguliere onderneming.** Controleer vanaf de XBRL-balansposten.
   Bij aanvang is de schuld 40, inclusief 5 apart vermelde leaseverplichtingen.
   Aan het einde zijn er 44 aan leningen en daarnaast 6 aan leaseverplichtingen.
   Zie je een volledige schuld van 40 en 50? Het eigen vermogen stijgt van
   60 naar 70 en de kas inclusief kortlopende beleggingen blijft 10.
   Geven bedrijfsresultaat 12 en omzet 150
   op gemiddeld 100 kapitaal **12,00%** rendement, **8,00%** marge en
   **150** omzet per 100 kapitaal? Laat in het midden of de 5 al in de 40 zit.
   Blijven de kapitaalmaten dan open met uitleg en blijft de marge **8,00%**?
3. Ververs een bewaarde volledige reeks met een nieuwere levering waarin
   voor alle getoonde jaren de omzet of bankinkomsten ontbreken en alleen
   het rendement berekenbaar is. Zie je het nieuwe rendement en de reden
   waarom de andere maten ontbreken? Gebruiken beide kaarten de nieuwe
   levering en haar ophaaltijd, zonder oude cijfers over te nemen?
