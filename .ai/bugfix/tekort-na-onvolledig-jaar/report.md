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
