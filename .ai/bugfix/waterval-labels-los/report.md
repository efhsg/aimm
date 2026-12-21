# In de waterval staan de namen los van hun staven

## Symptoom

In **Van winst naar kas** staat onder "Wat blijft over na investeringen?" een
waterval met drie staven. De namen "Operationele kasstroom", "Bruto
investeringen" en "Vrije kasstroom" staan ruim 30 pixels onder de nullijn. De
som "42.863 − 18.947 = 23.916 miljoen USD" sluit daar direct op aan. Het oog
leest de namen daardoor als kop van de som, niet als bijschrift van de staven.
Op een smal scherm breken de namen over twee regels en raken ze de som.

Gezien op 21 december 2026 op `main` (`a7072e3`) via
http://aimm-dev.localhost:8504/?verdienkracht=28, bij 1280 en 375 pixels breed.

## Oorzaak

De waterval is 212 pixels hoog (`hoogte + 72`) en de nullijn ligt op 164
([winstkwaliteit.tsx](../../../frontend/app/verdienkracht/winstkwaliteit.tsx#L107)).
De namen hangen aan de onderrand van het vak
([verdienkracht.module.css](../../../frontend/app/verdienkracht.module.css#L450)),
niet aan de nullijn. De lege ruimte valt zo tussen staaf en naam in plaats van
tussen naam en som.

## Gewenst gedrag

Elke naam staat direct onder de nullijn van zijn eigen staaf. Tussen de namen
en de som zit zichtbaar meer ruimte dan tussen staaf en naam.

## Acceptatie

Open **Verdienkracht** voor Shell.

1. De drie namen staan direct onder de nullijn, bij 1280 en bij 375 pixels breed.
2. De som staat los van de namen.
3. De bedragen 42.863, −18.947 en 23.916 staan ongewijzigd boven de staven.
