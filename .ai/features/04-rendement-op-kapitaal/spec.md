# Stap 4 — Rendement op kapitaal

**Status:** concept

## Resultaat

**Wat verdient de onderneming vóór belasting op elke 100 aan kapitaal?**
Onder de bestaande kaart in **Verdienkracht** ziet de belegger voor maximaal
vijf boekjaren het rendement en de twee factoren die het verklaren.

| Model | Rendement vóór belasting | Ontleding |
|---|---|---|
| Reguliere onderneming | [Op kapitaal](../../../docs/theorie/ondernemingen/rekenkader.md#rendement-op-kapitaal) | Operationele marge en omzet per 100 kapitaal |
| Bank | [Op eigen vermogen](../../../docs/theorie/banken/rekenkader.md#rendement-op-eigen-vermogen) | Resultaat vóór belasting per 100 inkomsten en inkomsten per 100 eigen vermogen |

Zo ziet de belegger bijvoorbeeld of een hogere marge samengaat met meer
kapitaal per euro omzet. Bij banken vermeldt de kaart dat weinig eigen vermogen
het rendement én het risico kan verhogen. De twee rendementsmaten zijn onderling
niet vergelijkbaar.

## Van jaarcijfers naar uitkomst

Gebruik de [gemeenschappelijke gegevensbasis](../../../CLAUDE.md#architectuur).
Normalisatie levert de benodigde bedragen volgens de definities voor
[ondernemingen](../../../docs/theorie/ondernemingen/doel-en-gegevens.md) of
[banken](../../../docs/theorie/banken/doel-en-gegevens.md). Gebruik de werkelijke
boekjaargrenzen. Voor het eerste getoonde jaar kan de openingsbalans uit
de vergelijkende cijfers van het verslag komen.

Analyse berekent per jaar elke maat waarvoor de invoer volstaat. Bij onzekere
volledigheid van de schuld blijft het kapitaalrendement open.
Het [onderzoek naar jaarcijfers](../../../docs/onderzoek/normalisatie-aandelenanalyse.md)
laat dit bij Apple en Shell zien.

## Scherm

- Gebruik dezelfde jaren als de bestaande kaart. Toon het rendement in grote
  staven vanaf nul, de twee factoren eronder in kleinere staven. Toon ook verliezen.
- Toon percentages met één decimaal in de kop en grafiek en twee in de tabel.
  Teken de kostenratio op een schaal tot minstens 100%.
- **Bekijk bedragen** toont de gebruikte jaarbedragen, beide balansstanden,
  het gemiddelde en de berekening. De belegger kan elk bedrag terugvinden
  in de bijbehorende publicatie.
- Toon bron en ophaalmoment samen waar ze gelijk zijn. Eén keer **Opnieuw ophalen**
  bedient beide kaarten. Benoem een beperking van de vergelijkbaarheid één keer,
  bij de betrokken jaren.
- Toon bij een ontbrekende uitkomst de reden en laat de staaf weg.
  Blijven alle jaren open, toon de reden zonder lege grafiek.
  Houd de overige bedragen en berekenbare uitkomsten zichtbaar.

## Grenzen

Deze stap gebruikt de beschikbare XBRL-publicaties. Hij voegt geen alternatieve
gegevensleverancier toe. Verzekeraars, kapitaalkosten, een kwaliteitsoordeel
en rendement op nieuwe investeringen vallen buiten deze stap.

## Acceptatietest eigenaar

Gebruik zo nodig gecontroleerde bronleveringen in de proefomgeving.
De bedragen hieronder zijn rekenvoorbeelden in dezelfde eenheid.

1. Open een onderneming met een bedrijfsresultaat van 12 en een omzet van 150.
   Bij aanvang zijn eigen vermogen, volledige schuld en kas inclusief kortlopende
   beleggingen 60, 40 en 10. Aan het einde zijn ze 70, 50 en 10.
   Zie je in **Bekijk bedragen** kapitaal van 90 en 110, gemiddeld 100,
   dus **12,00%** rendement, **8,00%** marge en **150** omzet per 100 kapitaal?
2. Controleer hetzelfde voorbeeld met alleen volledige schuldtotalen en daarna
   met leningen en leases die samen dezelfde totalen geven. Blijft het rendement
   gelijk? Maak de volledigheid van één stand onzeker. Verdwijnt alleen wat
   daarvan afhangt en blijft de marge zichtbaar?
3. Herstel de balans en laat de omzet weg. Blijft **12,00%** staan zonder
   ontleding? Laat daarna de beginbalans weg. Zie je waarom het rendement vervalt?
4. Open een bank met 30 resultaat vóór belasting, 120 inkomsten en eigen
   vermogen van 200 en 300. Zie je **12,00%** op eigen vermogen, **25** per
   100 inkomsten en **48** inkomsten per 100 eigen vermogen? Blijft het rendement
   staan als de inkomsten ontbreken?
5. Open een aandeel zonder bruikbare XBRL-cijfers. Is duidelijk wat ontbreekt
   zonder dat de kaart een rendement suggereert?
