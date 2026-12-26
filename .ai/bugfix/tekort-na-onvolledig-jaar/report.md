# Waardering mist aantoonbaar tekort na een onvolledig jaar

## Symptoom en belang

AIMM #204, R3-F1, bevestigd op een kopie van 81666e3. Bij een onvolledige
investeringsreeks zegt het scherm "Nog open". Een definitieve waardering blijft
terecht uit. De belegger ziet echter niet dat de financiering al tekortschiet,
ongeacht de nog in te vullen investering.

## Reproductie

Gebruik de Ahold-proef van stap 14 via Opslag met AD.AS, 92.352 miljoen EUR omzet,
3.605 miljoen startkas en elk jaar 3.605 miljoen buffer. Laat in de basis
alleen de investering van jaar 4 open. Geef bij investeringen in procenten
2,8;2,8;2,8;;2,8 en bij tussentijdse kasbehoefte 0;0;0;0;3800.
De overige jaren en de uitkering van alle kas boven de buffer blijven gelijk.

Analyse.waardeer geeft financiering.stand open, getoetst_tot 3 en
tussentijds_open [5]. De berekening stopt na de eerste onvolledige periode.
De uitkering begrenst de eindkas van jaar 4 op 3.605 miljoen. Als het pad
dat jaar doorkomt, ontbreekt binnen jaar 5 dus minstens 195 miljoen.

## Verwacht en te toetsen

Meld de ondergrens van het tekort met jaar en oorzaak, zonder een exacte
openingskas te verzinnen. Behoud de reden voor het ontbrekende jaarbedrag.
Gebruik dezelfde grens bij de omgekeerde toets en laat andere paden staan.
Bij een bekende buffer in jaar 4 van 4.000 bewijst dezelfde behoefte op zichzelf
geen tekort. Ontbreekt ook die buffer, trek dan geen conclusie uit een buffer
van een ander jaar. Met alle investeringen op 2,8% blijft het exacte tekort
van 195 miljoen zichtbaar. Behoud de vier waarden van de ongewijzigde proef.

## Reparatie

**Besluit buiten de letter van het rapport:** dezelfde grens geldt ook voor het jaareinde en voor een tekort aan buffer, niet alleen voor
de kasbehoefte binnen een later jaar. Anders bleef bijvoorbeeld een uitgave van 9.000 in jaar 5 na hetzelfde gat "Nog open".

### Oorzaak

`_jaren` stopt terecht bij het eerste onvolledige jaar. `_financiering` toetste daarna alleen nog de kas aan het begin van dat jaar.
Voor latere jaren gold "geen exacte kas" als "niets bekend", terwijl het uitkeringsbeleid de kas wel van boven begrenst.

### Herstel

- `_kasgrenzen` in `backend/aimm/analyse/waardering.py` rekent per jaar de hoogst mogelijke kas uit. De eindkas is hoogstens de bekende buffer
  van dat jaar, en hoogstens de kas vóór uitkering bij de gunstigste invulling. Ontbreekt een post die alleen geld kost (investeringen,
  leases, belasting, rente, aflossing, inkoop), dan telt nul. Ontbreekt iets anders, zoals marge of groei, dan volgt alleen iets uit de buffer.
- Alleen een moment dat zelfs dan onder nul of onder de buffer ligt, komt in de financiering, met `hoogstens`. Een exact getoetst moment gaat voor.
- De jaarbrug staat nu eenmaal in `_brug`; het exacte pad en de grens gebruiken haar allebei.
- De reden noemt jaar, minstens-bedrag en oorzaak. `ontbreekt` blijft ernaast staan. Zegt de invoer zelf iets onmogelijks,
  zoals een te hoge aflossing in een berekend jaar, dan blijft die reden staan zonder grens.
- `prijsgrenzen.py` blokkeert vanzelf mee. Omdat een blokkade daar de reden voor het onvolledige pad verving, staat het ontbrekende
  bedrag nu onder "Daarnaast staat nog open".
- Het scherm zet "hoogstens" bij kas en ruimte. `docs/ontwerp/design.md` legt dat vast.

### Bewijs

In de app van de worktree, met de levering van AD.AS uit de broncache via Opslag en de invoer van stap 14:

| Basispad | Uitkomst |
|---|---|
| Investering jaar 4 leeg, behoefte 3.800 in jaar 5 | "Ongedekt tekort", binnen jaar 5 minstens 195,00; "Investeringen vanaf jaar 4 ontbreekt" blijft |
| Hetzelfde, omgekeerde toets | open: "Ook bij 10,00% marge" minstens 195,00 |
| Hetzelfde, prijsgrenzen | geblokkeerd, met het ontbrekende bedrag erbij |
| Buffer jaar 4 is 4.000 | geen ongedekt tekort. Wel "Onder de buffer": hoogstens 200 kas tegenover 3.605 in jaar 5 |
| Buffer jaar 4 ook leeg | "Nog open" |
| Alle investeringen 2,8% | exact 195,00, zonder "minstens" |
| Ongewijzigd | €19,87, €26,91, €31,87 en €40,05; vereiste marge 4,22% |

De andere drie paden houden in elke proef hun waarde.

Rechtstreeks in de rekenkern, waar de oude versie nergens een tekort meldde:

| Andere route naar dezelfde grens | Uitkomst |
|---|---|
| Groei of marge van jaar 4 leeg | minstens 195,00 |
| Startkas leeg | minstens 195,00 |
| Alleen de buffer van jaar 4 leeg, behoefte 9.000 | minstens 3.545,86 |
| Uitgave van 9.000 in jaar 5, of in jaar 4 zelf | minstens 3.496,88 of 746,85 |
| Behoefte 1.000 in jaar 5 | "Onder de buffer", minstens 1.000 |
| Andere schuld | zelfde grens, eigen bedragen |

**Tegenproef.** Bij 2.532 willekeurige paden met een bewezen tekort zijn de open velden tot twaalf keer ingevuld en exact doorgerekend.
Geen invulling weerlegde het tekort. Een eerdere ronde gaf 24 meldingen, doordat de proef een lege rente op schuld als ontbrekend zag;
leeg betekent daar de rente uit de kapitaalkosten. Dat veld is daarna uit de proef gehaald.

`scripts/check.sh` slaagt met 392 tests en de typecontrole. Eén test in `backend/tests/test_waardering.py` bewaakt de grens en haar tegenvoorbeelden.

De grens hangt alleen af van de invoer van de belegger. Andere publicaties in de broncache leveren daarvoor geen eigen vorm; ze zijn niet apart doorgerekend.

### Wat open blijft

- Een eerder bewaarde berekening toont de uitkomst van toen. Een wijziging in de invoer rekent haar opnieuw door.
- Een ontbrekende marge telt als onbegrensd, hoewel 100% het maximum is. Een tekort dat pas daaruit zou volgen, blijft open.
- "Vanaf jaar 4" bij ontbrekende invoer staat er ook als alleen jaar 4 leeg is. Dat was al zo.
- Op 375 px steekt de keuzelijst met bewaarde berekeningen 4 px buiten de pagina, ook bij de ongewijzigde proef. Niet aangeraakt.
