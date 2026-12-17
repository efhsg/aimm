# Stap 4 — Rendement op kapitaal

**Status:** accepted

## Resultaat

**Wat verdient de onderneming vóór belasting op elke 100 aan kapitaal?**
Onder de bestaande kaart in **Verdienkracht** ziet de belegger voor dezelfde
boekjaren het rendement en wat het verklaart. De keuze voor vijf jaar
(standaard) of tien jaar geldt voor beide kaarten. Toon de beschikbare periode.

- [Reguliere onderneming](../../../../docs/theorie/ondernemingen/rekenkader.md#rendement-op-kapitaal) — ROCE (rendement op aangewend kapitaal) vóór belasting, operationele marge en omzet per 100 aangewend kapitaal.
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
herziening of twijfel over de vergelijkbaarheid. Behoud de herziene omzet.
Bij gelijk bedrijfsresultaat en bevestigde eindbalans kan de volledige
openingsbalans uit de eerdere jaaropgave geldig blijven. Ontbreekt een geldige
volledige publicatie, behoud dan de nieuwste cijfers en laat onzekere
uitkomsten open. Ontbreekt de opening, dan mag de volledige eindstand
van het direct voorafgaande boekjaar alleen dienen als de publicaties dezelfde
groep, valuta en grondslag onderbouwen en geen herziening die stand achterhaalt.
Vul geen losse posten aan uit oudere publicaties. Bij twijfel vervallen alleen
de uitkomsten die van die openingsstand afhangen.

Analyse berekent elke maat waarvoor de opgeslagen gegevens volstaan.
Toon bij een ontbrekende uitkomst de reden, zonder lege grafiek.
Een ontbrekende balansstand laat de marge intact. Ontbrekende omzet of inkomsten
verhinderen op zichzelf het rendement niet.

Bij de [reekskeuze van 03a](../03a-gemeenschappelijke-jaarcijfers/spec.md#wat-verandert)
telt elke berekenbare maat op een van beide kaarten binnen de geanalyseerde boekjaren mee.
Beide kaarten gebruiken de gekozen levering als geheel, met haar eigen ophaaltijd.

## Acceptatietest eigenaar

1. **ABN AMRO, 2023.** Gebruik voor deze proef de ESEF-publicatie van 2024
   als nieuwste publicatie. Geeft 3.544 resultaat vóór belasting op gemiddeld
   23.409 eigen vermogen (22.650 en 24.168, alles in miljoenen euro) **15,14%**? De oude eindstand
   van 22.814 zou een ander rendement geven. Rapporteert bij verversing een
   nieuwere publicatie opnieuw over 2023, volg dan haar cijfers. Blijft het
   rendement open als een vergelijkbare opening niet te onderbouwen is?
2. **Reguliere onderneming.** Gebruik alleen bedrijfsresultaat 12, omzet 150
   en de XBRL-totalen voor activa en kortlopende verplichtingen. Zie je bij
   aanvang 140 − 50 = 90 en aan het einde 170 − 60 = 110 aangewend kapitaal?
   Geeft gemiddeld 100 aangewend kapitaal **12,00% ROCE**, **8,00%** marge
   en **150** omzet per 100 aangewend kapitaal? Ontbreken de kortlopende
   verplichtingen bij aanvang, blijven dan beide kapitaalmaten open met
   uitleg en blijft de marge **8,00%**?
3. Ververs een bewaarde volledige reeks met een nieuwere levering waarin
   voor alle getoonde jaren de omzet of bankinkomsten ontbreken en alleen
   het rendement berekenbaar is. Zie je het nieuwe rendement en de reden
   waarom de andere maten ontbreken? Gebruiken beide kaarten de nieuwe
   levering en haar ophaaltijd, zonder oude cijfers over te nemen?
